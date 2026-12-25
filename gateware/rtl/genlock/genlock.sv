// The one clock of the picture. It counts through a frame and tells the cameras and the thermal core when to begin.
module genlock (
  input  logic        clk, rst,
  input  logic [21:0] frame,                // clocks in a frame
  input  logic [21:0] cam_at, heat_at,      // when each begins
  input  logic [11:0] cam_row,              // clocks in a row
  output logic [21:0] t,                    // the clock of the frame, for the screens
  output logic        soon,                 // a camera picture begins with the next clock
  output logic        cam_vs, cam_hs,       // sync to both cameras, high for the first clocks of a frame and row
  output logic [11:0] y, n,                 // rows since the cameras began, and clock of the row
  output logic        heat_sync             // sync to the thermal core, high for 1.7 us
);
  // The microcontroller moves the core's sync a little from picture to picture, until the core's rows come when they are wanted. It may do so at any
  // moment: a new place is taken over when the next sync is over, and for half a frame after each there is no other, so none is left out and none comes twice
  logic [21:0] heat_next, since;            // where the next one is, and clocks since the last one, up to half a frame
  logic        rested;
  assign rested = since == {1'b0, frame[21:1]};
  assign soon = !rst && t == cam_at;
  always_ff @(posedge clk) begin
    if (rst) begin
      t <= '0;
      n <= '0;
      y <= '0;
    end else begin
      t <= t == frame - 22'd1 ? '0 : t + 22'd1;
      n <= t == cam_at || n == cam_row - 12'd1 ? '0 : n + 12'd1;
      y <= t == cam_at ? '0 : y + 12'(n == cam_row - 12'd1);
    end
    cam_vs    <= !rst && t >= cam_at && t < cam_at + 22'd256;
    cam_hs    <= !rst && n >= 12'd4 && n < 12'd68;        // an IMX585 wants it after cam_vs, never before
    if (rst) since <= {1'b0, frame[21:1]};
    else if (rested && t == heat_next) since <= '0;
    else if (!rested) since <= since + 22'd1;
    if (rst || since == 22'd255) heat_next <= heat_at;
    heat_sync <= !rst && since < 22'd256;
  end
endmodule

// Says for every picture whether the cameras get their sync. While the head holds still, the microcontroller can leave it out for pictures that
// it names one by one: the cameras then go on exposing, for the time of two or four pictures, and what is shown meanwhile comes out of the
// memory. When that has nothing to show the cameras get their sync all the same, and after the third picture without one they always do.
module exposure (
  input  logic       clk, rst,
  input  logic       soon,                  // a picture begins with the next clock
  input  logic [3:0] picture,               // the number of the one before it
  input  logic [4:0] hold,                  // bit 4, and the number of the one that shall do without
  input  logic       safe,                  // the picture that ends now lies whole in the memory
  output logic       sends,                 // the cameras send this picture. From the clock in which it begins
  output logic [1:0] over                   // the last one that they sent was exposed for 1, 2 or 4 pictures: 0, 1, 2
);
  logic [2:0] passed;                       // pictures since the last sync
  always_ff @(posedge clk) begin
    if (rst) {sends, over, passed} <= {1'b1, 2'd0, 3'd1};
    else if (soon) begin
      if (passed == 3'd4 || !safe || (passed != 3'd3 && hold != {1'b1, picture + 4'd1})) begin
        sends  <= 1'b1;
        over   <= passed[2:1];
        passed <= 3'd1;
      end else begin
        sends  <= 1'b0;
        passed <= passed + 3'd1;
      end
    end
  end
endmodule

// Drives one screen from it, so that every row is drawn shortly after it was read. Each screen begins on its own: the two cameras
// never stand at quite the same height, and the higher one would have to keep more rows if it waited for the other. With a camera lens
// that draws large it leaves rows out above and below, where the camera shows nothing: the others then have more time, and don't run ahead
// of the camera. A row keeps its number.
module screen_rows
  import goggle_pkg::*;
(
  input  logic        clk, rst,
  input  logic [21:0] t, at,                // clock of the frame, and when this screen begins
  input  logic [11:0] scr_row,              // clocks in a row
  input  logic [7:0]  skip,                 // rows left out above, and as many below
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
  logic [10:0] rows;                        // that are drawn
  always_ff @(posedge clk) begin
    rows    <= 11'(SCR_ROWS) - {2'd0, skip, 1'b0};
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
        if (y == rows + 11'd1) on <= 1'b0;
      end
      if (n == 0) begin
        prepare <= y <= rows;
        next    <= y + 11'(skip);
        draw    <= y != 0 && y <= rows;
        row     <= y + 11'(skip) - 11'd1;
      end
      if (n == out_after && y != 0 && y <= rows) begin
        send     <= 1'b1;
        send_row <= y + 11'(skip) - 11'd1;
      end
    end
  end
endmodule
