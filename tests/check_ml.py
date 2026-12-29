"""Validate the ML format grid and independently calculate the numerical targets."""
import json
from pathlib import Path
from itertools import product

import numpy as np
from numpy.linalg import solve, lstsq, norm
from scipy.optimize import brentq, minimize_scalar

root = Path(__file__).resolve().parents[1]


def slope(x, y):
    return lstsq(np.column_stack([x, np.ones(len(x))]), y, rcond=None)[0][0]


def sse(x):
    return np.sum((x - np.mean(x))**2)


def split_cost(x):
    return min(sse(x[:i])+sse(x[i:]) for i in range(1, len(x)))


def derivative(fn, x):
    return (fn(x + 1e-6) - fn(x - 1e-6))/2e-6


def newton_step():
    x = np.array([1, 2, -1])
    y = np.array([1, 1, 0])
    return round((x @ (y-.5))/(.25*(x @ x)), 2)


def loo(x):
    return np.mean([(v-np.mean(np.delete(x, i)))**2 for i,v in enumerate(x)])


def gini(a, b):
    return 1 - ((a/(a+b))**2 + (b/(a+b))**2)


def regional(x):
    h, k = max(0, 2*x-1), max(0, 3-x)
    return max(0, 3*h-k)+2*k


divisive = np.array([0, 1, 5, 6, 12])
eigenvalues, U = np.linalg.eigh([[5,-3],[-3,5]])
d = np.array([3, 1])
refs = [
    [(7-11)**2, np.mean(np.abs([-3,0,2,-7])), np.var([2,2,2,8]),
     np.average([1,5,8],weights=[1,3,4]), np.var([2,10])],
    [100*(120-18)/120, 100*(80-12)/80, 2*36/(72+12+6),
     np.mean([(a>b)+.5*(a==b) for a,b in product([2,4],[1,4])]),
     100*brentq(lambda p: .9*p-2*.05*(1-p), 0, 1)],
    [4-1.5*6, 7-3*4, slope([0,1,2],[1,5,5]), solve([[1,1],[3,4]],[-1,1])[1],
     slope([-1,-1,1,1,2],[-1,-1,1,1,11])],
    [6+1, np.dot([1,2,-1,4],[3,1,5,2]), 40-(9-2), solve([[5,3],[3,5]],[14,10])[0],
     lstsq([[1,0,1],[0,1,1]],[4,5],rcond=None)[0][2]],
    [2*norm([3,-4])**2, minimize_scalar(lambda w:(w-9)**2+2*w*w).x,
     solve(np.eye(2)*6,[6,18]).sum(), solve([[3,1],[1,3]],[18,18])[0],
     brentq(lambda t:2/(2+t)+8/(8+t)-1,0,100)],
    [.8/.2, 12/3, derivative(lambda w:np.logaddexp(0,-4*w),np.log(1/3)/4),
     12/(12+8), newton_step()],
    [norm([3,4]), np.mean([3,7,14]), np.average([2,6,8],weights=[1,.5,.25]),
     (5+12)/2-(0+4)/2, .75*.25+.25*.75],
    [28/80, .6*.7, (4+1)/(90+10), 12/15, np.var([.9,.1])],
    [np.mean([2,10]), norm([3,2])**2, solve(np.diag([2,4]),[6,8]).sum(),
     brentq(lambda x: -(x-4)**2/4+x*x/4-3,0,10), 3*d@solve([[2,1],[1,2]],d)],
    [1/4,2/norm([3,4]),2/(5-1),1-np.dot([1,0],[2,2]),
     minimize_scalar(lambda w:w*w/2+.4*max(0,1-w)).x],
    [9/12,gini(2,8),gini(10,10)-(gini(8,2)+gini(2,8))/2,
     round(2-.75*np.log2(3),2),sse(np.array([2]*3+[10]*5))],
    [7-10,(-2)**2+3+5,np.var([3,9]),np.mean(9*(.75*np.eye(5)+.25)),
     minimize_scalar(lambda a:np.mean((a*np.array([1,7])-4)**2)).x],
    [150-150/5,7*4+1,9/60,5*(6*4+1),loo(np.array([-2,-2,0,2,2]))],
    [max(0,2*2-7),2*2-3*1+1,6*4+9,derivative(lambda w:w*max(0,3*w-1),2),derivative(regional,1)],
    [np.mean([2,4,12]),min((6-c)**2 for c in [1,9]),round(np.mean([0,2,3])+np.mean([9,11]),2),
     sse(np.array([0]*4+[5]*12)),split_cost(np.array([0,1,4,5]))],
    [12-5,min(abs(x-y) for x,y in product([1,6],[9,15])),
     np.mean([abs(x-y) for x,y in product([0,2,4],[7,9])]),
     np.average([3,11],weights=[2,6]),sse(divisive)-split_cost(divisive)],
    [100*(1-10/40),np.dot([.6,.8],[5,5]),norm([3,4])**2,
     max(k for k in range(51) if 250*k<10000),lstsq([[1,0],[0,1],[1,1]],[1,2,6],rcond=None)[0].sum()],
    [11-np.mean([2,5,11]),100*13/16,np.linalg.eigvalsh([[5,3],[3,5]])[-1],20*(1+.5),
     eigenvalues[-1]*U[0,-1]*U[1,-1]]
]
seen = set()
for topic, values in enumerate(refs, 1):
    rows = json.loads((root/f'src/originals/M{topic}.json').read_text())
    for level, expected in enumerate(values, 1):
        group = [q for q in rows if q['level']==level]
        assert sorted(min(2,len(q['answer'])) if q['options'] else 0 for q in group)==[0,1,2]
        nat, = [q for q in group if not q['options']]
        assert np.isclose(float(nat['answer']),expected,rtol=1e-7), (nat['id'],expected)
        seen.update(q['prompt'] for q in group)
assert len(seen)==270
print('270 distinct prompts, 90 format groups and 90 numerical keys passed')
