from collections import defaultdict

def part1(): 
    d = defaultdict(lambda : 0) 
    with open('input.txt', 'r') as f:
        for line in f:
            v = int(line[:])
            d[v] += 1 
    
    x = sorted(d.items(), key=lambda x: -x[1])
    print(x)
    return x[0][0] * x[1][0] * x[2][0]

def part2(): 
    d = defaultdict(lambda : 0) 
    with open('input.txt', 'r') as f:
        for line in f:
            v = int(line[:])
            d[v] += 1 
    
    x = sorted(d.items(), key=lambda x: x[1])
    return x[0][0] * x[1][0] * x[2][0]

def main():
    print(part2())

main()