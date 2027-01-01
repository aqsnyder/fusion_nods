// Draws one row of the screen out of the camera's picture: for every pixel and colour it looks up where the lens shows it,
// and interpolates there between 4 x 4 camera pixels. Eight pixels in a clock, first the whole row in red, then in green,
// then in blue. The heat that lies over the camera's picture goes the same way.
//
// Eight neighbouring pixels lie on a straight line in the camera's picture. So the picture is first interpolated downwards
// where 16 camera columns cross that line, and then along the line; that takes 96 multipliers instead of 160.
module lens_map
  import goggle_pkg::*;
(
  input  logic              clk, rst,
  input  logic              start,          // draw the row that was prepared
  output logic              out_valid,
  output logic [1:0]        out_c,
  output logic [8:0]        out_g,          // group of eight pixels
  output logic              out_ok,         // the store held all that was asked for
  output logic [7:0][7:0]   out_px, out_heat,

  output logic [1:0]        s_c,            // stretch wanted from the lens's table; it answers in two clocks
  output logic [5:0]        s_x,
  input  stretch_t          s,

  output logic [11:0]       r_row, r_last, r_col,   // rows and columns wanted from the store; it answers in eight
  input  logic              r_ok,
  input  logic [7:0]        r_in,           // which of the eight rows lie in the picture; the others are dark
  input  logic [7:0][31:0][7:0] r_px,
  input  logic [3:0][15:0][7:0] r_heat
);
  localparam int GROUPS = SCR_COLS / 8;
  localparam int M = 16;                    // camera columns that eight pixels need, up to 1.7 columns to a pixel. With more the last of the eight shows column 15
  localparam int H = 8;                     // samples of heat

  // 0: which group
  logic       go;
  logic [1:0] c;
  logic [8:0] g;
  always_ff @(posedge clk) begin
    if (rst) go <= 1'b0;
    else if (start) begin
      go <= 1'b1;
      c  <= '0;
      g  <= '0;
    end else if (go) begin
      g <= g + 9'd1;
      if (g == 9'(GROUPS - 1)) begin
        g <= '0;
        c <= c + 2'd1;
        if (c == 2'd2) go <= 1'b0;
      end
    end
  end
  assign s_c = c;
  assign s_x = g[8:3];
  logic [2:0] j2;
  delay #(.W(3), .N(2)) hold_j (.clk, .d(g[2:0]), .q(j2));

  // 3: where the group begins; multiples of the steps
  logic        [27:0]       u3;
  logic signed [28:0]       v3, v4;
  logic [7:0]  [20:0]       ku;                     // k * du
  logic signed [M-1:0][17:0] ms, ms4, ms5;          // m * slope
  logic signed [13:0]       slope3;
  function automatic logic signed [17:0] times(input logic signed [13:0] a, input int m);
    logic signed [17:0] w;
    w = 18'(a);
    case (m)
      0: times = '0;
      1: times = w;
      2: times = w <<< 1;
      3: times = (w <<< 1) + w;
      4: times = w <<< 2;
      5: times = (w <<< 2) + w;
      6: times = (w <<< 2) + (w <<< 1);
      7: times = (w <<< 3) - w;
      8: times = w <<< 3;
      9: times = (w <<< 3) + w;
      10: times = (w <<< 3) + (w <<< 1);
      11: times = (w <<< 3) + (w <<< 1) + w;
      12: times = (w <<< 3) + (w <<< 2);
      13: times = (w <<< 3) + (w <<< 2) + w;
      14: times = (w <<< 4) - (w <<< 1);
      default: times = (w <<< 4) - w;
    endcase
  endfunction
  logic        [20:0] step_u;
  logic signed [19:0] step_v;
  assign step_u = 21'(s.du) * 21'(j2);
  assign step_v = 20'(s.dv) * $signed({17'd0, j2});
  always_ff @(posedge clk) begin
    u3 <= {s.u, 6'd0} + 28'({step_u, 3'd0});
    v3 <= $signed({1'b0, s.v, 5'd0}) + 29'(signed'({step_v, 3'd0}));
    ku[0] <= '0;
    ku[1] <= 21'(s.du);
    ku[2] <= {2'd0, s.du, 1'd0};
    ku[3] <= {2'd0, s.du, 1'd0} + 21'(s.du);
    ku[4] <= {1'd0, s.du, 2'd0};
    ku[5] <= {1'd0, s.du, 2'd0} + 21'(s.du);
    ku[6] <= {1'd0, s.du, 2'd0} + {2'd0, s.du, 1'd0};
    ku[7] <= {s.du, 3'd0} - 21'(s.du);
    for (int m = 0; m < M; m++) ms[m] <= times(s.slope, m);
    slope3 <= s.slope;
  end

  // 4: place of each pixel along the columns, to 1/32. The column before the first pixel's own is column 0 of the 16
  logic [7:0][8:0]    pos4;
  function automatic logic [8:0] clamped(input logic [20:0] p);      // 5.16 to 4.5; no further than the last of the 16
    clamped = p[20] ? 9'h1ff : p[19:11];
  endfunction
  logic signed [27:0] back4;
  logic        [11:0] col4;
  always_ff @(posedge clk) begin
    for (int k = 0; k < 8; k++) pos4[k] <= clamped({5'd0, u3[15:0]} + ku[k] + 21'd1024);
    back4 <= $signed({1'b0, 13'({1'b1, u3[15:0]} >> 4)}) * slope3;
    col4 <= u3[27:16];
    v4  <= v3;
    ms4 <= ms;
  end

  // 5: row of the line at column 0
  logic        [27:0] v5;
  logic        [11:0] col5, col6, col7;
  always_ff @(posedge clk) begin
    v5   <= 28'(v4 - 29'(29'(back4) >>> 8));
    col5 <= col4 - 12'd1;
    ms5  <= ms4;
  end

  // 6: row of the line at every column, to 1/32, from the whole row of column 0
  logic [M-1:0][9:0] w6, w7;                // signed, 5.5
  logic [11:0]       row6, row7;
  always_ff @(posedge clk) begin
    for (int m = 0; m < M; m++) w6[m] <= 10'((21'(signed'({1'b0, v5[15:0]})) + 21'(signed'({ms5[m], 4'd0})) + 21'sd1024) >>> 11);
    row6 <= v5[27:16];
    col6 <= col5;
  end

  // 7: first and last of them
  logic signed [4:0] lo7, hi7;
  always_ff @(posedge clk) begin
    lo7  <= $signed(w6[0][9:5]) < $signed(w6[M-1][9:5]) ? w6[0][9:5] : w6[M-1][9:5];
    hi7  <= $signed(w6[0][9:5]) < $signed(w6[M-1][9:5]) ? w6[M-1][9:5] : w6[0][9:5];
    w7   <= w6;
    row7 <= row6;
    col7 <= col6;
  end

  // 8: ask the store. Two rows above the line and two below are needed, the two above for the heat
  logic [M-1:0][2:0] o8;                    // rows from the first of the eight to the row above the line, less two
  logic [M-1:0][4:0] f8;
  always_ff @(posedge clk) begin
    r_row  <= row7 + 12'(lo7) - 12'd2;
    r_last <= row7 + 12'(hi7) + 12'd2;
    r_col  <= col7;
    for (int m = 0; m < M; m++) begin
      o8[m] <= 3'(w7[m][9:5] - lo7);
      f8[m] <= w7[m][4:0];
    end
  end

  // 16: the store's answer. Turn the columns until the first of the 16 is in front
  logic [4:0] turn16;
  logic [2:0] turn17;
  logic       turn18, e16;
  logic [7:0] in17, in18;
  delay #(.W(6), .N(8)) hold_turn (.clk, .d({r_col[4:0], r_col[0]}), .q({turn16, e16}));
  logic [7:0][M+6:0][7:0] px17;
  logic [7:0][M:0][7:0]  px18;
  logic [7:0][M-1:0][7:0] px19;
  logic [3:0][H+2:0][7:0] ht17;
  logic [3:0][H-1:0][7:0] ht18, ht19;
  always_ff @(posedge clk) begin
    for (int b = 0; b < 8; b++) begin
      for (int m = 0; m < M + 7; m++) px17[b][m] <= r_px[b][5'(m) + {turn16[4:3], 3'd0}];
      for (int m = 0; m < M + 1; m++) px18[b][m] <= px17[b][5'(m) + 5'({turn17[2:1], 1'b0})];
      for (int m = 0; m < M; m++)  px19[b][m] <= px18[b][5'(m) + 5'(turn18)] & {8{in18[b]}};
    end
    for (int b = 0; b < 4; b++) begin
      for (int i = 0; i < H + 3; i++) ht17[b][i] <= r_heat[b][4'(i) + {turn16[4:3], 2'd0}];
      for (int i = 0; i < H; i++) begin
        ht18[b][i] <= ht17[b][4'(i) + 4'(turn17[2:1])];
        ht19[b][i] <= ht18[b][i] & {8{in18[2*b]}};
      end
    end
    in17   <= r_in;
    in18   <= in17;
    turn17 <= turn16[2:0];
    turn18 <= turn17[0];
  end

  // 20: for every column the four rows round the line; for the heat, whose samples stand two rows apart, two
  logic [2:0]             first19;
  logic [M-1:0][2:0]      o19;
  logic [M-1:0][4:0]      f19;
  logic                   e19;
  delay #(.W(3 + M * 8), .N(11)) hold_rows (.clk, .d({r_row[2:0], o8, f8}), .q({first19, o19, f19}));
  delay #(.W(1), .N(3)) hold_e (.clk, .d(e16), .q(e19));
  logic [M-1:0][3:0][7:0] tap20;
  weights_t [M-1:0]       wd20;
  logic [H-1:0][7:0]      ta20, tb20;
  logic [H-1:0][5:0]      tf20;
  logic [M-1:0][3:0][2:0] rt;               // which of the eight rows
  logic [H-1:0][3:0]      hm;               // camera column of each heat sample, of the 16
  logic [H-1:0][2:0]      hr;               // row above the line there
  logic [H-1:0][1:0]      ha, hb;           // pairs of rows of the samples above and below the line
  always_comb begin
    for (int m = 0; m < M; m++) for (int t = 0; t < 4; t++) rt[m][t] = first19 + o19[m] + 3'(t + 1);
    for (int i = 0; i < H; i++) begin
      hm[i] = 4'(2 * i) + {3'd0, !e19};
      hr[i] = first19 + o19[hm[i]] + 3'd2;
      ha[i] = 2'((hr[i] - 3'd1) >> 1);
      hb[i] = 2'((hr[i] + 3'd1) >> 1);
    end
  end
  always_ff @(posedge clk) begin
    for (int m = 0; m < M; m++) begin
      for (int t = 0; t < 4; t++) tap20[m][t] <= px19[rt[m][t]][m];
      wd20[m] <= CUBIC[f19[m]];
    end
    for (int i = 0; i < H; i++) begin
      ta20[i] <= ht19[ha[i]][i];
      tb20[i] <= ht19[hb[i]][i];
      tf20[i] <= {~hr[i][0], f19[hm[i]]};
    end
  end

  // 21, 22: down
  logic signed [M-1:0][3:0][18:0] mul21;
  logic signed [M-1:0][12:0]      a22;
  logic signed [H-1:0][15:0]      hm21;
  logic        [H-1:0][7:0]       ta21;
  logic        [H-1:0][11:0]      h22;                      // 8.4
  function automatic logic signed [12:0] add4(input logic signed [3:0][18:0] p);
    add4 = 13'((21'(signed'(p[0])) + 21'(signed'(p[1])) + 21'(signed'(p[2])) + 21'(signed'(p[3])) + 21'sd16) >>> 5);
  endfunction
  always_ff @(posedge clk) begin
    for (int m = 0; m < M; m++) begin
      for (int t = 0; t < 4; t++) mul21[m][t] <= $signed({1'b0, tap20[m][t]}) * $signed(wd20[m][t]);
      a22[m] <= add4(mul21[m]);
    end
    for (int i = 0; i < H; i++) begin
      hm21[i] <= 16'(signed'({1'b0, tb20[i]} - {1'b0, ta20[i]}) * $signed({1'b0, tf20[i]}));
      ta21[i] <= ta20[i];
      h22[i]  <= 12'(({ta21[i], 6'd0} + 14'(signed'(hm21[i])) + 14'd2) >> 2);
    end
  end

  // 22, 23: for every pixel its four columns
  logic [7:0][8:0] pos21;
  logic            e21;
  delay #(.W(72), .N(17)) hold_pos (.clk, .d(pos4), .q(pos21));
  delay #(.W(1), .N(2)) hold_e2 (.clk, .d(e19), .q(e21));
  logic signed [7:0][3:0][12:0] tap23;
  weights_t [7:0]               wd23;
  logic [7:0][11:0]             xa23, xb23;
  logic [7:0][5:0]              xf23;
  logic [7:0][3:0][3:0]         ct22;       // which of the 16; past the last one the weight is 0
  weights_t [7:0]               wd22;
  logic [7:0][9:0]              hq21;       // place along the heat samples, to 1/64
  logic [7:0][2:0]              ha22, hb22;
  logic [7:0][5:0]              xf22;
  always_comb for (int k = 0; k < 8; k++) hq21[k] = {1'b0, pos21[k]} + {4'd0, e21, 5'd0};
  always_ff @(posedge clk) for (int k = 0; k < 8; k++) begin
    for (int t = 0; t < 4; t++) begin
      ct22[k][t]  <= 5'(pos21[k][8:5]) + 5'(t) > 5'(M - 1) ? 4'(M - 1) : pos21[k][8:5] + 4'(t);
      tap23[k][t] <= a22[ct22[k][t]];
    end
    wd22[k] <= CUBIC[pos21[k][4:0]];
    wd23[k] <= wd22[k];
    ha22[k] <= hq21[k][9] ? 3'd7 : hq21[k][8:6];
    hb22[k] <= hq21[k][9:6] >= 4'd7 ? 3'd7 : hq21[k][8:6] + 3'd1;
    xf22[k] <= hq21[k][5:0];
    xa23[k] <= h22[ha22[k]];
    xb23[k] <= h22[hb22[k]];
    xf23[k] <= xf22[k];
  end

  // 24, 25: along the line
  logic signed [7:0][3:0][22:0] mul24;
  logic signed [7:0][19:0]      xm24;
  logic        [7:0][11:0]      xa24;
  logic signed [7:0][15:0]      sum25;
  logic        [7:0][7:0]       heat25;
  always_ff @(posedge clk) for (int k = 0; k < 8; k++) begin
    for (int t = 0; t < 4; t++) mul24[k][t] <= $signed(tap23[k][t]) * $signed(wd23[k][t]);
    sum25[k]  <= 16'((26'(signed'(mul24[k][0])) + 26'(signed'(mul24[k][1])) + 26'(signed'(mul24[k][2])) + 26'(signed'(mul24[k][3])) + 26'sd1024) >>> 11);
    xm24[k]   <= 20'(signed'({1'b0, xb23[k]} - {1'b0, xa23[k]}) * $signed({1'b0, xf23[k]}));
    xa24[k]   <= xa23[k];
    heat25[k] <= 8'(({1'b0, xa24[k], 6'd0} + 19'(signed'(xm24[k])) + 19'd512) >> 10);
  end

  // 26
  logic ok25;
  delay #(.W(1), .N(9)) hold_ok (.clk, .d(r_ok), .q(ok25));
  delay #(.W(12), .N(26)) hold_g (.clk, .d({go, c, g}), .q({out_valid, out_c, out_g}));
  always_ff @(posedge clk) begin
    for (int k = 0; k < 8; k++) begin
      out_px[k]   <= ok25 ? clip8(sum25[k]) : 8'd0;
      out_heat[k] <= ok25 ? heat25[k] : 8'd0;
    end
    out_ok <= ok25;
  end
endmodule
