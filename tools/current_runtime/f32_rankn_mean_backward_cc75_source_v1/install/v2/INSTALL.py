import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));st=time.monotonic();cpu=time.process_time()
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
b=sys.stdin.buffer.read(1048577);need(len(b)<=1048576,'bounded input')
need(hashlib.sha256(b).hexdigest()=='35231f4511b409a2ff446e859419ba6feb656aba3743db4535d6475190f25ed5','whole controls transport')
p=json.loads(b);root=Path(p['root']);need(not root.exists(),'create-only controls')
need(all(not x.is_symlink() for x in (root,*root.parents)),'no symlink');root.mkdir(parents=True)
rows=[]
for f in p['files']:
 n=f['path'];need(n in ('PATCH.json','COMPOSE_COMPLETE113.py'),'two fixed filenames')
 raw=f['text'].encode();need(pin(raw)==f['pin'],'all original controls complete pins')
 if n.endswith('.py'):ast.parse(raw)
 else:
  j=json.loads(raw);ast.parse(j['client']['before']);ast.parse(j['client']['after'])
 q=root/n
 with q.open('xb') as o:o.write(raw);o.flush();os.fsync(o.fileno())
 need(q.read_bytes()==raw,'full readback')
 rows.append({'path':str(q),**pin(raw)})
report={'schema':'heptatorch.rankn-mean-backward.source-control-install.v1','status':'PASS_COMPLETE_CONTROLS_AND_PYTHON_SYNTAX','input':pin(b),'files':rows,'native_Torch_VM_executed':False,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-st}
rr=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(root/'INSTALL_REPORT.json').write_bytes(rr);print(json.dumps(report,sort_keys=True))
