"""Mixed Practice accuracy checks. Run with Python and SymPy.

Recompute NAT results and numeric options from problem data. For conceptual
items, named choices preserve the reviewed conclusions across option shuffles.
Finite examples supplement the reasoning in the solutions, not general proofs.
"""

import json
import re
import sqlite3
from collections import Counter, deque
from heapq import heappop, heappush
from itertools import combinations, pairwise, permutations, product
from math import ceil, comb, inf, isclose
from pathlib import Path

import sympy as s
from sympy import Matrix
from sympy import Rational as R

bank = {
    q["id"]: q
    for q in json.loads((Path(__file__).resolve().parents[1] / "src/mixed.json").read_text())
}
checked = set()


def question(i):
    return bank[f"Mixed-{i:03}"]


def options(i):
    return [v.replace("$", "") for v in question(i)["options"]]


def verify(i, expected):
    assert i not in checked, i
    assert question(i)["answer"] == expected, (i, question(i)["answer"], expected)
    checked.add(i)


def choose(i, predicate):
    selected = "".join(c for c, value in zip("ABCD", options(i)) if predicate(value))
    assert selected and (question(i)["format"] == "MSQ" or len(selected) == 1), i
    verify(i, selected)


def named(i, *choices):
    assert set(choices) <= set(options(i)), i
    choose(i, lambda v: v in choices)


def number(value):
    value = re.sub(r"\\frac(\d)\{?(\d+)\}?", r"\1/\2", value)
    return R(value)


def check(i, result):
    if question(i)["format"] == "NAT":
        stored = question(i)["answer"]
        assert isclose(float(stored), float(result), abs_tol=1e-12, rel_tol=0), (i, stored, result)
        assert i not in checked, i
        checked.add(i)
    else:
        choose(i, lambda v: isclose(float(number(v)), float(result), abs_tol=1e-12, rel_tol=0))


def powerset(items):
    return [set(a) for k in range(len(items) + 1) for a in combinations(items, k)]


x, y, a = s.symbols("x y a", real=True)
bits = (0, 1)

# Probability and statistics
check(13, 2 * s.integrate(20 - x, (x, 5, 10)) / 400)
dist = Counter()
for size in [2, 6]:
    for sample in product(bits, repeat=size):
        dist[sum(sample)] += R(1, 2 ** (size + 1))
mean = sum(k * p for k, p in dist.items())
check(19, sum((k - mean) ** 2 * p for k, p in dist.items()))
center = s.eye(4) - s.ones(4) / 4
check(22, 2 * (center**2).trace())  # Gaussian quadratic form
check(39, (9 - 3 + 1) - 1 - 2)
check(43, 1 - 0.6554)
check(54, min((30 + 45 - 2 * overlap) / 100 for overlap in range(31)))
density = x * (2 - x)
check(65, s.maximum(density, x, s.Interval(0, 2)) / s.integrate(density, (x, 0, 2)))
triples = [(u, v, u ^ v) for u, v in product(bits, repeat=2)]
assert all(len({(t[i], t[j]) for t in triples}) == 4 for i, j in combinations(range(3), 2))
assert all(sum(t) % 2 == 0 for t in triples) and len(triples) < 8
named(70, "Each bit has mean 0.5", "The sum of all three bits is even", "Each pair is independent")
rolls = [(u, v) for u, v in product(range(1, 7), repeat=2) if u * v % 5 == 0]
check(97, R(sum(u + v > 8 for u, v in rolls), len(rolls)))
check(101, 18 * s.integrate((1 - y**2) / 2, (y, 0, R(1, 2))) / s.integrate(1 - y, (y, 0, R(1, 2))))
lengths = [min((t + (1,)).index(1) + 1, 4) for t in product(bits, repeat=4)]
check(109, 64 * (R(sum(v * v for v in lengths), 16) - R(sum(lengths), 16) ** 2))
check(111, sum(not {0, 1} <= set(team) for team in combinations(range(6), 4)) * comb(5, 2))
named(121, r"Z/\sqrt{(U^2+V^2)/2}", r"U/\sqrt{(Z^2+V^2)/2}")


def paired_squared(n):
    return 3**2 / (90 / (n - 1) / n)


check(125, round(100 * (paired_squared(11) / paired_squared(10) - 1), 2))
check(140, next(n for n in range(1, 500) if 2 * 2.5 / n**0.5 <= 2 / 8))
tickets = [n for n in range(1, 61) if n % 4 == 0 or n % 6 == 0]
check(142, sum(n % 12 == 0 for n in tickets) / len(tickets))
check(146, 5 + (8 - 2) * (0.5 * 3 * 4) / 9)
check(
    154,
    s.integrate(
        3 * s.exp(-3 * x) * ((1 - s.exp(-x)) * s.exp(-2 * x) + (1 - s.exp(-2 * x)) * s.exp(-x)),
        (x, 0, s.oo),
    ),
)
choose(158, lambda v: ((1 - number(v)) * s.eye(3) + number(v) * s.ones(3)).is_positive_semidefinite)
check(160, (10 * (9 + 12**2) - 18**2 + 8**2) / 10 - ((120 - 18 + 8) / 10) ** 2)
flips = [t for t in product(bits, repeat=8) if sum(t) == 3]
check(162, R(sum("111" in "".join(map(str, t)) for t in flips), len(flips)))
weights = [2**k * 3 ** (5 - k) * comb(5, k) for k in range(6)]
check(174, weights[2] / sum(weights))
check(183, sum(p * p for p in [1, 3, 6]) / 10)
assert (7344 - 144 * 50) / (144**0.5 * 6) == 2
check(189, 1 - 0.9772)
assert R(1, 4) * 2 + s.integrate(x / 4, (x, 0, 2)) == 1
named(191, "There is mass 0.25 at 2", "There is mass 0.25 at 0", "The median is 1")

# Calculus and optimization
d = s.diff(x**5 - 5 * x**3, x)
check(1, sum(1 for z in s.solve(d, x) if d.subs(x, z - R(1, 10)) * d.subs(x, z + R(1, 10)) < 0))
check(7, 30 - len({i // 2 + i for i in range(20)}))
assert s.limit(((1 + x) ** (1 / x) - s.E) / x, x, 0) == -s.E / 2
named(12, "-e/2")
disc = s.discriminant(x**3 - 3 * x + a, x)
check(24, sum(1 for n in range(-3, 4) if disc.subs(a, n) > 0))
choose(32, lambda v: number(v) > 0)
check(42, s.maximum(x * x * (6 - x), x, s.Interval(1, 5)))
assert [s.diff(6 * s.log(x), x).subs(x, k) for k in [1, 2, 4, 16]] == [6, 3, R(3, 2), R(3, 8)]
named(55, "f(1)=0", "f'(4)=3/2", "f'(16)=3/8")
check(72, s.minimum(x * x + (x * x - 3) ** 2, x))
check(75, s.limit((s.exp(2 * x) - s.cos(x) - 2 * x) / x**2, x, 0))
check(78, s.solve([2 * x + y - 18, x + 2 * y + 3], [x, y])[x])
named(86, "It attains a maximum", "It has a fixed point")
check(103, s.expand(5 - 3 * (x + x * x) + 4 * (x + x * x) ** 2).coeff(x, 2))
check(106, min(range(1, 97), key=lambda n: R(96, n) + n))
assert [s.diff(x * (2 - x), x).subs(x, i) for i in [0, 1, 2]] == [2, 0, -2]
named(
    112,
    "It has a local maximum at 1",
    "It is differentiable at 0",
    "Its left derivative at 2 is negative",
)
check(119, max(12 / 2, 3 * 2, 2 + 1))  # attains the geometric-mean lower bound
check(135, s.solve(2 * a + 2 - (4 - a), a)[0])
# Integrating factor (1-x)^3 gives a closed form independent of the series recurrence.
f = (1 + s.integrate(y * (1 - y) ** 2, (y, 0, x))) / (1 - x) ** 3
check(137, s.diff(f, x, 4).subs(x, 0))
check(144, s.limit((s.tan(x) - s.sin(x)) / x**3, x, 0))
check(157, s.maximum(x * (44 - 2 * x), x, s.Interval(0, 22)))
check(159, s.limit(x * s.log((x + 7) / (x + 2)), x, s.oo))
check(161, s.diff(s.log(1 + x + x * x), x, 5).subs(x, 0))
poly = [x - x**3 / 3, x - x**3 / 6, x + x**3 / 6, x - x**3 / 6 + x**4]
named(
    167, *(v for v, p in zip(options(167), poly) if (p - s.sin(x)).series(x, 0, 4).removeO() == 0)
)
check(170, s.diff(s.sqrt(s.exp(x) - 1), x).subs(x, s.log(5)))
check(185, 5 * 3 + s.solve(3 * a + a - 8, a)[0])
check(198, s.diff(s.exp(-3 * x), x, 2).subs(x, 0))

# Linear algebra and machine learning
named(
    4,
    "The least-squares minimizer is unique",
    "The residual is orthogonal to every column",
    "Possible residuals span a plane",
)
check(8, abs((Matrix([[4, 2], [1, 8]]) * Matrix([[1, 3], [2, 1]]).inv()).det()))
check(9, 8 - 1)
check(10, s.diag(0, 4, 2).norm() ** 2)
named(14, "All singular values equal 1", "An eigenvalue of -1")
assert s.reduce_inequalities(
    [9 * x * x < x * x + 9, 9 * x * x < 4 * x * x + 4, x > 0], x
).as_set() == s.Interval.open(0, 2 / s.sqrt(5))
named(15, r"0<s<2/\sqrt5")
gram = s.diag(3, 9)
check(17, sum((gram + 3 * s.eye(2)).inv() * gram * Matrix([8, 4])))
named(
    20,
    "Stopping whenever the best gain is zero prevents a perfect fit",
    "Both root tests have zero information gain",
    "Four leaves suffice for perfect classification",
)
named(25, "A^3=I", "B^2=A", "A is invertible")
odds = s.sqrt(R(1, 4) * 9)
check(26, odds / (1 + odds))
named(28, r"\det A=0", "x^TAx=0 for all real vectors", "The diagonal is zero")
check(34, s.solve(2 - (x - 1) ** 2 / 8 + (x - 5) ** 2 / 8, x)[0])
check(37, (6**2 / 3) / (6 / 3))
check(38, 1 / ((-1) ** 2 * 5))
check(46, sum(abs(i - j) for i, j in product([0, 8], [9, 12, 15])) / 6)
named(47, *(str(v) for v in (2, 3, -1) if v**2 != 2 * v + 3))
check(49, s.minimum(3 * x * x + 2 * x * (4 - x) + 3 * (4 - x) ** 2, x))
check(50, (7 * 4 + 5 * 3) - (7 * 3 + 4 * 3))
v, n = Matrix([4, 1, 3]), Matrix([1, -1, 2])
check(52, sum(v - v.dot(n) / n.dot(n) * n))
check(57, s.solve((5 * 16 + 20 * 16 * x) / 25 - 8, x)[0])


def merge_cost(left, right):
    data = left + right
    return sum((z - R(sum(data), len(data))) ** 2 for z in data)


check(60, min(merge_cost(u, v) for u, v in combinations([[0] * 2, [5] * 3, [9] * 6], 2)))
check(66, R(2 * 6, 18 + 4 * 6))
named(71, "Assign each patient to one fold", "Leave one patient out at a time")
check(74, Matrix([[1, 1, 0], [1, 0, 1], [0, 1, 1]]).rank())
loss = sum(s.log(1 + s.exp(x * u)) - label * x * u for u, label in [(1, 0), (3, 1), (5, 1)]) / 3
check(76, -s.diff(loss, x).subs(x, 0))
check(80, 5 * (7 * 4 + 1))
named(81, str(sorted([8, 4, 1])[-2]))
check(82, (16 - 4) / s.sqrt(3**2 + 4**2))
check(85, 6 * (R(1, 2) - R(1, 2) ** 2))
# Build four points with the stated means and centered sums and refit.
design = Matrix([[1, i] for i in [1, 3, 3, 5, 7]])
check(92, (design.pinv() * Matrix([4, 7, 7, 10, 7]))[1])


def gini(p, n):
    return 1 - R(p * p + n * n, (p + n) ** 2)


check(116, gini(6, 4) - R(4, 10) * gini(4, 0) - R(6, 10) * gini(2, 4))
check(118, 10 - 3)
choose(122, lambda v: Matrix([[1, number(v)], [number(v), 4]]).is_positive_definite)
prevalence = 10 * R(20, 900)
check(130, prevalence * R(80, 100) / (prevalence * R(80, 100) + (1 - prevalence) * R(20, 900)))
roots = s.solve(x * x - 5 * x + 6, x)
check(134, 1 + sum(z**4 for z in roots))
h = 2 * s.Max(0, x - 1) - 3 * s.Max(0, x - 4) + s.Max(0, x - 7)
check(139, len(s.solveset(h.rewrite(s.Piecewise) - 4, x, domain=s.S.Reals)))
check(141, 7 * (1 - 2 * 3))
check(150, 5 + 6 - 7)
check(153, (s.eye(9) + 2 * s.diag(s.eye(4), s.zeros(5))).det())
check(156, 7 - s.degree((x - 1) ** 2 * (x + 2), x))
check(172, s.kronecker_product(Matrix([[2, 1], [3, 4]]), s.eye(3)).det())
check(175, 7 - (9 - 5))
null = Matrix([[1, 0, 1], [0, 1, 2]]).nullspace()[0]
choose(176, lambda row: null.dot(Matrix(list(map(int, row.strip("()").split(","))))) == 0)
# Jordan blocks with nullity two realize all ranks in the Sylvester bounds.
block = Matrix([[0, 1], [0, 0]])
examples = [s.diag(block, block, s.eye(3)), s.diag(block, 0, s.eye(4)), s.diag(0, 0, s.eye(5))]
assert all(m.rank() == 5 for m in examples)
choose(177, lambda v: number(v) in {(m * m).rank() for m in examples})
check(180, Matrix([[2, 3], [6, 11]]).LUdecomposition()[1][1, 1])
choose(181, lambda v: 3 * (1 - number(v)) < 12 * number(v))
assert min(s.solve(x**2 - 6 * x + 2, x)) == 3 - s.sqrt(7)
named(186, r"3-\sqrt7")
points = [0, 2, 4, 11, 13]


def assign(centers):
    return [min(range(2), key=lambda j: abs(z - centers[j])) for z in points]


first = assign([0, 6])
second = assign(
    [sum(z for z, k in zip(points, first) if k == j) / first.count(j) for j in range(2)]
)
check(193, sum(i != j for i, j in zip(first, second)))
check(
    196,
    sum(
        1
        for ts in combinations(range(6), 4)
        if Matrix([[1, t, t * t, t**3] for t in ts]).det() != 0
    ),
)
check(199, ((5 * s.ones(2) + 2 * s.eye(2)).inv() * Matrix([30, 30]))[0])

# Programming, data structures, algorithms and databases
check(6, min(5 + 1, 2 + 4, 5 - 6 + 4))
arr = [1, 2, 3, 4, 5]
for i in range(len(arr)):
    arr[i] += arr[i - 1]
check(11, sum(arr))
check(16, 4 - 2 + 6)


def probes(key, lo=1, hi=31):
    mid = (lo + hi) // 2
    if mid == key:
        return 1
    return 1 + (probes(key, lo, mid - 1) if key < mid else probes(key, mid + 1, hi))


check(27, sum(map(probes, range(1, 32))))
check(30, sum(u > v for u, v in combinations([6, 2, 5, 1, 4, 3], 2)))
merges = set(permutations("AABBB"))
check(33, sum(next(i for i in range(1, 5) if len(set(t[i:])) == 1) for t in merges) / len(merges))


def closure(attrs, rules):
    result = set(attrs)
    while True:
        before = result.copy()
        for left, right in rules:
            if set(left) <= result:
                result.update(right)
        if result == before:
            return result


rules = [("A", "B"), ("BC", "D"), ("D", "A")]
superkeys = [k for k in powerset("ABCD") if len(closure(k, rules)) == 4]
choose(36, lambda v: set(v) in superkeys and not any(k < set(v) for k in superkeys))
check(40, len(closure("BC", [("A", "BC"), ("C", "D"), ("BD", "E")])))
check(44, sum(i for i in range(1, 6) if 2 not in range(i)))
check(53, sum(t.count(0) == 1 for t in product(range(3), range(4), range(5))))
check(58, 13 + 8 + 12)
check(59, 3 + 2**5 - sum(2 ** (5 - k) for k in (2, 3, 4)))
check(62, sum(b == c for b, c in product("aaabb", "aaaabbbbb")))
named(67, "AB and AC", "AB, AC and BC")
it = iter([3, 1, 7, 1, 5])
check(68, next(it) + sum(u * v for u, v in zip(it, it)))
check(69, 12 * (6 * 12 + 2 * 3))
pages = [0]
for size in [350, 300, 250] * 4:
    if pages[-1] + size > 600:
        pages.append(0)
    pages[-1] += size
check(77, len(pages))
pending, seen = [36], set()
while pending:
    v = pending.pop()
    if v >= 2 and v not in seen:
        seen.add(v)
        pending.extend([v // 2, v // 3])
check(79, len(seen))
check(84, (1 - 2 / 4) * 16)
check(88, sum(len(set(t)) == 2 for t in product(bits, repeat=5)))


def node(pos):
    return pos if pos < 5 else 5 + (pos - 5) % 7


check(89, next(i for i in range(1, 20) if node(i) == node(2 * i)))


def search_cost(order):
    total = cost = 0
    for prob, price in order:
        cost += price
        total += prob * cost
    return total


check(93, min(map(search_cost, permutations([(0.5, 5), (0.3, 1), (0.2, 1)]))))
named(95, "-z")
named(96, "The length of a is 6", "The length of b is 3", "Their first entries are equal")
named(
    98,
    "Merge sort preferring the right run on ties",
    "Selection sort swapping the leftmost minimum into place",
)
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE T(x INTEGER)")
for i, values in [(99, [2, 2, 3, 5, 5]), (168, [1, 1, 2, None]), (194, [1, 2, 2, None])]:
    db.execute("DELETE FROM T")
    db.executemany("INSERT INTO T VALUES (?)", [(v,) for v in values])
    result = db.execute(question(i)["prompt"].split(chr(96))[1]).fetchall()
    check(i, len(result) if i == 194 else result[0][0])


def calls(n):
    return 1 if n < 3 else 1 + calls(n // 2) + calls(n - 3)


check(102, calls(12))

orders = set()
for lists in product(*[permutations(v) for v in ("BC", "ADE", "AEF", "B", "BC", "C")]):
    neighbors = dict(zip("ABCDEF", lists))
    queue = ["A"]
    for u in queue:
        queue.extend(v for v in neighbors[u] if v not in queue)
    orders.add(" ".join(queue))
choose(104, orders.__contains__)
check(108, 50 + 60 + 70 - 2 * 20 - 30)
check(114, sum(p in (1, 10) for p in range(1, 11)) / 10)
check(115, sum(i != j and (i >= 4 or j in {2, 3, 4}) for i, j in product(range(6), repeat=2)))
check(126, s.solve((x - 14) * R(1, 2) / 16 + R(1, 4) - 1, x)[0])
check(
    128,
    max(sum(v == 3 for v in sizes) for sizes in product(range(1, 4), repeat=5) if sum(sizes) == 12),
)
check(133, ceil(421 / ((2048 - 48) // (96 + 4))))
check(136, sum(len({(7 + j * k) % 30 for j in range(30)}) == 10 for k in range(1, 30)))
jobs = deque(enumerate([7, 4, 5]))
elapsed = 0
while jobs:
    job, left = jobs.popleft()
    elapsed += min(3, left)
    if left > 3:
        jobs.append((job, left - 3))
    elif job == 1:
        break
check(138, elapsed)


def stack_capacity(sequence):
    arrivals = deque(sorted(sequence))
    stack = []
    peak = 0
    for v in sequence:
        while arrivals and (not stack or stack[-1] != v):
            stack.append(arrivals.popleft())
            peak = max(peak, len(stack))
        if not stack or stack.pop() != v:
            return inf
    return peak


check(143, stack_capacity([3, 2, 5, 6, 4, 1]))
choose(188, lambda v: stack_capacity(v.split()) < inf)
db.commit()
db.execute("PRAGMA foreign_keys=ON")
db.executescript(
    "CREATE TABLE nodes(id INTEGER PRIMARY KEY, parent INTEGER REFERENCES nodes(id));"
    "INSERT INTO nodes VALUES(1,NULL),(2,NULL);"
)


def valid_insert(v):
    db.execute("SAVEPOINT sample")
    try:
        db.execute("INSERT INTO nodes VALUES (?,?)", tuple(map(int, v.strip("()").split(","))))
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.execute("ROLLBACK TO sample")
        db.execute("RELEASE sample")


choose(145, valid_insert)
db.close()
rules = [("A", "B"), ("B", "A"), ("C", "D"), ("D", "C")]
check(147, sum(len(closure(k, rules)) == 4 for k in powerset("ABCD")))
instances = list(combinations(product(bits, repeat=3), 5))
assert all(len(set(col)) == 2 for rows in instances for col in zip(*rows))
assert min(len({r[:2] for r in rows}) for rows in instances) == 3
named(149, "No pair of columns is a key for this instance", "Each column uses both values")
check(152, max(sum(comb(v, 2) for v in t) for t in product(range(1, 8), repeat=3) if sum(t) == 9))
costs = [3 + 4, 1 + 6, 1 + 2 + 4, 8]
check(163, costs.count(min(costs)))
check(164, len(set(permutations("AABBCC"))))
check(179, next(k for k in range(1, 20) if -(2 ** (k - 1)) <= -700 and 2 ** (k - 1) > 900))
named(187, "Population variance", "Mean", "Sum of squared observations")
check(192, comb(8, 2) - max(k * (8 - k) for k in range(9)))
slots = set()
count = 0
for key in [21, 32, 10, 43]:
    i = key % 11
    count += 1
    while i in slots:
        count += 1
        i = (i + 1) % 11
    slots.add(i)
check(197, count)

# Artificial intelligence and aptitude
check(2, sum(path[:3].count("R") != 2 for path in set(permutations("RRRRUUU"))))
check(
    3,
    sum(
        c == 1 and sum([a == 0, b == 0, c != 0, d == 3]) == 2
        for a, b, c, d in permutations(range(4))
    ),
)
check(5, sum(all(i != v for i, v in enumerate(t)) for t in permutations(range(3))))
named(18, r"\{A\}")  # block the fork without opening the collider
check(21, next(n for n in range(1, 30) if 7 + sum(range(3, 2 * n, 2)) > 200))
check(23, sum(all(v - u >= 3 for u, v in pairwise(t)) for t in combinations(range(1, 13), 4)))


def leaf_count(tree):
    count = 0

    def visit(node, maximizing, alpha, beta):
        nonlocal count
        if isinstance(node, int):
            count += 1
            return node
        value = -inf if maximizing else inf
        for child in node:
            v = visit(child, not maximizing, alpha, beta)
            if maximizing:
                value = max(value, v)
                alpha = max(alpha, value)
            else:
                value = min(value, v)
                beta = min(beta, value)
            if alpha >= beta:
                break
        return value

    visit(tree, True, -inf, inf)
    return count


check(29, leaf_count([[6, 9, 8], [4, 12, 7], [10, 5, 13]]))
check(131, 8 - leaf_count([[[2, 7], [8, 1]], [[5, 6], [9, 10]]]))
named(31, "was")
assert [(t, c, m) for t, c, m in permutations("TCM") if t != "T" and c != "C" and m == "T"] == [
    ("C", "M", "T")
]
named(35, "Coffee and mixture")
named(41, "Visits rose during a month with both changes")


def search(edges, h):
    closed, queue, best = set(), [(0, 0, "S")], {"S": 0}
    improvements = 0
    while queue:
        _, cost, u = heappop(queue)
        if u in closed:
            continue
        if u == "T":
            return cost, improvements
        closed.add(u)
        for (p, v), weight in edges.items():
            if p == u and v not in closed and cost + weight < best.get(v, inf):
                if v == "T" and v in best:
                    improvements += 1
                best[v] = cost + weight
                heappush(queue, (best[v] + h.get(v, 0), best[v], v))
    raise AssertionError("Unreachable goal")


edges = {"SA": 4, "SB": 1, "BA": 1, "AT": 4, "BT": 8}
check(45, search(edges, {"B": 5})[0] - search(edges, {})[0])
check(107, search({"SA": 6, "SB": 2, "BA": 1, "AT": 4, "BT": 9, "ST": 8}, {})[1])
check(48, 35 * (1 - s.cos(245 * s.pi / 35)))
models = [
    (p, q, r, t)
    for p, q, r, t in product(bits, repeat=4)
    if (p or q) and p <= r and q <= t and not (r and t)
]
assert set(models) == {(1, 0, 1, 0), (0, 1, 0, 1)}
named(51, r"p\Leftrightarrow r", r"\neg(p\land q)", r"r\lor s")
named(56, "Very careful work produced little visible change")
joint = Matrix([[0.8, 0.2], [0.2, 0.8]]) * Matrix([[0.9, 0.1], [0.1, 0.9]]) / 2
check(61, joint[1, 1] / sum(joint[:, 1]))
check(
    63,
    sum(
        len(set(t) & set("AB")) == 1 and ("C" not in t or "D" in t)
        for t in combinations("ABCDE", 3)
    ),
)
check(64, 2 * 4 * 2 * 5)
named(73, "Only the empty set")
check(83, sum(t[-1] % 2 == 0 and t[0] > t[-1] for t in permutations(range(1, 6))))
w = [1, 2, 3, 4, 10]
check(87, sum(w[::2]) / sum(w))
check(90, (R(1, 4) * R(2, 3) + R(3, 4) * R(1, 3)) / (1 - R(3, 4) * R(2, 3)))
check(91, sum(r == p + 1 and t == 4 and u < q for p, q, r, u, t in permutations(range(5))))
check(94, 60 * (1 - 3 * (R(1, 6) - R(1, 10))) * 6)
choose(100, lambda v: 4 + 9 * number(v) < 10 + 2 * number(v))
check(105, s.solve(3 * x * R(4, 100) + 2 * x * R(9, 100) - 180, x)[0] * 2)
check(110, 112 / 0.8 - 100)
check(113, sum(2**depth * (5 - depth) for depth in range(5)))
frontier = ["S"]
for state in frontier:
    if state == "E":
        break
    for child in {"S": "ABC", "A": "DE", "B": "EF", "C": "DG"}.get(state, ""):
        if child not in frontier:
            frontier.append(child)
check(117, len(frontier) - frontier.index("E") - 1)
named(120, r"\min(h,k)", r"\max(h,k)", "(h+2k)/3")
named(123, ["East", "North", "West", "South"][((-135 + 270 - 45) % 360) // 90])
check(124, R(3 * 8 * 5, 3 * 8 * 5 + 7 * 2 * 4))
check(127, sum((p or q) and p <= r and q <= t for p, q, r, t in product(bits, repeat=4)))
check(129, s.solve((150 - x - 10) * 40 + 70 * x - 7700, x)[0])
u, v = s.solve([2 * (x + y) - 60, x * x + y * y - 22**2], [x, y])[0]
check(132, (u - 2) * (v - 2))
check(148, 400 * 30 * 1.02 / (400 * 0.85))
named(151, r"\exists x\,\forall y\,\neg R(y,x)")
check(
    155,
    sum((i in (0, 3)) + (j in (0, 4)) == 1 for i, j, k in product(range(4), range(5), range(7))),
)
check(165, 7 * 32 + 6 * 39 - 12 * 35)
check(166, sum(bool(a or b) and b <= c <= d <= a for a, b, c, d in product(bits, repeat=4)))
check(169, 1 / (R(1, 12) - (1 - R(4, 12)) / 12))
# On two points the single-loop relation witnesses both failed implications.
named(171, "Every element has an incoming edge", "Every element has an outgoing edge")
check(173, (s.sqrt(25**2 + 4 * 150) - 25) / 2)
choose(178, lambda v: 8 <= 3 + number(v) and number(v) <= 4 + 2)
check(
    182,
    max(
        50 - a - b - 8 - d
        for a, b in combinations(range(1, 8), 2)
        for d in range(9, 31)
        if 50 - a - b - 8 - d > d
    ),
)
check(184, 10 / R(4, 100))
check(190, sum(sum(i < 3 and j < 3 for i, j in pairwise(t)) == 1 for t in permutations(range(7))))
named(195, "An unregistered visitor enters the archive")
check(200, sum(min(i + 2, 10 - i) > 4 for i in range(-10, 11)))

assert len(bank) == 200 and checked == set(range(1, 201))
print("Mixed Practice checks passed for all 200 IDs:", Counter(q["format"] for q in bank.values()))
