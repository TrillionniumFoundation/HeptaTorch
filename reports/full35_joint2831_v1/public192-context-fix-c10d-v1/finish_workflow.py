#!/usr/bin/env python3
"""Freeze the two joint sources and bind the actual changed caller/workflow bytes."""
import hashlib,json
from pathlib import Path
ROOT=Path('/tmp/heptatorch-public192-context-fix-c10d-v1')
BASE=ROOT/'basis';OUT=ROOT/'candidate'
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return dict(bytes=len(x),sha256=sha(x))
def need(x,m):
 if not x:raise AssertionError(m)
workflow_path='.github/workflows/hia-full35-joint2831.yml'
old=(BASE/workflow_path).read_bytes()
edits=[
 ('            tools/ci/full35_joint2831_v1/README.md\n',
  '            tools/ci/full35_joint2831_v1/README.md\n            tools/ci/full35_joint2831_v1/consume_public192.py\n'),
 ('            tools/current_runtime/successor_image16_v1/resource_process_identity.py\n',
  '            tools/current_runtime/successor_image16_v1/public192_joint_context.py\n            tools/current_runtime/successor_image16_v1/resource_process_identity.py\n'),
]
new=old
for before,after in edits:
 a,b=before.encode(),after.encode();need(new.count(a)==1,'one sparse source addition');new=new.replace(a,b,1)
reverse=new
for before,after in reversed(edits):
 a,b=before.encode(),after.encode();need(reverse.count(b)==1,'one sparse source inverse');reverse=reverse.replace(b,a,1)
need(reverse==old,'entire original workflow bytes restored')
target=OUT/workflow_path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(new)
original_lock=(BASE/'tools/ci/full35_joint2831_v1/inputs.json').read_bytes()
old_value=json.loads(original_lock)
value=json.loads((OUT/'tools/ci/full35_joint2831_v1/inputs.json').read_bytes())
added=set(value['files'])-set(old_value['files'])
need(added=={'tools/current_runtime/successor_image16_v1/public192_joint_context.py',
             'tools/ci/full35_joint2831_v1/consume_public192.py'},'exact two new joint-only locked inputs')
for name in added:
 need(value['files'][name]==dict(pin((OUT/name).read_bytes()),mode=420),'new actual whole input pin')
changed={}
for name in (workflow_path,'tools/ci/full35_joint2831_v1/run.py'):
 raw=(OUT/name).read_bytes()
 row=dict(old_value['files'][name])
 row.update(pin(raw),git_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
 need(row['mode']==420,'unchanged original source mode')
 value['files'][name]=row
 changed[name]=dict(original=old_value['files'][name],derived=row)
derived_lock=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
(OUT/'tools/ci/full35_joint2831_v1/inputs.json').write_bytes(derived_lock)
restored=dict(value)
restored['files']={name:row for name,row in value['files'].items() if name not in added}
for name,row in changed.items():
 restored['files'][name]=row['original']
need({name for name in old_value['files'] if value['files'][name]!=old_value['files'][name]}==set(changed),
     'only the two already-proved changed actual source rows are rebound')
inverse=(json.dumps(restored,sort_keys=True,indent=2)+'\n').encode()
need(inverse==original_lock,'complete original lock bytes, field order and formatting restored')
start=new.index(b'          sparse-checkout: |\n')+len(b'          sparse-checkout: |\n')
stop=new.index(b'      - name:',start)
sparse=[line.strip().decode() for line in new[start:stop].splitlines() if line.strip()]
need(len(sparse)==len(set(sparse)) and set(value['files'])<=set(sparse),'every locked actual source explicitly checked out')
need('tools/ci/full35_joint2831_v1/execute.json' not in sparse,'no fabricated invocation marker input')
result=dict(status='PASS_COMPLETE_JOINT_CONTEXT_CALLER_LOCK_AND_WORKFLOW_INVERSES_ONLY',
 workflow=dict(original=pin(old),derived=pin(new),whole_file_inverse_exact=True,
  replacements=[dict(before=a,after=b,count=1) for a,b in edits],
  only_two_sparse_checkout_source_paths_added=True,
  schedule_dispatch_concurrency_permissions_timeouts_actions_and_failure_preservation_unchanged=True),
 lock=dict(original=pin(original_lock),derived=pin(derived_lock),whole_file_inverse_exact=True,
  added_locked_sources=sorted(added),original_files=len(old_value['files']),actual_files=len(value['files']),
  actual_changed_source_rows=changed,
  all_original_constants_and_qualification_denominators_unchanged=True),
 sparse_checkout_paths=sparse,actual_sources=set(value['files'])<=set(sparse),
 original_failed_run=50199727778,source33_will_execute_again_on_new_attempt=True,
 new_joint_attempt_started=False,native_executed=False,Torch_executed=False)
(ROOT/'integration-source-derivation.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','workflow','lock','new_joint_attempt_started')},sort_keys=True))
