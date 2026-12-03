from collections import defaultdict

pat = "roygbv"

def read():
    g = []
    with open('input.txt', 'r') as f:
        for line in f: 
            g.append(line.strip())
    return g
    

def part1(): 
    g = read() 
    cnt=0
    for row in range(len(g)):
        for c1 in range(len(g[0])):
            if g[row][c1] == '.':
                continue 
            for c2 in range(c1+1, len(g[0])):
                if g[row][c2] == '.':
                    continue 
                
                if (row + (c2 - c1) < len(g) and
                    g[row + (c2 - c1)][c1] == g[row][c2] and
                    g[row + (c2 - c1)][c2] == g[row][c1]):
                    cnt += 1
    return cnt

def part2(): 
    g = read()
    trees=[]
    ans=0
    for r in range(len(g)):
        for c in range(len(g[0])):
            if g[r][c] == '#': trees.append((r,c))
    
    def sq_dist(i,j):
        dx = trees[i][0] - trees[j][0]
        dy = trees[i][1] - trees[j][1]
        return dx*dx + dy*dy
    
    d=defaultdict(lambda: [])
    for i in range(len(trees)):
        for j in range(i+1,len(trees)):
            mx2, my2=(trees[i][0]+trees[j][0]), (trees[i][1]+trees[j][1])
            sq=sq_dist(i,j)
            d[(mx2,my2,sq)].append((i, j))
    
    for _, v in d.items():
        for p1 in v:
            for p2 in v:
                if p1 == p2: continue 
                if sq_dist(p1[0], p2[0]) == sq_dist(p1[0], p2[1]):
                    ans += 1 

    return ans >> 1  

def main():
    pass

if __name__ == "__main__":
    main()