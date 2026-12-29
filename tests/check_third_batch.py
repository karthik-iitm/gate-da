"""Exact calculations for the numerical and selected multiple-choice items in P7–P9."""
import json
import re
from fractions import Fraction as F
from math import comb
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import mean, median, multimode, pvariance

bank = {q["id"]: q for i in (7, 8, 9)
        for q in json.loads(Path(f"src/originals/P{i}.json").read_text())}
checked = set()


def check(key, result):
    q = bank[key]
    answer = q["answer"]
    if q["options"]:
        answer = q["options"]["ABCD".index(answer)].strip("$")
        answer = re.sub(r"\\dfrac\{?(\d+)\}?\{?(\d+)\}?", r"\1/\2", answer)
    assert F(answer) == result, (key, answer, result)
    checked.add(key)


def var(values):
    return pvariance([F(x) for x in values])


def cov(pairs):
    x, y = zip(*pairs)
    return mean(F(a*b) for a, b in pairs) - mean(map(F, x))*mean(map(F, y))


die = range(1, 7)
check("P7-01", mean(x for x in die if x % 2))
check("P7-02", mean(x*x for x in [-2, -2, -2, 4]))
check("P7-04", mean([12]*3 + [22]*7))
check("P7-05", var(2*x+5 for x in [-4]*5 + [2]))
check("P7-07", var([8, 8, 12, 12, 12, 16, 16, 20]))
check("P7-09", 4*var(x for x, y in product(die, repeat=2) if x+y == 9))
# N is 3 or 7 with weights 3:1. The independent sizes 1 and 7
# have weights 5:1, yielding the specified first and second moments.
sums = []
for n in (3, 7):
    for k in range(n+1):
        weight = (3 if n == 3 else 1)*6**(7-n)*comb(n, k)*5**(n-k)
        sums.append((weight, n+6*k))
total = sum(w for w, x in sums)
mu = F(sum(w*x for w, x in sums), total)
check("P7-10", sum(w*(x-mu)**2 for w, x in sums)/total)
check("P7-11", mean(F(sum(y for y in die if y % 2 == x % 2), 3)
                    for x in die if x > 3))
counts = [sum(i < p for i in tosses) for p in (0, 1, 2)
          for tosses in product(range(2), repeat=4)]
check("P7-13", var(x for x in counts if x))
check("P7-14", min(t*var(range(1, t+1)) + (6-t)*var(range(t+1, 7))
                   for t in range(1, 6)))

check("P8-01", median([12, 4, 9, 2, 7, 20]))
check("P8-03", mean(map(F, [2, 2, 2, 4, 8, 8])))
check("P8-05", var([1, 1, 5, 5])**0.5)
check("P8-06", F(20*31 - 86 + 26, 20))
check("P8-08", var([3, 5, 3, 9, 9, 9, 9, 9]))
check("P8-10", var([4]*9))
assert mean([4]*9 + [14]) == 5 and var([4]*9 + [14]) == 9
known = [3, 4, 5, 7, 8, 9]
pair_sum = 8*6 - sum(known)
pair_squares = 8*(5+6**2) - sum(x*x for x in known)
check("P8-12", F(pair_sum**2-pair_squares, 2))
check("P8-13", var([2, 2, 2, 7, 7]))
def sorted_samples(prefix=(), remaining=30, lower=1):
    if len(prefix) == 4:
        if remaining >= lower:
            yield prefix + (remaining,)
        return
    for x in range(lower, remaining//(5-len(prefix))+1):
        yield from sorted_samples(prefix+(x,), remaining-x, x)


check("P8-14", sum(s[2] == 5 and multimode(s) == [4] for s in sorted_samples()))
check("P9-01", cov([(1, -5), (3, -1)]))
check("P9-02", F(-6, 4*5))
check("P9-04", cov([(3*x+7, 4-2*y) for x, y in [(-1, 2), (1, -2)]]))
check("P9-05", var([3-2, 3-2, 3-2, 3+2, -3+2, -3+2, -3+2, -3-2]))
pairs = list(permutations(range(1, 6), 2))
check("P9-08", cov(pairs)/var(x for x, y in pairs))
# Uniform discrete variables with variances 2, 3 and 5 respectively.
pairs = [(a+b, b-c) for a, b, c in product(range(-2, 3), [-3, 1, 1, 1], [-3, -1, 1, 3])]
check("P9-09", 40*cov(pairs)**2/(var(x for x, y in pairs)*var(y for x, y in pairs)))
pairs = [(2*x, x+z) for x, z in product([-1, 1], [-4, 2, 2])]
check("P9-10", F(6, 5))
assert cov([(x+F(6, 5)*y, 2*x-y) for x, y in pairs]) == 0
check("P9-11", cov([(4*g+s, 1+6*g-s) for g, s in product([0, 1], [-1, 1])]))
edges = [sum((x+1) % 10 in chosen for x in chosen)
         for chosen in combinations(range(10), 5)]
assert len(edges) == 252
check("P9-14", 81*var(edges))
assert all(q["options"] or key in checked for key, q in bank.items())
print(len(checked), "answers checked including all numerical entries")
