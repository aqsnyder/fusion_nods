// Signs for the wearer: battery, mode, the near setting, and a cross for trimming the heat. The microcontroller draws them into a small
// picture of 512 x 64 pixels, and two windows show a part of it each, anywhere on the screen, a little different for each eye until the
// two are seen as one. They appear in green only: the lens shows each colour at its own size, so white ones would have coloured rims.
module signs
  import goggle_pkg::*;
(
  input  logic             clk,
  input  logic             tab_we,
  input  logic [11:0]      tab_a,           // row of the small picture, word of eight pixels
  input  logic [15:0]      tab_d,           // two bits each, the leftmost pixel lowest: 0 nothing, 1 dark, 2 half as bright as 3
  input  logic [7:0]       light,           // how bright 3 is
  input  logic [1:0][25:0] shape,           // for each window: its rows, its words, and the row and the word where it begins in the small picture
  input  logic [1:0][31:0] place,           // row and column on the screen
  input  logic [10:0]      row,             // of the screen, long before its first pixels
  input  logic [1:0]       i_c,             // colour and group of eight pixels, one after the other from the left
  input  logic [8:0]       i_g,
  output logic [7:0]       taken,           // five clocks later: which pixels belong to a sign
  output logic [7:0][7:0]  o_px
);
  typedef struct packed {logic [6:0] rows, words; logic [5:0] first_row, first_word;} shape_t;
  logic [1:0]       level, hit;
  logic [1:0][5:0]  at_row, at_word;
  for (genvar i = 0; i < 2; i++) begin : window
    shape_t      s;
    logic [11:0] down;
    logic [9:0]  right;
    assign s     = shape[i];
    assign down  = {1'b0, row} - {1'b0, place[i][26:16]};
    assign right = {1'b0, i_g} - {1'b0, place[i][11:3]};
    always_ff @(posedge clk) begin
      level[i]   <= down < 12'(s.rows);     // above the window it is far more than that
      at_row[i]  <= s.first_row + down[5:0];
      hit[i]     <= level[i] && right < 10'(s.words);
      at_word[i] <= s.first_word + right[5:0];
    end
  end

  // 3: the word for this group, and which window it belongs to. The one before it fills the group's left part
  logic [15:0]     q3, q4;
  logic [1:0]      hit3, hit4;
  logic            first3;
  logic [1:0][2:0] by;                      // pixels that a window stands right of a whole group
  logic [1:0]      c4;
  logic [7:0][1:0] px4;
  ram #(.W(16), .D(4096)) picture (.wclk(clk), .we(tab_we), .wa(tab_a), .wd(tab_d), .rclk(clk), .re(1'b1),
    .ra(hit[0] ? {at_row[0], at_word[0]} : {at_row[1], at_word[1]}), .rd(q3));
  delay #(.W(2), .N(2)) hold_hit (.clk, .d({hit[1] && !hit[0], hit[0]}), .q(hit3));
  delay #(.W(1), .N(3)) hold_first (.clk, .d(i_g == 0), .q(first3));
  delay #(.W(2), .N(4)) hold_c (.clk, .d(i_c), .q(c4));
  assign by = {place[1][2:0], place[0][2:0]};
  function automatic logic [15:0] part(input logic [15:0] now, last, input logic [2:0] by);
    logic [31:0] both;
    both = {now, last} >> (5'd16 - {1'b0, by, 1'b0});
    part = both[15:0];
  endfunction
  always_ff @(posedge clk) begin
    q4   <= q3;
    hit4 <= hit3;
    px4  <= part(hit3[0] ? q3 : '0, hit4[0] && !first3 ? q4 : '0, by[0]) | part(hit3[1] ? q3 : '0, hit4[1] && !first3 ? q4 : '0, by[1]);
    for (int k = 0; k < 8; k++) begin
      taken[k] <= px4[k] != 0;
      o_px[k]  <= c4 != 2'd1 || !px4[k][1] ? '0 : px4[k][0] ? light : light >> 1;
    end
  end
endmodule
