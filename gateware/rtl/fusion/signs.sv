// Signs for the wearer: battery, mode, the near setting, and a cross for trimming the heat. The microcontroller draws them into a small
// picture of 512 x 64 pixels, and two windows show a part of it each, anywhere on the screen, a little different for each eye until the
// two are seen as one. They shine in green and are dark in all three colours round it. The lens shows red a little larger and blue a
// little smaller, so away from the middle a window stands at another place for each colour.
module signs
  import goggle_pkg::*;
(
  input  logic             clk,
  input  logic             tab_we,
  input  logic [11:0]      tab_a,           // row of the small picture, word of eight pixels
  input  logic [15:0]      tab_d,           // two bits each, the leftmost pixel lowest: 0 nothing, 1 dark, 2 half as bright as 3
  input  logic [7:0]       light,           // how bright 3 is
  input  logic [1:0][25:0] shape,           // for each window: its rows, its words, and the row and the word where it begins in the small picture
  input  logic [1:0][31:0] place,           // row and column on the screen, and how far red stands further down and to the right, and blue the other way
  input  logic [10:0]      row,             // of the screen, long before its first pixels
  input  logic [1:0]       i_c,             // colour and group of eight pixels, one after the other from the left
  input  logic [8:0]       i_g,
  output logic [7:0]       taken,           // five clocks later: which pixels belong to a sign
  output logic [7:0][7:0]  o_px
);
  typedef struct packed {logic [6:0] rows, words; logic [5:0] first_row, first_word;} shape_t;
  typedef struct packed {logic signed [4:0] apart_rows; logic [10:0] row; logic signed [3:0] apart_cols; logic [11:0] col;} place_t;
  logic [1:0]            hit;
  logic [1:0][5:0]       at_row, at_word;
  logic [1:0][3:0][11:0] col;               // by window and colour: where it begins
  for (genvar i = 0; i < 2; i++) begin : window
    shape_t           s;
    place_t           p;
    logic [3:0]       level;                // does it reach this row, and which of its rows is it
    logic [3:0][5:0]  its_row;
    logic [9:0]       right;
    assign {s, p} = {shape[i], place[i]};
    for (genvar c = 0; c < 4; c++) begin : colour
      logic signed [11:0] down, across;
      assign down   = signed'({1'b0, row}) - signed'({1'b0, p.row}) - (c == 0 ? 12'(p.apart_rows) : c == 2 ? -12'(p.apart_rows) : 12'sd0);
      assign across = signed'(p.col) + (c == 0 ? 12'(p.apart_cols) : c == 2 ? -12'(p.apart_cols) : 12'sd0);
      always_ff @(posedge clk) begin
        level[c]   <= down >= 0 && down < signed'(12'(s.rows));
        its_row[c] <= s.first_row + down[5:0];
        col[i][c]  <= across;
      end
    end
    assign right = {1'b0, i_g} - {1'b0, col[i][i_c][11:3]};     // left of the window it is far more than its words
    always_ff @(posedge clk) begin
      hit[i]     <= level[i_c] && right < 10'(s.words);
      at_row[i]  <= its_row[i_c];
      at_word[i] <= s.first_word + right[5:0];
    end
  end

  // 3: the word for this group, and which window it belongs to. The one before it fills the group's left part
  logic [15:0]     q3, q4;
  logic [1:0]      hit3, hit4;
  logic            first3;
  logic [1:0][2:0] by;                      // pixels that a window stands right of a whole group
  logic [1:0]      c2, c3, c4;
  logic [7:0][1:0] px4;
  ram #(.W(16), .D(4096)) picture (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1),
    .ra(hit[0] ? {at_row[0], at_word[0]} : {at_row[1], at_word[1]}), .rd(q3));
  delay #(.W(2), .N(2)) hold_hit (.clk, .d({hit[1] && !hit[0], hit[0]}), .q(hit3));
  delay #(.W(1), .N(3)) hold_first (.clk, .d(i_g == 0), .q(first3));
  delay #(.W(2), .N(2)) hold_c (.clk, .d(i_c), .q(c2));
  function automatic logic [15:0] part(input logic [15:0] now, last, input logic [2:0] by);
    logic [31:0] both;
    both = {now, last} << {by, 1'b0};
    part = both[31:16];
  endfunction
  always_ff @(posedge clk) begin
    q4   <= q3;
    c3   <= c2;
    c4   <= c3;
    by   <= {col[1][c2][2:0], col[0][c2][2:0]};
    hit4 <= hit3;
    px4  <= part(hit3[0] ? q3 : '0, hit4[0] && !first3 ? q4 : '0, by[0]) | part(hit3[1] ? q3 : '0, hit4[1] && !first3 ? q4 : '0, by[1]);
    for (int k = 0; k < 8; k++) begin
      taken[k] <= px4[k] != 0;
      o_px[k]  <= c4 != 2'd1 || !px4[k][1] ? '0 : px4[k][0] ? light : light >> 1;
    end
  end
endmodule
