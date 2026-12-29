"""Independent checks using exact probabilities and enumeration."""
from fractions import Fraction as F
from itertools import product, permutations, accumulate
from pathlib import Path
from statistics import mean, pvariance
import json
import re

bank = {q["id"]:q for n in (4,5,6)
        for q in json.loads(Path(f"src/originals/P{n}.json").read_text())}
checked = set()

def verify(key, value):
    q = bank[key]
    answer = q["answer"]
    if q["options"]:
        answer = q["options"]["ABCD".index(answer)].strip("$")
        answer = re.sub(r"\\dfrac\{?(\d+)\}?\{?(\d+)\}?", r"\1/\2", answer)
    assert F(answer) == value, (key, answer, value)
    checked.add(key)

verify("P4-01", F(12,32))
verify("P4-02", F(7,10)*F(4,10))
dice = [p for p in product(range(1,7),repeat=2) if sum(p)==8]
verify("P4-04", F(sum(6 in p for p in dice), len(dice)))
verify("P4-05", F(30*2+70*8,10000))
draws = [p for p in permutations("RRRRBBB",3) if p[0]!=p[1]]
verify("P4-07",F(sum(p[0]==p[2] for p in draws),len(draws)))
verify("P4-08",next(F(i,100) for i in range(101) if 85*i+10*(100-i)==5500))
bits = [p for p in product(range(2),repeat=4) if sum(p)>=2]
verify("P4-10", F(sum(p[0]==p[1] for p in bits),len(bits)))
verify("P4-11", 7*F(60-30,100-30))
# After toss one, a head stops at the next toss. If that toss is
# tails, the parity flips. Thus even-finish probability e solves
# e = 1/2 + (1-e)/2. Only HH on the first two tosses wins with HH.
even = next(F(i,12) for i in range(13) if i*2==12+12-i)
verify("P4-13",F(1,4)/even)
rolls = [p for p in product(range(1,7),repeat=4) if max(p)==4]
verify("P4-14",175*F(sum(p.count(4)==2 for p in rolls),len(rolls)))

verify("P5-02",F(8,8+2))
verify("P5-04",F(90,90+891))
verify("P5-05",F(4,4+76))
verify("P5-07",F(12,10+12+10))
verify("P5-08",F(1,1+4))
coins = [tuple(x<p for x in s) for p in (1,3) for s in product(range(4),repeat=3)]
verify("P5-10", F(sum(all(s) for s in coins),sum(all(s[:2]) for s in coins)))
verify("P5-11", max(F(i,1000) for i in range(1001) if F(90,90+F(9*i,10))>=F(4,5)))
both = sum(all(s[:2]) for s in coins)
mixed = sum(s[0]!=s[1] for s in coins)
verify("P5-13", F(both,mixed)*(F(19,10)-1))
def first_pass(h):
    hits = 0
    for path in product(range(3),repeat=7):
        walk = list(accumulate(1 if x<h else -1 for x in path))
        hits += walk[-1]==3 and max(walk[:-1])<3
    return hits
verify("P5-14", F(first_pass(2),first_pass(2)+8*first_pass(1)))

verify("P6-01",F(1,sum(range(1,4))))
verify("P6-02",mean(map(F,[8,-2,-2,-2])))
verify("P6-04",13-(-2)**2)
verify("P6-05",F(3,2)*2)
verify("P6-07",pvariance([F(x*x) for x in [-2,-1,-1,0,0,1,1,1,1,2]]))
verify("P6-08",64*mean(F(len(set(s))) for s in product(range(4),repeat=4)))
verify("P6-10",pvariance([F(sum(i==x for i,x in enumerate(s))) for s in permutations(range(4))]))
verify("P6-11",sum(x*x for x in [0]*8+[1]*4+[2]*2+[3,4]))
verify("P6-13",min(pvariance(list(map(F,s))) for s in product(range(6),repeat=5) if sum(s)==12))
verify("P6-14",729*pvariance([F(3-len(set(s))) for s in product(range(3),repeat=4)]))
assert all(q["options"] or k in checked for k,q in bank.items())
print(len(checked),"answers checked, including all 15 numerical entries")
