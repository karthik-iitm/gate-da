from support import *
widths=[320,360,430,768,1280,1920]
with sync_playwright() as p:
    b=browser(p)
    t=fixture(b)
    errors=[]
    t.on('pageerror',lambda e:errors.append(str(e)))
    size=t.evaluate('lab.size')
    subset=os.getenv("LAB_IDS","").split()
    if subset: assert size==len(subset)
    issues=[]
    count=0
    batch=45
    for n in range(0,size,batch):
        loaded=t.evaluate('''async ([n,batch])=>{
          lab.render(n,batch);
          document.body.offsetHeight;
          await Promise.all([...document.querySelectorAll('.prompt img')].map(img=>img.decode()));
          await document.fonts.ready;
          return document.querySelectorAll('[data-id]').length;
        }''',[n,batch])
        assert loaded==min(batch,size-n)
        for width in widths:
            t.set_viewport_size(dict(width=width,height=900))
            for mode in ('light','dark'):
                bad=t.evaluate('''async mode=>{
                  document.documentElement.dataset.mode=mode;
                  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                  const issues=[];
                  for(const card of document.querySelectorAll('[data-id]')){
                    const check=(e,kind)=> {
                      if(e.scrollWidth>e.clientWidth+2 && e.clientWidth)
                        issues.push([card.dataset.id,kind,e.className,e.scrollWidth-e.clientWidth]);
                    };
                    for(const e of card.querySelectorAll('.prompt,.choice,.solutionStep,.hintStep,footer,article,.layout>section,.badges,.layout,.hint')) check(e,'overflow');
                    for(const e of card.querySelectorAll('.wideMath,.listingBody code')) check(e,'scroll');
                    if(card.querySelector('.katex-error')||!card.querySelector('article')) issues.push([card.dataset.id,'render']);
                  }
                  return issues;
                }''',mode)
                issues.extend([[width,mode,*issue] for issue in bad])
                count+=loaded
        print(n+loaded,count,len(issues),issues[:1],flush=True)
    report('subset' if subset else 'layout',dict(ids=subset,combinations=count,issues=issues,errors=errors))
    assert count==size*12 and not errors and all(x[3]=='scroll' for x in issues)
