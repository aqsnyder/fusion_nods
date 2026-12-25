// Notes when the thermal core's pictures come, and how many rows they have. FLIR says only roughly how long the core takes from the sync to its first pixel, and
// a row has to be there in time: so the microcontroller moves the sync until that pixel comes when it is wanted (firmware/app/core.c).
module arrival (
  input  logic        clk, rst,             // rst as long as no picture runs
  input  logic [21:0] t,                    // clock of the frame
  input  logic        i_valid, i_first, i_row,      // from capture.sv
  output logic [31:0] sent                  // CORE_SENT in regs/status.csv
);
  logic [11:0] rows;
  always_ff @(posedge clk) begin
    if (rst) {sent, rows} <= '0;
    else if (i_valid && i_first) {sent, rows} <= {t[21:2], rows, 12'd1};
    else if (i_valid && i_row) rows <= rows + 12'd1;
  end
endmodule
