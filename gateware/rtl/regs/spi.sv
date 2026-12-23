// The microcontroller's way in: SPI mode 0, at most a sixth of the main clock. While chip select is low: a word of 32 bits whose
// lower 20 are the address and whose top bit asks to read, then any number of data words for this address and the ones after it.
module spi (
  input  logic        clk, rst,
  input  logic        sck, cs_n, mosi,
  output logic        miso,
  output logic        we,
  output logic [19:0] a,
  output logic [31:0] d,
  input  logic [31:0] q                     // what stands at `a`, for reading
);
  logic [2:0]  sck_s, cs_s;
  logic [1:0]  mosi_s;
  logic [4:0]  n;
  logic [30:0] in;
  logic [31:0] out;
  logic        addressed, reading, step;
  assign miso = out[31];
  always_ff @(posedge clk) begin
    sck_s  <= {sck_s[1:0], sck};
    cs_s   <= {cs_s[1:0], cs_n};
    mosi_s <= {mosi_s[0], mosi};
    we     <= 1'b0;
    step   <= we;
    if (rst || cs_s[2]) begin
      n         <= '0;
      addressed <= 1'b0;
      reading   <= 1'b0;
    end else begin
      if (step) a <= a + 20'd1;             // after a word was written
      if (sck_s[2:1] == 2'b01) begin
        n  <= n + 5'd1;
        in <= {in[29:0], mosi_s[1]};
        if (n == 5'd31) begin
          if (!addressed) begin
            addressed <= 1'b1;
            reading   <= in[30];
            a         <= {in[18:0], mosi_s[1]};
          end else if (reading) a <= a + 20'd1;
          else begin
            we <= 1'b1;
            d  <= {in, mosi_s[1]};
          end
        end
      end
      if (sck_s[2:1] == 2'b10) out <= n == 0 ? q : out << 1;
    end
  end
endmodule
