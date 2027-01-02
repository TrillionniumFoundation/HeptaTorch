import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive install')
 need(p.read_bytes()==b,'whole installed readback')
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();q=json.loads(sys.stdin.buffer.read());out=Path(q['directory']);out.mkdir(parents=True,exist_ok=False);rows=[];inputs=[]
for r in q['files']:
 name=r['name'];need(not Path(name).is_absolute()and'..'not in Path(name).parts,'relative exact install name')
 if 'text'in r:b=r['text'].encode()
 else:
  src=Path(r['copy']);s=src.stat();need(not src.is_symlink(),'ordinary existing input');b=src.read_bytes();need(src.stat()==s,'stable original source');inputs.append((src,s,b))
 need(pin(b)==r['pin'],'whole original file pin')
 if name.endswith('.py'):ast.parse(b.decode(),filename=name)
 put(out/name,b);rows.append(dict(path=str(out/name),content=pin(b)))
need(len(set(x['path']for x in rows))==len(rows),'unique exact installed files')
client=Path(q['client']);manifest=json.loads((out/'inputs/CLIENT16_MANIFEST.json').read_bytes());need(len(manifest)==16 and set(manifest)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'complete candidate16')
for name,w in manifest.items():
 p=client/name;s=p.stat();b=p.read_bytes();need(pin(b)==w and p.stat()==s,'whole actual client member');inputs.append((p,s,b))
for p,s,b in inputs:need(p.stat()==s and p.read_bytes()==b,'all source inputs unchanged')
report=dict(schema='heptatorch.graph53.5af9.strictV2.source-only-control-install.v1',status='PASS_COMPLETE_CONTROL_SYNTAX_AND_EXACT16_CLIENT_INPUTS',files=rows,client=str(client),client16_complete=True,all_source_inputs_unchanged=True,native_or_Torch_or_source_VM_or_MACHINE_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,worker=15,AS=268435456,nice=19))
need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original small preparation bounds');put(out/'INSTALL_REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],files=len(rows),report=pin(enc(report)),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
