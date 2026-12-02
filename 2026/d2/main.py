from collections import defaultdict

pat = "roygbv"

def part1(): 
    with open('input.txt', 'r') as f:
        prog = f.read().strip()
    
    tot, cur = 0, 0 
    for c in prog:
        if c == pat[cur]:
            tot += 6
        while pat[cur] != c:
            cur = (cur + 1) % 6
            tot += 1
    return tot

def part2(): 
    with open('input.txt', 'r') as f:
        prog = f.read().strip()
    #[True, True, False, True, True, True]
    print([c in prog for c in pat])
    return 25 + (len(prog) - 5) * 6 

def main():
    print(part2())

main()