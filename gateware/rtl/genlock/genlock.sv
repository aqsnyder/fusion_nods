// The one clock of the picture. It counts through a frame and tells the cameras and the thermal core when to begin.
module genlock (
  input  logic        clk, rst,
  input  logic [21:0] frame,                // clocks in a frame
  input  logic [21:0] cam_at, heat_at,      // when each begins
  input  logic [11:0] cam_row,              // clocks in a row
  output logic [21:0] t,                    // the clock of the frame, for the screens
  output logic        cam_vs, cam_hs,       // sync to both cameras, high for the first clocks of a frame and row
  output logic        heat_sync             // sync to the thermal core, high for 1.7 us
);
  logic [11:0] n;
  always_ff @(posedge clk) begin
    if (rst) begin
      t <= '0;
      n <= '0;
    end else begin
      t <= t == frame - 22'd1 ? '0 : t + 22'd1;
      n <= t == cam_at || n == cam_row - 12'd1 ? '0 : n + 12'd1;
    end
    cam_vs    <= !rst && t >= cam_at && t < cam_at + 22'd256;
    cam_hs    <= !rst && n < 12'd64;
    heat_sync <= !rst && t >= heat_at && t < heat_at + 22'd256;
  end
endmodule

// Drives one screen from it, so that every row is drawn shortly after it was read. Each screen begins on its own: the two cameras
// never stand at quite the same height, and the higher one would have to keep more rows if it waited for the other.
module screen_rows
  import goggle_pkg::*;
(
  input  logic        clk, rst,
  input  logic [21:0] t, at,                // clock of the frame, and when this screen begins
  input  logic [11:0] scr_row,              // clocks in a row
  input  logic [11:0] out_after,            // from the start of a row's calculation to its first pixel on the link
  output logic        vs,                   // the screen's frame begins
  output logic        prepare,              // the lens's table works out row `next`
  output logic [10:0] next,
  output logic        draw,                 // the row prepared last is calculated now
  output logic        send,                 // and sent now
  output logic [10:0] row, send_row
);
  logic        on;
  logic [11:0] n;
  logic [10:0] y;                           // 0 prepares the first row, 1 draws it
  always_ff @(posedge clk) begin
    vs      <= 1'b0;
    prepare <= 1'b0;
    draw    <= 1'b0;
    send    <= 1'b0;
    if (rst) on <= 1'b0;
    else if (t == at) begin
      on <= 1'b1;
      n  <= '0;
      y  <= '0;
      vs <= 1'b1;
    end else if (on) begin
      n <= n + 12'd1;
      if (n == scr_row - 12'd1) begin
        n <= '0;
        y <= y + 11'd1;
        if (y == 11'(SCR_ROWS + 1)) on <= 1'b0;
      end
      if (n == 0) begin
        prepare <= y <= 11'(SCR_ROWS);
        next    <= y;
        draw    <= y != 0 && y <= 11'(SCR_ROWS);
        row     <= y - 11'd1;
      end
      if (n == out_after && y != 0 && y <= 11'(SCR_ROWS)) begin
        send     <= 1'b1;
        send_row <= y - 11'd1;
      end
    end
  end
endmodule
