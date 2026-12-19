#!/usr/bin/env python3
"""Correct the public Scalar kind while retaining the entire F32 boundary plan."""
import ast,hashlib,importlib.util,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=ROOT/'native-package-v2';OLD=ROOT/'native-package-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 oldlock=json.loads((OLD/'source-lock.json').read_bytes())
 for r in oldlock['files']:assert pin((OLD/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},r['path']
 refraw=(ROOT/'fixed-reference-report.json').read_bytes();assert pin(refraw)==dict(bytes=2422580,sha256='350aef2793e3a4491f0b285812470da7d294ecb3d6883aa3311b2002c6876da7')
 reference=json.loads(refraw);assert reference['status']=='OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16'
 shutil.copytree(OLD,P);shutil.copytree(OLD,P/'basis-native-v1');proofs={}
 for name in('native.py','reader.py','compare_component.py'):
  before=(OLD/name).read_bytes();text=before.decode();edits=[]
  if name in('native.py','reader.py'):
   edits=[("scalar=struct.pack('<f',float(value));word=struct.unpack('<I',scalar)[0]","scalar=struct.pack('<f',float(value));word=struct.unpack('<Q',struct.pack('<d',float(value)))[0]"),('(204,1,2,token,0,word,1,0)','(204,1,2,token,4,word,1,0)')]
  else:edits=[('OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_F64_PUBLIC16','OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16')]
  for a,b in edits:assert text.count(a)==1;text=text.replace(a,b)
  after=text.encode();ast.parse(text);reverse=text
  for a,b in reversed(edits):assert reverse.count(b)==1;reverse=reverse.replace(b,a)
  assert reverse.encode()==before
  (P/name).write_bytes(after);proofs[name]=dict(original=pin(before),derived=pin(after),whole_forward_and_reverse=True,edits=[dict(before=a,after=b,count=1)for a,b in edits])
 source=Path('/run/heptatorch-optimizer-step64-workbench-v1/source-v3/aggregate.hepta').read_bytes();assert pin(source)==dict(bytes=12532492,sha256='bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406')
 s=source.decode();selected={}
 for name in('scalar_float_fill_command','scalar_float_fill_convert','u1524_rankn_fill_tensor'):
  a=s.index('fn '+name+'(');b=s.find('\nfn ',a+3);body=s[a:b]+'\n';selected[name]=dict(body=body,**pin(body.encode()))
 save(P/'scalar-protocol-source.json',dict(source=pin(source),functions=selected,scalar_kind={1:'bool',2:'signed i64',4:'IEEE binary64 Python float'},target_dtype_from_tensor=True,kind_zero_is_invalid=True))
 save(P/'scalar-wire-inverses.json',proofs)
 for p in P.rglob('*'):
  if p.is_file():p.chmod(0o644)
 save(P/'source-lock.json',dict(files=[dict(path=p.relative_to(P).as_posix(),**pin(p.read_bytes()))for p in sorted(P.rglob('*'))if p.is_file()and p!=P/'source-lock.json']))
 for row in json.loads((P/'source-lock.json').read_bytes())['files']:assert pin((P/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')}
 spec=importlib.util.spec_from_file_location('f32_step_saved_reader_v2',P/'reader.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 plan=json.loads((P/'cases.json').read_bytes());census=[M.plan_census(c)for c in plan['cases']]
 assert sum(x['frames']for x in census)==12728 and sum(x['snapshots']for x in census)==3168
 assert (P/'cases.json').read_bytes()==(OLD/'cases.json').read_bytes()
 assert (P/'public_wire.py').read_bytes()==(OLD/'public_wire.py').read_bytes()
 assert (P/'run_native.py').read_bytes()==(OLD/'run_native.py').read_bytes()
 assert (P/'image_admission.py').read_bytes()==(OLD/'image_admission.py').read_bytes()
 report=dict(status='PASS_COMPLETE_F32_STEP_V2_SOURCE_ONLY',cases=16,cycles=128,snapshots=3168,fields=38016,frames=12728,census=census,reference=pin(refraw),plan=pin((P/'cases.json').read_bytes()),source_lock=pin((P/'source-lock.json').read_bytes()),files=len([p for p in P.rglob('*')if p.is_file()]),whole_inverses=proofs,math_or_lifecycle_changed=False,Torch_executed=False,native_executed=False)
 save(ROOT/'native-preparation-v2.json',report);print(json.dumps({k:report[k]for k in('status','cases','cycles','snapshots','fields','frames','files')}))
if __name__=='__main__':main()
