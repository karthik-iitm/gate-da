"""Check General Aptitude coverage, numerical keys and selected deductions."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from math import comb, isclose, sqrt
from pathlib import Path
from statistics import median, pvariance
from xml.etree import ElementTree

questions = {}
kinds = Counter()
for topic in range(1, 11):
    rows = json.loads(Path(f"src/originals/G{topic}.json").read_text())
    assert len(rows) == 15
    for i, q in enumerate(rows):
        assert q["id"] == f"G{topic}-{i+1:02}" and q["level"] == 1+i//3
        questions[topic,i+1] = q
        kind = q.get("format") or ("NAT" if not q["options"] else "MSQ" if len(q["answer"])>1 else "MCQ")
        kinds[kind] += 1
        expected = ("MCQ", "MCQ" if topic <= 3 else "NAT", "MSQ")[i%3]
        assert kind == ("MSQ" if q["id"] in {"G3-08", "G3-10", "G8-13"} else expected)
        if "figure" in q:
            assert q["figure"]["description"]
            ElementTree.parse(Path("public") / q["figure"]["path"])
assert kinds == {"MCQ":62, "NAT":35, "MSQ":53}


def labels(topic, n):
    svg = ElementTree.parse(Path("public") / questions[topic,n]["figure"]["path"])
    return [e.text for e in svg.iterfind(".//{*}text")]


def check(topic, *values):
    assert len(values) == 5
    for i,value in enumerate(values):
        q = questions[topic,3*i+2]
        assert isclose(float(q["answer"]), float(value)), (q["id"],value)


def selected(topic,n):
    q = questions[topic,n]
    return {q["options"]["ABCD".index(key)].replace("$","") for key in q["answer"]}


tickets = labels(4,2)
counts = dict(zip(labels(4,8)[2::2], map(int,labels(4,8)[3::2])))
check(4, sum(map(int,tickets[4::3])), 3*min(4+3,2+6), counts["35"]-counts["15"],
      sum(w*d for w,d in zip([2,3,4],[6,4,4])), sum(int(x)-1 for x in labels(4,14)))
digits = [i for i in range(10,100) if i-int(str(i)[::-1]) == 27 and i//10+i%10 == 11]
assert len(digits) == 1
check(5, (92/80-1)*100, 18/45*240, sqrt(2**3+1), digits[0], 81*Fraction(54,81)**3)
check(6, list(range(7,100,4))[19], len(set(permutations("LEVEL"))),
      110*sum(Fraction(1,n*(n+1)) for n in range(1,11)),
      sum(a+1<b and b+1<c for a,b,c in combinations(range(8),3)),
      sum(Fraction(3*n,2**n) for n in range(1,100)))
check(7, 14*9/2, 3**2*8, 9*(6+4)/6, 2*(8*4+4*4+8*4),
      (20+21-sqrt(20**2+21**2))/2)
pairs = list(combinations("WWWBB",2))
check(8, median([14,3,9,12,5,7]), 18*6-91, pvariance([2,4,4,6]),
      sum(a!=b for a,b in pairs)/len(pairs), (5*(8+6**2)-10**2)/4-((5*6-10)/4)**2)
schedules = [p for p in permutations("ABCD") if p.index("A")<p.index("C") and p.index("B")<p.index("D")]
circles = [p for p in permutations("BCDEF") if p[2]=="B" and abs(p.index("C")-p.index("D"))!=1]
check(9, 7+9-1, 21+(21-9), comb(7,2)-3, len(schedules), len(circles))
seats = ["".join(p) for p in permutations("PQRS")]
assert selected(9,7) == {p[1] for p in seats if "PQ" in p and p.index("R")<p.index("P") and p.index("S") in (1,2)}
models = [(p,q,r) for p,q,r in product([False,True],repeat=3)
          if p != q and q != r and r == (p == r)]
assert models == [(True,False,True)]
painted = sum(sum(c in (0,n-1) for c,n in zip(pos,(5,4,3))) == 2
              for pos in product(range(5),range(4),range(3)))
assemblies = [sum(v) for v in product(range(4),repeat=6)
              if [max(v[:3]),max(v[3:])] == [2,3]
              and list(map(max,zip(v[:3],v[3:]))) == [3,2,1]]
check(10, "NESW".index("W"), 5*3**2, sum(int(v)>=2 for v in labels(10,8)), painted, min(assemblies))
view = list(map(int, labels(10,13)[:9]))
assert selected(10,13) == {",".join(str(max(view[i::3])) for i in range(3))}
for n in [6,9]:
    opposite = [set("AC"), set("BD"), set("EF")]
    for option in questions[10,n]["options"]:
        faces = set(option) & set("ABCDEF")
        correct = faces in opposite if n==6 else all(len(faces & p)==1 for p in opposite)
        assert correct == (option in selected(10,n))
print("General Aptitude: 150 records, 35 numerical answers, SVG parsing and selected reasoning checks passed.")
