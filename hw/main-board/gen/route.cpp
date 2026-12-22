// route: the autorouter of the main board. Negotiated congestion on a grid: every net takes its cheapest way, pays
// for the room other nets already hold, and the price of a contested place rises until no two nets want it.
// Single nets may change layer anywhere a via fits. A differential pair is routed as one fat line, so its two
// tracks stay side by side; it may change layer with two vias placed across its direction.
//
//   g++ -O3 -march=native -fopenmp -o route route.cpp && ./route [ROUNDS] < WORK/route.in > WORK/route.out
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
    vector<uint32_t> stamp; bool open = false; int fails = 0;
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
            if (a < 0 || e < 0 || a >= W || e >= H) continue;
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

bool routePair(int id) {
    Net &n = nets[id];
    ready();
    float bestCost = 1e18;
    vector<int> bestPath;
    vector<int> bestVia;
    for (int s = 0; s < 2; s++) {
        Box b{W, H, 0, 0};
        vector<int> goal;
        for (auto &p : n.ports) if (p.end == 1 && p.left != s) {
            b.i0 = min(b.i0, p.cell % W); b.i1 = max(b.i1, p.cell % W); b.j0 = min(b.j0, p.cell / W); b.j1 = max(b.j1, p.cell / W);
            for (int l = 0; l < L; l++) if (p.mask >> l & 1) goal.push_back(l * C + p.cell);
        }
        if (goal.empty()) continue;
        priority_queue<QE, vector<QE>, greater<QE>> q;
        seenNo++;
        vector<int> mids;
        for (auto &p : n.ports) {
            mids.push_back(p.mid);
            if (p.end == 0 && p.left == s) for (int l = 0; l < L; l++) if (p.mask >> l & 1) start(l * C + p.cell, 0, q, b);
        }
        int end = -1;
        while (!q.empty()) {
            auto [f, u] = q.top(); q.pop();
            float d = best[u];
            int l = u / C, c = u % C;
            if (f > d + guess(c, b) + 1e-3) continue;
            if (d >= bestCost) break;
            if (find(goal.begin(), goal.end(), u) != goal.end()) { end = u; break; }
            int i = c % W, j = c / W, pu = from[u], m = 2 * L + l;
            int forced = 0;                                         // straight on after a pair of vias
            for (int w = u, r = 0; r < PSTEP; r++) {
                int f2 = from[w];
                if (f2 < 0) break;
                if (f2 / C != w / C) { forced = f2 % C - from[f2] % C; break; }
                w = f2;
            }
            for (int k = 0; k < 8; k++) {
                int a = i + DX[k], e = j + DY[k];
                if (a < 0 || e < 0 || a >= W || e >= H) continue;
                int v = e * W + a;
                if (owner[m][v] != 0 && owner[m][v] != id + 1) continue;
                if (find(mids.begin(), mids.end(), v) != mids.end()) continue;
                if (forced && v - c != forced) continue;
                if (pu >= 0 && pu / C == l) {                       // no turn sharper than 90 degrees
                    int di = c % W - pu % C % W, dj = c / W - pu % C / W;
                    if (max(abs(di), abs(dj)) == 1 && di * DX[k] + dj * DY[k] < 0) continue;
                }
                float len = k % 2 ? 1.4142f : 1.0f;
                float bend = pu >= 0 && pu / C == l && (c - pu % C) != (v - c) ? 1.0f : 0;
                start(l * C + v, d + len * (cost_[l] * (1 + hist[l][v] + 0.35f * min<int>(occ[3 * L + 1 + l][v], 3)) + price * occ[m][v]) + bend, q, b, u);
            }
            if (!n.vias) continue;
            // two vias across the direction of travel, after a straight run
            int w = u, stepc = 0; bool ok = true;
            for (int r = 0; r < PSTEP; r++) {
                int f2 = from[w];
                if (f2 < 0 || f2 / C != l) { ok = false; break; }
                int st = w % C - f2 % C;
                if (r == 0) stepc = st; else if (st != stepc) { ok = false; break; }
                w = f2;
            }
            if (!ok || !(abs(stepc) == 1 || abs(stepc) == W)) continue;
            int across = abs(stepc) == 1 ? W : 1, k5 = lround(PV / G);
            int v1 = c + k5 * across, v2 = c - k5 * across;
            if (v1 < 0 || v2 < 0 || v1 >= C || v2 >= C) continue;
            if ((owner[3 * L][v1] && owner[3 * L][v1] != id + 1) || (owner[3 * L][v2] && owner[3 * L][v2] != id + 1)) continue;
            float vc = 60 * (1 + hist[L][v1] + hist[L][v2]) + 12 * price * (occ[3 * L][v1] + occ[3 * L][v2]);
            for (int t = 0; t < L; t++) if (t != l) {
                float run = 0; int v = c; bool free = true;
                int mm = 2 * L + t;
                for (int r = 0; r < PSTEP && free; r++) {
                    v += stepc;
                    if (v < 0 || v >= C || (owner[mm][v] && owner[mm][v] != id + 1)) free = false;
                    else run += cost_[t] * (1 + hist[t][v]) + price * occ[mm][v];
                }
                if (!free) continue;
                // the run is laid as a chain so that the path can be walked back
                float dd = d + vc;
                int prev = u, node = t * C + c;
                if (seen[node] == seenNo && best[node] <= dd) continue;
                start(node, dd, q, b, prev);
            }
        }
        if (end >= 0 && best[end] < bestCost) {
            bestCost = best[end];
            bestPath.clear(); bestVia.clear();
            for (int u = end; u >= 0; u = from[u]) {
                bestPath.push_back(u);
                int f2 = from[u];
                if (f2 >= 0 && f2 / C != u / C) {
                    int g = from[f2], st = f2 % C - g % C, across = abs(st) == 1 ? W : 1, k5 = lround(PV / G);
                    bestVia.push_back(u % C + k5 * across); bestVia.push_back(u % C - k5 * across);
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
    while (getline(cin, line)) {
        istringstream s(line);
        string k, nm;
        s >> k;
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
    vector<char> todo(N, 1);
    int bad = 1, r = 0, opens = 0;
    vector<string> stuck;
    for (; r < rounds && (bad || (opens && r < 12)); r++) {
        // a few nets at a time look for their way at once; those of one batch do not see one another until the next round
        vector<int> list;
        for (int id : order) if (todo[id]) list.push_back(id);
        for (size_t a = 0; a < list.size(); a += BATCH) {
            size_t b = min(list.size(), a + BATCH);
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
                if (occ[m][c] > 1) { hits++; hist[u / C][c] += 0.4f; }
            }
            for (int c : n.via) if (occ[3 * L][c] > 1) { hits++; hist[L][c] += 0.6f; }
            if (n.open) { opens++; todo[id] = 1; stuck.push_back(n.name + "!"); }
            if (hits) { todo[id] = 1; bad++; if (bad < 30) stuck.push_back(n.name); }
        }
        price = min(price * 1.35, 60.0);
        double t = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        if (r < 3 || r % 5 == 4 || !bad) fprintf(stderr, "round %d: %d nets clash, %d open, %.0f s\n", r + 1, bad, opens, t);
        if (r % 5 == 4 && bad + opens < 40) { for (auto &q : stuck) fprintf(stderr, " %s", q.c_str()); fprintf(stderr, "\n"); }
        if (t > limit) break;
    }
    if (bad || opens) { fprintf(stderr, "left:"); for (auto &s : stuck) fprintf(stderr, " %s", s.c_str()); fprintf(stderr, "\n"); }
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
