// The first design (D-90): a small one of its own, which the FPGA always loads from the beginning of its flash. It never changes once the
// goggle is closed. For the microcontroller it does two things: it makes the FPGA load one of the two big designs that lie behind it in the
// flash, by Efinix's internal reconfiguration (AN 010), and it leads the SPI through to the flash, so that a new one can be written there. All
// pins that it doesn't name stay as they are while the FPGA loads, pulled up weakly, against which the boards hold every supply off.
//
// SPI mode 0, framed as in rtl/regs/spi.sv: a word of 32 bits whose lower 20 are the address and whose top bit asks to read, then data:
//
//   0x00003          reads "FIRS", where the big design says "FNOD"
//   0x00007          reads 1 if a big design was asked for and couldn't be loaded
//   0x00010          takes "LOA" and a byte, 1 or 2: load that design, as soon as chip select is high
//   0x40000 to ...3  what follows goes to the flash as it is, after 0 to 3 bytes that are left out. So a command of any length fills whole words
//
// Everything but the last step runs on the SPI's own clock, which may be 5.3 MHz: to the flash and back it is one way through the chip.
module first (
  input  logic       clk,                   // 27 MHz, as it comes from the oscillator
  input  logic       sck, cs_n, mosi,       // the microcontroller
  output logic       miso,
  output logic       flash_cs_n, flash_sck, flash_mosi,         // SSL_N, CCK and CDI0. CDI2 and CDI3 stay pulled up
  input  logic       flash_miso,            // CDI1
  output logic [1:0] pick,                  // internal reconfiguration: CBSEL,
  output logic       enable, go,            // ENA and CONFIG,
  input  logic       failed                 // and ERROR
);
  localparam logic [31:0] NAME = "FIRS";
  localparam logic [23:0] LOAD = "LOA";

  logic [4:0]  n;                           // bits of this word
  logic [30:0] in;
  logic [31:0] out, order;
  logic [19:0] a;
  logic        addressed, reading, through, open;
  wire  [31:0] now = {in, mosi};
  wire         last = n == 5'd31;

  always_ff @(posedge sck or posedge cs_n)
    if (cs_n) begin
      n         <= '0;
      addressed <= 1'b0;
    end else begin
      n         <= n + 5'd1;
      addressed <= addressed | last;
    end

  always_ff @(posedge sck) begin
    in <= now[30:0];
    if (last && !addressed) begin
      a       <= now[19:0];
      reading <= now[31];
      through <= now[19:2] == 18'h10000;
    end else if (last && !through) begin
      a <= a + 20'd1;
      if (!reading && a == 20'h00010) order <= now;
    end
  end

  // The flash is selected and let go while the clock is low
  always_ff @(negedge sck or posedge cs_n)
    if (cs_n) open <= 1'b0;
    else if (addressed && through && n == {a[1:0], 3'd0}) open <= 1'b1;
  assign flash_cs_n = ~open;
  assign flash_sck  = sck & open;
  assign flash_mosi = mosi;

  always_ff @(negedge sck) out <= n != 0 ? out << 1 : a[3:0] == 4'd3 ? NAME : a[3:0] == 4'd7 ? {31'd0, failed} : 32'd0;
  assign miso = open ? flash_miso : out[31];

  // `order` holds still while chip select is high. That it has to be one of two words out of 2^32 also keeps the FPGA from loading something
  // when nobody has asked, whatever the registers hold in the beginning
  logic [1:0] idle;
  logic [3:0] t;
  wire        asked = idle[1] && order[31:8] == LOAD && (order[7:0] == 8'd1 || order[7:0] == 8'd2);
  always_ff @(posedge clk or negedge cs_n)
    if (!cs_n) idle <= '0;
    else idle <= {idle[0], 1'b1};
  always_ff @(posedge clk) begin
    t      <= !asked ? '0 : t == '1 ? t : t + 4'd1;
    pick   <= order[1:0];
    enable <= asked && t >= 4'd4;           // then CBSEL has stood for a while, and is taken over again and again until ...
    go     <= asked && t == '1;             // ... CONFIG rises, and all of this ends
  end
endmodule
