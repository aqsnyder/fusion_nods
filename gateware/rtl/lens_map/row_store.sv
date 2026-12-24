// The newest rows of one camera's picture, with the heat that lies over them. Eight rows by 32 columns can be read in every
// clock, from any place. A column keeps only as many rows as its part of the lens needs, which a table says for each word
// of 16 columns; that saves about a quarter of the memory.
module row_store
  import goggle_pkg::*;
(
  input  logic         clk, rst,
  input  logic [11:0]  cam_rows,            // rows of a picture
  input  logic         tab_we,              // the table: depth in groups of eight rows, and first address
  input  logic [7:0]   tab_a,
  input  logic [13:0]  tab_d,

  input  logic         w_frame, w_row,      // a new row begins; with w_frame it is the first of the picture
  input  logic         w_valid,             // four pixels
  input  logic [31:0]  w_px,
  output logic [11:0]  w_at,                // row and word being written, for the heat that belongs there
  output logic [7:0]   w_word,
  input  logic [31:0]  w_heat,              // four samples, two clocks after w_at and w_word

  input  logic [11:0]  r_row, r_last,               // first of eight rows, last row needed
  input  logic [11:4]  r_col,                       // word of the first column
  output logic         r_ok,                        // eight clocks later: all of it that lies in the picture was there
  output logic [7:0]   r_in,                        // which of the eight rows lie in the picture at all, by row modulo 8
  output logic [7:0][31:0][7:0] r_px,               // by row and column modulo 8 and 32
  output logic [3:0][15:0][7:0] r_heat              // by pair of rows and pair of columns modulo 4 and 16
);
  // Writing. Where a row goes depends on how many rows its column keeps, so there is a counter for every depth
  logic [11:0]       cur, done;
  logic [15:0][3:0]  slot;
  logic [9:0]        beat;
  logic [95:0]       part;
  logic [3:0]        w_depth;
  logic [9:0]        w_base;
  logic              full;
  logic [7:0]        full_word;
  logic [127:0]      full_px;
  assign w_at   = cur;
  assign w_word = beat[9:2];
  ram #(.W(14), .D(256)) tab_w (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1), .ra(w_word), .rd({w_depth, w_base}));
  always_ff @(posedge clk) begin
    full <= 1'b0;
    if (rst) begin
      cur  <= 12'(BIAS);
      done <= '0;
      beat <= '0;
      slot <= '0;
    end else if (w_row) begin
      beat <= '0;
      cur  <= w_frame ? 12'(BIAS) : cur + 12'd1;
      if (w_frame) begin
        done <= 12'(BIAS - 1);
        slot <= '0;
      end else if (cur[2:0] == 3'd7)
        for (int d = 1; d < 16; d++) slot[d] <= slot[d] == 4'(d - 1) ? 4'd0 : slot[d] + 4'd1;
    end else if (w_valid) begin
      beat <= beat + 10'd1;
      part <= {w_px, part[95:32]};
      if (beat[1:0] == 2'd3) begin
        full      <= 1'b1;
        full_word <= beat[9:2];
        full_px   <= {w_px, part};
      end
    end
    if (full && full_word == 8'(CAM_COLS / 16 - 1)) done <= cur;
  end
  // Without a depth of its own a column would be written anywhere: nothing is written until the table is in
  logic [9:0] wa;
  assign wa = w_base + 10'(slot[w_depth]);

  // Reading. The eight rows reach over two groups of eight, the 32 columns over an even and an odd word
  logic [8:0]        w0;
  logic [3:0]        d_e, d_o, d_e3, d_o3, d_e4, d_o4;
  logic [9:0]        b_e, b_o, b_e3, b_o3, b_e4, b_o4, a0_e, a0_o, b_e5, b_o5;
  logic [11:0]       row2, last2;
  logic [2:0]        low3, low4, low5;
  logic [3:0]        s_e3, s_o3, s_e4, s_o4, n_e5, n_o5;
  logic [3:0]        back;
  logic              in2, in3, in4, ok5, none3, none4;
  logic [8:0]        group2;
  logic [11:0]       from3, upto3;
  logic [12:0]       next3, next4, end_e4, end_o4;  // the row whose writing may already have begun; the first row no longer kept
  logic              one3, two3, one4, two4, one5, two5;        // the first group of eight rows lies in the picture, the second one
  logic [7:0]        in6;
  logic [7:0][9:0]   ra_e, ra_o;
  assign w0 = 9'(r_col) - 9'(BIAS / 16);
  ram #(.W(14), .D(128)) tab_e (.wclk(clk), .we(tab_we && !tab_a[0]), .wa(tab_a[7:1]), .wd(tab_d),
    .rclk(clk), .re(1'b1), .ra(7'((w0 + 9'd1) >> 1)), .rd({d_e, b_e}));
  ram #(.W(14), .D(128)) tab_o (.wclk(clk), .we(tab_we && tab_a[0]), .wa(tab_a[7:1]), .wd(tab_d),
    .rclk(clk), .re(1'b1), .ra(w0[7:1]), .rd({d_o, b_o}));
  // The words just outside the picture on either side may be asked for as well: only dark pixels need them
  delay #(.W(25), .N(2)) hold (.clk, .d({r_row, r_last, w0 + 9'd1 <= 9'(CAM_COLS / 16)}), .q({row2, last2, in2}));
  localparam logic [8:0] FIRST = 9'(BIAS / 8);
  logic [11:0] bottom;                              // the picture's last row
  always_ff @(posedge clk) bottom <= 12'(BIAS - 1) + cam_rows;
  assign group2 = row2[11:3];

  function automatic logic [3:0] earlier(input logic [3:0] now, input logic [3:0] by, input logic [3:0] depth);
    logic [4:0] t;
    t = {1'b0, now} - {1'b0, by};
    earlier = t[4] ? t[3:0] + depth : t[3:0];
  endfunction
  always_ff @(posedge clk) begin
    s_e3 <= slot[d_e];
    s_o3 <= slot[d_o];
    back <= 4'(cur[11:3] - row2[11:3]);
    {d_e3, b_e3, d_o3, b_o3, low3} <= {d_e, b_e, d_o, b_o, row2[2:0]};

    // Is all of it there that lies in the picture, and not written over yet? Above and below the picture nothing has to be
    none3  <= last2 < 12'(BIAS) || row2 > bottom;
    none4  <= none3;
    in3    <= in2;
    from3  <= row2 < 12'(BIAS) ? 12'(BIAS) : row2;
    upto3  <= last2 > bottom ? bottom : last2;
    next3  <= {1'b0, cur} + 13'd1;
    in4    <= in3 && upto3 <= done;
    end_e4 <= {1'b0, from3} + {6'd0, d_e3, 3'd0};
    end_o4 <= {1'b0, from3} + {6'd0, d_o3, 3'd0};
    next4  <= next3;
    ok5    <= none4 || (in4 && end_e4 > next4 && end_o4 > next4);
    one3 <= group2 >= FIRST && group2 <= bottom[11:3];
    two3 <= group2 + 9'd1 >= FIRST && group2 < bottom[11:3];
    {one4, two4, one5, two5} <= {one3, two3, one4, two4};

    s_e4 <= earlier(s_e3, back, d_e3);
    s_o4 <= earlier(s_o3, back, d_o3);
    {d_e4, b_e4, d_o4, b_o4, low4} <= {d_e3, b_e3, d_o3, b_o3, low3};

    a0_e <= b_e4 + 10'(s_e4);
    a0_o <= b_o4 + 10'(s_o4);
    n_e5 <= s_e4 + 4'd1 == d_e4 ? 4'd0 : s_e4 + 4'd1;
    n_o5 <= s_o4 + 4'd1 == d_o4 ? 4'd0 : s_o4 + 4'd1;
    {b_e5, b_o5, low5} <= {b_e4, b_o4, low4};

    for (int b = 0; b < 8; b++) begin
      ra_e[b] <= 3'(b) >= low5 ? a0_e : b_e5 + 10'(n_e5);
      ra_o[b] <= 3'(b) >= low5 ? a0_o : b_o5 + 10'(n_o5);
      in6[b]  <= 3'(b) >= low5 ? one5 : two5;
    end
  end
  delay #(.W(1), .N(3)) hold_ok (.clk, .d(ok5), .q(r_ok));
  delay #(.W(8), .N(2)) hold_in (.clk, .d(in6), .q(r_in));

  logic         we;
  logic [2:0]   we_row;
  logic         we_odd;
  logic [9:0]   wa1;
  logic [159:0] wd1;
  always_ff @(posedge clk) begin
    we     <= full && w_depth != 0;
    we_row <= cur[2:0];
    we_odd <= full_word[0];
    wa1    <= wa;
    wd1    <= {w_heat, full_px};
  end
  for (genvar b = 0; b < 8; b++) begin : row
    logic [159:0] q_e, q_o;
    ram #(.W(160), .D(1024)) even (.wclk(clk), .we(we && we_row == 3'(b) && !we_odd), .wa(wa1), .wd(wd1),
      .rclk(clk), .re(1'b1), .ra(ra_e[b]), .rd(q_e));
    ram #(.W(160), .D(1024)) odd (.wclk(clk), .we(we && we_row == 3'(b) && we_odd), .wa(wa1), .wd(wd1),
      .rclk(clk), .re(1'b1), .ra(ra_o[b]), .rd(q_o));
    assign r_px[b] = {q_o[127:0], q_e[127:0]};
    // An even row carries the first four samples of its word, the odd row below it the other four
    if (b % 2 == 0) begin : g
      assign r_heat[b/2][3:0]  = q_e[159:128];
      assign r_heat[b/2][11:8] = q_o[159:128];
    end else begin : g
      assign r_heat[b/2][7:4]   = q_e[159:128];
      assign r_heat[b/2][15:12] = q_o[159:128];
    end
  end
endmodule
