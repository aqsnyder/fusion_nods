// Takes the thermal core's parallel picture into the main clock.
module capture (
  input  logic        pclk, vsync, valid,   // the core's own clock, 27 MHz; vsync low between pictures
  input  logic [15:0] data,
  input  logic        clk, rst,
  output logic        o_valid,              // at most every fourth clock
  output logic        o_first, o_row,       // first pixel of a picture, of a row
  output logic [15:0] o_px,
  output logic        alive                 // a picture has begun within the last 28 ms
);
  logic        v1 = 1'b0, seen = 1'b0, we = 1'b0;
  logic [17:0] wd;
  always_ff @(posedge pclk) begin
    v1   <= valid;
    we   <= valid;
    wd   <= {valid && !v1 && !seen, valid && !v1, data};
    seen <= valid || (seen && vsync);
  end

  logic        some, re;
  logic [1:0]  gap;
  logic [21:0] quiet;
  logic [17:0] rd;
  fifo_async #(.W(18)) bridge (.wclk(pclk), .we, .wd, .rclk(clk), .rrst(rst), .re, .some, .rd);
  assign re = some && gap == 0;
  always_ff @(posedge clk) begin
    o_valid <= re;
    {o_first, o_row, o_px} <= rd;
    if (rst) begin
      gap   <= '0;
      quiet <= '1;
      alive <= 1'b0;
    end else begin
      gap <= re ? 2'd3 : gap == 0 ? 2'd0 : gap - 2'd1;
      if (re && rd[17]) quiet <= '0;
      else if (!(&quiet)) quiet <= quiet + 22'd1;
      alive <= !(&quiet);
    end
  end
endmodule
