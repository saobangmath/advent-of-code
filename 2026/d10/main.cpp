#include <algorithm>
#include <climits>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;

// Sorted robot positions. Robots are interchangeable, same as the Python tuple.
struct State {
    uint16_t p[16];
    uint8_t n = 0;

    bool operator==(const State& o) const {
        if (n != o.n) return false;
        for (uint8_t i = 0; i < n; i++)
            if (p[i] != o.p[i]) return false;
        return true;
    }
};

struct StateHash {
    size_t operator()(const State& s) const {
        uint64_t h = 1469598103934665603ull;
        for (uint8_t i = 0; i < s.n; i++) {
            h ^= s.p[i];
            h *= 1099511628211ull;
        }
        return (size_t)h;
    }
};

static const int DR[4] = {0, 1, 0, -1};
static const int DC[4] = {1, 0, -1, 0};

static bool open_at(const vector<string>& g, int n, int m, int r, int c) {
    return r >= 0 && r < n && c >= 0 && c < m && g[r][c] != '#';
}

// One broadcast. '#' keeps that robot still. Two robots that want one tile both stay.
static State apply_dir(const State& s, int k, int n, int m, const vector<string>& g) {
    int R = s.n;
    uint16_t wanted[16];
    for (int i = 0; i < R; i++) {
        int r = s.p[i] / m, c = s.p[i] % m;
        int nr = r + DR[k], nc = c + DC[k];
        wanted[i] = open_at(g, n, m, nr, nc) ? (uint16_t)(nr * m + nc) : s.p[i];
    }
    State nxt;
    nxt.n = (uint8_t)R;
    for (int i = 0; i < R; i++) {
        if (wanted[i] == s.p[i]) {
            nxt.p[i] = s.p[i];
            continue;
        }
        int cnt = 0;
        for (int j = 0; j < R; j++)
            if (wanted[j] == wanted[i]) cnt++;
        nxt.p[i] = cnt > 1 ? s.p[i] : wanted[i];
    }
    sort(nxt.p, nxt.p + R);
    return nxt;
}

// Shortest walk to the nearest shelter. One broadcast moves each robot at most
// one step, so the slowest robot is a lower bound on the instructions left.
static vector<int> shelter_dist(const vector<string>& g) {
    int n = (int)g.size(), m = (int)g[0].size();
    vector<int> dist(n * m, INT_MAX);
    queue<int> q;
    for (int r = 0; r < n; r++) {
        for (int c = 0; c < m; c++) {
            if (g[r][c] != 'S') continue;
            int id = r * m + c;
            dist[id] = 0;
            q.push(id);
        }
    }
    while (!q.empty()) {
        int id = q.front();
        q.pop();
        int r = id / m, c = id % m;
        for (int k = 0; k < 4; k++) {
            int nr = r + DR[k], nc = c + DC[k];
            if (!open_at(g, n, m, nr, nc)) continue;
            int nid = nr * m + nc;
            if (dist[nid] != INT_MAX) continue;
            dist[nid] = dist[id] + 1;
            q.push(nid);
        }
    }
    return dist;
}

static int heuristic(const State& s, const vector<int>& dist) {
    int h = 0;
    for (int i = 0; i < s.n; i++) h = max(h, dist[s.p[i]]);
    return h;
}

struct Node {
    int f, g;
    State s;
    bool operator>(const Node& o) const {
        if (f != o.f) return f > o.f;
        return g < o.g;
    }
};

static long long solve2(const vector<string>& g) {
    int n = (int)g.size();
    int m = (int)g[0].size();
    State start;
    int shelters = 0;
    for (int r = 0; r < n; r++) {
        for (int c = 0; c < m; c++) {
            char ch = g[r][c];
            if (ch == '@') start.p[start.n++] = (uint16_t)(r * m + c);
            else if (ch == 'S') shelters++;
        }
    }
    sort(start.p, start.p + start.n);
    if (start.n == 0) return 0;
    if (start.n != shelters) return -1;

    vector<int> dist = shelter_dist(g);
    int h0 = heuristic(start, dist);
    if (h0 == INT_MAX) return -1;
    if (h0 == 0) return 0;

    unordered_map<State, int, StateHash> best;
    best.reserve(1 << 18);
    priority_queue<Node, vector<Node>, greater<Node>> pq;
    best.emplace(start, 0);
    pq.push({h0, 0, start});

    while (!pq.empty()) {
        Node cur = pq.top();
        pq.pop();
        auto it = best.find(cur.s);
        if (it == best.end() || it->second != cur.g) continue;
        if (heuristic(cur.s, dist) == 0) return cur.g;

        for (int k = 0; k < 4; k++) {
            State nxt = apply_dir(cur.s, k, n, m, g);
            int ng = cur.g + 1;
            auto known = best.find(nxt);
            if (known != best.end() && known->second <= ng) continue;
            int nh = heuristic(nxt, dist);
            if (nh == INT_MAX) continue;
            best[nxt] = ng;
            pq.push({ng + nh, ng, nxt});
        }
    }
    return -1;
}

static void print_u128(unsigned __int128 x) {
    if (x == 0) {
        cout << "0\n";
        return;
    }
    string s;
    while (x) {
        s.push_back(char('0' + (int)(x % 10)));
        x /= 10;
    }
    reverse(s.begin(), s.end());
    cout << s << '\n';
}

int main() {
    ifstream in("input.txt");
    vector<vector<string>> regions;
    vector<string> cur;
    string line;
    while (getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) {
            if (!cur.empty()) {
                regions.push_back(cur);
                cur.clear();
            }
        } else {
            cur.push_back(line);
        }
    }
    if (!cur.empty()) regions.push_back(cur);

    unsigned __int128 ans = 1;
    bool ok = true;
    for (auto& g : regions) {
        long long d = solve2(g);
        if (d < 0) {
            cout << "-1\n";
            ok = false;
            continue;
        }
        ans *= (unsigned __int128)d;
        print_u128((unsigned __int128)d);
        cout.flush();
    }
    if (ok) print_u128(ans);
    else cout << "-1\n";
    return 0;
}
