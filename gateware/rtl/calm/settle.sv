// The last step of the noise reduction: detail that stands out of the noise left in the average stays, everything else is smoothed over
// 5 x 5 pixels (after J.-S. Lee, 1980). Weights 1 2 2 2 1 each way. In come the averages of row k - 2, out goes row k - 4.
module settle
  import goggle_pkg::*;
(
  input  logic        clk,
  input  logic        start,                // a row begins
  input  logic [10:0] k, rows,              // which one, and how many there are
  input  logic [11:0] black,
  input  logic [7:0]  shot,                 // variance of the noise in a pixel for each step above black, 5.3
  input  logic [11:0] read,                 // and without any light
  input  logic [1:0]  lift,                 // it leaves 1, 2, 4 or 8 times as far above black
  input  logic        i_soon, i_valid,      // a pixel comes in two clocks, and now
  input  logic [15:0] i,                    // count and average
  output logic        o_valid,
  output logic [11:0] o
);
  // The four rows before it. A row above or below the picture is taken to be like the one in the middle
  logic [10:0]      ra, wa;
  logic [15:0]      m1, m2;
  logic [11:0]      m3, m4;
  logic [4:0][11:0] v1;
  logic [1:0]       below;                  // rows that lie below the picture
  always_ff @(posedge clk) begin
    ra <= start ? '0 : ra + 11'(i_soon);
    wa <= start ? '0 : wa + 11'(i_valid);
    below <= {k >= rows + 11'd3, k >= rows + 11'd2};
    v1[0] <= below[0] ? m2[11:0] : i[11:0];
    v1[1] <= below[1] ? m2[11:0] : m1[11:0];
    v1[2] <= m2[11:0];
    v1[3] <= k >= 11'd5 ? m3 : m2[11:0];
    v1[4] <= k >= 11'd6 ? m4 : m2[11:0];
  end
  ram #(.W(56), .D(2048)) rows_ram (.wclk(clk), .we(i_valid), .wa(wa), .wd({m3, m2[11:0], m1, i}), .rclk(clk), .re(1'b1), .ra(ra), .rd({m4, m3, m2, m1}));

  // 2 to 5: weighted sum of the five rows and of their squares. 6 to 8: of five columns, as (1 + 1)(1 + 1)(1 + 0 + 1)
  logic        in1;
  logic [4:0][23:0] sq2;
  logic [12:0] a2;
  logic [13:0] b2;
  logic [14:0] m3s, m4s, m5, m5b;
  logic [24:0] a3, b3, a4;
  logic [23:0] c3;
  logic [25:0] b4;
  logic [26:0] q5, q5b;
  logic [15:0] m6, m6b;
  logic [16:0] m7, m7b, m7c;
  logic [17:0] m8;
  logic [27:0] q6, q6b;
  logic [28:0] q7, q7b, q7c;
  logic [29:0] q8;
  always_ff @(posedge clk) begin
    in1 <= i_valid;
    for (int j = 0; j < 5; j++) sq2[j] <= in1 ? v1[j] * v1[j] : '0;
    a2  <= in1 ? 13'(v1[0]) + 13'(v1[4]) : '0;
    b2  <= in1 ? 14'(v1[1]) + 14'(v1[2]) + 14'(v1[3]) : '0;
    m3s <= 15'(a2) + {b2, 1'b0};
    a3  <= 25'(sq2[0]) + 25'(sq2[4]);
    b3  <= 25'(sq2[1]) + 25'(sq2[2]);
    c3  <= sq2[3];
    m4s <= m3s;
    a4  <= a3;
    b4  <= 26'(b3) + 26'(c3);
    m5  <= m4s;
    q5  <= 27'(a4) + {b4, 1'b0};
    {m5b, q5b} <= {m5, q5};
    m6  <= 16'(m5) + 16'(m5b);
    q6  <= 28'(q5) + 28'(q5b);
    {m6b, q6b} <= {m6, q6};
    m7  <= 17'(m6) + 17'(m6b);
    q7  <= 29'(q6) + 29'(q6b);
    {m7b, m7c, q7b, q7c} <= {m7, m7b, q7, q7b};
    m8  <= 18'(m7) + 18'(m7c);
    q8  <= 30'(q7) + 30'(q7c);
  end

  // From here on for the pixel in the middle, two columns before the last: m8 and q8 stand at 10 for it. 13: 256 times the variance
  // found, and the one that the noise left in the average makes
  logic [17:0] m10, m20, m22;
  logic [29:0] q11;
  logic [35:0] mm11, s12;
  logic [25:0] s13, v13;
  logic [15:0] mid9;
  logic [11:0] dark10;
  logic [19:0] u11;
  logic [17:0] u12;
  logic [3:0]  n1, n12;
  assign m10 = m8;
  delay #(.W(16), .N(8)) hold9 (.clk, .d({n1, v1[2]}), .q(mid9));
  delay #(.W(4), .N(3)) holdn (.clk, .d(mid9[15:12]), .q(n12));
  always_ff @(posedge clk) begin
    n1     <= m2[15:12];
    mm11   <= m10 * m10;
    q11    <= q8;
    s12    <= {q11, 6'd0} - mm11;
    s13    <= |s12[35:30] ? '1 : s12[29:4];
    dark10 <= mid9[11:0] > black ? mid9[11:0] - black : '0;
    u11    <= dark10 * shot;
    u12    <= 18'(u11[19:3]) + 18'(read);
    v13    <= u12 * SHARE[{1'b0, n12}];
  end

  // 14 to 19: 64 times the noise's variance divided by the one found, a bit at each step
  typedef struct packed {
    logic        ok;                        // more was found than noise explains
    logic [25:0] s, rest;
    logic [5:0]  part;
  } division_t;
  for (genvar j = 0; j < 6; j++) begin : divide
    division_t   a, b;
    logic [26:0] twice;
    logic        fits;
    if (j == 0) begin : first
      assign a = {s13 > v13, s13, v13, 6'd0};
    end else begin : rest
      assign a = divide[j-1].b;
    end
    assign twice = {a.rest, 1'b0};
    assign fits  = twice >= {1'b0, a.s};
    always_ff @(posedge clk) b <= {a.ok, a.s, fits ? 26'(twice - {1'b0, a.s}) : twice[25:0], a.part[4:0], fits};
  end

  // 20: the share of the detail that stays, in 1/64. 25: mean and detail together
  logic [6:0]         g20;
  logic signed [18:0] far20;
  logic signed [26:0] p21;
  logic signed [25:0] z22;
  logic signed [28:0] z23;
  logic signed [17:0] z24;
  logic [11:0]        y19;
  logic [17:0]        m19, m21;
  logic               in24;
  delay #(.W(12), .N(10)) hold19 (.clk, .d(mid9[11:0]), .q(y19));
  delay #(.W(18), .N(9)) holdm (.clk, .d(m10), .q(m19));
  delay #(.W(1), .N(23)) holdv (.clk, .d(in1 && k >= 11'd4), .q(in24));
  always_ff @(posedge clk) begin
    g20   <= divide[5].b.ok ? 7'd64 - 7'(divide[5].b.part) : '0;
    far20 <= signed'({1'b0, y19, 6'd0}) - signed'({1'b0, m19});
    m20   <= m19;
    p21   <= signed'({1'b0, g20}) * far20;
    m21   <= m20;
    z22   <= 26'(p21) + signed'({2'b0, m21, 6'd0}) - signed'({2'b0, black, 12'd0});
    z23   <= (29'(z22) <<< lift) + 29'sd2048;
    z24   <= 18'(z23 >>> 12) + signed'({6'b0, black});
    o     <= z24 < 0 ? '0 : z24 > 18'sd4095 ? '1 : z24[11:0];
    o_valid <= in24;
  end
endmodule
