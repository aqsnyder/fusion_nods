// The thermal picture from the core's pins to its 8 bits, alone.
module heat_bench (
  input  logic        clk, rst,
  input  logic        heat_clk, heat_vsync, heat_valid,
  input  logic [15:0] heat_data,
  input  logic        is_320,
  input  logic [15:0] plateau,
  input  logic [9:0]  even,
  output logic        ready, o_valid, o_first, o_row,
  output logic [7:0]  o_px
);
  logic        c_valid, c_first, c_row, g_valid, g_first, g_row, alive;
  logic [15:0] c_px;
  logic [7:0]  g_px;
  capture core (.pclk(heat_clk), .vsync(heat_vsync), .valid(heat_valid), .data(heat_data), .clk, .rst,
    .o_valid(c_valid), .o_first(c_first), .o_row(c_row), .o_px(c_px), .alive);
  agc spread (.clk, .rst, .plateau, .even, .fixed(1'b0), .lo(16'd0), .shift(3'd2), .alive, .is_320, .ready,
    .i_valid(c_valid), .i_first(c_first), .i_row(c_row), .i_px(c_px), .o_valid(g_valid), .o_first(g_first), .o_row(g_row), .o_px(g_px));
  fade edges (.clk, .rst, .is_320, .i_valid(g_valid), .i_first(g_first), .i_row(g_row), .i_px(g_px), .o_valid, .o_first, .o_row, .o_px);
endmodule
