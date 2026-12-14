import re

class Assignment:
    def __init__(self, op, value):
        self.op = op
        self.value = value

    def __repr__(self):
        if self.op == '+':
            return f'acc = acc + {self.value}'
        return f'acc = {self.value} - acc'

    def apply(self, condition, acc):
        if condition is not None and not condition.satisfied(acc):
            return acc
        if self.op == '+':
            return acc + self.value
        return self.value - acc

class Condition:
    def __init__(self, op, value):
        self.op = op
        self.value = value

    def __repr__(self):
        return f'acc {self.op} {self.value}'

    def satisfied(self, acc):
        if self.op == '<':
            return acc < self.value
        return acc > self.value

class Change:
    def __init__(self, statement, condition):
        self.statement = statement
        self.condition = condition

    def __repr__(self):
        if self.condition is None:
            return repr(self.statement)
        return f'{self.statement} if {self.condition}'

    def predecessors(self, after):
        found = []
        # The statement did not run, so the previous value is unchanged and
        # must fail the condition. Reapply to confirm it stays.
        if self.condition is not None and not self.condition.satisfied(after):
            if self.statement.apply(self.condition, after) == after:
                found.append(after)
        # The statement did run. Invert it, require the previous value to
        # satisfy the condition, then reapply and check we get `after`.
        if self.statement.op == '+':
            before = after - self.statement.value
        else:
            before = self.statement.value - after
        if self.condition is None or self.condition.satisfied(before):
            if self.statement.apply(self.condition, before) == after and before not in found:
                found.append(before)
        return found

LINE = re.compile(
    r'acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)'
    r'(?: if acc (?P<cmp>[<>]) (?P<bound>-?\d+))?$'
)

def parse_change(line):
    m = LINE.fullmatch(line.strip())
    if m is None:
        raise ValueError(f'bad change: {line}')
    if m.group('add') is not None:
        statement = Assignment('+', int(m.group('add')))
    else:
        statement = Assignment('-', int(m.group('sub')))
    condition = None
    if m.group('cmp') is not None:
        condition = Condition(m.group('cmp'), int(m.group('bound')))
    return Change(statement, condition)

def read():
    with open('input.txt') as f:
        return [parse_change(line) for line in f.read().splitlines() if line.strip()]

def part1():
    data = read()
    val = 2026
    for change in data:
        val = change.statement.apply(change.condition, val)
    return val

def preimage(change, lo, hi):
    """Every integer in inclusive [lo, hi] maps forward to these previous values."""
    out = []

    def add(a, b):
        if a <= b:
            out.append((a, b))

    value = change.statement.value
    cond = change.condition
    if change.statement.op == '+':
        if cond is None:
            add(lo - value, hi - value)
        elif cond.op == '>':
            bound = cond.value
            add(max(lo, bound + value + 1) - value, hi - value)
            add(lo, min(hi, bound))
        else:
            bound = cond.value
            add(lo - value, min(hi, bound + value - 1) - value)
            add(max(lo, bound), hi)
    elif cond is None:
        add(value - hi, value - lo)
    elif cond.op == '>':
        bound = cond.value
        add(value - min(hi, value - bound - 1), value - lo)
        add(lo, min(hi, bound))
    else:
        bound = cond.value
        add(value - hi, value - max(lo, value - bound + 1))
        add(max(lo, bound), hi)
    return out

def part2():
    data = read()
    ranges = [(2026, 2026)]
    for change in reversed(data):
        nxt = []
        for lo, hi in ranges:
            nxt.extend(preimage(change, lo, hi))
        nxt.sort()
        merged = []
        for lo, hi in nxt:
            if merged and lo <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        ranges = merged
    return sum(hi - lo + 1 for lo, hi in ranges)

if __name__ == '__main__':
    #print(part1())
    print(part2())
