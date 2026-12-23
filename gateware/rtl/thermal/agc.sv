// Fits the thermal core's 16 bits into 8. It spreads the values of one picture by how often each occurs, and uses the result for
// the next picture. No value counts more than `plateau` times, or a wide sky would take most of the 8 bits; and every value within
// the picture's range counts `even` times whether it occurs or not, or a small warm animal would get too few of them.
module agc
  import goggle_pkg::*;
(
  input  logic        clk, rst,
  input  logic [15:0] plateau,
  input  logic [9:0]  even,
  input  logic        fixed,                // counts from `lo` in steps of 2^shift, instead of over the last picture's own range
  input  logic [15:0] lo,                   // the very first picture is counted that way too
  input  logic [2:0]  shift,
  input  logic        alive,                // the core sends pictures
  output logic        ready,                // there is a table: one picture has been counted
  input  logic        i_valid, i_first, i_row,      // at most every fourth clock
  input  logic [15:0] i_px,
  output logic        o_valid, o_first, o_row,      // five clocks later
  output logic [7:0]  o_px
);
  // Each picture is counted over the range of the one before it, and drawn with the last table over the range that it was made for
  logic [15:0] base, base_was, least, most, px, off, off_was;
  logic [2:0]  sh, sh_was;
  logic [9:0]  bin, bin_was, bin3, bin4;
  logic        begun, v0, v1, v2, v3, v4;
  function automatic logic [2:0] fit(input logic [15:0] span);
    fit = 3'd0;
    for (int s = 0; s < 6; s++) if (|(span >> (10 + s))) fit = 3'(s + 1);
  endfunction
  function automatic logic [9:0] clip(input logic [15:0] x);
    clip = |x[15:10] ? '1 : x[9:0];
  endfunction
  always_ff @(posedge clk) begin
    if (rst) begun <= 1'b0;
    else if (i_valid && i_first) begin
      begun    <= 1'b1;
      base_was <= base;
      sh_was   <= sh;
      base     <= begun && !fixed ? least : lo;
      sh       <= begun && !fixed ? fit(most - least) : shift;
      least    <= i_px;
      most     <= i_px;
    end else if (i_valid) begin
      if (i_px < least) least <= i_px;
      if (i_px > most)  most  <= i_px;
    end else if (!alive) begun <= 1'b0;
    px      <= i_px;
    off     <= px > base ? px - base : '0;
    off_was <= px > base_was ? px - base_was : '0;
    bin     <= clip(off >> sh);
    bin_was <= clip(off_was >> sh_was);
    bin3    <= bin;
    bin4    <= bin3;
    {v4, v3, v2, v1, v0} <= {v3, v2, v1, v0, i_valid};
  end
  delay #(.W(3), .N(5)) hold (.clk, .d({i_valid, i_first, i_row}), .q({o_valid, o_first, o_row}));

  // Count. When no pixel has come for 28 us the picture is over, whole or not; then the table is made: once through for the sum,
  // a division, once more for the table
  typedef enum logic [1:0] {COUNT, SUM, DIVIDE, TABLE} step_t;
  step_t       step;
  logic [11:0] quiet;
  logic        some;
  logic [10:0] i;
  logic [9:0]  i1, i2, ra, wa;
  logic        w1, w2, we;
  logic [18:0] h, wd;
  logic [16:0] weight;
  logic [20:0] sum, upto;
  logic [9:0]  top;                         // the warmest value of the picture that was counted
  logic [27:0] num;
  logic [20:0] rem;
  logic [20:0] scale;
  logic [4:0]  n;
  logic [41:0] fill;
  assign ra     = step == COUNT ? bin : i[9:0];
  assign weight = (h > 19'(plateau) ? 17'(plateau) : 17'(h)) + (i2 <= top ? 17'(even) : '0);
  assign upto   = sum + 21'(weight);
  ram #(.W(19), .D(1024)) counts (.wclk(clk), .we, .wa, .wd, .rclk(clk), .re(1'b1), .ra, .rd(h));
  always_comb begin
    if (step == TABLE) {we, wa, wd} = {w2, i2, 19'd0};
    else               {we, wa, wd} = {v4 && step == COUNT, bin4, h + 19'd1};
  end
  logic       tw;
  logic [9:0] ta;
  always_ff @(posedge clk) begin
    i1 <= i[9:0];
    i2 <= i1;
    w1 <= !i[10] && (step == SUM || step == TABLE);
    w2 <= w1;
    tw <= step == TABLE && w2;
    ta <= i2;
    fill <= 42'(upto) * 42'(scale);
    if (rst) begin
      step  <= COUNT;
      some  <= 1'b0;
      quiet <= '0;
      ready <= 1'b0;
      i     <= 11'd1024;
    end else begin
      if (!alive) ready <= 1'b0;
      case (step)
        COUNT: begin
          if (i_valid) some <= 1'b1;
          quiet <= i_valid ? 12'd0 : quiet + 12'd1;
          if (some && &quiet) begin
            step <= SUM;
            some <= 1'b0;
            top  <= clip((most > base ? most - base : '0) >> sh);
            i    <= '0;
            sum  <= '0;
          end
        end
        SUM: begin
          if (!i[10]) i <= i + 11'd1;
          if (w2) sum <= upto;
          if (i[10] && !w1 && !w2) begin
            step  <= DIVIDE;
            num   <= {8'd255, 20'd0};
            rem   <= '0;
            scale <= '0;
            n     <= '0;
          end
        end
        DIVIDE: begin
          n   <= n + 5'd1;
          num <= num << 1;
          if ({rem, num[27]} >= 22'(sum)) begin
            rem   <= 21'({rem, num[27]} - 22'(sum));
            scale <= {scale[19:0], 1'b1};
          end else begin
            rem   <= {rem[19:0], num[27]};
            scale <= {scale[19:0], 1'b0};
          end
          if (n == 5'd27) begin
            step <= TABLE;
            i    <= '0;
            sum  <= '0;
          end
        end
        TABLE: begin
          if (!i[10]) i <= i + 11'd1;
          if (w2) sum <= upto;
          if (i[10] && !w1 && !w2) begin
            step  <= COUNT;
            ready <= alive;
          end
        end
      endcase
    end
  end
  ram #(.W(8), .D(1024)) table_ram (.wclk(clk), .we(tw), .wa(ta),
    .wd(|fill[41:28] ? 8'hff : fill[27:20]), .rclk(clk), .re(1'b1), .ra(bin_was), .rd(o_px));
endmodule
