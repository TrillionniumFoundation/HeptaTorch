import ast,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual native supervisor -I -S -B')
q=json.load(sys.stdin);r=Path('/data/heptatorch-native-lowrank-half-clone2833-normal108-v1')
need(set(q['files'])==set(json.loads(q['files']['source-manifest.json'])['files'])|{'source-manifest.json'},'whole source population')
for n,t in q['files'].items():
 need('/' not in n and pin(t.encode())==q['pins'][n],'entire source input')
 if n.endswith('.py'):ast.parse(t,filename=n);compile(t,n,'exec')
need(pin(q['files']['source-manifest.json'].encode())['sha256']==q['manifest'],'complete source manifest')
r.mkdir(parents=True,exist_ok=False);s=r/'source';s.mkdir()
(r/'request.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for n,t in q['files'].items():(s/n).write_bytes(t.encode());(s/n).chmod(0o644)
spec=importlib.util.spec_from_file_location('half108_original9586',s/'process.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
need(pin((s/'process.py').read_bytes())['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','complete unchanged supervisor')
command=[sys.executable,'-I','-S','-B',str(s/'driver.py'),'--build','/data/heptatorch-native-lowrank-half-clone2833-candidate-v1/paired/native-first','--source','ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820','--native','a3d3de65a0f3b092b297a998f2ecfc02f2fcc8a3fb6da99542561576e13f13ec','--functions','2833','--reference','/data/heptatorch-halfclone108-fixed215-reference-v1','--source-manifest-sha256',q['manifest'],'--output',str(r/'native108')]
out=r/'native-process';out.mkdir();inspect.signature(p.execute).bind(command,out,3600,cwd=r)
receipt=p.execute(command,out,3600,cwd=r)
raw=(r/'native108/report.json').read_bytes();report=json.loads(raw)
need(receipt.get('exit_code') in (0,1) and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('stderr_bytes') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors'),'complete actual108 child')
need(report['cases']==108 and len(report['rows'])==108 and report['actual_native_children']==108,'all actual108 cases completed')
need((receipt['exit_code']==0)==(report['failed']==[]),'actual exit and strict case outcomes agree')
summary={k:report[k] for k in ('status','cases','failed','differences_by_field','frames','owners','source','native','build')}
result=dict(status='PASS_HALFCLONE2833_NORMAL108_COMPLETE' if receipt['exit_code']==0 else 'FAIL_HALFCLONE2833_NORMAL108_COMPLETE',receipt=receipt,summary=summary,complete_report=pin(raw))
(r/'outcome.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
raise SystemExit(receipt['exit_code'])
