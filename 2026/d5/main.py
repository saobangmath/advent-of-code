import sys

def read():
    with open('input.txt') as f:
        ls=f.read().strip().split(" ")

    return [x[1:-1] for x in ls]

def part1():
    data = read()
    ans=0
    s = set() 
    def go(i, cur_val, no_ops):
        nonlocal s 
        if i == no_ops:
            s.add(cur_val)
            return
        
        for op in data: 
            _cur_val = cur_val
            if op == "oct":
                _cur_val = int(oct(_cur_val)[2:])
            elif op == "bksp":
                _cur_val //= 10 
            elif op[0]=="*":
                _cur_val *= int(op[1:])
            elif op[0] == "/":
                _cur_val //= int(op[1:])
            elif op.count("->"):
                a,b=op.split("->")
                _cur_val = int(str(_cur_val).replace(a, b))
            else:
                _cur_val=int(str(_cur_val) + op)
            go(i+1, _cur_val, no_ops)

    for no_ops in range(1, 4):
        go(0,0,no_ops)
    return sum(s)

def part2():
    data = read()
    ans=0
    s = set() 
    def go(cur_val):
        nonlocal s 
        if cur_val in s or cur_val >=10000:
            return  
        
        s.add(cur_val)
        for op in data: 
            _cur_val = cur_val
            if op == "oct":
                _cur_val = int(oct(_cur_val)[2:])
            elif op == "bksp":
                _cur_val //= 10 
            elif op[0]=="*":
                _cur_val *= int(op[1:])
            elif op[0] == "/":
                _cur_val //= int(op[1:])
            elif op.count("->"):
                a,b=op.split("->")
                _cur_val = int(str(_cur_val).replace(a, b))
            else:
                _cur_val=int(str(_cur_val) + op)
            go(_cur_val)

    go(0)
    return sum(s)

if __name__ == '__main__':
    import sys
    sys.setrecursionlimit(1000000)
    print(part2())
