// Lays the heat over the camera's picture. For each colour and each strength of heat a table says how much of the camera's
// picture stays (keep / 255) and how much light is added. So every fusion mode is only another table.
module fusion
  import goggle_pkg::*;
(
  input  logic            clk,
  input  logic            tab_we,
  input  logic [9:0]      tab_a,            // colour, heat
  input  logic [15:0]     tab_d,            // add, keep
  input  logic            i_valid,
  input  logic [1:0]      i_c,
  input  logic [8:0]      i_g,
  input  logic [7:0][7:0] i_px, i_heat,
  output logic            o_valid,          // five clocks later
  output logic [1:0]      o_c,
  output logic [8:0]      o_g,
  output logic [7:0][7:0] o_px
);
  logic [7:0][7:0] px3;
  delay #(.W(64), .N(3)) hold_px (.clk, .d(i_px), .q(px3));
  delay #(.W(12), .N(5)) hold_g (.clk, .d({i_valid, i_c, i_g}), .q({o_valid, o_c, o_g}));
  for (genvar k = 0; k < 8; k += 2) begin : pair
    logic [1:0][7:0]  keep, add, add3, add4;
    logic [1:0][8:0]  keep3;
    logic [1:0][16:0] part4;
    rom2 #(.W(16), .D(1024)) t (.clk, .we(tab_we), .wa(tab_a), .wd(tab_d),
      .a({i_c, i_heat[k]}), .b({i_c, i_heat[k+1]}), .qa({add[0], keep[0]}), .qb({add[1], keep[1]}));
    always_ff @(posedge clk) for (int i = 0; i < 2; i++) begin
      keep3[i]  <= {1'b0, keep[i]} + 9'd1;
      add3[i]   <= add[i];
      part4[i]  <= 17'(px3[k+i]) * 17'(keep3[i]) + 17'd128;
      add4[i]   <= add3[i];
      o_px[k+i] <= clip8(16'(part4[i][16:8]) + 16'(add4[i]));
    end
  end
endmodule
