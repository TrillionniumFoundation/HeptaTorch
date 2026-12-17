#!/usr/bin/env python3
"""Actual complete source-only union; no compiler, native image, or Torch is run."""
import hashlib,importlib.util,json,os,stat,sys,time,traceback,urllib.request
from pathlib import Path
S=json.loads(Path(__file__).with_name('H-source-spec-v1.json').read_bytes())
G=Path(S['group']);R=G/'repository';P=R/S['package']
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(path):
 p=Path(path);need(p.is_file() and not p.is_symlink(),'whole regular file '+str(p))
 with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=sha)
def save(path,data):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
def put(path,raw):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def fullprocess(label,argv,timeout):
 initial=resource.observation(G,G);save(G/'requests'/(label+'.json'),dict(argv=argv,timeout=timeout,initial=initial,profile=LIMITS))
 need(resource.violation(initial,LIMITS,startup=True) is None,'whole source startup reserve')
 process=resource.execute(argv,G/'processes'/label,timeout,G,G,LIMITS)
 save(G/'processes'/label/'process.json',process);result['processes'][label]=process;save(G/'report.json',result)
 need(process.get('exit_code')==0 and process.get('stdout_EOF') is True and process.get('stderr_EOF') is True
  and not process.get('forced_cleanup') and not process.get('timed_out') and not process.get('execution_error')
  and not process.get('resource_violation') and not process.get('cleanup_errors') and not process.get('running_descendants_after_cleanup'),'entire original PID/EOF process '+label)
 need((G/'processes'/label/'runner.stderr').read_bytes()==b'','whole original empty stderr')
 need(resource.violation(resource.observation(G,G),LIMITS) is None,'original source continuous reserves')
 print(label+': complete',flush=True)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source producer')
G.mkdir(parents=True,exist_ok=False);started=time.monotonic()
result=dict(schema='heptatorch.f64-training-union.actual-source-attempt.v1',status='RUNNING',processes={},native_executed=False,Torch_executed=False,runtime_qualified=False)
try:
 save(G/'request-spec.json',S);restored={};original_pins={}
 for rel,expected in sorted(S['inherited_inputs'].items()):
  candidates=[Path(root)/rel for root in S['donor_repositories'] if (Path(root)/rel).exists()]
  need(candidates,'actual whole frozen donor file exists: '+rel)
  source=candidates[0];need(pin(source)==expected,'entire actual original donor '+str(source))
  destination=R/rel;put(destination,source.read_bytes());os.chmod(destination,stat.S_IMODE(source.stat().st_mode))
  need(pin(destination)==expected,'entire new physical producer copy')
  restored[rel]=dict(source=str(source),target=str(destination),**expected);original_pins[str(source)]=expected
 save(G/'complete-original-source-restoration.json',restored)
 for name,expected in S['own_inputs'].items():
  url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+S['source_ref']+'/'+S['package']+name
  with urllib.request.urlopen(url,timeout=90) as response:
   need(response.status==200,'fixed source HTTP200');raw=response.read(expected['bytes']+1)
  need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==expected,'whole immutable authored source '+name)
  put(P/name,raw);need(pin(P/name)==expected,'entire authored file after creation')
 resource_path=Path(S['original_resource'])
 need(pin(resource_path)==dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'),'whole unchanged original resource controller')
 spec=importlib.util.spec_from_file_location('f64_union_original_process_resource',resource_path);resource=importlib.util.module_from_spec(spec);sys.modules[spec.name]=resource;spec.loader.exec_module(resource)
 LIMITS=dict(schema='heptatorch.f64-training-union.source-only-resource.v1',startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,
  startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=256<<20,stop_before_group_bytes=224<<20,
  sample_interval_seconds=2,timeout_seconds=1800,native_or_Torch_execution=False,original_complete_process_inverse_unchanged=True)
 save(G/'resource-start.json',dict(profile=LIMITS,actual=resource.observation(G,G)))
 py=[sys.executable,'-I','-S','-B']
 fullprocess('freeze',py+[str(P/'freeze_lock.py')],300)
 argv=py+[str(P/'compose.py')]
 for name,value in S['actual_parent_arguments'].items():argv+=['--'+name,value]
 argv+=['--output',str(G/'source')]
 parent_pins={value:pin(value) for value in S['actual_parent_arguments'].values()};save(G/'parent-inputs-before.json',parent_pins)
 fullprocess('complete-source',argv,1800)
 proof=json.loads((G/'source/source-admission.json').read_bytes())
 need(proof['status']=='PASS_COMPLETE_SOURCE_INVERSE' and proof['functions']==3167 and proof['all_complete_inputs_unchanged'] is True
  and proof['graft']['complete_parent_inverse'] is True and len(proof['corruption_controls'])==8
  and not proof['runtime_qualified'] and not proof['native_executed'] and not proof['Torch_executed'],'entire actual source and all8 genuine corruption controls')
 need(pin(G/'source/aggregate.hepta')==proof['source'],'full actual union source bytes')
 after={p:pin(p) for p in original_pins};save(G/'original-source-inputs-after.json',after)
 need(after==original_pins,'all copied original frozen donor files unchanged')
 parent_after={p:pin(p) for p in parent_pins};save(G/'parent-inputs-after.json',parent_after);need(parent_after==parent_pins,'all13 original complete physical sources unchanged')
 for name,expected in S['own_inputs'].items():need(pin(P/name)==expected,'whole authored source unchanged')
 result.update(status='PASS_COMPLETE_F64_TRAINING_UNION_SOURCE',source=proof['source'],functions=proof['functions'],source_admission=pin(G/'source/source-admission.json'),
  actual_frozen_sources=json.loads((P/'inputs-lock.json').read_bytes())['actual_frozen_sources'],input_lock=pin(P/'inputs-lock.json'),
  all_complete_sources_unchanged=True,all_original_source_gates_executed=True)
except BaseException:
 result.update(status='FAIL_COMPLETE_F64_TRAINING_UNION_SOURCE_RETAINED',traceback=traceback.format_exc());raise
finally:
 result['elapsed_seconds']=time.monotonic()-started;save(G/'report.json',result)
print(json.dumps({k:result[k] for k in ('status','source','functions','source_admission','elapsed_seconds')}),flush=True)
