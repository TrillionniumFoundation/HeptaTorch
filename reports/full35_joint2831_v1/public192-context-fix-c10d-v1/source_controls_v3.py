#!/usr/bin/env python3
"""Execute real source contexts and constructor inverses; zero native/Torch cases."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys
import types

ROOT=Path('/tmp/heptatorch-public192-context-fix-c10d-v1')
BASE=ROOT/'basis'
CANDIDATE=ROOT/'candidate'
FIXED_ORIGINAL=Path('/workspace/scratch/c10d27f434b9/build-integration-recovery-v8/original33-execution-source-projection-v1/original')
OUT=ROOT/'source-controls-v3'
EXTRA='tools/current_runtime/successor_image16_v1/'
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,name):
    raw=path.read_bytes();module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o644)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'explicit isolated source controls')
OUT.mkdir(exist_ok=False)
newpath=CANDIDATE/(EXTRA+'public192_joint_context.py')
new=load(newpath,'complete_new_public192_context')
old=load(BASE/(EXTRA+'public192_context.py'),'complete_original_public192_context')
need(pin(newpath.read_bytes())==dict(bytes=17599,sha256='7ac94af53c08b9b4a17dc5e5cc6c9ce6493c8a59abcb6696b3cdb431ceaa105d'),'actual frozen candidate context')
need(new.FILES==old.FILES and new.ORIGINAL_READER==old.ORIGINAL_READER,'all original pins unchanged')
raws={}
for name,expected in new.FILES.items():
    path=FIXED_ORIGINAL/'tests/public_f64_logical'/name
    raw=path.read_bytes();need(sha(raw)==expected,'exact complete original file '+name);raws[name]=raw
observer=(FIXED_ORIGINAL/new.READER).read_bytes()
need(sha(observer)==new.ORIGINAL_READER,'complete original frozen-reader producer')
fixture=OUT/'actual-source-fixture'
for name,raw in raws.items():write(fixture/'tests/public_f64_logical'/name,raw)
write(fixture/new.READER,observer)
legacy_raw=(FIXED_ORIGINAL/'tests/f64_view/legacy_integration.py').read_bytes()
need(pin(legacy_raw)==dict(bytes=17348,sha256='8afa57a73ae95a99d7e1ee59e7f181d63a36ec4746b810d4f8a02ed45cde9373'),'complete original source-derivation dependency')
write(fixture/'tests/f64_view/legacy_integration.py',legacy_raw)
fixed_original=OUT/'separate-original-source'
for name,raw in raws.items():write(fixed_original/'tests/public_f64_logical'/name,raw)
write(fixed_original/new.READER,observer)
context_result=new.verify(fixture,new.Inputs())
need(context_result['status']=='PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY','real unchanged nine-source context')
write(OUT/'canonical-context-report.json',encoded(context_result))
controls=[dict(name='all-nine-real-original-files-enter-and-exit',passed=True,actual_context_entered=True)]
# The actual new constructor is emitted by the published complete source adapter.
support={
 'joint_standard_process_sources.py':'1e55729d057cc666f14c99a0301ac856801bd50f7414bbc2960b5bb183c5a785',
 'joint_capture_domains.py':'75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a',
 'full35_standard_process_sources.py':'7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666',
 'full35_standard_process_identity.py':'2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb',
 'resource_process_identity.py':'e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b',
}
for name,digest in support.items():
    raw=(BASE/EXTRA/name).read_bytes();need(sha(raw)==digest,'whole original identity helper '+name)
    write(fixture/EXTRA/name,raw)
rewrite_path='tools/current_runtime/canonical972_admission/metadata/rewrite.py'
rewrite_raw=(BASE/rewrite_path).read_bytes()
need(sha(rewrite_raw)=='0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df','complete original whole-source transformer')
write(fixture/rewrite_path,rewrite_raw)
joint=load(fixture/EXTRA/'joint_standard_process_sources.py','actual_published_joint_constructor_source')
domains=load(fixture/EXTRA/'joint_capture_domains.py','actual_published_joint_capture_domain')
rewrite=load(fixture/rewrite_path,'actual_original_full_source_rewrite')
policy=domains.make_policy(fixture,
    f64_transport=OUT/'explicit-F64-transports',f64_capture=OUT/'explicit-F64-captures',
    full35_transport=OUT/'explicit-full35-transports',full35_capture=OUT/'explicit-full35-captures')
policy_path=fixture/EXTRA/'joint-capture-policy.json'
policy_raw=domains.encoded(policy);write(policy_path,policy_raw)
profile=dict(functions=2831,units=54,
    source_sha256='b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963',
    native_sha256='adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15')
relative='tests/public_f64_logical/native.py'
derived,stage=joint.derive(raws['native.py'],relative,rewrite,profile=profile,
    identity_path=fixture/EXTRA/'full35_standard_process_identity.py',
    policy_path=policy_path,policy_sha256=sha(policy_raw))
need(joint.inverse_stage(derived,stage)==raws['native.py'],'complete actual standard constructor inverse')
write(fixture/relative,derived);write(OUT/'actual-joint-native-stage.json',encoded(stage))
write(OUT/'actual-joint-native.py',derived)
bindings=[]
def restore(relative_name,actual,bind):
    need(relative_name==relative,'only this explicitly derived source differs in this source-only control')
    for name,digest in support.items():bind(fixture/EXTRA/name,digest)
    bind(fixture/rewrite_path,sha(rewrite_raw));bind(policy_path,sha(policy_raw))
    original=bind(fixed_original/relative,new.FILES['native.py'])
    need(actual==derived,'actual complete generated native source')
    need(joint.inverse_stage(actual,stage)==original,'every original byte and order recovered')
    regenerated,reproof=joint.derive(original,relative,rewrite,profile=profile,
        identity_path=fixture/EXTRA/'full35_standard_process_identity.py',
        policy_path=policy_path,policy_sha256=sha(policy_raw))
    need(regenerated==actual and encoded(reproof)==encoded(stage),'complete actual whole-file proof regenerated')
    proof=dict(schema='heptatorch.canonical-current-observer-inverse.v1',
        original_sha256=sha(original),derived_sha256=sha(actual),
        whole_file_inverse_exact=True,stages=1,derivations_sha256=sha(encoded(stage)),
        native_execution_performed=False,historical_PASS_transferred=False)
    bindings.append(dict(relative=relative_name,actual=pin(actual),original=pin(original),proof=proof))
    return original,proof
# First reproduce the original failure with the exact old full context.
try:
    old.verify(fixture,old.Inputs(),restore)
except ValueError as exc:
    need('whole pinned source:' in str(exc) and str(fixture/relative) in str(exc),'exact old pinned-source failure reproduced')
    write(OUT/'original-failure-reproduction.json',encoded(dict(
        status='FAIL_ORIGINAL_CONTEXT_ON_ACTUAL_DERIVED_NATIVE_SOURCE',
        error=repr(exc),actual_native=pin(derived),fixed_historical_native=pin(raws['native.py']),
        numerical_cases=0,native_executed=False,Torch_executed=False)))
else:raise AssertionError('old public192 context unexpectedly accepted new native source')
new_inputs=new.Inputs();actual_result=new.verify(fixture,new_inputs,restore);new_inputs.recheck()
need(actual_result['status']=='PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY'
     and actual_result['original_context_entered'] is True and actual_result['original_context_exited'] is True,
     'entire actual source context enters and exits')
native_path=str(fixture/relative)
need(new_inputs.records[native_path]['sha256']==sha(derived),'physical ledger holds actual complete native bytes')
need(actual_result['actual_repo_module_executions'][native_path]==pin(derived),'actual imported native module uses actual whole source')
views=[row for row in actual_result['entered_historical_reader_input_calls'] if row['path']==native_path]
need(len(views)==1 and views[0]['actual_physical_input']==pin(derived)
     and views[0]['returned_historical_source']==pin(raws['native.py'])
     and views[0]['whole_source_inverse_required'] is True,'one explicit native historical view')
need(actual_result['source_inverse_proofs'][relative]['actual']==pin(derived)
     and actual_result['source_inverse_proofs'][relative]['original']==pin(raws['native.py']),
     'complete source inverse is retained in the actual result')
write(OUT/'actual-joint-context-report.json',encoded(dict(actual_result,inputs=new_inputs.records,
    scope='REAL_ORIGINAL_NINE_SOURCES_WITH_PUBLISHED_JOINT_CONSTRUCTOR_SOURCE_CONTROL_ONLY',
    original33_source_gate_executed_here=False,actual_failed_hosted_candidate_reused=False)))
controls.append(dict(name='real-published-joint-constructor-whole-inverse-enters-original-context',
    passed=True,actual_context_entered=True,physical_native=pin(derived),
    historical_native=pin(raws['native.py'])))
def rejected(name,action):
    try:action()
    except (AssertionError,ValueError,RuntimeError,KeyError) as exc:
        controls.append(dict(name=name,rejected=True,error=repr(exc)))
    else:raise AssertionError('source mutation accepted: '+name)
rejected('missing-whole-inverse-callback',lambda:new.verify(fixture,new.Inputs()))
def mutate_proof(**changes):
    def call(relative_name,actual,bind):
        original,proof=restore(relative_name,actual,bind)
        return original,dict(proof,**changes)
    return call
for name,change in [
    ('false-whole-inverse',dict(whole_file_inverse_exact=False)),
    ('integer-is-not-complete-inverse-bool',dict(whole_file_inverse_exact=1)),
    ('wrong-entire-derived-source-sha',dict(derived_sha256='0'*64)),
    ('wrong-entire-original-source-sha',dict(original_sha256='0'*64)),
    ('historical-pass-transfer-is-refused',dict(historical_PASS_transferred=True)),
    ('native-executed-proof-is-refused',dict(native_execution_performed=True)),
]:
    rejected(name,lambda change=change:new.verify(fixture,new.Inputs(),mutate_proof(**change)))
def truncated_original(relative_name,actual,bind):
    original,proof=restore(relative_name,actual,bind)
    return original[:-1],proof
rejected('truncated-complete-original-source',lambda:new.verify(fixture,new.Inputs(),truncated_original))
path=fixture/relative
try:
    path.write_bytes(derived+b'\n')
    rejected('changed-actual-native-after-complete-derivation',lambda:new.verify(fixture,new.Inputs(),restore))
finally:path.write_bytes(derived);path.chmod(0o644)
case_path=fixture/'tests/public_f64_logical/cases.py'
try:
    case_path.write_bytes(raws['cases.py']+b'\n')
    rejected('changed-original-cases-not-covered-by-native-inverse',lambda:new.verify(fixture,new.Inputs(),restore))
finally:case_path.write_bytes(raws['cases.py']);case_path.chmod(0o644)
track=new.TrackingInputs(new.Inputs())
view=new.HistoricalReaderInputs(track,fixture,{**raws,'native.py':derived},raws,
    lambda rel,actual,expected:restore(rel,actual,track.bind)[0])
rejected('wrong-requested-pin-is-not-rewritten',lambda:view.bind(path,'0'*64))
need(view.bind(path)==derived,'unpinned reads remain the complete actual physical source')
controls.append(dict(name='unpinned-module-source-read-never-becomes-historical',passed=True))
# A source that changes after the bridge snapshots cannot use an old byte view.
try:
    path.write_bytes(derived.replace(b'original35',b'original36',1))
    rejected('view-never-hides-physical-source-mutation',lambda:view.bind(path,new.FILES['native.py']))
finally:path.write_bytes(derived);path.chmod(0o644)
# Keep every copied original input unchanged at the end; only the explicit
# independent control native source differs and its complete inverse is fixed.
for name,raw in raws.items():
    need((fixture/'tests/public_f64_logical'/name).read_bytes()==(derived if name=='native.py' else raw),
         'all source-control inputs unchanged at completion')
need((fixture/new.READER).read_bytes()==observer,'whole original frozen_reader producer unchanged')

# Exercise the exact current2831 two-edit reader and real unchanged runtime
# restore_observer API as well. This is an explicit source-only control
# configuration; it carries no old source33/physical/native qualification.
projection=FIXED_ORIGINAL.parent/'candidate'
current=OUT/'current2831-source-fixture'
current_original=OUT/'current2831-separate-original'
for name,raw in raws.items():
    write(current/'tests/public_f64_logical'/name,raw)
    write(current_original/'tests/public_f64_logical'/name,raw)
write(current/new.READER,observer);write(current_original/new.READER,observer)
write(current/'tests/f64_view/legacy_integration.py',legacy_raw)
write(current_original/'tests/f64_view/legacy_integration.py',legacy_raw)
for name,digest in support.items():write(current/EXTRA/name,(BASE/EXTRA/name).read_bytes())
write(current/rewrite_path,rewrite_raw)
current_policy=domains.make_policy(current,
    f64_transport=OUT/'current-F64-transports',f64_capture=OUT/'current-F64-captures',
    full35_transport=OUT/'current-full35-transports',full35_capture=OUT/'current-full35-captures')
current_policy_path=current/EXTRA/'joint-capture-policy.json'
current_policy_raw=domains.encoded(current_policy);write(current_policy_path,current_policy_raw)
current_native,current_native_stage=joint.derive(raws['native.py'],relative,rewrite,profile=profile,
    identity_path=current/EXTRA/'full35_standard_process_identity.py',
    policy_path=current_policy_path,policy_sha256=sha(current_policy_raw))
write(current/relative,current_native)
prefix='tools/current_runtime/successor_admission/'
old_records=json.loads((projection/prefix/'derivations.json').read_bytes())
current_records=dict(old_records,files=dict(old_records['files']))
targets=[new.READER,'tests/public_f64_logical/derive736.py',
         'tests/public_f64_logical/run736.py','tests/public_f64_logical/qualify736.py']
for rel in targets:
    body=(projection/rel).read_bytes()
    row=current_records['files'][rel]
    need(sha(body)==row['derived_sha256'],'whole published current2831 source subject '+rel)
    reverse=body
    for stage0 in reversed(row['stages']):
        reverse=joint.inverse_stage(reverse,stage0)
    need(reverse==(current_original/rel).read_bytes(),'complete current2831 original subject inverse '+rel)
    write(current/rel,body)
current_records['files'][relative]=dict(original_sha256=sha(raws['native.py']),
    derived_sha256=sha(current_native),stages=[current_native_stage])
inventory=(projection/prefix/'original-inputs.json').read_bytes()
need(sha(inventory)=='a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78',
     'complete unchanged original205 inventory')
runtime_raw=(projection/prefix/'runtime.py').read_bytes()
write(current/prefix/'runtime.py',runtime_raw)
write(current/prefix/'original-inputs.json',inventory)
write(current/prefix/'derivations.json',encoded(current_records))
write(current/prefix/'actual-profile.json',encoded(profile))
runtime=load(current/prefix/'runtime.py','actual_unchanged_runtime_for_source_context_control')
component_rows={str(current_original/rel):sha((current_original/rel).read_bytes())
                for rel in [new.READER]+['tests/public_f64_logical/'+name for name in raws]+
                ['tests/f64_view/legacy_integration.py']}
helper_rows={p.relative_to(current).as_posix():sha(p.read_bytes())
             for p in current.rglob('*') if p.is_file()
             and p.relative_to(current).as_posix() not in {prefix+'run-config.json'}}
config=dict(schema='heptatorch.canonical-current-isolated-admission.v1',
    native_execution_performed_by_preparation=False,whole_pytorch_rewrite_complete=False,
    runtime_implementation_sha256=sha(runtime_raw),helper_inputs=helper_rows,
    component_admission_inputs=component_rows,
    additional_original_inputs=runtime.ADDITIONAL_ORIGINAL_INPUTS,
    original_repository=str(current_original),derivations_sha256=sha(encoded(current_records)),
    actual_profile_sha256=sha(encoded(profile)),
    explicit_source_context_control_only=True,original33_gate_qualified=False)
write(current/prefix/'run-config.json',encoded(config))
try:
    old.verify(current,old.Inputs(),runtime.restore_observer)
except ValueError as exc:
    need('whole pinned source:' in str(exc) and str(current/relative) in str(exc),
         'old context reproduces the actual current2831 native pin failure')
    write(OUT/'current2831-original-failure.json',encoded(dict(
        status='FAIL_ORIGINAL_CONTEXT_REPRODUCED_ON_REAL_CURRENT2831_READER_CHAIN',
        error=repr(exc),configuration_scope='SOURCE_ONLY_CONTROL_NOT_ACTUAL33_OR_NATIVE')))
else:raise AssertionError('old current2831 context unexpectedly passed')
current_inputs=new.Inputs()
current_result=new.verify(current,current_inputs,runtime.restore_observer)
current_inputs.recheck()
need(current_result['status']=='PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY'
     and current_result['context_body_relation']=='two_existing_dependency_recipe_edits'
     and current_result['actual_repo_module_executions'][str(current/relative)]==pin(current_native)
     and current_inputs.records[str(current/relative)]['sha256']==sha(current_native),
     'entire real current2831 wrapper chain with actual native bytes loaded')
need(current_result['source_inverse_proofs'][relative]['original']==pin(raws['native.py'])
     and set(targets+[relative])<=set(current_result['source_inverse_proofs']),
     'all five actual changed source subjects consumed their complete historical inverses')
write(OUT/'current2831-context-report.json',encoded(dict(current_result,inputs=current_inputs.records,
    scope='REAL_CURRENT2831_MODULE_BODIES_AND_UNCHANGED_RUNTIME_API_SOURCE_CONTROL_ONLY',
    synthetic_control_config=True,original33_executed_here=False,
    actual_failed_hosted_candidate_reused=False)))
controls.append(dict(name='complete-current2831-two-edit-context-and-real-runtime-full-inverse-API',
    passed=True,actual_context_entered=True,actual_native=pin(current_native),
    current2831_original_subject_inverses=targets+[relative],
    original_runtime_complete_source=pin(runtime_raw),synthetic_control_config=True))

result=dict(status='PASS_REAL_PUBLIC192_SOURCE_CONTEXT_AND_EXPLICIT_INVERSE_CONTROLS_ONLY',
    positives=sum(x.get('passed') is True for x in controls),
    rejected=sum(x.get('rejected') is True for x in controls),
    controls=controls,context_source=pin(newpath.read_bytes()),actual_native=pin(derived),
    historical_native=pin(raws['native.py']),complete_original_context_body_unchanged=True,
    original_derive736_body_unchanged=True,original_source_constants_unchanged=True,
    physical_input_ledger_records_actual_native=True,all_six_module_objects_restored=True,
    source_only_original33_executed_here=False,original_failed_hosted_candidate_reused=False,
    synthetic_control_config=True,original_runtime_restore_implementation_executed=True,
    native_executed=False,Torch_executed=False,numerical_cases=0,
    new_joint_attempt_started=False)
write(OUT/'report.json',encoded(result))
print(json.dumps({k:result[k] for k in ('status','positives','rejected','native_executed','Torch_executed','numerical_cases')},sort_keys=True))
