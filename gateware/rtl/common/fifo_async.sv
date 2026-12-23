// Carries words from one clock to another. Sixteen deep, pointers in Gray code.
module fifo_async #(parameter int W = 18) (
  input  logic         wclk, we,
  input  logic [W-1:0] wd,
  input  logic         rclk, rrst, re,
  output logic         some,              // there is a word on rd
  output logic [W-1:0] rd
);
  logic [W-1:0] mem [0:15];
  logic [4:0] wp = '0, wg = '0, wg1 = '0, wg2 = '0, rp;
  logic [4:0] wnext;
  assign wnext = wp + 5'd1;
  always_ff @(posedge wclk) if (we) begin
    mem[wp[3:0]] <= wd;
    wp <= wnext;
    wg <= wnext ^ (wnext >> 1);
  end
  always_ff @(posedge rclk) begin
    wg1 <= wg;
    wg2 <= wg1;
    if (rrst) rp <= wg2 ^ (wg2 >> 1) ^ (wg2 >> 2) ^ (wg2 >> 3) ^ (wg2 >> 4);   // drop what is in it
    else if (re && some) rp <= rp + 5'd1;
  end
  assign some = !rrst && wg2 != (rp ^ (rp >> 1));
  assign rd   = mem[rp[3:0]];
endmodule
