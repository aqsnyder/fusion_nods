// Takes the finished row, eight pixels of one colour at a time, and hands it to the screen's two links: the left half to one,
// the right half to the other, one pixel in a clock each. The next row is written meanwhile.
module row_out
  import goggle_pkg::*;
(
  input  logic            clk, rst,
  input  logic            i_valid,
  input  logic            i_row,            // lowest bit of the row's number
  input  logic [1:0]      i_c,
  input  logic [8:0]      i_g,
  input  logic [7:0][7:0] i_px,
  input  logic            start,            // send row `row` now
  input  logic            row,
  output logic            o_valid,
  output logic [1:0][2:0][7:0] o_px         // by half of the screen and colour (red, green, blue)
);
  localparam int HALF = SCR_COLS / 16;      // groups of eight in half a row
  logic        go, r;
  logic [10:0] x;
  always_ff @(posedge clk) begin
    if (rst) go <= 1'b0;
    else if (start) begin
      go <= 1'b1;
      r  <= row;
      x  <= '0;
    end else if (go) begin
      x <= x + 11'd1;
      if (x == 11'(SCR_COLS / 2 - 1)) go <= 1'b0;
    end
  end
  logic       go2;
  logic [2:0] k2;
  delay #(.W(4), .N(2)) hold (.clk, .d({go, x[2:0]}), .q({go2, k2}));
  always_ff @(posedge clk) o_valid <= go2;

  logic       right;
  logic [7:0] word;
  assign right = i_g >= 9'(HALF);
  assign word  = 8'(right ? i_g - 9'(HALF) : i_g);
  for (genvar h = 0; h < 2; h++) begin : half
    for (genvar c = 0; c < 3; c++) begin : colour
      logic [7:0][7:0] q;
      ram #(.W(64), .D(512)) m (.wclk(clk), .we(i_valid && i_c == 2'(c) && right == 1'(h)), .wa({i_row, word}), .wd(i_px),
        .rclk(clk), .re(1'b1), .ra({r, x[10:3]}), .rd(q));
      always_ff @(posedge clk) o_px[h][c] <= q[k2];
    end
  end
endmodule
