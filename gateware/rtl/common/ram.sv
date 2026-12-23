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
  always_ff @(posedge clk) if (we) mem[a] <= wd; else if (ce) ma <= mem[a];
  always_ff @(posedge clk) if (ce) mb <= mem[b];
  always_ff @(posedge clk) if (ce) begin qa <= ma; qb <= mb; end
endmodule

// A table with two readers. It is written now and then, through the first reader's port.
module rom2 #(parameter int W = 16, parameter int D = 1024, parameter int A = $clog2(D)) (
  input  logic         clk, we,
  input  logic [A-1:0] wa, a, b,
  input  logic [W-1:0] wd,
  output logic [W-1:0] qa, qb
);
  ram2 #(.W(W), .D(D)) r (.clk, .ce(1'b1), .we, .a(we ? wa : a), .b, .wd, .qa, .qb);
endmodule
