"""Enumerate discrete outcomes and cross-check the P10–P12 keys."""
from fractions import Fraction as F
from itertools import permutations, product
from math import comb, exp, factorial, isclose
from pathlib import Path
from statistics import mean, pvariance
import json
import re

bank = {q["id"]: q for n in (10, 11, 12)
        for q in json.loads(Path(f"src/originals/P{n}.json").read_text())}
checked = set()


def check(key, expected):
    q = bank[key]
    answer = q["answer"]
    if q["options"]:
        answer = q["options"]["ABCD".index(answer)].strip("$")
        answer = re.sub(r"\\dfrac\{?(\d+)\}?\{?(\d+)\}?", r"\1/\2", answer)
    assert F(answer) == expected, (key, answer, expected)
    checked.add(key)


def average(values):
    return mean(map(F, values))


def variance(values):
    return pvariance(list(map(F, values)))


check("P10-01", average(x == 0 for x in range(-3, 6)))
check("P10-02", average(range(41, 61)))
check("P10-04", average(3 < x <= 11 for x in range(20)))
check("P10-06", variance(range(1, 8)))
endpoints = [(9-i, 9+i) for i in range(12) if variance(range(9-i, 10+i)) == 10]
assert len(endpoints) == 1
check("P10-07", endpoints[0][0]*endpoints[0][1])
check("P10-08", average(x % 5 for x in range(17)))
check("P10-10", 16*average(max(s) for s in product(range(1, 5), repeat=3)))
check("P10-12", average(abs(x-y) for x, y in permutations(range(8), 2)))
check("P10-13", average(len(set(s)) == 3 for s in product(range(6), repeat=3)
                        if max(s)-min(s) == 3))
check("P10-14", 4*variance(x for x in range(1, 11) for start in range(1, 8)
                          if start <= x < start+4))


def binomial(n, p, k):
    return comb(n, k)*p**k*(1-p)**(n-k)


check("P11-02", sum(k*binomial(12, F(1, 4), k) for k in range(13)))
check("P11-03", average(not any(s) for s in product(range(2), repeat=5)))
check("P11-04", average(s.count(0) == 2 for s in product(range(5), repeat=4)))
check("P11-06", average(min(s) < 3 for s in product(range(5), repeat=3)))
check("P11-08", next(i for i in range(1, 9) if
                     binomial(8, F(i, 9), 3) == binomial(8, F(i, 9), 4)))
check("P11-09", average(sum(s[:4]) == 2 for s in product(range(2), repeat=7)
                        if sum(s) == 3))
check("P11-10", average(s.count(0) == 1 for s in product(range(4), repeat=8)
                        if 0 not in s[:3]))
check("P11-12", next(n for n in range(2, 12)
                     if sum(binomial(n, F(1, 2), k) for k in range(2, n+1)) >= F(95, 100)))
check("P11-13", average(sum(s)*(sum(s)-1) for s in product(range(2), repeat=6)
                        if sum(s) >= 3))
check("P11-14", 16*variance(sum(a*b for a, b in zip(s, s[1:]))
                           for s in product(range(2), repeat=8)))


def poisson(rate):
    masses = [exp(-rate)]
    for k in range(1, 100):
        masses.append(masses[-1]*rate/k)
    assert isclose(sum(masses), 1)
    return masses


def moments(masses):
    mu = sum(k*w for k, w in enumerate(masses))/sum(masses)
    var = sum((k-mu)**2*w for k, w in enumerate(masses))/sum(masses)
    return mu, var


def formula(key, expression, actual, predicted):
    q = bank[key]
    assert q["options"]["ABCD".index(q["answer"])] == "$"+expression+"$"
    assert isclose(actual, predicted, abs_tol=1e-12)
    checked.add(key)


formula("P12-01", r"\dfrac92 e^{-3}", poisson(3)[2], 4.5*exp(-3))
check("P12-02", next(i for i in range(1, 16) if isclose(moments(poisson(i))[1], 9)))
formula("P12-04", r"e^{-3}", poisson(12/4)[0], exp(-3))
check("P12-05", next(i for i in range(1, 16) if isclose(poisson(i)[4], 2*poisson(i)[3])))
check("P12-07", next(i for i in range(1, 16)
                     if isclose(poisson(i**0.5)[1], poisson(i**0.5)[3])))
weights = [F(2**x*3**(4-x), factorial(x)*factorial(4-x)) for x in range(5)]
check("P12-08", weights[1]/sum(weights))
check("P12-10", round(sum(moments(poisson(i))[1]*w for i, w in [(2, 1), (3, 1), (5, 4)])))
q = 1-exp(-2)
formula("P12-11", r"\dfrac6q-\dfrac4{q^2}", moments([0]+poisson(2)[1:])[1], 6/q-4/q**2)
for rate in [0.1, 1, 3, 7]:
    even = [w if k % 2 == 0 else 0 for k, w in enumerate(poisson(rate))]
    formula("P12-13", r"\lambda\dfrac{1-e^{-2\lambda}}{1+e^{-2\lambda}}",
            moments(even)[0], rate*(1-exp(-2*rate))/(1+exp(-2*rate)))
weights = {y: F(2**x, factorial(x)*factorial(y)) for x, y in product(range(5), repeat=2)
           if x+2*y == 4}
check("P12-14", 19*sum(y*w for y, w in weights.items())/sum(weights.values()))
assert all(q["options"] or key in checked for key, q in bank.items())
print(len(checked), "answers checked, including all numerical entries")
