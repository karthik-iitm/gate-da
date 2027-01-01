"""Use disposable browser storage only. No user profiles or live writes."""
from support import *
key='gate-da.practice.v1'
with sync_playwright() as p:
    b=browser(p)
    ctx=b.new_context(viewport={'width':360,'height':800})
    errors=[]
    def tab(route):
        t=ctx.new_page()
        t.on('pageerror',lambda e:errors.append(str(e)))
        t.set_default_timeout(7500)
        t.goto(url+'#'+route,wait_until='networkidle')
        return t
    a=tab('Tests')
    other=tab('Tests')
    def state():
        return a.evaluate('key=>JSON.parse(localStorage.getItem(key))',key)
    a.get_by_text('Start exam',exact=True).click()
    a.locator('.choice').first.click()
    a.wait_for_timeout(250)
    other.locator('.modeToggle').click()
    # The second tab must see the exam, including the answer just selected.
    assert other.get_by_text('Resume exam',exact=True).count(), 'Stale second tab'
    other.get_by_text('Resume exam',exact=True).click()
    assert other.locator('.choice.selected').count()==1
    assert not other.locator('.hint').count()
    other.on('dialog',lambda d:d.accept())
    other.get_by_text('Submit exam',exact=True).first.click()
    other.locator('.mockTotal').wait_for()
    a.wait_for_timeout(300)
    assert not a.locator('.choice').count()
    assert len(state()['mockHistory'])==1 and not state()['mockExam']
    other.close()
    a.evaluate("location.hash='Home'")
    a.get_by_text('Clear all site data',exact=True).click()
    a.keyboard.press('Escape')
    assert len(state()['mockHistory'])==1
    a.get_by_text('Clear all site data',exact=True).click()
    a.locator('dialog button').last.click()
    a.wait_for_load_state('networkidle')
    assert state() is None
    # Revised distractors invalidate the displayed selection only, once.
    old={'attempts':1,'first':True,'correct':True,'value':'BCD','saved':True}
    a.evaluate("([k,s])=>localStorage[k]=JSON.stringify(s)",[key,
        {'currentId':'P1-06','P1-06':old,'P1-01':dict(old,value='A')}])
    a.goto(url+'#Solve')
    a.reload(wait_until='networkidle')
    assert a.locator('.choice[aria-pressed="true"]').count()==0
    for i in (1,2):
        a.locator('.choice').nth(i).click()
    a.get_by_text('Check answer',exact=True).click()
    entry=state()['P1-06']
    assert entry['correct'] and entry['attempts']==2 and entry['first'] and entry['saved']
    assert state()['P1-01']==dict(old,value='A')
    a.reload(wait_until='networkidle')
    assert a.locator('.choice[aria-pressed="true"]').count()==2
    a.evaluate("k=>localStorage[k]='{broken'",key)
    a.reload(wait_until='networkidle')
    assert a.get_by_role('alert').is_visible()
    a.evaluate("location.hash='Solve'")
    a.get_by_label('Save question',exact=True).click()
    assert a.evaluate('k=>localStorage[k]',key)=='{broken'
    a.evaluate("k=>localStorage[k]=JSON.stringify({group:'broken',log:[null],mockHistory:[{}],mockExam:{},checks:{}})",key)
    a.reload(wait_until='networkidle')
    a.locator('.prompt').wait_for()
    a.evaluate("location.hash='%ZZ'")
    a.wait_for_timeout(200)
    assert a.locator('.welcome').count()
    a.evaluate('k=>localStorage.removeItem(k)',key)
    a.reload(wait_until='networkidle')
    a.evaluate("() => { Storage.prototype.setItem=()=>{throw new DOMException('full','QuotaExceededError')} }")
    a.evaluate("location.hash='Solve'")
    a.get_by_label('Save question',exact=True).click()
    assert a.get_by_role('alert').is_visible()
    assert not errors,errors
    print('Two-tab exam, single submission, reset, corruption, malformed route and storage quota passed.')
