// Sizes and small functions that every block shares.
package goggle_pkg;
  // Every position in a camera picture is counted from BIAS, so that points just outside the picture stay positive.
  localparam int BIAS     = 256;
  localparam int CAM_COLS = 3200;           // columns kept of the camera's 3840: all that the eyepiece shows
  localparam int CAM_ROWS = 2160;
  localparam int SCR_COLS = 2560;
  localparam int SCR_ROWS = 1760;           // of the screen's 2560
  localparam int THM_COLS = 640;
  localparam int THM_ROWS = 512;

  // A stretch of 64 pixels in one row: where it starts in the other picture, and how far each pixel moves on.
  typedef struct packed {
    logic        [22:0] u, v;               // 12.11: column and row of the first pixel
    logic        [16:0] du;                 // 1.16: columns per pixel
    logic signed [16:0] dv;                 // 0.16: rows per pixel
    logic signed [13:0] slope;              // 1.12: rows per column, dv / du
  } stretch_t;

  // Weights of the four neighbours of a point p/32 of the way from the second to the third, in 1/256 (Catmull-Rom).
  typedef logic signed [9:0] weight_t;
  typedef weight_t [3:0] weights_t;
  function automatic weights_t weights(input int p);
    int w0, w1, w2, w3, rest;
    w0 = (-p*p*p + 64*p*p - 1024*p + 128) >>> 8;
    w1 = (3*p*p*p - 160*p*p + 65536 + 128) >>> 8;
    w2 = (-3*p*p*p + 128*p*p + 1024*p + 128) >>> 8;
    w3 = (p*p*p - 32*p*p + 128) >>> 8;
    rest = 256 - (w0 + w1 + w2 + w3);       // rounding must not change the brightness
    if (p < 16) w1 = w1 + rest; else w2 = w2 + rest;
    weights = {weight_t'(w3), weight_t'(w2), weight_t'(w1), weight_t'(w0)};
  endfunction
  function automatic weights_t [31:0] all_weights();
    for (int p = 0; p < 32; p++) all_weights[p] = weights(p);
  endfunction
  localparam weights_t [31:0] CUBIC = all_weights();

  function automatic logic [7:0] clip8(input logic signed [15:0] x);
    clip8 = x < 0 ? 8'd0 : x > 255 ? 8'd255 : x[7:0];
  endfunction
endpackage
