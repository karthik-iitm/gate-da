"""Exercise paper switching, legacy progress, scoring, timeout and answer review."""
import json
import os
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
papers = [json.loads(p.read_text()) for p in sorted((root/'src').glob('mock??.json'))]
url = os.getenv('SITE_URL','http://127.0.0.1:3000/').rstrip('/')+'/'
key = 'gate-da.practice.v1'
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    t = browser.new_page(viewport={'width':375,'height':830})
    errors = []
    t.on('pageerror',lambda e:errors.append(e))
    t.on('dialog',lambda d:d.accept())
    t.set_default_timeout(8000)
    def click(s):
        t.get_by_text(s,exact=True).last.click()
    def state():
        return t.evaluate('k=>JSON.parse(localStorage[k])',key)
    def load(d):
        t.evaluate('([k,d])=>localStorage[k]=JSON.stringify(d)',[key,d])
        t.reload(wait_until='networkidle')
    def choose(j):
        t.locator('.paperPicker button').nth(j).click()
    def fit():
        assert t.evaluate('document.body.scrollWidth')==375
    t.goto(url+'#Tests',wait_until='networkidle')
    t.locator('.paperPicker').wait_for()
    assert t.locator('.paperPicker button').count()==5
    fit()
    load({'mockPractice':{'i':0,'currentId':'Mock01-Q01'}})
    click('Resume practice')
    t.locator('.mockBar button').click()
    for j,p in enumerate(papers[1:],1):
        choose(j)
        click('Start practice')
        click('Show hint')
        t.locator('.hintStep').first.wait_for()
        t.locator('.choice').first.click()
        click('Check answer')
        t.get_by_label('Open question '+str(j+1),exact=True).click()
        t.locator('.mockBar button').click()
        assert state()['drills'][p['id']]['i']==j
        assert state()['drills'][p['id']][p['questions'][0]['id']]['attempts']==1
        fit()
    t.reload(wait_until='networkidle')
    for j,p in enumerate(papers):
        choose(j)
        click('Resume practice')
        t.locator('.mockBar').wait_for()
        assert state()['drills'][p['id']]['i']==j
        t.locator('.mockBar button').click()
        click('Start exam')
        t.locator('.mockBar').wait_for()
        assert not t.locator('.hint').count()
        d=state()
        exam=d['mockExam']
        assert exam['paperId']==p['id']
        for q in p['questions']:
            exam[q['id']]={'value': q['answer'].split(' to ')[0]}
        if j==4:
            exam['end']=1
        load(d)
        if j!=4:
            click('Submit exam')
        t.locator('.mockTotal').wait_for()
        result=state()['mockHistory'][0]
        assert result['score']==100 and result['correctCount']==65, result['score']
        assert result['paperId']==p['id'] and result['expired']==(j==4)
        assert t.locator('.mockSubject').count()==8
        t.get_by_role('button',name='Mock papers',exact=True).last.click()
        t.locator('.paperPicker').wait_for()
        fit()
    t.locator('button.item').filter(has_text='Mock 02').first.click()
    click('Review answers')
    t.locator('.solutionStep').first.wait_for()
    assert papers[1]['questions'][0]['solution'] in t.locator('article').inner_text()
    # A saved exam from before the MSQ revision must still grade and display
    # its original choices, including after the result is reloaded.
    click('Scorecard')
    click('Mock papers')
    load({'mockExam':{'paperId':'mock05','currentId':'Mock05-Q29',
                      'end':t.evaluate('Date.now()+600000'),'Mock05-Q29':{'value':'BCD'}}})
    click('Resume exam')
    t.get_by_text('The three bits are mutually independent.',exact=True).wait_for()
    click('Submit exam')
    t.locator('.mockTotal').wait_for()
    result=state()['mockHistory'][0]
    assert result['choiceVersion']==1 and result['answers']['Mock05-Q29']['correct']
    t.reload(wait_until='networkidle')
    click('Review answers')
    t.get_by_label('Open question 29',exact=True).click()
    t.get_by_text('The three bits are mutually independent.',exact=True).wait_for()
    assert not errors, errors
    print('All five mock papers passed practice, grading, timeout and history checks.')
    browser.close()
