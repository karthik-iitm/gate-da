"""Independent enumeration checks for the first three original sets."""
from itertools import permutations, product, combinations
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import json

bank = {q["id"]:q for n in range(1,4)
        for q in json.loads(Path(f"src/originals/P{n}.json").read_text())}

def check(key, value):
    q = bank[key]
    actual = q["answer"]
    if q["options"]:
        actual = q["options"]["ABCD".index(actual)].strip("$")
    assert F(actual) == value, (key,actual,value)

check("P1-01", len(list(permutations(range(6),2))))
check("P1-02", len(list(combinations(range(8),3))))
check("P1-04", len(set(permutations("BANANA"))))
check("P1-05", sum(a != 0 and d % 2 == 0 for a,b,c,d in permutations(range(5),4)))
check("P1-07", sum(s.count("1")==4 and "11" not in s
                   for s in map("".join, product("01",repeat=9))))
check("P1-08", sum(1 not in (p[0],p[-1]) for p in permutations(range(1,7))))
check("P1-10", sum(sum(p)==10 for p in product(range(1,5),repeat=4)))
check("P1-11", sum(sum(i==j for i,j in enumerate(p))==2 for p in permutations(range(6))))
parts = {tuple(sorted(tuple(i for i,x in enumerate(p) if x==j) for j in range(3)))
         for p in product(range(3),repeat=8) if len(set(p))==3 and max(Counter(p).values())<=4}
check("P1-13",len(parts))
check("P1-14",sum(sum(s[i:i+3]=="101" for i in range(6))==2
                  for s in map("".join,product("01",repeat=8))))
paths = [s for s in product((-1,1),repeat=8)
         if sum(s)==0 and all(sum(s[:i])>=0 for i in range(1,8))]
assert [len(paths),sum(sum(s[:4])==0 for s in paths),
        sum(all(sum(s[:i]) for i in range(1,8)) for s in paths),
        sum(s[:2]==(1,1) for s in paths)]==[14,4,5,9]

check("P2-02", 1-F(18,100))
check("P2-05", F(2+4,sum(range(1,5))))
check("P2-08", 200-90-80-70+35+30+25-15)
check("P3-02", F(1,2)**4)
check("P3-05", (F(76,100)-F(4,10))/(1-F(4,10)))

# Enumerate integer Venn region masses. Each unit is 1/scale.
def feasible(scale, marginals, pairs):
    a,b,c=marginals
    ab,ac,bc=pairs
    for t in range(min(pairs)+1):
        regions=[t,ab-t,ac-t,bc-t,a-ab-ac+t,b-ab-bc+t,c-ac-bc+t]
        if min(regions)>=0 and sum(regions)<=scale:
            yield t,scale-sum(regions)
check("P2-11", min(F(10-none,10) for ac in range(5)
                   for _,none in feasible(10,(6,5,4),(3,ac,2))))
assert [t for t,_ in feasible(100,(50,50,50),(35,30,25))]==list(range(15,26))
check("P2-14",max(F(two,10) for one,two,three in product(range(10),repeat=3)
                  if one+two+three<=9 and one+2*two+3*three+4==24))
check("P3-14", max(F(n,100) for _,n in feasible(100,(60,60,60),(36,36,36))))
check("P3-08", F(sum(s[0]!=0 and s[1]==0 for s in product(range(5),repeat=2)),25))
check("P3-11", F(sum(s.count(0)%2 for s in product(range(4),repeat=5)),4**5))
outcomes=[tuple(i<p for i in s) for p in [1,3] for s in product(range(4),repeat=3)]
agree=F(sum(x==y for x,y,z in outcomes),len(outcomes))
delta=F(sum(x==y==z for x,y,z in outcomes),len(outcomes))-agree**2
assert delta==F(3,64)
q=bank["P3-13"]
assert q["options"]["ABCD".index(q["answer"])]==r"$\dfrac{3}{64}$"
print("Enumeration checks passed")
