"""Finite new-profile source controls; no source replay, compiler, native, or Torch."""
from pathlib import Path
import copy,hashlib,importlib.util,json,shutil,traceback
ROOT=Path('/tmp/heptatorch-factory3485-noalias-consumer-c10d-v1')
PACKAGE=ROOT/'cold-derived-v2/repository/tools/current_runtime/portable_f64_factory3485_noalias_cold_v1'
OUT=ROOT/'cold-controls-v1'
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
K=module(PACKAGE/'custody.py','entry_controls_custody')
B=module(PACKAGE/'build.py','entry_controls_build')
R=module(PACKAGE/'binding.py','entry_controls_binding')
D=module(PACKAGE/'derivation.py','entry_controls_derivation')
E=module(PACKAGE/'noalias_inverse.py','entry_controls_inverse')
LOCK=K.pin((PACKAGE/'inputs.json').read_bytes())['sha256']
OUT.mkdir();before=K.census(PACKAGE);positive=[];negative=[]
def good(name,value):positive.append(dict(name=name,status='PASS',result=value))
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,TypeError,KeyError,FileNotFoundError):
  negative.append(dict(name=name,status='REJECTED_AS_REQUIRED',traceback=traceback.format_exc()))
 else:raise AssertionError('unexpected acceptance: '+name)
_,inputs=K.bootstrap(PACKAGE,LOCK);good('complete66_fixed_inputs',len(inputs))
proof=D.verify_outer(K,PACKAGE);good('entire_ordered_and_factory_inverses',K.pin(K.json_bytes(proof)))
reader,artifact=R.original_reader(K,ROOT/'basis/parent-consumer',LOCK)
good('derived_full_original_artifact_reader_without_running_bind',K.pin(K.json_bytes(artifact)))
good('unchanged_initial21_and_final20_GiB_floors',B.disk_result(21<<30,True)['passed'] is True and B.disk_result(20<<30,False)['passed'] is True)
reject('initial_floor_cannot_omit_reserve',lambda:K.need(B.disk_result(20<<30,True)['passed'],'initial reserve'))
reject('final_floor_cannot_reduce20GiB',lambda:K.need(B.disk_result((20<<30)-1,False)['passed'],'final floor'))
reject('bool_disk_bytes',lambda:B.disk_result(True,True))
reject('old_ordered_lock_not_promoted',lambda:K.bootstrap(PACKAGE,'89f7ce834da659844c4ea4998d39c5d4a0745a205394bac4cedc75d87cd624dd'))
context={'successor_report':{'synthetic_marker':'complete-final-result'},'complete_original_factory_report':{'synthetic_marker':'whole-original-factory'}}
value=dict(schema='heptatorch.noalias3485.complete-source-replay.v1',status='PASS_COMPLETE_NOALIAS3485_SOURCE_REPLAY_ONLY',profile='SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY',source=K.SOURCE,entry_source=K.ENTRY_SOURCE,argument_source=K.ARGUMENT_SOURCE,fe_source=K.FE_SOURCE,factory_source=K.FACTORY_SOURCE,parent_source=K.E891_SOURCE,base_source=K.PARENT_SOURCE,all_original_fields_and_physical_identities_equal=True,complete_original_result=context['successor_report'],complete_original_factory_replay=dict(status='PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY',all_original_fields_and_physical_identities_equal=True,complete_original_result=context['complete_original_factory_report'],all_five_original_cli_readbacks={n:{} for n in ('source','writer-routes','source-relations','writer-controls','dispatch-domain')}),all_final_source_cli_readbacks=dict(original_cli_readbacks={n:{} for n in ('fe-source','fe-relations','fe-domain','fe-controls','argument-source','argument-controls','entry-source','noalias-source','noalias-controls','final-fe-domain')},complete_version_inverse={'status':'PASS_COMPLETE_ARGUMENT_VERSION_DERIVATION_REPLAY_ONLY'}))
for name in ('compiler_executed','native_application_executed','Torch_executed','historical_parent_binding_executed','historical_qualification_transferred','runtime_qualified','full_argument_domain_qualification','full_pytorch_rewrite_complete'):value[name]=False
good('synthetic_complete_ten_CLI_source_interface',B.source_check(K,context,value)==value)
def altered(name,change):
 v=copy.deepcopy(value);change(v);reject(name,lambda:B.source_check(K,context,v))
altered('old8c_source_not_bf',lambda v:v.__setitem__('source',K.ARGUMENT_SOURCE))
altered('bf_not_original_argument_source',lambda v:v.__setitem__('argument_source',K.SOURCE))
altered('e891_not_factory',lambda v:v.__setitem__('factory_source',K.E891_SOURCE))
altered('factory_not_FE',lambda v:v.__setitem__('fe_source',K.FACTORY_SOURCE))
altered('a7_not_e891',lambda v:v.__setitem__('parent_source',K.PARENT_SOURCE))
altered('e891_not_a7',lambda v:v.__setitem__('base_source',K.E891_SOURCE))
altered('old_profile_not_transferred',lambda v:v.__setitem__('profile','SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_ORDERED_CONTROLS_SOURCE_ONLY'))
altered('missing_header_CLI',lambda v:v['all_final_source_cli_readbacks']['original_cli_readbacks'].pop('entry-source'))
altered('injected_CLI_not_accepted',lambda v:v['all_final_source_cli_readbacks']['original_cli_readbacks'].__setitem__('unobserved',{}))
altered('original_factory_gate_required',lambda v:v['complete_original_factory_replay']['all_five_original_cli_readbacks'].pop('dispatch-domain'))
altered('whole_final_result_not_summarized',lambda v:v.__setitem__('complete_original_result',{}))
altered('whole_original_factory_not_summarized',lambda v:v['complete_original_factory_replay'].__setitem__('complete_original_result',{}))
altered('no_historical_cold_transfer',lambda v:v.__setitem__('historical_qualification_transferred',True))
altered('actual_input_stability_required',lambda v:v.__setitem__('all_original_fields_and_physical_identities_equal',False))
altered('BF_source_not_E48',lambda v:v.__setitem__('source',K.ENTRY_SOURCE))
altered('missing_noalias_source_CLI',lambda v:v['all_final_source_cli_readbacks']['original_cli_readbacks'].pop('noalias-source'))
altered('missing_noalias_controls_CLI',lambda v:v['all_final_source_cli_readbacks']['original_cli_readbacks'].pop('noalias-controls'))
reject('old_BF_cold_lock_not_promoted',lambda:K.bootstrap(PACKAGE,'6e02ac9c4717415e9cdf4afceb44f5c36616af7609b13d9b9ec7679afffb1b62'))
def mutated(name,relative,change,action):
 target=OUT/name;shutil.copytree(PACKAGE,target)
 p=target/relative;change(p)
 reject(name,lambda:action(target))
def json_change(fn):
 def write(p):
  v=json.loads(p.read_bytes());fn(v);p.write_bytes(K.json_bytes(v))
 return write
mutated('old_profile_in_new_lock','inputs.json',json_change(lambda v:v.__setitem__('profile','SOURCE_DERIVED_FRESH_COLD_3485_FINAL_FE_AND_ARGUMENT')),lambda p:K.bootstrap(p,K.pin((p/'inputs.json').read_bytes())['sha256']))
mutated('old_source_lock_in_new_lock','inputs.json',json_change(lambda v:v.__setitem__('successor_source_lock_sha256','be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31')),lambda p:K.bootstrap(p,K.pin((p/'inputs.json').read_bytes())['sha256']))
mutated('missing_ordered_basis_file','basis-entry-cold/build.py',lambda p:p.unlink(),lambda p:E.verify(K,p))
mutated('changed_ordered_basis_bytes','basis-entry-cold/build.py',lambda p:p.write_bytes(p.read_bytes()+b'\n'),lambda p:E.verify(K,p))
mutated('wrong_new_helper_mode','noalias_inverse.py',lambda p:p.chmod(0o600),lambda p:K.bootstrap(p,LOCK))
mutated('missing_new_helper','noalias_inverse.py',lambda p:p.unlink(),lambda p:K.bootstrap(p,LOCK))
mutated('whole_inverse_transfer_flag','noalias-consumer-inverse.json',json_change(lambda v:v.__setitem__('historical_execution_transferred',True)),lambda p:E.verify(K,p))
mutated('whole_inverse_changed_set_omission','noalias-consumer-inverse.json',json_change(lambda v:v['files'].pop('derivation.py')),lambda p:E.verify(K,p))
mutated('boolean_inverse_offset','noalias-consumer-inverse.json',json_change(lambda v:v['files']['build.py']['inverse']['stages'][0]['output_positions'].__setitem__(0,True)),lambda p:E.verify(K,p))
mutated('incomplete_preserved_function_set','noalias-consumer-inverse.json',json_change(lambda v:v['files']['custody.py'].__setitem__('unchanged_functions',[])),lambda p:E.verify(K,p))
K.need(K.same(before,K.census(PACKAGE)),'all actual production source bytes and physical identities unchanged')
good('all66_production_physical_inputs_unchanged',True)
report=dict(schema='heptatorch.noalias3485.cold-source-controls.v1',status='PASS_NOALIAS_COLD_SOURCE_INTERFACES_AND_REFUSAL_CONTROLS_ONLY',positive_count=len(positive),negative_count=len(negative),positive=positive,negative=negative,production_inputs=inputs,synthetic_source_replay_values=True,complete_source_replay_executed=False,actual_native_artifact_bind_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
K.save(OUT/'report.json',report)
print(json.dumps({'status':report['status'],'positive':len(positive),'negative':len(negative)},sort_keys=True),flush=True)
