"""Mock paper structure and numerical regression checks for papers 02 through 05."""
from collections import Counter
from itertools import product
import json
from math import ceil, comb, isclose, prod
from pathlib import Path
from statistics import mean, median
import sympy as s

src = Path(__file__).resolve().parents[1]/'src'
papers = [json.loads(p.read_text()) for p in sorted(src.glob('mock??.json'))]
assert Counter(p['difficulty'] for p in papers)=={'Easy':1, 'Medium':2, 'Hard':2}
ids=set()
for i,p in enumerate(papers,1):
    qs=p['questions']
    assert p['id']==f'mock{i:02}' and p['minutes']==180 and len(qs)==65
    assert sum(q['marks'] for q in qs)==100
    assert sum(q['marks'] for q in qs[:10])==15
    assert all((j<10)==q['topicCode'].startswith('G') for j,q in enumerate(qs))
    assert set(q['topicCode'][0] for q in qs)==set('GPLCDBMA')
    assert all(a['topicCode'][0]!=b['topicCode'][0] for a,b in zip(qs[10:],qs[11:]))
    for q in qs:
        assert q['id'].startswith(f'Mock{i:02}-Q') and q['id'] not in ids
        ids.add(q['id'])

x,y=s.symbols('x y')
def activations(k):
    return 1 if k<2 else 1+activations(k-1)+activations(k//2)

def joined():
    for a,b in product(range(1,11),repeat=2):
        if a+b>=12: continue
        for c,d in product(range(1,14),repeat=2):
            if c+d<15:
                yield a*c+b*d+(12-a-b)*(15-c-d)

values=[
 dict(P2=.45+.35-.15,C1=(2*(-1)-3)**2,A2=13+7,P8=median([9,1,8,4,3,6,7]),
      C4=s.diff(x**3+2*x,x).subs(x,-2),C2=s.limit((x*x-16)/(x-4),x,4),P6=20*.1-3,
      D8=(18+3)%10,M11=1-.75**2-.25**2,B3=len({1,2,3,4}|{2,4,6}),L13=8-4,
      P4=mean(i%3==0 for i in range(3,7)),B9=ceil(81/((2048-48)//125)),M3=11-(4+1.5*6),
      L9=prod(s.solve([2*x+y-11,x-y-1],(x,y)).values()),P16=(14-11)/(20-8),D2=prod(range(2,8,2)),
      M18=900/(9+4+2),B12=(25-15)/(55-15),L5=mean([5,1]),A8=28/80,D16=min(3+6,5+2,8)),
 dict(B2=2**3-1,L1=4-s.Matrix([[1,1,-1,0],[0,0,1,-1]]).rank(),M3=7+2*3,D3=(27).bit_count(),
      A4=sum((p or q) and not r for p,q,r in product([False,True],repeat=3)),C2=s.limit(s.sin(5*x)/s.tan(2*x),x,0),
      L11=8-2+1,C3=s.limit((x*x+x-6)/(x-2),x,2),C5=s.exp(2*x).series(x,0,3).coeff(x,2),
      D13=next(k for k in range(20) if sum(range(k))==66),B7=len(['AC','BC']),M12=2*4+6/2+3,
      B13=(4+1)*(6+1)*(3+1),P13=1/s.integrate(x*(1-x),(x,0,1)),L9=2*3,P12=3/(3+5),M8=3/(3+1),
      D14=19-12+1,B15=(30*80+70*50)/100,M18=100*max(s.Matrix([[4,2],[2,4]]).eigenvals())/8,
      C7=max(i*(12-i)**2 for i in range(13)),P7=mean([mean(range(1,5)),mean(range(1,7))])),
 dict(C4=s.diff(s.log(1+s.exp(2*x)),x).subs(x,0),A8=(2+4)/sum(range(1,5)),M11=.4*60/80,
      P10=mean(i*i for i in range(2,10)),M14=3*4,B12=(18-30)/20,A5=2**3-2,M8=3/10,
      A7=.4*.8*.5+.6*.2*.5,L14=(s.Matrix([[2,1],[6,7]]).inv()*s.Matrix([6,26]))[0],
      C7=max(i*(36-3*i)/2 for i in range(13)),P15=mean([.4,1]),M9=s.solve(1-x*x/4+(x-2)**2/4,x)[0],
      P14=.8-.2,D3=sum(2**i for i in range(4)),B10=max(i for i in range(100) if 6*i+12*(i-1)<=510),
      M17=(4-3)**2+(2-3)**2,B5=sum(max(1,[1,1,3,4].count(i)) for i in [1,2,3]),
      D2=sum((i+j)%2==0 for i in range(1,6) for j in range(i)),C2=s.limit((1-s.cos(3*x))/x**2,x,0),
      L11=sum(i*i-2*i for i in [-2,1,3]),P21=1-.9772),
 dict(M6=-3*(.5-1),B7=2*2,L12=(2*s.eye(3)+s.Matrix([1,2,-1])*s.Matrix([[3,0,1]])).det(),
      A5=(2**2-1)**3,A4=sum((not p or q) and (not r or q) and (not q or z) for p,q,r,z in product([False,True],repeat=4)),
      P13=6*s.integrate(x*(x+y),(x,0,1),(y,0,1)),C6=len(s.solve(x**2*(x-2)**2-s.Rational(1,4),x)),
      D2=sum([5,7,10,14]),C4=3*s.diff((2*(1-x)**2-x**2)/3,x).subs(x,0),B10=2*5*5*4,
      M10=2*(1.5-1)**2,L9=2*2+1,B3=max(joined()),M5=8*3/6+4*9/12,
      B9=sum((i*140)//500!=(i*140+139)//500 for i in range(90)),D3=activations(8),
      C7=min(i*i+16/i for i in range(1,20)),P7=5*.25+8*.25,L5=-2*2,B15=(24+31-43)*.75,
      A8=comb(4,2)/(2**4-1),L4=(s.Matrix([[1,0,1,3],[0,1,0,2],[0,0,1,0],[0,0,0,1]])**12)[0,3])
]
for paper,expected in zip(papers[1:],values,strict=True):
    numeric=[q for q in paper['questions'] if q['format']=='NAT']
    assert len(numeric)==len(expected)==22
    for q in numeric:
        assert isclose(float(q['answer']),float(expected.pop(q['topicCode']))), q['id']
print('All five paper layouts and 88 new numerical answers passed.')
