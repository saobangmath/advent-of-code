DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
SHAPES = {
    '|': {(-1, 0), (1, 0)},
    '-': {(0, -1), (0, 1)},
    'F': {(1, 0), (0, 1)},
    '7': {(1, 0), (0, -1)},
    'L': {(-1, 0), (0, 1)},
    'J': {(-1, 0), (0, -1)},
}
BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}

def read():
    with open('input.txt') as f:
        return f.read().strip()

def solve(data):
    g = [list(row) for row in data.splitlines()]
    if not g:
        return 0
    n, m = len(g), len(g[0])
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(m):
                if g[r][c] != '.':
                    continue
                required, impossible = set(), set()
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < n and 0 <= nc < m) or g[nr][nc] == '#':
                        impossible.add((dr, dc))
                        continue
                    ch = g[nr][nc]
                    if ch == '.':
                        continue
                    back = (-dr, -dc)
                    if back in SHAPES[ch]:
                        required.add((dr, dc))
                    else:
                        impossible.add((dr, dc))
                cand = [
                    ch for ch, ends in SHAPES.items()
                    if required <= ends and not (ends & impossible)
                ]
                if len(cand) == 1:
                    g[r][c] = cand[0]
                    changed = True
    ans = 0
    for r in range(n):
        for c in range(m):
            if g[r][c] in BASE:
                ans += BASE[g[r][c]] * (1 + r + 1000 * c)
    return ans

def part1():
    return solve(read())

# 0 up, 1 down, 2 left, 3 right
DIR4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
OPP4 = (1, 0, 3, 2)
TILE = {'|': 0b0011, '-': 0b1100, 'F': 0b1010, '7': 0b0110, 'L': 0b1001, 'J': 0b0101}
MASK_TILE = {v: k for k, v in TILE.items()}

def deduce2(data):
    g = [list(row) for row in data.splitlines()]
    if not g:
        return 0
    n, m = len(g), len(g[0])
    N = n * m
    total = sum(ch != '#' for row in g for ch in row)
    yes = [0] * N
    no = [0] * N
    ends = {}
    sizes = {}
    work = []
    queued = set()

    def push(k):
        if k not in queued:
            queued.add(k)
            work.append(k)

    def set_edge(r, c, d, is_yes):
        k = r * m + c
        bit = 1 << d
        if yes[k] & bit or no[k] & bit:
            return
        if is_yes:
            yes[k] |= bit
        else:
            no[k] |= bit
        push(k)
        nr, nc = r + DIR4[d][0], c + DIR4[d][1]
        if not (0 <= nr < n and 0 <= nc < m):
            return
        nk = nr * m + nc
        od = OPP4[d]
        ob = 1 << od
        if not (yes[nk] & ob or no[nk] & ob):
            if is_yes:
                yes[nk] |= ob
            else:
                no[nk] |= ob
            push(nk)
        if is_yes:
            merge(k, nk)

    def merge(u, v):
        eu = ends.get(u, u)
        ev = ends.get(v, v)
        # u and v are already the two ends of one path; this edge closes it.
        if eu == v:
            return
        new_sz = sizes.get(u, 1) + sizes.get(v, 1)
        ends[eu] = ev
        ends[ev] = eu
        sizes[eu] = sizes[ev] = new_sz
        if new_sz >= total:
            return
        er, ec = divmod(eu, m)
        vr, vc = divmod(ev, m)
        for d, (dr, dc) in enumerate(DIR4):
            if (er + dr, ec + dc) == (vr, vc):
                set_edge(er, ec, d, False)
                return

    for r in range(n):
        for c in range(m):
            if g[r][c] == '#':
                no[r * m + c] = 0b1111
    for r in range(n):
        for c in range(m):
            ch = g[r][c]
            if ch == '#':
                continue
            for d, (dr, dc) in enumerate(DIR4):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < n and 0 <= nc < m) or g[nr][nc] == '#':
                    set_edge(r, c, d, False)
            if ch in TILE:
                mask = TILE[ch]
                for d in range(4):
                    set_edge(r, c, d, bool(mask & (1 << d)))

    while work:
        k = work.pop()
        queued.discard(k)
        if no[k] == 0b1111:
            continue
        unk = 0b1111 ^ yes[k] ^ no[k]
        if unk == 0:
            continue
        yc = yes[k].bit_count()
        nc = no[k].bit_count()
        r, c = divmod(k, m)
        if yc == 2:
            for d in range(4):
                if unk & (1 << d):
                    set_edge(r, c, d, False)
        elif nc == 2:
            for d in range(4):
                if unk & (1 << d):
                    set_edge(r, c, d, True)

    out = [row[:] for row in g]
    for r in range(n):
        for c in range(m):
            if out[r][c] == '#':
                continue
            out[r][c] = MASK_TILE.get(yes[r * m + c], '.')
    return out

def score(g):
    ans = 0
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch in BASE:
                ans += BASE[ch] * (1 + r + 1000 * c)
    return ans

def solve2(data):
    return score(deduce2(data))

def part2():
    return solve2(read())

if __name__ == '__main__':
    #print(part1())
    print(part2())
