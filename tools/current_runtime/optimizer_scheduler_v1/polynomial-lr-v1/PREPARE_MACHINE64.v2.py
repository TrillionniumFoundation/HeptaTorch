#!/usr/bin/env python3
"""Bind the unchanged full disp8 machine-reader computation to one actual dispatch-repaired PolynomialLR build."""
import ast, hashlib, json, shutil, sys
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
W=B/'owner/optimizer-scheduler-v1'
P=B/'source/frame-disp8-compiler-v1'
OLD=P/'machine-e157-v1/controls/RUN_MACHINE64_LOCAL.py'
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/machine8c1a9eb3-v2')
CONTROLS=ROOT/'controls'
PACKAGE=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/dispatch-source-v2/result/package')
BUILD=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/native8c1a9eb3-v2/result')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def identity(p):
 b=p.read_bytes();return {k:v for k,v in pin(b).items()if k!='git_blob_sha'}
def main():
 assert not ROOT.exists();CONTROLS.mkdir(parents=True)
 old=OLD.read_text();new=old;edits=[]
 def change(a,b,count=1):
  nonlocal new
  assert new.count(a)==count,(a,new.count(a),count)
  new=new.replace(a,b);edits.append(dict(before=a,after=b,occurrences=count))
 change(str(P/'runtime-e157-binding-v1/package'),str(PACKAGE))
 change(str(P/'runtime-e15765-v1/nativee157e693-disp8-local-v1'),str(BUILD))
 change(str(P/'runtime-e157-binding-v1/toolchain'),str(W/'compact-native-v3/toolchain'))
 change('"functions":4634,"blocks":45030,"instructions":213070,"external_calls":27263,"unit_count":64','"functions":4676,"blocks":45398,"instructions":215552,"external_calls":27523,"unit_count":64')
 change('"functions":4634,"blocks":45030,"instructions":213070,"units_planned":64','"functions":4676,"blocks":45398,"instructions":215552,"units_planned":64')
 change('J["complete_core_bodies_matched"]==4634','J["complete_core_bodies_matched"]==4676')
 for label,p in [('ENTRY',PACKAGE.parent/'ENTRY.py'),('PROFILE',PACKAGE/'PROFILE.json'),('REPORT',BUILD/'REPORT.json'),('BUILD',BUILD/'cold/build.json'),('IMAGE',BUILD/'cold/heptatorch')]:
  lines=[x for x in new.splitlines()if x.startswith('EXPECTED_'+label+'=')];assert len(lines)==1
  change(lines[0],'EXPECTED_'+label+'='+json.dumps(identity(p),separators=(',',':')))
 change('heptatorch.currente157e693-disp8-compiler.new-local-original65-diagnostic.v1','heptatorch.current8c1a9eb3-polynomiallr-disp8.new-local-original65-diagnostic.v2')
 change('newe157e693disp8compiler','new8c1a9eb3polynomiallrdisp8',old.count('newe157e693disp8compiler'))
 inverse=new
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['occurrences'],e
  inverse=inverse.replace(e['after'],e['before'])
 assert inverse==old
 for tag in ('BLOCK_SPEC=','EXPECTED_LIMITS='):
  assert [l for l in old.splitlines()if l.startswith(tag)]==[l for l in new.splitlines()if l.startswith(tag)]
 ast.parse(new);compile(new,str(CONTROLS/'RUN_MACHINE64_LOCAL.py'),'exec',dont_inherit=True)
 write(CONTROLS/'RUN_MACHINE64_LOCAL.py',new.encode())
 copies=[]
 for name in ['ORIGINAL_MACHINE64_CONTROLLER.py','ORIGINAL_SUPERVISED65.py','CHECK_COMPLETE_ORIGINAL_HEADER.py']:
  p=OLD.parent/name;b=p.read_bytes();write(CONTROLS/name,b);copies.append(dict(source=str(p),target=str(CONTROLS/name),content=pin(b)))
 entry=(PACKAGE.parent/'ENTRY.py').read_bytes();write(CONTROLS/'ENTRY.py',entry)
 outer=P/'machine-e157-v1/RUN_MACHINE_ONCE.py';ob=outer.read_bytes();write(ROOT/'RUN_MACHINE_ONCE.py',ob)
 relation=dict(schema='heptatorch.polynomiallr.dispatch-repair.disp8.machine64.binding-inverse.v2',original=dict(path=str(OLD),content=pin(old.encode()),text=old),candidate=dict(path=str(CONTROLS/'RUN_MACHINE64_LOCAL.py'),content=pin(new.encode()),text=new),edits=edits,whole_forward_inverse_equal=True,original_five_computation_blocks_and_all14_caps_unchanged=True,copies=copies,entry=pin(entry),outer=dict(source=str(outer),content=pin(ob),unchanged=True),native_build=dict(path=str(BUILD),report=identity(BUILD/'REPORT.json'),build=identity(BUILD/'cold/build.json'),image=identity(BUILD/'cold/heptatorch')),no_new_native_execution=True)
 write(ROOT/'COMPLETE_CONTROL_RELATION.json',enc(relation))
 print(json.dumps(dict(status='PASS_COMPLETE_STATIC_BINDING',edits=len(edits),controller=pin(new.encode()),relation=pin(enc(relation))),sort_keys=True))
if __name__=='__main__':main()
