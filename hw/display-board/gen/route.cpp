// route: the autorouter for the supplies and the logic of boards D and F and the screen adapter. A grid maze router with
// rip-up: every net is routed as if it were alone but pays for copper it would touch, the price rises each round, and it
// stops when nothing touches. Nets may have different widths, and after the first round only nets that touch another are
// routed again. At the end every net looks once more for a shorter way past the others, because high prices leave detours behind.
//
//   g++ -O2 -o route route.cpp && ./route [GRUDGE GROWTH CEILING] < WORK/route.in > WORK/route.out
//
// Input, from `layout.py build` (millimetres):
//   area X0 Y0 X1 Y1 GRID              the board; its edges arrive as obstacles
//   layers N COST...                   signal layers and what a millimetre costs on each, 0 is the top; a via goes
//                                      through all of them
//   net NAME WIDTH VIA CLASS_CLEARANCE
//   term NET GROUP LAYERMASK x0 y0 x1 y1     copper of the net; terms of one group are already joined
//   block NET LAYERMASK CLEARANCE x0 y0 x1 y1   copper or keep-out; NET is the net it belongs to, or -
//   seg NET LAYERMASK CLEARANCE x0 y0 x1 y1 HALFWIDTH    a round-ended obstacle: a track, or a via with x0 = x1
// Output: "track NET LAYER WIDTH x0 y0 x1 y1", "via NET x y DIAMETER", and "open NET" for what did not route.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <queue>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

struct Box { int net, group, mask; double clr, x0, y0, x1, y1, hw; bool seg; };
struct Net { string name; double width, via, clr; vector<Box> terms; int groups = 0; };
struct Step { int layer, cell; };

double X0, Y0, X1, Y1, G;
int W, H, L = 1;
vector<Net> nets;
map<string, int> ids;
vector<Box> blocks;
vector<double> layerCost;

double px(int c) { return X0 + (c % W) * G; }
double py(int c) { return Y0 + (c / W) * G; }

double dist(const Box &b, double x, double y) {
    if (b.seg) {
        double dx = b.x1 - b.x0, dy = b.y1 - b.y0, l = dx * dx + dy * dy;
        double t = l == 0 ? 0 : max(0.0, min(1.0, ((x - b.x0) * dx + (y - b.y0) * dy) / l));
        return hypot(x - b.x0 - t * dx, y - b.y0 - t * dy) - b.hw;
    }
    double dx = max({b.x0 - x, 0.0, x - b.x1}), dy = max({b.y0 - y, 0.0, y - b.y1});
    return hypot(dx, dy);
}

template <class F> void around(double x0, double y0, double x1, double y1, double r, F f) {
    int i0 = max(0, (int)floor((min(x0, x1) - r - X0) / G)), i1 = min(W - 1, (int)ceil((max(x0, x1) + r - X0) / G));
    int j0 = max(0, (int)floor((min(y0, y1) - r - Y0) / G)), j1 = min(H - 1, (int)ceil((max(y0, y1) + r - Y0) / G));
    for (int j = j0; j <= j1; j++)
        for (int i = i0; i <= i1; i++) f(j * W + i);
}

int main(int argc, char **argv) {
    // how hard a clash is punished: each time it happens, growth per round, ceiling. Try others if a net stays stuck.
    const double grudge = argc > 1 ? atof(argv[1]) : 3.0, growth = argc > 2 ? atof(argv[2]) : 1.3;
    const double ceiling = argc > 3 ? atof(argv[3]) : 20.0;
    string line;
    while (getline(cin, line)) {
        istringstream s(line);
        string k, n;
        s >> k;
        if (k == "area") {
            s >> X0 >> Y0 >> X1 >> Y1 >> G;
            W = lround((X1 - X0) / G) + 1;
            H = lround((Y1 - Y0) / G) + 1;
        } else if (k == "layers") {
            s >> L;
            for (double c; s >> c;) layerCost.push_back(c);
        }
        else if (k == "net") {
            Net t;
            s >> t.name >> t.width >> t.via >> t.clr;
            ids[t.name] = nets.size();
            nets.push_back(t);
        } else if (k == "term") {
            Box b{};
            s >> n >> b.group >> b.mask >> b.x0 >> b.y0 >> b.x1 >> b.y1;
            Net &t = nets[ids.at(n)];
            t.groups = max(t.groups, b.group + 1);
            t.terms.push_back(b);
        } else if (k == "block" || k == "seg") {
            Box b{};
            b.seg = k == "seg";
            s >> n >> b.mask >> b.clr >> b.x0 >> b.y0 >> b.x1 >> b.y1;
            if (b.seg) s >> b.hw;
            b.net = ids.count(n) ? ids[n] : -1;
            blocks.push_back(b);
        }
    }
    const int N = nets.size(), C = W * H;
    // what fixed copper forbids, per net: bit = layer for a track, bit 7 for a via
    vector<vector<unsigned char>> fixedMap(N, vector<unsigned char>(C, 0));
    for (int n = 0; n < N; n++)
        for (auto &b : blocks) {
            if (b.net == n) continue;
            double c = b.clr < 0 ? 0 : max(b.clr, nets[n].clr);
            double rt = c + nets[n].width / 2 - 1e-6, rv = c + nets[n].via / 2 - 1e-6;
            around(b.x0, b.y0, b.x1, b.y1, rv + b.hw, [&](int cell) {
                double d = dist(b, px(cell), py(cell));
                if (d < rt) fixedMap[n][cell] |= b.mask;
                if (d < rv) fixedMap[n][cell] |= 128;
            });
        }
    // what routed nets occupy: for a track of another net on layer l, and for a via
    vector<double> widths;                                // one map per track width: how close a track may come depends on its own
    vector<int> kind(N);
    for (int n = 0; n < N; n++) {
        auto it = find(widths.begin(), widths.end(), nets[n].width);
        kind[n] = it - widths.begin();
        if (it == widths.end()) widths.push_back(nets[n].width);
    }
    const int Q = widths.size();
    vector<vector<short>> occT(L * Q, vector<short>(C, 0));
    vector<short> occV(C, 0);
    vector<vector<float>> histT(L, vector<float>(C, 0));
    vector<float> histV(C, 0);
    vector<vector<vector<Step>>> routes(N);               // per net: its paths, ends included
    vector<vector<int>> vias(N);
    const double D = 0.5, K = 0.15;                       // every via, every clearance between routed nets
    const double HOLES = 0.28 + 0.2;                      // the middles of two holes of a net: the fab wants 0.28 mm between them
    vector<int> mark(C, 0);
    int tick = 0;
    auto stamp = [&](int n, int sign) {
        double wt = nets[n].width / 2, wv = nets[n].via / 2;
        auto disc = [&](vector<short> &m, int cell, double r) {
            around(px(cell), py(cell), px(cell), py(cell), r, [&](int c) {
                if (mark[c] != tick && hypot(px(c) - px(cell), py(c) - py(cell)) < r - 1e-6) { mark[c] = tick; m[c] += sign; }
            });
        };
        for (int l = 0; l < L; l++)
            for (int q = 0; q < Q; q++) {
                tick++;
                for (auto &p : routes[n]) for (auto &s : p) if (s.layer == l) disc(occT[l * Q + q], s.cell, wt + K + widths[q] / 2);
                for (int c : vias[n]) disc(occT[l * Q + q], c, wv + K + widths[q] / 2);
            }
        tick++;
        for (auto &p : routes[n]) for (auto &s : p) disc(occV, s.cell, wt + K + D / 2);
        for (int c : vias[n]) disc(occV, c, wv + K + D / 2);
    };
    const int DX[] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[] = {0, 1, 1, 1, 0, -1, -1, -1};
    vector<char> open(N, 0), again(N, 1);
    double price = 0.5;
    // the best way for one net past everything that is there
    auto lead = [&](int n) {
        Net &t = nets[n];
        routes[n].clear();
        vias[n].clear();
        open[n] = 0;
        vector<char> joined(t.groups, 0);
        vector<vector<int>> label(L, vector<int>(C, -1));         // which group's copper a cell lies on
        for (auto &b : t.terms)
            around(b.x0, b.y0, b.x1, b.y1, 0, [&](int c) {
                if (dist(b, px(c), py(c)) > 1e-6) return;
                for (int l = 0; l < L; l++)
                    if (b.mask >> l & 1) label[l][c] = b.group;
            });
        vector<char> crowded(C, 0);                               // too close to a hole that the net has already
        auto hole = [&](double x, double y) {
            around(x, y, x, y, HOLES, [&](int c) { if (hypot(px(c) - x, py(c) - y) < HOLES - 1e-6) crowded[c] = 1; });
        };
        for (auto &b : blocks)
            if (b.net == n && b.seg && b.x0 == b.x1 && b.y0 == b.y1 && b.mask == (1 << L) - 1) hole(b.x0, b.y0);
        joined[0] = 1;
        for (int k = 1; k < t.groups; k++) {
            vector<float> best(C * L, 1e18f);
            vector<int> from(C * L, -1);
            priority_queue<pair<float, int>, vector<pair<float, int>>, greater<>> q;
            auto seed = [&](int l, int c) { if (best[l * C + c] > 0) { best[l * C + c] = 0; q.push({0, l * C + c}); } };
            for (int l = 0; l < L; l++)
                for (int c = 0; c < C; c++)
                    if (label[l][c] >= 0 && joined[label[l][c]]) seed(l, c);
            for (auto &p : routes[n]) for (auto &s : p) seed(s.layer, s.cell);
            for (int c : vias[n]) for (int l = 0; l < L; l++) seed(l, c);
            int end = -1;
            while (!q.empty()) {
                auto [d, u] = q.top();
                q.pop();
                if (d > best[u]) continue;
                int l = u / C, c = u % C;
                if (label[l][c] >= 0 && !joined[label[l][c]]) { end = u; break; }
                int i = c % W, j = c / W;
                for (int m = 0; m < 8; m++) {
                    int a = i + DX[m], b = j + DY[m];
                    if (a < 0 || b < 0 || a >= W || b >= H) continue;
                    int e = b * W + a;
                    if (fixedMap[n][e] >> l & 1) continue;
                    float len = m % 2 ? 1.414f : 1.0f;
                    int pu = from[u];                               // a small charge for every bend
                    float bend = pu >= 0 && pu / C == l && (c - pu % C) != (e - c) ? 0.6f : 0;
                    float w = d + len * (layerCost[l] + histT[l][e] + price * occT[l * Q + kind[n]][e]) + bend;
                    if (w < best[l * C + e]) { best[l * C + e] = w; from[l * C + e] = u; q.push({w, l * C + e}); }
                }
                if (!(fixedMap[n][c] & 128) && !crowded[c])
                    for (int o = 0; o < L; o++) {
                        if (o == l) continue;
                        float w = d + 14 + 8 * (histV[c] + price * occV[c]);
                        if (w < best[o * C + c]) { best[o * C + c] = w; from[o * C + c] = u; q.push({w, o * C + c}); }
                    }
            }
            if (end < 0) { open[n] = 1; break; }
            joined[label[end / C][end % C]] = 1;
            vector<Step> path;
            for (int u = end; u >= 0; u = from[u]) {
                path.push_back({u / C, u % C});
                if (from[u] >= 0 && from[u] / C != u / C) { vias[n].push_back(u % C); hole(px(u % C), py(u % C)); }
            }
            routes[n].push_back(path);
        }
        stamp(n, 1);
    };
    const int ROUNDS = 300;
    int round = 0, clashes = 1;
    for (; round < ROUNDS && clashes; round++, price = min(price * growth, ceiling)) {
        for (int k = 0; k < N; k++) {
            const int n = round % 2 ? N - 1 - k : k;              // back and forth, so that no net always chooses last
            if (!again[n] && round % 12) continue;                // now and then everybody, so that settled nets make room
            if (round) stamp(n, -1);
            lead(n);
        }
        // a clash: a cell of a net's own route that another net's stamp covers
        clashes = 0;
        for (int n = 0; n < N; n++) {
            stamp(n, -1);
            const int before = clashes;
            for (auto &p : routes[n])
                for (auto &s : p)
                    if (occT[s.layer * Q + kind[n]][s.cell]) { clashes++; histT[s.layer][s.cell] += grudge; }
            for (int c : vias[n])
                if (occV[c]) { clashes++; histV[c] += grudge; }
            again[n] = clashes > before;
            if (again[n] && round == ROUNDS - 1)
                for (auto &p : routes[n])
                    for (auto &s : p)
                        if (occT[s.layer * Q + kind[n]][s.cell]) { fprintf(stderr, "stuck: %s layer %d at %.2f %.2f\n", nets[n].name.c_str(), s.layer, px(s.cell), py(s.cell)); break; }
            stamp(n, 1);
        }
        if (round % 10 == 9 || !clashes) {
            string names;
            for (int n = 0; n < N; n++) if (again[n]) names += ' ' + nets[n].name;
            fprintf(stderr, "round %d: %d clashes%s\n", round + 1, clashes, names.c_str());
        }
    }
    // tidy up: what was dear once is free now, what another net holds is out of the question, and its old way stays open to every net
    auto touches = [&](int n) {
        for (auto &p : routes[n]) for (auto &s : p) if (occT[s.layer * Q + kind[n]][s.cell]) return true;
        for (int c : vias[n]) if (occV[c]) return true;
        return false;
    };
    if (!clashes) {
        for (auto &h : histT) fill(h.begin(), h.end(), 0.0f);
        fill(histV.begin(), histV.end(), 0.0f);
        price = 1e6;
        for (int turn = 0; turn < 4; turn++)
            for (int k = 0; k < N; k++) {
                const int n = turn % 2 ? N - 1 - k : k;
                if (open[n]) continue;
                auto way = routes[n];
                auto its = vias[n];
                stamp(n, -1);
                lead(n);
                stamp(n, -1);
                if (open[n] || touches(n)) { routes[n] = way; vias[n] = its; open[n] = 0; }
                stamp(n, 1);
            }
    }
    int bad = 0;
    for (int n = 0; n < N; n++) {
        Net &t = nets[n];
        if (open[n]) { printf("open %s\n", t.name.c_str()); bad++; }
        for (auto &p : routes[n])
            for (size_t a = 0; a + 1 < p.size();) {
                size_t b = a + 1;
                if (p[b].layer != p[a].layer) { a = b; continue; }
                int step = p[b].cell - p[a].cell;
                while (b + 1 < p.size() && p[b + 1].layer == p[a].layer && p[b + 1].cell - p[b].cell == step) b++;
                printf("track %s %d %.3f %.3f %.3f %.3f %.3f\n", t.name.c_str(), p[a].layer, t.width, px(p[a].cell),
                       py(p[a].cell), px(p[b].cell), py(p[b].cell));
                a = b;
            }
        sort(vias[n].begin(), vias[n].end());
        vias[n].erase(unique(vias[n].begin(), vias[n].end()), vias[n].end());
        for (int c : vias[n]) printf("via %s %.3f %.3f %.3f\n", t.name.c_str(), px(c), py(c), t.via);
    }
    fprintf(stderr, "%d nets, %d open, %d clashes left after %d rounds\n", N, bad, clashes, round);
    return bad || clashes ? 1 : 0;
}
