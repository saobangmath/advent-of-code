def read():
    with open('input.txt') as f:
        seed = f.readline().replace('Seed: ', '').strip()
        password_start = int(f.readline().replace('Password start: ', '').strip())
        password_length = int(f.readline().replace('Password length: ', '').strip())
    return seed, password_start, password_length

def part1():
    seed, start, length = read()
    l = 1
    while len(seed) < start + length:
        seed += seed[l-1:2*l-1][::-1]
        l += 1 
    
    return seed[start-1:start+length-1]

def part2():
    seed, start, length = read()
    start += 100000000000000

    LIMIT = 10**6
    step = 1
    # Materialize while the string stays within LIMIT.
    while len(seed) + step <= LIMIT:
        seed += seed[step - 1 : 2 * step - 1][::-1]
        step += 1

    # i=0 is this materialized string; further adds use step, step+1, ...
    base_step = step
    base_len = len(seed)

    def length_after(i):
        # |seed| after i additional adds: + base_step + (base_step+1) + ... + (base_step+i-1)
        return base_len + i * base_step + i * (i - 1) // 2

    def calc(start, length, i):
        """Substring of `length` chars from 1-indexed `start`, after i adds on seed."""
        if length <= 0:
            return ""

        while i > 0:
            end = start + length - 1
            prev_len = length_after(i - 1)

            if end <= prev_len:
                # Jump to the first i whose string is long enough (avoid scanning 1e8 → …).
                lo, hi = 0, i
                while lo < hi:
                    mid = (lo + hi) // 2
                    if length_after(mid) >= end:
                        hi = mid
                    else:
                        lo = mid + 1
                i = lo
                continue

            g = base_step + i - 1  # chars appended on add i

            if start > prev_len:
                # Entirely in the reversed append of step g.
                # append[j] <- prev[2*g-2-j]  (0-indexed)
                j1 = end - prev_len - 1
                src_start = (2 * g - 2 - j1) + 1
                return calc(src_start, length, i - 1)[::-1]

            # Spans prefix and append — split.
            left_len = prev_len - start + 1
            return calc(start, left_len, i - 1) + calc(prev_len + 1, length - left_len, i)

        return seed[start - 1 : start - 1 + length]

    return calc(start, length, 10**8)

if __name__ == '__main__':
    print(part2())
