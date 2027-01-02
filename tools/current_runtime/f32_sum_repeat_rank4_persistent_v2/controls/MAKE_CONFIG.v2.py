#!/usr/bin/env python3
"""Create a new physical-identity request after exact root native/MACHINE binding."""
import argparse,hashlib,json,os
from pathlib import Path
SOURCE=(16275736,'ccbe2dd13899c0881c685f809d6d52bdae078450aa909f34a99c65648832ae6c')
IMAGE=(16416768,'fda702d2f0fa6e68d5788dc6151cae7f0e75769935ae7e8b57360c237a464fb7')
PROFILE=(90993,'5f81dd878a0e16987daf3cd7289ada873de28fe8681b26046ff3a966883ab1c9')
COUNTS=dict(functions=4682,blocks=45408,instructions=215592,units_planned=64)
MANIFEST=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1/MANIFEST.json')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def item(p):return dict(path=str(p),content=pin(p.read_bytes()))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ['binding','machine','client','persistent-root','output']:p.add_argument('--'+n,type=Path,required=True)
 for n in ['binding-sha256','machine-sha256']:p.add_argument('--'+n,required=True)
 a=p.parse_args();br_raw=a.binding.read_bytes();mr_raw=a.machine.read_bytes();assert pin(br_raw)['sha256']==a.binding_sha256 and pin(mr_raw)['sha256']==a.machine_sha256;br=json.loads(br_raw);mr=json.loads(mr_raw)
 assert br['schema']=='heptatorch.integratedccbe2dd1.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
 assert(br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==SOURCE and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE and(br['profile']['content']['bytes'],br['profile']['content']['sha256'])==PROFILE
 assert br['source_counts']==COUNTS and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False
 assert mr['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and mr['all64_machine_frames_decoded']is True and mr['native']['sha256']==IMAGE[1]and mr['imported_call_occurrences']==27493
 cm_raw=MANIFEST.read_bytes();assert pin(cm_raw)['sha256']=='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d';cm=json.loads(cm_raw);assert len(cm)==16 and set(cm)=={x.relative_to(a.client/'heptatorch').as_posix()for x in(a.client/'heptatorch').rglob('*.py')}
 for name,w in cm.items():assert pin((a.client/'heptatorch'/name).read_bytes())==w
 q=dict(schema='heptatorch.ccbe2dd1.repeat-sum.new-native-application-config.v1',binding=item(a.binding),binding_schema=br['schema'],machine=item(a.machine),counts=COUNTS,original14_limits=br['original14_limits'],binding_input_count=len(br['checked_inputs']),image_content=br['image']['content'],imported_call_occurrences=27493,client=str(a.client),client_manifest=item(MANIFEST),persistent_root=str(a.persistent_root),limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),no_old_identity_replayed=True,completed_rank3_20062_preserved_and_not_replayed=True,new_remaining_repeat_cohorts=['rank4'],new_original_boundary_cohorts=['short','layout','long'])
 data=(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as f:assert f.write(data)==len(data);f.flush();os.fsync(f.fileno())
 assert a.output.read_bytes()==data and a.binding.read_bytes()==br_raw and a.machine.read_bytes()==mr_raw and MANIFEST.read_bytes()==cm_raw
 print(json.dumps(dict(status='PASS_COMPLETE_NEW_PHYSICAL_NATIVE_CONFIG_ONLY',configuration=item(a.output),native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
