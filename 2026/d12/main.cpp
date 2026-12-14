#include <fstream>
#include <iostream>
#include <map>
#include <queue>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

using namespace std;

static const long long INF = 4'000'000'000'000'000'000LL;

struct Room {
    vector<string> recursive;
    vector<string> mundane;
};

// port -> (destination port -> steps)
using Links = map<long long, map<long long, long long>>;

struct Level {
    long long per_side = 1;
    Links edges;
};

static int side_len(const Room& room) { return (int)room.mundane.size(); }

static Links boundary_distances(const Room& room) {
    int n = side_len(room);
    int mid = n / 2;
    int door_r[] = {0, mid, n - 1, mid};
    int door_c[] = {mid, n - 1, mid, 0};
    Links links;
    for (int port = 0; port < 4; port++) {
        vector<vector<long long>> dist(n, vector<long long>(n, -1));
        queue<pair<int, int>> q;
        dist[door_r[port]][door_c[port]] = 0;
        q.push({door_r[port], door_c[port]});
        while (!q.empty()) {
            auto [r, c] = q.front();
            q.pop();
            static const int DR[] = {-1, 1, 0, 0};
            static const int DC[] = {0, 0, -1, 1};
            for (int d = 0; d < 4; d++) {
                int nr = r + DR[d], nc = c + DC[d];
                if (nr < 0 || nc < 0 || nr >= n || nc >= n) continue;
                if (room.mundane[nr][nc] != '.' || dist[nr][nc] != -1) continue;
                dist[nr][nc] = dist[r][c] + 1;
                q.push({nr, nc});
            }
        }
        for (int other = 0; other < 4; other++) {
            if (other == port) continue;
            long long steps = dist[door_r[other]][door_c[other]];
            if (steps >= 0) links[port][other] = steps;
        }
    }
    return links;
}

static bool cross_to(int r, int c, long long port, long long per_side, int side_n, int& nr, int& nc, long long& nport) {
    long long side = port / per_side;
    long long local = port % per_side;
    if (side == 0 && r > 0) {
        nr = r - 1;
        nc = c;
        nport = 2 * per_side + local;
        return true;
    }
    if (side == 1 && c + 1 < side_n) {
        nr = r;
        nc = c + 1;
        nport = 3 * per_side + local;
        return true;
    }
    if (side == 2 && r + 1 < side_n) {
        nr = r + 1;
        nc = c;
        nport = local;
        return true;
    }
    if (side == 3 && c > 0) {
        nr = r;
        nc = c - 1;
        nport = per_side + local;
        return true;
    }
    return false;
}

static long long outer_index(int r, int c, long long port, long long per_side, int side_n) {
    long long side = port / per_side;
    long long local = port % per_side;
    long long block = (long long)side_n * per_side;
    if (side == 0 && r == 0) return c * per_side + local;
    if (side == 1 && c == side_n - 1) return block + r * per_side + local;
    if (side == 2 && r == side_n - 1) return 2 * block + c * per_side + local;
    if (side == 3 && c == 0) return 3 * block + r * per_side + local;
    return -1;
}

static Level expand_level(const Room& room, const map<char, Level>& levels, int side_n) {
    const Level& sample = levels.at(room.recursive[0][0]);
    long long per_side = sample.per_side;
    long long new_per_side = (long long)side_n * per_side;
    Level out;
    out.per_side = new_per_side;

    auto edges_of = [&](int r, int c, long long port) -> const map<long long, long long>* {
        const Level& child = levels.at(room.recursive[r][c]);
        auto it = child.edges.find(port);
        if (it == child.edges.end()) return nullptr;
        return &it->second;
    };

    for (int side = 0; side < 4; side++) {
        for (int block = 0; block < side_n; block++) {
            int r, c;
            if (side == 0) {
                r = 0;
                c = block;
            } else if (side == 1) {
                r = block;
                c = side_n - 1;
            } else if (side == 2) {
                r = side_n - 1;
                c = block;
            } else {
                r = block;
                c = 0;
            }
            const Level& child = levels.at(room.recursive[r][c]);
            for (auto& [port, tos] : child.edges) {
                if (tos.empty() || port / per_side != side) continue;
                long long local = port % per_side;
                long long src_id = (long long)side * new_per_side + (long long)block * per_side + local;
                map<tuple<int, int, long long>, long long> dist;
                using Node = tuple<long long, int, int, long long>;
                priority_queue<Node, vector<Node>, greater<Node>> heap;
                dist[{r, c, port}] = 0;
                heap.push({0, r, c, port});
                map<long long, long long> found;
                while (!heap.empty()) {
                    auto [steps, cr, cc, cport] = heap.top();
                    heap.pop();
                    auto here = dist.find({cr, cc, cport});
                    if (here == dist.end() || here->second != steps) continue;
                    long long oid = outer_index(cr, cc, cport, per_side, side_n);
                    if (oid >= 0 && !(cr == r && cc == c && cport == port)) {
                        auto fit = found.find(oid);
                        if (fit == found.end() || steps < fit->second) found[oid] = steps;
                    }
                    if (const auto* inside = edges_of(cr, cc, cport)) {
                        for (auto [nxt, weight] : *inside) {
                            long long nxt_steps = steps + weight;
                            auto key = make_tuple(cr, cc, nxt);
                            auto it = dist.find(key);
                            if (it == dist.end() || nxt_steps < it->second) {
                                dist[key] = nxt_steps;
                                heap.push({nxt_steps, cr, cc, nxt});
                            }
                        }
                    }
                    int nr, nc;
                    long long nport;
                    if (cross_to(cr, cc, cport, per_side, side_n, nr, nc, nport)) {
                        auto key = make_tuple(nr, nc, nport);
                        auto it = dist.find(key);
                        if (it == dist.end() || steps + 1 < it->second) {
                            dist[key] = steps + 1;
                            heap.push({steps + 1, nr, nc, nport});
                        }
                    }
                }
                if (!found.empty()) out.edges[src_id] = std::move(found);
            }
        }
    }
    return out;
}

static long long west_to_east(const Level& level) {
    long long best = INF;
    long long per_side = level.per_side;
    for (auto& [src, tos] : level.edges) {
        if (src < 3 * per_side || src >= 4 * per_side) continue;
        for (auto [dst, steps] : tos) {
            if (per_side <= dst && dst < 2 * per_side) best = min(best, steps);
        }
    }
    return best;
}

static map<char, Room> read_rooms() {
    ifstream in("input.txt");
    vector<string> lines;
    string line;
    while (getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        lines.push_back(line);
    }
    map<char, Room> rooms;
    for (size_t i = 0; i < lines.size();) {
        if (lines[i].rfind("Room \"", 0) != 0) {
            i++;
            continue;
        }
        char id = lines[i][6];
        i++;
        Room room;
        for (int grid_i = 0; grid_i < 2; grid_i++) {
            while (i < lines.size() && lines[i].empty()) i++;
            vector<string> grid;
            while (i < lines.size() && !lines[i].empty() && lines[i].rfind("Room \"", 0) != 0) {
                grid.push_back(lines[i]);
                i++;
            }
            if (grid_i == 0) room.recursive = std::move(grid);
            else room.mundane = std::move(grid);
        }
        rooms[id] = std::move(room);
    }
    return rooms;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    map<char, Room> rooms = read_rooms();
    int side_n = side_len(rooms['T']);
    map<char, Level> levels;
    for (auto& [id, room] : rooms) {
        Level level;
        level.per_side = 1;
        level.edges = boundary_distances(room);
        levels[id] = std::move(level);
    }
    // Initial map is T's diagram. Eight further expansions make nine passes.
    for (int expand = 0; expand < 9; expand++) {
        map<char, Level> next;
        for (auto& [id, room] : rooms) next[id] = expand_level(room, levels, side_n);
        levels = std::move(next);
    }
    cout << west_to_east(levels['T']) << '\n';
}
