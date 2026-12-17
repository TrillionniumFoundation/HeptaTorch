import ast,base64,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
r=Path('/tmp/heptatorch-full35-entry-classifier-controls-c10d-v3')
def need(v,m):
    if not v:raise ValueError(m)
need(shutil.disk_usage('/tmp').free>=20*1024**3,'20GiB source output floor')
items=json.loads(sys.stdin.read());r.mkdir(exist_ok=False)
for item in items:
    raw=base64.b64decode(item['data_base64'],validate=True)
    need(len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256'],'whole source delivery')
    p=r/item['name'];need(p.parent==r,'fixed direct source')
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.chmod(p,0o644)
    ast.parse(raw) if p.suffix=='.py' else json.loads(raw)
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in r.iterdir()}
started=time.monotonic();argv=[sys.executable,'-I','-S','-B',str(r/'controls.py')]
child=subprocess.run(argv,cwd=r,capture_output=True,timeout=300)
for name,data in [('stdout.bin',child.stdout),('stderr.bin',child.stderr)]:
    with (r/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
after={name:hashlib.sha256((r/name).read_bytes()).hexdigest() for name in before}
terminal={'argv':argv,'exit_code':child.returncode,'stdout_bytes':len(child.stdout),'stdout_sha256':hashlib.sha256(child.stdout).hexdigest(),'stderr_bytes':len(child.stderr),'stderr_sha256':hashlib.sha256(child.stderr).hexdigest(),'stdout_eof':True,'stderr_eof':True,'timed_out':False,'elapsed_seconds':time.monotonic()-started,'source_before':before,'source_after':after,'numeric_executed':False}
with (r/'terminal.json').open('x') as f:json.dump(terminal,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
need(before==after,'all producer bytes unchanged')
sys.stdout.buffer.write(child.stdout);sys.stderr.buffer.write(child.stderr);raise SystemExit(child.returncode)
