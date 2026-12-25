// The FPGA without its picture: these stand in for the modules of the same names in gateware/rtl. What they take and give is the same, but no
// pixel goes through them, which makes the simulation about a hundred times faster. They keep the tables that the microcontroller writes, and
// rtl.hpp puts in what the picture path would have found out.
module eye
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst, we,
  input  logic [3:0]   block,
  input  logic [12:0]  a,
  input  logic [31:0]  d,
  input  regs_t        r,
  input  logic [31:0]  trim,
  input  logic [1:0][31:0] sign_place,
  input  logic         vs,
  input  logic [3:0]   picture,
  input  logic         sends,
  input  logic [1:0]   over,
  input  logic         cam_frame, cam_row, cam_valid,
  input  logic [47:0]  cam_px,
  input  logic         steady,
  output logic         row_frame, row_begins,
  output logic [11:0]  heat_at,
  output logic [7:0]   heat_word,
  input  logic [31:0]  heat,
  input  logic         prepare, draw, send,
  input  logic [10:0]  next, row, send_row,
  output logic         scr_valid,
  output logic [1:0][2:0][7:0] scr_px,
  output logic [30:0]  light,
  output logic         good, safe, late,
  output axi_out_t     mem_o,
  input  axi_in_t      mem_i,
  output logic         o_valid, o_ok,
  output logic [1:0]   o_c,
  output logic [8:0]   o_g
);
  logic [31:0] kept [16 * 8192]  /*verilator public_flat_rd*/;
  logic [30:0] bright            /*verilator public_flat_rw*/;
  logic        whole             /*verilator public_flat_rw*/;
  logic [8:0]  ctrl              /*verilator public_flat_rd*/;
  logic [11:0] gain              /*verilator public_flat_rd*/;
  logic [21:0] every             /*verilator public_flat_rd*/;
  logic [11:0] cam_every         /*verilator public_flat_rd*/;
  logic [11:0] rows              /*verilator public_flat_rd*/;
  logic [1:0]  lift              /*verilator public_flat_rd*/;
  logic [1:0]  exposed           /*verilator public_flat_rd*/;
  logic        lit               /*verilator public_flat_rd*/;
  logic        sent              /*verilator public_flat_rd*/;
  assign {ctrl, gain, lift, exposed, sent} = {r.ctrl, r.gain, r.nr_lift, over, sends};
  assign {every, cam_every, rows} = {r.frame, r.cam_row, r.cam_rows};
  assign lit = |{r.reach_red, r.reach_green, r.reach_blue};
  always_ff @(posedge clk) begin
    if (we) kept[{block, a}] <= d;
    good <= !rst && (vs ? safe : good);
  end
  assign {light, safe} = {bright, whole && steady};
  assign {row_frame, row_begins, heat_at, heat_word, scr_valid, scr_px, late, mem_o, o_valid, o_ok, o_c, o_g} = '0;
endmodule

module capture (
  input  logic        pclk, vsync, valid,
  input  logic [15:0] data,
  input  logic        clk, rst,
  output logic        o_valid, o_first, o_row,
  output logic [15:0] o_px,
  output logic        alive
);
  logic [11:0] rows /*verilator public_flat_rw*/;       // rtl.hpp: a picture with so many begins now. They follow each other without a pause
  logic [11:0] left;
  logic [21:0] quiet;
  always_ff @(posedge clk) begin
    o_first <= rows != 0;
    o_valid <= rows != 0 || left != 0;
    rows    <= '0;
    left    <= rst ? '0 : rows != 0 ? rows - 12'd1 : left - 12'(left != 0);
    quiet   <= rst ? '1 : rows != 0 ? '0 : quiet + 22'(!(&quiet));
  end
  assign {o_row, o_px, alive} = {o_valid, 16'd0, !(&quiet)};
endmodule

module agc (
  input  logic        clk, rst,
  input  logic [15:0] plateau,
  input  logic [9:0]  even,
  input  logic        fixed,
  input  logic [15:0] lo,
  input  logic [2:0]  shift,
  input  logic        alive, is_320,
  output logic        ready,
  input  logic        i_valid, i_first, i_row,
  input  logic [15:0] i_px,
  output logic        o_valid, o_first, o_row,
  output logic [7:0]  o_px
);
  assign {ready, o_valid, o_first, o_row, o_px} = '0;
endmodule

module fade (
  input  logic       clk, rst, is_320,
  input  logic       i_valid, i_first, i_row,
  input  logic [7:0] i_px,
  output logic       o_valid, o_first, o_row,
  output logic [7:0] o_px
);
  assign {o_valid, o_first, o_row, o_px} = '0;
endmodule

module heat_layer
  import goggle_pkg::*;
(
  input  logic          clk, rst,
  input  logic          tab_u, tab_v,
  input  logic [9:0]    tab_a,
  input  logic [19:0]   tab_d,
  input  logic signed [1:0][15:0] trim_u, trim_v,
  input  logic          on, is_320, outline,
  input  logic [7:0]    limit,
  input  logic          i_valid, i_first, i_row,
  input  logic [7:0]    i_px,
  input  logic [11:0]   cam_rows,
  input  logic          cam_frame, cam_row,
  input  logic [1:0][11:0] r_at,
  input  logic [1:0][7:0]  r_word,
  output logic [1:0][31:0] r_heat,
  output logic          late
);
  logic [19:0] kept [2048] /*verilator public_flat_rd*/;
  always_ff @(posedge clk) if (tab_u || tab_v) kept[{tab_a, tab_v}] <= tab_d;
  assign {r_heat, late} = '0;
endmodule
