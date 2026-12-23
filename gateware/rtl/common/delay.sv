// Holds a value back by N clocks. Its own module, because the Ti180 makes these from its shift-register cells.
module delay #(parameter int W = 1, parameter int N = 1) (
  input  logic         clk,
  input  logic [W-1:0] d,
  output logic [W-1:0] q
);
  logic [N-1:0][W-1:0] r;
  always_ff @(posedge clk) begin
    r[0] <= d;
    for (int i = 1; i < N; i++) r[i] <= r[i-1];
  end
  assign q = r[N-1];
endmodule

// The same, standing still while ce is low.
module delay_ce #(parameter int W = 1, parameter int N = 1) (
  input  logic         clk, ce,
  input  logic [W-1:0] d,
  output logic [W-1:0] q
);
  logic [N-1:0][W-1:0] r;
  always_ff @(posedge clk) if (ce) begin
    r[0] <= d;
    for (int i = 1; i < N; i++) r[i] <= r[i-1];
  end
  assign q = r[N-1];
endmodule
