"""Create a short private report, with the cases for manual follow-up."""
import json
from pathlib import Path
from collections import defaultdict

def write_summary(full=False,subset=False):
    out=Path('.quality')
    def read(name):
        f=out/(name+'.json')
        return json.loads(f.read_text()) if f.exists() else {}
    checks=read('results')
    text=['# GATE DA Quality Lab','',
          f"{sum(v['passed'] for v in checks.values())} of {len(checks)} automated checks passed.",'']
    for name,x in checks.items():
        if x.get('retest'): text.append(f"- {name} passed on retest. {x['retest']}")
        if not x['passed']: text.append(f'- Check failed in `{name}`. See results.json for the output.')
    d=read('duplicates')
    if d:
        text+=['','## Question bank','',f"Scanned {d['records']:,} questions. Found {len(d['exact'])} identical stem groups, {len(d['templates'])} numerical template groups and {len(d['repeatedHints'])} repeated first hints.",
               '',f"The following {len(d['similar'])} pairs have similar wording. The percentage measures overlap between groups of three consecutive tokens. It does not establish conceptual duplication.",'']
        text.extend(f'- {a} and {b} ({score:.1%})' for score,a,b in d['similar'])
    g=read('grading')
    if g: text+=['','## Mock exams','',f"Checked {g['cases']:,} single-response scoring cases covering MCQs, MSQs, numerical entries and skips. These cases check scoring against the stored keys."]
    a=read('access')
    if a:
        m=a['metrics']
        text+=['','## Accessibility and local performance','',f"Automated checks flagged {len(a['issues'])} of {a['screens']} screens. The scan covers selected axe-core WCAG A and AA rules. Manual keyboard and screen-reader checks remain useful.",
               '',f"Local Chromium home page sample — largest contentful paint {m.get('lcp','unavailable')} ms, cumulative layout shift {m['cls']:.3f}."]
    p=read('performance')
    if p:
        text+=['',f"With {p['entries']:,} saved question records, {p['samples']} palette jumps took a median of {p['medianMs']:.0f} ms and a maximum of {p['maxMs']:.0f} ms through two animation frames. These timings are machine-dependent."]
    l=read('layout') if full else None
    if l:
        s=read('subset') if subset else {}
        issues=[x for x in l['issues'] if x[2] not in s.get('ids',[])]+s.get('issues',[])
        spans=defaultdict(dict)
        for w,theme,key,kind,*info in issues:
            if kind=='scroll':spans[key][w]=max(spans[key].get(w,0),info[-1])
        text+=['','## Browser layout','',f"Checked {l['combinations']:,} combinations of question, viewport width and theme. Found {sum(x[3]!='scroll' for x in issues)} content overflow or rendering flags and {len(l['errors'])} browser errors."]
        if s:text+=['',f"Rechecked {len(s['ids'])} edited questions in {s['combinations']} combinations. The list below uses the latest results."]
        text+=['',f"{len(spans)} questions have a formula or code block with local horizontal scrolling. Each cell shows the largest scroll distance in pixels across the two themes. A dash means no scrolling was detected.",'']
        widths=sorted({w for r in spans.values() for w in r})
        if widths:
            text+=['| Question | '+' | '.join(f'{w} px' for w in widths)+' |','|---|'+'---:|'*len(widths)]
            for key,r in sorted(spans.items(),key=lambda x:-max(x[1].values())):
                text.append('| '+key+' | '+' | '.join(str(r.get(w,'—')) for w in widths)+' |')
    (out/'GATE-DA-Quality-Report.md').write_text('\n'.join(text)+'\n')
