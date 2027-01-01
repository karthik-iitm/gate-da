"""Check numerical responses against independent calculations for Mock 01 and 2024–26."""
import json
import sqlite3
from itertools import permutations, product
from math import ceil, log2, comb
from pathlib import Path
import sympy as s

src = Path(__file__).resolve().parents[1] / 'src'
paper = json.loads((src/'mock01.json').read_text())['questions']
mock = {int(q['id'].split('Q')[1]): q for q in paper}
pyq = json.loads((src/'pyq.json').read_text())
assert len(mock)==len(paper)==65 and sum(q['marks'] for q in paper)==100
assert all((i<10)==q['topicCode'].startswith('G') for i,q in enumerate(paper))
assert all(a['topicCode'][0]!=b['topicCode'][0] for a,b in zip(paper[10:],paper[11:]))
assert [sum(q['marks'] for q in group) for group in (paper[:10],paper[10:35],paper[35:])] == [15,25,60]

x,y,t=s.symbols('x y t',positive=True)
r=s.Rational
M=s.Matrix
db=sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE R(k); INSERT INTO R VALUES (1),(1),(2),(NULL);
CREATE TABLE S(k); INSERT INTO S VALUES (1),(1),(1),(3),(NULL);
CREATE TABLE Account(AccNo,Balance);
INSERT INTO Account VALUES (1,5000),(2,5000),(3,10000),(4,15000),(5,18000);
CREATE TABLE Employee(EmpID,TeamID);
INSERT INTO Employee VALUES(1,8),(2,8),(3,8),(4,7),(5,7),(6,9);
''')
assert db.execute('SELECT COUNT(DISTINCT k) FROM R').fetchone()==(2,)
valid=[]
for letter,query in zip('ABCD',pyq['2026-Q51'][1]):
    try:
        if sorted(db.execute(query.strip("`")))==[(1,3),(2,3),(3,3),(4,2),(5,2),(6,1)]:
            valid.append(letter)
    except sqlite3.OperationalError:
        assert letter=='D'
assert ''.join(valid)==pyq['2026-Q51'][2]

def calls(n,base):
    return 1 if n<=base else 1+calls(n-1,base)+calls(n-2,base)

def probe(keys):
    used=set()
    for v in keys:
        i=v%7
        while i in used:
            i=(i+1)%7
        used.add(i)
    return i

def alphabeta(groups):
    best=-s.oo
    seen=0
    for leaves in groups:
        lower=s.oo
        for v in leaves:
            seen+=1
            lower=min(lower,v)
            if lower<=best:
                break
        best=max(best,lower)
    return seen

def index_blocks(n):
    n=ceil(n/256)
    return n if n==1 else n+index_blocks(n)

u,v=M([1,2,-1]),M([3,0,1])
joint=6*x
cond_mean=(s.integrate(x*joint,(x,0,y))/s.integrate(joint,(x,0,y))).subs(y,r(3,5))
def ridge(a,b):
    return s.solve(a/(a+t)+b/(b+t)-1,t)[0]
def decimals(z,n=3):
    return round(float(z),n)
def merge(n):
    return 0 if n==1 else n-1+2*merge(n//2)

values={
    11:s.solve(r(2,5)*(1-x)+r(3,5)*x-r(1,2),x)[0],
    15:9-5,
    18:s.limit((s.exp(3*x)-1-3*x)/x**2,x,0),
    21:probe([12,19,26,33]),26:24-13,28:1-r(1,4)**2-r(3,4)**2,
    31:50-min(50,9-1),34:max(map(min,[(4,9),(6,3),(5,7)])),
    36:decimals((.6/16)/(.6/8+.4)),37:cond_mean,
    41:(2*s.eye(3)+u*v.T).det(),
    44:(s.diag(8,4,1)-s.diag(5,4,0)).norm()**2,
    45:s.diff(s.exp(x+x*x),x,4).subs(x,0),
    47:calls(7,1),49:merge(32),
    52:len(list(db.execute(mock[52]['prompt'].split(chr(96))[1]))),
    54:index_blocks(ceil(120000/(4096//100))),
    56:ridge(4,36),57:decimals(3*3*2/(4+3*3*2)),
    58:s.diff((x*(2*x-1)+3-x-1)**2/2,x).subs(x,2),
    62:alphabeta([(3,8,4),(2,9,7),(5,4,6)]),63:decimals(.3/(1-.7*.6))}
assert values.keys()=={k for k,q in mock.items() if q['format']=='NAT'}
for n,z in values.items():
    assert s.Rational(str(z))==r(mock[n]['answer']),(n,z)

def choice(n,z):
    q=mock[n]
    assert q['options']['ABCD'.index(q['answer'])].strip('$')==str(z),(n,z)

choice(3,100*(125-95)//125)
choice(5,(18*12-72+27)/12)
choice(6,sum('AA' not in ''.join(w) for w in set(permutations('BANANA'))))
choice(7,(20**2-16**2)//2)
choice(8,decimals(100*(1.2*.97/.95-1),2))
choice(9,sum(p.index('P')<p.index('Q')==p.index('R')-1 and p.index('T')<p.index('S') for p in permutations('PQRST')))
choice(10,max(s.solve(1/t+1/(t-5)-r(1,6),t)))
choice(12,s.solve(t**2/2-t**3/6,t)[0])
choice(14,s.solve(1/s.sqrt(t)-r(1,3),t)[0])
choice(22,2*31+1-31)
choice(30,2/5)
choice(35,(100).bit_length())
choice(38,sum(sum(w)==3 and not any(a*b for a,b in zip(w,w[1:])) for w in product(range(2),repeat=6))/comb(6,3))
choice(43,max(a-b for a,b in permutations([-2,1,4],2)))
choice(59,(3*4+6*1)//9+2)
choice(65,50*100//2)

def entropy(p):
    return -p*log2(p)-(1-p)*log2(1-p)
A=M([[1,2,3],[3,1,3],[4,3,6]])
a=[5,3,4,1,2]
b=[(2,1),(1,1),(1,2),(2,3),(3,3),(3,2)]
assert s.integrate(2*x*y,(y,0,x),(x,0,2))==4 and pyq['2024-Q59'][2]=='MTA'
def nearest():
    ds=sorted(((i-2)**2+(j-1)**2,k>=3) for k,(i,j) in enumerate(b) if k)
    return next(k for k in [1,3,5] if sum(label for d,label in ds[:k])>k/2)
def f(n):
    if n==0:return 10
    return 2*f(n//2) if n%2 else 10+f(n-1)
def shared():
    return sum(sum(w[:5])==3 and sum(w[4:])==3 for w in product([0,1],repeat=9))/512

def deque_answer():
    q=[10,32]
    q.pop(0)
    q.extend([28,17])
    q.pop(0)
    return q.pop()
def dfs():
    seen=set()
    def visit(i):
        if i in seen or i>100:return
        seen.add(i)
        if i==50:return
        visit(i+2)
        if 50 not in seen:visit(i+1)
    visit(0)
    return 101-len(seen)
past={
    2024:{30:sum(i>j for i,j in zip(range(60,100,10),range(70,110,10))),
          31:sum(points>200 for points in (219,250,215)),32:deque_answer(),
          33:s.diff(1/(1+s.exp(-x)),x).subs(x,s.log(r(2,3))).simplify(),
          34:(50*40+142)/51,35:(A**2+12*A).det(),
          56:s.integrate(r(1,4),(y,2,x),(x,2,3)),57:s.solve(5/t-1/t**2,t)[0],
          58:.4*.3/(.4*.3+.6*.6),60:s.limit(s.log((1+x*x)*s.cos(x))/x**2,x,0),
          61:sum(i*i for i in range(1,6)),62:entropy(.4)-(entropy(.6)+entropy(.2))/2,
          63:nearest(),64:.5*.5*1*.5,65:.25-.25*.75},
    2025:{31:(1/9)/(1/6+1/9+1/6),32:s.limit(s.sqrt(x*x+x)-x,x,s.oo),
          33:sum(k>65 for k in [90,50,40,25,80,70,65]),
          34:s.solve(s.diff((-x-1)**2+(2*x+5)**2+(3*x-5)**2,x),x)[0],
          35:(2/3*.25)/(1/3*.75+2/3*.25),59:0,60:100**(2-1),61:100*10/15,
          62:sum(len(set(row))==4 for row in ['a','abcd','c','c','db']),
          63:f(15),64:8+sum(range(1,8,2)),65:dfs()},
    2026:{29:10-.1*s.diff(10*x,x),30:1+[min(g) for g in [(8,6,-1),(1,5,7),(-4,-3,-12)]].index(1),
          31:ceil(log2(1001)),32:(4096+11)//21,
          33:sum(all(p[p[j]]==j for j in range(4)) for p in permutations(range(4))),
          34:.35**2/.35,35:s.summation(2**(-x),(x,0,s.oo))*s.summation(3**(-y),(y,1,s.oo)),
          55:abs(-3+4*2-3)+.2*(9+16),56:30*4+4*3+3,57:.24/(.24+.07),
          58:sum(m>n for j,m in enumerate(a) for n in a[j+1:]),
          59:len({p for p,z in [(1,10),(1,15),(2,20),(3,1)] if z>1}),
          60:len(list(db.execute(pyq['2026-Q60'][0].split(chr(96))[1]))),
          61:2+1+1,62:99*2000/(2*100*99),
          63:s.integrate(x*x**2/2,(x,-1,1)),64:shared(),65:max((s.eye(3)-s.ones(3)/3).eigenvals())}}
for year,checks in past.items():
    for number,value in checks.items():
        key=pyq[f'{year}-Q{number}'][2].split(' to ')
        assert float(key[0])-1e-10<=float(value)<=float(key[-1])+1e-10,(year,number,value)
assert sum(map(len,past.values()))==45
print('22 mock NATs, 16 mock MCQs and 45 scored PYQ numerical results checked, plus MTA and SQL options')
