#!/usr/bin/env python3
"""Copy completed, already pinned native/MACHINE records without executing them."""
import hashlib, importlib.util, json, stat
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/adagrad-bcf7293-native20-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'ordinary source');return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only file')
 need(p.read_bytes()==b,'whole copied readback')
def main():
 hp=D/'ATTACH_COMPLETE_MACHINE64.v2.py';raw=hp.read_bytes();need((len(raw),pin(raw)['sha256'])==(12935,'55b90f343552767069dc6920c51ffce46f11d44dc455f44b700cd4b1ee6032ab'),'fixed pure declaration source')
 sp=importlib.util.spec_from_file_location('fixed_machine_declarations',hp);m=importlib.util.module_from_spec(sp);exec(compile(raw,str(hp),'exec'),m.__dict__)
 items=[(m.R/rel,'machine/'+rel,want)for rel,want in m.FIXED.items()]
 binding=json.loads((D/'machine-binding-v2/NATIVE_MACHINE_IMAGE_BINDING.json').read_bytes())
 for role in ('original_build_report','original_native_outer_report','profile'):
  row=binding[role];items.append((Path(row['path']),'native/'+role+'.json',(row['content']['bytes'],row['content']['sha256'])))
 t=m.R/'EXECUTOR_NATIVE_TERMINAL.json'
 # This native outer receipt was not an application prerequisite; copy its exact
 # source bytes and pin them separately instead of claiming a predeclared hash.
 tb=t.read_bytes();items.append((t,'native/EXECUTOR_NATIVE_TERMINAL.json',(len(tb),pin(tb)['sha256'])))
 req=json.loads((m.R/'machine-process-v1/REQUEST.json').read_bytes());items.append((m.R/'machine-v1/RUN_MACHINE_ONCE.py','machine/RUN_MACHINE_ONCE.py',(req['wrapper']['bytes'],req['wrapper']['sha256'])))
 stdout=json.loads((m.R/'machine-process-v1/stdout').read_bytes());h=stdout['handoff'];items.append((Path(h['path']),'machine/HANDOFF.json',(h['bytes'],h['sha256'])))
 rows=[]
 for source,name,want in items:
  physical=version(source);body=source.read_bytes();need((len(body),pin(body)['sha256'])==want and version(source)==physical,'complete stable actual record');target=D/'fixed-native-evidence'/name;put(target,body)
  rows.append(dict(source=str(source),destination=str(target.relative_to(D)),content=pin(body),source_physical_decimal_strings=physical,copy_physical_decimal_strings=version(target)))
 for row in rows:
  p=Path(row['source']);need(version(p)==row['source_physical_decimal_strings']and pin(p.read_bytes())==row['content'],'all original completed records stable at end')
 report=dict(schema='heptatorch.adagrad.bcf7293.actual-record-copy.v1',status='PASS_COMPLETE_FIXED_RECORD_COPY_ONLY',files=rows,source_native_qualification_not_extended=True,native_executed=False,machine_executed=False,Torch_executed=False)
 put(D/'FIXED_NATIVE_EVIDENCE_COPY.json',enc(report));print(json.dumps(dict(status=report['status'],files=len(rows))),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
