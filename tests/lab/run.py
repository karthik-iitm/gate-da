"""Run the private Quality Lab against a fresh root build and isolated browser profiles."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import json,os,sys,subprocess

os.chdir(Path(__file__).resolve().parents[2])
out=Path('.quality')
out.mkdir(exist_ok=True)
for name in ["access","grading","duplicates","performance","results"] + (["layout"] if "--full" in sys.argv else []):
    (out/f'{name}.json').unlink(missing_ok=True)
os.environ.update(ASTRO_TELEMETRY_DISABLED='1',BASE_PATH='/')
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory='dist',**kwargs)
    def log_message(self,*args): pass

results={}
def run(*cmd):
    label=cmd[-1]
    print('Running',label,flush=True)
    result=subprocess.run(cmd,capture_output=True,text=True)
    results[label]=dict(passed=result.returncode==0,output=(result.stdout+result.stderr)[-2200:])
    (out/'results.json').write_text(json.dumps(results,indent=2))
    if result.returncode: print(results[label]['output'])
    return result.returncode==0

if not run('npm','run','build') or not run('node','tests/lab/build.mjs'):
    sys.exit(1)
for f in ['tests/bank.mjs','tests/originals.mjs']:
    run('node',f)
for file in sorted(Path('tests').glob('check_*.py')):
    run(sys.executable,str(file))
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
    Thread(target=server.serve_forever,daemon=True).start()
    os.environ['SITE_URL']=f'http://127.0.0.1:{server.server_port}/'
    checks=['duplicates','grading','stress','performance','access']
    if '--full' in sys.argv: checks.append('layout')
    for path in [*sorted(Path('tests/browser').glob('*.py')),
                 *(Path('tests/lab')/(name+'.py') for name in checks)]:
        run(sys.executable,str(path))
    server.shutdown()
from summary import write_summary
write_summary(full="--full" in sys.argv)
failed=[k for k,v in results.items() if not v['passed']]
print(len(results)-len(failed),'passed.', 'Failures:',failed,'See .quality/results.json')
sys.exit(bool(failed))
