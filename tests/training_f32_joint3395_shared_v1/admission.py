#!/usr/bin/env python3
"""Read both actual dense3395 cold trees, original inputs, and complete Q60/training inverses."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=11117635,sha256='fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795')
NATIVE=None # supplied only by a completed actual observation
PAIR=None # supplied only by a completed actual observation
BUILDS=None # supplied only by a completed actual observation
CONTRACT_PIN={"bytes":26326,"sha256":"bea44a2c8b31a909fdc105720402c28c0201d67f60b41062f47e77ce0b437518"}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def validate_inverse():
 here=Path(__file__).resolve().parent
 originals=[read(here/name) for name in ('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py')]
 expected=(dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3'),dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351'),dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'))
 need(all(pin(raw)==want for raw,want in zip(originals,expected)),'every complete original3227/3271/3368 cold reader')
 names=('original-admission3271-inverse.json','original-admission3368-inverse.json','admission-inverse.json')
 proofs=[read(here/name) for name in names]
 chain=originals+[read(Path(__file__).resolve())]
 for before,after,raw in zip(chain,chain[1:],proofs):
  proof=json.loads(raw)
  need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'each whole cold-reader derivation')
  inverse=after
  for e in reversed(proof['edits']):
   x,y=e['before'].encode(),e['after'].encode();need(inverse.count(y)==e['count'],'whole cold-reader inverse cardinality');inverse=inverse.replace(y,x)
  need(inverse==before,'each entire original cold reader restored without fragments')
 return {str(here/name):pin(raw) for name,raw in zip(('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py')+names,originals+proofs)}
def complete_sources(paired,a,bind):
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(a['status']=='PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3395 and a['all_complete_inputs_unchanged'] is True,'whole actual3395 source gate')
 need(a['complete_parent_producers_regenerated'] is False and a['native_executed'] is False and a['Torch_executed'] is False and a['previous_numerical_qualification_transferred'] is False,'source composition does not claim fresh parent producer or numerical qualification')
 need(a['graft']['joint_parent_complete_inverse'] is True and a['graft']['training_parent_complete_ordered_projection'] is True and a['graft']['complete_3392_parent_inverse'] is True and a['graft']['complete_3348_math_parent_inverse'] is True and a['graft']['complete_training_source_reproduced'] is True and a['graft']['conflicts']==[] and a['graft']['added_name_collisions']==[],'all complete original training, Q60, 3392 and 3348 inverses without collisions')
 need(a['inputs']==contract['source_inputs'] and a['parents']==contract['parents'] and len(a['parents'])==4,'every exact source input and all four entire original parents')
 need(a['structure']['entire_native_call_graph_acyclic'] is True and a['structure']['entire_public_routing']['entire_u64_domain_partitioned'] is True,'whole original ABI/DAG/readonly/routing result')
 routes=a['structure']['entire_public_routing'];need(len(routes['complete_scalar_handler_closure'])==20 and len(routes['real_corruption_controls'])==12 and all(r['rejected'] for r in routes['real_corruption_controls']),'all complete ScalarType dependencies and original routing controls')
 previous=json.loads(bind(Path(__file__).resolve().with_name('basis-cold-contract3368.json'),contract['previous_contract_pin']))
 need(len(previous['config']['source_producer_inputs'])==34,'all34 original frozen source admission files')
 need(all(a['inputs'].get(p)==w for p,w in previous['source_inputs'].items()),'every original complete source input retained by the new producer')
 current_inputs=dict(a['inputs']);current_inputs.update(a['parents'])
 need(all(current_inputs.get(p)==w for p,w in previous['parents'].items()),'every entire original parent retained by the new producer')
 for relative,w in previous['config']['source_producer_inputs'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete original source input');bind(Path(previous['config']['source_repository'])/rel,w)
 need(len(C['source_producer_inputs'])==21 and len(a['inputs'])==59,'all21 new producer files and all59 transitive source inputs')
 need(a['schema']=='heptatorch.training-f32-joint3395.source.v1' and a['actual_q60_component_producer_executed_here'] is True and a['all3395_function_SSA_checked'] is True and a['original_native_highest_SSA_slot_limit']==2047 and a['actual_source_highest_SSA_slot']<=2047 and a['native_built'] is False and a['full_pytorch_rewrite_complete'] is False,'actual complete Q60 source admission and original SSA ceiling')
 source_root=Path(C['source']).parent
 need(json.loads(bind(source_root/'complete-parent-inverse.json',a['complete_parent_inverse']))==a['graft'],'whole separately materialized parent inverse equals the complete source proof')
 math_root=source_root.parent/'math-source'
 q=json.loads(bind(math_root/'source-admission.json',a['actual_q60_source_admission']))
 qi=json.loads(bind(math_root/'whole-parent-inverse.json',a['actual_q60_inverse']))
 need(q['status']=='PASS_COMPLETE_SOURCE_INVERSE' and q['functions']==3351 and q['complete_parent_inverse'] is True and q['all3351_function_SSA_checked'] is True and q['whole_call_arities_and_DAG_checked'] is True and q['all_inputs_unchanged'] is True and q['native_executed'] is False and q['numerically_qualified'] is False,'whole actual Q60 producer keeps its original source-only gates')
 need(q['source']==a['graft']['math_parent'] and q['whole_parent_inverse']==a['actual_q60_inverse'] and qi['source']==q['source'] and qi['restored_parent']==q['parent'] and qi['complete_parent_inverse'] is True,'whole Q60 source and complete physical inverse agree')
 bind(math_root/'aggregate.hepta',q['source'])
 for relative,w in C['source_producer_inputs'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source input');bind(Path(C['source_repository'])/rel,w)
 for mapping in (a['inputs'],a['parents']):
  for path,w in mapping.items():bind(path,w)
 bind(C['source'],SOURCE);bind(C['source_report'],contract['source_proof_pin'])
 need(Path(C['output'])==paired and C['source_pin']==SOURCE and C['source_report_pin']==contract['source_proof_pin'],'exact actual source/cold physical paths')
 return contract
def _admit_observation(paired,frozen):
 inversion=validate_inverse()
 need(frozen['source']==SOURCE and frozen['functions']==3395 and frozen['math_profile']=='avx2_ha','explicit actual3395 image observations')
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
 need(p['schema']=='heptatorch.training-joint3395.paired-cold.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3395 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['complete_products_and_reports_reread_after_both_builds'] is True and p['complete_frozen_builder_copies'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False and p['previous_numerical_qualification_transferred'] is False and p['parent_producers_regenerated_here'] is False and p['full_pytorch_rewrite_complete'] is False,'exact actual3395 dense cold pair and limited source scope')
 package=REPO/'tools/current_runtime/training_f32_joint3395_cold_v1'
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(json.loads(bind(package/'actual-config.json',contract['config_pin']))==C,'entire actual cold argv configuration')
 need(json.loads(bind(package/'builder-lock.json',contract['builder_contract_pin']))==contract['builder_contract'],'entire original dense builder lock')
 bind(package/'run.py',contract['cold_driver_pin']);bind(C['supervisor'],SUPERVISOR)
 lock=json.loads(bind(package/'build-inputs-lock.json',contract['cold_source_lock_pin']))
 need(lock['schema']=='heptatorch.training-f32-joint3395.complete-cold-inputs.v1' and lock['files']==contract['cold_source_inputs'],'all six complete new cold producer files, including the whole original controller inverse')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact cold producer');bind(REPO/rel,w)
 need(all(C[k]==contract['builder_contract'][k] for k in ('builder','builder_pins','compiler','linker','tool_pins','supervisor')),'original eight dense builder and tool contract')
 expected={str(package/'actual-config.json'):contract['config_pin'],str(package/'run.py'):contract['cold_driver_pin'],str(package/'builder-lock.json'):contract['builder_contract_pin'],C['source']:SOURCE,C['source_report']:contract['source_proof_pin'],C['supervisor']:SUPERVISOR}
 for name in ('compiler','linker'):
  bind(C[name],C['tool_pins'][name]);expected[C[name]]=C['tool_pins'][name]
 for relative,w in C['source_producer_inputs'].items():expected[str(Path(C['source_repository'])/relative)]=w
 expected.update(contract['source_inputs']);expected.update(contract['parents'])
 need(len(C['builder_pins'])==8,'all eight actual dense builder files')
 for relative,w in C['builder_pins'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe original builder input')
  for root in (Path(C['builder']),paired/'builder'):
   path=root/rel;bind(path,w);expected[str(path)]=w
  need(stat.S_IMODE((paired/'builder'/rel).lstat().st_mode)==0o644,'actual complete copied builder mode')
 expected[str(paired/'composed/aggregate.hepta')]=SOURCE;expected[str(paired/'composed/source-admission.json')]=contract['source_proof_pin']
 need(p['inputs']==expected and json.loads(bind(paired/'inputs.json'))==expected,'all and only complete original cold inputs and physical paths')
 for path,w in expected.items():bind(path,w)
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/source-admission.json',p['source_report']))
 need(pin(read(paired/'composed/source-admission.json'))==contract['source_proof_pin'],'entire fixed actual source proof with every original predicate')
 complete_sources(paired,a,bind)
 part=json.loads(bind(paired/'partition/partition.json',p['partition']));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3395 and part['units_planned']==UNITS,'entire actual source partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  products=json.loads(bind(paired/(label+'-products.json'),record['products']))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['source']==SOURCE and record['units']==UNITS and record['processes']==UNITS+1 and record['product_count']==len(products)==PRODUCTS,'exact whole original dense product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3395 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==UNITS and len(b['processes'])==UNITS+1 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'entire actual cold build')
  need(b['limits']['image_bytes']==16777216 and b['limits']['objects']==64 and b['limits']['instructions']==8192 and b['limits']['functions']==256 and b['linker_image16_derivation']['complete_original_source_inverse'] is True and b['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e','whole original native limits and linker inverse')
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
 need(profile['schema']=='heptatorch.training-f32-joint3395.observed-pair.v1' and profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['native_application_executed'] is False and profile['Torch_executed'] is False and profile['numerical_qualification_transferred'] is False,'a completed full cold reader is required')
 result=_admit_observation(Path(paired),profile)
 need(read(profile_path)==raw,'complete frozen execution profile unchanged')
 result['execution_profile']=pin(raw)
 return result

