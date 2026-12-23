// The eyepiece shows a round field. Outside it the screen stays dark, so that no light strays into the eye; and since the lens shows
// each colour at its own size, each has its own radius, or the field would have a coloured rim. At the start of a row it works out how
// far the field reaches to either side, one colour after the other: a root by the hand method, one binary digit in a clock.
module round_field
  import goggle_pkg::*;
(
  input  logic             clk, rst,
  input  logic [2:0][10:0] reach,           // radius for red, green and blue, in pixels
  input  logic             start,           // a row begins
  input  logic [10:0]      row,
  input  logic [1:0]       c,               // colour and group of eight pixels
  input  logic [8:0]       g,
  output logic [7:0]       lit              // which of them are inside, in the same clock
);
  // In half pixels from the middle: (2x - 2559)^2 + (2 row - 1759)^2 <= (2 reach)^2
  logic signed [11:0] dy;
  logic [21:0]        yy;
  logic [23:0]        left;
  logic [13:0]        rem;
  logic [11:0]        root;
  logic [3:0]         n;
  logic [1:0]         i;
  logic               go;
  logic [2:0][10:0]   half;                 // pixels lit on either side of the middle
  logic [13:0]        next, trial;
  assign dy    = 12'(signed'({row, 1'b0} - 12'(SCR_ROWS - 1)));
  assign next  = {rem[11:0], left[23:22]};
  assign trial = {root, 2'b01};
  always_ff @(posedge clk) begin
    if (rst) go <= 1'b0;
    else if (start) begin
      go <= 1'b1;
      i  <= '0;
      n  <= '0;
    end else if (go) begin
      n <= n + 4'd1;
      case (n)
        4'd0: yy   <= 22'(dy * dy);
        4'd1: left <= {22'(reach[i] * reach[i]), 2'b00};
        4'd2: begin
          left <= left > 24'(yy) ? left - 24'(yy) : '0;
          rem  <= '0;
          root <= '0;
        end
        4'd15: begin
          half[i] <= 11'((13'(root) + 13'd1) >> 1);
          i       <= i + 2'd1;
          if (i == 2'd2) go <= 1'b0;
        end
        default: begin                      // twelve digits
          left <= left << 2;
          rem  <= next >= trial ? next - trial : next;
          root <= {root[10:0], next >= trial};
        end
      endcase
    end
  end

  logic [7:0] away;                         // groups from the middle
  logic       right;
  assign right = g >= 9'(SCR_COLS / 16);
  assign away  = 8'(right ? g - 9'(SCR_COLS / 16) : 9'(SCR_COLS / 16 - 1) - g);
  always_comb for (int k = 0; k < 8; k++) lit[k] = {away, right ? 3'(k) : 3'(7 - k)} < half[c];
endmodule
