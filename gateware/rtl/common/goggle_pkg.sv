// Sizes and small functions that every block shares.
package goggle_pkg;
  // Every position in a camera picture is counted from BIAS, so that points just outside the picture stay positive.
  localparam int BIAS     = 256;
  localparam int CAM_COLS = 3456;           // columns kept of the camera's 3840: all that the eyepiece shows, a multiple of 128. Its rows are a register, CAM_ROWS
  localparam int CAM_FIRST = 38;            // rows from the cameras' sync to their first one with pixels, by day and at night: data sheet of the IMX585
  localparam int SCR_COLS = 2560;
  localparam int SCR_ROWS = 1760;           // of the screen's 2560, at most: the register SCR_SKIP leaves some of them out
  localparam int THM_COLS = 640;            // of the thermal core. Half of both when the register CORE_320 says so
  localparam int THM_ROWS = 512;
  localparam int NIGHT_COLS = 1920;         // what a camera sends at night, when it adds 2 x 2 pixels

  // A stretch of 64 pixels in one row: where it starts in the other picture, and how far each pixel moves on.
  typedef struct packed {
    logic        [21:0] u;                  // 12.10: column of the first pixel
    logic        [22:0] v;                  // 12.11: its row
    logic        [17:0] du;                 // 2.16: columns per pixel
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

  // 256 / n for the average over n pictures. A count of 0 is taken as 1
  function automatic logic [31:0][8:0] shares();
    for (int n = 0; n < 32; n++) shares[n] = 9'(256 / (n == 0 ? 1 : n));
  endfunction
  localparam logic [31:0][8:0] SHARE = shares();

  // One port of the Ti180's memory controller, AXI4 with 512 bits, whole words only. The answer to a write is always taken
  typedef struct packed {
    logic         ar_valid;
    logic [23:0]  ar_addr;
    logic [2:0]   ar_len;                   // words less one
    logic         r_ready, aw_valid;
    logic [23:0]  aw_addr;                  // one word at a time
    logic         w_valid;
    logic [511:0] w_data;
  } axi_out_t;
  typedef struct packed {
    logic         ar_ready, r_valid, r_last;
    logic [511:0] r_data;
    logic         aw_ready, w_ready, b_valid;
  } axi_in_t;

  function automatic logic [7:0] clip8(input logic signed [15:0] x);
    clip8 = x < 0 ? 8'd0 : x > 255 ? 8'd255 : x[7:0];
  endfunction
endpackage
