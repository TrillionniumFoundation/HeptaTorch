#!/usr/bin/env python3
import ast,hashlib,json,subprocess,time,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
tail=Path('/dev/shm/heptatorch-r3-f64clone-tail48-reference-relocated-v1');suite=json.loads((tail/'actual/report.json').read_bytes())
for old,row in suite['inputs'].items():
 if '/source/' in old:(tail/'source'/Path(old).name).chmod(row['mode'])
stderr=tail/'actual/process/runner.stderr';assert not stderr.exists();stderr.write_bytes(b'')
inv=json.loads((tail/'source/source-inverse.json').read_bytes())
for name,basis in [('worker.py','basis-worker-f64ad48.py'),('run.py','basis-run-f64ad48.py')]:
 s=(tail/'source'/name).read_text()
 for e in reversed(inv['edits']):
  if e['file']==name:
   assert s.count(e['after'])==e['count'];s=s.replace(e['after'],e['before'])
 assert s==(tail/'source'/basis).read_text()
plan=json.loads((tail/'source/cases.json').read_bytes());parent=json.loads((tail/'source/basis-cases-f64ad48.json').read_bytes())
assert plan['cases']==[dict(x,tail_clones=2) for x in parent['cases']]
root=Path('/dev/shm/heptatorch-r3-f64clone2842-strict48-v1');root.mkdir(parents=True,exist_ok=False)
receipts={}
for tag in ('base','tail'):
 source=Path('/dev/shm/heptatorch-r3-f64clone2842-'+tag+'48-strict-source-v1');raw=(source/'compare.py').read_bytes();ast.parse(raw);compile(raw,str(source/'compare.py'),'exec');i=json.loads((source/'complete-source-inverse.json').read_bytes());s=raw.decode()
 for e in reversed(i['changes']):
  assert s.count(e['after'])==e['count'];s=s.replace(e['after'],e['before'])
 assert s==(source/'basis-complete-2836-compare.py').read_text()
 save(root/(tag+'-source-preflight.json'),dict(status='PASS_WHOLE_STRICT_SOURCE_INVERSE_AND_REFERENCE_SOURCE_INVERSE',source=pin(raw),edits=len(i['changes']),native_executed=False,Torch_executed=False))
for tag in ('base','tail'):
 source=Path('/dev/shm/heptatorch-r3-f64clone2842-'+tag+'48-strict-source-v1')
 reference=Path('/tmp/heptatorch-r3-f64ad2836-reference48-relocated-v1') if tag=='base' else tail
 stage=root/(tag+'-process');stage.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(source/'compare.py'),'--variant','clone2842'+tag,'--native-report','/dev/shm/heptatorch-root-f64clone2842-'+tag+'48-v1/native48-v5/report.json','--pure-report','/dev/shm/heptatorch-r3-f64clone2842-pure48-v2/'+tag+'-pure/report.json','--build-directory','/tmp/heptatorch-root-f64ad-clone-runtime-v2/paired-clone-v1/native-first','--native-sources','/dev/shm/heptatorch-root-f64clone2842-'+tag+'48-v1/source','--reference',str(reference/'actual'),'--reference-relocations',str(reference/'reference-relocations.json'),'--output',str(root/(tag+'-strict'))]
 save(stage/'request.json',dict(argv=argv,cwd='/tmp',timeout_seconds=1800));t=time.monotonic()
 with (stage/'stdout.bin').open('xb') as out,(stage/'stderr.bin').open('xb') as err:
  p=subprocess.Popen(argv,cwd='/tmp',stdout=out,stderr=err)
  try:code=p.wait(timeout=1800);timeout=False
  except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
 stdout=(stage/'stdout.bin').read_bytes();stderr=(stage/'stderr.bin').read_bytes()
 receipt=dict(argv=argv,cwd='/tmp',pid=p.pid,exit_code=code,timeout=timeout,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr))
 save(stage/'runner.json',receipt);receipts[tag]=receipt;print(json.dumps(dict(tag=tag,**receipt)),flush=True);print(stdout.decode(),flush=True)
save(root/'report.json',dict(status='PASS_BOTH_COMPLETE_STRICT_BASE7350_AND_TAIL9366' if all(x['exit_code']==0 for x in receipts.values()) else 'FAIL_STRICT_REFERENCE',stages=receipts))
raise SystemExit(int(any(x['exit_code'] for x in receipts.values())))
