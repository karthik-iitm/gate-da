"""Independent numerical checks for the single-answer items in P13–P15."""
import json
import re
from itertools import product
from math import isclose, prod, sqrt
from pathlib import Path

bank = {q["id"]: q for n in (13, 14, 15)
        for q in json.loads(Path(f"src/originals/P{n}.json").read_text())}
checked = set()


def integral(f, a=0, b=1, steps=80):
    """Composite Simpson integration on one smooth interval."""
    h = (b-a)/steps
    return h/3 * (f(a)+f(b)+sum((4 if i % 2 else 2)*f(a+h*i)
                                 for i in range(1, steps)))


def check(key, result, expression=None, value=None):
    item = bank[key]
    answer = item["answer"]
    if item["options"]:
        answer = item["options"]["ABCD".index(answer)].strip("$")
    if expression is not None:
        assert answer == expression, (key, answer)
    else:
        fraction = re.fullmatch(r"\\dfrac\{?(\d+)\}?\{?(\d+)\}?", answer)
        value = (int(fraction[1])/int(fraction[2]) if fraction else float(answer))
    assert isclose(result, value, abs_tol=1e-8), (key, result, value)
    checked.add(key)


check("P13-01", 1/integral(lambda x: x, 0, 2))
check("P13-03", integral(lambda x: 6*x*(1-x)), "6x(1-x)", 1)
check("P13-04", integral(lambda x: 3*x*x, 0.5, 1))
check("P13-05", integral(lambda x: 2, 2, 3)/(1+integral(lambda x: 2, 1, 3)))
for y in (.1, .35, .72):
    check("P13-07", integral(lambda x: 2, y, 1), "2(1-y)", 2*(1-y))
    # Differentiate the probability of the preimage of [0,y].
    def cdf(t):
        return integral(lambda x: (1+x)/2, -sqrt(t), sqrt(t))
    check("P13-10", (cdf(y+1e-6)-cdf(y-1e-6))/2e-6,
          r"\dfrac1{2\sqrt y}", 1/(2*sqrt(y)))
check("P13-08", integral(lambda x: x**3)/integral(lambda x: x*x))
check("P13-11", (sqrt(.25)-.25)/integral(lambda x: x-x*x))
check("P13-14", 12*integral(lambda x: 4*x*(1.5-x), .5, 1))
check("P13-15", max(integral(lambda x: integral(
    lambda y: 1+a*(2*x-1)*(2*y-1), 0, .5), 0, .5) for a in (-1, 1)))

check("P14-01", 1-.72)
check("P14-03", .85-.2)
check("P14-05", sqrt(.81))
check("P14-06", .6-.6, r"P(2<X\le5)=0", 0)
check("P14-07", 7*(.5-.3)/.35)
check("P14-08", .3**2 + 2*.7*.3)
check("P14-10", .45/(.15+.45+.2))
check("P14-11", integral(lambda x: x*2*(1-x/3)/3, 0, 3))
weights = {-1: .2, 0: .4, 1: .4}
check("P14-13", sum(prod(weights[x] for x in triple)
                    for triple in product(weights, repeat=3) if sorted(triple)[1] == 0))
# Integrate the first moment over the corresponding probability bands.
check("P14-15", integral(lambda x: x/4) + integral(lambda x: x/2, 2, 2.5))

check("P15-01", .12/.3)
check("P15-02", integral(lambda x: 1, 0, .8))
check("P15-04", integral(lambda y: 2, 0, .15)/integral(lambda y: 2, 0, .6))
for x, y in ((.8, .1), (.6, .45), (.95, .85)):
    check("P15-05", 4*x*y/integral(lambda t: 4*t*y), "2x", 2*x)
    check("P15-08", 3*x/integral(lambda t: 3*t, y, 1),
          r"\dfrac{2x}{1-y^2}", 2*x/(1-y*y))
    check("P15-14", integral(lambda t: 1/t, sqrt(y), 1, 800) /
          integral(lambda t: 1/t, y, 1, 800))
check("P15-07", 12*integral(lambda x: x*(x+.5)))
outer, inner = sqrt(4-.6**2), sqrt(1-.6**2)
check("P15-10", (outer-1)/(2*(outer-inner)),
      r"\dfrac{\sqrt{91}-5}{2(\sqrt{91}-4)}", (sqrt(91)-5)/(2*(sqrt(91)-4)))
check("P15-11", 9*(integral(lambda x: x, 0, .5) +
                   integral(lambda x: 2*x*(1-x), .5, 1))/.75)
check("P15-13", 9*integral(lambda y: (1.5-y)**2, .5, 1) /
      integral(lambda y: 1.5-y, .5, 1))
assert checked == {k for k, q in bank.items() if not q["options"] or len(q["answer"]) == 1}
print(len(checked), "single-answer and numerical questions checked")
