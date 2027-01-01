from support import *

with sync_playwright() as p:
    b=browser(p)
    t=b.new_page()
    t.add_init_script("""window.metrics={cls:0};
      new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)metrics.cls+=e.value}).observe({type:'layout-shift',buffered:true});
      new PerformanceObserver(l=>metrics.lcp=l.getEntries().at(-1).startTime).observe({type:'largest-contentful-paint',buffered:true})""")
    t.goto(url,wait_until='networkidle')
    t.add_script_tag(path='node_modules/axe-core/axe.min.js')
    stats=t.evaluate("({...metrics,bytes:performance.getEntriesByType('resource').reduce((a,b)=>a+b.encodedBodySize,0)})")
    issues=[]
    routes=['Home','Dashboard','Practice','Practice-mixed','PYQs','Tests','Solve','Revision','Analytics','Bookmarks','Syllabus']
    for mode,width in [('light',1280),('dark',320)]:
        t.set_viewport_size(dict(width=width,height=800))
        t.evaluate('m=>document.documentElement.dataset.mode=m',mode)
        for route in routes:
            t.evaluate('r=>location.hash=r',route)
            t.wait_for_function("() => document.querySelector('main h1')?.innerText.length > 0")
            t.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            result=t.evaluate('''async()=>{
              const r=await axe.run({runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]}});
              return {overflow:document.body.scrollWidth-innerWidth,violations:r.violations.map(x=>[x.id,x.impact,x.nodes.length,x.nodes[0].target,x.nodes[0].failureSummary])}
            }''')
            if result['overflow'] or result['violations']:
                issues.append([mode,route,result])
                print(issues[-1],flush=True)
    print(stats)
    report('access',dict(screens=len(routes)*2,metrics=stats,issues=issues))
    assert not issues
