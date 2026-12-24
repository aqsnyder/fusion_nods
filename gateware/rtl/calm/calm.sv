// Noise reduction over several pictures, for one eye at night, when the camera adds 2 x 2 pixels: up to 1082 rows of 1920. Every new pixel is
// laid on the average of the ones before it, which comes from the LPDDR4 (history.sv), from where the head's turn has moved it. Where the
// new picture differs by more than its noise explains, something has moved there and the average starts again. What is shown is then
// smoothed where it is flat (settle.sv). A row leaves four rows after it came, 0.06 ms. Same numbers as model/calm.py.
//
// The picture never waits for the memory. When that is late or gone, there is nothing to average with, and the picture is noisier.
//
// While the head holds still a camera may expose for two or four pictures. It sends nothing for the ones in between, and what is known so far
// is shown for them, moved to where the head has turned. A picture that was exposed for longer is brought down to the brightness of the others.
module calm
  import goggle_pkg::*, regs_pkg::*;
(
  input  logic         clk, rst,
  input  logic         on,                  // off: the picture passes through
  input  logic         vs,                  // a picture begins
  input  logic [3:0]   picture,             // its number, from the clock after vs on
  input  logic         sends,               // with vs: the camera sends it
  input  logic [1:0]   over,                // and has exposed for 1, 2 or 4 pictures: 0, 1, 2
  input  logic         steady,              // from its first row on: this picture is good enough to go back to
  input  regs_t        r,
  input  logic         tab_we,              // shifts, see history.sv
  input  logic [7:0]   tab_a,
  input  logic [19:0]  tab_d,

  input  logic         i_frame, i_row, i_valid,     // one row more above and below than the picture has, four pixels at a time
  input  logic [47:0]  i_px,
  output logic         o_frame, o_row, o_valid,
  output logic [47:0]  o_px,

  output logic         good, safe, late,    // there is a picture to average with; there will be one next time; a row of it came too late
  output axi_out_t     mem_o,
  input  axi_in_t      mem_i
);
  // One row is written while the one before it is worked on
  logic        bank, room, full;
  logic [8:0]  wa;
  logic [10:0] got;
  always_ff @(posedge clk) begin
    full <= 1'b0;
    if (rst || !on) begin
      bank <= 1'b0;
      room <= 1'b0;
    end else if (i_row) begin
      bank <= ~bank;
      room <= 1'b1;
      wa   <= '0;
      got  <= i_frame ? 11'd0 : got + 11'd1;
    end else if (i_valid && room) begin
      wa   <= wa + 9'd1;
      room <= wa != 9'(NIGHT_COLS / 4 - 1);
      full <= wa == 9'(NIGHT_COLS / 4 - 1);
    end
    if (vs && !sends) got <= '0;
  end

  // A picture without rows begins as long after vs as the first row of the last one that had some
  logic        dry, first;
  logic [1:0]  long;                        // for how many pictures that one was exposed: 0, 1, 2 for 1, 2, 4
  logic [21:0] age, came;
  always_ff @(posedge clk) begin
    age   <= vs ? '0 : age + 22'd1;
    first <= dry && age == came;
    if (rst) dry <= 1'b0;
    else if (vs) dry <= !sends;
    if (vs && sends) long <= over;
    if (full && got == 0) came <= age;
  end

  // A pass for every row, as soon as it is there: k is the row, c the column. After the last row four more at the same pace, for the
  // rows still under way. When no rows come, all of them at that pace
  logic        run, start, go, from, alone;
  logic [10:0] k, next, c, rows;
  logic [12:0] since;
  assign start = full || first || (alone && since == {r.cam_row, 1'b0} - 13'd1);
  assign next  = full || first ? got : k + 11'd1;
  always_ff @(posedge clk) begin
    rows  <= r.cam_rows[11:1] + 11'd2;      // one row more above and below than the picture has
    alone <= run && (dry || k + 11'd1 >= rows) && k < rows + 11'd3;
    since <= start ? '0 : since + 13'd1;
    if (rst || !on || (i_row && i_frame)) {run, go} <= '0;
    else if (start) begin
      {run, go} <= '1;
      k    <= next;
      from <= bank;
      c    <= '0;
    end else if (go) begin
      c  <= c + 11'd1;
      go <= c != 11'(NIGHT_COLS - 1);
    end
  end

  // What a longer exposure makes of the registers: twice the light has twice its own noise and, once it is brought down again, half of it
  logic [13:0] lay;                         // to be added to a pixel before it is halved, once or twice, so that black stays where it is
  logic [11:0] time_shot, space_read;
  logic [17:0] time_read;
  logic [7:0]  space_shot;
  always_ff @(posedge clk) begin
    lay        <= long[1] ? 14'(r.black) + {1'b0, r.black, 1'b0} + 14'd2 : long[0] ? 14'(r.black) + 14'd1 : '0;
    time_shot  <= r.nr_time_shot >> long;
    time_read  <= r.nr_time_read >> {long, 1'b0};
    space_shot <= r.nr_space_shot >> long;
    space_read <= r.nr_space_read >> {long, 1'b0};
  end

  // 7: the new pixel and what is known of it. The number of a signal says how many clocks after c it stands there
  logic        in2, in4, in5, in6, in7;
  logic [10:0] c2, c4, c5, c6, c7;
  logic [47:0] four4;
  logic [11:0] x5, x7;
  logic [13:0] x6;
  logic [15:0] old7;
  delay #(.W(12), .N(2)) hold2 (.clk, .d({go, c}), .q({in2, c2}));
  delay #(.W(12), .N(2)) hold4 (.clk, .d({in2, c2}), .q({in4, c4}));
  ram #(.W(48), .D(1024)) row_ram (.wclk(clk), .we(i_valid && room), .wa({bank, wa}), .wd(i_px), .rclk(clk), .re(1'b1), .ra({from, c2[10:2]}), .rd(four4));
  always_ff @(posedge clk) begin
    {in5, c5} <= {in4, c4};
    {in6, c6} <= {in5, c5};
    {in7, c7} <= {in6, c6};
    x5 <= four4[12*c4[1:0] +: 12];
    x6 <= 14'(x5) + lay;
    x7 <= dry ? r.black : long[1] ? x6[13:2] : long[0] ? x6[12:1] : x6[11:0];
  end
  logic        keep_valid, worth;           // this row is wanted for the next picture
  logic [15:0] kept;
  always_ff @(posedge clk) worth <= k < rows + 11'd2;
  history past (.clk, .rst, .on, .steady, .rows, .vs, .picture, .tab_we, .tab_a, .tab_d, .start, .next, .k, .c, .old7,
    .keep_valid(keep_valid && worth), .keep(kept), .good, .safe, .late, .mem_o, .mem_i);

  // The four rows before it at the same column. Of the last two: count, average, new pixel. Of the two before them the difference
  typedef struct packed {
    logic [3:0]  n;
    logic [11:0] y, x;
  } pixel_t;
  function automatic logic signed [11:0] off(input pixel_t p);          // how far the new pixel lies from the average
    logic signed [12:0] d;
    d   = signed'({1'b0, p.x}) - signed'({1'b0, p.y});
    off = d[12] == d[11] ? d[11:0] : {d[12], {11{!d[12]}}};             // -2048 to 2047
  endfunction
  pixel_t             p0, p1, p2, m1, m2;
  logic signed [11:0] m3, m4;
  logic [4:0]         there;                // are the row itself and the ones 1, 2, 3 and 4 above it in the picture
  always_ff @(posedge clk) there <= {k >= 11'd4, k >= 11'd3, k >= 11'd2, k >= 11'd1, k < rows};
  always_comb begin
    p0 = '0;
    if (there[0]) p0 = {old7[15:12] != 0 ? old7 : {4'd0, x7}, x7};
    p1 = there[1] ? m1 : '0;
    p2 = there[2] ? m2 : '0;
  end
  ram #(.W(80), .D(2048)) rows_ram (.wclk(clk), .we(in7), .wa(c7), .wd({m3, off(m2), m1, p0}), .rclk(clk), .re(1'b1), .ra(c5), .rd({m4, m3, m2, m1}));

  // 8 to 10: their differences added up over five rows. 11 to 13: over five columns
  logic signed [11:0] a8, b8, c8, d8, e8, e9;
  logic signed [12:0] a9, b9;
  logic signed [14:0] s10, t0, t1, t2, t3, t4, e12;
  logic signed [15:0] a12, b12;
  logic signed [17:0] s13;
  always_ff @(posedge clk) begin
    a8  <= in7 ? off(p0) : '0;
    b8  <= in7 ? off(p1) : '0;
    c8  <= in7 ? off(p2) : '0;
    d8  <= in7 && there[3] ? m3 : '0;
    e8  <= in7 && there[4] ? m4 : '0;
    a9  <= 13'(a8) + 13'(b8);
    b9  <= 13'(c8) + 13'(d8);
    e9  <= e8;
    s10 <= 15'(a9) + 15'(b9) + 15'(e9);
    {t0, t1, t2, t3, t4} <= {s10, t0, t1, t2, t3};
    a12 <= 16'(t0) + 16'(t1);
    b12 <= 16'(t2) + 16'(t3);
    e12 <= t4;
    s13 <= 18'(a12) + 18'(b12) + 18'(e12);
  end

  // From here on for the pixel in the middle, which came two columns before the last of the five. 16: the square of the sum, and what
  // noise makes of it: three times 5 x 5 pixels' variance, more while the average is young
  pixel_t             q11;
  logic [11:0]        dark12;
  logic [23:0]        w13;
  logic [24:0]        w14;
  logic [25:0]        w15, w16;
  logic [27:0]        three16;
  logic [28:0]        five16;
  logic signed [35:0] sq16;
  logic [3:0]         n12, n14, n16;
  delay #(.W(28), .N(4)) hold11 (.clk, .d(p2), .q(q11));
  delay #(.W(4), .N(2)) hold14 (.clk, .d(n12), .q(n14));
  delay #(.W(4), .N(2)) hold16 (.clk, .d(n14), .q(n16));
  always_ff @(posedge clk) begin
    n12     <= q11.n;
    dark12  <= q11.y > r.black ? q11.y - r.black : '0;
    w13     <= dark12 * time_shot;
    w14     <= 25'(w13) + 25'(time_read);
    w15     <= 26'(w14) + (n14 == 4'd1 ? 26'(w14) : n14 == 4'd2 ? 26'(w14[24:1]) : n14 == 4'd3 || n14 == 4'd4 ? 26'(w14[24:2]) : 26'd0);
    w16     <= w15;
    three16 <= 28'(w15) + {1'b0, w15, 1'b0};
    five16  <= 29'(w15) + {1'b0, w15, 2'b0};
    sq16    <= s13 * s13;                   // s13 stands at 15 for the pixel in the middle
  end

  // 17: does it stand out by 6, 9, 12 or 15 times the variance? For each of them a quarter less of the pictures before counts. 18: so many
  // pictures count from now on. 21: the new average. Without a new picture nothing stands out, and everything stays
  logic [3:0]         out17, n17, most17, keep17;
  logic [4:0]         n18, n19, n21;
  logic [8:0]         share19;
  logic signed [12:0] d12, d19;
  logic signed [22:0] p20;
  logic [11:0]        y12, y20, y21;
  logic               valid19, valid21;
  assign keep17 = out17[3] ? 4'd0 : out17[2] ? n17 >> 2 : out17[1] ? n17 >> 1 : out17[0] ? most17 : n17;
  delay #(.W(13), .N(7)) hold19 (.clk, .d(d12), .q(d19));
  delay #(.W(12), .N(8)) hold20 (.clk, .d(y12), .q(y20));
  delay #(.W(5), .N(2)) hold21 (.clk, .d(n19), .q(n21));
  delay #(.W(1), .N(12)) mid19 (.clk, .d(in7 && there[2]), .q(valid19));
  delay #(.W(1), .N(2)) mid21 (.clk, .d(valid19), .q(valid21));
  always_ff @(posedge clk) begin
    d12     <= dry ? '0 : signed'({1'b0, q11.x}) - signed'({1'b0, q11.y});
    y12     <= q11.y;
    out17   <= dry ? '0 : {sq16 > 36'(five16), sq16 > {8'd0, w16, 2'd0}, sq16 > 36'(three16), sq16 > {9'd0, w16, 1'd0}};
    n17     <= n16;
    most17  <= 4'((6'(n16) + {1'b0, n16, 1'b0}) >> 2);
    n18     <= {1'b0, keep17} >= r.nr_most ? r.nr_most : keep17 + 5'(!dry);
    n19     <= n18;
    share19 <= SHARE[n18];
    p20     <= d19 * signed'({1'b0, share19});
    y21     <= 12'(signed'({3'b0, y20}) + 15'((p20 + 23'sd128) >>> 8));
  end
  assign keep_valid = valid21;
  assign kept       = {n21[4] ? 4'd15 : n21[3:0], y21};

  // What is shown of it: row k - 4
  logic        s_valid;
  logic [11:0] s_px;
  settle flat (.clk, .start, .k, .rows, .black(r.black), .shot(space_shot), .read(space_read), .lift(r.nr_lift), .i_soon(valid19), .i_valid(valid21), .i(kept),
    .o_valid(s_valid), .o(s_px));
  logic [1:0]  nth;
  logic [35:0] three;
  always_ff @(posedge clk) begin
    if (on) begin
      o_row   <= start && next >= 11'd4;
      o_frame <= start && next == 11'd4;
      o_valid <= s_valid && nth == 2'd3;
      if (start) nth <= '0;
      else if (s_valid) begin
        nth   <= nth + 2'd1;
        three <= {s_px, three[35:12]};
      end
      o_px    <= {s_px, three};
    end else {o_frame, o_row, o_valid, o_px} <= {i_frame, i_row, i_valid, i_px};
  end
endmodule
