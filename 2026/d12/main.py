from collections import deque
import heapq

def read():
    with open('input.txt') as f:
        lines = f.read().splitlines()
    rooms = {}
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line.startswith('Room "'):
            i += 1
            continue
        room_id = line.split('"')[1]
        i += 1
        grids = []
        for _ in range(2):
            while i < len(lines) and not lines[i].strip():
                i += 1
            grid = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith('Room "'):
                grid.append(lines[i].strip())
                i += 1
            grids.append(grid)
        rooms[room_id] = {'recursive': grids[0], 'mundane': grids[1]}
    return rooms

def boundary_distances(grid):
    size = len(grid)
    mid = size // 2
    doors = [(0, mid), (mid, size - 1), (size - 1, mid), (mid, 0)]

    def reach(src):
        dist = {src: 0}
        queue = deque([src])
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == '.' and (nr, nc) not in dist:
                    dist[nr, nc] = dist[r, c] + 1
                    queue.append((nr, nc))
        return dist

    links = {}
    for port, pos in enumerate(doors):
        dist = reach(pos)
        found = {}
        for other, other_pos in enumerate(doors):
            if other != port and other_pos in dist:
                found[other] = dist[other_pos]
        if found:
            links[port] = found
    return links

def expand_level(pattern, levels, side_n):
    per_side = levels[pattern[0][0]][0]
    new_per_side = side_n * per_side

    def edges(r, c, port):
        return levels[pattern[r][c]][1].get(port, {})

    def cross(r, c, port):
        side, local = divmod(port, per_side)
        if side == 0 and r > 0:
            return r - 1, c, 2 * per_side + local
        if side == 1 and c + 1 < side_n:
            return r, c + 1, 3 * per_side + local
        if side == 2 and r + 1 < side_n:
            return r + 1, c, local
        if side == 3 and c > 0:
            return r, c - 1, per_side + local
        return None

    def outer(r, c, port):
        side, local = divmod(port, per_side)
        block = side_n * per_side
        if side == 0 and r == 0:
            return c * per_side + local
        if side == 1 and c == side_n - 1:
            return block + r * per_side + local
        if side == 2 and r == side_n - 1:
            return 2 * block + c * per_side + local
        if side == 3 and c == 0:
            return 3 * block + r * per_side + local
        return None

    paired = {}
    for side in range(4):
        for block in range(side_n):
            if side == 0:
                r, c = 0, block
            elif side == 1:
                r, c = block, side_n - 1
            elif side == 2:
                r, c = side_n - 1, block
            else:
                r, c = block, 0
            for port in levels[pattern[r][c]][1]:
                if port // per_side != side:
                    continue
                local = port % per_side
                src_id = side * new_per_side + block * per_side + local
                start = (r, c, port)
                dist = {start: 0}
                heap = [(0, start)]
                found = {}
                while heap:
                    steps, node = heapq.heappop(heap)
                    if steps != dist[node]:
                        continue
                    cr, cc, cport = node
                    oid = outer(cr, cc, cport)
                    if oid is not None and node != start:
                        if oid not in found or steps < found[oid]:
                            found[oid] = steps
                    for nxt, weight in edges(cr, cc, cport).items():
                        nxt_steps = steps + weight
                        nxt_node = (cr, cc, nxt)
                        if nxt_steps < dist.get(nxt_node, 10**18):
                            dist[nxt_node] = nxt_steps
                            heap.append((nxt_steps, nxt_node))
                    jumped = cross(cr, cc, cport)
                    if jumped is not None:
                        nxt_steps = steps + 1
                        if nxt_steps < dist.get(jumped, 10**18):
                            dist[jumped] = nxt_steps
                            heap.append((nxt_steps, jumped))
                if found:
                    paired[src_id] = found
    return new_per_side, paired

def west_to_east(per_side, links):
    best = None
    for src, tos in links.items():
        if not (3 * per_side <= src < 4 * per_side):
            continue
        for dst, steps in tos.items():
            if per_side <= dst < 2 * per_side and (best is None or steps < best):
                best = steps
    return best

def part1():
    rooms = read()
    side_n = len(rooms['T']['mundane'])
    levels = {name: (1, boundary_distances(info['mundane'])) for name, info in rooms.items()}
    # Initial map is T's diagram. Eight further expansions make nine passes.
    for _ in range(9):
        levels = {
            name: expand_level(info['recursive'], levels, side_n)
            for name, info in rooms.items()
        }
    per_side, links = levels['T']
    return west_to_east(per_side, links)

def part2():
    data = read()
    pass

if __name__ == '__main__':
    print(part1())
