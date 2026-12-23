// Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it.
package regs_pkg;
  typedef struct packed {
    logic [7:0] ctrl;
    logic [21:0] frame;
    logic [21:0] cam_at;
    logic [21:0] heat_at;
    logic [21:0] scr_left;
    logic [21:0] scr_right;
    logic [11:0] cam_row;
    logic [11:0] scr_row;
    logic [11:0] out_after;
    logic [11:0] black;
    logic [11:0] hot;
    logic [7:0] smooth;
    logic [11:0] gain;
    logic [15:0] plateau;
    logic [9:0] even;
    logic [15:0] agc_lo;
    logic [2:0] agc_shift;
    logic [7:0] limit;
    logic [10:0] reach_red;
    logic [10:0] reach_green;
    logic [10:0] reach_blue;
    logic [31:0] trim_left;
    logic [31:0] trim_right;
    logic [31:0] heat_left;
    logic [31:0] heat_right;
  } regs_t;

  localparam regs_t DEFAULTS = '{
    ctrl: 8'd0,
    frame: 22'd2475000,
    cam_at: 22'd0,
    heat_at: 22'd0,
    scr_left: 22'd0,
    scr_right: 22'd0,
    cam_row: 12'd1100,
    scr_row: 12'd1387,
    out_after: 12'd850,
    black: 12'd200,
    hot: 12'd64,
    smooth: 8'd0,
    gain: 12'd256,
    plateau: 16'd300,
    even: 10'd400,
    agc_lo: 16'd0,
    agc_shift: 3'd2,
    limit: 8'd200,
    reach_red: 11'd1250,
    reach_green: 11'd1240,
    reach_blue: 11'd1230,
    trim_left: 32'd0,
    trim_right: 32'd0,
    heat_left: 32'd0,
    heat_right: 32'd0
  };

  localparam logic [15:0] A_CTRL = 16'h00;
  localparam logic [15:0] A_FRAME = 16'h01;
  localparam logic [15:0] A_CAM_AT = 16'h02;
  localparam logic [15:0] A_HEAT_AT = 16'h03;
  localparam logic [15:0] A_SCR_LEFT = 16'h04;
  localparam logic [15:0] A_SCR_RIGHT = 16'h05;
  localparam logic [15:0] A_CAM_ROW = 16'h06;
  localparam logic [15:0] A_SCR_ROW = 16'h07;
  localparam logic [15:0] A_OUT_AFTER = 16'h08;
  localparam logic [15:0] A_BLACK = 16'h09;
  localparam logic [15:0] A_HOT = 16'h0a;
  localparam logic [15:0] A_SMOOTH = 16'h0b;
  localparam logic [15:0] A_GAIN = 16'h0c;
  localparam logic [15:0] A_PLATEAU = 16'h0d;
  localparam logic [15:0] A_EVEN = 16'h18;
  localparam logic [15:0] A_AGC_LO = 16'h0e;
  localparam logic [15:0] A_AGC_SHIFT = 16'h0f;
  localparam logic [15:0] A_LIMIT = 16'h10;
  localparam logic [15:0] A_REACH_RED = 16'h15;
  localparam logic [15:0] A_REACH_GREEN = 16'h16;
  localparam logic [15:0] A_REACH_BLUE = 16'h17;
  localparam logic [15:0] A_TRIM_LEFT = 16'h11;
  localparam logic [15:0] A_TRIM_RIGHT = 16'h12;
  localparam logic [15:0] A_HEAT_LEFT = 16'h13;
  localparam logic [15:0] A_HEAT_RIGHT = 16'h14;

  localparam logic [15:0] S_FRAMES = 16'h00;
  localparam logic [15:0] S_LATE = 16'h01;
  localparam logic [15:0] S_ALIVE = 16'h02;
  localparam logic [15:0] S_NAME = 16'h03;
  localparam logic [15:0] S_LIGHT_LEFT = 16'h04;
  localparam logic [15:0] S_LIGHT_RIGHT = 16'h05;

  localparam logic [3:0] T_LENS = 4'd1;
  localparam logic [3:0] T_STORE = 4'd2;
  localparam logic [3:0] T_TONE = 4'd3;
  localparam logic [3:0] T_FUSION = 4'd4;
  localparam logic [3:0] T_HEAT = 4'd5;

  function automatic regs_t put(input regs_t old, input logic [15:0] a, input logic [31:0] d);
    put = old;
    case (a)
      A_CTRL: put.ctrl = d[7:0];
      A_FRAME: put.frame = d[21:0];
      A_CAM_AT: put.cam_at = d[21:0];
      A_HEAT_AT: put.heat_at = d[21:0];
      A_SCR_LEFT: put.scr_left = d[21:0];
      A_SCR_RIGHT: put.scr_right = d[21:0];
      A_CAM_ROW: put.cam_row = d[11:0];
      A_SCR_ROW: put.scr_row = d[11:0];
      A_OUT_AFTER: put.out_after = d[11:0];
      A_BLACK: put.black = d[11:0];
      A_HOT: put.hot = d[11:0];
      A_SMOOTH: put.smooth = d[7:0];
      A_GAIN: put.gain = d[11:0];
      A_PLATEAU: put.plateau = d[15:0];
      A_EVEN: put.even = d[9:0];
      A_AGC_LO: put.agc_lo = d[15:0];
      A_AGC_SHIFT: put.agc_shift = d[2:0];
      A_LIMIT: put.limit = d[7:0];
      A_REACH_RED: put.reach_red = d[10:0];
      A_REACH_GREEN: put.reach_green = d[10:0];
      A_REACH_BLUE: put.reach_blue = d[10:0];
      A_TRIM_LEFT: put.trim_left = d[31:0];
      A_TRIM_RIGHT: put.trim_right = d[31:0];
      A_HEAT_LEFT: put.heat_left = d[31:0];
      A_HEAT_RIGHT: put.heat_right = d[31:0];
      default: ;
    endcase
  endfunction
endpackage
