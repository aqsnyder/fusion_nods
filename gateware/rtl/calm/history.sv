// What is known from the pictures before, for one eye: 16 bits for every pixel of a night picture, the average and its count, in the
// LPDDR4. The last picture's are read from where the head has turned them, while the new ones are written beside them.
//
// The microcontroller works out from the motion sensor how far each tile of 128 x 128 pixels has moved, and writes it into the table
// before the picture comes to it: the picture's number in the upper 4 bits, then rows down and columns to the right in 8 bits each, with
// a sign. A tile with an old number, or with -128 rows, starts afresh, and so does everything when the memory did not keep up.
module history
  import goggle_pkg::*;
(
  input  logic         clk, rst, on,
  input  logic         steady,              // the picture that comes in is worth keeping
  input  logic [10:0]  rows,                // of a picture
  input  logic         vs,                  // a picture begins
  input  logic [3:0]   picture,             // its number, from the next clock on
  input  logic         tab_we,
  input  logic [7:0]   tab_a,               // tile row, tile
  input  logic [19:0]  tab_d,
  input  logic         start,               // work on a row begins: `next` is its number, k from the next clock on
  input  logic [10:0]  next, k, c,
  output logic [15:0]  old7,                // what is known of column c, seven clocks later. 0 is nothing
  input  logic         keep_valid,          // what is to be known next time, pixel by pixel
  input  logic [15:0]  keep,
  output logic         good, safe, late,    // there is a picture to go back to; the one that is written now is there as a whole; a row came too late
  output axi_out_t     mem_o,
  input  axi_in_t      mem_i
);
  localparam int TILES = NIGHT_COLS / 128;

  // Two pictures lie in the memory, and `side` is the one that is written. The other one is good when all of it was written.
  // A row takes 4 KB there: 64 words of 512 bits, 32 pixels in each. The pixels stand in the words 4 to 63
  logic active, side, broken, overrun, quiet, whole;
  assign safe = active && whole && quiet && !broken && steady;
  always_ff @(posedge clk) begin
    if (rst) {active, side, good, broken} <= '0;
    else if (vs) begin
      active <= on;
      side   <= ~side;
      good   <= safe;
      broken <= !quiet;
    end else if (overrun) broken <= 1'b1;
  end

  // While a row is worked on, the past of the next one is fetched: for each tile five words, enough for every shift
  logic [19:0]        entry;
  logic [10:0]        row, wanted_row;
  logic [3:0]         tile, back;           // tile that is asked for, and tile whose words come in
  logic [1:0]         step;
  logic               wanted, busy, asking, expired, known, back_done, last;
  logic [TILES-1:0]   sure;                 // tiles of this fetch about which something is known
  logic [1:0][TILES-1:0] there;             // the same, once they have come, for even and odd rows
  logic signed [11:0] from;
  logic signed [6:0]  word;
  logic               ar_valid;
  logic [23:0]        ar_addr;
  logic [2:0]         ar_len;
  ram #(.W(20), .D(512)) shifts (.wclk(clk), .we(tab_we), .wa({1'b0, tab_a}), .wd(tab_d), .rclk(clk), .re(1'b1), .ra({1'b0, row[10:7], tile}), .rd(entry));
  assign last  = !next[0];
  assign from  = signed'({1'b0, row}) + 12'(signed'(entry[15:8]));
  assign word  = signed'({1'b0, tile, 2'b0}) + 7'(signed'(entry[7:5]));             // -4 to 59
  assign known = entry[19:16] == picture && entry[15:8] != 8'h80 && from >= 0 && from < signed'({1'b0, rows});
  always_ff @(posedge clk) begin
    late <= 1'b0;
    if (rst) {wanted, busy, asking, expired, ar_valid, step, tile, sure, there} <= '0;
    else begin
      if (vs) begin
        {wanted, wanted_row} <= {1'b1, 11'd0};
        expired <= 1'b1;
        there   <= '0;
      end else if (start) begin
        wanted     <= next + 11'd1 < rows;
        wanted_row <= next + 11'd1;
        expired    <= 1'b1;                 // what has not come by now is too late
        late       <= busy && !expired;
        there[last] <= '0;                // the row before is done
      end else if (wanted && !busy) begin
        wanted <= 1'b0;
        if (good && on) begin
          {busy, asking}        <= '1;
          {expired, tile, step} <= '0;
          row <= wanted_row;
        end
      end
      if (asking && !ar_valid) begin
        step <= step + 2'd1;                // the table needs two clocks
        if (step == 2'd2) begin
          sure[tile] <= known;
          ar_valid   <= 1'b1;
          ar_addr    <= {~side, known ? from[10:0] : 11'd0, 6'(word + 7'sd4), 6'd0};
          ar_len     <= word > 7'sd55 ? 3'(7'sd59 - word) : 3'd4;
        end
      end
      if (ar_valid && mem_i.ar_ready) begin
        ar_valid <= 1'b0;
        step     <= '0;
        tile     <= tile + 4'd1;
        asking   <= tile != 4'(TILES - 1);
      end
      if (back_done) begin
        if (!expired) there[row[0]][back] <= sure[back];
        busy <= back != 4'(TILES - 1);
      end
    end
  end

  // Every word of 512 bits is laid down as eight of 64. Five places for each tile
  logic [511:0] box;
  logic [3:0]   left;
  logic         ends, r_ready;
  logic [6:0]   base, place;
  assign r_ready   = left <= 4'd1;
  assign back_done = left == 4'd1 && ends;
  always_ff @(posedge clk) begin
    if (rst || !busy) {left, ends, base, place, back} <= '0;
    else begin
      if (mem_i.r_valid && r_ready) begin
        left <= 4'd8;
        ends <= mem_i.r_last;
      end else if (left != 0) left <= left - 4'd1;
      if (left == 4'd1) begin
        place <= ends ? base + 7'd5 : place + 7'd1;
        if (ends) begin
          base <= base + 7'd5;
          back <= back + 4'd1;
        end
      end
    end
    box <= mem_i.r_valid && r_ready ? mem_i.r_data : {64'd0, box[511:64]};
  end

  // The pixel for column c. The shift of its tile is remembered from the fetch
  logic signed [7:0]  right2;
  logic [10:0]        c2, ra4;
  logic [7:0]         off3;
  logic [6:0]         five3;
  logic signed [12:0] col3;
  logic               flag3, ok4, ok6;
  logic [1:0]         lane4, lane6;
  logic [63:0]        rd6;
  ram #(.W(8), .D(512)) moved (.wclk(clk), .we(asking && !ar_valid && step == 2'd2), .wa({4'd0, row[0], tile}), .wd(entry[7:0]),
    .rclk(clk), .re(1'b1), .ra({4'd0, k[0], c[10:7]}), .rd(right2));
  ram #(.W(64), .D(2048)) row_ram (.wclk(clk), .we(left != 0), .wa({row[0], place, 3'(4'd8 - left)}), .wd(box[63:0]), .rclk(clk), .re(1'b1), .ra(ra4), .rd(rd6));
  delay #(.W(11), .N(2)) hold2 (.clk, .d(c), .q(c2));
  delay #(.W(3), .N(2)) hold6 (.clk, .d({ok4, lane4}), .q({ok6, lane6}));
  always_ff @(posedge clk) begin
    off3  <= 8'(c2[6:0]) + 8'(right2[4:0]);
    five3 <= 7'({c2[10:7], 2'b0}) + 7'(c2[10:7]);
    col3  <= signed'({2'b0, c2}) + 13'(right2);
    flag3 <= c2 < 11'(NIGHT_COLS) && there[k[0]][c2[10:7]];
    ra4   <= {k[0], five3 + 7'(off3[7:5]), off3[4:2]};
    lane4 <= off3[1:0];
    ok4   <= flag3 && col3 >= 0 && col3 < 13'(NIGHT_COLS);
    old7  <= ok6 ? rd6[16*lane6 +: 16] : '0;
  end

  // Writing. The pixels gather in a ring that holds a little more than a row, and leave as whole words
  logic [8:0]   wp, rp;
  logic [1:0]   nth;
  logic [47:0]  three;
  logic [63:0]  rd;
  logic         put, loading, took, aw_valid, w_valid;
  logic [3:0]   n;
  logic [5:0]   waiting, answers;           // whole words in the ring, and words sent without an answer yet
  logic [10:0]  w_row;
  logic [5:0]   w_word;
  logic [23:0]  aw_addr;
  logic [511:0] w_data;
  assign put     = keep_valid && nth == 2'd3 && active && !broken;
  assign overrun = put && wp[2:0] == 3'd7 && waiting >= 6'd61;
  assign took    = loading && n == 4'd10;
  assign quiet   = waiting == 0 && !loading && !aw_valid && !w_valid && answers == 0;
  ram #(.W(64), .D(512)) ring (.wclk(clk), .we(put), .wa(wp), .wd({keep, three}), .rclk(clk), .re(1'b1), .ra(rp), .rd);
  always_ff @(posedge clk) begin
    if (rst || vs) begin
      {wp, rp, nth, waiting, w_row, whole} <= '0;
      w_word <= 6'd4;
    end else begin
      if (keep_valid) begin
        nth   <= nth + 2'd1;
        three <= {keep, three[47:16]};
      end
      if (put) wp <= wp + 9'd1;
      if (loading && n < 4'd8) rp <= rp + 9'd1;
      waiting <= broken ? '0 : waiting + 6'(put && wp[2:0] == 3'd7) - 6'(took);
      if (took) begin
        w_word <= w_word == 6'd63 ? 6'd4 : w_word + 6'd1;
        if (w_word == 6'd63) begin
          w_row <= w_row + 11'd1;
          whole <= w_row + 11'd1 == rows;
        end
      end
    end
    if (rst) {loading, n, aw_valid, w_valid, answers} <= '0;
    else begin
      n <= loading ? n + 4'd1 : '0;
      if (took) loading <= 1'b0;
      else if (!loading && !aw_valid && !w_valid && waiting != 0 && answers < 6'd60 && !broken && !vs) loading <= 1'b1;
      if (took) {aw_valid, w_valid} <= '1;
      else begin
        if (mem_i.aw_ready) aw_valid <= 1'b0;
        if (mem_i.w_ready)  w_valid  <= 1'b0;
      end
      answers <= answers + 6'(took) - 6'(mem_i.b_valid);
    end
    if (took) aw_addr <= {side, w_row, w_word, 6'd0};
    if (loading && n >= 4'd2 && !took) w_data <= {rd, w_data[511:64]};
  end

  assign mem_o = '{ar_valid: ar_valid, ar_addr: ar_addr, ar_len: ar_len, r_ready: r_ready, aw_valid: aw_valid, aw_addr: aw_addr, w_valid: w_valid, w_data: w_data};
endmodule
