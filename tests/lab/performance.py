"""Measure local navigation with a full history, thousands of saved questions and a full palette."""
from support import *
from statistics import median
bank=json.loads(next(Path('review').glob('*.json')).read_text())['questions']
ids=[q['id'] for q in bank if not q['source'].startswith('Mock')]
with sync_playwright() as p:
    b=browser(p)
    t=b.new_page(viewport={'width':360,'height':800})
    errors=[]
    t.on('pageerror',lambda e:errors.append(str(e)))
    t.goto(url,wait_until='networkidle')
    t.evaluate("""ids=>{
      const d={currentId:ids[0],group:ids,log:[]};
      for (const id of ids) {
        d[id]={saved:true,attempts:1,solved:true,first:true};
        d.log.push({id,ok:true,day:'2026-01-01'});
      }
      localStorage['gate-da.practice.v1']=JSON.stringify(d);
      location.hash='Solve';
    }""",ids)
    t.reload(wait_until='networkidle')
    t.locator('.prompt').wait_for()
    timings=t.evaluate("""async()=>{
      const buttons=document.querySelectorAll('.palette button');
      const times=[];
      for(let i=1;i<=20;i++){
        const target=buttons[Math.floor(i*(buttons.length-1)/20)];
        const start=performance.now();
        target.click();
        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
        if(!target.classList.contains('current')) throw Error('Navigation failed');
        times.push(performance.now()-start);
      }
      return times;
    }""")
    assert t.evaluate("JSON.parse(localStorage['gate-da.practice.v1']).log.length")==len(ids)
    result=dict(entries=len(ids),samples=len(timings),medianMs=median(timings),maxMs=max(timings))
    report('performance',result)
    print(result)
    assert not errors,errors
