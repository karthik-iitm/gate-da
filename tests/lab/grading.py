"""Probe all subsets for MSQs and every MCQ option, plus invalid NATs."""
from support import *
from itertools import combinations
from math import isclose
with sync_playwright() as p:
    b=browser(p)
    t=fixture(b)
    papers=t.evaluate('lab.papers')
    cases=[]
    for paper in papers:
        for q in paper['questions']:
            choices=['']
            if q['format']=='NAT':
                choices.extend([q['answer'],'-999999','--2','2e2','1/2','Infinity','9'*400,'   ','NaN'])
            else:
                for n in range(1,5 if q['format']=='MSQ' else 2):
                    choices.extend(''.join(a) for a in combinations('ABCD',n))
            for value in choices:
                attempted=bool(value) and (q['format']!='NAT' or value in [q['answer'],'-999999'])
                marks=q['marks'] if value==q['answer'] else -q['marks']/3 if attempted and q['format']=='MCQ' else 0
                cases.append([paper['id'],q['id'],value,marks,int(attempted)])
    results=t.evaluate('''cases=>cases.map(([paperId,id,value])=>{
      const s=lab.scoreExam({paperId,end:Date.now()+1000,[id]:{value}});
      return [s.score,s.answered,Object.values(s.breakdown).reduce((v,r)=>v+r.thirds,0)]
    })''',cases)
    for case,(score,answered,thirds) in zip(cases,results,strict=True):
        assert isclose(score,case[3]) and answered==case[4] and thirds==round(3*score),case
    print(len(cases),'grading cases passed')
    report('grading',{'cases':len(cases)})
