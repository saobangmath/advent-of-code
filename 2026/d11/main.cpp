#include <algorithm>
#include <cctype>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;

using Int = __int128;

struct Condition {
    bool present = false;
    char op = 0;
    Int value = 0;

    bool satisfied(Int acc) const {
        if (op == '<') return acc < value;
        return acc > value;
    }
};

struct Assignment {
    char op = '+';
    Int value = 0;

    Int apply(const Condition& condition, Int acc) const {
        if (condition.present && !condition.satisfied(acc)) return acc;
        if (op == '+') return acc + value;
        return value - acc;
    }
};

struct Change {
    Assignment statement;
    Condition condition;
};

using Range = pair<Int, Int>;

static Int parse_int(const string& s, size_t& i) {
    int sign = 1;
    if (s[i] == '+' || s[i] == '-') {
        if (s[i] == '-') sign = -1;
        i++;
    }
    if (i >= s.size() || !isdigit(static_cast<unsigned char>(s[i])))
        throw runtime_error("bad number");
    Int v = 0;
    while (i < s.size() && isdigit(static_cast<unsigned char>(s[i]))) {
        v = v * 10 + (s[i] - '0');
        i++;
    }
    return sign < 0 ? -v : v;
}

static void skip_spaces(const string& s, size_t& i) {
    while (i < s.size() && s[i] == ' ') i++;
}

static Change parse_change(const string& line) {
    size_t i = 0;
    skip_spaces(line, i);
    if (line.compare(i, 6, "acc = ") != 0) throw runtime_error("bad change: " + line);
    i += 6;
    Change change;
    if (line.compare(i, 6, "acc + ") == 0) {
        i += 6;
        change.statement.op = '+';
        change.statement.value = parse_int(line, i);
    } else {
        change.statement.op = '-';
        change.statement.value = parse_int(line, i);
        skip_spaces(line, i);
        if (line.compare(i, 5, "- acc") != 0) throw runtime_error("bad change: " + line);
        i += 5;
    }
    skip_spaces(line, i);
    if (i < line.size()) {
        if (line.compare(i, 7, "if acc ") != 0) throw runtime_error("bad change: " + line);
        i += 7;
        if (line[i] != '<' && line[i] != '>') throw runtime_error("bad change: " + line);
        change.condition.present = true;
        change.condition.op = line[i];
        i++;
        skip_spaces(line, i);
        change.condition.value = parse_int(line, i);
        skip_spaces(line, i);
    }
    if (i != line.size()) throw runtime_error("bad change: " + line);
    return change;
}

static vector<Change> read_changes() {
    ifstream in("input.txt");
    vector<Change> changes;
    string line;
    while (getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        changes.push_back(parse_change(line));
    }
    return changes;
}

static Int part1(const vector<Change>& data) {
    Int val = 2026;
    for (const Change& change : data)
        val = change.statement.apply(change.condition, val);
    return val;
}

static void add_range(vector<Range>& out, Int lo, Int hi) {
    if (lo <= hi) out.push_back({lo, hi});
}

static vector<Range> preimage(const Change& change, Int lo, Int hi) {
    vector<Range> out;
    Int value = change.statement.value;
    const Condition& cond = change.condition;
    if (change.statement.op == '+') {
        if (!cond.present) {
            add_range(out, lo - value, hi - value);
        } else if (cond.op == '>') {
            add_range(out, max(lo, cond.value + value + 1) - value, hi - value);
            add_range(out, lo, min(hi, cond.value));
        } else {
            add_range(out, lo - value, min(hi, cond.value + value - 1) - value);
            add_range(out, max(lo, cond.value), hi);
        }
    } else if (!cond.present) {
        add_range(out, value - hi, value - lo);
    } else if (cond.op == '>') {
        add_range(out, value - min(hi, value - cond.value - 1), value - lo);
        add_range(out, lo, min(hi, cond.value));
    } else {
        add_range(out, value - hi, value - max(lo, value - cond.value + 1));
        add_range(out, max(lo, cond.value), hi);
    }
    return out;
}

static vector<Range> merge_ranges(vector<Range> ranges) {
    sort(ranges.begin(), ranges.end());
    vector<Range> merged;
    for (auto [lo, hi] : ranges) {
        if (!merged.empty() && lo <= merged.back().second + 1)
            merged.back().second = max(merged.back().second, hi);
        else
            merged.push_back({lo, hi});
    }
    return merged;
}

static Int part2(const vector<Change>& data) {
    vector<Range> ranges = {{2026, 2026}};
    for (int i = (int)data.size() - 1; i >= 0; i--) {
        vector<Range> nxt;
        for (auto [lo, hi] : ranges) {
            auto piece = preimage(data[i], lo, hi);
            nxt.insert(nxt.end(), piece.begin(), piece.end());
        }
        ranges = merge_ranges(std::move(nxt));
    }
    Int total = 0;
    for (auto [lo, hi] : ranges) total += hi - lo + 1;
    return total;
}

static void print_int(Int v) {
    if (v < 0) {
        cout << '-';
        v = -v;
    }
    string s;
    if (v == 0) s = "0";
    while (v > 0) {
        s.push_back(char('0' + (int)(v % 10)));
        v /= 10;
    }
    reverse(s.begin(), s.end());
    cout << s;
}

int main() {
    vector<Change> data = read_changes();
    print_int(part2(data));
    cout << '\n';
    return 0;
}
