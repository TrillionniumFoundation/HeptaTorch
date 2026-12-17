#!/usr/bin/env python3
import hashlib,json,pathlib,shutil,stat
ROOT=pathlib.Path('/dev/shm/heptatorch-four-axis2904-original56-c10d-v1');REPO=pathlib.Path('/dev/shm/heptatorch-four-axis-leaf2895-c10d-v2/repo')
def pin(p):
 with p.open('rb')as f:return {'bytes':p.stat().st_size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
before=json.loads((ROOT/'source-inputs-before.json').read_bytes());assert before==json.loads((ROOT/'source-inputs-after.json').read_bytes())and len(before)==25
rows=[]
for name,want in before.items():
 p=REPO/name;assert pin(p)==want;target=ROOT/'complete-source-inputs'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);target.chmod(stat.S_IMODE(p.stat().st_mode));assert pin(p)==want==pin(target);rows.append({'path':name,**want,'mode':stat.S_IMODE(p.stat().st_mode)})
coordinator=REPO/'tests/typed_leaf_four_axis2895_v1/run-inherited56.py';target=ROOT/'complete-source-inputs/tests/typed_leaf_four_axis2895_v1/run-inherited56.py';shutil.copyfile(coordinator,target);target.chmod(stat.S_IMODE(coordinator.stat().st_mode));assert pin(target)==pin(coordinator)
(ROOT/'complete-source-inputs.json').write_text(json.dumps({'sources':rows,'coordinator':pin(coordinator),'all_original_source_bytes_retained':True},indent=2,sort_keys=True)+'\n')
q=json.loads((ROOT/'qualification.json').read_bytes());assert q['status']=='PASS_ACTUAL2904_COMPLETE_ORIGINAL32_AND24'and q['cases']==56 and q['owner_observations']==8904
print(json.dumps({'status':'PASS_COMPLETE_SOURCE_AND_ACTUAL56_CHECKPOINT_PREPARATION','sources':len(rows),'cases':q['cases']}))
