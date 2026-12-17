import ast,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
q=json.load(sys.stdin);files=q['files'];manifest=json.loads(files['source-manifest.json'])
need(pin(files['source-manifest.json'].encode())==q['manifest'] and set(files)==set(manifest['files'])|{'source-manifest.json'},'entire pure source population')
for n,t in files.items():
 need('/' not in n,'ordinary source basename')
 if n!='source-manifest.json':need(pin(t.encode())==manifest['files'][n],'whole pinned source')
 if n.endswith('.py'):ast.parse(t,filename=n);compile(t,n,'exec')
proof=json.loads(files['pure-scope-inverse.json']);body=files['basis-clone108-pure.py']
need(pin(body.encode())==proof['basis'] and pin(files['pure.py'].encode())==proof['derived'],'whole old and new replay sources')
for edit in proof['edits']:
 need(body.count(edit['before'])==edit['count'],'forward source count');body=body.replace(edit['before'],edit['after'])
need(body==files['pure.py'],'full forward')
for edit in reversed(proof['edits']):
 need(body.count(edit['after'])==edit['count'],'inverse source count');body=body.replace(edit['after'],edit['before'])
need(body==files['basis-clone108-pure.py'],'complete old replay source recovered')
native=Path('/data/heptatorch-native-lowrank-half-matmul2875-normal192-v2')
native_outcome=(native/'outcome.json').read_bytes()
need(pin(native_outcome)==q['native_outcome'] and json.loads(native_outcome)['status']=='PASS_HALFMATMUL2875_NORMAL192_COMPLETE','whole pinned actual full native192 completed before independent replay')
r=Path('/data/heptatorch-native-lowrank-half-matmul2875-pure192-v2');r.mkdir(parents=True,exist_ok=False);s=r/'source';s.mkdir()
(r/'request.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for n,t in files.items():(s/n).write_bytes(t.encode());(s/n).chmod(0o644)
spec=importlib.util.spec_from_file_location('half192_pure_original9586',s/'process.py');process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
need(pin((s/'process.py').read_bytes())['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','entire original supervisor')
command=[sys.executable,'-I','-S','-B',str(s/'pure.py'),'--input',str(native),'--source-manifest-sha256',q['manifest']['sha256'],'--output',str(r/'pure192')]
out=r/'pure-process';out.mkdir();inspect.signature(process.execute).bind(command,out,1800,cwd=r)
receipt=process.execute(command,out,1800,cwd=r)
result=dict(status='PASS_HALFMATMUL2875_PURE192_CHILD' if receipt.get('exit_code')==0 else 'FAIL_HALFMATMUL2875_PURE192_CHILD',receipt=receipt)
if (r/'pure192/report.json').is_file():
 raw=(r/'pure192/report.json').read_bytes();p=json.loads(raw);result.update(report=pin(raw),summary={k:p[k] for k in ('status','cases','frames','Owner_endpoints','logical_Owner_bytes','sessions','original_files','original_logical_bytes','children_started','Torch_executed','audit')})
(r/'outcome.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
need(receipt.get('exit_code')==0 and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('stderr_bytes') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors'),'complete independent pure192 child')
