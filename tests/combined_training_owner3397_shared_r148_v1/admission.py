#!/usr/bin/env python3
"""Read both actual dense3397 cold trees, all original source readers and complete new Owner inverses."""
import hashlib,importlib.util,json,stat
from pathlib import Path
SOURCE=dict(bytes=11126583,sha256='dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a')
NATIVE=None # supplied only by a completed actual observation
PAIR=None # supplied only by a completed actual observation
BUILDS=None # supplied only by a completed actual observation
CONTRACT_PIN={"bytes":77399,"sha256":"e3ba44d33d7942cc383feb525f7ac1b1f24037781816febdb407ac25eade1b4a"}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-combined-training-owner3397-r148-cold-v2/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def validate_inverse():
 here=Path(__file__).resolve().parent
 originals=[read(here/name) for name in ('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py','basis-admission3395.py')]
 expected=(dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3'),dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351'),dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'),dict(bytes=17598,sha256='a4f94a1fce5d7182ce20a47186bef71e75c0db3ef517a22a0570c363f4c24e6e'))
 need(all(pin(raw)==want for raw,want in zip(originals,expected)),'every complete original3227/3271/3368 cold reader')
 names=('original-admission3271-inverse.json','original-admission3368-inverse.json','original-admission3395-inverse.json','admission-inverse.json')
 proofs=[read(here/name) for name in names]
 chain=originals+[read(Path(__file__).resolve())]
 for before,after,raw in zip(chain,chain[1:],proofs):
  proof=json.loads(raw)
  need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'each whole cold-reader derivation')
  inverse=after
  for e in reversed(proof['edits']):
   x,y=e['before'].encode(),e['after'].encode();need(inverse.count(y)==e['count'],'whole cold-reader inverse cardinality');inverse=inverse.replace(y,x)
  need(inverse==before,'each entire original cold reader restored without fragments')
 return {str(here/name):pin(raw) for name,raw in zip(('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py','basis-admission3395.py')+names,originals+proofs)}
def complete_sources(paired,a,bind):
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 historical=Path(__file__).resolve().parent/'original3395'
 original_path=historical/'admission.py';original_raw=bind(original_path,contract['original3395_admission'])
 spec=importlib.util.spec_from_file_location('whole_original3395_source_admission',original_path)
 original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
 need(bind(original_path)==original_raw,'whole original3395 reader remains unchanged')
 for path,want in original.validate_inverse().items():bind(path,want)
 previous=json.loads(bind(historical/'cold-contract.json',contract['original3395_contract']))
 need(original.SOURCE==C['source_parents']['training3395']['pin'],'whole unchanged training3395 parent identity')
 old_proof=json.loads(bind(previous['config']['source_report'],previous['source_proof_pin']))
 original.complete_sources(Path(previous['config']['output']),old_proof,bind)
 for name,want in contract['original3395_observer_census']['files'].items():bind(historical/name,want)
 inputs={}
 def read(path):return bind(path)
 source_path=Path(C['source']);proof_path=Path(C['source_report']);source=read(source_path);proof_raw=read(proof_path)
 need(pin(source)==C['source_pin'] and pin(proof_raw)==C['source_report_pin'],'complete admitted source and proof')
 proof=json.loads(proof_raw)
 need(proof['status']=='PASS_COMPLETE_COMBINED_TRAINING_OWNER3397_SOURCE_ONLY' and proof['functions']==3397 and proof['source']==pin(source) and proof['all_complete_inputs_unchanged'],'complete3397 source admission')
 need(all(proof[key] for key in ('complete_immediate_and_ancestor_inverses','whole_qualified3353_inverse','whole_training3395_inverse','whole_training_fma3395_inverse','original_complete_call_ABI_DAG_routes_readonly_gates_executed','all3397_function_SSA_checked')) and proof['original_semantic_checks_removed']==0,'all complete original source gates and parent inverses')
 need(proof['actual_source_highest_SSA_slot']==1504 and proof['original_native_highest_SSA_slot_limit']==2047 and proof['owner']==C['builder_pins']['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta'],'unchanged native SSA limit and exact selected Owner')
 need(not any(proof[key] for key in ('native_built','native_executed','Torch_executed','numerical_qualification_transferred','default_runtime_promoted','full_pytorch_rewrite_complete')),'source-only qualification scope')
 inputs[str(source_path)]=pin(source);inputs[str(proof_path)]=pin(proof_raw)
 need(len(C['source_producer_inputs'])==27,'entire27-input source admission population')
 for relative,want in C['source_producer_inputs'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source-producer path')
  p=Path(C['source_repository'])/rel;need(pin(read(p))==want,'all27 complete successor source admission inputs '+relative);inputs[str(p)]=want
 need(len(proof['inputs'])==106,'all106 complete original producer and parent inputs')
 for p,want in proof['inputs'].items():need(pin(read(p))==want,'complete producer or parent '+p);inputs[p]=want
 need(set(C['source_parents'])=={'baseline3335','qualified3353','training3395','training_fma3395'},'complete four-parent source population')
 for label,specification in C['source_parents'].items():
  p=specification['path'];want=specification['pin'];need(pin(read(p))==want and proof['inputs'][p]==want,'whole explicit parent '+label);inputs[p]=want
 artifacts={}
 need(set(C['source_artifacts'])=={'whole-parent-inverses.json','source-gates.json','function-provenance.json'},'complete source proof artifact population')
 for label,specification in C['source_artifacts'].items():
  p=specification['path'];data=read(p);want=specification['pin'];need(pin(data)==want and proof[label[:-5].replace('-','_')]==want,'whole complete source proof '+label);inputs[p]=want;artifacts[label]=json.loads(data)
 inverse=artifacts['whole-parent-inverses.json'];gates=artifacts['source-gates.json'];provenance=artifacts['function-provenance.json']
 need(inverse['source']==pin(source) and inverse['functions']==3397 and inverse['qualified3353']['whole_parent_inverse'] and inverse['pre_double3353']['whole_parent_inverse'],'whole qualified parent and pre-double inverses')
 need(set(inverse['immediate_parent_projections'])=={'baseline3335','training3395','training_fma3395'} and all(row['whole_parent_inverse'] for row in inverse['immediate_parent_projections'].values()),'every immediate ordered parent inverse')
 need(set(inverse['complete_ancestor_projections'])=={'common3227','training3271','common3324','training3368','private3335','f323348','math3351'} and all(row['whole_parent_inverse'] for row in inverse['complete_ancestor_projections'].values()),'every original ancestor inverse')
 need(inverse['all_original_training_inverse_predicates_preserved'] and inverse['all_original_parent_reports_unchanged'] and inverse['semantic_checks_removed']==0,'original semantic and inverse predicates retained')
 need(inverse['fma_effective_operand_equivalence']['whole_variant_substitution_checked'] and inverse['fma_effective_operand_equivalence']['all_scalar_dependency_bodies_unchanged'],'whole selected FMA variant equivalence')
 need(gates['original_SSA_functions_checked']==3397 and gates['highest_SSA_slot']==1504 and gates['original_limit']==2047 and gates['strict_parser']['functions']==3397 and gates['current_merged_owner_reader_closure_exact'],'whole final SSA, strict parser and original Owner reader closure')
 need(set(gates['original_complete_call_ABI_and_DAG'])==set(gates['original_structural_gates'])=={'qualified3353','training3395','training_fma3395'} and all(row['entire_native_call_graph_acyclic'] for row in gates['original_structural_gates'].values()),'all three original ABI, DAG and structural gates')
 need(len(gates['readonly_selection_closures'])==9 and len(gates['complete_existing_scalar_closure'])==6 and provenance['source']==pin(source) and len(provenance['functions'])==3397,'all original readonly and scalar closures and whole function provenance')
 original_spec=C['original_fma_report'];original_raw=read(original_spec['path']);need(pin(original_raw)==original_spec['pin']==inverse['original_fma_source_admission'],'complete unchanged original FMA parent admission');original=json.loads(original_raw);inputs[original_spec['path']]=pin(original_raw)
 need(original['status']=='PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY' and original['functions']==3395 and original['source']==C['source_parents']['training_fma3395']['pin'] and original['all_complete_inputs_unchanged'],'original3395 source admission retained')
 need(original['graft']['whole_parent_inverse'] and original['graft']['all3394_other_functions_unchanged'] and original['graft']['whole_original_vjp_inverse'] and original['graft']['sigmoid_block_unchanged'] and original['graft']['outer_gradient_multiply_unchanged'] and original['complete_existing_fmaf_closure'] and len(original['corruption_controls'])==8 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in original['corruption_controls']),'whole original parent, scalar closure and all real source controls')
 for collection in ('inputs','parents'):
  for p,want in original[collection].items():need(pin(read(p))==want,'unchanged complete original FMA producer or parent '+p);inputs[p]=want
 need(proof==a and pin(source)==SOURCE,'the complete copied and original3397 source admissions agree')
 need(Path(C['output'])==paired and C['source_pin']==SOURCE and C['source_report_pin']==contract['source_proof_pin'],'exact current source/cold physical paths')
 return contract
def _admit_observation(paired,frozen):
 inversion=validate_inverse()
 need(frozen['source']==SOURCE and frozen['functions']==3397 and frozen['math_profile']=='avx2_ha','explicit actual3397 image observations')
 NATIVE=frozen['native'];PAIR=frozen['paired_report'];BUILDS=frozen['builds'];UNITS=frozen['units'];PRODUCTS=frozen['products']
 need(type(UNITS) is int and 0<UNITS<=64 and PRODUCTS==3*UNITS+7,'whole original product population from actual partition')
 paired=Path(paired);ledger={}
 def bind(p,w=None):
  p=Path(p);b=read(p);v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire expected input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same bound input unchanged')
  ledger[str(p)]=v;return b
 bind(Path(__file__).resolve())
 for path,w in inversion.items():bind(path,w)
 p=json.loads(bind(paired/'report.json',PAIR))
 need(p['schema']=='heptatorch.combined-training-owner3397.paired-cold.r148.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3397 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['complete_products_and_reports_reread_after_both_builds'] is True and p['complete_frozen_builder_copies'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False and p['previous_numerical_qualification_transferred'] is False and p['parent_producers_regenerated_here'] is False and p['full_pytorch_rewrite_complete'] is False,'exact actual3397 dense cold pair and limited source scope')
 package=REPO/'tools/current_runtime/combined_training_owner3397_r148_v1/cold-v2'
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(json.loads(bind(package/'actual-config.json',contract['config_pin']))==C,'entire actual cold argv configuration')
 need(json.loads(bind(package/'builder-lock.json',contract['builder_contract_pin']))==contract['builder_contract'],'entire original dense builder lock')
 bind(package/'run.py',contract['cold_driver_pin']);bind(C['supervisor'],SUPERVISOR)
 lock=json.loads(bind(package/'build-inputs-lock.json',contract['cold_source_lock_pin']))
 need(lock['schema']=='heptatorch.combined3397.cold-inputs.r148.v2' and lock['files']==contract['cold_source_inputs'],'all eight complete current cold producer files, including the whole original controller and Owner inverses')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact cold producer');bind(REPO/rel,w)
 need(all(C[k]==contract['builder_contract'][k] for k in ('builder','builder_pins','compiler','linker','tool_pins','supervisor')),'original eight dense builder and tool contract')
 expected={str(package/'actual-config.json'):contract['config_pin'],str(package/'run.py'):contract['cold_driver_pin'],str(package/'builder-lock.json'):contract['builder_contract_pin'],C['source']:SOURCE,C['source_report']:contract['source_proof_pin'],C['supervisor']:SUPERVISOR}
 for name in ('compiler','linker'):
  bind(C[name],C['tool_pins'][name]);expected[C[name]]=C['tool_pins'][name]
 for relative,w in C['source_producer_inputs'].items():expected[str(Path(C['source_repository'])/relative)]=w
 expected.update(contract['source_inputs']);expected.update(contract['parents'])
 expected.update({row['path']:row['pin'] for row in C['source_artifacts'].values()})
 expected[str(package/'builder-owner-inverse.json')]=contract['builder_owner_inverse_pin']
 owner_raw=bind(package/'builder-owner-inverse.json',contract['builder_owner_inverse_pin'])
 owner_proof=json.loads(owner_raw);owner_builder_rows={row['path']:row for row in owner_proof['files']}
 need(len(owner_builder_rows)==3 and owner_proof['all_original_predicates_unchanged'] and owner_proof['semantic_checks_removed']==0,'all three complete Owner builder inverses')
 cold_proof=json.loads(bind(package/'controller-inverse.json',contract['whole_completed_cold_controller_inverse']))
 cold_original=bind(package/'basis-run3395-fma.py',cold_proof['basis'])
 cold_derived=bind(package/'run.py',cold_proof['successor']);cold_inverse=cold_derived
 for edit in reversed(cold_proof['edits']):
  before,after=edit['before'].encode(),edit['after'].encode()
  need(cold_inverse.count(after)==edit['count'],'whole original dense cold controller inverse cardinality')
  cold_inverse=cold_inverse.replace(after,before)
 need(cold_inverse==cold_original and cold_proof['whole_original_controller_inverse'] and cold_proof['original_semantic_checks_removed']==0,'entire original dense cold controller restored')
 need(all(cold_proof[k] for k in ('original_process_predicates_unchanged','original_native_toolchain_unchanged','original_compiler_and_linker_limits_unchanged','original_whole_product_census_mode_hash_and_reread_predicates_unchanged')),'every original dense build predicate retained')
 need(len(C['builder_pins'])==8,'all eight actual dense builder files')
 for relative,w in C['builder_pins'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe original builder input')
  for root in (Path(C['builder']),paired/'builder'):
   path=root/rel;bind(path,w);expected[str(path)]=w
  need(stat.S_IMODE((paired/'builder'/rel).lstat().st_mode)==0o644,'actual complete copied builder mode')
  if relative in owner_builder_rows:
   row=owner_builder_rows[relative];old=row['whole_original'].encode();new=row['whole_successor'].encode()
   actual=bind(Path(C['builder'])/rel,w)
   need(actual==new and pin(old)==row['original'] and pin(new)==row['successor']==w and row['count']==1,'whole old and selected builder bodies '+relative)
   before=row['before'].encode();after=row['after'].encode()
   need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old and row['complete_original_source_inverse'],'exact original builder Owner binding inverse '+relative)
 expected[str(paired/'composed/aggregate.hepta')]=SOURCE;expected[str(paired/'composed/source-admission.json')]=contract['source_proof_pin']
 need(expected==contract['actual_cold_input_census'] and len(expected)==136,'complete frozen136-input actual cold census')
 need(p['inputs']==expected and json.loads(bind(paired/'inputs.json'))==expected,'all and only complete original cold inputs and physical paths')
 for path,w in expected.items():bind(path,w)
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/source-admission.json',p['source_report']))
 need(pin(read(paired/'composed/source-admission.json'))==contract['source_proof_pin'],'entire fixed actual source proof with every original predicate')
 complete_sources(paired,a,bind)
 part=json.loads(bind(paired/'partition/partition.json',p['partition']));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3397 and part['units_planned']==UNITS,'entire actual source partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  products=json.loads(bind(paired/(label+'-products.json'),record['products']))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['source']==SOURCE and record['units']==UNITS and record['processes']==UNITS+1 and record['product_count']==len(products)==PRODUCTS,'exact whole original dense product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3397 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==UNITS and len(b['processes'])==UNITS+1 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'entire actual cold build')
  need(b['limits']['image_bytes']==16777216 and b['limits']['objects']==64 and b['limits']['instructions']==8192 and b['limits']['functions']==256 and b['linker_image16_derivation']['complete_original_source_inverse'] is True and b['linker_image16_derivation']['original_sha256']=='897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091','whole original native limits and linker inverse')
  need(b['units'][-1]['name']=='owners' and b['units'][-1]['source_sha256']==C['builder_pins']['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta']['sha256'],'entire actual ScalarType diagnostic-preserving Owner body')
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'every complete successful compile unit')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'all actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_dir():continue
   need(stat.S_ISREG(f.lstat().st_mode) and f.lstat().st_nlink==1,'only regular single-link cold products')
   if f!=root/'build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
  for unit in b['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))
  need(set(actual)==required and actual==products,'all and only complete actual cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all actual products and modes identical')
 need([x['phase'] for x in p['processes']]==['partition','native-first','native-second'],'all three actual dense cold stages; original source gate is separately bound')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['phase'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds']==2400,'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=UNITS,products=PRODUCTS,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=PRODUCTS,units_per_build=UNITS,inputs=ledger,comparison=comparison,cold_builds_repeated=False)
def admit(paired,profile_path,profile_sha256):
 raw=read(profile_path);need(pin(raw)['sha256']==profile_sha256,'complete observed profile bytes')
 profile=json.loads(raw)
 need(profile['schema']=='heptatorch.combined3397.observed-pair.r148.v1' and profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['native_application_executed'] is False and profile['Torch_executed'] is False and profile['numerical_qualification_transferred'] is False,'a completed full cold reader is required')
 result=_admit_observation(Path(paired),profile)
 need(read(profile_path)==raw,'complete frozen execution profile unchanged')
 result['execution_profile']=pin(raw)
 return result

