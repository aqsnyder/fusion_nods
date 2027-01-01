// The table of a lens: for every 64th column and row, where to look in the other picture. For each row it is asked for it
// works out that row's line of points, one row ahead, and hands it out in stretches of 64 pixels.
module mesh
  import goggle_pkg::*;
#(
  parameter int NX = 41, parameter int NY = 29, parameter int NC = 3,     // points across, points down, tables
  parameter int AN = $clog2(NX * NY * NC)
) (
  input  logic          clk, rst,
  input  logic          we_u, we_v,         // a point of the table: 12.8, counted from BIAS
  input  logic [AN-1:0] wa,
  input  logic [19:0]   wd,
  input  logic signed [NC-1:0][15:0] trim_u, trim_v,        // 7.8: moves a whole table
  input  logic          start,              // the row worked out last comes into use; work out row y
  input  logic [10:0]   y,
  input  logic [1:0]    c,                  // table and stretch to hand out, two clocks later
  input  logic [5:0]    x,
  output stretch_t      s
);
  // Two points for each column, the one above y and the one below, one after the other
  logic          go, below, half;
  logic [1:0]    ic;
  logic [5:0]    ix, fy;
  logic [AN-1:0] first;
  always_ff @(posedge clk) begin
    if (rst) begin
      go   <= 1'b0;
      half <= 1'b0;
    end else if (start) begin
      go    <= 1'b1;
      half  <= ~half;
      below <= 1'b0;
      ic    <= '0;
      ix    <= '0;
      fy    <= y[5:0];
      first <= AN'(y[10:6] * NX);
    end else if (go) begin
      below <= ~below;
      if (below) begin
        ix <= ix + 6'd1;
        if (ix == 6'(NX - 1)) begin
          ix    <= '0;
          ic    <= ic + 2'd1;
          first <= first + AN'(NX * NY);
          if (ic == 2'(NC - 1)) go <= 1'b0;
        end
      end
    end
  end

  logic [AN-1:0] ra;
  logic [19:0]   nu, nv;
  always_ff @(posedge clk) ra <= first + AN'(ix) + (below ? AN'(NX) : '0);
  ram #(.W(20), .D(NX * NY * NC)) points_u (.wclk(clk), .we(we_u), .wa, .wd, .rclk(clk), .re(1'b1), .ra, .rd(nu));
  ram #(.W(20), .D(NX * NY * NC)) points_v (.wclk(clk), .we(we_v), .wa, .wd, .rclk(clk), .re(1'b1), .ra, .rd(nv));

  typedef struct packed { logic on, below; logic [1:0] c; logic [5:0] x; } tag_t;
  tag_t t3, t4, t5, t6;
  delay #(.W($bits(tag_t)), .N(3)) tags (.clk, .d({go, below, ic, ix}), .q(t3));

  // Between them, in proportion: p = above * 64 + (below - above) * fy, 12.14
  logic        [19:0] au, av, bu, bv, cu, cv;
  logic signed [15:0] du4, dv4;
  logic signed [22:0] mu, mv;
  logic        [25:0] pu, pv, qu, qv;
  always_ff @(posedge clk) begin
    t4 <= t3; t5 <= t4; t6 <= t5;
    if (!t3.below) begin au <= nu; av <= nv; end
    du4 <= 16'(nu - au);
    dv4 <= 16'(nv - av);
    bu  <= au;
    bv  <= av;
    mu  <= du4 * $signed({1'b0, fy});
    mv  <= dv4 * $signed({1'b0, fy});
    cu  <= bu;
    cv  <= bv;
    pu  <= {cu, 6'd0} + 26'(mu) + 26'(signed'({trim_u[t5.c], 6'd0}));
    pv  <= {cv, 6'd0} + 26'(mv) + 26'(signed'({trim_v[t5.c], 6'd0}));
    if (t6.on && t6.below) begin qu <= pu; qv <= pv; end    // the point to the left
  end

  // From one point to the next: start and steps, then the slope by long division, one bit in each clock
  logic               we7;
  logic         [8:0] wa7;
  logic signed [22:0] eu;
  logic signed [21:0] ev;
  logic        [21:0] ru;
  logic        [22:0] rv;
  always_ff @(posedge clk) begin
    we7 <= t6.on && t6.below && t6.x != 0;
    wa7 <= {~half, t6.c, t6.x - 6'd1};
    eu  <= 23'(pu - qu);
    ev  <= 22'(pv - qv);
    ru  <= 22'((qu + 26'd8) >> 4);
    rv  <= 23'((qv + 26'd4) >> 3);
  end
  localparam int B = 12;
  logic         [B:0]        on;
  logic         [B:0]        neg;
  logic         [B:0]  [8:0] at;
  logic         [B:0] [15:0] den;
  logic         [B:0] [16:0] rem;
  logic         [B:0] [12:0] quo;
  always_ff @(posedge clk) begin
    on[0]  <= we7;
    neg[0] <= ev[21];
    at[0]  <= wa7;
    den[0] <= eu[21:6];
    rem[0] <= 17'(ev[21] ? (-ev) >>> 6 : ev >>> 6);
    quo[0] <= '0;
    for (int i = 0; i < B; i++) begin
      on[i+1]  <= on[i];
      neg[i+1] <= neg[i];
      at[i+1]  <= at[i];
      den[i+1] <= den[i];
      if ({rem[i][15:0], 1'b0} >= {1'b0, den[i]}) begin
        rem[i+1] <= {rem[i][15:0], 1'b0} - {1'b0, den[i]};
        quo[i+1] <= {quo[i][11:0], 1'b1};
      end else begin
        rem[i+1] <= {rem[i][15:0], 1'b0};
        quo[i+1] <= {quo[i][11:0], 1'b0};
      end
    end
  end

  logic [8:0]  hand;
  logic [79:0] line;
  logic [13:0] slope;
  assign hand = {half, c, x};
  ram #(.W(80), .D(512)) line_ram (.wclk(clk), .we(we7), .wa(wa7),
    .wd({ru, rv, 18'((eu + 23'sd8) >>> 4), 17'((ev + 22'sd8) >>> 4)}), .rclk(clk), .re(1'b1), .ra(hand), .rd(line));
  ram #(.W(14), .D(512)) slope_ram (.wclk(clk), .we(on[B]), .wa(at[B]),
    .wd(neg[B] ? -{1'b0, quo[B]} : {1'b0, quo[B]}), .rclk(clk), .re(1'b1), .ra(hand), .rd(slope));
  assign s = {line, slope};
endmodule
