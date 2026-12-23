// What a camera's picture goes through first: black level, single hot pixels, a night filter over 3 x 3 pixels, gain and the
// tone table. It comes in as whole rows of 3840 pixels, one row more at the top and at the bottom than the picture has.
// It leaves as 3200 columns of eight bits, one row later.
module front
  import goggle_pkg::*;
(
  input  logic         clk, rst,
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

  // Rows and groups. Every stage works when a group comes in, so three of them stand side by side
  logic [1:0] rows;                         // rows seen, up to two
  logic [9:0] n0, n1, n2, n3, n4, n5, n6;
  logic       ce;
  assign ce = i_valid;
  always_ff @(posedge clk) begin
    o_frame <= 1'b0;
    o_row   <= 1'b0;
    if (rst) rows <= '0;
    else if (i_row) begin
      n0      <= '0;
      rows    <= i_frame ? 2'd0 : rows == 2'd3 ? 2'd3 : rows + 2'd1;
      o_frame <= !i_frame && rows == 2'd1;
      o_row   <= !i_frame && rows != 2'd0;
    end else if (ce) n0 <= n0 + 10'd1;
  end

  // Black level, then single hot pixels: brighter than both neighbours on either side by a quarter and more
  logic [3:0][11:0] a, b1, c1;              // a: newest group
  logic [11:0][11:0] w;                     // columns -4 .. 7
  assign w = {a, b1, c1};
  function automatic logic [11:0] max2(input logic [11:0] x, y);
    max2 = x > y ? x : y;
  endfunction
  logic [3:0][11:0] m2, x2, l2, r2, h3;
  always_ff @(posedge clk) if (ce) begin
    for (int p = 0; p < 4; p++) a[p] <= i_px[12*p +: 12] > black ? i_px[12*p +: 12] - black : '0;
    b1 <= a;
    c1 <= b1;
    for (int p = 0; p < 4; p++) begin
      l2[p] <= max2(w[p+2], w[p+3]);
      r2[p] <= max2(w[p+5], w[p+6]);
      x2[p] <= w[p+4];
    end
    for (int p = 0; p < 4; p++) h3[p] <= {2'b0, x2[p]} > 14'(m2[p]) + 14'(m2[p][11:2]) + 14'(hot) ? m2[p] : x2[p];
    n1 <= n0;                               // a holds group n1, b1 group n2, x2 group n3, h3 group n4
    n2 <= n1;
    n3 <= n2;
    n4 <= n3;
  end
  always_comb for (int p = 0; p < 4; p++) m2[p] = max2(l2[p], r2[p]);

  // The two rows before, beside h3, which holds group n4
  logic [3:0][11:0] top, mid;
  ram #(.W(96), .D(1024)) rows_ram (.wclk(clk), .we(ce && n4 < 10'd960), .wa(n4), .wd({mid, h3}),
    .rclk(clk), .re(ce), .ra(n3 + 10'd1), .rd({top, mid}));

  // Night filter: down, then across. 12.2
  function automatic logic [13:0] mix(input logic [13:0] l, m, r, input logic [7:0] s);
    logic signed [15:0] d;
    logic signed [24:0] q;
    d = $signed({2'b0, l}) + $signed({2'b0, r}) - $signed({1'b0, m, 1'b0});
    q = d * $signed({1'b0, s});
    mix = 14'($signed({1'b0, m}) + 15'((q + 25'sd128) >>> 8));
  endfunction
  logic [3:0][13:0] v5, v6, v7, s8;
  logic [11:0][13:0] vw;
  assign vw = {v5, v6, v7};
  always_ff @(posedge clk) if (ce) begin
    for (int p = 0; p < 4; p++) v5[p] <= mix({top[p], 2'd0}, {mid[p], 2'd0}, {h3[p], 2'd0}, smooth);
    v6 <= v5;
    v7 <= v6;
    for (int p = 0; p < 4; p++) s8[p] <= mix(vw[p+3], vw[p+4], vw[p+5], smooth);
    n5 <= n4;                               // v5 holds group n5, v6 group n6
    n6 <= n5;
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
    on8 <= ce && n6 >= 10'(FIRST) && n6 < 10'(FIRST + CAM_COLS / 4) && rows >= 2'd2;
    for (int p = 0; p < 4; p++) begin
      g9[p]  <= s8[p] * gain;
      i10[p] <= fold(|g9[p][25:22] ? 12'hfff : g9[p][21:10]);
    end
    {on9, on10, on11, on12} <= {on8, on9, on10, on11};
  end
  for (genvar p = 0; p < 4; p++) begin : tone
    ram #(.W(8), .D(1024)) t (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1), .ra(i10[p]), .rd(o_px[8*p +: 8]));
  end
  assign o_valid = on12;
endmodule
