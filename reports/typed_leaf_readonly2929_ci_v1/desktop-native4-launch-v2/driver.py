#!/usr/bin/env python3
"""Execute fresh original4 against frozen2925 and new2929 with an existing exact fixed reference prefix."""
import hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-readonly2929-native4-c10d-v2')
COLDROOT=Path('/tmp/heptatorch-readonly2929-cold-c10d-v1')
REPO=COLDROOT/'repository'
PREFIX=Path('/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix')
PYTHON=PREFIX/'bin/python3.12'
WHEEL=Path('/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl')
LOCK=REPO/'tools/ci/typed_leaf_readonly2929_v1/source-lock.json'
LOCK_SHA='736b8599e3366ec1be498288be59b01db539ede9b6b4e677fd95d31b3ff23bb9'
BINARY=dict(bytes=11091968,sha256='0d39b98bde04c78ac156ab3a6e8d3a759eb45639618261b8ce1775911187029d')
BINDING=dict(bytes=8651,sha256='c5bc2c7685537f78d82f2a09282b1c4c764de05e5697babed0cda2cb697de8f2')
NATIVE_RUN=dict(bytes=6121,sha256='7b28e7659878330ac9078ac3645e162b00f9c3385d158e6456cb31548c8ff287')
def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    path=Path(path);before=path.stat()
    with path.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns),'entire stable input')
    return dict(bytes=before.st_size,sha256=digest)
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load(path,label,expected):
    need(pin(path)==expected,'whole exact producer '+str(path))
    spec=importlib.util.spec_from_file_location(label,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==expected,'whole imported producer remains unchanged')
    return module
need(__debug__and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
ROOT.mkdir(parents=True,exist_ok=False)
FENCE_RAW="{\n  \"audit_recorded\": true,\n  \"business_effects_reverted\": false,\n  \"created_unix_ms\": 1797547213531,\n  \"current_process_quiescence_verified\": false,\n  \"directory_identity\": {\n    \"device\": 2050,\n    \"inode\": 17335003,\n    \"uid\": 1000\n  },\n  \"fence_bytes\": 820,\n  \"fence_sha256\": \"b8383308ed94cdc344b3394639a8a96d558b97b2e8bd7d238ff02d61b8781759\",\n  \"future_original_launch_fenced\": true,\n  \"historical_execution_outcome\": \"unknown\",\n  \"job_dir\": \"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a2861d10db-774e-338e\",\n  \"job_id\": \"1a2861d10db-774e-338e\",\n  \"launch_lock_identity\": {\n    \"device\": 2050,\n    \"inode\": 17335004,\n    \"uid\": 1000\n  },\n  \"old_start_helper_sha256\": \"b4a01e3fb1f7f24b174948d804dab7857e339900d36f29436e1023750166c2ec\",\n  \"original_request_must_not_be_replayed\": true,\n  \"request_digest\": \"a8cf02f8143f3e86f66b7c8d2d80679dd11b9ac370fbbae9150a4c6a7eeec140\",\n  \"retirement_observed_unix_ms\": 1797547213579,\n  \"retirement_publication_confirmed\": true,\n  \"reused_retirement\": false,\n  \"schema\": \"hepta.process-retire-unobserved-result.v1\",\n  \"state\": \"retired_unobserved\",\n  \"unit\": \"hepta-runtime-job-1a2861d10db-774e-338e\"\n}"
fence=json.loads(FENCE_RAW)
need(fence['state']=='retired_unobserved'and fence['future_original_launch_fenced']and fence['retirement_publication_confirmed']
     and fence['job_id']=='1a2861d10db-774e-338e'and fence['request_digest']=='a8cf02f8143f3e86f66b7c8d2d80679dd11b9ac370fbbae9150a4c6a7eeec140'
     and fence['historical_execution_outcome']=='unknown'and fence['original_request_must_not_be_replayed'],'official immutable original future-launch fence with historical UNKNOWN retained')
(ROOT/'previous-launch-retirement.raw.json').write_text(FENCE_RAW)
save(ROOT/'independent-execution-scope.json',dict(new_root=str(ROOT),original_job_id=fence['job_id'],historical_execution_outcome='unknown',original_request_replayed=False,new_completed_installation_prefix=str(PREFIX),all_original_four_case_assertions_unchanged=True))
need(pin(LOCK)['sha256']==LOCK_SHA,'whole fixed85 source lock')
PINS=json.loads(LOCK.read_bytes())['files']
before={name:pin(REPO/name)for name in PINS};need(before==PINS,'all original85 sources')
need(pin(PYTHON)==dict(bytes=8020928,sha256='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f')
     and pin(WHEEL)==dict(bytes=209530490,sha256='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'),'entire fixed interpreter and official wheel')
reference_inputs={str(PYTHON):pin(PYTHON),str(WHEEL):pin(WHEEL)}
for path,expected in [(PREFIX.parent/'result.json',dict(bytes=1359,sha256='e04fff502ed8b102ace71a6b6a32dee7ab7adea70e25da50d25059e20a324270')),(PREFIX.parent/'environment-bootstrap-admission/report.json',dict(bytes=10304,sha256='bab2890b7d8d770cd3df464023b918191764561affbff968c74dbcd1bf5b63c3'))]:
    need(pin(path)==expected,'whole successful fixed system-base installation report')
    reference_inputs[str(path)]=expected
save(ROOT/'source-inputs-before.json',before);save(ROOT/'reference-inputs-before.json',reference_inputs)
CAPTURE='tools/current_runtime/typed_leaf_general2912_v1/build.py'
COORDINATOR='tools/ci/typed_leaf_readonly2929_v1/run.py'
capture=load(REPO/CAPTURE,'readonly2929_original_process_capture',PINS[CAPTURE])
coordinator=load(REPO/COORDINATOR,'readonly2929_exact_published_source_gate',PINS[COORDINATOR])
save(ROOT/'complete-observer-source-inverse.json',coordinator.observer_inverse(REPO))
build=COLDROOT/'build/cold2929';old=COLDROOT/'build/cold2925'
binding_path=REPO/'tests/typed_leaf_readonly2929_generated_v1/binding.py'
native_path=REPO/'tests/typed_leaf_readonly2929_generated_v1/run-native.py'
reader=load(binding_path,'readonly2929_actual_complete_reader',BINDING)
need(pin(native_path)==NATIVE_RUN and pin(build/'native/heptatorch')==BINARY,'whole actual new image and native supervisor')
bound=reader.bind(build/'build.json',build/'native/heptatorch');save(ROOT/'complete-build-binding-before.json',bound)
need(bound['functions']==2929 and bound['objects']==55 and bound['native_processes']==56
     and bound['complete_outer_build']['inputs']==17 and bound['complete_outer_build']['all_three_outer_processes_read_completely'],'all actual55 objects and17/3 outer build')
fixture=REPO/'tests/typed_leaf_general_rank4_v1/fixture/general-rank4.py'
flags=['/usr/bin/python3.12','-I','-S','-B'];terminals=[];error=None;result=None
try:
    terminals.append(capture.run([*flags,str(REPO/'tests/typed_leaf_general_rank4_v1/reference.py'),
      '--python',str(PYTHON),'--wheel',str(WHEEL),'--fixture',str(fixture),
      '--basis',str(REPO/'tests/typed_leaf_general_rank4_v1/basis-five-active4.py'),
      '--source-admission',str(REPO/'tests/typed_leaf_general_rank4_v1/source-admission.json'),
      '--output',str(ROOT/'reference4')],ROOT/'processes/01-original-fresh-reference4',1200))
    reference=json.loads((ROOT/'reference4/qualification.json').read_bytes())
    need(reference['status']=='PASS_FRESH_GENERAL_RANK4_COMPLETE_THREE_LOADED_TORCH_REFERENCE'
         and reference['cases']==4 and reference['backward_calls']==12 and reference['exact_observer_inverse']
         and reference['all_four_helper_pins']and reference['actual_Torch_executed'],'complete original fresh4 reference')
    expected_error=None
    try:
        capture.run([*flags,str(REPO/'tests/typed_leaf_general_rank4_v1/run-native.py'),
          '--build',str(old),'--fixture',str(fixture),'--reference',str(ROOT/'reference4/actual/report.json'),
          '--binding',str(REPO/'tests/typed_leaf_general2912_v1/binding.py'),'--output',str(ROOT/'baseline2925')],
          ROOT/'processes/02-frozen2925-original-readonly-failure',1200)
    except BaseException:
        expected_error=traceback.format_exc()
        save(ROOT/'baseline-original-supervisor-failure.json',dict(status='ORIGINAL_BASELINE_EXIT1_PRESERVED',traceback=expected_error))
    need(expected_error is not None,'frozen baseline must retain its original readonly failure')
    terminals.append(capture.run([*flags,str(REPO/'tools/ci/typed_leaf_readonly2929_v1/verify_expected_failure.py'),
      '--baseline-output',str(ROOT/'baseline2925'),'--supervisor-process',str(ROOT/'processes/02-frozen2925-original-readonly-failure'),
      '--build',str(old),'--binding',str(REPO/'tests/typed_leaf_general2912_v1/binding.py'),
      '--output',str(ROOT/'baseline-failure-readback.json')],ROOT/'processes/03-complete-failure-readback',1200))
    failure=json.loads((ROOT/'baseline-failure-readback.json').read_bytes())
    need(failure['status']=='PASS_EXACT_FROZEN2925_FAILURE_REPRODUCTION_AND_COMPLETE_RAW_READBACK'
         and failure['baseline_numerical_qualified']is False and failure['parent_failure_not_relabelled'],'whole original failure preserved')
    terminals.append(capture.run([*flags,str(native_path),'--build',str(build),'--fixture',str(fixture),
      '--reference',str(ROOT/'reference4/actual/report.json'),'--binding',str(binding_path),'--output',str(ROOT/'candidate2929')],
      ROOT/'processes/04-actual2929-original-complete4',1200))
    candidate=json.loads((ROOT/'candidate2929/qualification.json').read_bytes())
    need(candidate['status']=='PASS_ACTUAL2929_GENERAL_RANK4_COMPLETE_NATIVE_PREDICATES'
         and candidate['cases']==4 and candidate['layout_dtype_pairs']==2 and candidate['backward_calls']==12
         and candidate['actual_native_executed']and candidate['all_owner_gzip_crc_and_EOF']
         and candidate['original_observer_assertions_preserved']and candidate['complete_build_binding_before_after_identical'],
         'all original numerical Version physical Storage readonly Owner held and release predicates')
    result=dict(status='PASS_DESKTOP2929_COMPLETE_ORIGINAL_GENERAL4_AND_EXACT2925_FAILURE',
       native=BINARY,source_sha256=bound['source_sha256'],functions=2929,objects=55,native_build_processes=56,
       outer_inputs=17,outer_processes=3,cases=4,backward_calls=12,frames=candidate['frames'],
       owner_observations=candidate['owner_observations'],all_unique_owner_bytes_read=candidate['all_unique_owner_bytes_read'],
       reference_qualification=reference,candidate_qualification=candidate,complete_baseline_failure_readback=failure,
       complete_returned_terminals=terminals,original_fixture_and_helpers_unchanged=True,
       complete_original_assertions_preserved=True,new_reference_executed=True,existing_fixed_prefix_reused=True,
       fresh_environment_installation_claimed=False,complete_private17467_claimed=False,
       inherited876_still_required_on_this_ELF=True,hosted_qualification_transferred=False,
       old_lost_raw_reconstructed=False,full_PyTorch_rewrite_complete=False)
except BaseException:
    error=traceback.format_exc();save(ROOT/'failure.json',dict(status='FAIL_DESKTOP2929_GENERAL4_RETAINED',error=error,complete_returned_terminals=terminals));raise
finally:
    after={name:pin(REPO/name)for name in PINS};save(ROOT/'source-inputs-after.json',after)
    after_refs={name:pin(name)for name in reference_inputs};save(ROOT/'reference-inputs-after.json',after_refs)
    final=reader.bind(build/'build.json',build/'native/heptatorch');save(ROOT/'complete-build-binding-after.json',final)
    need(after==before and after_refs==reference_inputs and final==bound,'whole immutable source/reference/cold before and after')
if error is None:
    result['complete_source_reference_build_before_after']=True
    save(ROOT/'qualification.json',result)
    print(json.dumps({key:result[key]for key in('status','native','source_sha256','cases','backward_calls','frames','owner_observations','all_unique_owner_bytes_read')},sort_keys=True),flush=True)
