"""AI practice regression checks. Run from the project root with Python 3."""
import json
import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from heapq import heappop, heappush
from itertools import combinations, permutations, product
from pathlib import Path

questions = {}
hints = json.loads(Path("src/hints.json").read_text())
for topic in range(1, 9):
    rows = json.loads(Path(f"src/originals/A{topic}.json").read_text())
    assert len(rows) == 15
    for i, row in enumerate(rows):
        key = f"A{topic}-{i+1:02}"
        assert row["id"] == key and row["level"] == i // 3 + 1
        assert hints[key].strip()
        choices = row["options"]
        kind = 0 if not choices else len(row["answer"])
        assert [kind == 1, kind == 0, kind > 1][i % 3], key
        if "figure" in row:
            figure = row["figure"]
            assert figure["description"]
            ET.parse(Path("public") / figure["path"])
        questions[key] = row


def selected(key):
    row = questions[key]
    return {row["options"]["ABCD".index(c)].replace("$", "") for c in row["answer"]}


def number(key, expected):
    row = questions[key]
    actual = next(iter(selected(key))) if row["options"] else row["answer"]
    assert math.isclose(float(actual), expected), (key, actual, expected)


def edges(key):
    description = questions[key]["figure"]["description"]
    return [(u, v, int(w or 1)) for u, v, w in
            re.findall(r"([A-F]) to ([A-F])(?: weight (\d+))?", description)]


def search(key, estimates, early=False):
    closed, frontier = set(), [(0, 0, "A")]
    while frontier:
        _, cost, state = heappop(frontier)
        if state == "F":
            return cost, len(closed)
        if state in closed:
            continue
        closed.add(state)
        for u, v, w in edges(key):
            if u == state:
                if early and v == "F":
                    return cost + w, len(closed)
                heappush(frontier, (cost + w + estimates[ord(v)-65], cost+w, v))
    raise AssertionError(key)


zeros = [0] * 6
number("A1-02", 3**4)
number("A1-05", sum(2**i for i in range(4)))
assert search("A1-06", zeros)[0] == 6
number("A1-08", sum((4-i)*2**i for i in range(4)))
number("A1-10", search("A1-10", zeros, True)[0] - search("A1-10", zeros)[0])
number("A1-11", 3**4 + 17*2)
number("A1-14", sum(3**i-3 for i in range(1, 6)))
number("A2-02", 4+7)
number("A2-05", 2*(abs(2-8)+abs(7-4)))
h = dict(zip("ABCDEF", [5, 4, 2, 2, 1, 0]))
assert selected("A2-07") == {u+v for u,v,w in edges("A2-07") if h[u]-h[v] > w}
number("A2-08", search("A2-08", [4, 2, 4, 1, 3, 0])[1])
h = dict(zip("ABCDEF", [10, 6, 8, 4, 2, 0]))
number("A2-11", min(w/(h[u]-h[v]) for u,v,w in edges("A2-11") if h[u] > h[v]))
number("A2-13", search("A2-13", [0, 0, 5, 0, 0, 0])[0])
assert search("A2-13", zeros)[0] == 7
number("A2-14", max(g+1.5*(24-g) for g in range(25)))


def leaves(key):
    svg = ET.parse(Path("public") / questions[key]["figure"]["path"])
    return [int(e.text) for e in svg.iterfind(".//{*}text") if e.text.isdigit()]


def minimax(values):
    return max(map(min, zip(values[::2], values[1::2])))


number("A3-01", minimax(leaves("A3-01")))
number("A3-02", min(7, -2, 9, 0))
number("A3-05", 3**4)
values = leaves("A3-06")
for i, new in enumerate([5, 10, 5, 9]):
    better = minimax(values[:i]+[new]+values[i+1:]) > minimax(values)
    assert better == (f"Raise leaf {i+1} to {new}." in selected("A3-06"))
for key in ["A3-07", "A3-08"]:
    values = leaves(key)
    skipped = [i+2 for i in range(2, len(values), 2) if values[i] <= minimax(values[:i])]
    number(key, skipped[0] if key == "A3-07" else len(values)-len(skipped))
number("A3-11", 5+3)
values = leaves("A3-13")
number("A3-13", max(sum(values[:2]), sum(values[2:]))/2-minimax(values))
counts = [next(i for i,v in enumerate(order, 1) if v <= 6)
          for order in permutations([2, 5, 8, 9])]
number("A3-14", round(sum(counts)/len(counts), 3))


def bits(n):
    return product([False, True], repeat=n)


number("A4-02", len(list(bits(4))))
number("A4-05", sum((p or q) and not r for p,q,r in bits(3)))
number("A4-08", sum(p <= q <= r <= s for p,q,r,s in bits(4)))
number("A4-11", sum(not any(x[i] and x[i-1] for i in range(5)) for x in bits(5)))
groups = Counter(p <= q <= r for p,q,r in bits(3))
number("A4-14", sum(math.comb(n, 2) for n in groups.values()))
models = [(p,q,r) for p,q,r in bits(3) if (p or q) and (not p or r)]
claims = {r"Q\lor R": lambda p,q,r: q or r, r"P\lor R": lambda p,q,r: p or r,
          r"\neg R\to\neg P": lambda p,q,r: p <= r, r"Q\land R": lambda p,q,r: q and r}
assert selected("A4-09") == {s for s,f in claims.items() if all(f(*x) for x in models)}
number("A5-02", len(list(bits(3))))
number("A5-05", len({(x,x) for x in range(4)}))
number("A5-08", sum(all(y*y < 10 for y in range(1, x)) for x in range(1, 6)))
total = [x for x in bits(9) if all(any(x[i:i+3]) for i in [0, 3, 6])]
number("A5-11", len(total))
number("A5-14", sum(x[1]==x[3] and x[2]==x[6] and x[5]==x[7] for x in total))


def connected(arcs, start, end, observed):
    """Test d-connection via the moral graph of the relevant ancestors."""
    relevant = {start, end} | observed
    while True:
        parents = {u for u,v,_ in arcs if v in relevant}
        if parents <= relevant:
            break
        relevant |= parents
    adj = {v:set() for v in relevant}
    for child in relevant:
        family = {child} | {u for u,v,_ in arcs if v == child}
        for v in family:
            adj[v].update(family - observed)
    seen, todo = set(), {start}
    while todo:
        v = todo.pop()
        seen.add(v)
        todo.update(adj[v] - seen)
    return end in seen


def subsets(vertices):
    return [set(c) for n in range(len(vertices)+1) for c in combinations(vertices, n)]


def parameters(key, sizes):
    states = dict(zip("ABCDE", sizes))
    return sum((size-1)*math.prod(states[u] for u,v,_ in edges(key) if v == node)
               for node,size in states.items())


number("A6-02", parameters("A6-02", [2]*4)-3)
number("A6-05", parameters("A6-05", [2]*4))
number("A6-08", parameters("A6-08", [3,2,4]))
number("A6-11", sum(not connected(edges("A6-11"), "A", "D", s) for s in subsets("BCE")))
number("A6-14", sum(connected(edges("A6-14"), "A", "E", s) for s in subsets("BCDF")))
assert [s for s in subsets("BC") if not connected(edges("A6-07"), "A", "D", s)] == [set("BC")]
number("A7-02", 2*3*5)
number("A7-05", 3/sum([2,3,7]))
number("A7-07", 0.8*0.3+0.2*0.7)
number("A7-08", sum(a*b for a,b in zip([2,5],[3,4])))
number("A7-11", 2**len(set("AB"+"BC"+"BD")))


def peak(order):
    factors = list(map(set, ["AB","BC","CD","DE","EA"]))
    largest = 0
    for v in order:
        scope = set.union(*(f for f in factors if v in f))
        largest = max(largest, 2**len(scope))
        factors = [f for f in factors if v not in f] + [scope-{v}]
    return largest


number("A7-14", min(map(peak, permutations("ABCDE", 4))))
number("A8-01", 60/200)
number("A8-02", 500*0.04)
number("A8-04", 12/80)
number("A8-05", 0.6*0.25)
number("A8-07", (2+4)/(2+1+4+1))
number("A8-08", 0.9**3)
number("A8-10", 3**2)
weights = [1,1,1,3]
number("A8-11", sum(weights)**2/sum(w*w for w in weights))
number("A8-14", 0.4*0.9/(0.4*0.9+0.6*0.2))
print("AI coverage, figures, all 40 numerical responses and selected choice checks passed.")
