"""Check the reviewed MSQs, persisted attempts and timed exam cues."""
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
bank = json.loads((root / 'review/GATE-DA-Complete-Question-Bank-Gemini-Review.json').read_text())
questions = {q['id']: q['answer'] for q in bank['questions']
             if q['source']=='Original' and q['format']=='MSQ' and len(q['answer'])==1}
assert questions
url = os.getenv("SITE_URL", "http://127.0.0.1:3000/").rstrip("/") + "/"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'))
    page = b.new_page(viewport={'width':375,'height':820})
    page.set_default_timeout(15000)
    page.goto(url+'#Home', wait_until='networkidle')
    page.evaluate("""ids => {
      localStorage['gate-da.practice.v1'] = JSON.stringify({currentId:ids[0],group:ids});
      location.hash='Solve'
    }""",list(questions))
    page.reload(wait_until='networkidle')
    def click(label):
        page.get_by_text(label,exact=True).last.click()
    for n,(qid,key) in enumerate(questions.items()):
        page.locator('h1').filter(has_text=qid).wait_for()
        assert 'MSQ' in page.locator('.badges').inner_text()
        choices = page.locator('.choice')
        k = 'ABCD'.index(key)
        choices.nth(k).click()
        if not n:
            choices.nth((k+1)%4).click()
            click('Check answer')
            assert 'Incorrect' in page.locator('article').inner_text()
            click('Retry')
            choices.nth(k).click()
        click('Check answer')
        assert 'Correct!' in page.locator('article').inner_text(),qid
        if n+1 < len(questions):
            click('Next question')
    page.reload(wait_until='networkidle')
    state=page.evaluate("JSON.parse(localStorage['gate-da.practice.v1'])")
    assert all(state[i]['solved'] and state[i]['value']==k for i,k in questions.items())
    assert not state[next(iter(questions))]['first']
    page.evaluate("location.hash='Tests'")
    click('Start exam')
    page.locator('.mockBar').wait_for()
    for n in [1,47,65]:
        page.get_by_label('Open question '+str(n),exact=True).click()
        assert page.locator('.badges').locator(':scope > *').count()==2
        assert not page.locator('.hint').count()
    print(len(questions),'single-key MSQs, exact grading, retry, persistence and exam display passed')
    b.close()
