"""Single-writer handoff ledger. Run from the kit directory."""
import argparse, datetime, json, os, pathlib, subprocess, tempfile
root = pathlib.Path(__file__).resolve().parent
path = root / 'PROGRESS.json'
p = argparse.ArgumentParser()
p.add_argument('action', choices=['show','start','save','pause','block','done'])
for key in ['agent','task','files','test','risk','next']:
    p.add_argument('--'+key)
a = p.parse_args()
s = json.loads(path.read_text())
if a.action == 'show':
    print(json.dumps(s, indent=2))
    raise SystemExit
if not all([a.agent,a.task,a.files,a.test,a.risk,a.next]):
    p.error('Supply --agent --task --files --test --risk --next')
phase = a.task.split('.')[0]
if phase not in s['phases']:
    p.error('Use P00.1 through P14.n')
if a.action != 'start' and (s['current']['agent'], s['current']['task']) != (a.agent,a.task):
    p.error('Start the task first')
if a.action == 'done' and not a.test.startswith('PASS '):
    p.error('Phase completion requires PASS and evidence')
entry = vars(a).copy()
entry['utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
try:
    entry['head'] = subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,stderr=subprocess.DEVNULL,text=True).strip()
except (OSError,subprocess.CalledProcessError):
    entry['head'] = None
entry['status'] = dict(start='running',save='running',pause='paused',block='blocked',done='done')[a.action]
s['phases'][phase] = entry['status']
s['current'] = entry
s['history'].append(entry)
with tempfile.NamedTemporaryFile(mode='w',dir=root,delete=False) as f:
    json.dump(s,f,indent=2)
    f.write('\n')
    f.flush()
    os.fsync(f.fileno())
os.replace(f.name,path)
print(phase,entry['status'],a.next)
