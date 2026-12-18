import ast,base64,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path("/private/tmp/HeptaTorch-root-mse-rank-public192-factory-source-Mac-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,'bounded complete request')
cfg=json.loads(raw);need(set(cfg)=={'files'} and len(cfg['files'])==20,'complete factory source')
ROOT.mkdir(exist_ok=False);package=ROOT/'package';package.mkdir()
for name,r in cfg['files'].items():
 rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts and str(rel)==name,'canonical relative source')
 data=base64.b64decode(r['data'],validate=True);need(pin(data)==dict(bytes=r['bytes'],sha256=r['sha256']),'whole source pin')
 if name.endswith('.py'):ast.parse(data,filename=name)
 p=package/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(data)
 p.chmod(0o644);need(p.read_bytes()==data and p.stat().st_nlink==1,'whole exclusive source readback')
start=time.monotonic()
p=subprocess.run([sys.executable,'-I','-S','-B',str(package/'verify.py')],cwd=ROOT,capture_output=True,timeout=1200,check=False)
for name,data in [('source.stdout',p.stdout),('source.stderr',p.stderr)]:
 with (ROOT/name).open('xb') as f:f.write(data)
for name,r in cfg['files'].items():need(pin((package/name).read_bytes())==dict(bytes=r['bytes'],sha256=r['sha256']),'all source unchanged after verification')
report=dict(schema='heptatorch.mse-rank-public192-factory.Mac-source.v1',status='PASS_COMPLETE_SOURCE_ONLY' if p.returncode==0 else 'FAIL_SOURCE_ONLY',returncode=p.returncode,elapsed_seconds=time.monotonic()-start,files=20,request=pin(raw),stdout=pin(p.stdout),stderr=pin(p.stderr),all_source_inputs_unchanged=True,host='mac',native_executed=False,Torch_executed=False,numerical_qualification=False)
(ROOT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');sys.stdout.buffer.write(p.stdout);sys.stdout.flush();print(json.dumps(report,sort_keys=True),flush=True);sys.stderr.buffer.write(p.stderr);sys.stderr.flush();sys.exit(p.returncode)
