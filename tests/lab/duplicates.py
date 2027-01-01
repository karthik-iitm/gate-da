"""Compare stems independently of topic, source and answer labels."""
from collections import defaultdict,Counter
from itertools import combinations
import re
from support import Path,report,json

questions=json.loads(next(Path('review').glob('*.json')).read_text())['questions']
exact=defaultdict(list)
templates=defaultdict(list)
postings=defaultdict(list)
sizes={}
pairs=[]
hints=defaultdict(list)
for q in questions:
    key=q['id']
    stem=' '.join(q['prompt'].split())
    exact[stem].append(key)
    if q['hint']: hints[q['hint']].append(key)
    tokens=re.findall(r'\\[a-zA-Z]+|\d+(?:\.\d+)?|[a-zA-Z]+|[^\s$]',stem)
    norm=tuple('#' if x[0].isdigit() else x for x in tokens)
    templates[norm].append(key)
    grams=set(zip(norm,norm[1:],norm[2:]))
    sizes[key]=len(grams)
    if len(grams)<8: continue
    seen=Counter()
    for gram in grams:
        seen.update(postings[gram])
        postings[gram].append(key)
    for prior,common in seen.items():
        score=2*common/(len(grams)+sizes[prior])
        if score>=.72 and score<1:
            pairs.append([round(score,3),prior,key])
def groups(table):
    return [g for g in table.values() if len(g)>1]
result=dict(records=len(questions),exact=groups(exact),templates=groups(templates),
            similar=sorted(pairs,reverse=True),repeatedHints=groups(hints))
report('duplicates',result)
print({k:len(v) if isinstance(v,list) else v for k,v in result.items()},pairs[:8])
assert not result['exact']
