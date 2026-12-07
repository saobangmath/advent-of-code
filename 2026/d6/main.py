from collections import defaultdict, deque


def read():
    with open('input.txt') as f:
        g = defaultdict(set)
        for line in f:
            line = line.strip()
            if not line:
                continue
            u, l = line.split("-")
            u = int(u)
            for v in l.split(","):
                v = int(v)
                g[u].add(v)
                g[v].add(u)
        return {k: list(vs) for k, vs in g.items()}


def bfs(u, g):
    que = deque([u])
    dist = {u: 0}
    while que:
        u = que.popleft()
        for v in g[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                que.append(v)
    return dist


def corners_and_side(g):
    corners = [u for u, vs in g.items() if len(vs) == 2]
    assert len(corners) == 4
    dists = {c: bfs(c, g) for c in corners}
    # side length in hops between adjacent corners
    side = min(
        dists[corners[0]][c]
        for c in corners[1:]
    )
    return corners, dists, side


def orientations(corners, dists, side):
    """Yield (dTL, dTR, dBL) distance maps for each of 8 grid orientations."""
    for tl in corners:
        adj = [c for c in corners if c != tl and dists[tl][c] == side]
        assert len(adj) == 2
        for tr in adj:
            bl = adj[0] if adj[1] == tr else adj[1]
            yield dists[tl], dists[tr], dists[bl]


def grid_pos(u, d_tl, d_tr, d_bl, side):
    r = (d_tl[u] + d_tr[u] - side) // 2
    c = (d_tl[u] + d_bl[u] - side) // 2
    if d_tl[u] != r + c:
        return None
    if d_tr[u] != r + (side - c):
        return None
    if d_bl[u] != (side - r) + c:
        return None
    return r, c


def fit(p1, rc1, p2, rc2, p3, rc3):
    """Solve P = O + r*vr + c*vc from three placed lights; return O, vr, vc or None."""
    r1, c1 = rc1
    r2, c2 = rc2
    r3, c3 = rc3
    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dc2 * dr3
    if det == 0:
        return None

    dx2, dy2 = p2[0] - p1[0], p2[1] - p1[1]
    dx3, dy3 = p3[0] - p1[0], p3[1] - p1[1]

    # dr*vr_x + dc*vc_x = dx  (and same for y)
    vr_x = (dx2 * dc3 - dc2 * dx3) / det
    vc_x = (dr2 * dx3 - dx2 * dr3) / det
    vr_y = (dy2 * dc3 - dc2 * dy3) / det
    vc_y = (dr2 * dy3 - dy2 * dr3) / det

    # must be equal-length orthogonal axes (square cells)
    if abs(vr_x * vc_x + vr_y * vc_y) > 1e-6:
        return None
    if abs(vr_x * vr_x + vr_y * vr_y - (vc_x * vc_x + vc_y * vc_y)) > 1e-6:
        return None

    ox = p1[0] - r1 * vr_x - c1 * vc_x
    oy = p1[1] - r1 * vr_y - c1 * vc_y
    return (ox, oy), (vr_x, vr_y), (vc_x, vc_y)


def part1():
    g = read()
    edge_len = 0
    cands = []
    for u, vals in g.items():
        if len(vals) <= 3:
            edge_len += 1
        if len(vals) == 2:
            cands.append(bfs(u, g))

    assert edge_len % 4 == 0
    edge_len >>= 2
    assert len(cands) == 4
    for u in g.keys():
        if cands[0][u] == cands[1][u] == cands[2][u] == cands[3][u]:
            return u

    assert False
    return -1


def part2():
    # puzzle placement for lights 1, 2, 3
    placed = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
    target = 2026

    g = read()
    corners, dists, side = corners_and_side(g)

    hits = []
    for d_tl, d_tr, d_bl in orientations(corners, dists, side):
        rcs = {}
        ok = True
        for u in (*placed, target):
            rc = grid_pos(u, d_tl, d_tr, d_bl, side)
            if rc is None:
                ok = False
                break
            rcs[u] = rc
        if not ok:
            continue

        fitted = fit(
            placed[1], rcs[1],
            placed[2], rcs[2],
            placed[3], rcs[3],
        )
        if fitted is None:
            continue
        O, vr, vc = fitted
        r, c = rcs[target]
        x = O[0] + r * vr[0] + c * vc[0]
        y = O[1] + r * vr[1] + c * vc[1]
        if abs(x - round(x)) > 1e-6 or abs(y - round(y)) > 1e-6:
            continue
        hits.append((int(round(x)), int(round(y))))

    hits = list(dict.fromkeys(hits))
    assert len(hits) == 1, hits
    x, y = hits[0]
    return f"{x},{y}"


if __name__ == '__main__':
    print(part2())
