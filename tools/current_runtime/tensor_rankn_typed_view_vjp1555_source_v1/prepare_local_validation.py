#!/usr/bin/env python3
"""Prepare local validation tools with complete, reversible textual endpoints."""
from pathlib import Path
import hashlib,json,shutil,sys
HERE=Path(__file__).resolve().parent
OLD=Path('/dev/shm/scope_typed_vjp166_v175')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(name,b):
 p=HERE/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def replace_all(t,a,b,count):
 assert t.count(a)==count,(a,count,t.count(a));return t.replace(a,b)
def derive(name,changes):
 old=(OLD/name).read_bytes();text=old.decode();edits=[]
 for a,b,count in changes:
  text=replace_all(text,a,b,count);edits.append(dict(before=a,after=b,count=count))
 after=text.encode();back=text
 for x in reversed(edits):back=replace_all(back,x['after'],x['before'],x['count'])
 assert back.encode()==old
 put(name,after);return dict(path=name,before=dict(pin(old),text=old.decode()),after=dict(pin(after),text=text),edits=edits,complete_forward_inverse=True)
def main():
 rows=[]
 rows.append(derive('verify_ssa.py',[('1554','1555',2),('==13,','==14,',1),('PASS_LOCAL_13_BODY','PASS_LOCAL_14_BODY',1)]))
 rows.append(derive('verify_parser_vjp.py',[('rankn_typed_view_vjp1554','rankn_typed_view_vjp1555',2)]))
 copied=[]
 for name in ('model_harness_v2.py','hia_owner_model.py','recipes.py','owners.hepta','recipes24.jsonl'):
  raw=(OLD/name).read_bytes();put(name,raw);copied.append(dict(path=name,**pin(raw)))
 basis=OLD/'original-parser-basis'
 for p in sorted(basis.rglob('*')):
  if p.is_file()and '__pycache__'not in p.parts:
   name=str(Path('original-parser-basis')/p.relative_to(basis));raw=p.read_bytes();put(name,raw);copied.append(dict(path=name,**pin(raw)))
 result=dict(schema='heptatorch.vjp166.local-validation-derivation.v2',changed_complete_tools=rows,unchanged_complete_inputs=copied,no_remote_execution=True)
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();put('local-validation-tool-derivation.json',raw)
 print(json.dumps(dict(status='PREPARED_LOCAL_TOOLS_ONLY',**pin(raw)),sort_keys=True))
if __name__=='__main__':main()
