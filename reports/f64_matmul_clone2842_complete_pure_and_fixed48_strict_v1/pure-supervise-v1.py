#!/usr/bin/env python3
import sys,json,hashlib,subprocess,time,ast
from pathlib import Path
root=Path('/dev/shm/heptatorch-r3-f64clone2842-pure48-v1');root.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
receipts={}
for tag in ('base','tail'):
 source=Path('/tmp/heptatorch-r3-f64clone2842-'+tag+'48-pure-source-v1')
 raw=(source/'pure.py').read_bytes();tree=ast.parse(raw);compile(raw,str(source/'pure.py'),'exec')
 inverse=json.loads((source/'complete-source-inverse.json').read_text());s=raw.decode()
 for e in reversed(inverse['changes']):
  assert s.count(e['after'])==e['count']==1;s=s.replace(e['after'],e['before'])
 basis=(source/'basis-pure2836.py').read_text();assert s==basis
 a=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Replay')
 b=next(x for x in ast.parse(basis).body if isinstance(x,ast.ClassDef) and x.name=='Replay')
 assert ast.get_source_segment(raw.decode(),a)==ast.get_source_segment(basis,b)
 save(root/(tag+'-source-preflight.json'),dict(status='PASS_WHOLE_SOURCE_INVERSE_AND_UNCHANGED_REPLAY',source=pin(raw),changes=len(inverse['changes'])))
for tag in ('base','tail'):
 source=Path('/tmp/heptatorch-r3-f64clone2842-'+tag+'48-pure-source-v1');stage=root/(tag+'-process');stage.mkdir()
 command=[sys.executable,'-I','-S','-B',str(source/'pure.py'),'--native-directory','/dev/shm/heptatorch-root-f64clone2842-'+tag+'48-v1/native48-v5','--observer-directory','/dev/shm/heptatorch-root-f64clone2842-'+tag+'48-v1/source','--build-directory','/tmp/heptatorch-root-f64ad-clone-runtime-v2/paired-clone-v1/native-first','--output',str(root/(tag+'-pure'))]
 save(stage/'request.json',dict(argv=command,cwd='/tmp',timeout_seconds=1800))
 t=time.monotonic()
 with (stage/'stdout.bin').open('xb') as out,(stage/'stderr.bin').open('xb') as err:
  p=subprocess.Popen(command,cwd='/tmp',stdout=out,stderr=err)
  try:code=p.wait(timeout=1800);timeout=False
  except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
 out=(stage/'stdout.bin').read_bytes();err=(stage/'stderr.bin').read_bytes()
 receipt=dict(argv=command,cwd='/tmp',pid=p.pid,exit_code=code,timeout=timeout,elapsed_seconds=time.monotonic()-t,stdout_EOF=True,stderr_EOF=True,stdout=pin(out),stderr=pin(err))
 save(stage/'runner.json',receipt);receipts[tag]=receipt
 print(json.dumps(dict(tag=tag,**receipt)),flush=True)
 if code:print(out.decode(errors='replace'),err.decode(errors='replace'),flush=True)
save(root/'report.json',dict(status='PASS_BOTH_ORIGINAL_BASE48_AND_CLONE_TAIL48_INDEPENDENT_PURE' if all(x['exit_code']==0 for x in receipts.values()) else 'FAIL_INDEPENDENT_PURE',stages=receipts))
raise SystemExit(int(any(x['exit_code'] for x in receipts.values())))
