from pathlib import Path
import json, os, shutil
from playwright.sync_api import sync_playwright

out = Path('.quality')
out.mkdir(exist_ok=True)
url = os.getenv('SITE_URL','http://127.0.0.1:3000/').rstrip('/')+'/'
def browser(p):
    return p.chromium.launch(executable_path=shutil.which('chromium'))
def fixture(b):
    page=b.new_page()
    page.on('pageerror',lambda e:print(str(e)[:250],flush=True))
    head=Path('dist/index.html').read_text().split('</head>')[0]
    page.route('**/lab.html', lambda r:r.fulfill(content_type='text/html',body=head+
      '</head><body><div class="shell"><div class="rail"></div><main></main></div></body></html>'))
    page.goto(url+'lab.html')
    page.evaluate("ids=>{window.labIds=ids}",os.getenv("LAB_IDS","").split())
    page.add_script_tag(path='.quality/fixture/lab.js',type='module')
    page.wait_for_function('!!window.lab',timeout=5000)
    return page
def report(name,data):
    (out/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False))
