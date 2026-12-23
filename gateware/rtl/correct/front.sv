// What a camera's picture goes through first: black level, single hot pixels, a night filter over 3 x 3 pixels, gain and the
// tone table. It comes in as whole rows of 3840 pixels, one row more at the top and at the bottom than the picture has.
// It leaves as 3200 columns of eight bits, one row later.
module front
  import goggle_pkg::*;
(
  input  logic         clk, rst,
  input  logic         half,                // every pixel comes four times (widen.sv)
  input  logic [11:0]  black, hot,          // black level; how far a hot pixel must stand out
  input  logic [7:0]   smooth,              // night filter: share of each neighbour in 1/256. 0 is off, 64 is 1-2-1, 85 is flat
  input  logic [11:0]  gain,                // 4.8
  input  logic         tab_we,
  input  logic [9:0]   tab_a,
  input  logic [7:0]   tab_d,

  input  logic         i_frame, i_row, i_valid,     // i_frame comes with the first i_row
  input  logic [47:0]  i_px,
  output logic         o_frame, o_row, o_valid,
  output logic [31:0]  o_px
);
  localparam int FIRST = (3840 - CAM_COLS) / 8;     // group of four pixels where the kept columns begin

  // Rows and groups. Every stage works when a group comes in, so the groups stand side by side in it
  logic [1:0]       rows;                   // rows seen, up to two
  logic [12:0][9:0] n;                      // n[k] is the group that stands in stage k; n[0] comes next
  logic             ce;
  assign ce = i_valid;
  always_ff @(posedge clk) begin
    o_frame <= 1'b0;
    o_row   <= 1'b0;
    if (rst) rows <= '0;
    else if (i_row) begin
      n[0]    <= '0;
      rows    <= i_frame ? 2'd0 : rows == 2'd3 ? 2'd3 : rows + 2'd1;
      o_frame <= !i_frame && rows == 2'd1;
      o_row   <= !i_frame && rows != 2'd0;
    end else if (ce) n[0] <= n[0] + 10'd1;
    if (ce) n[12:1] <= n[11:0];
  end

  // 1: black level. 3 to 6: single hot pixels, brighter than both neighbours on either side by a quarter and more. When every pixel
  // comes twice in a row, the neighbours are the ones two and three columns away
  logic [3:0][11:0]  a, b1, c1;
  logic [11:0][11:0] w;                     // columns -4 .. 7
  assign w = {a, b1, c1};
  function automatic logic [11:0] max2(input logic [11:0] x, y);
    max2 = x > y ? x : y;
  endfunction
  logic [3:0][11:0] x3, l3, r3, x4, m4, x5, m5, h;
  logic [3:0][13:0] most5;
  always_ff @(posedge clk) if (ce) begin
    b1 <= a;
    c1 <= b1;
    for (int p = 0; p < 4; p++) begin
      a[p]     <= i_px[12*p +: 12] > black ? i_px[12*p +: 12] - black : '0;
      l3[p]    <= max2(w[p+2], half ? w[p+1] : w[p+3]);
      r3[p]    <= max2(w[p+6], half ? w[p+7] : w[p+5]);
      x3[p]    <= w[p+4];
      m4[p]    <= max2(l3[p], r3[p]);
      x4[p]    <= x3[p];
      most5[p] <= 14'(m4[p]) + 14'(m4[p][11:2]) + 14'(hot);
      m5[p]    <= m4[p];
      x5[p]    <= x4[p];
      h[p]     <= {2'b0, x5[p]} > most5[p] ? m5[p] : x5[p];
    end
  end

  // The two rows before, beside h
  logic [3:0][11:0] top, mid;
  ram #(.W(96), .D(1024)) rows_ram (.wclk(clk), .we(ce && n[6] < 10'd960), .wa(n[6]), .wd({mid, h}),
    .rclk(clk), .re(ce), .ra(n[5] + 10'd1), .rd({top, mid}));

  // Night filter, 7 to 9 down and 10 to 13 across: the middle, and a share of how far its two neighbours lie from it. 12.2
  logic signed [3:0][13:0] d7;
  logic signed [3:0][22:0] q8;
  logic signed [3:0][15:0] d11;
  logic signed [3:0][24:0] q12;
  logic [3:0][11:0]  c7, c8;
  logic [3:0][13:0]  v9, v10, v11, c11, c12, s13;
  logic [11:0][13:0] vw;
  assign vw = {v9, v10, v11};
  always_ff @(posedge clk) if (ce) begin
    v10 <= v9;
    v11 <= v10;
    c8  <= c7;
    c12 <= c11;
    c7  <= mid;
    for (int p = 0; p < 4; p++) begin
      d7[p]  <= 14'(signed'({2'b0, top[p]}) + signed'({2'b0, h[p]}) - signed'({1'b0, mid[p], 1'b0}));
      q8[p]  <= $signed(d7[p]) * $signed({1'b0, smooth});
      v9[p]  <= 14'(signed'({1'b0, c8[p], 2'd0}) + 15'((signed'(q8[p]) + 23'sd32) >>> 6));
      c11[p] <= vw[p+4];
      d11[p] <= 16'(signed'({2'b0, vw[p+3]}) + signed'({2'b0, vw[p+5]}) - signed'({1'b0, vw[p+4], 1'b0}));
      q12[p] <= $signed(d11[p]) * $signed({1'b0, smooth});
      s13[p] <= 14'(signed'({1'b0, c12[p]}) + 15'((signed'(q12[p]) + 25'sd128) >>> 8));
    end
  end

  // Gain, then the table. Its 1024 entries are close together where it is dark
  logic [3:0][25:0] g9;
  logic [3:0][9:0]  i10;
  logic             on8, on9, on10, on11, on12;
  function automatic logic [9:0] fold(input logic [11:0] x);
    if (x < 12'd512)       fold = x[9:0];
    else if (x < 12'd1024) fold = 10'd512 + 10'(x[8:2]);
    else if (x < 12'd2048) fold = 10'd640 + 10'(x[9:3]);
    else                   fold = 10'd768 + 10'(x[10:3]);
  endfunction
  always_ff @(posedge clk) begin
    on8 <= ce && n[12] >= 10'(FIRST) && n[12] < 10'(FIRST + CAM_COLS / 4) && rows >= 2'd2;
    for (int p = 0; p < 4; p++) begin
      g9[p]  <= s13[p] * gain;
      i10[p] <= fold(|g9[p][25:22] ? 12'hfff : g9[p][21:10]);
    end
    {on9, on10, on11, on12} <= {on8, on9, on10, on11};
  end
  for (genvar p = 0; p < 4; p++) begin : tone
    ram #(.W(8), .D(1024)) t (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1), .ra(i10[p]), .rd(o_px[8*p +: 8]));
  end
  assign o_valid = on12;
endmodule
