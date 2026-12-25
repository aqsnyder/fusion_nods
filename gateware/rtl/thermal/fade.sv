// Lets the heat fade out over the last eight pixels at the edge of the thermal picture. Without it the wearer would always see a
// hard frame in the middle of the view, and the outline would run along it.
module fade
  import goggle_pkg::*;
(
  input  logic       clk, rst,
  input  logic       is_320,                        // the picture has 320 x 256 pixels
  input  logic       i_valid, i_first, i_row,
  input  logic [7:0] i_px,
  output logic       o_valid, o_first, o_row,       // three clocks later
  output logic [7:0] o_px
);
  logic [9:0] row, col, r, c;
  logic [3:0] fr, fc, f;                            // 8 inside, 7 to 1 in the frame
  logic [7:0] px1, px2;
  assign r = i_first ? 10'd0 : i_row ? row + 10'd1 : row;
  assign c = i_row || i_first ? 10'd0 : col + 10'd1;
  function automatic logic [3:0] part(input logic [9:0] at, input logic [9:0] last);
    part = at < 10'd8 ? 4'(at) + 4'd1 : last - at < 10'd8 ? 4'(last - at) + 4'd1 : 4'd8;
  endfunction
  always_ff @(posedge clk) begin
    if (rst) begin
      row <= '0;
      col <= '0;
    end else if (i_valid) begin
      row <= r;
      col <= c;
    end
    fr   <= part(r, is_320 ? 10'(THM_ROWS / 2 - 1) : 10'(THM_ROWS - 1));
    fc   <= part(c, is_320 ? 10'(THM_COLS / 2 - 1) : 10'(THM_COLS - 1));
    f    <= fr < fc ? fr : fc;
    px1  <= i_px;
    px2  <= px1;
    o_px <= 8'((12'(px2) * 12'(f)) >> 3);
  end
  delay #(.W(3), .N(3)) hold (.clk, .d({i_valid, i_first, i_row}), .q({o_valid, o_first, o_row}));
endmodule
