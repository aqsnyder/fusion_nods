// The slow lines to the cameras and the screens: one I2C master with four buses, for the left and the right camera and the left and the
// right screen. The microcontroller puts bytes into a queue, each with the buses that it goes to. So one message can tell both cameras
// a new exposure, and it reaches them in the same picture.
//
// A word of the queue: bits 15 to 12 the buses, 11 begins with a start, 10 ends with a stop, 9 reads a byte, 8 declines more of them (for
// the last one that is read), 7 to 0 the byte to send. A word that comes while 512 wait is lost.
module i2c (
  input  logic            clk, rst,
  input  logic [9:0]      quarter,          // clocks in a quarter of a bit, less one
  input  logic            put,
  input  logic [15:0]     word,
  input  logic [3:0]      on,               // buses whose other end has power. The others are left alone
  input  logic [3:0]      hush,             // buses on which no message may begin just now. One that has begun goes on
  input  logic [3:0]      scl, sda,         // how the lines stand
  output logic [3:0]      scl_low, sda_low, // pull them down
  output logic [9:0]      waiting,          // words that are not done yet
  output logic [3:0][7:0] refused,          // bytes that nobody acknowledged, counted for each bus
  output logic [31:0]     got               // the last four bytes that were read, the newest in the lower bits
);
  logic [8:0]  w, r;
  logic [15:0] q;
  logic        take, done;
  assign take = put && !waiting[9];
  ram #(.W(16), .D(512)) queue (.wclk(clk), .we(take), .wa(w), .wd(word), .rclk(clk), .re(1'b1), .ra(r), .rd(q));

  logic [3:0]  buses, talk, scl1, scl2, sda1, sda2;
  logic        stop, read, last;
  logic [7:0]  sent;
  logic        busy, mid;                   // a word is under way; between start and stop the clock line stays low
  logic [1:0]  settled;                     // clocks since the queue's memory was asked
  logic [3:0]  n;                           // 0 the start, 1 to 8 the byte, 9 its acknowledgement, 10 the stop
  logic [1:0]  p;                           // which quarter: clock low, high, high, low
  logic [9:0]  c;
  logic [15:0] patience;                    // a device may hold the clock down, but not for ever
  logic        held, next;
  assign talk = buses & on;
  assign held = p == 2'd1 && |(talk & ~scl2) && !(&patience);
  assign next = busy && !held && c == quarter;
  assign done = next && p == 2'd3 && (n == 4'd10 || (n == 4'd9 && !stop));

  logic scl_now, sda_now;
  always_comb begin
    case (n)
      4'd0:    {scl_now, sda_now} = {p == 2'd0 ? mid : p == 2'd3, p[1]};
      4'd9:    {scl_now, sda_now} = {p == 2'd0 || p == 2'd3, read && !last};
      4'd10:   {scl_now, sda_now} = {p == 2'd0, !p[1]};
      default: {scl_now, sda_now} = {p == 2'd0 || p == 2'd3, !read && !sent[7]};
    endcase
  end

  always_ff @(posedge clk) begin
    {scl2, scl1} <= {scl1, scl};
    {sda2, sda1} <= {sda1, sda};
    scl_low <= talk & {4{busy ? scl_now : mid}};
    sda_low <= talk & {4{busy && sda_now}};
    if (rst) begin
      {w, r, waiting, settled, n, p, c, buses, refused, got} <= '0;
      {busy, mid} <= '0;
    end else begin
      if (take) w <= w + 9'd1;
      if (take != done) waiting <= take ? waiting + 10'd1 : waiting - 10'd1;
      if (busy || waiting == 0) settled <= '0;
      else if (settled != 2'd3) settled <= settled + 2'd1;
      else if (mid || (q[15:12] & hush) == 0) begin
        busy <= 1'b1;
        n    <= {3'd0, !q[11]};
        p    <= '0;
        c    <= '0;
        {buses, stop, read, last, sent} <= {q[15:12], q[10:0]};
      end
      if (p != 2'd1) patience <= '0;
      else if (held) patience <= patience + 16'd1;
      if (busy && !held) c <= c + 10'd1;
      if (next) begin
        c <= '0;
        p <= p + 2'd1;
        if (p == 2'd1) begin                // the middle of the clock's high half
          if (n == 4'd9 && !read) for (int b = 0; b < 4; b++) if (buses[b] && (sda2[b] || !on[b])) refused[b] <= refused[b] + 8'd1;
          if (n >= 4'd1 && n <= 4'd8 && read) got <= {got[30:0], &(sda2 | ~talk)};
        end
        if (p == 2'd3) begin
          mid <= n != 4'd10;
          n   <= n + 4'd1;
          if (n != 4'd0) sent <= {sent[6:0], 1'b0};
        end
      end
      if (done) begin
        busy <= 1'b0;
        r    <= r + 9'd1;
      end
    end
  end
endmodule
