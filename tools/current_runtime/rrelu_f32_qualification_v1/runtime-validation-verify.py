#!/usr/bin/env python3
"""Source-only whole-file inverse and actual refusal-predicate controls."""
import base64,hashlib,json,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def module(name):
 p=HERE/name;m=types.ModuleType(name);m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def verify_source(row,raw):
 need(sha(raw)==row['derived_sha256'] and len(raw)==row['derived_bytes'],'whole derived source')
 before=raw
 for edit in reversed(row['edits']):
  old=base64.b64decode(edit['old_base64'],validate=True);new=base64.b64decode(edit['new_base64'],validate=True)
  lo,hi=edit['derived_start'],edit['derived_end'];need(before[lo:hi]==new,'exact inverse bytes')
  before=before[:lo]+old+before[hi:]
 original=base64.b64decode(row['original_base64'],validate=True)
 need(before==original and len(original)==row['original_bytes'] and sha(original)==row['original_sha256'],'entire frozen GELU template inverse')
 for edit in reversed(row['edits']):
  old=base64.b64decode(edit['old_base64'],validate=True);new=base64.b64decode(edit['new_base64'],validate=True)
  lo,hi=edit['original_start'],edit['original_end'];need(original[lo:hi]==old,'exact forward bytes')
  original=original[:lo]+new+original[hi:]
 need(original==raw,'entire inverse forward roundtrip')
class Wire:
 @staticmethod
 def parse(value):return value
 @staticmethod
 def packet(commands):return repr(commands).encode()
class Native:
 def __init__(self,rows,corrupt=None):self.rows=rows;self.frames=0;self.corrupt=corrupt;self.changed=False;self.phase=''
 def owner(self):
  return dict(bytes=b'X'*1024 if self.changed and self.corrupt=='bytes' else b'A'*1024,pointer=2 if self.changed and self.corrupt=='pointer'else 1,bytes_len=1024,live=1)
 def exchange(self,packet):
  result=self.rows[min(self.frames,len(self.rows)-1)];self.frames+=1
  if result[0] and self.corrupt:self.changed=True
  return result

def main():
 manifest=json.loads((HERE/'runtime-validation-derivation.json').read_bytes());refused=[]
 def reject(label,call):
  try:call()
  except AssertionError:refused.append(label)
  else:raise AssertionError('damaged input accepted: '+label)
 for row in manifest['files']:
  raw=(HERE/row['derived_file']).read_bytes();verify_source(row,raw)
  reject('whole-source-byte:'+row['derived_file'],lambda row=row,raw=raw:verify_source(row,raw+b'\n'))
 controls,resources,reference=map(module,('native_controls.py','native_resources.py','reference_controls.py'))
 need(controls.specifications()==reference.specifications() and len(controls.specifications())==116,'all unchanged frozen roles')
 state=dict(ctx=dict(wire=Wire),strict=types.SimpleNamespace(sha=sha),project=types.SimpleNamespace(need=need))
 ok=(0,[dict(opcode=3,value=7)]);oom=(3,[])
 held,result=controls.resource_pressure(state,Native([ok,oom]),b'packet',2)
 need(held==[7] and result['status']==3 and result['attempt']==2 and result['owner_bytes']==1024,'actual source pressure positive control')
 for label,rows,change,attempt in [('no-success',[oom],None,None),('wrong-code',[ok,(1,[])],None,None),('refusal-records',[ok,(3,[dict(opcode=3,value=9)])],None,None),('owner-bytes',[ok,oom],'bytes',None),('owner-pointer',[ok,oom],'pointer',None),('wrong-replay-attempt',[ok,oom],None,3),('bounded-no-refusal',[ok],None,None)]:
  reject('pressure:'+label,lambda rows=rows,change=change,attempt=attempt:controls.resource_pressure(state,Native(rows,change),b'packet',attempt))
 value=resources.backward_resource_refuse(state,Native([oom]),1,2);need(value['status']==3,'actual backward source positive control')
 for label,rows,change in [('no-refusal',[(0,[])],None),('wrong-code',[(1,[])],None),('refusal-records',[(3,[dict(opcode=29,value=1)])],None),('owner-bytes',[oom],'bytes'),('owner-pointer',[oom],'pointer')]:
  reject('backward:'+label,lambda rows=rows,change=change:resources.backward_resource_refuse(state,Native(rows,change),1,2))
 need(len(refused)==14,'all actual source refusal controls')
 result=dict(status='PASS_SOURCE_ONLY_WHOLE_TEMPLATE_INVERSE_AND_ACTUAL_REFUSAL_PREDICATES',source_files={row['derived_file']:row['derived_sha256']for row in manifest['files']},lifecycle_roles=116,resource_roles=4,refusals=refused,refusal_count=len(refused),positive_pressure_controls=2,native_executed=False,Torch_executed=False)
 print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
