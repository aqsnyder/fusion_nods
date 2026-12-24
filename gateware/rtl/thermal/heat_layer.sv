// Brings the thermal picture into place over both cameras' pictures. It keeps the last 96 thermal rows, and for each pair of
// camera rows it works out one row of heat for each eye, with one sample for each pair of columns. Where a sample lies in the
// thermal picture comes from a table, as for the lens, one table for each eye.
module heat_layer
  import goggle_pkg::*;
#(
  parameter int ROWS = 96,
  parameter int NX = CAM_COLS / 128 + 1, parameter int NY = 18, parameter int AN = $clog2(NX * NY * 2)
) (
  input  logic          clk, rst,
  input  logic          tab_u, tab_v,
  input  logic [AN-1:0] tab_a,
  input  logic [19:0]   tab_d,
  input  logic signed [1:0][15:0] trim_u, trim_v,   // moves the heat for each eye, 7.8
  input  logic          on,                 // off: no heat
  input  logic          outline,            // only a line round what is hotter than `limit`
  input  logic [7:0]    limit,

  input  logic          i_valid, i_first, i_row,    // the thermal picture, eight bits
  input  logic [7:0]    i_px,

  input  logic [11:0]   cam_rows,                   // rows of a camera picture
  input  logic          cam_frame, cam_row,         // one of them comes in; with cam_frame it is the first
  input  logic [1:0][11:0] r_at,                    // for each eye: camera row and word of 16 columns wanted
  input  logic [1:0][7:0]  r_word,
  output logic [1:0][31:0] r_heat,                  // four samples, two clocks later
  output logic          late                        // a thermal row was wanted that wasn't there (any more)
);
  localparam int SLOTS = ROWS / 4;
  localparam int SW = $clog2(SLOTS);
  localparam int PA = $clog2(SLOTS * THM_COLS / 4);
  localparam int OUT = CAM_COLS / 2;                // samples in a row

  // The store: 4 x 4 memories, so that 4 x 4 neighbours can be read in one clock
  logic [9:0]  row, col, done;                      // place of the next thermal pixel, last whole row
  logic [SW-1:0] slot;
  logic [23:0] part;
  logic        we;
  logic [1:0]  we_row;
  logic [PA-1:0] we_a;
  logic [31:0] we_d;
  function automatic logic [PA-1:0] place(input logic [SW-1:0] s, input logic [7:0] c);
    place = PA'({s, 7'd0}) + PA'({s, 5'd0}) + PA'(c);       // 160 words to a row
  endfunction
  always_ff @(posedge clk) begin
    we <= 1'b0;
    if (rst) begin
      row  <= '0;
      col  <= '0;
      slot <= '0;
      done <= '0;
    end else if (i_valid) begin
      logic [9:0] r, c;
      logic [SW-1:0] s;
      r = i_first ? 10'd0 : i_row ? row + 10'd1 : row;
      c = i_row || i_first ? 10'd0 : col;
      s = i_first ? '0 : i_row && row[1:0] == 2'd3 ? (slot == SW'(SLOTS - 1) ? '0 : slot + SW'(1)) : slot;
      row  <= r;
      col  <= c + 10'd1;
      slot <= s;
      part <= {i_px, part[23:8]};
      if (i_first) done <= '0;                      // counted from 1: nothing is there yet
      else if (c == 10'(THM_COLS - 1)) done <= r + 10'd1;
      if (c[1:0] == 2'd3) begin
        we     <= 1'b1;
        we_row <= r[1:0];
        we_a   <= place(s, c[9:2]);
        we_d   <= {i_px, part};
      end
    end
  end

  // One row of heat for every second camera row
  logic        odd, prepare, draw;
  logic [10:0] k, k_next;                       // the row being worked out and the one after it, from the last back to the first
  logic [10:0] pairs;                           // how many there are
  always_ff @(posedge clk) begin
    pairs   <= cam_rows[11:1];
    prepare <= 1'b0;
    draw    <= 1'b0;
    if (rst) begin
      odd    <= 1'b1;
      k      <= '0;
      k_next <= 11'd1;
    end else if (cam_row) begin
      odd <= cam_frame ? 1'b1 : ~odd;               // the row that comes next is an odd one
      if (cam_frame || !odd) begin
        k       <= cam_frame ? 11'd0 : k + 11'd1;
        k_next  <= cam_frame ? 11'd1 : k + 11'd2 >= pairs ? 11'd0 : k + 11'd2;
        prepare <= cam_frame || k < pairs;
        draw    <= cam_frame || k + 11'd1 < pairs;
      end
    end
  end

  // Where to look. Both eyes run in step and share the table's one output
  logic     eye0, eye1, eye2;
  stretch_t s;
  stretch_t [1:0] ahead;
  logic [10:0] n;
  logic        run, ce;
  logic [3:0]  lead;
  logic [4:0]  next_x;
  assign ce = !we;                                  // the store's first reader shares its port with the writer
  mesh #(.NX(NX), .NY(NY), .NC(2)) places (.clk, .rst, .we_u(tab_u), .we_v(tab_v), .wa(tab_a), .wd(tab_d),
    .trim_u, .trim_v, .start(prepare), .y(k_next), .c({1'b0, eye0}), .x({1'b0, next_x}), .s);
  always_ff @(posedge clk) begin
    eye0 <= rst ? 1'b0 : ~eye0;
    eye1 <= eye0;
    eye2 <= eye1;
    ahead[eye2] <= s;
    if (rst) begin
      run  <= 1'b0;
      lead <= '0;
    end else if (draw) begin
      lead   <= 4'd8;
      next_x <= '0;
      n      <= '0;
    end else if (lead != 0) begin
      lead <= lead - 4'd1;
      if (lead == 4'd1) run <= 1'b1;
    end else if (run && ce) begin
      n <= n + 11'd1;
      if (n[5:0] == 6'd0) next_x <= next_x + 5'd1;
      if (n == 11'(OUT - 1)) run <= 1'b0;
    end
  end

  logic        run1, run2, run4;
  logic [10:0] n1, n2, n13;
  logic        run13, half;
  logic [1:0]  miss;
  always_ff @(posedge clk) if (ce) begin
    run1 <= run;
    run2 <= run1;
    n1   <= n;
    n2   <= n1;
  end
  always_ff @(posedge clk) if (draw) half <= k[0];

  logic [3:0][3:0][PA-1:0] a, b;                    // each eye's addresses, by row and column
  logic [1:0][3:0][3:0][7:0] q;
  for (genvar r = 0; r < 4; r++) begin : bank_row
    for (genvar c = 0; c < 4; c++) begin : bank_col
      ram2 #(.W(8), .D(SLOTS * THM_COLS / 4)) m (.clk, .ce, .we(we && we_row == 2'(r)), .a(we ? we_a : a[r][c]), .b(b[r][c]),
        .wd(we_d[8*c +: 8]), .qa(q[0][r][c]), .qb(q[1][r][c]));
    end
  end

  delay_ce #(.W(1), .N(2)) hold_run (.clk, .ce, .d(run2), .q(run4));
  delay_ce #(.W(12), .N(11)) hold_n (.clk, .ce, .d({run2, n2}), .q({run13, n13}));

  logic [1:0][7:0] heat13;
  for (genvar e = 0; e < 2; e++) begin : eye
    // 1: place of the sample, 12.16
    logic        [27:0] u1;
    logic signed [28:0] v1;
    logic        [16:0] now_du;
    logic signed [16:0] now_dv;
    always_ff @(posedge clk) if (ce) begin
      if (n[5:0] == 0) begin
        u1 <= {ahead[e].u, 5'd0};
        v1 <= $signed({1'b0, ahead[e].v, 5'd0});
      end else begin
        u1 <= u1 + 28'(now_du);
        v1 <= v1 + 29'(now_dv);
      end
      if (n[5:0] == 0) begin
        now_du <= ahead[e].du;
        now_dv <= ahead[e].dv;
      end
    end

    // 2: to 1/32; is it inside the thermal picture, and are its rows there?
    logic [11:0] iu2, iv2;
    logic [4:0]  fu2, fv2;
    logic        in3;
    always_ff @(posedge clk) if (ce) begin
      {iu2, fu2} <= 17'((u1 + 28'd1024) >> 11);
      {iv2, fv2} <= 17'((v1 + 29'sd1024) >>> 11);
    end

    // 3: first row and column of the 4 x 4; how many groups of rows ago
    logic [9:0] first3, c3;
    logic [SW-1:0] back3, slot3;
    logic       old3;
    always_ff @(posedge clk) if (ce) begin
      first3 <= 10'(iv2 - 12'(BIAS + 1));
      c3    <= 10'(iu2 - 12'(BIAS + 1));
      in3   <= iu2 > 12'(BIAS) && iu2 < 12'(BIAS + THM_COLS - 2) && iv2 > 12'(BIAS) && iv2 < 12'(BIAS + THM_ROWS - 2);
      back3 <= SW'(row[9:2] - 8'((iv2 - 12'(BIAS + 1)) >> 2));
      slot3 <= slot;
      old3  <= 12'(row) + 12'd1 >= iv2 - 12'(BIAS + 1) + 12'(ROWS) || iv2 - 12'(BIAS + 1) + 12'd4 > 12'(done);
    end

    // 4: slots of the two groups of rows
    logic [SW-1:0] s4, t4;
    logic [9:0] c4;
    logic [1:0] r4;
    logic       in4;
    logic [SW:0] sum3;
    assign sum3 = {1'b0, slot3} - {1'b0, back3};
    always_ff @(posedge clk) if (ce) begin
      s4  <= sum3[SW] ? sum3[SW-1:0] + SW'(SLOTS) : sum3[SW-1:0];
      r4  <= first3[1:0];
      c4  <= c3;
      in4 <= in3 && !old3;
      miss[e] <= in3 && old3;
    end
    assign t4 = s4 == SW'(SLOTS - 1) ? '0 : s4 + SW'(1);

    // 5: sixteen addresses; 7: sixteen pixels
    logic [3:0][3:0][PA-1:0] a5;
    always_ff @(posedge clk) if (ce)
      for (int r = 0; r < 4; r++) for (int c = 0; c < 4; c++)
        a5[r][c] <= place(2'(r) >= r4 ? s4 : t4, 2'(c) >= c4[1:0] ? c4[9:2] : c4[9:2] + 8'd1);
    if (e == 0) begin : first
      assign a = a5;
    end else begin : second
      assign b = a5;
    end

    // 8: turn them into order
    logic [1:0] r7, c7;
    logic [4:0] fu9, fv7;
    logic       in12;
    delay_ce #(.W(4), .N(3)) hold_rc (.clk, .ce, .d({r4, c4[1:0]}), .q({r7, c7}));
    delay_ce #(.W(5), .N(7)) hold_fu (.clk, .ce, .d(fu2), .q(fu9));
    delay_ce #(.W(5), .N(5)) hold_fv (.clk, .ce, .d(fv2), .q(fv7));
    delay_ce #(.W(1), .N(8)) hold_in (.clk, .ce, .d(in4), .q(in12));
    logic [3:0][1:0]      tr, tc;
    logic [3:0][3:0][7:0] w8;
    weights_t             wv8, wh10;
    always_comb for (int i = 0; i < 4; i++) begin
      tr[i] = 2'(i) + r7;
      tc[i] = 2'(i) + c7;
    end
    always_ff @(posedge clk) if (ce) begin
      for (int r = 0; r < 4; r++) for (int c = 0; c < 4; c++) w8[r][c] <= q[e][tr[r]][tc[c]];
      wv8  <= CUBIC[fv7];
      wh10 <= CUBIC[fu9];
    end

    // 9, 10: down, 11, 12: across
    logic signed [3:0][3:0][18:0] p9;
    logic signed [3:0][12:0]      d10;
    logic signed [3:0][22:0]      p11;
    logic signed [15:0]           x12;
    always_ff @(posedge clk) if (ce) begin
      for (int c = 0; c < 4; c++) begin
        for (int r = 0; r < 4; r++) p9[c][r] <= $signed({1'b0, w8[r][c]}) * $signed(wv8[r]);
        d10[c] <= 13'((21'(signed'(p9[c][0])) + 21'(signed'(p9[c][1])) + 21'(signed'(p9[c][2])) + 21'(signed'(p9[c][3])) + 21'sd16) >>> 5);
        p11[c] <= $signed(d10[c]) * $signed(wh10[c]);
      end
      x12 <= 16'((26'(signed'(p11[0])) + 26'(signed'(p11[1])) + 26'(signed'(p11[2])) + 26'(signed'(p11[3])) + 26'sd1024) >>> 11);
      heat13[e] <= in12 && on ? clip8(x12) : 8'd0;
    end
  end

  // The line round what is hot: samples whose neighbour to the left or above is on the other side of the limit
  logic        run14, run15;
  logic [10:0] n14, n15;
  logic [1:0]  hot14, hot15, left15, above;
  logic [1:0][7:0] out15;
  logic [1:0][7:0] heat14;
  ram #(.W(2), .D(2048)) above_ram (.wclk(clk), .we(ce && run14), .wa(n14), .wd(hot14), .rclk(clk), .re(ce), .ra(n13), .rd(above));
  always_ff @(posedge clk) if (ce) begin
    run14 <= run13;
    run15 <= run14;
    n14   <= n13;
    n15   <= n14;
    for (int e = 0; e < 2; e++) hot14[e] <= heat13[e] >= limit && limit != 0;
    heat14 <= heat13;
    hot15  <= hot14;
    left15 <= n14 == 0 ? hot14 : hot15;
    out15  <= heat14;
  end

  // Two rows of the result for each eye: one is written while the other is read
  logic [1:0][23:0] four;
  logic [1:0][7:0]  one;
  always_comb for (int e = 0; e < 2; e++) one[e] = !outline ? out15[e] : (hot15[e] != left15[e] || hot15[e] != above[e]) ? 8'hff : 8'd0;
  always_ff @(posedge clk) if (ce && run15) for (int e = 0; e < 2; e++) four[e] <= {one[e], four[e][23:8]};
  for (genvar e = 0; e < 2; e++) begin : result
    logic [8:0] at;
    assign at = {r_word[e], r_at[e][0]};
    ram #(.W(32), .D(1024)) m (.wclk(clk), .we(ce && run15 && n15[1:0] == 2'd3), .wa({half, n15[10:2]}), .wd({one[e], four[e]}),
      .rclk(clk), .re(1'b1), .ra({r_at[e][1], at}), .rd(r_heat[e]));
  end
  always_ff @(posedge clk) late <= on && ce && run4 && |miss;
endmodule
