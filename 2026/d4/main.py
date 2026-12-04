def read():
    with open('input.txt') as f:
        for line in f: 
            yield line.strip()

def part1():
    words = read() 
    ans = 0 
    for s in words: 
        for i in range(1, len(s) + 1):
            mst = [set() for _ in range(i)]    
            for j in range(len(s)):
                mst[j % i].add(s[j])

            ok = True 
            for j in range(i):
                if len(mst[j]) > 1 and "?" not in mst[j]:
                    ok = False 
                    break 
                
                if len(mst[j]) > 2: 
                    ok = False
                    break 
            
            if ok: 
                ans += i
                break 
    return ans 


def part2():
    data = read()
    s = ''.join(data)
    for i in range(1, len(s) + 1):
        mst = [set() for _ in range(i)]    
        for j in range(len(s)):
            mst[j % i].add(s[j])

        ok = True 
        for j in range(i):
            if len(mst[j]) > 1 and "?" not in mst[j]:
                ok = False 
                break 
            
            if len(mst[j]) > 2: 
                ok = False
                break 
        
        if ok: 
            return i
        
    return len(s)


if __name__ == '__main__':
    print(part2())
