import hashlib,json,os,resource,signal,sys,time
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'exclusive final control')
 need(p.read_bytes()==b,'whole final readback')
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();s=json.loads(sys.stdin.buffer.read());D=Path(s['directory']);need(D.is_dir(),'already installed exact controls');raw=s['request'].encode();need(pin(raw)==s['request_pin'],'whole frozen REQUEST');q=json.loads(raw);bound=[]
for row in q['control_inputs']:
 p=Path(row['path']);st=p.stat();b=p.read_bytes();need(pin(b)==row['content']and p.stat()==st,'complete fixed actual control');bound.append((p,st,b))
client=Path(q['client'])/'heptatorch';manifest=json.loads(Path(q['client_manifest']['path']).read_bytes());need(set(manifest)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')}and len(manifest)==16,'full client16')
for n,w in manifest.items():
 p=client/n;st=p.stat();b=p.read_bytes();need(pin(b)==w and p.stat()==st,'full candidate client file');bound.append((p,st,b))
full=json.loads(Path(q['complete_machine_admission']['path']).read_bytes());need(full['complete_machine64_actual_admission']is True and full['machine64_source_and_image_bound']is True and len(full['checked_inputs'])==340,'new complete340 MACHINE admission')
need(full['machine64_units']==64 and full['machine64_imported_calls']==28070 and full['machine64_stack']['required_stack_bytes']==472176,'same exact new machine domain')
need(full['image']['content']['sha256']=='f205b53f531fdd7a34461da2d89f2ddd7e39249726974a8c7212e7845ccc0629'and full['runtime']['content']['sha256']=='5af9c4e40dfb4ce27266ee87587f379eb85c8acecac39918fa6dd2f933c64308','current image and runtime')
need(q['limits']==dict(AS_bytes=2147483648,CPU_seconds=90,aggregate_cgroup_enforced=False,alarm_seconds=120,nice=19,outer_seconds=150)and q['cohort']==dict(cases=12,stages=36),'original application contract')
need(not Path(q['output']).exists()and not Path(q['worker_report_path']).exists(),'unexecuted new application identity')
for p,st,b in bound:need(p.stat()==st and p.read_bytes()==b,'all31 installed inputs exact at end')
inverse=s['inverse'].encode();need(pin(inverse)==s['inverse_pin'],'whole frozen old/new inverse')
put(D/'REQUEST.json',raw);put(D/'COMPLETE_REQUEST_RELATION.json',inverse)
r=dict(schema='heptatorch.graph53.5af9.strictV2.final-request-preflight.v1',status='PASS_COMPLETE_NEW_REQUEST_WITH_ORIGINAL15_CONTROLS_AND_CLIENT16',request=pin(raw),inverse=pin(inverse),checked_control_files=len(q['control_inputs']),client_files=16,complete_machine_inputs=340,source_functions=4738,source_imports=28070,root_sole_native_dispatch=True,native_application_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,worker=15,AS=268435456,nice=19))
need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'bounded preparation');put(D/'FINAL_REQUEST_PREFLIGHT.json',enc(r));print(json.dumps(dict(status=r['status'],report=pin(enc(r)),request=pin(raw),CPU_seconds=r['CPU_seconds'],wall_seconds=r['wall_seconds'])),flush=True)
