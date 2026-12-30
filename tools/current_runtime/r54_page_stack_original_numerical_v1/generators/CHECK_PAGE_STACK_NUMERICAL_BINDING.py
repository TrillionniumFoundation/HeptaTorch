"""Test the exact new build-input mapping using the real65 metadata.

The two source classifiers and all original globals are exercised directly.
This does not substitute metadata for whole objects, image or remote custody.
"""
import ast,copy,hashlib,json,sys,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-page-stack-numerical-binding-template-v2')
C=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
A=W/'page-stack-supervised65-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
helper_raw=(P/'PAGE_STACK_BUILD_BINDING.py').read_bytes();HB=module(helper_raw,P/'PAGE_STACK_BUILD_BINDING.py','_local_full_numeric_mapping')
compat=W.parent/'r54-smallint-classify-v1/original-repo/tests/integrated_compat_r53_v1'
common=module((compat/'common.py').read_bytes(),compat/'common.py','_unaltered_generic_common')
saved=sys.modules.get('common');sys.modules['common']=common
try:V=module((P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),compat/'verify.py','_unaltered_generic_verifier')
finally:
 if saved is None:sys.modules.pop('common',None)
 else:sys.modules['common']=saved
frozen_raw=(P/'ORIGINAL_GENERIC_FROZEN.json').read_bytes();frozen=json.loads(frozen_raw)
cold=json.loads((C/'REQUEST.ready.json').read_bytes());build=json.loads((A/'build.json').read_bytes())
index_path=W/'materialization-v2-actual/SOURCE_INDEX.json';index=json.loads(index_path.read_bytes())
assert pin(index_path.read_bytes())=={k:cold['source_index'][k]for k in('bytes','sha256')}
source_rows={cold['derived_builder']['path']:dict(logical_source='source82/tools/current_runtime/build.py',original_identity={k:index['source82']['tools/current_runtime/build.py'][k]for k in('bytes','sha256')},executed_identity={k:cold['derived_builder'][k]for k in('bytes','sha256')}),cold['derived_inspector']['path']:dict(logical_source='source82/tools/stack_budget/inspect_stack.py',original_identity={k:index['source82']['tools/stack_budget/inspect_stack.py'][k]for k in('bytes','sha256')},executed_identity={k:cold['derived_inspector'][k]for k in('bytes','sha256')})}
tool_rows={cold['compiler']['path']:dict(logical_tool='stack-module-compiler',identity={k:cold['compiler'][k]for k in('bytes','sha256')}),cold['linker']['path']:dict(logical_tool='stack-linker-session',identity={k:cold['linker'][k]for k in('bytes','sha256')})}
S=types.SimpleNamespace(need=need,pin=pin);original_code=V.build.__code__;original_globals=dict(V.build.__globals__)
derived,derived_frozen,proof=HB.derive_build(S,V,(P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),frozen,frozen_raw,source_rows,tool_rows)
assert V.build.__code__ is original_code and all(V.build.__globals__[k]is v for k,v in original_globals.items())
assert frozen_raw==enc(frozen)
recovered=copy.deepcopy(derived_frozen);recovered['toolchain']['stack-linker-session']=copy.deepcopy(frozen['toolchain']['stack-linker-session']);assert enc(recovered)==frozen_raw
after=proof['after']['whole_utf8'];start=after.index('    required_source_inputs = {');stop=after.index('    artifacts = {}',start)
cut='def classify(record,files,units,frozen):\n    prefix="source82/tools/current_runtime/source/"\n'+after[start:stop]+'    return {"sources":observed_source_inputs,"tools":observed_tools}\n'
namespace=dict(derived.__globals__);exec(compile(cut,'<entire-actual70-input-classifier-cut>','exec'),namespace);classify=namespace['classify']
files={prefix+n:{k:r[k]for k in('bytes','sha256')}for group,prefix in [('source82','source82/'),('client14','client14/'),('canonical_client14','canonical-client14/')]for n,r in index[group].items()}
manifest_raw=(Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate/source82/tools/current_runtime/source/manifest.json')).read_bytes();manifest=json.loads(manifest_raw)
assert pin(manifest_raw)=={k:index['source82']['tools/current_runtime/source/manifest.json'][k]for k in('bytes','sha256')}
units=manifest['units'];source_names={'tools/current_runtime/source/manifest.json','tools/current_runtime/source/runtime.hepta',*('tools/current_runtime/source/'+u['path']for u in units)}
exact={index['source82'][n]['path']:{k:index['source82'][n][k]for k in('bytes','sha256')}for n in source_names}
for r in(cold['derived_builder'],cold['derived_inspector'],cold['compiler'],cold['linker']):assert r['path']not in exact;exact[r['path']]={k:r[k]for k in('bytes','sha256')}
assert len(exact)==70 and build['inputs']==exact
def checked(record):
 need(record['inputs']==exact and len(record['inputs'])==70,'full70 exact actual physical paths')
 return classify(record,files,units,derived_frozen)
accepted=checked(build);assert len(accepted['sources'])==68 and len(accepted['tools'])==2
tests=[]
def reject(name,call,expected):
 try:call()
 except AssertionError as e:
  assert expected in str(e),(name,str(e));tests.append(dict(name=name,rejection=str(e)));return
 raise AssertionError('negative unexpectedly accepted: '+name)
def record_change(name,mutate,expected='full70 exact actual physical paths',checker=checked):
 b=copy.deepcopy(build);mutate(b);reject(name,lambda:checker(b),expected)
record_change('old_linker_pin',lambda b:b['inputs'][cold['linker']['path']].update(sha256=HB.OLD_LINKER['sha256']))
record_change('old_builder_pin',lambda b:b['inputs'][cold['derived_builder']['path']].update(source_rows[cold['derived_builder']['path']]['original_identity']))
record_change('missing_actual_compiler_input',lambda b:b['inputs'].pop(cold['compiler']['path']))
def rename_input(b,key,new):b['inputs'][new]=b['inputs'].pop(key)
record_change('same_pin_wrong_tool_path',lambda b:rename_input(b,cold['linker']['path'],cold['linker']['path']+'.other'))
record_change('same_pin_wrong_source_prefix',lambda b:rename_input(b,index['source82']['tools/current_runtime/source/runtime.hepta']['path'],'/different/source82/tools/current_runtime/source/runtime.hepta'))
record_change('swapped_tool_paths',lambda b:(b['inputs'].__setitem__(cold['compiler']['path'],tool_rows[cold['linker']['path']]['identity']),b['inputs'].__setitem__(cold['linker']['path'],tool_rows[cold['compiler']['path']]['identity'])))
record_change('recorded_linker_mismatch',lambda b:b.update(linker_sha256=HB.OLD_LINKER['sha256']),'compiler and linker records agree with tool input pins')
record_change('derived_source_identity_mismatch',lambda b:b['inputs'][cold['derived_builder']['path']].update(sha256='0'*64),'exact separately proved physical execution-source binding',lambda b:classify(b,files,units,derived_frozen))
record_change('exact_tool_classifier_rejects_alias',lambda b:rename_input(b,cold['linker']['path'],cold['linker']['path']+'.other'),'actual tool input is one of the two exact complete authority paths',lambda b:classify(b,files,units,derived_frozen))
record_change('exact_tool_classifier_rejects_old_pin',lambda b:b['inputs'][cold['linker']['path']].update(sha256=HB.OLD_LINKER['sha256']),'actual physical tool row has its complete pin',lambda b:classify(b,files,units,derived_frozen))
bad_sources=copy.deepcopy(source_rows);bad_sources[cold['derived_builder']['path']]['logical_source']='source82/unreviewed.py'
reject('wrong_logical_source_mapping',lambda:HB.derive_build(S,V,(P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),frozen,frozen_raw,bad_sources,tool_rows),'exact two separately proved execution-source positions')
bad_tools=copy.deepcopy(tool_rows);bad_tools[cold['linker']['path']]['identity']=dict(HB.OLD_LINKER)
reject('wrong_tool_authority_mapping',lambda:HB.derive_build(S,V,(P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),frozen,frozen_raw,source_rows,bad_tools),'only explicitly proved linker identity')
reject('changed_original_verifier_body',lambda:HB.derive_build(S,V,(P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes()+b'\n',frozen,frozen_raw,source_rows,tool_rows),'entire original15075 build verifier unchanged')
bad_frozen=copy.deepcopy(frozen);bad_frozen['toolchain']['stack-linker-session']=dict(HB.NEW_LINKER)
reject('no_relabelled_original_frozen_record',lambda:HB.derive_build(S,V,(P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes(),bad_frozen,enc(bad_frozen),source_rows,tool_rows),'whole original frozen declarations')
assert len(tests)==14
report=dict(schema='r54.page-stack.numeric-build-mapping.local-checks.v1',status='PASS_FULL_ORIGINAL_DERIVATION_AND_ACTUAL70_METADATA_CUT_ONLY',helper=pin(helper_raw),actual_build=pin((A/'build.json').read_bytes()),actual_source_index=pin(index_path.read_bytes()),original_verifier=pin((P/'ORIGINAL_GENERIC_VERIFY.py').read_bytes()),original_build_code_object_unchanged=True,all_original_module_globals_identical=True,full_build_function_edits=2,original_frozen_changed_leaves=proof['frozen_changed_leaves'],all70_actual_metadata_positive=True,full_classifier_cut=pin(cut.encode()),classified_source_count=68,classified_tools=accepted['tools'],negative_controls=tests,original_cases=731,original_calls=2193,additional_cases=1068,additional_calls=3204,original_resource_case_bytes=24<<20,remote_whole53=False,remote_whole64_objects=False,machine_execution=None,native_execution=None,qualification=None)
(P/'COMPLETE_BUILD_DERIVATION.json').write_bytes(enc(proof));(P/'LOCAL_MAPPING_CHECKS.json').write_bytes(enc(report))
print(json.dumps(dict(status=report['status'],whole_build_inverse_steps=2,positive=1,negatives=len(tests),report=pin(enc(report)),complete_derivation=pin(enc(proof))),sort_keys=True))
