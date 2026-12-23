// A table with two readers. It is written now and then, through the first reader's port.
module rom2 #(parameter int W = 16, parameter int D = 1024, parameter int A = $clog2(D)) (
  input  logic         clk, we,
  input  logic [A-1:0] wa, a, b,
  input  logic [W-1:0] wd,
  output logic [W-1:0] qa, qb
);
  ram2 #(.W(W), .D(D)) r (.clk, .ce(1'b1), .we, .a(we ? wa : a), .b, .wd, .qa, .qb);
endmodule
