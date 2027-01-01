"""Mixed Practice stays anonymous across filters, solving, and bookmarks."""
import json
import os
import shutil
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
mixed = json.loads((root / 'src/mixed.json').read_text())
assert len(mixed) == 200
assert Counter(q['topicCode'][0] for q in mixed) == dict.fromkeys('PLCDMBAG',25)
assert set(q['level'] for q in mixed) == {3,4,5}
url = os.getenv("SITE_URL", "http://127.0.0.1:3000/").rstrip("/") + "/"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=shutil.which('chromium'))
    page = b.new_page(viewport={'width':375,'height':820})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url+'#Practice-mixed', wait_until='networkidle')
    tabs = page.locator('.sourceSwitch button')
    tabs.first.wait_for()
    assert tabs.all_text_contents() == ['All questions','Originals','Mixed Practice','PYQs']
    items = page.locator('.item')
    assert items.count() == 200 and not page.locator('.filters').count()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    items.first.locator('button').first.click()
    assert page.locator('[aria-label^="Open Mixed-"]').count() == 200
    for fmt in ('MCQ','MSQ','NAT'):
        q = next(x for x in mixed if x['format']==fmt)
        page.locator(f'[aria-label^="Open {q["id"]},"]').click()
        assert page.locator('.badges').inner_text().splitlines() == [fmt, str(q['marks'])+(' mark' if q['marks']==1 else ' marks'), {3:'Medium',4:'Hard',5:'Challenge'}[q['level']],f"Est. {q['level']-1} min"]
        page.get_by_text('Show hint',exact=True).click()
        if fmt == 'NAT':
            page.get_by_label('Numerical answer').fill(q['answer'])
        else:
            for letter in q['answer']:
                page.locator('.choice').nth(ord(letter)-65).click()
        page.get_by_text('Check answer',exact=True).click()
        page.get_by_text('Worked solution',exact=True).wait_for()
        record = page.evaluate('id => JSON.parse(localStorage["gate-da.practice.v1"])[id]',q['id'])
        assert record['hinted'] and record['correct']
    page.get_by_text("Save",exact=True).click()
    page.goto(url+'#Bookmarks')
    items.first.wait_for()
    assert 'Mixed Practice' in items.first.inner_text()
    page.set_viewport_size({'width':1300,'height':900})
    page.goto(url+'#Practice-mixed')
    tabs.first.wait_for()
    for i,count in [(3,195),(1,1710),(0,2105),(2,200)]:
        tabs.nth(i).click()
        page.wait_for_function('n=>document.querySelectorAll(".item").length===n', arg=count)
        assert page.locator('.filters').count() == int(i!=2)
    assert not errors,errors
    print('Mixed practice checks passed')
