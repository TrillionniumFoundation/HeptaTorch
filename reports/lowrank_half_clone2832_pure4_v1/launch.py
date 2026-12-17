import ast,hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
q=json.load(sys.stdin);r=Path('/data/heptatorch-native-lowrank-half-clone2832-pure4-v1');r.mkdir(parents=True,exist_ok=False);s=r/'source';s.mkdir()
(r/'request.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for n,t in q['files'].items():
 need('/' not in n and pin(t.encode())==q['pins'][n],'whole pure source')
 (s/n).write_bytes(t.encode())
 if n.endswith('.py'):ast.parse(t);compile(t,str(s/n),'exec')
need(pin((s/'source-manifest.json').read_bytes())['sha256']==q['manifest'],'whole pure manifest')
spec=importlib.util.spec_from_file_location('halfclone_pure_original9586',s/'process.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
command=[sys.executable,'-I','-S','-B',str(s/'pure.py'),'--input','/data/heptatorch-native-lowrank-half-clone2832-normal4-v1','--source-manifest-sha256',q['manifest'],'--output',str(r/'pure')]
out=r/'pure-process';out.mkdir();inspect.signature(p.execute).bind(command,out,1200,cwd=r)
receipt=p.execute(command,out,1200,cwd=r)
result=dict(status='PASS_HALFCLONE2832_PURE4_CHILD' if receipt.get('exit_code')==0 else 'FAIL_HALFCLONE2832_PURE4_CHILD',receipt=receipt)
(r/'outcome.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
need(receipt.get('exit_code')==0 and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('stderr_bytes') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors'),'complete independent pure child')
