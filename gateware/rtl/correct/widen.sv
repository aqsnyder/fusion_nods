// At night a camera can add 2 x 2 of its pixels itself and send half the rows and columns. This block hands each of them on four
// times, so that all that follows sees the same picture as by day. The night filter behind it rounds off the steps.
module widen
  import goggle_pkg::*;
(
  input  logic        clk, rst,
  input  logic        on,                   // off: the picture passes through
  input  logic [11:0] cam_row,              // clocks between the rows handed on
  input  logic [11:0] cam_rows,             // how many of them the picture has
  input  logic        i_frame, i_row, i_valid,      // one row more above and below than the picture has, here too
  input  logic [47:0] i_px,
  output logic        o_frame, o_row, o_valid,
  output logic [47:0] o_px
);
  localparam int GROUPS = 3840 / 8;         // groups of four in half a row

  // One row is written while the one before it is handed on
  logic        bank, full;
  logic [8:0]  wa;
  logic [10:0] got;
  logic        room;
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
      room <= wa != 9'(GROUPS - 1);
      full <= wa == 9'(GROUPS - 1);
    end
  end

  // Every row twice, but the one above the picture and the one below it once
  logic        play, again, first, from;
  logic [11:0] n;
  logic [10:0] last;                        // the row below the picture
  always_ff @(posedge clk) begin
    last <= cam_rows[11:1] + 11'd1;
    if (rst || !on) play <= 1'b0;
    else if (full) begin
      play  <= 1'b1;
      n     <= '0;
      from  <= bank;
      first <= got == 0;
      again <= got != 0 && got != last;
    end else if (play) begin
      n <= n + 12'd1;
      if (n == cam_row - 12'd1) begin
        n     <= '0;
        again <= 1'b0;
        play  <= again;
      end
    end
  end

  logic [11:0] g;
  logic        go, go3, right3;
  logic [47:0] rd;
  assign g = n - 12'd4;
  always_ff @(posedge clk) go <= play && n >= 12'd3 && n < 12'd3 + 12'(2 * GROUPS);
  ram #(.W(48), .D(1024)) row_ram (.wclk(clk), .we(i_valid && room), .wa({bank, wa}), .wd(i_px), .rclk(clk), .re(1'b1), .ra({from, g[9:1]}), .rd(rd));
  delay #(.W(2), .N(2)) hold (.clk, .d({go, g[0]}), .q({go3, right3}));

  always_ff @(posedge clk) begin
    if (on) begin
      o_row   <= play && n == 0;
      o_frame <= play && n == 0 && first;
      o_valid <= go3;
      o_px    <= right3 ? {{2{rd[47:36]}}, {2{rd[35:24]}}} : {{2{rd[23:12]}}, {2{rd[11:0]}}};
    end else {o_frame, o_row, o_valid, o_px} <= {i_frame, i_row, i_valid, i_px};
  end
endmodule
