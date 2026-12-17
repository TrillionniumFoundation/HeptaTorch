import ast,hashlib,importlib.util,inspect,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual native supervisor -I -S -B')
q=json.load(sys.stdin);r=Path('/data/heptatorch-native-lowrank-half-matmul2875-normal192-v2')
need(set(q['files'])==set(json.loads(q['files']['source-manifest.json'])['files'])|{'source-manifest.json'},'whole source population')
for n,t in q['files'].items():
 need('/' not in n and pin(t.encode())==q['pins'][n],'entire source input')
 if n.endswith('.py'):ast.parse(t,filename=n);compile(t,n,'exec')
need(pin(q['files']['source-manifest.json'].encode())['sha256']==q['manifest'],'complete source manifest')
proof=json.loads(q['files']['driver-inverse.json']);body=q['files']['basis-clone108-driver.py']
need(pin(body.encode())=={k:proof['basis'][k] for k in ('bytes','sha256')} and pin(q['files']['driver.py'].encode())=={k:proof['derived'][k] for k in ('bytes','sha256')},'whole unchanged clone comparator basis and explicit matmul successor')
for e in proof['edits']:
 need(body.count(e['before'])==e['count'],'whole native driver forward count');body=body.replace(e['before'],e['after'])
need(body==q['files']['driver.py'],'whole native driver forward')
for e in reversed(proof['edits']):
 need(body.count(e['after'])==e['count'],'whole native driver reverse count');body=body.replace(e['after'],e['before'])
need(body==q['files']['basis-clone108-driver.py'],'entire original108 strict driver recovered')
cold=Path('/data/heptatorch-native-lowrank-half-matmul2875-candidate-v2/paired')
cb=(cold.parent/'outcome.json').read_bytes()
need(pin(cb)==dict(bytes=10668,sha256='4862de9bd8b71970ea47bd8a4ad04e758a0d8cdbaafe68898df380577ab9a549'),'whole actual paired authority')
co=json.loads(cb);cp=co['summary'];cr=co['receipt']
need(co['status']=='PASS_NEW_LOWRANK_HALF_MATMUL2875_DOUBLE_COLD' and cr['exit_code']==0 and cr['stdout_EOF'] and cr['stderr_EOF'] and cr['stderr_bytes']==0 and not cr['forced_cleanup'] and not cr['cleanup_errors'],'complete new actual cold terminal')
need(cp['functions']==2875 and cp['units_per_cold']==55 and cp['products_per_cold']==172 and cp['source']['sha256']=='fd45f4759f22e5184748f4ee0c3fb77e4b7b6304f54d12078d301a2746fbf788' and cp['native']=='8d569b5047cf9e8c626bb3502f7fc70be82348c304196ccb26b37ce03bd835d2','exact independent image scope')
for name,binding in (('report.json',cp['report']),('composed/source-admission.json',cp['source_admission'])):
 need(pin((cold/name).read_bytes())=={k:binding[k] for k in ('bytes','sha256')},'whole actual source admission and paired report')
for side in ('native-first','native-second'):
 need(pin((cold/side/'runtime.hepta').read_bytes())=={k:cp['source'][k] for k in ('bytes','sha256')} and pin((cold/side/'heptatorch').read_bytes())['sha256']==cp['native'],'both whole actual native sources and images')
r.mkdir(parents=True,exist_ok=False);s=r/'source';s.mkdir()
(r/'request.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for n,t in q['files'].items():(s/n).write_bytes(t.encode());(s/n).chmod(0o644)
spec=importlib.util.spec_from_file_location('half192_original9586',s/'process.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
need(pin((s/'process.py').read_bytes())['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','complete unchanged supervisor')
command=[sys.executable,'-I','-S','-B',str(s/'driver.py'),'--build','/data/heptatorch-native-lowrank-half-matmul2875-candidate-v2/paired/native-first','--source','fd45f4759f22e5184748f4ee0c3fb77e4b7b6304f54d12078d301a2746fbf788','--native','8d569b5047cf9e8c626bb3502f7fc70be82348c304196ccb26b37ce03bd835d2','--functions','2875','--reference','/data/heptatorch-halfmatmul192-fixed215-reference-v1','--source-manifest-sha256',q['manifest'],'--output',str(r/'native192')]
out=r/'native-process';out.mkdir();inspect.signature(p.execute).bind(command,out,3600,cwd=r)
receipt=p.execute(command,out,3600,cwd=r)
raw=(r/'native192/report.json').read_bytes();report=json.loads(raw)
need(receipt.get('exit_code') in (0,1) and receipt.get('stdout_EOF') and receipt.get('stderr_EOF') and not receipt.get('stderr_bytes') and not receipt.get('forced_cleanup') and not receipt.get('cleanup_errors'),'complete actual192 child')
need(report['cases']==192 and len(report['rows'])==192 and report['actual_native_children']==192,'all actual192 cases completed')
need((receipt['exit_code']==0)==(report['failed']==[]),'actual exit and strict case outcomes agree')
summary={k:report[k] for k in ('status','cases','failed','differences_by_field','frames','owners','source','native','build')}
result=dict(status='PASS_HALFMATMUL2875_NORMAL192_COMPLETE' if receipt['exit_code']==0 else 'FAIL_HALFMATMUL2875_NORMAL192_COMPLETE',receipt=receipt,summary=summary,complete_report=pin(raw))
(r/'outcome.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
raise SystemExit(receipt['exit_code'])
