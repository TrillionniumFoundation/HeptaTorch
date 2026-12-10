#!/usr/bin/env python3
"""Create independent byte-identical qualification copies and explicit controller inverses."""
import hashlib,json,os,stat,sys
from pathlib import Path
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT=BASE/'HeptaTorch'
OUT=BASE/'activation1119-ssa-qualification'/'source-rebinding-v1'
SOURCE='10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71'
PROJECT='94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53'
CONTRACT='1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a'
PAIRS=[
 ('prelu','prelu_f32_qualification_final1119','prelu_f32_qualification_final1119_ssa',
  '7122fc741fdce3dec8d29ff68931363a8641609190be16a4fb31ce737e680329'),
 ('nan_to_num','nan_to_num_f32_qualification','nan_to_num_f32_qualification_final1119_ssa',
  'cc602a34082e99cc84bb4fa6374e5d2180ed89132913650dc1db09fce2b3d65d')]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 info=path.lstat()
 assert stat.S_ISREG(info.st_mode) and info.st_nlink==1 and path.resolve()==path
 return path.read_bytes(),info.st_mode&0o777
def save(path,raw,mode=0o644):
 with path.open('xb') as stream:stream.write(raw)
 os.chmod(path,mode)
def dump(path,value):save(path,(json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def derive(original,changes):
 result=original;edits=[]
 for before,after,count in changes:
  before,after=before.encode(),after.encode()
  assert result.count(before)==count,(before,result.count(before),count)
  spans=[];cursor=0
  while True:
   at=result.find(before,cursor)
   if at<0:break
   spans.append(at);cursor=at+len(before)
  adjusted=[at+i*(len(after)-len(before)) for i,at in enumerate(spans)]
  result=result.replace(before,after)
  edits.append(dict(before=before.decode(),after=after.decode(),count=count,after_byte_offsets=adjusted))
 recovered=result
 for edit in reversed(edits):
  before,after=edit['before'].encode(),edit['after'].encode()
  for at in reversed(edit['after_byte_offsets']):
   assert recovered[at:at+len(after)]==after
   recovered=recovered[:at]+before+recovered[at+len(after):]
 assert recovered==original
 return result,dict(original_bytes=len(original),original_sha256=sha(original),derived_bytes=len(result),
  derived_sha256=sha(result),edits=edits,whole_original_bytes_recovered=True)
assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert 'torch' not in sys.modules and not sys.flags.optimize
candidate=ROOT/'tools/current_runtime/integrated_activation1119_ssa'
assert sha(read(candidate/'project.py')[0])==PROJECT
assert sha(read(candidate/'source-contract.json')[0])==CONTRACT
aggregate=BASE/'integrated-activation1119-ssa/source-only-v1/sealed/aggregate.hepta'
assert sha(read(aggregate)[0])==SOURCE
OUT.mkdir(parents=True,exist_ok=False)
save(OUT/'executed-preparer.py',Path(__file__).read_bytes())
records={}
for operator,oldname,newname,pin in PAIRS:
 old=ROOT/'tools/current_runtime'/oldname
 new=ROOT/'tools/current_runtime'/newname
 contractraw,contractmode=read(old/'source-contract.json')
 assert sha(contractraw)==pin
 original=json.loads(contractraw)
 new.mkdir(exist_ok=False)
 copied=[]
 for name,digest in sorted(original['local_inputs'].items()):
  assert Path(name).name==name
  raw,mode=read(old/name)
  assert sha(raw)==digest
  save(new/name,raw,mode)
  assert read(new/name)==(raw,mode) and (new/name).stat().st_ino!=(old/name).stat().st_ino
  copied.append(dict(name=name,bytes=len(raw),sha256=digest,mode=mode,whole_bytes_unchanged=True))
 assert not (new/'source-contract.json').exists()
 save(OUT/(operator+'-original-source-contract.json'),contractraw,contractmode)
 records[operator]=dict(original_directory=str(old.relative_to(ROOT)),derived_directory=str(new.relative_to(ROOT)),
  original_contract_sha256=pin,complete_local_inputs=copied,changed_qualification_source_files=[],
  all_cases_gate_compare_observer_reader_resource_and_source_control_bytes_unchanged=True)
common=[
 ('a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17',SOURCE,1),
 ('133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0',PROJECT,1),
 ('027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a',CONTRACT,1),
 ('integrated_activation1119','integrated_activation1119_ssa',1),
 ('activation1119-qualification','activation1119-ssa-qualification',None),
 ('prelu_f32_qualification_final1119','prelu_f32_qualification_final1119_ssa',1),
 ('nan_to_num_f32_qualification','nan_to_num_f32_qualification_final1119_ssa',1)]
scripts=[
 ('prepare-final1119-qualification-v1.py','5d36cad1ea2324ec40c508b691a022e0a4fca12b4fe3e876f57a5f563f810f95',
  'prepare-final1119-ssa-qualification-v1.py',1,
  [('integrated-activation1119/source-only-v1','integrated-activation1119-ssa/source-only-v1',1)]),
 ('qualification-after-native1119-v1.py','baef0c5a7d4b8ea98124d83d92a32f220c66cc70f853fb8e2c905c88540e833a',
  'qualification-after-native1119-ssa-v1.py',3,
  [('integrated-activation1119/cold-v1','integrated-activation1119-ssa/cold-v1',1),
   ('1a260f365c8-10ced-507f','1a2615b1f54-10ced-552c',1)])]
drivers={}
for oldname,pin,newname,outcount,extra in scripts:
 original,mode=read(BASE/oldname)
 assert sha(original)==pin
 changes=[(a,b,outcount if n is None else n) for a,b,n in common]+extra
 raw,proof=derive(original,changes)
 save(BASE/newname,raw,mode)
 proof.update(original_path=str(BASE/oldname),derived_path=str(BASE/newname))
 drivers[newname]=proof
 save(OUT/oldname,original,mode)
 dump(OUT/(newname+'.derivation.json'),proof)
 assert read(BASE/oldname)==(original,mode)
for operator,oldname,newname,pin in PAIRS:
 old=ROOT/'tools/current_runtime'/oldname;new=ROOT/'tools/current_runtime'/newname
 assert sha(read(old/'source-contract.json')[0])==pin
 for row in records[operator]['complete_local_inputs']:
  assert read(old/row['name'])==read(new/row['name'])
report=dict(status='PASS_BYTE_IDENTICAL_QUALIFICATION_COPY_AND_COMPLETE_CONTROLLER_INVERSES_ONLY',
 candidate_source_sha256=SOURCE,candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,
 functions=1119,unique_cold_job='1a2615b1f54-10ced-552c',packages=records,controllers=drivers,
 old_source_contracts_preserved=True,old_native_dependency_failures_preserved=True,
 native_executed=False,Torch_executed=False,source_binding_still_required=True,
 native_qualification_transferred=False)
dump(OUT/'report.json',report)
print(json.dumps(dict(status=report['status'],report_sha256=sha((OUT/'report.json').read_bytes()),
 qualification_source_changes=0,controllers={name:row['derived_sha256'] for name,row in drivers.items()}),sort_keys=True),flush=True)
