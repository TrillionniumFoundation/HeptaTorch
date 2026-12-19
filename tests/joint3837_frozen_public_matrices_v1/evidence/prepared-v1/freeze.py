import ast,hashlib,json,stat
from pathlib import Path
R=Path('/run/heptatorch-root-joint3837-five-v1')
S=R/'source-package-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def save(name,value):
 p=R/name
 with p.open('x')as f:f.write(dump(value))
 p.chmod(0o644)
files=[]
for p in sorted(S.rglob('*')):
 if not p.is_file():continue
 s=p.lstat();b=p.read_bytes();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()and stat.S_IMODE(s.st_mode)==0o644
 if p.suffix=='.py':ast.parse(b)
 files.append(dict(name=p.relative_to(S).as_posix(),content=b.decode(),**pin(b)))
assert len(files)==22
lock=json.loads((S/'source-lock.json').read_bytes())
assert {r['name']for r in files}=={r['path']for r in lock['files']}|{'source-lock.json'}
for r in lock['files']:assert pin((S/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')}
for r in json.loads((S/'migration-inverse.json').read_bytes())['files']:
 before=(S/'basis'/r['path']).read_bytes();after=(S/r['path']).read_bytes();assert pin(before)==r['before']and pin(after)==r['after']
 if not r.get('json_replacement'):
  text=after.decode()
  for e in reversed(r['edits']):assert text.count(e['after'])==e['count'];text=text.replace(e['after'],e['before'])
  assert text.encode()==before
stager=(R/'stage-H.py').read_bytes();ast.parse(stager)
inverse=json.loads((R/'stage-H-inverse.json').read_bytes());back=stager.decode();assert pin(stager)==inverse['after']
for e in reversed(inverse['edits']):assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
assert back.encode()==(R/'basis-stage-H.py').read_bytes()and pin(back.encode())==inverse['before']
target=json.loads((S/'target-binding.json').read_bytes());assert target['execution_ready']is True
payload=dict(files=files,source_lock=pin((S/'source-lock.json').read_bytes()),paths=target['paths'])
request=dict(host='desktop',executable='/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12',args=['-I','-S','-B','-c',stager.decode()],cwd='/tmp',stdin=dump(payload),timeout_seconds=16000,idempotency_key='heptatorch-root-joint3837-retain800-five-frozen-matrices-v1')
assert len(request['stdin'].encode())<1048576
save('H-request.json',request)
report=dict(status='PREPARED_COMPLETE_SOURCE_AFTER_ACTUAL_STANDALONE_ADMISSION',files=22,source_lock=payload['source_lock'],source=target['source'],projected=target['projected'],native=target['native'],standalone_admission=target['standalone_admission'],stage=pin(stager),complete_source_and_stage_forward_inverse_validated=True,original180_consumer_sources_unchanged=True,four_fixed_references_unchanged=True,original88_boundary_assertions_unchanged=True,original_phase_timeout_seconds=1200,supervisor_timeout_seconds=15000,H_timeout_seconds=16000,native_observations_started=False,numerical_qualification_granted=False)
save('source-preparation-report.json',report)
prefix='tests/joint3837_frozen_public_matrices_v1'
rows=[dict(path=prefix+'/source/'+r['name'],content=r['content'],bytes=r['bytes'],sha256=r['sha256'],mode='100644')for r in files]
for name in('prepare.py','prepare-stage.py','basis-stage-H.py','stage-H.py','stage-H-inverse.json','freeze.py','H-request.json','source-preparation-report.json'):
 b=(R/name).read_bytes();rows.append(dict(path=prefix+'/evidence/prepared-v1/'+name,content=b.decode(),**pin(b),mode='100644'))
for p in sorted((R/'actual-target').iterdir()):
 b=p.read_bytes();rows.append(dict(path=prefix+'/evidence/prepared-v1/actual-target/'+p.name,content=b.decode(),**pin(b),mode='100644'))
save('publication-rows.json',rows)
print(dump(dict(status=report['status'],files=len(rows),bytes=sum(r['bytes']for r in rows),source_lock=report['source_lock'],stage=report['stage'],stdin_bytes=len(request['stdin'].encode()))))
