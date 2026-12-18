#!/usr/bin/env python3
import ast,hashlib,json
from pathlib import Path
ROOT=Path('/tmp/heptatorch-root-empty48-primary-v1/repository')
OUT=Path(__file__).resolve().parent/'repository-v2/tests/training_joint3368_shared_v1'
OLD=ROOT/'tests/training_rankn3271_native_v1'
COLD=ROOT/'tools/current_runtime/f64_training_joint3368_cold_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(x):return json.dumps(x,sort_keys=True,indent=2)+'\n'
OUT.mkdir(parents=True,exist_ok=False)
raw=(OLD/'admission.py').read_bytes();basis=raw.decode();assert pin(raw)==dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351')
for old,new in [('admission.py','basis-admission3271.py'),('basis-admission3227.py','basis-admission3227.py'),('admission-inverse.json','original-admission3271-inverse.json'),('observe.py','basis-observe3271.py')]:
 (OUT/new).write_bytes((OLD/old).read_bytes())
config_raw=(COLD/'actual-config.json').read_bytes();config=json.loads(config_raw)
proof_raw=(ROOT.parent/'recovery/joint3368-source-v2-complete-proof.json').read_bytes();proof=json.loads(proof_raw)
contract=dict(schema='heptatorch.training-joint3368.complete-cold-reader-contract.v1',config=config,config_pin=pin(config_raw),source_proof_pin=pin(proof_raw),source_inputs=proof['inputs'],parents=proof['parents'],builder_contract=json.loads((COLD/'builder-lock.json').read_bytes()),builder_contract_pin=pin((COLD/'builder-lock.json').read_bytes()),cold_driver_pin=pin((COLD/'run.py').read_bytes()),cold_source_lock_pin=pin((COLD/'build-inputs-lock.json').read_bytes()),cold_source_inputs=json.loads((COLD/'build-inputs-lock.json').read_bytes())['files'])
(OUT/'cold-contract.json').write_text(dump(contract));contract_pin=pin((OUT/'cold-contract.json').read_bytes())
text=basis;edits=[]
def edit(a,b,count=1):
 global text
 assert a!=b and text.count(a)==count,(a[:120],text.count(a),count)
 text=text.replace(a,b);edits.append(dict(before=a,after=b,count=count))
def function(name):return ast.get_source_segment(basis,next(x for x in ast.parse(basis).body if isinstance(x,ast.FunctionDef) and x.name==name))
header='''#!/usr/bin/env python3
"""Read both actual dense3368 cold trees and the complete unchanged source contract."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=11037028,sha256='5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c')
NATIVE=None # supplied only by a completed actual observation
PAIR=None # supplied only by a completed actual observation
BUILDS=None # supplied only by a completed actual observation
CONTRACT_PIN=CONTRACT_LITERAL
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/tmp/HeptaTorch-training-joint3368-paired-H-v1/repository')
'''.replace('CONTRACT_LITERAL',repr(contract_pin))
edit(basis[:basis.index('def need')],header)
validate='''def validate_inverse():
 here=Path(__file__).resolve().parent
 original=read(here/'basis-admission3227.py');previous=read(here/'basis-admission3271.py');derived=read(Path(__file__).resolve())
 old_raw=read(here/'original-admission3271-inverse.json');new_raw=read(here/'admission-inverse.json')
 need(pin(original)==dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3'),'entire original3227 reader')
 need(pin(previous)==dict(bytes=11492,sha256='d813b90dafc99ef8558f9174e960b3187746a0cf4adf7f997e52854cc1536351'),'entire original3271 reader')
 for before,after,proof in ((original,previous,json.loads(old_raw)),(previous,derived,json.loads(new_raw))):
  need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'each whole cold-reader derivation')
  inverse=after
  for e in reversed(proof['edits']):
   a,b=e['before'].encode(),e['after'].encode();need(inverse.count(b)==e['count'],'whole cold-reader inverse cardinality');inverse=inverse.replace(b,a)
  need(inverse==before,'each entire original cold reader restored without fragments')
 return {str(here/'basis-admission3227.py'):pin(original),str(here/'basis-admission3271.py'):pin(previous),str(here/'original-admission3271-inverse.json'):pin(old_raw),str(here/'admission-inverse.json'):pin(new_raw)}'''
edit(function('validate_inverse'),validate)
complete='''def complete_sources(paired,a,bind):
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(a['status']=='PASS_COMPLETE_TRAINING_JOINT3368_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3368 and a['all_complete_inputs_unchanged'] is True,'whole actual3368 source gate')
 need(a['complete_parent_producers_regenerated'] is False and a['native_executed'] is False and a['Torch_executed'] is False and a['previous_numerical_qualification_transferred'] is False,'source composition does not claim fresh parent producer or numerical qualification')
 need(a['graft']['joint_parent_complete_inverse'] is True and a['graft']['training_parent_complete_ordered_projection'] is True and a['graft']['conflicts']==[] and a['graft']['added_name_collisions']==[],'both complete original parent projections without collisions')
 need(a['inputs']==contract['source_inputs'] and a['parents']==contract['parents'] and len(a['parents'])==3,'every exact source input and all three entire original parents')
 need(a['structure']['entire_native_call_graph_acyclic'] is True and a['structure']['entire_public_routing']['entire_u64_domain_partitioned'] is True,'whole original ABI/DAG/readonly/routing result')
 routes=a['structure']['entire_public_routing'];need(len(routes['complete_scalar_handler_closure'])==20 and len(routes['real_corruption_controls'])==12 and all(r['rejected'] for r in routes['real_corruption_controls']),'all complete ScalarType dependencies and original routing controls')
 need(len(C['source_producer_inputs'])==34,'all34 frozen source admission files')
 for relative,w in C['source_producer_inputs'].items():
  rel=Path(relative);need(not rel.is_absolute() and '..' not in rel.parts,'safe complete source input');bind(Path(C['source_repository'])/rel,w)
 for mapping in (a['inputs'],a['parents']):
  for path,w in mapping.items():bind(path,w)
 bind(C['source'],SOURCE);bind(C['source_report'],contract['source_proof_pin'])
 need(Path(C['output'])==paired and C['source_pin']==SOURCE and C['source_report_pin']==contract['source_proof_pin'],'exact actual source/cold physical paths')
 return contract'''
edit(function('complete_sources'),complete)
edit("frozen['functions']==3271", "frozen['functions']==3368")
edit("'explicit actual3271 image observations'", "'explicit actual3368 image observations'")
edit("need(p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3271 and p['math_profile']=='avx2_ha' and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False,'exact new training/rankn3271 cold pair')", "need(p['schema']=='heptatorch.training-joint3368.paired-cold.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3368 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['complete_products_and_reports_reread_after_both_builds'] is True and p['complete_frozen_builder_copies'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False and p['previous_numerical_qualification_transferred'] is False and p['parent_producers_regenerated_here'] is False and p['full_pytorch_rewrite_complete'] is False,'exact actual3368 dense cold pair and limited source scope')")
start=text.index(" package=REPO/'tools/current_runtime/f64_training_rankn_union_v1'");end=text.index(" bind(paired/'composed/aggregate.hepta',SOURCE)",start)
edit(text[start:end],""" package=REPO/'tools/current_runtime/f64_training_joint3368_cold_v1'
 contract=json.loads(bind(Path(__file__).resolve().with_name('cold-contract.json'),CONTRACT_PIN));C=contract['config']
 need(json.loads(bind(package/'actual-config.json',contract['config_pin']))==C,'entire actual cold argv configuration')
 need(json.loads(bind(package/'builder-lock.json',contract['builder_contract_pin']))==contract['builder_contract'],'entire original dense builder lock')
 bind(package/'run.py',contract['cold_driver_pin']);bind(C['supervisor'],SUPERVISOR)
 lock=json.loads(bind(package/'build-inputs-lock.json',contract['cold_source_lock_pin']))
 need(lock['schema']=='heptatorch.training3368.frozen-cold-driver-inputs.v1' and lock['files']==contract['cold_source_inputs'],'all four complete new cold producer files')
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
""")
edit("p['source_admission']","p['source_report']")
edit("need(a['status']=='PASS_COMPLETE_JOINT_SOURCE' and a['source']==SOURCE and a['functions']==3271 and a['math_profile']=='avx2_ha' and a['whole_parent_inverse'] is True,'whole original joint source gate')", "need(pin(read(paired/'composed/source-admission.json'))==contract['source_proof_pin'],'entire fixed actual source proof with every original predicate')")
edit("paired/'source/partition.json'","paired/'partition/partition.json'")
edit("part['functions']==3271", "part['functions']==3368")
edit("paired/'source/manifest.json'", "paired/'partition/manifest.json'")
edit("part=json.loads(bind(paired/'partition/partition.json'))", "part=json.loads(bind(paired/'partition/partition.json',p['partition']))")
edit("need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==UNITS and len(record['products'])==PRODUCTS,'exact whole product record')", "products=json.loads(bind(paired/(label+'-products.json'),record['products']))\n  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['source']==SOURCE and record['units']==UNITS and record['processes']==UNITS+1 and record['product_count']==len(products)==PRODUCTS,'exact whole original dense product record')")
edit("b['functions']==3271", "b['functions']==3368")
edit("need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')", "need(b['limits']['image_bytes']==16777216 and b['limits']['objects']==64 and b['limits']['instructions']==8192 and b['limits']['functions']==256 and b['linker_image16_derivation']['complete_original_source_inverse'] is True and b['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e','whole original native limits and linker inverse')\n  need(b['units'][-1]['name']=='owners' and b['units'][-1]['source_sha256']==C['builder_pins']['tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta']['sha256'],'entire actual ScalarType diagnostic-preserving Owner body')")
edit("and r['stderr_bytes']==0,'all actual successful compiler/linker receipts'", "and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'all actual successful compiler/linker receipts'")
edit("   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))", "   if f.is_dir():continue\n   need(stat.S_ISREG(f.lstat().st_mode) and f.lstat().st_nlink==1,'only regular single-link cold products')\n   if f!=root/'build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))")
edit("need(actual==record['products'],'all and only complete actual cold products and modes')", "required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}\n  for unit in b['units']:required.update(unit['name']+suffix for suffix in ('.hepta','.o','.stderr'))\n  need(set(actual)==required and actual==products,'all and only complete actual cold products and modes')")
edit("need([x['stage'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')", "need([x['phase'] for x in p['processes']]==['partition','native-first','native-second'],'all three actual dense cold stages; original source gate is separately bound')")
edit("row['stage']", "row['phase']",1)
edit("intent['timeout_seconds']==r['timeout_seconds']", "intent['timeout_seconds']==r['timeout_seconds']==2400")
edit("  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')", "  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')")
edit("'heptatorch.training-rankn3271.observed-pair.v1'", "'heptatorch.training-joint3368.observed-pair.v1'")
edit("and profile['native_application_executed'] is False and profile['numerical_qualification_transferred'] is False", "and profile['native_application_executed'] is False and profile['Torch_executed'] is False and profile['numerical_qualification_transferred'] is False")
inverse=text
for e in reversed(edits):
 assert inverse.count(e['after'])==e['count'],e['before'][:100]
 inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==raw
compile(text,str(OUT/'admission.py'),'exec')
(OUT/'admission.py').write_text(text)
(OUT/'admission-inverse.json').write_text(dump(dict(schema='heptatorch.training-joint3368.admission.whole-inverse.v1',basis=pin(raw),derived=pin(text.encode()),edits=edits,whole_original_reader_inverse=True,dense_schema_and_complete_source_scope_explicit=True)))
print(dump(dict(status='PREPARED_COMPLETE_ADMISSION_SOURCE_ONLY',output=str(OUT),admission=pin(text.encode()),edits=len(edits),contract=contract_pin,native_executed=False)))
