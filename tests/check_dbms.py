"""Run from the repository root. Uses only Python's standard library."""
import json
import sqlite3
from collections import Counter
from itertools import combinations, product
from math import ceil, comb, factorial, isclose
from pathlib import Path
from statistics import median, mean
from xml.etree import ElementTree

bank = {}
for k in range(1, 16):
    rows = json.loads(Path(f"src/originals/B{k}.json").read_text())
    assert len(rows) == 15
    for i, row in enumerate(rows):
        assert row["id"] == f"B{k}-{i+1:02}" and row["level"] == 1+i//3
        if "figure" in row:
            ElementTree.parse(Path("public") / row["figure"]["path"])
            assert row["figure"]["description"]
        bank[k, i+1] = row


def check(k, *expected):
    assert len(expected) == 5
    for n, value in enumerate(expected):
        q = bank[k, 3*n+2]
        assert not q["options"] and isclose(float(q["answer"]), value), (q["id"], value)


def table(k, n):
    path = bank[k,n]["figure"]["path"]
    cells = [e.text for e in ElementTree.parse("public/"+path).iterfind(".//{*}text")]
    width = bank[k,n]["figure"]["description"].split(". Rows:")[0].count(",")+1
    return [cells[i:i+width] for i in range(width, len(cells), width)]


check(1, 24, 8*3, 10*2//3, sum(len(set(a)) == 2 for a in product(range(2), repeat=4)),
      sum(all(a.count(t) == 2 for t in range(3)) for a in product(range(3), repeat=6)))
check(2, 7*4, 2**4, comb(2*3, 2), (4+1)**3, comb(4,3)*comb(5,3)*factorial(3))
r = set(map(tuple, table(3,8)))
s = {("a","1"),("b","1")}
check(3, len({b for a,b in table(3,2)}), sum(int(x)*int(y) for _,x,y in table(3,5)),
      len({a for a,b in r-s} - {a for a,b in s}), sum(comb(i,2) for i in (3,4,5)),
      sum({"x":2,"y":3}[b]*{"u":4,"v":5}[c] for b,c in table(3,14)))
scores = [int(b) for a,b in table(4,8)]
counts = Counter(b for a,b in table(4,11))
skills = [set(b) for a,b in table(4,14)]
check(4, sum(int(b)>3 for a,b in table(4,2)), len(set("tuv")-{"u"}), scores.count(max(scores)),
      sum(n for n in counts.values() if n == 2), sum(a < b for a in skills for b in skills))

# Execute the exact query shown to the student. Reuse displayed input tables.
def query(n, setup="", schema=""):
    with sqlite3.connect(":memory:") as db:
        db.executescript(setup)
        if schema:
            name = schema.split("(")[0]
            db.execute("CREATE TABLE " + schema)
            for row in table(5,n):
                db.execute(f"INSERT INTO {name} VALUES (" + ",".join("?"*len(row)) + ")",
                           [None if x == "NULL" else x for x in row])
        return db.execute(bank[5,n]["prompt"].split(chr(96))[1]).fetchall()


assert len(query(1, schema="T(id,x)")) == 3
assert query(4, schema="T(g,x INTEGER)") == [("a",)]
assert query(6, "CREATE TABLE T(x);") == [(0,None,None)]
assert query(7, "CREATE TABLE R(k INTEGER); INSERT INTO R VALUES (1),(2),(3);",
             "S(k INTEGER,flag)") == [(4,)]
assert dict(query(9, schema="T(g,x INTEGER)")) == {"a":1,"b":0,None:2}
assert query(10, schema="T(g,x INTEGER)") == [(9,)]
assert query(12, """CREATE TABLE R(id); INSERT INTO R VALUES (1),(2);
CREATE TABLE S(rid); INSERT INTO S VALUES (NULL),(1),(1);""") == [(2,)]
assert set(query(13, """CREATE TABLE S(id); INSERT INTO S VALUES ('a'),('b'),('c');
CREATE TABLE R(c); INSERT INTO R VALUES ('X'),('Y');""", "E(s,c)")) == {("a",),("c",)}
assert dict(query(15, "CREATE TABLE T(x); INSERT INTO T VALUES (8),(8),(6),(4),(4);")) == {8:4,6:3,4:10}
check(5, query(2, schema="T(x INTEGER)")[0][0],
      query(5, """CREATE TABLE R(k); INSERT INTO R VALUES (1),(1),(2),(3);
CREATE TABLE S(k); INSERT INTO S VALUES (1),(1),(1),(2),(4);""")[0][0],
      query(8, """CREATE TABLE R(x); INSERT INTO R VALUES (1),(2),(3);
CREATE TABLE S(x); INSERT INTO S VALUES (2),(NULL);""")[0][0],
      query(11, "CREATE TABLE T(x); INSERT INTO T VALUES (9),(9),(7),(7),(4),(2);")[0][0],
      query(14, """CREATE TABLE Payment(oid,amount); INSERT INTO Payment VALUES (1,30),(1,40),(2,20);
CREATE TABLE Item(oid); INSERT INTO Item VALUES (1),(1),(1),(2),(2);""")[0][0])
check(6, len({2,3,4,7,None} & {2,4,7,None}), 1+3+sum([2,4,1]), [1,1,1,1,1,2,2,2].count(1),
      3**4, sum(max(Counter(t).values())<=2 for t in product(range(3), repeat=3)))


def closure(seed, rules):
    result = set(seed)
    while True:
        before = len(result)
        for rule in rules.split():
            left, right = rule.split(">")
            if set(left) <= result:
                result.update(right)
        if len(result) == before:
            return result


def keys(attrs, rules, minimal=True):
    found = []
    for n in range(len(attrs)+1):
        for candidate in combinations(attrs,n):
            if minimal and any(key <= set(candidate) for key in found):
                continue
            if closure(candidate, rules) == set(attrs):
                found.append(set(candidate))
    return found


check(7, len(keys("ABC","A>BC",False)), len(keys("ABCD","A>B B>A B>C")),
      len(closure("AC","AB>C C>D AD>E E>B FG>A")), len(keys("ABCDEF","AB>CDEF BC>ADEF",False)),
      len(keys("ABCD","AB>C C>A C>D D>B")))
r = table(8,8)
joined = {(a,b,c) for a,b,_ in r for _,y,c in r if y==b}
check(8, len(set("AB")|set("BC")), sum(len(closure(a,"A>B"))>1 for a in "ABC"),
      len(joined)-len(r), 3+len(keys("ABCDE","A>B B>C D>E")),
      sum(len(closure(pair,"A>B"))>2 for pair in combinations("ABCD",2)))
check(9, (4096-96)//150, 20*1024-60*300, (4096-64)//104,
      sum(i//400 != (i+149)//400 for i in range(0,3000,150)), 960//8-ceil(960/(1000//105)))
check(10, 94%11, max(p for p in range(1,100) if p*8+(p-1)*12<=500), 6**2*8,
      1200//30+ceil(1200/30/8)+1, 2*4**2*3)
check(11, 2**12, (34-1).bit_length(), len("abcdééé😀".encode())+2, ceil(19/8)*100, max(7-3,6-1)+max(3,1))
runs = table(12,8)
bins = [[int(x) for x in row[1].split()] for row in table(12,14)]
check(12, (31-40)/6, median([2,3,6,9,12,18,20,25,30][3:6]), sum(int(n)-2 for _,n in runs),
      16*8+1000*4/8, sum((x-mean(group))**2 for group in bins for x in group))
pairs = table(13,14)
check(13, 12*5*8, 450*100/(20*10*30), 800+60+10*2, 4*5*6,
      len(pairs)+sum(len(set(axis)) for axis in zip(*pairs))+1)
check(14, 4-1, len({r[-1] for r in table(14,5)}), 4*3, sum([12,18,40,50,60]), comb(5,2))
units = table(15,11)
check(15, 4*30+3*20, 70+50-15, 120/4-(20/4)**2,
      100*sum(int(p) for _,r,p in units)/sum(int(r) for _,r,p in units),
      (3*(4+2**2)+9*(4+6**2))/12-((3*2+9*6)/12)**2)
print("DBMS: 225 records, 75 numerical keys and 14 executable SQL examples passed.")
