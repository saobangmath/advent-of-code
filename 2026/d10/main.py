from collections import deque
import heapq

def read():
    gs, g  = [], []
    with open('input.txt') as f:
        for line in f:
            line = line.strip()
            if not line: 
                if g: 
                    gs.append(g)
                    g = [] 
            else:
                g.append(line.strip())
        if g: gs.append(g)
    return gs

def solve(g):
    n, m = len(g), len(g[0])
    ans = 0
    dist = [[-1] * m for _ in range(n)]
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    def bfs(r, c):
        q = deque([(r, c)])
        dist[r][c] = 0
        while q:
            r, c = q.popleft()
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < m and g[nr][nc] != '#' and dist[nr][nc] == -1:
                    dist[nr][nc] = dist[r][c] + 1
                    q.append((nr, nc))
                    if g[nr][nc] == 'S':
                        return dist[nr][nc]

        assert False
        return -1

    for r in range(n):
        for c in range(m):
            if g[r][c] == '@':
                ans += bfs(r, c)  
    return ans

def solve2(g):
    n, m = len(g), len(g[0])
    robots = []
    shelters = set()
    for r in range(n):
        for c in range(m):
            if g[r][c] == '@':
                robots.append((r, c))
            elif g[r][c] == 'S':
                shelters.add((r, c))

    def step(state, dr, dc):
        # One instruction hits every robot. '#' or off the map means stay.
        # Two robots that want the same tile both stay.
        wanted = []
        for r, c in state:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and g[nr][nc] != '#':
                wanted.append((nr, nc))
            else:
                wanted.append((r, c))
        nxt = []
        for cur, w in zip(state, wanted):
            if w != cur and wanted.count(w) > 1:
                nxt.append(cur)
            else:
                nxt.append(w)
        return tuple(sorted(nxt))

    start = tuple(sorted(robots))
    if not start:
        return 0
    if len(start) != len(shelters):
        return -1

    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    dist = [[-1] * m for _ in range(n)]
    q = deque()
    for r, c in shelters:
        dist[r][c] = 0
        q.append((r, c))
    while q:
        r, c = q.popleft()
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and g[nr][nc] != '#' and dist[nr][nc] < 0:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))

    def heuristic(state):
        h = 0
        for r, c in state:
            if dist[r][c] < 0:
                return None
            h = max(h, dist[r][c])
        return h

    h0 = heuristic(start)
    if h0 is None:
        return -1
    if h0 == 0:
        return 0

    best = {start: 0}
    pq = [(h0, 0, start)]
    while pq:
        f, g, state = heapq.heappop(pq)
        if best.get(state) != g:
            continue
        if heuristic(state) == 0:
            return g
        for dr, dc in dirs:
            nxt = step(state, dr, dc)
            ng = g + 1
            if best.get(nxt, 10**18) <= ng:
                continue
            nh = heuristic(nxt)
            if nh is None:
                continue
            best[nxt] = ng
            heapq.heappush(pq, (ng + nh, ng, nxt))
    return -1

def part1():
    data = read()
    ans = 1
    for g in data: 
        ans *= solve(g)
    return ans 

def part2():
    data = read()
    ans = 1
    for g in data:
        ans *= solve2(g)
    return ans

if __name__ == '__main__':
    #print(part1())
    print(part2())
