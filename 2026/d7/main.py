from math import gcd


def read():
    """Parse all constraints as a list (names can appear more than once)."""
    cons = []
    with open("input.txt") as f:
        for line in f:
            line = line.strip()
            if " is at " in line:
                u, rest = line.split(" is at ")
                x, y = rest.split(",")
                cons.append(("at", u.strip(), int(x), int(y)))
            elif " is between " in line:
                u, rest = line.split(" is between ")
                a, b = rest.split(" and ")
                cons.append(("mid", u.strip(), a.strip(), b.strip()))
            else:
                u, rest = line.split(" is ")
                off, src = rest.split(" from ")
                x, y = off.split(",")
                cons.append(("off", u.strip(), int(x), int(y), src.strip()))
    return cons


def part1():
    cons = read()
    data = {}
    for c in cons:
        if c[0] == "at":
            data[c[1]] = (0, c[2], c[3])
        elif c[0] == "mid":
            data[c[1]] = (1, c[2], c[3])
        else:
            data[c[1]] = (2, c[2], c[3], c[4])

    memo = {}

    def dp(u):
        if u in memo:
            return memo[u]
        t = data[u]
        if t[0] == 0:
            memo[u] = (t[1], t[2])
        elif t[0] == 1:
            x1, y1 = dp(t[1])
            x2, y2 = dp(t[2])
            memo[u] = ((x1 + x2) // 2, (y1 + y2) // 2)
        else:
            x1, y1 = dp(t[3])
            memo[u] = (x1 + t[1], y1 + t[2])
        return memo[u]

    return dp("SHOVEL")


def _norm(coeffs, rx, ry):
    g = 0
    for c in coeffs.values():
        g = gcd(g, abs(c))
    g = gcd(g, abs(rx), abs(ry))
    if g > 1:
        coeffs = {k: v // g for k, v in coeffs.items()}
        rx //= g
        ry //= g
    return coeffs, rx, ry


def solve_target(cons, target):
    """
    Sparse integer Gaussian elimination.

    Same intuition as weighted DSU ("express node vs root"), but midpoints
    are 2Z - A - B = 0 — not pure difference constraints — so we keep full
    sparse linear rows instead of only (root, dx, dy).

      A is at x0,y0        =>  A           = (x0, y0)
      Y is dx,dy from X    =>  Y - X       = (dx, dy)
      Z is between A and B =>  2Z - A - B  = (0, 0)
    """
    basis = {}  # pivot -> (coeffs, rx, ry)

    def reduce(coeffs, rx, ry, skip=frozenset()):
        coeffs = {k: v for k, v in coeffs.items() if v}
        while True:
            v = next((k for k in coeffs if k in basis and k not in skip), None)
            if v is None:
                break
            pc, prx, pry = basis[v]
            if v not in pc:
                del basis[v]
                continue
            a, pv = coeffs[v], pc[v]
            new = {}
            for k, c in coeffs.items():
                if k != v:
                    new[k] = new.get(k, 0) + c * pv
            for k, c in pc.items():
                if k != v:
                    new[k] = new.get(k, 0) - c * a
            rx = rx * pv - prx * a
            ry = ry * pv - pry * a
            coeffs, rx, ry = _norm({k: val for k, val in new.items() if val}, rx, ry)
        return coeffs, rx, ry

    def add(coeffs, rx, ry):
        coeffs, rx, ry = reduce(dict(coeffs), rx, ry)
        if not coeffs:
            return
        pivot = next((k for k in coeffs if k != target), None)
        if pivot is None:
            pivot = next(iter(coeffs))
        basis[pivot] = (coeffs, rx, ry)

        for other in list(basis):
            if other == pivot:
                continue
            oc, orx, ory = basis[other]
            if pivot not in oc:
                continue
            nc, nrx, nry = reduce(dict(oc), orx, ory, skip=frozenset({other}))
            if not nc:
                del basis[other]
            elif other not in nc:
                # original pivot eliminated — re-home the row
                del basis[other]
                add(nc, nrx, nry)
            else:
                basis[other] = (nc, nrx, nry)

    for c in cons:
        if c[0] == "at":
            _, u, x, y = c
            add({u: 1}, x, y)
        elif c[0] == "off":
            _, u, dx, dy, src = c
            add({u: 1, src: -1}, dx, dy)
        else:
            _, z, a, b = c
            add({z: 2, a: -1, b: -1}, 0, 0)

    if target in basis:
        coeffs, rx, ry = reduce(
            dict(basis[target][0]),
            basis[target][1],
            basis[target][2],
            skip=frozenset({target}),
        )
        if list(coeffs) == [target]:
            k = coeffs[target]
            return (rx // k, ry // k)
    return None


def part2():
    return solve_target(read(), "X")


if __name__ == "__main__":
    print("part1", part1())
    print("part2", part2())
