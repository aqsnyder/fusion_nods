// Made by gateware/regs/make.py from registers.csv, status.csv and tables.csv. Don't edit it.
package regs_pkg;
  typedef struct packed {
    logic [8:0] ctrl;
    logic [21:0] frame;
    logic [21:0] cam_at;
    logic [21:0] heat_at;
    logic [21:0] scr_left;
    logic [21:0] scr_right;
    logic [11:0] cam_row;
    logic [11:0] cam_rows;
    logic [9:0] cam_skip;
    logic [11:0] scr_row;
    logic [7:0] scr_skip;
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
    logic [0:0] core_320;
    logic [10:0] reach_red;
    logic [10:0] reach_green;
    logic [10:0] reach_blue;
    logic [31:0] trim_left;
    logic [31:0] trim_right;
    logic [31:0] heat_left;
    logic [31:0] heat_right;
    logic [4:0] nr_most;
    logic [11:0] nr_time_shot;
    logic [17:0] nr_time_read;
    logic [7:0] nr_space_shot;
    logic [11:0] nr_space_read;
    logic [1:0] nr_lift;
    logic [7:0] sign_light;
    logic [25:0] sign_a;
    logic [31:0] sign_a_left;
    logic [31:0] sign_a_right;
    logic [25:0] sign_b;
    logic [31:0] sign_b_left;
    logic [31:0] sign_b_right;
    logic [6:0] lines;
    logic [24:0] cam_wait;
    logic [21:0] irq_at;
    logic [21:0] lamp_every;
    logic [21:0] flood_on;
    logic [21:0] spot_on;
    logic [9:0] i2c_quarter;
    logic [4:0] hold;
  } regs_t;

  localparam regs_t DEFAULTS = '{
    ctrl: 9'd0,
    frame: 22'd2475000,
    cam_at: 22'd0,
    heat_at: 22'd0,
    scr_left: 22'd0,
    scr_right: 22'd0,
    cam_row: 12'd1100,
    cam_rows: 12'd2160,
    cam_skip: 10'd555,
    scr_row: 12'd1387,
    scr_skip: 8'd0,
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
    core_320: 1'd0,
    reach_red: 11'd1250,
    reach_green: 11'd1240,
    reach_blue: 11'd1230,
    trim_left: 32'd0,
    trim_right: 32'd0,
    heat_left: 32'd0,
    heat_right: 32'd0,
    nr_most: 5'd16,
    nr_time_shot: 12'd1200,
    nr_time_read: 18'd37632,
    nr_space_shot: 8'd128,
    nr_space_read: 12'd502,
    nr_lift: 2'd2,
    sign_light: 8'd60,
    sign_a: 26'd0,
    sign_a_left: 32'd0,
    sign_a_right: 32'd0,
    sign_b: 26'd0,
    sign_b_left: 32'd0,
    sign_b_right: 32'd0,
    lines: 7'd0,
    cam_wait: 25'd16335000,
    irq_at: 22'd0,
    lamp_every: 22'd99000,
    flood_on: 22'd0,
    spot_on: 22'd0,
    i2c_quarter: 10'd103,
    hold: 5'd0
  };

  localparam logic [15:0] A_CTRL = 16'h00;
  localparam logic [15:0] A_FRAME = 16'h01;
  localparam logic [15:0] A_CAM_AT = 16'h02;
  localparam logic [15:0] A_HEAT_AT = 16'h03;
  localparam logic [15:0] A_SCR_LEFT = 16'h04;
  localparam logic [15:0] A_SCR_RIGHT = 16'h05;
  localparam logic [15:0] A_CAM_ROW = 16'h06;
  localparam logic [15:0] A_CAM_ROWS = 16'h2e;
  localparam logic [15:0] A_CAM_SKIP = 16'h30;
  localparam logic [15:0] A_SCR_ROW = 16'h07;
  localparam logic [15:0] A_SCR_SKIP = 16'h2f;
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
  localparam logic [15:0] A_CORE_320 = 16'h31;
  localparam logic [15:0] A_REACH_RED = 16'h15;
  localparam logic [15:0] A_REACH_GREEN = 16'h16;
  localparam logic [15:0] A_REACH_BLUE = 16'h17;
  localparam logic [15:0] A_TRIM_LEFT = 16'h11;
  localparam logic [15:0] A_TRIM_RIGHT = 16'h12;
  localparam logic [15:0] A_HEAT_LEFT = 16'h13;
  localparam logic [15:0] A_HEAT_RIGHT = 16'h14;
  localparam logic [15:0] A_NR_MOST = 16'h19;
  localparam logic [15:0] A_NR_TIME_SHOT = 16'h1a;
  localparam logic [15:0] A_NR_TIME_READ = 16'h1b;
  localparam logic [15:0] A_NR_SPACE_SHOT = 16'h1c;
  localparam logic [15:0] A_NR_SPACE_READ = 16'h1d;
  localparam logic [15:0] A_NR_LIFT = 16'h1e;
  localparam logic [15:0] A_SIGN_LIGHT = 16'h1f;
  localparam logic [15:0] A_SIGN_A = 16'h20;
  localparam logic [15:0] A_SIGN_A_LEFT = 16'h21;
  localparam logic [15:0] A_SIGN_A_RIGHT = 16'h22;
  localparam logic [15:0] A_SIGN_B = 16'h23;
  localparam logic [15:0] A_SIGN_B_LEFT = 16'h24;
  localparam logic [15:0] A_SIGN_B_RIGHT = 16'h25;
  localparam logic [15:0] A_LINES = 16'h26;
  localparam logic [15:0] A_CAM_WAIT = 16'h27;
  localparam logic [15:0] A_IRQ_AT = 16'h28;
  localparam logic [15:0] A_LAMP_EVERY = 16'h29;
  localparam logic [15:0] A_FLOOD_ON = 16'h2a;
  localparam logic [15:0] A_SPOT_ON = 16'h2b;
  localparam logic [15:0] A_I2C_QUARTER = 16'h2c;
  localparam logic [15:0] A_HOLD = 16'h2d;

  localparam logic [15:0] S_FRAMES = 16'h00;
  localparam logic [15:0] S_LATE = 16'h01;
  localparam logic [15:0] S_ALIVE = 16'h02;
  localparam logic [15:0] S_NAME = 16'h03;
  localparam logic [15:0] S_LIGHT_LEFT = 16'h04;
  localparam logic [15:0] S_LIGHT_RIGHT = 16'h05;
  localparam logic [15:0] S_PICTURE = 16'h06;
  localparam logic [15:0] S_NR_STATE = 16'h07;
  localparam logic [15:0] S_I2C_WAITING = 16'h08;
  localparam logic [15:0] S_I2C_READ = 16'h09;
  localparam logic [15:0] S_I2C_REFUSED = 16'h0a;
  localparam logic [15:0] S_SENT_LEFT = 16'h0b;
  localparam logic [15:0] S_SENT_RIGHT = 16'h0c;
  localparam logic [15:0] S_TAKEN_LEFT = 16'h0d;
  localparam logic [15:0] S_TAKEN_RIGHT = 16'h0e;
  localparam logic [15:0] S_CORE_SENT = 16'h0f;

  localparam logic [3:0] T_LENS = 4'd1;
  localparam logic [3:0] T_STORE = 4'd2;
  localparam logic [3:0] T_TONE = 4'd3;
  localparam logic [3:0] T_FUSION = 4'd4;
  localparam logic [3:0] T_HEAT = 4'd5;
  localparam logic [3:0] T_SHIFT = 4'd6;
  localparam logic [3:0] T_BAD = 4'd7;
  localparam logic [3:0] T_SIGNS = 4'd8;
  localparam logic [3:0] T_I2C = 4'd9;

  function automatic regs_t put(input regs_t old, input logic [15:0] a, input logic [31:0] d);
    put = old;
    case (a)
      A_CTRL: put.ctrl = d[8:0];
      A_FRAME: put.frame = d[21:0];
      A_CAM_AT: put.cam_at = d[21:0];
      A_HEAT_AT: put.heat_at = d[21:0];
      A_SCR_LEFT: put.scr_left = d[21:0];
      A_SCR_RIGHT: put.scr_right = d[21:0];
      A_CAM_ROW: put.cam_row = d[11:0];
      A_CAM_ROWS: put.cam_rows = d[11:0];
      A_CAM_SKIP: put.cam_skip = d[9:0];
      A_SCR_ROW: put.scr_row = d[11:0];
      A_SCR_SKIP: put.scr_skip = d[7:0];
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
      A_CORE_320: put.core_320 = d[0:0];
      A_REACH_RED: put.reach_red = d[10:0];
      A_REACH_GREEN: put.reach_green = d[10:0];
      A_REACH_BLUE: put.reach_blue = d[10:0];
      A_TRIM_LEFT: put.trim_left = d[31:0];
      A_TRIM_RIGHT: put.trim_right = d[31:0];
      A_HEAT_LEFT: put.heat_left = d[31:0];
      A_HEAT_RIGHT: put.heat_right = d[31:0];
      A_NR_MOST: put.nr_most = d[4:0];
      A_NR_TIME_SHOT: put.nr_time_shot = d[11:0];
      A_NR_TIME_READ: put.nr_time_read = d[17:0];
      A_NR_SPACE_SHOT: put.nr_space_shot = d[7:0];
      A_NR_SPACE_READ: put.nr_space_read = d[11:0];
      A_NR_LIFT: put.nr_lift = d[1:0];
      A_SIGN_LIGHT: put.sign_light = d[7:0];
      A_SIGN_A: put.sign_a = d[25:0];
      A_SIGN_A_LEFT: put.sign_a_left = d[31:0];
      A_SIGN_A_RIGHT: put.sign_a_right = d[31:0];
      A_SIGN_B: put.sign_b = d[25:0];
      A_SIGN_B_LEFT: put.sign_b_left = d[31:0];
      A_SIGN_B_RIGHT: put.sign_b_right = d[31:0];
      A_LINES: put.lines = d[6:0];
      A_CAM_WAIT: put.cam_wait = d[24:0];
      A_IRQ_AT: put.irq_at = d[21:0];
      A_LAMP_EVERY: put.lamp_every = d[21:0];
      A_FLOOD_ON: put.flood_on = d[21:0];
      A_SPOT_ON: put.spot_on = d[21:0];
      A_I2C_QUARTER: put.i2c_quarter = d[9:0];
      A_HOLD: put.hold = d[4:0];
      default: ;
    endcase
  endfunction
endpackage
