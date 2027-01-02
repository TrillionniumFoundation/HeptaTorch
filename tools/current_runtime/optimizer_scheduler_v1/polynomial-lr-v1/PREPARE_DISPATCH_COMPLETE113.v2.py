#!/usr/bin/env python3
"""Apply one frozen dispatch edge and run the unchanged complete113 source gate."""
import argparse,ast,hashlib,json,resource,signal,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def identity(b):return{k:pin(b)[k]for k in('bytes','sha256')}
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def module(raw,path):
 m=types.ModuleType('_polynomial_dispatch_entry');m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def main():
 a=argparse.ArgumentParser();a.add_argument('--package',type=Path,required=True);a.add_argument('--entry',type=Path,required=True);a.add_argument('--patch',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
 assert not q.output.exists();q.output.mkdir(parents=True);report=dict(schema='heptatorch.polynomiallr.dispatch-repair.complete113.v2',status='STARTED',limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456),native_or_VM_or_Torch_executed=False,hard_cgroup_qualification=False)
 try:
  entry=q.entry.read_bytes();assert pin(entry)['sha256']=='802cb1ce5c090edd4218cebee4a65cd3e5c1b53039a074b1fbf9e7683d1521e6'
  patch_raw=q.patch.read_bytes();assert pin(patch_raw)['sha256']=='6700d61499a221daa031787764053b8334c394e7fab51efa6f709f807b360f0f';p=json.loads(patch_raw)
  E=module(entry,q.entry);c=E.load(q.package);original=c['data'];profile=c['profile'];assert len(original)==113
  runtime='source82/tools/current_runtime/source/runtime.hepta';math='source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta';manifest=profile['source_manifest']
  before=p['before'].encode();after=p['after'].encode();old_rt=original[runtime];old_unit=original[math]
  assert pin(old_rt)==p['parent_runtime']and pin(old_unit)==p['parent_unit']
  assert old_rt.count(before)==old_unit.count(before)==1 and after not in old_rt and after not in old_unit
  new_rt=old_rt.replace(before,after);new_unit=old_unit.replace(before,after)
  assert new_rt.replace(after,before)==old_rt and new_unit.replace(after,before)==old_unit and len(new_rt)==len(old_rt)+12 and len(new_unit)==len(old_unit)+12
  m=json.loads(original[manifest]);assert m['runtime']['sha256']==pin(old_rt)['sha256'];m['runtime']['sha256']=pin(new_rt)['sha256'];changed=0
  for u in m['units']:
   if u['name']=='f64_normalization_math_r46_v1':assert u['sha256']==pin(old_unit)['sha256'];u['sha256']=pin(new_unit)['sha256'];changed+=1
  assert changed==1;new_manifest=enc(m);new=dict(original);new.update({runtime:new_rt,math:new_unit,manifest:new_manifest})
  np=json.loads(original['PROFILE.json']);np['name']='current4676-polynomiallr-dispatch-repair-v2'
  for name in(runtime,math,manifest):np['files'][name]=identity(new[name])
  np['source_derivation']=dict(schema='heptatorch.polynomiallr.one-edge-restoration.v2',parent_profile=identity(original['PROFILE.json']),parent_runtime=identity(old_rt),complete_patch=identity(patch_raw),generator=identity(Path(__file__).read_bytes()),parent_source_derivation=profile['source_derivation'],changed_functions=['linearlr_value_v1'],only_changed_CFG_edge='polynomial_dispatch old modes 0..3 target constant_dispatch',all_original_D7_ConstantLR_LinearLR_blocks_preserved=True,all_new_PolynomialLR_arithmetic_bodies_unchanged=True,all_other4675_functions_and_63_units_unchanged=True,all_public_ABI_and_14_limits_unchanged=True,original8be_parent_old_mode_preservation_claim_disproved_by_70795=True,native_qualification_inherited=False)
  pb=enc(np);new['PROFILE.json']=pb
  old_line=next(x for x in entry.decode().splitlines(True)if x.startswith('EXPECTED_PROFILE = '));line='EXPECTED_PROFILE = '+json.dumps(identity(pb),separators=(',',':'))+'\n';assert entry.decode().count(old_line)==1
  eb=entry.decode().replace(old_line,line).encode();assert eb.decode().replace(line,old_line).encode()==entry;ast.parse(eb)
  assert set(new)==set(original)and sum(new[n]!=original[n]for n in new)==4
  package=q.output/'package'
  for name,b in sorted(new.items()):put(package/name,b)
  put(q.output/'ENTRY.py',eb);N=module(eb,q.output/'ENTRY.py');nc=N.load(package);check=N.check(nc)
  assert np['source_counts']==profile['source_counts']=={'blocks':45398,'functions':4676,'instructions':215552,'units_planned':64}
  assert np['original14_limits']==profile['original14_limits']and check['status']=='PASS_COMPLETE110_SOURCE_ONLY'
  E.recheck(c);assert q.entry.read_bytes()==entry and q.patch.read_bytes()==patch_raw
  members=[dict(path=n,content=pin(new[n]))for n in sorted(new)]
  relation=dict(schema='heptatorch.polynomiallr.dispatch.complete-source-inverse.v2',complete_patch=p,whole_runtime_before=pin(old_rt),whole_runtime_after=pin(new_rt),whole_runtime_forward_inverse=True,whole_unit=dict(path=math,before=old_unit.decode(),after=new_unit.decode()),complete_roles=[dict(path=n,before=original[n].decode(),after=new[n].decode())for n in(manifest,'PROFILE.json')],entry=dict(before=entry.decode(),after=eb.decode(),before_line=old_line,after_line=line),all_other109_package_members_equal=True,all_other4675_function_bodies_unchanged=True,members=members)
  rel=enc(relation);put(q.output/'COMPLETE_SOURCE_RELATION.json',rel)
  report.update(status='PASS_EXACT_ONE_EDGE_AND_COMPLETE113_SOURCE64',runtime=pin(new_rt),PROFILE=pin(pb),ENTRY=pin(eb),complete_relation=pin(rel),source_check=check,source_counts=np['source_counts'],members=members,all_original_inputs_after_equal=True,unchanged_package_members=109,whole_inverse=True)
 except BaseException:report.update(status='FAIL_POLYNOMIALLR_DISPATCH_SOURCE',error=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(q.output/'REPORT.json',enc(report))
 print(json.dumps({k:report.get(k)for k in['status','runtime','PROFILE','ENTRY','complete_relation','CPU_seconds','wall_seconds','error']},sort_keys=True),flush=True)
 return int(report['status']!='PASS_EXACT_ONE_EDGE_AND_COMPLETE113_SOURCE64')
if __name__=='__main__':raise SystemExit(main())
