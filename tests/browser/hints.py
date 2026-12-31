from playwright.sync_api import sync_playwright
import json
import os
import shutil
from pathlib import Path

hints=json.loads((Path(__file__).resolve().parents[2]/'src/hints.json').read_text())
url=os.getenv("SITE_URL","http://127.0.0.1:3000/").rstrip("/")+"/"
errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'))
 t=b.new_page(viewport={'width':375,'height':820})
 t.set_default_timeout(30000)
 t.on('pageerror',lambda error: errors.append(error))
 t.on('dialog',lambda d:d.accept())
 t.goto(url+'#Home',wait_until='networkidle')
 key='gate-da.practice.v1'
 def go(name):
  t.evaluate('p=>location.hash=p',name)
  t.wait_for_timeout(350)
 def seed(i,group):
  t.evaluate('([k,i,g])=>localStorage[k]=JSON.stringify({currentId:i,group:g})',[key,i,group])
  go('Solve')
  t.reload(wait_until='networkidle')
 def click(s):t.get_by_text(s,exact=True).last.click()
 def state():return t.evaluate('k=>JSON.parse(localStorage[k])',key)
 def inputnum(s):
  t.locator('form input').fill(s)
  click('Check answer')
 seed('P9-13',['P9-13','C1-01'])
 assert not t.locator('.hintStep').count()
 click('Show hint')
 assert t.locator('.hintStep').count()==1
 click('Show next hint')
 assert t.locator('.hintStep').count()==2
 click('Show next hint')
 assert t.locator('.hintStep').count()==3
 assert not t.get_by_text('Show next hint',exact=True).count()
 assert t.evaluate('document.body.scrollWidth')==375
 click('Hide hint')
 assert not t.locator('.hintStep').count()
 assert state()['P9-13']['hinted']
 seed('C1-01',['C1-01','C1-04','C1-08'])
 click('Show hint')
 assert t.locator('.hintText').inner_text()==hints['C1-01']
 click('Hide hint')
 t.reload(wait_until='networkidle')
 inputnum('17')
 assert state()['C1-01']['hinted'] and state()['C1-01']['solved']
 assert '—' in t.locator('aside').inner_text()
 click('Next question')
 inputnum('3')
 click('Retry')
 click('Show hint')
 inputnum('30')
 assert not state()['C1-04'].get('hinted')
 click('Next question')
 inputnum('7')
 assert '50%' in t.locator('aside').inner_text()
 for page in ['Dashboard','Analytics']:
  go(page)
  assert '50%' in t.locator('.stats').inner_text(),t.locator('.stats').inner_text()
 assert '3/15 attempted' in t.locator('main').inner_text()
 print('assisted correct + unassisted wrong then hinted retry + correct: 50%')
 seed('Mixed-033',['Mixed-033'])
 click('Show hint')
 click('Show next hint')
 click('Show next hint')
 assert t.locator('.hintStep').count()==3
 inputnum('3.5')
 assert t.locator('.solutionStep').count() >= 2
 assert t.locator('.solutionStep .katex').count() > 0
 assert t.evaluate('document.body.scrollWidth') == 375
 assert state()['Mixed-033']['solved'] and state()['Mixed-033']['hinted']
 seed('2025-Q44',['2025-Q44','2024-Q59'])
 click('Show hint')
 click('Show next hint')
 assert t.locator('.hintStep').count()==2
 assert t.locator('.diagram').evaluate('e=>e.naturalWidth>0')
 assert t.evaluate('document.body.scrollWidth')==375
 click('Skip')
 assert not t.locator('.hint').count()
 go('Tests')
 click('Start practice')
 click('Show hint')
 click('Show next hint')
 assert t.locator('.hintStep').count()==2
 t.locator('.choice').first.click()
 click('Check answer')
 t.locator('.mockBar button').click()
 click('Start exam')
 t.wait_for_selector('.mockBar')
 assert not t.locator('.hint').count()
 click('Submit exam')
 click('Review answers')
 t.locator(".solutionStep").first.wait_for()
 t.wait_for_selector('article')
 assert not t.locator('.hint').count()
 print('PYQ, MTA, mock practice, exam and exam review pass')
 assert not errors, errors
 b.close()
