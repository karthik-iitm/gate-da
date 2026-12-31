"""Check coverage and independently recompute numerical answers with SymPy."""
import json
from pathlib import Path
import sympy as s

bank = {}
for topic in range(1, 8):
    path = Path(__file__).resolve().parents[1] / 'src/originals' / f'C{topic}.json'
    rows = json.loads(path.read_text())
    for level in range(1, 6):
        formats = sorted('NAT' if not q['options'] else
                         q.get('format') or ('MCQ' if len(q['answer']) == 1 else 'MSQ')
                         for q in rows if q['level'] == level)
        first = 'MSQ' if (topic, level) == (3, 5) else 'MCQ'
        assert formats == [first, 'MSQ', 'NAT']
    bank.update({q['id']: q for q in rows})
assert len({q['prompt'] for q in bank.values()}) == 105

x, a, b = s.symbols('x a b', real=True)
def derivative(f, at=0, order=1):
    return s.diff(f, x, order).subs(x, at)

def coefficient(f, n):
    return derivative(f, 0, n) / s.factorial(n)

junction = s.solve([a+b-1, 3*a+b-7], [a,b])
poly = x**3 - 6*x**2 + 9*x + 1
inverse = x - x**3 + a*x**5
checks = [
    [3*(-2)**2+4+1, (2*3+1)**2-(2*3**2+1),
     sum(10>i*i and i<4 for i in range(-10,11)),
     s.solve([2*a+b-15, a+2*b+12], [a,b])[a],
     sum(i*i for i in s.solve(s.Abs(s.Abs(x*x-5)-2)-1, x))],
    [s.limit(x**3-3*x+4,x,2), s.limit((5*x*x+x)/(2*x*x-7),x,s.oo),
     s.limit(s.sqrt(4*x*x+6*x)-2*x,x,s.oo),
     s.limit((s.exp(2*x)-1-2*x)/x**2,x,0), max(s.solve(x*x-x-6,x))],
    [2*1+3, s.solve(2*a-1-5,a)[0],
     sum(i*(i-1)!=i*i for i in range(-2,3)),
     junction[a]*junction[b], len(range(2,11))],
    [derivative(x**3-4*x,2), derivative(x*s.exp(x)), 4-2*derivative(x*x,2),
     derivative(x*x*s.exp(x),0,5), -8*derivative(x+s.exp(x),0,2)/derivative(x+s.exp(x))**3],
    [coefficient(3*s.exp(x)+2*s.cos(x),0), 2+derivative(s.sqrt(x),4)/5,
     s.limit(6*(x-s.sin(x))/x**3,x,0), derivative(s.exp(x)*s.cos(x),0,4),
     s.solve(coefficient(inverse+inverse**3,5),a)[0]],
    [s.solve(s.diff(x*x-6*x+8,x),x)[0], min(s.solve(3*x*x-12,x)),
     sum(m%2 for m in s.roots((x-1)**2*(x+2)).values()),
     poly.subs(x,1)-poly.subs(x,3), 2*sum(1 for r in s.solve(4*x*x+x-2,x) if abs(r)<1)],
    [7-2*(-1), s.maximum(x*(14-x),x,s.Interval(0,14)),
     s.minimum(x+(x-5)**2,x,s.Interval(0,s.oo)),
     (s.solve(x-1-2*(7-x),x)[0]-1)**2,
     max(s.solve(-8+6*x*x+2*x**3,x))**2],
]
for i, expected in enumerate(checks, 1):
    numeric = [q for q in bank.values() if q['id'].startswith(f'C{i}-') and not q['options']]
    for q, value in zip(numeric, expected, strict=True):
        assert s.simplify(s.Rational(q['answer'])-value) == 0, q['id']

for qid, expr in [('C2-08', s.limit((1-s.cos(3*x))/x**2,x,0)),
                  ('C2-14', s.limit(x*((1+1/x)**x/s.E-1),x,s.oo)),
                  ('C5-05', coefficient(s.log(1+3*x),2)),
                  ('C5-07', coefficient(s.exp(2*x**2),6)),
                  ('C5-14', coefficient(s.log(s.cos(x)),4))]:
    row = bank[qid]
    assert row['options']['ABCD'.index(row['answer'])] == f'${expr}$', qid
print('105 questions, 35 numerical answers and 5 additional symbolic checks passed')
