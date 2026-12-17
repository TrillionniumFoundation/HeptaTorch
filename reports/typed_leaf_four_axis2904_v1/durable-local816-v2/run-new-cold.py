"""A new durable local cold identity; never resume or relabel session19713."""
import hashlib,importlib.util,json,shutil,sys
from pathlib import Path
REPO=Path('/workspace/scratch/c10d27f434b9/four-axis2904-public-ci-v1/repo')
OUT=Path('/workspace/scratch/c10d27f434b9/four-axis2904-local816-v2')
LOCK='5d054cfb6eda34c3b35de82eae9ddec3dc2349d90a91a6a3f436fd59c4d0d079'
def pin(p):
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2,sort_keys=True);f.write('\n')
def load(name,digest,label):
 p=REPO/name;assert pin(p)['sha256']==digest
 sp=importlib.util.spec_from_file_location(label,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 assert pin(p)['sha256']==digest
 return m
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert not OUT.exists() and shutil.disk_usage(OUT.parent).free>=1<<30
OUT.mkdir()
lockpath=REPO/'tools/ci/typed_leaf_four_axis2904_v1/source-lock.json'
assert pin(lockpath)['sha256']==LOCK
lock=json.loads(lockpath.read_bytes())
pipeline=load('tools/ci/typed_leaf_four_axis2904_v1/run.py','4b32c4dc4565fbbe8c146eaad2e044dbf83be9559d687d6fc3bbe16625500778','durable2904_source_custodian')
before=pipeline.census(REPO,lock['files']);save(OUT/'source-inputs-before.json',before)
builder=load('tools/current_runtime/typed_leaf_four_axis2895_v1/build.py','b3fc2d17aa82553a547d3a0c0d36726a6785444ebbb821f2f296d31962129729','durable2904_full_process_capture')
cold=REPO/'tools/ci/typed_leaf_four_axis2904_v1/cold.py'
assert pin(cold)==dict(bytes=16838,sha256='a59a1680412ff9fdc9c549c0330499d9498d8c2fd46297570ba518dd011f8bea')
save(OUT/'task-identity.json',dict(new_independent_local_task='four-axis2904-local816-v2',
 prior_local_session=19713,prior_local_session_terminal='UNKNOWN',prior_local_session_restarted=False,
 hosted_run=50126712442,hosted_run_restarted=False,selected_fresh_cold=True,
 output_on_durable_workspace=True))
terminal=builder.run([sys.executable,'-I','-S','-B',str(cold),'--repository',str(REPO),
 '--capsule',str(REPO/'artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz'),
 '--output',str(OUT/'build')],OUT/'cold-process',9000)
report=json.loads((OUT/'build/report.json').read_bytes())
assert report['status']=='PASS_PUBLIC_SOURCE_CHAIN_AND_ONE_ACTUAL2904_COLD_BUILD'
binder=load('tests/typed_leaf_four_axis2895_v1/binding.py','9b5039fc8307ed8f6d407cc3b23502c22355ef6ffe2ca8a49fac2abe94af23d2','durable2904_complete_binding')
binding=binder.bind(OUT/'build/cold/build.json',OUT/'build/cold/native/heptatorch')
pipeline.complete_profile(binding);save(OUT/'complete-new-cold-binding.json',binding)
after=pipeline.census(REPO,lock['files']);save(OUT/'source-inputs-after.json',after)
assert before==after and pin(lockpath)['sha256']==LOCK
result=dict(status='PASS_NEW_DURABLE_LOCAL2904_COLD_ONLY',source_sha256=binding['source_sha256'],
 native_sha256=binding['native_sha256'],functions=2904,objects=55,native_processes=56,outer_inputs=17,
 complete_cold_binding=pin(OUT/'complete-new-cold-binding.json'),outer_terminal=terminal,
 independent_new_process_identity=True,old_session19713_still_UNKNOWN=True,
 new_HIA_application_cases_executed=0,prior_numerical_qualification_transferred=False)
save(OUT/'cold-qualification.json',result)
print(json.dumps({k:result[k]for k in ['status','source_sha256','native_sha256','objects','native_processes','outer_inputs']}),flush=True)
