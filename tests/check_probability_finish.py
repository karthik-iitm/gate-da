"""Regression checks for the 100 NAT and MCQ keys in P16–P25. Requires SciPy."""
import json
from fractions import Fraction
from math import exp, log, sqrt, isclose, ceil
from pathlib import Path

from scipy.integrate import quad
from scipy.stats import ttest_ind_from_stats, binom, chi2, chi2_contingency, chisquare, expon, norm, t, ttest_1samp, uniform

items = {q["id"]: q for i in range(16, 26)
         for q in json.loads(Path(f"src/originals/P{i}.json").read_text())}
checked = set()


def check(topic, number, expected, tol=1e-8):
    key = f"P{topic}-{number:02}"
    q = items[key]
    answer = q["answer"]
    if q["options"]:
        answer = q["options"]["ABCD".index(answer)]
        if answer.startswith("$") and answer.endswith("$"):
            answer = answer[1:-1]
    if isinstance(expected, str):
        assert answer == expected, (key, answer, expected)
    else:
        assert isclose(float(Fraction(answer)), expected, abs_tol=tol), (key, answer, expected)
    checked.add(key)


def integrate(func, lo=0, hi=1):
    return quad(func, lo, hi)[0]


def near(x, y):
    assert isclose(x, y, abs_tol=1e-8), (x, y)


check(16, 1, uniform(0, 20).cdf(11)-uniform(0, 20).cdf(6))
check(16, 2, uniform(-2, 8).pdf(0))
check(16, 4, uniform(-1, 5).cdf(2))
check(16, 5, uniform(0, 12).var())
check(16, 7, 7-0.2*(19-7)/0.6)
check(16, 8, r"\dfrac7{16}")
near(integrate(lambda x: min(x+.25, 1)-max(x-.25, 0)), 7/16)
check(16, 10, 6*integrate(lambda d: d*4*(1-2*d), 0, .5))
check(16, 11, r"\dfrac5{32}")
near(binom.sf(1, 3, .25), 5/32)
check(16, 13, r"\dfrac{1+\ln2}2")
near(integrate(lambda x: min(1, .5/x)), (1+log(2))/2)
check(16, 14, 2*integrate(lambda x: .8-(x+.2), .2, .6))

check(17, 1, 1/expon(scale=8).mean())
check(17, 2, "e^{-6}")
near(expon(scale=1/3).sf(2), exp(-6))
check(17, 4, expon(scale=12).expect(lb=20, conditional=True))
check(17, 5, r"(\ln2)/\lambda")
near(expon(scale=1/3).median(), log(2)/3)
check(17, 7, integrate(lambda x: 2*exp(-2*x)*exp(-3*x), 0, float('inf')))
check(17, 8, integrate(lambda x: exp(-x/2)*exp(-x/4)**2, 0, float('inf')))
check(17, 10, r"\dfrac{1-e^{-2}}2")
near(expon(scale=.5).expect(lambda x: min(1, x)), (1-exp(-2))/2)
check(17, 11, 6*integrate(lambda x: 1-(1-exp(-x))*(1-exp(-2*x)), 0, float('inf')))
check(17, 13, 10*expon(scale=.5).expect(lambda x: x*(1-exp(-3*x)))/.6)
check(17, 14, r"\dfrac13")
near(integrate(lambda y: exp(-y-max(2*y, 2-y)), 0, float('inf'))/(3*exp(-2)), 1/3)

check(18, 1, (44-50)/sqrt(16))
check(18, 3, norm(10, 2).sf(12), .00005)
check(18, 4, "(-1,16)")
check(18, 5, norm.cdf(1.5)-norm.cdf(-1.5), .00005)
check(18, 7, r"\Phi(1)")
near(norm(3, 3).sf(0), norm.cdf(1))
check(18, 8, (42+18)/2)
check(18, 10, min((i/100 for i in range(101)), key=lambda w: 3*w*w+9*(1-w)**2))
check(18, 11, r"\dfrac{p}{1-p}")
near(norm.sf(1)/norm.sf(-1), norm.sf(1)/(1-norm.sf(1)))
check(18, 14, 8*(.25**2+.25**2+.5**2))
check(18, 15, r"\dfrac16")
near(integrate(lambda x: 2*norm.pdf(x)*norm.sf(sqrt(3)*x), 0, 9), 1/6)

check(19, 1, 14-1)
check(19, 2, 1-2*.04)
check(19, 4, "t_{0.95,12}")
check(19, 5, (24-27)/sqrt(64/16))
check(19, 8, next(i for i in range(3, 30) if t.var(i)==1.25))
check(19, 9, "1-2p")
check(19, 10, t.var(6)/6)
check(19, 11, r"\dfrac1{12}")
near(t.cdf(sqrt(3), 1)-t.cdf(1, 1), 1/12)
check(19, 14, 25/(9+9/9))
check(19, 15, r"\sqrt3R")

check(20, 1, r"\chi^2_5")
check(20, 2, chi2.var(7))
check(20, 4, chi2.mean(4)+chi2.mean(9))
check(20, 5, "(X-3)^2/4")
check(20, 7, 10*6/4)
check(20, 8, chi2.sf(4, 1), .00001)
check(20, 10, r"\chi^2_2")
check(20, 11, chi2(11, scale=3).var())
check(20, 13, chi2(2, scale=3).var())
check(20, 15, r"\chi^2_2")

check(21, 1, sqrt(144/36))
check(21, 2, r"\sqrt n(\bar X_n-\mu)/\sigma")
check(21, 4, "N(500,400)")
check(21, 5, (21.5-20)/sqrt(64/64))
check(21, 7, norm(10, .5).sf(11), .00001)
check(21, 8, r"1-\Phi(1.9)")
check(21, 10, 16/64+9/36)
check(21, 11, 1+4/10**10)
check(21, 13, "e^{-1}")
near(binom.pmf(0, 10**8, 1e-8), exp(-1))
check(21, 14, 16/(4*4))

check(22, 1, (20-12)/2)
check(22, 2, r"Across repeated samples, $95\%$ of intervals cover the mean in the long run.")
check(22, 4, 32+1.96*sqrt(100/100))
check(22, 5, "z_{0.99}")
check(22, 7, next(n for n in range(1, 100) if 1.96*9/sqrt(n)<=2))
check(22, 8, ceil((2*.5/.05)**2))
check(22, 10, r"4\pm2\sqrt2")
check(22, 11, binom.pmf(1, 2, .9))
check(22, 13, "[60/20.48,60/3.25]")
check(22, 14, norm.cdf(1)-norm.cdf(-2), .0001)

check(23, 1, (54-50)/sqrt(144/36))
check(23, 2, "Z<-1.645")
check(23, 4, 2*norm.sf(1.8), .0001)
check(23, 5, r"Reject at $5\%$ but fail to reject at $1\%$.")
check(23, 7, r"\dfrac{8}{\sqrt{24}}")
check(23, 8, (17-12-2)**2/(36/36+16/16))
check(23, 10, norm(2.645, 1).sf(1.645), .00005)
check(23, 11, chi2_contingency([[60,40],[40,60]], correction=False).statistic)
check(23, 13, next(n for n in range(1, 100) if norm.sf(1.645-.4*sqrt(n))>=.90))
check(23, 14, norm.sf(1)+norm.cdf(-3), .00005)

check(24, 1, "One-sample $t$-test")
check(24, 2, 21-1)
check(24, 4, (14-16)/sqrt(25/25))
check(24, 5, "Only the upper-tail test rejects.")
assert t.sf(2.1,9)<.05<2*t.sf(2.1,9)
check(24, 7, (4*5+10*10)/15)
check(24, 8, r"\sqrt5")
check(24, 10, ttest_1samp([1,2,3,4,5],0).statistic**2)
check(24, 11, ttest_ind_from_stats(3,3,4,0,1,12).statistic**2)
check(24, 13, 16*4/(25+9-2*.8*5*3))
check(24, 14, r"-\dfrac{\sqrt5}{2}")
near(-2/sqrt((4/2.5)**2*90/72), -sqrt(5)/2)

check(25, 1, 200*.15)
check(25, 2, (18-12)**2/12)
check(25, 4, chi2_contingency([[10,20],[38,52]]).expected_freq[0,0])
check(25, 5, (4-1)*(5-1))
check(25, 7, chisquare([25,30,45],[20,30,50]).statistic)
check(25, 8, 7-1-2)
check(25, 10, chi2_contingency([[30,10],[10,30]], correction=False).statistic)
check(25, 11, 6-1-1-1)
check(25, 13, chi2_contingency([[45,15],[30,30]], correction=False).statistic)
check(25, 15, "Exactly when $O_1/E_1=O_2/E_2$")
assert checked == {k for k,q in items.items() if not q["options"] or len(q["answer"])==1}
print(len(checked), "NAT and MCQ keys passed")
