#!/usr/bin/env python3
"""One complete source/reference/two-cold/native96/raw-replay attempt."""
import hashlib,importlib.util,json,os,sys,time,traceback,urllib.request
from pathlib import Path
SPEC=json.loads(Path(__file__).with_name('actual-spec.json').read_bytes())
G=Path(SPEC['group']);D=Path(SPEC['gate_root']);BR=Path(SPEC['build_root']);R=BR/'repository'
P=D/'tests/combined_training_owner3397_binary96_r148_v1';C=BR/'build';OLD_READER=Path(SPEC['original_reader_repository'])
def need(value,message):
 if not value:raise ValueError(message)
def pin(path):
 p=Path(path);need(p.is_file() and not p.is_symlink(),'regular exact file: '+str(p))
 with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=sha)
def save(path,value):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def fixed(path,expected):
 need(pin(path)==expected,'complete immutable identity: '+str(path))
 return Path(path).read_bytes()
def restore(root,inventory,source_ref=None,source_prefix=None):
 source_ref=SPEC['source_ref'] if source_ref is None else source_ref
 source_prefix=SPEC['source_prefix'] if source_prefix is None else source_prefix
 records={}
 for relative,expected in sorted(inventory.items()):
  target=root/relative;need(not target.is_symlink(),'no source symlink')
  if target.exists():fixed(target,expected);action='whole-existing-equal'
  else:
   url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+source_ref+'/'+source_prefix+relative
   save(G/'last-source-download.json',dict(target=str(target),relative=relative,source_ref=source_ref,source_prefix=source_prefix,expected=expected))
   with urllib.request.urlopen(url,timeout=90) as response:
    need(response.status==200,'fixed Git file HTTP200');raw=response.read(expected['bytes']+1)
   need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==expected,'entire fixed Git source: '+relative)
   target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
   fixed(target,expected);action='created-exact-whole'
  records[relative]=dict(**expected,path=str(target),action=action)
 return records
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def only_arg(argv,name):
 need(argv.count(name)==1,'one original actual argument '+name);return argv[argv.index(name)+1]
def profile(scope,native=False):
 return dict(schema='heptatorch.training-joint3368.binary96.complete-controller-resource.v1',scope=scope,
  startup_disk_bytes=(8 if native else 3)<<30,disk_reserve_bytes=2<<30,
  startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,
  group_output_cap_bytes=(4096 if native else 256)<<20,
  stop_before_group_bytes=(3584 if native else 224)<<20,sample_interval_seconds=2,
  timeout_seconds=3900 if native else 1800,original_inner_native_resource_profile_unchanged=True,
  original_complete_PID_EOF_Owner_numerical_and_reference_predicates_unchanged=True)
def execute(label,argv,timeout,native=False):
 limits=profile(label,native);initial=resource.observation(G,G)
 save(G/'requests'/(label+'.json'),dict(argv=argv,timeout=timeout,profile=limits,initial=initial))
 need(resource.violation(initial,limits,startup=True) is None,'original startup resource guard: '+label)
 process=resource.execute(argv,G/'controls'/label,timeout,G,G,limits)
 save(G/'controls'/label/'complete-process.json',process)
 result['stages'].append(dict(label=label,process=process));save(G/'report.json',result)
 need(process.get('exit_code')==0 and process.get('stdout_EOF') is True and process.get('stderr_EOF') is True
  and not process.get('resource_violation') and not process.get('timed_out') and not process.get('forced_cleanup')
  and not process.get('cleanup_errors') and not process.get('running_descendants_after_cleanup') and not process.get('execution_error'),'whole original process: '+label)
 need((G/'controls'/label/'runner.stderr').read_bytes()==b'','entire empty original stderr: '+label)
 need(resource.violation(resource.observation(G,G),limits) is None,'continuous original resource guard: '+label)
 print(label+': complete',flush=True)
def argv_fields(values):
 result=[]
 for key,value in values.items():result.extend(['--'+key,str(value)])
 return result
def complete_controller_inverse():
 import ast
 here=Path(__file__).resolve().parent;proof=json.loads((here/'controller-inverse.json').read_bytes())
 before=fixed(here/'basis-controller3368.py',proof['original']);after=fixed(Path(__file__).resolve(),proof['effective'])
 text=after.decode()
 for edit in reversed(proof['edits']):
  need(text.count(edit['after'])==edit['count'],'whole controller inverse cardinality');text=text.replace(edit['after'],edit['before'])
 need(text.encode()==before,'entire original10684-byte96 controller restored')
 def function(raw,name):
  source=raw.decode();nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name]
  need(len(nodes)==1,'one complete original controller function '+name);return ast.get_source_segment(source,nodes[0]).encode()
 for name,want in proof['unchanged_functions'].items():
  left=function(before,name);right=function(after,name)
  need(left==right and dict(bytes=len(right),sha256=hashlib.sha256(right).hexdigest())==want,'every whole original controller/resource function '+name)
 original=json.loads(fixed(here/'basis-spec3368.json',proof['original_spec']))
 for key in ('gate_inputs','binding_inputs','reader_build_inputs','gate_root','reference','source_ref','binding_source_ref','build_source_ref','source_prefix'):
  need(SPEC[key]==original[key],'entire original physical reference and helper census '+key)
 need(SPEC['original_reader_repository']==original['build_root']+'/repository','all five original builder helpers remain at their original physical root')
 need(len(SPEC['successor_inputs'])==86,'all72 shared and14 consumer successors retained')
 return proof
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete controller')
controller_inverse=complete_controller_inverse()
G.mkdir(parents=True,exist_ok=False);started=time.monotonic()
result=dict(schema='heptatorch.combined3397.binary96.complete-H-gate-attempt.r148.v1',status='RUNNING',
 stages=[],source_ref=SPEC['source_ref'],binding_source_ref=SPEC['binding_source_ref'],successor_source_ref=SPEC['successor_source_ref'],Torch_executed=False,new_cold_build_executed=False,
 all96_PyTorch_numeric_equivalence_claimed=False)
try:
 save(G/'request-spec.json',SPEC)
 save(G/'whole-controller-inverse.json',controller_inverse)
 gate_restore=restore(D,SPEC['gate_inputs']);save(G/'gate-source-restoration.json',gate_restore)
 build_restore=restore(OLD_READER,SPEC['reader_build_inputs'],SPEC['build_source_ref'],'');save(G/'complete-reader-helpers-restoration.json',build_restore)
 need(len(gate_restore)==277 and len(build_restore)==5,'complete original gate plus actual builder-reader sources')
 binding_restore=restore(D,SPEC['binding_inputs'],SPEC['binding_source_ref'],'');save(G/'binding-successor-restoration.json',binding_restore)
 need(len(binding_restore)==39,'every complete independent binding-only source')
 successor_restore=restore(D,SPEC['successor_inputs'],SPEC['successor_source_ref'],'');save(G/'combined3397-successor-restoration.json',successor_restore)
 need(len(successor_restore)==86,'all complete72 shared and14 consumer files')
 resource_path=D/'tools/ci/common2699_original_groups_v1/resource.py'
 fixed(resource_path,dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'))
 fixed(D/'tests/current_runtime_process.py',dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 resource=module(resource_path,'binary3161_complete_original_controller_resource')
 pair=json.loads(fixed(C/'report.json',SPEC['paired_report']))
 need(pair['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and pair['functions']==3397 and pair['schema']=='heptatorch.combined-training-owner3397.paired-cold.r148.v1' and pair['complete_frozen_builder_copies'] is True and pair['complete_products_and_reports_reread_after_both_builds'] is True and pair['parent_producers_regenerated_here'] is False
  and pair['source']==SPEC['source'] and pair['native']==SPEC['native'] and pair['complete_products_identical'] is True
  and pair['all_inputs_unchanged'] is True and pair['native_application_executed'] is False and pair['numerical_qualification_transferred'] is False,
  'complete actual3397 dense pair; the shared reader rereads the entire source proof, four immediate and seven ancestor inverses, original builders and every process; their producers were not rerun here')
 fields={'binary':C/'native-first/heptatorch','build-report':C/'native-first/build.json',
  'aggregate':C/'composed/aggregate.hepta','paired-report':C/'report.json','build-repository':R}
 fixed(fields['aggregate'],SPEC['source']);fixed(fields['binary'],SPEC['native'])
 save(G/'actual-original-binding-arguments.json',{k:str(v) for k,v in fields.items()})
 py=[sys.executable,'-I','-S','-B']
 execute('source-and-full-physical-reference',py+[str(P/'check.py'),'--reference',SPEC['reference'],'--aggregate',str(fields['aggregate']),'--output',str(G/'source-check/report.json')],900)
 for label in ('run','gate_stage'):
  execute('help-'+label,py+[str(P/(label+'.py')),'--help'],120)
 execution_lock=Path(SPEC['execution_lock_path']);observed=json.loads(fixed(execution_lock,SPEC['execution_lock']))
 need(observed['schema']=='heptatorch.combined3397.observed-pair.r148.v1','actual complete3397 root admission schema')
 save(G/'original-shared-admission-profile.json',observed)
 need(observed['status']=='PASS_OBSERVED_COMPLETE_PAIR' and observed['functions']==3397 and observed['math_profile']=='avx2_ha'
  and observed['source']==SPEC['source'] and observed['native']==SPEC['native'] and observed['paired_report']==SPEC['paired_report']
  and observed['native_application_executed'] is False and observed['Torch_executed'] is False and observed['numerical_qualification_transferred'] is False,
  'actual complete original root reader admission, no guessed image or parent numerical qualification')
 fields.update({'execution-lock':execution_lock,'execution-lock-sha256':pin(execution_lock)['sha256']})
 result['complete_observed_profile']=pin(execution_lock);save(G/'report.json',result)
 reports={}
 for mode in ('native','replay'):
  args=py+[str(P/'gate_stage.py')]+argv_fields(fields)+['--mode',mode,'--reference',SPEC['reference'],'--output',str(G/mode)]
  if mode=='replay':args+=['--evidence',str(G/'native/execution')]
  execute('complete96-'+mode,args,3900,True)
  report_path=G/mode/'execution/report.json';report=json.loads(report_path.read_bytes())
  expected='PASS_96_F64_BINARY_BOUNDED_GATE'+('_FULL_RAW_REPLAY' if mode=='replay' else '')
  need(report['status']==expected and report['cases']==report['sessions']==96 and report['failed_cases']==0
   and report['actual_backward_calls']==237 and report['genuine_Saved_errors']==12
   and report['new_same_shape_both_grad_cases']==84 and report['legacy_single_grad_numeric_cases']==1
   and report['unchanged_or_deferred_refusal_cases']==11 and report['all96_PyTorch_numeric_equivalence_claimed'] is False,
   'complete96 original population with explicit supported/control scopes')
  reports[mode]=report;result[mode]=dict(report=pin(report_path),status=report['status'],frames=report['frames'],owner_reads=report['owner_reads'])
  save(G/'report.json',result)
 need(reports['native']['results']==reports['replay']['results'],'entire96 independently reconstructed results and all original raw streams')
 for root,inventory in ((D,SPEC['gate_inputs']),(OLD_READER,SPEC['reader_build_inputs']),(D,SPEC['binding_inputs']),(D,SPEC['successor_inputs'])):
  for relative,expected in inventory.items():fixed(root/relative,expected)
 result.update(status='PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_FULL_RAW_REPLAY',
  all_complete_source_inputs_unchanged=True,complete_results_equal=True,cases=96,numeric_cases=85,
  new_same_shape_both_grad_cases=84,old_numeric_controls=1,unchanged_scope_refusal_controls=11,
  actual_backward_calls=237,genuine_Saved_errors=12,source=SPEC['source'],native_image=SPEC['native'])
except BaseException:
 result.update(status='FAIL_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_ATTEMPT_RETAINED',traceback=traceback.format_exc());raise
finally:
 result['elapsed_seconds']=time.monotonic()-started;save(G/'report.json',result)
print(json.dumps({k:result[k] for k in ('status','elapsed_seconds','cases','numeric_cases','unchanged_scope_refusal_controls')}),flush=True)
