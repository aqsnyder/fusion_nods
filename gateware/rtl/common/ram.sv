// Memory with one write port and one read port. Two clocks from address to data: the block's own output register is used.
module ram #(parameter int W = 20, parameter int D = 512, parameter int A = $clog2(D)) (
  input  logic         wclk, we,
  input  logic [A-1:0] wa,
  input  logic [W-1:0] wd,
  input  logic         rclk, re,           // while re is low, the data stand still
  input  logic [A-1:0] ra,
  output logic [W-1:0] rd
);
  logic [W-1:0] mem [0:D-1];
  logic [W-1:0] q;
`ifdef VERILATOR
  // What a memory block holds when the chip has loaded is anything at all, and no reset clears it (Efinix's guide to resets, AN 046)
  initial begin
    for (int i = 0; i < D; i++) for (int b = 0; b < W; b++) mem[i][b] = 1'($urandom);
    {q, rd} = {mem[0], mem[D-1]};
  end
`endif
  always_ff @(posedge wclk) if (we) mem[wa] <= wd;
  always_ff @(posedge rclk) if (re) begin
    q  <= mem[ra];
    rd <= q;
  end
endmodule

// Memory with two read ports. The first one is also the write port: while it writes, it doesn't read.
module ram2 #(parameter int W = 8, parameter int D = 2048, parameter int A = $clog2(D)) (
  input  logic         clk, ce, we,
  input  logic [A-1:0] a, b,
  input  logic [W-1:0] wd,
  output logic [W-1:0] qa, qb
);
  logic [W-1:0] mem [0:D-1];
  logic [W-1:0] ma, mb;
`ifdef VERILATOR
  // What a memory block holds when the chip has loaded is anything at all, and no reset clears it (Efinix's guide to resets, AN 046)
  initial begin
    for (int i = 0; i < D; i++) for (int b = 0; b < W; b++) mem[i][b] = 1'($urandom);
    {ma, mb, qa, qb} = {mem[0], mem[1], mem[D-2], mem[D-1]};
  end
`endif
  always_ff @(posedge clk) if (we) mem[a] <= wd; else if (ce) ma <= mem[a];
  always_ff @(posedge clk) if (ce) mb <= mem[b];
  always_ff @(posedge clk) if (ce) begin qa <= ma; qb <= mb; end
endmodule
