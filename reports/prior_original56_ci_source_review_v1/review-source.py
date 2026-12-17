import hashlib,importlib.util,json
from pathlib import Path
out=Path('/dev/shm/heptatorch-prior-ci-source-reviews-c10d-v1')
out.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
r=Path('/dev/shm/heptatorch-hole2895-original56-ci-v1/repository-v2')
path=r/'tools/ci/typed_leaf_hole2895_original56_v1/run.py';raw=path.read_bytes()
assert len(raw)==17637 and sha(raw)=='460eb6951666ccc31c6cf3658ab9be4976db7b8e9cb54ffe8d2ab111e63c1664'
spec=importlib.util.spec_from_file_location('only_independent_source_review_no_main',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
lp=r/'tools/ci/typed_leaf_hole2895_original56_v1/source-lock.json';lraw=lp.read_bytes();lock=json.loads(lraw)
assert len(lock['files'])==85
before=m.census(r,lock['files']);proof=m.complete_inverses(r,lock['files']);after=m.census(r,lock['files'])
assert before==after and path.read_bytes()==raw and lp.read_bytes()==lraw
report={'schema':'heptatorch.prior.independent-original56-ci-source-review.v1','status':'PASS_COMPLETE_FIXED_SOURCE_INVERSE_REVIEW_ONLY','coordinator':{'bytes':len(raw),'sha256':sha(raw)},'source_lock':{'bytes':len(lraw),'sha256':sha(lraw)},'fixed_files':85,'complete_source_inverse_reader_result':proof,'before_after_all85_exact':True,'manual_review':{'single_original_parent_cold_and_hole4_pipeline_retained':True,'entire_original32_fixture_sha256':'cf7571bb7af5bebd3efc20859b1e4caeca2af0dcc7f215ea835f25330aae3d9c','entire_original24_fixture_sha256':'8428b695d0102fa3d44da06d8ce3ede1471b30a2a58223c531f402ff5f461f3a','original_population_deadlines_seconds':900,'complete_original55_object_reader_before_after':True,'full_owner_CAS_population_and_SHA_size_CRC_EOF_readers_retained':True,'four_original_helper_pins_and_original24_derived_cases_pin_retained':True,'full17467_private_custody_not_claimed':True,'earlier_unknown_or_lost_numerical_runs_not_relabelled':True,'blocking_source_interface_findings':[]},'native_executed':False,'Torch_executed':False,'numerical_qualification_transferred':False,'full_pytorch_rewrite_complete':False}
(out/'original56-review.json').write_bytes(encoded(report))
r7=Path('/dev/shm/heptatorch-resource7-ci-c10d-v2/producer/tools/ci/original7_image16_v1')
expected={'run.py':(23550,'2c99eac15e9734b1b2a084ba1f370f51bb1014c546049cb5f6ef576f7adda827'),'inputs.json':(None,'323d8309fc5357452e1e45631cf2778b295cd839c431502ad1f9fb8cf0b3b92c'),'preserve.py':(6556,'7a78148bb3d0d56579a78c8e572eecca440dce7f719452e98dd543d9ca652899')}
rows={};files={}
for name,(size,digest) in expected.items():
 b=(r7/name).read_bytes();assert sha(b)==digest and (size is None or len(b)==size)
 rows[name]={'bytes':len(b),'sha256':sha(b)};files[name]=b
contract=json.loads(files['inputs.json'])
assert set(contract['checkout_files']).isdisjoint(contract['seed_build_files'])
assert contract['fixed_seed']['source_files']==558 and contract['fixed_seed']['archive_members']==559 and contract['fixed_seed']['source_bytes']==10335306
assert contract['original_process_budget_seconds']==7200 and contract['original_free_space_floor_bytes']==20*(1<<30) and contract['separate_execution_reserve_bytes']==2*(1<<30)
assert contract['checkout_files']['tools/current_runtime/successor_image16_v1/run_resource7.py']['sha256']=='bd0582c4ccf8831a173f6c76d2ee0bd3a01bc56a47b9ce4add3b70bab67c3b60'
assert contract['checkout_files']['tools/current_runtime/successor_image16_v1/source_inverse.py']['bytes']==3375
assert contract['seed_build_files']['tools/current_runtime/successor_image16_v1/profile.py']['sha256']=='e30207999a915ceec75f6447ccf93ac5af21799fa6f321538d3bd31259b98b02'
for name,b in files.items():assert (r7/name).read_bytes()==b
report7={'schema':'heptatorch.prior.independent-original7-ci-interface-review.v1','status':'NO_BLOCKING_FIXED_SOURCE_INTERFACE_FINDING','complete_inputs_read':rows,'explicit_checkout_files':len(contract['checkout_files']),'explicit_seed_build_files':len(contract['seed_build_files']),'manual_review':{'complete558_seed_kept_separate_from_build_repository':True,'seed3174_and_build3375_source_inverse_not_silently_substituted':True,'four_fresh_tool_processes_before_selecting_only_original_parent63ccc':True,'two_independent54_unit_application_cold_builds_required':True,'full168_artifact_pair_and110_native6outer14_inputs_required':True,'original18520_runner_all37_and24_source_obligations_preserved':True,'candidate_full_source_paths_consumed_from_preparation_not_assumed_build_repo':True,'original7_and_three_worker_suites_preserved':True,'whole_v5_observer_consumer_and_profile_pins_required':True,'original20GiB_floor_plus2GiB_reserve':True,'application_execution_unknown_is_not_reported_false_after_launch':True,'all_before_after_inputs_and_complete_archive_member_SHA_mode_CRC_EOF_required':True,'blocking_source_interface_findings':[]},'source_plan_or_native_jobs_started_by_reviewer':False,'native_executed':False,'Torch_executed':False,'full_original35_qualified':False,'full_pytorch_rewrite_complete':False}
(out/'original7-review.json').write_bytes(encoded(report7))
print(json.dumps({'original56_status':report['status'],'original56_fixed_files':85,'original7_status':report7['status'],'native_executed':False,'Torch_executed':False},sort_keys=True))
