#!/usr/bin/env python3
"""Validate the complete additional source proof, without running resource/native cases."""
import ast,copy,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=B/'original35-exact1247-three-source-domain-repair-v1/prepared-v1/candidate'
D=B/'softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1'
Q=B/'original35-exact1247-three-source-domain-repair-v1/post-failure-resource-source-recovery-v1'
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-original35-bcb6-resource-domain-source-recovery-v1-payload.json")
PAYLOAD_SHA="e36fd1cfe6677f64c5e7e0bedef100ac0d5b5af3efbc2b316b266c3d423b0add"
inputs={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise AssertionError(message)
def read(path,pin=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'unique regular input '+str(path))
    raw=path.read_bytes();after=path.stat()
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)
    need(fields(before)==fields(after),'input changed '+str(path))
    need(pin is None or sha(raw)==pin,'complete input SHA '+str(path))
    row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
    need(str(path) not in inputs or inputs[str(path)]==row,'rebound input')
    inputs[str(path)]=row;return raw
def save(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o600)
def dump(path,value):
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();save(path,raw);return raw
def inverse(raw,edits):
    for edit in reversed(edits):
        before=edit['before'].encode();after=edit['after'].encode()
        need(edit['count']==1 and raw.count(after)==1,'full inverse occurrence')
        raw=raw.replace(after,before,1)
    return raw
def functions(raw):
    rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n',raw,re.M|re.S))
    result={row[1].decode():row[0] for row in rows}
    need(len(result)==len(rows),'whole unique source functions');return result
def defs(raw):
    text=raw.decode()
    return {n.name:ast.get_source_segment(text,n).encode() for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def methods(raw,name):
    text=raw.decode();cls=next(n for n in ast.parse(text).body if isinstance(n,ast.ClassDef) and n.name==name)
    return {n.name:ast.get_source_segment(text,n).encode() for n in cls.body if isinstance(n,ast.FunctionDef)}
# Explicit new source-only operation after immutable retirement of the old unknown identity.
retirement=json.loads(read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/resource-source-cca7-readonly-absence-v1/formal-retirement-actual-raw-v1.json"),"5d31078644771dc4ba617ed4950d666fc91e5d8504c326d179fd3f08ef21e251"))
need(retirement['original_job_id']=='1a268f03eb4-10ced-cca7' and retirement['old_history_unknown_preserved'] is True,'historical unknown retained')
for key in ('retirement_raw','same_identity_reconciliation_raw'):
    fence=json.loads(retirement[key])
    need(fence['schema']=='hepta.process-retire-unobserved-result.v1' and fence['state']=='retired_unobserved'
         and fence['job_id']=='1a268f03eb4-10ced-cca7'
         and fence['request_digest']=='a2258ae474079dce46fd6c692c378a1c35096bcd45de4c2b07c6992013f3e780'
         and fence['future_original_launch_fenced'] is True and fence['retirement_publication_confirmed'] is True
         and fence['historical_execution_outcome']=='unknown' and fence['original_request_must_not_be_replayed'] is True
         and fence['fence_sha256']=='3b545d1665fdb483de3460b4c51f0f05fb0748f0d898d8d824985d5e87c88b79',
         'actual matching immutable retirement fence and management reconciliation')
need(not Path("/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/post-failure-resource-source-v2").exists(),'old unobserved output remains absent; never overwrite')
read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-original35-bcb6-resource-domain-source-v2.py"),"bcb3f232913c16f9ae8ea1fa63a39a7e452596592812f8b936b5353156892be5")
original_payload=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-original35-bcb6-resource-domain-source-v2-payload.json"),"d7526877b9032620a1f846b6a46581e2da103b5b4585d01af21d511c3d963124")
derived_payload=read(PAYLOAD,PAYLOAD_SHA)
need(derived_payload.replace("\"target\": \"/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/post-failure-resource-source-recovery-v1\"".encode(),"\"target\": \"/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/post-failure-resource-source-v2\"".encode(),1)==original_payload,'whole payload target-only inverse')
need(not Q.exists(),'independent create-only source directory')
payload=json.loads(read(PAYLOAD,PAYLOAD_SHA));need(payload['target']==str(Q) and set(payload['files'])=={'resource-domain-contract.json','resource_domain.py','adapter.py','case_transport.py'},'complete exact payload')
Q.mkdir()
originals={};derived={}
for name,row in payload['files'].items():
    before=read(row['origin'],row['original_sha256']);raw=row['text'].encode()
    need(len(before)==row['original_bytes'] and len(raw)==row['bytes'] and sha(raw)==row['sha256'],'whole literal sizes and hashes')
    need(inverse(raw,row['edits'])==before,'entire source inverse '+name)
    if name.endswith('.py'):compile(raw,str(Q/name),'exec',dont_inherit=True,optimize=0)
    originals[name]=before;derived[name]=raw
    save(Q/name,raw);save(Q/'before'/name,before)
old_methods=methods(originals['adapter.py'],'Adapter');new_methods=methods(derived['adapter.py'],'Adapter')
need(old_methods.keys()==new_methods.keys(),'all actual adapter methods retained')
changed={name for name in old_methods if old_methods[name]!=new_methods[name]}
need(changed=={'__init__','owners','r4_obligation','finish'},'only source/domain observation wiring changed')
old_defs=defs(originals['adapter.py']);new_defs=defs(derived['adapter.py'])
need(old_defs.keys()==new_defs.keys(),'all adapter function definitions retained')
need(all(old_defs[name]==new_defs[name] for name in old_defs if name!='Adapter'),'complete main and all outer functions unchanged')
oc=methods(originals['case_transport.py'],'Case');nc=methods(derived['case_transport.py'],'Case')
need(oc.keys()==nc.keys() and {n for n in oc if oc[n]!=nc[n]}=={'mark'},'only extra Case observation')
need(nc['mark'].replace(b'        resource7_source_domain(raw,snap)\n',b'',1)==oc['mark'],'full original Case mark with all predicates retained')
full=read(D/'runtime.hepta','241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6')
canonical=read(B/'softmax-exact1247-source-v2/recovery-v1/sealed/canonical800.hepta','aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
actual_funcs=functions(full);canonical_funcs=functions(canonical)
spec=importlib.util.spec_from_file_location('resource_domain_source_controls_v2',Q/'resource_domain.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class SourceAdapter:
    build=D;repo=P
    def bind(self,path,pin=None):return read(path,pin)
adapter=SourceAdapter();proof=module.SourceDomain(adapter,actual_funcs,canonical_funcs)
need(set(proof.names)=={'binary_saved_get','public_node','scalar_peek_public'},'only the original three failed obligations extended')
for name in sorted(proof.names):
    row=proof.obligation(actual_funcs,name,proof.data['canonical_pins'][name])
    need(row['actual_domain_observations_required'] is True and row['historical_body_substituted_for_native_execution'] is False,'actual-domain obligation')
proof_raw=dump(Q/'complete-source-domain-proof.json',proof.proof)
negative=[]
def reject(label,action):
    try:action()
    except (AssertionError,KeyError,TypeError,ValueError) as error:
        negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',type=type(error).__name__,message=str(error)))
    else:raise AssertionError('bad source/domain accepted: '+label)
for name in sorted(proof.data['actual_pins']):
    mut=dict(actual_funcs);mut[name]=mut[name]+b'\n'
    reject('changed_actual_whole_'+name,lambda mut=mut:module.SourceDomain(adapter,mut,canonical_funcs))
for name in sorted(proof.data['canonical_pins']):
    mut=dict(canonical_funcs);mut[name]=mut[name]+b'\n'
    reject('changed_original_whole_'+name,lambda mut=mut:module.SourceDomain(adapter,actual_funcs,mut))
for name in module.SUPPORT:
    mut=dict(actual_funcs);mut[name]=mut[name]+b'\n'
    reject('changed_original_support_'+name,lambda mut=mut:module.SourceDomain(adapter,mut,canonical_funcs))
missing=dict(actual_funcs);missing.pop('binary_saved_get')
reject('missing_actual_function',lambda:module.SourceDomain(adapter,missing,canonical_funcs))
extra=dict(canonical_funcs);extra['unrequested']=b'fn unrequested() -> () effects() entry(b0)\nblock b0()\n  ret()\nend\n'
reject('extra_original_function',lambda:module.SourceDomain(adapter,actual_funcs,extra))
for name in sorted(proof.names):
    reject('wrong_old_obligation_'+name,lambda name=name:proof.obligation(actual_funcs,name,'0'*64))
bad_callers=dict(actual_funcs);bad_callers['command']=bad_callers['command']+b'\n# {"function":"native_softmin_protocol_public_acquire"}\n'
reject('additional_encoded_public_caller',lambda:module.SourceDomain(adapter,bad_callers,canonical_funcs))
raw=b'controlled-complete-Owner-domain-test-not-a-native-observation'
words=[0]*84;words[38]=1;words[40]=1
snap=dict(full_sha256=sha(raw),length=len(raw),nodes={'1':words},tables={'1':[[1,1,1,1,0,4,1,1]]})
positive=[]
for public in (0,1):
    for operation in (0,3,44):
        for offset in (0,1073741824):
            s=copy.deepcopy(snap);s['nodes']['1'][25]=public;s['nodes']['1'][5]=operation
            s['nodes']['1'][29]=offset;s['tables']['1'][0][4]=offset
            facts=module.snapshot_facts(raw,s)
            need(facts['owner_sha256']==sha(raw) and len(facts['live_descriptors'])==1,'complete controlled snapshot accepted')
            positive.append(dict(public_flag=public,operation=operation,byte_offset=offset))
def bad_snapshot(label,mutate):
    value=copy.deepcopy(snap);mutate(value)
    reject(label,lambda:module.snapshot_facts(raw,value))
for operation in (20,81,84):bad_snapshot('added_saved_operation_'+str(operation),lambda s,operation=operation:s['nodes']['1'].__setitem__(5,operation))
for public in (2,(1<<32)|2,(1<<32)|4294967295):
    bad_snapshot('non_original_committed_public_'+str(public),lambda s,public=public:s['nodes']['1'].__setitem__(25,public))
bad_snapshot('encoded_descriptor_offset',lambda s:s['nodes']['1'].__setitem__(29,1<<63))
bad_snapshot('large_Tensor_byte_offset',lambda s:s['tables']['1'][0].__setitem__(4,1073741825))
bad_snapshot('encoded_Tensor_byte_offset',lambda s:s['tables']['1'][0].__setitem__(4,1<<63))
bad_snapshot('missing_whole_descriptor_word',lambda s:s['nodes']['1'].pop())
bad_snapshot('missing_whole_record_word',lambda s:s['tables']['1'][0].pop())
bad_snapshot('missing_all_Tensor_records',lambda s:s.pop('tables'))
bad_snapshot('wrong_whole_Owner_hash',lambda s:s.update(full_sha256='0'*64))
bad_snapshot('truncated_whole_Owner_length',lambda s:s.update(length=len(raw)-1))
reject('empty_Owner',lambda:module.snapshot_facts(b'',snap))
need(len(positive)==12 and len(negative)>=45,'complete bounded source/control denominators')
derivation=dict(schema='heptatorch.original35.resource7.complete-postfailure-source-inverse.v2',
original_failure_job='1a2685259d5-10ced-bcb6',files={name:{k:v for k,v in row.items() if k!='text'} for name,row in payload['files'].items()},
original_prepared_root=str(P),whole_all_four_source_inverses=True,
unchanged_adapter_methods={name:sha(raw) for name,raw in old_methods.items() if name not in changed},
unchanged_case_methods={name:sha(raw) for name,raw in oc.items() if name!='mark'},
complete_original_main_byte_identical=True,complete_case_mark_recovered=True,
all_original_limits_cases_references_comparators_owner_equations_preserved=True,
added_observation_uses_existing_complete_Owner_capture=True,extra_native_commands=0,
old_failure_reclassified=False,native_executed=False,Torch_executed=False)
dr=dump(Q/'derivation.json',derivation)
contract=dict(schema='heptatorch.original35.resource7.postfailure-source-contract.v2',
source_sha256=sha(full),native_sha256='f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b',
expected_actual_build_sha256='0cfd9bee45835ec96390cc7e2ecfa1d1ab4e2a3f60cf48afbab672459f3ab92c',
local_inputs={name:dict(bytes=len(raw),sha256=sha(raw)) for name,raw in derived.items()},
derivation_sha256=sha(dr),complete_source_domain_proof_sha256=sha(proof_raw),
original_cases=dict(r4=3,backward=1),already_passed_r3_cases_not_reexecuted=3,
original_numeric_resource_budgets_changed=False,native_qualification_transferred=False)
cr=dump(Q/'source-contract.json',contract)
for path,row in list(inputs.items()):read(path,row['sha256'])
# Only extract the original coordinator call construction for the later explicit continuation.
coord=P/'tests/qualify_current_runtime.py'
co=read(coord);tree=ast.parse(co.decode());selected={}
for node in tree.body:
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ('runner_command','Fixtures','suite_summary','validate_report','main'):
        body=ast.get_source_segment(co.decode(),node).encode();save(Q/'continuation-original-functions'/(node.name+'.py'),body)
        selected[node.name]=dict(bytes=len(body),sha256=sha(body))
dump(Q/'continuation-original-functions/manifest.json',dict(original_path=str(coord),original_sha256=sha(co),functions=selected))
report=dict(schema='heptatorch.original35.resource7.postfailure-source-controls.v2',
status='PASS_COMPLETE_CONDITIONAL_SOURCE_INVERSES_AND_DOMAIN_CONTROLS_ONLY',
source_contract_sha256=sha(cr),derivation_sha256=sha(dr),complete_source_domain_proof_sha256=sha(proof_raw),
negative_controls=negative,negative_count=len(negative),controlled_domain_positive_cases=positive,
positive_count=len(positive),actual_obligations=len(proof.names),original_fixture_programs_whole_bound=True,
whole_actual1247_and_original800_sources_bound=True,all_inputs_unchanged=True,
native_executed=False,Torch_executed=False,actual_resource_snapshot_observations=0,
original_three_failed_resource_recipes_plus_backward_still_require_actual_execution=True,
original_206_and_32_passed_groups_reexecuted=False,inputs=inputs)
rr=dump(Q/'report.json',report)
print(json.dumps(dict(status=report['status'],report_sha256=sha(rr),report_bytes=len(rr),
source_contract_sha256=sha(cr),derivation_sha256=sha(dr),negative=len(negative),positive=len(positive)),sort_keys=True))
