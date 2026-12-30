"""Exercise the preview option migration in an isolated browser profile."""
import json
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

swaps = json.loads((Path(__file__).resolve().parents[2]/'src/pdsaOptionSwaps.json').read_text())
url = os.getenv('SITE_URL', 'http://127.0.0.1:3000/').rstrip('/')+'/'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    page.set_default_timeout(6000)
    page.goto(url+'#Home', wait_until='networkidle')
    for option in 'ABCD':
        data = dict(currentId='D1-01', group=['D1-01'])
        for name, (a,b) in swaps.items():
            data[name] = dict(value=option, attempts=1, correct=option==a, first=option==a)
        page.evaluate('d=>{localStorage["gate-da.practice.v1"]=JSON.stringify(d);location.hash="Solve"}', data)
        for _ in range(2):
            page.reload(wait_until='networkidle')
            page.get_by_label('Save question', exact=True).click()
            saved = page.evaluate('JSON.parse(localStorage["gate-da.practice.v1"])')
            assert saved['pdsaOrderVersion']==1
            for name,(a,b) in swaps.items():
                expected = {a:b,b:a}.get(option,option)
                assert saved[name]==dict(data[name],value=expected), (name,option,saved[name])
    print(len(swaps),'option swaps preserved all four selections through two reloads')
    browser.close()
