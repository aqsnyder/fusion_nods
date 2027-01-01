// route: the autorouter of the main board. Negotiated congestion on a grid: every net takes its cheapest way, pays
// for the room other nets already hold, and the price of a contested place rises until no two nets want it.
// Single nets may change layer anywhere a via fits. A differential pair is routed as one fat line, so its two
// tracks stay side by side; it may change layer with two vias placed across its direction.
//
//   g++ -O3 -march=native -fopenmp -o route route.cpp && ./route [ROUNDS [SECONDS [STATE [SEED]]]] < WORK/route.in > WORK/route.out
//
// STATE is a file the router keeps its routes in. The next run starts from them, with every net whose ends are the
// same and whose way is still free, so that a small change of the board takes a short run.
//
// Input, from `layout.py build` (millimetres):
//   area X0 Y0 X1 Y1 GRID
//   layers N COST...                        what a millimetre costs on each layer
//   zone X0 Y0 X1 Y1                        rows of balls 0.65 mm apart: a track may pass at 0.30 mm from a via there
//                                           (layout.py then moves it to the middle, 0.325 mm)
//   net NAME CLASS VIAS                     CLASS 0 fine, 1 wide; VIAS 0: may not change layer
//   term NAME GROUP LAYERMASK x0 y0 x1 y1   copper of the net; terms of one group are already joined
//   pair NAME
//   port NAME END LAYERMASK x y dx dy LEFT  where a pair may start (END 0) or end (1), which way it leaves, and
//                                           whether its P track is then on the left; mid is the point behind it
//   rect NAME|- LAYERMASK CLEARANCE x0 y0 x1 y1        fixed copper or keep-out
//   circ NAME|- LAYERMASK CLEARANCE x y RADIUS
//   hole NAME x y                                      a via that is there already
// Output: "track NAME LAYER x0 y0 x1 y1", "via NAME x y", "pair NAME x y LAYER x y LAYER ...", "open NAME".
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <queue>
#include <sstream>
#include <fstream>
#include <random>
#include <string>
#include <vector>
using namespace std;

// ---- radii of what moves: fine track, wide track, pair; and a via as its neighbours see it
const double CLR = 0.09, RT[3] = {0.045, 0.10, 0.125}, VR = 0.185, VRZ = 0.165, VV = 0.44, EPS = 1e-4;
const double PV = 0.25;                                 // half the distance between the two vias of a pair
const int BATCH = 4;                                    // threads
const int PSTEP = 8;                                    // cells a pair runs straight on both sides of its vias

struct Shape { int net, mask; double clr, x0, y0, x1, y1, r; bool c; };
struct Term { int group, mask; double x0, y0, x1, y1; };
struct Port { int end, mask, cell, mid, left; };
struct Net {
    string name; int cls = 0, vias = 1, groups = 0; bool pair = false;
    vector<Term> terms; vector<Port> ports;
    vector<vector<int>> paths; vector<int> via;         // nodes; cells
    vector<uint32_t> stamp; bool open = false; int fails = 0; size_t ends = 0; int i0 = 0, j0 = 0, i1 = 0, j1 = 0;  // a hash of its terminals
};

double X0, Y0, X1, Y1, G;
int W, H, L, C;
vector<double> cost_;
vector<Net> nets;
map<string, int> ids;
vector<Shape> shapes;
double zx0 = 1, zy0 = 1, zx1 = 0, zy1 = 0;

inline double px(int c) { return X0 + (c % W) * G; }
inline double py(int c) { return Y0 + (c / W) * G; }
inline int cellAt(double x, double y) { return (int)lround((y - Y0) / G) * W + (int)lround((x - X0) / G); }
inline bool inZone(int c) { double x = px(c), y = py(c); return x > zx0 && x < zx1 && y > zy0 && y < zy1; }

// maps: index m = class * L + layer for tracks, 3 * L for vias, 3 * L + 1 + layer for "beside a pair"
int M;
vector<vector<int16_t>> owner;                          // fixed copper: 0 free, n + 1 only net n, -1 nobody
vector<vector<uint8_t>> occ;
vector<vector<float>> hist;                             // per layer; hist[L] for vias

template <class F> void around(double x0, double y0, double x1, double y1, double r, F f) {
    int i0 = max(0, (int)floor((x0 - r - X0) / G)), i1 = min(W - 1, (int)ceil((x1 + r - X0) / G));
    int j0 = max(0, (int)floor((y0 - r - Y0) / G)), j1 = min(H - 1, (int)ceil((y1 + r - Y0) / G));
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) f(j * W + i);
}
double dist(const Shape &b, double x, double y) {
    double dx = max({b.x0 - x, 0.0, x - b.x1}), dy = max({b.y0 - y, 0.0, y - b.y1});
    return hypot(dx, dy) - b.r;
}
void claim(int16_t &o, int net) { o = net < 0 ? -1 : (o == 0 || o == net + 1) ? net + 1 : -1; }

struct Disc { vector<pair<int, int>> d; };
map<int, Disc> discs;
const Disc &disc(double r) {
    int k = lround(r * 1e4);
    auto it = discs.find(k);
    if (it != discs.end()) return it->second;
    Disc q;
    int n = ceil(r / G);
    for (int j = -n; j <= n; j++) for (int i = -n; i <= n; i++) if (hypot(i, j) * G < r - EPS) q.d.push_back({i, j});
    return discs[k] = q;
}
vector<vector<uint32_t>> mark;
uint32_t markNo = 0;
void put(Net &n, int m, int cell, double r) {
    int x = cell % W, y = cell / W;
    for (auto &d : disc(r).d) {
        int i = x + d.first, j = y + d.second;
        if (i < 0 || j < 0 || i >= W || j >= H) continue;
        int c = j * W + i;
        if (mark[m][c] != markNo) { mark[m][c] = markNo; n.stamp.push_back((uint32_t)m * C + c); }
    }
}
void stampOn(Net &n) {
    markNo++;
    n.stamp.clear();
    double hw = n.pair ? RT[2] : RT[n.cls];
    for (auto &p : n.paths) for (int u : p) {
        int l = u / C, c = u % C;
        for (int k = 0; k < 3; k++) put(n, k * L + l, c, hw + CLR + RT[k]);
        put(n, 3 * L, c, hw + CLR + (inZone(c) ? VRZ : VR));
        if (n.pair) put(n, 3 * L + 1 + l, c, 0.55);
    }
    for (int c : n.via) {
        double v = inZone(c) ? VRZ : VR;
        for (int l = 0; l < L; l++) for (int k = 0; k < 3; k++) put(n, k * L + l, c, v + CLR + RT[k]);
        put(n, 3 * L, c, VV);
    }
    for (uint32_t s : n.stamp) occ[s / C][s % C]++;
}
void stampOff(Net &n) { for (uint32_t s : n.stamp) occ[s / C][s % C]--; n.stamp.clear(); }

// each thread searches with its own notes
thread_local vector<float> best;
thread_local vector<int> from;
thread_local vector<uint32_t> seen;
thread_local vector<int16_t> label;                     // node -> group + 1 of the net being routed
thread_local uint32_t seenNo = 0;
const float HASTE = 1.35;                               // how much the search trusts its guess of the way left
void ready() { if (seen.empty()) { best.resize((size_t)L * C); from.resize((size_t)L * C); seen.assign((size_t)L * C, 0); label.assign((size_t)L * C, 0); } }
double price = 0.6;
const int DX[] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[] = {0, 1, 1, 1, 0, -1, -1, -1};
typedef pair<float, int> QE;

struct Box { int i0, j0, i1, j1; };
double minCost;
inline float guess(int c, const Box &b) {
    int i = c % W, j = c / W;
    int dx = max({b.i0 - i, 0, i - b.i1}), dy = max({b.j0 - j, 0, j - b.j1});
    return HASTE * minCost * (max(dx, dy) + 0.4142f * min(dx, dy));
}
void start(int u, float d, priority_queue<QE, vector<QE>, greater<QE>> &q, const Box &b, int f = -1) {
    if (seen[u] != seenNo || d < best[u]) { seen[u] = seenNo; best[u] = d; from[u] = f; q.push({d + guess(u % C, b), u}); }
}

// one connection of a tree; label[node] tells the group a node belongs to
bool grow(int id, vector<int> &joined, const vector<int> &nodes) {
    Net &n = nets[id];
    Box b{W, H, 0, 0};
    for (int u : nodes) if (!joined[label[u] - 1]) {
        int c = u % C;
        b.i0 = min(b.i0, c % W); b.i1 = max(b.i1, c % W); b.j0 = min(b.j0, c / W); b.j1 = max(b.j1, c / W);
    }
    priority_queue<QE, vector<QE>, greater<QE>> q;
    seenNo++;
    for (int u : nodes) if (joined[label[u] - 1]) start(u, 0, q, b);
    for (auto &p : n.paths) for (int u : p) start(u, 0, q, b);
    for (int c : n.via) for (int l = 0; l < L; l++) start(l * C + c, 0, q, b);
    int end = -1;
    while (!q.empty()) {
        auto [f, u] = q.top(); q.pop();
        float d = best[u];
        int l = u / C, c = u % C;
        if (f > d + guess(c, b) + 1e-3) continue;
        if (label[u] && !joined[label[u] - 1]) { end = u; break; }
        int i = c % W, j = c / W, pu = from[u], m = n.cls * L + l;
        for (int k = 0; k < 8; k++) {
            int a = i + DX[k], e = j + DY[k];
            if (a < n.i0 || e < n.j0 || a > n.i1 || e > n.j1) continue;
            int v = e * W + a;
            int16_t o = owner[m][v];
            if (o != 0 && o != id + 1) continue;
            float len = k % 2 ? 1.4142f : 1.0f;
            float bend = pu >= 0 && pu / C == l && (c - pu % C) != (v - c) ? 0.5f : 0;
            start(l * C + v, d + len * (cost_[l] * (1 + hist[l][v]) + price * occ[m][v]) + bend, q, b, u);
        }
        if (n.vias) {
            int16_t o = owner[3 * L][c];
            if (o == 0 || o == id + 1)
                for (int t = 0; t < L; t++) if (t != l)
                    start(t * C + c, d + 16 * (1 + hist[L][c]) + 12 * price * occ[3 * L][c], q, b, u);
        }
    }
    if (end < 0) return false;
    joined[label[end] - 1] = 1;
    vector<int> path;
    for (int u = end; u >= 0; u = from[u]) {
        path.push_back(u);
        if (from[u] >= 0 && from[u] / C != u / C) n.via.push_back(u % C);
    }
    n.paths.push_back(path);
    return true;
}

bool routeTree(int id) {
    Net &n = nets[id];
    ready();
    vector<int> nodes;
    for (auto &t : n.terms) {
        bool any = false;
        around(t.x0, t.y0, t.x1, t.y1, 0, [&](int c) {
            double x = px(c), y = py(c);
            if (x < t.x0 - EPS || x > t.x1 + EPS || y < t.y0 - EPS || y > t.y1 + EPS) return;
            for (int l = 0; l < L; l++) if (t.mask >> l & 1) { label[l * C + c] = t.group + 1; nodes.push_back(l * C + c); any = true; }
        });
        if (!any) fprintf(stderr, "no grid point in a terminal of %s\n", n.name.c_str());
    }
    vector<int> joined(n.groups, 0);
    joined[0] = 1;
    bool good = true;
    for (int k = 1; k < n.groups && good; k++) good = grow(id, joined, nodes);
    for (int u : nodes) label[u] = 0;
    return good;
}

// a pair's search knows where it comes from as well: node = (layer * cells + cell) * 8 + direction, in the net's own window
struct Node { float best; int from; uint32_t seen, shut; };
thread_local vector<Node> pn;
thread_local uint32_t pairNo = 0;

bool routePair(int id) {
    Net &n = nets[id];
    const int w = n.i1 - n.i0 + 1, h = n.j1 - n.j0 + 1, S = w * h;
    if (pn.size() < (size_t)S * L * 8) pn.resize((size_t)S * L * 8, Node{0, -1, 0, 0});
    auto wide = [&](int s) { return (s / w + n.j0) * W + s % w + n.i0; };         // window cell -> board cell
    auto small = [&](int c) { return (c / W - n.j0) * w + c % W - n.i0; };
    float bestCost = 1e18;
    vector<int> bestPath, bestVia;
    const int k5 = lround(PV / G);
    vector<int> own;                                                 // its vias at the ends, and the middle between them: no way through
    for (auto &p : n.ports) if (hypot(p.cell % W - p.mid % W, p.cell / W - p.mid / W) * G > 0.3) {
        int x = p.cell / W == p.mid / W ? W : 1, k = p.end ? k5 : lround(0.4 / G);
        own.insert(own.end(), {p.mid, p.mid + k * x, p.mid - k * x});
    }
    auto home = [&](int v) { for (int o : own) if (hypot(v % W - o % W, v / W - o / W) * G < 0.4 - EPS) return true; return false; };
    for (int s = 0; s < 2; s++) {
        Box b{W, H, 0, 0};
        vector<const Port *> goal;
        for (auto &p : n.ports) if (p.end == 1 && p.left != s) {
            b.i0 = min(b.i0, p.cell % W); b.i1 = max(b.i1, p.cell % W); b.j0 = min(b.j0, p.cell / W); b.j1 = max(b.j1, p.cell / W);
            goal.push_back(&p);
        }
        if (goal.empty()) continue;
        priority_queue<QE, vector<QE>, greater<QE>> q;
        pairNo++;
        auto reach = [&](int u, float d, int f, int c) {
            Node &m = pn[u];
            if (m.shut == pairNo || (m.seen == pairNo && m.best <= d)) return;
            m.seen = pairNo; m.best = d; m.from = f; q.push({d + guess(c, b), u});
        };
        for (auto &p : n.ports) if (p.end == 0 && p.left == s)       // it leaves a port to the open side
            for (int l = 0; l < L; l++) if (p.mask >> l & 1) for (int k = 0; k < 8; k += 2)
                if (DX[k] * (p.cell % W - p.mid % W) + DY[k] * (p.cell / W - p.mid / W) > 0) reach((l * S + small(p.cell)) * 8 + k, 0, -1, p.cell);
        int end = -1;
        while (!q.empty()) {
            int u = q.top().second; q.pop();
            Node &me = pn[u];
            if (me.shut == pairNo) continue;
            me.shut = pairNo;
            float d = me.best;
            if (d >= bestCost) break;
            const int dir = u % 8, l = u / 8 / S, c = wide(u / 8 % S), i = c % W, j = c / W;
            int run = 0; bool fresh = false;                          // cells straight behind it, and whether a pair of vias is among them
            for (int a = u; run < PSTEP; run++) {
                int f = pn[a].from;
                if (f < 0) break;
                if (f / 8 / S != a / 8 / S) { fresh = true; break; }
                if (f % 8 != dir) { run++; break; }
                a = f;
            }
            if (!fresh) for (auto *p : goal)
                if (p->cell == c && p->mask >> l & 1 && DX[dir] * (i - p->mid % W) + DY[dir] * (j - p->mid / W) < 0) end = u;
            if (end >= 0) break;
            bool been[8] = {};                                       // the ways it went lately: turning back needs room for both lines
            for (int f = u, r = 0; f >= 0 && r < 12; r++) { been[f % 8] = true; f = pn[f].from; }
            const int m = 2 * L + l;
            for (int t = -1; t <= 1; t++) {                            // no turn sharper than 45 degrees
                if (fresh && t) continue;
                int k = (dir + t + 8) % 8, a = i + DX[k], e = j + DY[k];
                if (been[(k + 3) % 8] || been[(k + 4) % 8] || been[(k + 5) % 8]) continue;
                if (a < n.i0 || e < n.j0 || a > n.i1 || e > n.j1) continue;
                int v = e * W + a;
                if ((owner[m][v] != 0 && owner[m][v] != id + 1) || home(v)) continue;
                float len = k % 2 ? 1.4142f : 1.0f;
                reach((l * S + small(v)) * 8 + k, d + len * (cost_[l] * (1 + hist[l][v] + 0.12f * min<int>(occ[3 * L + 1 + l][v], 3)) + price * occ[m][v]) + (t ? 1.0f : 0), u, v);
            }
            // two vias across the direction of travel, after a straight run
            if (!n.vias || run < PSTEP || fresh || dir % 2) continue;
            int across = DX[dir] ? W : 1, v1 = c + k5 * across, v2 = c - k5 * across;
            if (v1 < 0 || v2 < 0 || v1 >= C || v2 >= C) continue;
            if ((owner[3 * L][v1] && owner[3 * L][v1] != id + 1) || (owner[3 * L][v2] && owner[3 * L][v2] != id + 1)) continue;
            bool crowd = false;                                      // too near to its own vias, before or at the ends
            auto beside = [&](int o) { for (int v : {v1, v2}) crowd |= hypot(v % W - o % W, v / W - o / W) * G < 0.43 - EPS; };
            for (int g = u, r = 0; pn[g].from >= 0 && r < 24; r++) {
                int f = pn[g].from;
                if (f / 8 / S != g / 8 / S) { int o = wide(g / 8 % S), x = DX[g % 8] ? W : 1; beside(o + k5 * x); beside(o - k5 * x); }
                g = f;
            }
            for (auto &p : n.ports) { int x = p.cell / W == p.mid / W ? W : 1, k = p.end ? k5 : lround(0.4 / G); beside(p.mid + k * x); beside(p.mid - k * x); }
            if (crowd) continue;
            float vc = 60 * (1 + hist[L][v1] + hist[L][v2]) + 12 * price * (occ[3 * L][v1] + occ[3 * L][v2]);
            for (int t = 0; t < L; t++) if (t != l) reach((t * S + u / 8 % S) * 8 + dir, d + vc, u, c);
        }
        if (end >= 0 && pn[end].best < bestCost) {
            bestCost = pn[end].best;
            bestPath.clear(); bestVia.clear();
            for (int u = end; u >= 0; u = pn[u].from) {
                int c = wide(u / 8 % S), f = pn[u].from;
                bestPath.push_back(u / 8 / S * C + c);
                if (f >= 0 && f / 8 / S != u / 8 / S) {
                    int across = DX[u % 8] ? W : 1;
                    bestVia.push_back(c + k5 * across); bestVia.push_back(c - k5 * across);
                }
            }
        }
    }
    if (bestPath.empty()) return false;
    n.paths.push_back(bestPath);
    n.via = bestVia;
    return true;
}

int main(int argc, char **argv) {
    int rounds = argc > 1 ? atoi(argv[1]) : 60;
    double limit = argc > 2 ? atof(argv[2]) : 1e9;
    auto t0 = chrono::steady_clock::now();
    string line;
    vector<pair<double, double>> holes;
    while (getline(cin, line)) {
        istringstream s(line);
        string k, nm;
        s >> k;
        if (k == "term" || k == "port") {
            istringstream q(line); string a, b; q >> a >> b;
            size_t &h = nets[ids.at(b)].ends; h = h * 1000003 ^ hash<string>()(line);
        }
        if (k == "area") {
            s >> X0 >> Y0 >> X1 >> Y1 >> G;
            W = lround((X1 - X0) / G) + 1; H = lround((Y1 - Y0) / G) + 1; C = W * H;
        } else if (k == "layers") { s >> L; for (double c; s >> c;) cost_.push_back(c); }
        else if (k == "zone") s >> zx0 >> zy0 >> zx1 >> zy1;
        else if (k == "net" || k == "pair") {
            Net n;
            s >> n.name;
            n.pair = k == "pair";
            if (!n.pair) s >> n.cls >> n.vias;
            ids[n.name] = nets.size(); nets.push_back(n);
        } else if (k == "term") {
            Term t; s >> nm >> t.group >> t.mask >> t.x0 >> t.y0 >> t.x1 >> t.y1;
            Net &n = nets[ids.at(nm)]; n.terms.push_back(t); n.groups = max(n.groups, t.group + 1);
        } else if (k == "port") {
            Port p; double x, y, mx, my; s >> nm >> p.end >> p.mask >> x >> y >> mx >> my >> p.left;
            p.cell = cellAt(x, y); p.mid = cellAt(mx, my); nets[ids.at(nm)].ports.push_back(p);
        } else if (k == "hole") {
            double x, y; s >> nm >> x >> y; holes.push_back({x, y});
        } else if (k == "rect" || k == "circ") {
            Shape b{}; s >> nm >> b.mask >> b.clr >> b.x0 >> b.y0;
            if (k == "rect") s >> b.x1 >> b.y1; else { s >> b.r; b.x1 = b.x0; b.y1 = b.y0; b.c = true; }
            b.net = nm == "-" ? -1 : ids.count(nm) ? ids[nm] : -1;
            shapes.push_back(b);
        }
    }
    minCost = *min_element(cost_.begin(), cost_.end());
    M = 3 * L + 1 + L;
    owner.assign(3 * L + 1, vector<int16_t>(C, 0));
    occ.assign(M, vector<uint8_t>(C, 0));
    mark.assign(M, vector<uint32_t>(C, 0));
    hist.assign(L + 1, vector<float>(C, 0));
    for (auto &b : shapes)
        around(b.x0 - b.r, b.y0 - b.r, b.x1 + b.r, b.y1 + b.r, 0.7, [&](int c) {
            double d = dist(b, px(c), py(c));
            for (int k = 0; k < 3; k++) if (d < b.clr + RT[k] - EPS)
                for (int l = 0; l < L; l++) if (b.mask >> l & 1) claim(owner[k * L + l][c], b.net);
            if (d < b.clr + (inZone(c) ? VRZ : VR) - EPS) claim(owner[3 * L][c], b.net);
        });
    for (auto &h : holes)                                          // no second hole right beside a via, not even of its own net
        around(h.first, h.second, h.first, h.second, 0.36, [&](int c) {
            double d = hypot(px(c) - h.first, py(c) - h.second);
            if (d < 0.35 - EPS && d > 0.036) owner[3 * L][c] = -1;
        });
    int N = nets.size();
    vector<int> order(N);
    for (int i = 0; i < N; i++) order[i] = i;
    auto span = [&](int i) {
        double a = 1e9, b = -1e9, c = 1e9, d = -1e9;
        for (auto &t : nets[i].terms) { a = min(a, t.x0); b = max(b, t.x1); c = min(c, t.y0); d = max(d, t.y1); }
        for (auto &t : nets[i].ports) { a = min(a, px(t.cell)); b = max(b, px(t.cell)); c = min(c, py(t.cell)); d = max(d, py(t.cell)); }
        return (b - a) + (d - c);
    };
    sort(order.begin(), order.end(), [&](int a, int b) { return make_pair(!nets[a].pair, span(a)) < make_pair(!nets[b].pair, span(b)); });
    // a net looks for its way within a few millimetres of its ends; one that finds none may use the whole board
    auto window = [&](Net &n, double more) {
        double a = 1e9, b = -1e9, c = 1e9, d = -1e9;
        for (auto &t : n.terms) { a = min(a, t.x0); b = max(b, t.x1); c = min(c, t.y0); d = max(d, t.y1); }
        for (auto &t : n.ports) { a = min(a, px(t.cell)); b = max(b, px(t.cell)); c = min(c, py(t.cell)); d = max(d, py(t.cell)); }
        n.i0 = max(0.0, (a - more - X0) / G); n.i1 = min(W - 1.0, (b + more - X0) / G);
        n.j0 = max(0.0, (c - more - Y0) / G); n.j1 = min(H - 1.0, (d + more - Y0) / G);
    };
    for (auto &n : nets) window(n, 5);
    vector<char> todo(N, 1);
    bool most = false;                                             // most ways are the last run's
    if (argc > 3) {
        ifstream f(argv[3]);
        string nm; size_t h, np, nv; int kept = 0;
        while (f >> nm) {
            if (nm == "worn") { size_t l, k, c; float v; f >> l >> k; while (k--) { f >> c >> v; if (l < hist.size() && c < (size_t)C) hist[l][c] = v; } continue; }
            f >> h >> np;
            vector<vector<int>> ps(np);
            for (auto &p : ps) { size_t k; f >> k; p.resize(k); for (int &u : p) f >> u; }
            f >> nv; vector<int> vs(nv); for (int &v : vs) f >> v;
            if (!ids.count(nm) || nets[ids[nm]].ends != h) continue;
            int id = ids[nm]; Net &n = nets[id];
            bool ok = true;
            int m0 = (n.pair ? 2 : n.cls) * L;
            for (auto &p : ps) for (int u : p) { int16_t o = owner[m0 + u / C][u % C]; if (o && o != id + 1) ok = false; }
            for (int v : vs) { int16_t o = owner[3 * L][v]; if (o && o != id + 1) ok = false; }
            if (!ok) continue;
            n.paths = ps; n.via = vs; stampOn(n); todo[id] = 0; kept++;
        }
        fprintf(stderr, "%d nets kept from the last run\n", kept);
        if (kept > N / 2) { price = 60; most = true; }            // disturb them as little as possible
    }
    mt19937 rng(argc > 4 ? atoi(argv[4]) : 1);
    int bad = 1, r = 0, opens = 0;
    vector<string> stuck;
    int fewest = 1 << 30, least = 1 << 30, since = 0;
    auto keep = [&]() {
        if (argc < 4 || bad + opens > fewest) return;
        fewest = bad + opens;
        fprintf(stderr, "best so far %d in round %d, kept in the state file\n", fewest, r + 1);
        ofstream f(argv[3]);
        for (auto &n : nets) if (!n.open) {
            f << n.name << ' ' << n.ends << ' ' << n.paths.size();
            for (auto &p : n.paths) { f << ' ' << p.size(); for (int u : p) f << ' ' << u; }
            f << ' ' << n.via.size(); for (int v : n.via) f << ' ' << v;
            f << '\n';
        }
        for (size_t l = 0; l < hist.size(); l++) {
            size_t k = 0; for (float v : hist[l]) k += v > 0;
            f << "worn " << l << ' ' << k; for (int c = 0; c < C; c++) if (hist[l][c] > 0) f << ' ' << c << ' ' << hist[l][c];
            f << '\n';
        }
    };
    for (; r < rounds && (bad || (opens && r < 12)); r++) {
        // a few nets at a time look for their way at once; those of one batch do not see one another until the next round
        vector<int> list;
        for (int id : order) if (todo[id]) list.push_back(id);
        if (r) shuffle(list.begin(), list.end(), rng);         // so that two rivals are not always in one batch
        const size_t many = list.size() > 12 ? BATCH : 1;
        for (size_t a = 0; a < list.size(); a += many) {
            size_t b = min(list.size(), a + many);
            for (size_t k = a; k < b; k++) { Net &n = nets[list[k]]; stampOff(n); n.paths.clear(); n.via.clear(); }
            #pragma omp parallel for schedule(static, 1) num_threads(BATCH)
            for (size_t k = a; k < b; k++) { Net &n = nets[list[k]]; n.open = !(n.pair ? routePair(list[k]) : routeTree(list[k])); }
            for (size_t k = a; k < b; k++) stampOn(nets[list[k]]);
        }
        bad = 0; opens = 0;
        stuck.clear();
        fill(todo.begin(), todo.end(), 0);
        for (int id = 0; id < N; id++) {
            Net &n = nets[id];
            // its own stamp counts once wherever it lies, so more than that is somebody else's
            int hits = 0;
            int m0 = (n.pair ? 2 : n.cls) * L;
            for (auto &p : n.paths) for (int u : p) {
                int m = m0 + u / C, c = u % C;
                if (occ[m][c] > 1) { hits++; hist[u / C][c] += 0.8f; }
            }
            for (int c : n.via) if (occ[3 * L][c] > 1) { hits++; hist[L][c] += 0.6f; }
            if (n.open) { fprintf(stderr, "no way for %s\n", n.name.c_str()); opens++; todo[id] = ++n.fails < 4; stuck.push_back(n.name + "!"); window(n, 100); }
            if (hits) { todo[id] = 1; bad++; if (bad < 30) stuck.push_back(n.name); }
        }
        if (bad + opens < 40) keep();
        price = min(price * 1.25, 1000.0);
        // the last few are walled in by nets that clash with nobody: every so often those round a clash move as well
        if (bad < least) { least = bad; since = r; }
        if (bad && bad < 30 && r - since >= 6) {
            least = 1 << 30; since = r;
            vector<pair<int, int>> at;
            for (auto &n : nets) {
                int m0 = (n.pair ? 2 : n.cls) * L;
                for (auto &p : n.paths) for (int u : p) if (occ[m0 + u / C][u % C] > 1) at.push_back({u % C % W, u % C / W});
            }
            int near = lround((most ? 0.6 : 0.8) / G), extra = 0;
            for (int id = 0; id < N; id++) if (!todo[id] && !nets[id].open) {
                bool hit = false;
                for (auto &p : nets[id].paths) for (int u : p) for (auto &a : at)
                    if (abs(u % C % W - a.first) < near && abs(u % C / W - a.second) < near) hit = true;
                if (hit) { todo[id] = 1; extra++; }
            }
            price = bad < 6 && L > 2 ? 40 : most ? 30 : 6;                      // gently when almost done, or when little has changed
            fprintf(stderr, "%d neighbours move\n", extra);
        }
        double t = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        if (r < 3 || r % 5 == 4 || !bad) fprintf(stderr, "round %d: %d nets clash, %d open, %.0f s\n", r + 1, bad, opens, t);
        if (r % 5 == 4 && bad + opens < 40) { for (auto &q : stuck) fprintf(stderr, " %s", q.c_str()); fprintf(stderr, "\n"); }
        if (t > limit) break;
    }
    if (bad || opens) { fprintf(stderr, "left:"); for (auto &s : stuck) fprintf(stderr, " %s", s.c_str()); fprintf(stderr, "\n"); }
    for (auto &n : nets) {                                         // where the ones that are left meet
        int m0 = (n.pair ? 2 : n.cls) * L, said = 0;
        for (auto &p : n.paths) for (int u : p) if (occ[m0 + u / C][u % C] > 1 && said++ % 8 == 0 && said < 30) fprintf(stderr, "clash %s layer %d at %.2f %.2f\n", n.name.c_str(), u / C, px(u % C), py(u % C));
        for (int v : n.via) if (occ[3 * L][v] > 1) fprintf(stderr, "clash %s via at %.2f %.2f\n", n.name.c_str(), px(v), py(v));
    }
    for (auto &n : nets) {
        if (n.open) printf("open %s\n", n.name.c_str());
        for (auto &p : n.paths) {
            if (n.pair) {
                printf("pair %s", n.name.c_str());
                for (size_t a = p.size(); a-- > 0;) {
                    bool keep = a + 1 == p.size() || a == 0 || p[a + 1] / C != p[a] / C || p[a - 1] / C != p[a] / C ||
                                (p[a] % C - p[a + 1] % C) != (p[a - 1] % C - p[a] % C);
                    if (keep) printf(" %.3f %.3f %d", px(p[a] % C), py(p[a] % C), p[a] / C);
                }
                printf("\n");
                continue;
            }
            for (size_t a = 0; a + 1 < p.size();) {
                size_t b = a + 1;
                if (p[b] / C != p[a] / C) { a = b; continue; }
                int step = p[b] - p[a];
                while (b + 1 < p.size() && p[b + 1] / C == p[a] / C && p[b + 1] - p[b] == step) b++;
                printf("track %s %d %.3f %.3f %.3f %.3f\n", n.name.c_str(), p[a] / C, px(p[a] % C), py(p[a] % C), px(p[b] % C), py(p[b] % C));
                a = b;
            }
        }
        sort(n.via.begin(), n.via.end());
        n.via.erase(unique(n.via.begin(), n.via.end()), n.via.end());
        if (!n.pair) for (int c : n.via) printf("via %s %.3f %.3f\n", n.name.c_str(), px(c), py(c));
    }
    return bad || opens ? 1 : 0;
}
