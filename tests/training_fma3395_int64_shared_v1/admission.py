#!/usr/bin/env python3
"""Read both actual I64 argument cold trees and every complete original source and product gate."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
SOURCE=dict(bytes=11118177,sha256='0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad')
NATIVE=None # supplied only by a completed actual observation
PAIR=None # supplied only by a completed actual observation
BUILDS=None # supplied only by a completed actual observation
CONTRACT_PIN={"bytes":33824,"sha256":"ec45c75f7e8ae02c00c16f163de5e0f3c7920b99364efcf0fa5802088996882e"}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/tmp/HeptaTorch-fma3395-int64-argument-paired-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def validate_inverse():
 here=Path(__file__).resolve().parent
 originals=[read(here/name) for name in ('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py','basis-admission3395.py','basis-admission-fma.py')]
 expected=(dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3'),dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351'),dict(bytes=14770,sha256='05daa0fa2f6b965c8375878bba47ee2ee56ce1f6232e11f5e3e0a60c99df63e8'),dict(bytes=17598,sha256='a4f94a1fce5d7182ce20a47186bef71e75c0db3ef517a22a0570c363f4c24e6e'),dict(bytes=19311,sha256='f54a27ba9a85587ce06b2091d15af015351e64af6c2b17c5586cfc75979029ea'))
 need(all(pin(raw)==want for raw,want in zip(originals,expected)),'every complete original3227/3271/3368/3395/FMA cold reader')
 names=('original-admission3271-inverse.json','original-admission3368-inverse.json','original-admission3395-inverse.json','original-admission-fma-inverse.json','admission-inverse.json')
 proofs=[read(here/name) for name in names]
 chain=originals+[read(Path(__file__).resolve())]
 for before,after,raw in zip(chain,chain[1:],proofs):
  proof=json.loads(raw)
  need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'each whole cold-reader derivation')
  inverse=after
  for e in reversed(proof['edits']):
   x,y=e['before'].encode(),e['after'].encode();need(inverse.count(y)==e['count'],'whole cold-reader inverse cardinality');inverse=inverse.replace(y,x)
  need(inverse==before,'each entire original cold reader restored without fragments')
 return {str(here/name):pin(raw) for name,raw in zip(('basis-admission3227.py','basis-admission3271.py','basis-admission3368.py','basis-admission3395.py','basis-admission-fma.py')+names,originals+proofs)}
def _complete_source_module(path,expected,name,bind):
 path=Path(path);raw=bind(path,expected)
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 spec.loader.exec_module(module);need(bind(path,expected)==raw,'entire frozen source validator unchanged after import')
 return module
def _original3395_parent_source(parent_report,contract,bind):
 here=Path(__file__).resolve().parent
 derivation=json.loads(bind(here/'parent-source-reader-derivation.json',contract['parent_source_reader_derivation_pin']))
 original=bind(here/'basis-admission3395.py',derivation['basis']);derived=original
 for e in derivation['edits']:
  x,y=e['before'].encode(),e['after'].encode();need(derived.count(x)==e['count'] and y not in derived,'whole parent-source reader forward cardinality');derived=derived.replace(x,y)
 inverse=derived
 for e in reversed(derivation['edits']):
  x,y=e['before'].encode(),e['after'].encode();need(inverse.count(y)==e['count'],'whole parent-source reader inverse cardinality');inverse=inverse.replace(y,x)
 need(inverse==original and pin(derived)==derivation['derived'] and derivation['only_invoked_entrypoint']=='complete_sources' and derivation['old_native_admission_or_observation_invoked'] is False,'entire original3395 reader restored and used only for source predicates')
 scope=dict(__name__='fma_complete_original3395_parent_source_only',__file__=str(here/'basis-admission3395.py'))
 exec(compile(derived,str(here/'basis-admission3395.py')+':whole-parent-source-contract','exec',dont_inherit=True,optimize=0),scope)
 previous=json.loads(bind(here/'basis-cold-contract3395.json',contract['previous_contract_pin']))
 need(scope['SOURCE']==previous['config']['source_pin'] and scope['NATIVE'] is None and scope['PAIR'] is None and scope['BUILDS'] is None,'original source identity; no old native observation transferred')
 result=scope['complete_sources'](Path(previous['config']['output']),parent_report,bind)
 need(result==previous,'all original3395 source, Q60, SSA, routing and complete-parent gates executed')
 return previous
def _original_fma_parent_source(parent_report,contract,bind):
 here=Path(__file__).resolve().parent
 derivation=json.loads(bind(here/'fma-parent-source-reader-inverse.json',contract['parent_source_reader_derivation_pin']))
 original=bind(here/'basis-admission-fma.py',derivation['basis']);derived=original
 for e in derivation['edits']:
  x,y=e['before'].encode(),e['after'].encode();need(derived.count(x)==e['count'] and y not in derived,'whole FMA source-reader forward cardinality');derived=derived.replace(x,y)
 inverse=derived
 for e in reversed(derivation['edits']):
  x,y=e['before'].encode(),e['after'].encode();need(inverse.count(y)==e['count'],'whole FMA source-reader inverse cardinality');inverse=inverse.replace(y,x)
 need(inverse==original and pin(derived)==derivation['derived'] and derivation['only_invoked_entrypoint']=='complete_sources' and derivation['old_native_admission_or_observation_invoked'] is False,'entire FMA parent source reader; no prior native qualification')
 scope=dict(__name__='I64_complete_original_fma_parent_source_only',__file__=str(here/'basis-admission-fma.py'))
 exec(compile(derived,str(here/'basis-admission-fma.py')+':whole-parent-source-contract','exec',dont_inherit=True,optimize=0),scope)
 previous=json.loads(bind(here/'basis-cold-contract-fma.json',contract['previous_contract_pin']))
 need(scope['SOURCE']==previous['config']['source_pin'] and scope['NATIVE'] is None and scope['PAIR'] is None and scope['BUILDS'] is None,'exact original FMA source-only identity')
 result=scope['complete_sources'](Path(previous['config']['output']),parent_report,bind)
 need(result==previous,'every complete original FMA and earlier parent source predicate executed')
 return previous
def _complete_I64_source_replay(path,expected,contract,parent_path,parent_proof_path,bind):
 here=Path(__file__).resolve().parent;path=Path(path);original=bind(path,expected)
 journal=json.loads(bind(here/'source-composer-audit-scope-inverse.json',contract['source_composer_audit_scope_inverse_pin']))
 need(pin(original)==journal['basis'] and journal['original_audit_callback_body_unchanged'] is True and journal['all_original_function_bodies_unchanged'] is True,'whole actual source composer and original audit callback')
 derived=original
 for e in journal['edits']:
  x,y=e['before'].encode(),e['after'].encode();need(derived.count(x)==e['count'] and y not in derived,'whole source-audit registration forward cardinality');derived=derived.replace(x,y)
 recovered=derived
 for e in reversed(journal['edits']):
  x,y=e['before'].encode(),e['after'].encode();need(recovered.count(y)==e['count'],'whole source-audit registration inverse cardinality');recovered=recovered.replace(y,x)
 need(recovered==original and pin(derived)==journal['derived'] and len(journal['edits'])==1 and journal['edits'][0]==dict(before='sys.addaudithook(audit)',after='_REGISTER_SOURCE_AUDIT(audit)',count=1),'sole library lifetime adaptation; every original predicate retained')
 active={'value':True,'registrations':0}
 def register(callback):
  need(active['value'] and active['registrations']==0 and callable(callback),'one complete original source audit hook')
  active['registrations']+=1
  def scoped(event,args):
   if active['value']:callback(event,args)
  sys.addaudithook(scoped)
 scope=dict(__name__='I64_complete_actual_source_replay',__file__=str(path),_REGISTER_SOURCE_AUDIT=register)
 try:
  exec(compile(derived,str(path)+':complete-scoped-audit','exec',dont_inherit=True,optimize=0),scope)
  need(active['registrations']==1 and scope['AUDIT']==dict(process_attempts=0,network_attempts=0),'original audit enabled throughout the entire source call')
  candidate,report=scope['compose'](Path(parent_path),Path(parent_proof_path))
  need(scope['AUDIT']==dict(process_attempts=0,network_attempts=0),'original complete source proof made no forbidden process or network attempt')
 finally:active['value']=False
 need(bind(path,expected)==original,'whole original composer unchanged after complete execution')
 for p,w in scope['CAPTURE'].items():bind(p,w)
 return candidate,report
def complete_sources(paired,a,bind):
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(a['schema']=='heptatorch.training-fma3395-int64-argument.source.v1' and a['status']=='PASS_COMPLETE_TRAINING_FMA3395_INT64_ARGUMENT_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3395 and a['all_complete_inputs_unchanged'] is True,'whole actual I64 argument source gate')
 need(a['parent_producer_reexecuted'] is True and a['audit']==dict(process_attempts=0,network_attempts=0) and not any(a[k] for k in ('native_built','native_executed','Torch_executed','numerical_qualification_transferred','runtime_qualified')),'complete parent regeneration and original source-only boundary')
 need(a['inputs']==contract['source_inputs'] and a['parents']==contract['parents'] and len(a['inputs'])==89 and len(a['parents'])==1,'all exact actual source inputs and immediate complete parent')
 need(a['parent']==contract['parent_source_pin'] and a['parent_source_admission']==contract['parent_source_report_pin'] and a['parent_source_path']==contract['parent_source_path'] and a['parent_source_report_path']==contract['parent_source_report_path'],'complete original FMA parent and exact physical proof paths')
 parent=bind(a['parent_source_path'],a['parent']);parent_proof=bind(a['parent_source_report_path'],a['parent_source_admission'])
 need(json.loads(parent_proof)==a['parent_report'],'the entire embedded FMA proof equals its physically read original')
 previous=_original_fma_parent_source(a['parent_report'],contract,bind)
 for mapping in (previous['source_inputs'],previous['parents']):
  need(all(a['inputs'].get(path)==expected for path,expected in mapping.items()),'all complete original FMA producer and inherited parent inputs preserved')
 need(len(previous['source_inputs'])==73 and len(previous['parents'])==1 and len(C['source_producer_inputs'])==14,'complete original73 inputs and all14 I64 producer files')
 for relative,w in C['source_producer_inputs'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'contained complete I64 producer input');bind(Path(C['source_repository'])/rel,w)
 producer='tools/current_runtime/training_fma3395_int64_argument_v1/compose.py'
 recreated,replayed=_complete_I64_source_replay(Path(C['source_repository'])/producer,C['source_producer_inputs'][producer],contract,a['parent_source_path'],a['parent_source_report_path'],bind)
 need(recreated==bind(C['source'],SOURCE) and replayed==a,'the complete original current composer reproduced every source byte and entire source proof')
 graft=a['graft']
 need(graft['status']=='PASS_COMPLETE_PARENT_AND_TARGET_INVERSE' and graft['functions']==3395 and graft['unchanged_function_bodies']==3394 and graft['entire_parent_recovered'] is True and graft['original_region_inverse'] is True and graft['target']=='ranknmm_restore_v1_previous_argument','entire one-function inverse and every unchanged original function')
 need(len(a['whole_function_provenance'])==3395 and [r['function'] for r in a['whole_function_provenance'] if r['changed']]==[graft['target']],'complete source census and exact sole changed function')
 need(a['all3395_function_SSA_checked'] is True and a['strict_parser']['functions']==3395 and a['original_native_highest_SSA_slot_limit']==2047 and a['actual_source_highest_SSA_slot']<=2047,'all original strict parser and SSA limits')
 need(len(a['whole_kernel_helper_proof']['whole_helper_definitions'])==7 and len(a['complete_kernel_admission']['kernel_admission_closure'])==170 and a['complete_kernel_admission']['kernel_prelude_putw_callers']==['terror'],'all original seven whole kernel helpers and entire170 admission closure')
 need(tuple(a['complete_boundary'][k] for k in ('cases','leaves','unfinished_branches','discarded_branches'))==(14,22,0,0),'entire unsigned boundary proof without discarded paths')
 need(len(a['behavior_controls'])==6 and all(x['status']=='PASS_EXPECTED_BEHAVIOR_REJECTION' for x in a['behavior_controls']) and len(a['static_corruption_controls'])==3 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in a['static_corruption_controls']),'all six actual behavior and three actual structural corruption controls reexecuted')
 for mapping in (a['inputs'],a['parents']):
  for path,w in mapping.items():bind(path,w)
 bind(C['source_report'],contract['source_proof_pin'])
 need(Path(C['output'])==paired and C['source_pin']==SOURCE and C['source_report_pin']==contract['source_proof_pin'],'exact actual I64 cold and source physical paths')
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
 need(p['schema']=='heptatorch.training-fma3395-int64-argument.paired-cold.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3395 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['complete_products_and_reports_reread_after_both_builds'] is True and p['complete_frozen_builder_copies'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False and p['previous_numerical_qualification_transferred'] is False and p['parent_producers_regenerated_here'] is False and p['full_pytorch_rewrite_complete'] is False,'exact actual3395 dense cold pair and limited source scope')
 package=REPO/'tools/current_runtime/training_fma3395_int64_argument_cold_v1'
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(json.loads(bind(package/'actual-config.json',contract['config_pin']))==C,'entire actual cold argv configuration')
 need(json.loads(bind(package/'builder-lock.json',contract['builder_contract_pin']))==contract['builder_contract'],'entire original dense builder lock')
 bind(package/'run.py',contract['cold_driver_pin']);bind(C['supervisor'],SUPERVISOR)
 lock=json.loads(bind(package/'build-inputs-lock.json',contract['cold_source_lock_pin']))
 need(lock['schema']=='heptatorch.training-fma3395-int64-argument.complete-cold-inputs.v1' and lock['files']==contract['cold_source_inputs'],'all thirteen complete new cold producer files, including both whole original controller inverses')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact cold producer');bind(REPO/rel,w)
 need(all(C[k]==contract['builder_contract'][k] for k in ('builder','builder_pins','compiler','linker','tool_pins','supervisor')),'original eight dense builder and tool contract')
 expected={str(package/'actual-config.json'):contract['config_pin'],str(package/'run.py'):contract['cold_driver_pin'],str(package/'builder-lock.json'):contract['builder_contract_pin'],C['source']:SOURCE,C['source_report']:contract['source_proof_pin'],C['supervisor']:SUPERVISOR}
 controller=_complete_source_module(package/'run.py',contract['cold_driver_pin'],'I64_whole_original_cold_controller',bind)
 controller_inputs=controller.validate_controller()
 controller_names=('run.py','basis-FMA-run.py','basis-joint3395-run.py','basis-FMA-controller-inverse.json','controller-inverse.json')
 need(controller_inputs=={str(package/name):contract['cold_source_inputs']['tools/current_runtime/training_fma3395_int64_argument_cold_v1/'+name] for name in controller_names},'both entire original cold-controller inverses and exact physical input population')
 for path,w in controller_inputs.items():bind(path,w)
 expected.update(controller_inputs)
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
 need(profile['schema']=='heptatorch.training-fma3395-int64.observed-pair.v1' and profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['native_application_executed'] is False and profile['Torch_executed'] is False and profile['numerical_qualification_transferred'] is False,'a completed full cold reader is required')
 result=_admit_observation(Path(paired),profile)
 need(read(profile_path)==raw,'complete frozen execution profile unchanged')
 result['execution_profile']=pin(raw)
 return result

