"""Run complete class-index CE/NLL paired builds with every original resource limit."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
C=json.loads(Path(sys.argv[1]).read_bytes());R=Path(C['output']);os.umask(0o022);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input');return raw
def save(p,o):
 with Path(p).open('x') as f:f.write(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
OLD_CONFIG='/tmp/HeptaTorch-f32-triple3410-native-H-v1/config.json'
OLD_CONFIG_PIN={'bytes': 7511, 'sha256': '39821b040cd8501fc22c2f862dbf44dcbf827ca88c881edd6fa49cfb2b3fd8ef'}
RESOURCE={'bytes': 7709, 'sha256': '20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'}
RESOURCE_LIMITS={'schema': 'heptatorch.class-index-ce.paired-resource.v1', 'startup_disk_bytes': 8589934592, 'disk_reserve_bytes': 2147483648, 'startup_memory_bytes': 3221225472, 'memory_reserve_bytes': 2147483648, 'group_output_cap_bytes': 4294967296, 'stop_before_group_bytes': 3758096384, 'sample_interval_seconds': 2, 'timeout_seconds': 3600}
result=dict(schema='heptatorch.class-index-ce.resource-paired-build.v1',status='FAIL_COMPLETE_RESOURCE_PAIRED_NATIVE_BUILD',native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original cold supervisor')
 save(R/'request-config.json',C);controller=R/'controller';controller.mkdir()
 original_config=Path(OLD_CONFIG);oldraw=read(original_config);need(pin(oldraw)==OLD_CONFIG_PIN,'entire physically observed original3410 config')
 expected_config=json.loads(oldraw);expected_config['output']=str(R/'build')
 extension=json.loads(read(Path(__file__).resolve().with_name('class-config.json')))
 need(set(extension)=={'class_source_root','class_source_package','class_source_pin','class_source_proof_pin','class_source_outer_pin','class_source_driver_pin','class_source_pins','class_parent_native','expected_triple_native'} and not set(extension)&set(expected_config),'only explicit new class-index configuration fields')
 expected_config.update(extension)
 need(C['config']==expected_config,'all original actual config retained with complete frozen class-index extension')
 resource_package=R/'resource-package';resource_package.mkdir();inputs={}
 own=Path(__file__).resolve().parent
 need(C['resource_source']==str(own),'explicit actual executing frozen resource package path')
 need(C['resource_pins']==json.loads(read(own/'inputs-lock.json'))['files'],'whole frozen resource package lock')
 need(set(C['resource_pins'])|{'inputs-lock.json'}=={p.name for p in own.iterdir()},'only whole resource package sources')
 for name in sorted(C['resource_pins'])+['inputs-lock.json']:
  raw=read(own/name)
  if name!='inputs-lock.json':need(pin(raw)==C['resource_pins'][name],'whole resource package '+name)
  if name.endswith('.py'):ast.parse(raw)
  with (resource_package/name).open('xb') as f:f.write(raw)
  (resource_package/name).chmod(0o644);inputs[str(own/name)]=pin(raw);inputs[str(resource_package/name)]=pin(raw)
 need(read(own/'basis-config.json')==oldraw,'whole original request and actual physical config equal')
 need(read(own/'run.py')==read(__file__),'whole actual executing resource wrapper')
 wrap_inverse=json.loads(read(own/'wrapper-inverse.json'));restored=read(__file__).decode()
 need(pin(restored)==wrap_inverse['derived'],'whole resource wrapper identity')
 for e in reversed(wrap_inverse['edits']):
  need(restored.count(e['after'])==e['count'],'whole resource wrapper inverse cardinality')
  restored=restored.replace(e['after'],e['before'])
 need(restored.encode()==read(own/'basis-run-triple3410-resource.py') and pin(restored.encode())==wrap_inverse['original'] and wrap_inverse['whole_original_inverse'],'entire original3410 resource wrapper restored')
 original_inverse=json.loads(read(own/'basis-wrapper-inverse-triple3410.json'))
 need(pin(restored)==original_inverse['derived'],'complete original3410 wrapper inverse source')
 for e in reversed(original_inverse['edits']):
  need(restored.count(e['after'])==e['count'],'original wrapper reverse cardinality')
  restored=restored.replace(e['after'],e['before'])
 need(restored.encode()==read(own/'basis-bootstrap-triple3410.py') and pin(restored)==original_inverse['original'] and original_inverse['whole_original_inverse'],'entire original3410 bootstrap still restored')
 sampler=R/'sampler-repository'
 for rel,name in (('tools/ci/common2699_original_groups_v1/resource.py','resource.py'),('tests/current_runtime_process.py','current_runtime_process.py')):
  path=sampler/rel;path.parent.mkdir(parents=True,exist_ok=True);raw=read(own/name)
  with path.open('xb') as f:f.write(raw)
  path.chmod(0o644);inputs[str(path)]=pin(raw)
 inputs[str(original_config)]=pin(oldraw)
 inputs[str(R/'request-config.json')]=pin(read(R/'request-config.json'))
 need(len(C['files'])==13 and set(C['files'])==set(C['pins']),'whole13-file class-index cold source')
 for name,text in C['files'].items():
  need(Path(name).name==name and pin(text.encode())==C['pins'][name],'all exact source paths and bytes')
  if name.endswith('.py'):ast.parse(text)
  with (controller/name).open('x') as f:f.write(text)
 lock=json.loads(read(controller/'inputs-lock.json'));need(set(lock['files'])|{'inputs-lock.json'}==set(C['files']),'all complete frozen cold files')
 for n,p in lock['files'].items():need(pin(read(controller/n))==p,'whole frozen controller '+n)
 inv=json.loads(read(controller/'controller-inverse.json'));restored=read(controller/'run.py').decode()
 need(pin(restored.encode())==inv['derived'] and len(inv['edits'])==7,'whole current class-index cold controller')
 for e in reversed(inv['edits']):need(restored.count(e['after'])==e['count'],'complete cold inverse occurrence');restored=restored.replace(e['after'],e['before'])
 need(restored.encode()==read(controller/'basis-run-triple3410.py') and pin(restored.encode())==inv['original'] and inv['whole_original_inverse'],'whole original triple cold controller recovered')
 original_cold_inverse=json.loads(read(controller/'basis-controller-inverse-triple3410.json'))
 need(pin(restored.encode())==original_cold_inverse['derived'] and len(original_cold_inverse['edits'])==8,'whole original triple controller inverse')
 for e in reversed(original_cold_inverse['edits']):
  need(restored.count(e['after'])==e['count'],'all original cold inverse cardinalities')
  restored=restored.replace(e['after'],e['before'])
 need(restored.encode()==read(controller/'basis-run-portable-double.py') and pin(restored.encode())==original_cold_inverse['original'] and original_cold_inverse['whole_original_inverse'],'whole original portable cold controller still recovered')
 need(C['config']['output']==str(R/'build'),'fresh explicit paired output')
 save(R/'config.json',C['config']);inputs[str(R/'config.json')]=pin(read(R/'config.json'));sup=Path(C['config']['supervisor']);supraw=read(sup)
 need(pin(supraw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original process helper')
 inputs[str(sup)]=pin(supraw)
 need(read(sampler/'tests/current_runtime_process.py')==supraw,'same whole original9586 supervisor')
 resource_path=sampler/'tools/ci/common2699_original_groups_v1/resource.py'
 need(pin(read(resource_path))==RESOURCE,'whole original7709 resource implementation')
 sp=importlib.util.spec_from_file_location('whole_original_triple_resource_process',resource_path);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 need(P.ROOT==sampler,'explicit original resource cwd relocation')
 logs=R/'control';argv=[sys.executable,'-I','-S','-B',str(controller/'run.py'),'--config',str(R/'config.json')]
 save(R/'native-request.json',dict(argv=argv,cwd=str(sampler),timeout_seconds=3600))
 initial=P.observation(Path(C['config']['source_repository']),R)
 save(R/'resource-start.json',dict(profile=RESOURCE_LIMITS,actual=initial))
 need(P.violation(initial,RESOURCE_LIMITS,startup=True) is None,'all original startup resource bounds')
 for name in C['files']:inputs[str(controller/name)]=pin(read(controller/name))
 save(R/'controller-inputs.json',inputs)
 t=P.execute(argv,logs,3600,root=Path(C['config']['source_repository']),group_output=R,limits=RESOURCE_LIMITS)
 save(logs/'terminal.json',t);result['process']=t
 for ch in ('stdout','stderr'):need(pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256']),'complete controller stream '+ch)
 need(t['started'] and not t.get('resource_violation') and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and not any(t.get(k) for k in ('timed_out','forced_cleanup','cleanup_errors','execution_error','terminated_process_groups','running_descendants_after_cleanup')),'whole original controller execution and cleanup gate')
 pairedraw=read(R/'build/report.json');paired=json.loads(pairedraw)
 need(paired['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and paired['functions']==3432 and paired['source']==C['config']['class_source_pin'] and paired['complete_products_identical'] and paired['complete_products_and_reports_reread_after_both_builds'] and paired['all_inputs_unchanged'],'both complete new cold products')
 need(read(sup)==supraw and all(read(controller/n)==s.encode() for n,s in C['files'].items()),'all original cold source and supervisor unchanged')
 resource_report=json.loads(read(logs/'resource-report.json'))
 final=P.observation(Path(C['config']['source_repository']),R)
 need(resource_report['profile']==RESOURCE_LIMITS and resource_report['sample_count']>0 and resource_report['final_resource_violation'] is None and resource_report['actual_process_resource_violation'] is None and P.violation(final,RESOURCE_LIMITS) is None,'whole actual final resource sample')
 need(resource_report['minima']['disk_free_bytes']>=RESOURCE_LIMITS['disk_reserve_bytes'] and resource_report['minima']['memory_available_bytes']>=RESOURCE_LIMITS['memory_reserve_bytes'] and max(resource_report['peaks']['group_logical_bytes'],resource_report['peaks']['group_allocated_bytes'])<RESOURCE_LIMITS['stop_before_group_bytes'],'all sampled resource minima and maxima')
 need(all(pin(read(p))==want for p,want in inputs.items()),'all original and new resource controller inputs unchanged')
 result.update(status='PASS_COMPLETE_CLASS_INDEX_CE_RESOURCE_PAIRED_NATIVE_BUILD',source=paired['source'],native=paired['native'],functions=3432,units=paired['partition_units'],products_per_build=paired['product_count'],paired_report=pin(pairedraw),all_inputs_unchanged=True,all_original_resource_limits_preserved=True,whole_original_cold_controller_inverse=True,whole_original_resource_wrapper_inverse=True,original_outer_timeout_seconds=3600,original_build_phase_timeout_seconds=2400,final_resource=final,resource_repository=dict(original=C['config']['source_repository'],current=str(sampler),whole_resource_bytes_unchanged=True,whole_supervisor_bytes_unchanged=True))
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','source','native','functions','partition_units','product_count','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_CLASS_INDEX_CE_RESOURCE_PAIRED_NATIVE_BUILD'))
