// Bad pixels, before anything else is done with a camera's picture, so that they don't spread. Those on the list of this camera take the
// mean of their neighbours in the row. Then single pixels that stand out are taken down to their brightest neighbour: pixels that are
// only hot for a while, on a warm night, can't be on a list. The black level stays in the picture. Same numbers as model/mend.py.
module mend
  import goggle_pkg::*;
(
  input  logic        clk, rst,
  input  logic        half,                 // a row has 1920 pixels, not 3840
  input  logic [11:0] black, hot,           // black level; how far a hot pixel must stand out
  input  logic        tab_we,               // the list, in the order in which the pixels come, ends with a row that doesn't exist:
  input  logic [9:0]  tab_a,                // row, counted from the one above the picture; group of four; which of the four
  input  logic [25:0] tab_d,

  input  logic        i_frame, i_row, i_valid,      // i_frame comes with the first i_row
  input  logic [47:0] i_px,
  output logic        o_frame, o_row, o_valid,
  output logic [47:0] o_px
);
  typedef struct packed {
    logic [11:0] row;
    logic [9:0]  group;
    logic [3:0]  which;
  } bad_t;

  // The next four entries of the list wait here
  bad_t [3:0] ahead;
  bad_t       rd;
  logic [2:0] have;
  logic [1:0] coming;                       // read, and on the way through the memory's two registers
  logic [9:0] ra;
  logic       fetch, hit, past;
  logic [11:0] row;
  logic [9:0] n;                            // group that comes next
  assign fetch = have + 3'(coming[0]) + 3'(coming[1]) < 3'd4;
  assign hit   = have != 0 && {ahead[0].row, ahead[0].group} == {row, n};
  assign past  = have != 0 && ({ahead[0].row, ahead[0].group} < {row, n} || (hit && i_valid));
  ram #(.W(26), .D(1024)) list (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1), .ra(ra), .rd(rd));
  always_ff @(posedge clk) begin
    if (rst || (i_row && i_frame)) begin
      {have, coming, ra, row} <= '0;
    end else begin
      if (i_row) row <= row + 12'd1;
      ra     <= ra + 10'(fetch);
      coming <= {coming[0], fetch};
      have   <= have + 3'(coming[1]) - 3'(past);
      if (past) ahead[2:0] <= ahead[3:1];
      if (coming[1]) ahead[2'(have - 3'(past))] <= rd;
    end
    n <= i_row ? '0 : n + 10'(i_valid);
  end

  // 1: the group with its marks, beside the ones before and after it. 2 and 3: a marked pixel gets the mean of the nearest good ones
  logic             v1, end1, v2, end2, v3, end3;
  logic [2:0][3:0]  m1;
  logic [11:0]      mark;
  logic [11:0][11:0] w1;
  logic [3:0][11:0] x2, l2, r2, x3;
  logic [3:0]       bad2, left2, right2;
  logic             last;
  assign last = n == (half ? 10'd479 : 10'd959);
  beside #(.W(52), .NONE({4'hf, 48'd0})) marked (.clk, .rst, .i_valid, .i_first(n == 0), .i_last(last), .i({hit ? ahead[0].which : 4'd0, i_px}),
    .o_valid(v1), .o_last(end1), .o({m1[2], w1[11:8], m1[1], w1[7:4], m1[0], w1[3:0]}));
  assign mark = m1;
  always_ff @(posedge clk) begin
    {v2, end2, v3, end3} <= {v1, end1, v2, end2};
    for (int p = 0; p < 4; p++) begin
      x2[p]     <= w1[p+4];
      bad2[p]   <= mark[p+4];
      l2[p]     <= mark[p+3] ? w1[p+2] : w1[p+3];
      r2[p]     <= mark[p+5] ? w1[p+6] : w1[p+5];
      left2[p]  <= !(mark[p+3] && mark[p+2]);
      right2[p] <= !(mark[p+5] && mark[p+6]);
      x3[p]     <= !bad2[p] ? x2[p] : left2[p] && right2[p] ? 12'((13'(l2[p]) + 13'(r2[p])) >> 1) : left2[p] ? l2[p] : right2[p] ? r2[p] : x2[p];
    end
  end

  // 4: again beside their neighbours. 5 to 9: a pixel that is brighter than both neighbours on either side by a quarter and more is
  // taken down to the brightest of them
  logic              v4, first3;
  logic [4:0]        v;
  logic [11:0][11:0] w4;
  logic [3:0][11:0]  l5, r5, x5, m6, x6, over7, x7, near8, x8;
  logic [3:0][13:0]  most8;
  always_ff @(posedge clk) if (rst || i_row) first3 <= 1'b1; else if (v3) first3 <= 1'b0;
  beside #(.W(48), .NONE(48'd0)) mended (.clk, .rst, .i_valid(v3), .i_first(first3), .i_last(end3), .i(x3), .o_valid(v4), .o_last(), .o(w4));
  function automatic logic [11:0] max2(input logic [11:0] x, y);
    max2 = x > y ? x : y;
  endfunction
  always_ff @(posedge clk) begin
    v <= {v[3:0], v4};
    for (int p = 0; p < 4; p++) begin
      l5[p]    <= max2(w4[p+2], w4[p+3]);
      r5[p]    <= max2(w4[p+5], w4[p+6]);
      x5[p]    <= w4[p+4];
      m6[p]    <= max2(l5[p], r5[p]);
      x6[p]    <= x5[p];
      over7[p] <= m6[p] > black ? m6[p] - black : '0;
      x7[p]    <= x6[p];
      most8[p] <= 14'(over7[p]) + 14'(over7[p][11:2]) + 14'(hot);
      near8[p] <= over7[p] + black;
      x8[p]    <= x7[p];
      o_px[12*p +: 12] <= 15'(x8[p]) > 15'(most8[p]) + 15'(black) ? near8[p] : x8[p];
    end
  end
  assign o_valid = v[4];
  delay #(.W(2), .N(11)) begins (.clk, .d({i_row && i_frame, i_row}), .q({o_frame, o_row}));       // as long as the pixels need
endmodule

// Groups of a row, each one beside the one before and the one after it. NONE stands where the row has ended.
module beside #(parameter int W = 48, parameter logic [W-1:0] NONE = '0) (
  input  logic              clk, rst,
  input  logic              i_valid, i_first, i_last,       // the clock after the last one must be free
  input  logic [W-1:0]      i,
  output logic              o_valid, o_last,
  output logic [2:0][W-1:0] o               // after, itself, before
);
  logic         tail;
  logic [W-1:0] mid, left;
  always_ff @(posedge clk) begin
    tail    <= !rst && i_valid && i_last;
    o_valid <= !rst && (tail || (i_valid && !i_first));
    o_last  <= tail;
    o       <= {tail ? NONE : i, mid, left};
    if (i_valid) begin
      mid  <= i;
      left <= i_first ? NONE : mid;
    end
  end
endmodule
