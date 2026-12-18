from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
raw=sys.stdin.buffer.read();C=json.loads(raw);os.umask(0o022)
def need(value,message):
 if not value:raise ValueError(message)
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary single-link complete input '+str(p))
 data=p.read_bytes();z=p.lstat();need(len(data)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'complete stable input '+str(p));return data
def save(path,value):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def exact_write(path,data):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(read(p)==data,'existing whole source bytes equal without overwrites '+str(p));return 'existing-exact-whole'
 with p.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);need(read(p)==data,'entire created source readback '+str(p));return 'created-exact-whole'
need(sys.argv==['-c'] and sys.orig_argv[-1]==C['driver_code'],'whole frozen driver code supplied')
R=Path(C['root']);R.mkdir(exist_ok=False);repo=Path(C['original_reference_repository']);G=Path(C['group'])
(R/'request.json').write_bytes(raw);(R/'driver.py').write_text(C['driver_code'])
inputs={str(R/'request.json'):pin(raw),str(R/'driver.py'):pin(read(R/'driver.py'))}
result=dict(schema='heptatorch.combined3397.original-binary96-launch.r148.v1',status='FAIL_RETAINED',Torch_executed=False,new_cold_build_executed=False,original_reference_rerun=False,native_execution_requested=True,source=C['source'],native=C['native'],group=str(G))
try:
 need(not G.exists(),'one distinct original96 runtime output root')
 packed=base64.b64decode(C['consumer_package_gzip_base64'],validate=True);need(pin(packed)==C['consumer_package_gzip'],'entire frozen consumer gzip bytes')
 payload=gzip.decompress(packed);need(pin(payload)==C['consumer_package'],'entire frozen consumer package bytes');package=json.loads(payload)
 need(package['source']==C['source'] and package['native']==C['native'] and package['namespace']==C['consumer_namespace'] and len(package['files'])==14,'entire source-qualified consumer package')
 original_index=read(C['shared_source_index']);need(pin(original_index)==C['shared_source_index_pin'],'complete original246-file shared index');inputs[C['shared_source_index']]=pin(original_index)
 index=json.loads(original_index);need(len(index)==246,'all174 original and72 actual shared sources')
 source_repo=Path(C['shared_source_repository'])
 for relative,want in index.items():
  path=source_repo/relative;need(pin(read(path))==want,'every complete already-qualified shared input '+relative);inputs[str(path)]=want
 restored={}
 for name,want in C['shared_files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'one safe entire shared source path')
  relative=C['shared_namespace']+'/'+name;source=source_repo/relative;data=read(source)
  need(index[relative]==want and pin(data)==want,'complete shared source identity '+name)
  target=repo/relative;restored[relative]=dict(pin=want,action=exact_write(target,data));inputs[str(target)]=want
 need(len(C['shared_files'])==72,'all72 shared admission sources')
 for name,row in package['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'one safe entire consumer path');data=row['text'].encode();need(pin(data)==row['pin'],'entire frozen consumer source '+name)
  relative=C['consumer_namespace']+'/'+name;target=repo/relative;restored[relative]=dict(pin=row['pin'],action=exact_write(target,data));inputs[str(target)]=row['pin']
 need(len(restored)==86,'all86 successor files staged without overwrites');save(R/'successor-restoration.json',restored)
 control=R/'controller';control.mkdir()
 for name,row in C['control_files'].items():
  rel=Path(name);need(len(rel.parts)==1 and not rel.is_absolute(),'one control file name');data=row['text'].encode();need(pin(data)==row['pin'],'whole frozen runtime controller input '+name)
  target=control/name;exact_write(target,data);inputs[str(target)]=row['pin']
 need(set(C['control_files'])=={'basis-controller3368.py','basis-spec3368.json','run.py','controller-inverse.json','actual-spec.json'},'complete whole original controller/inverse and actual inputs')
 spec=json.loads(read(control/'actual-spec.json'));need(spec['source']==C['source'] and spec['native']==C['native'] and spec['group']==str(G) and spec['gate_root']==str(repo),'one actual explicit runtime scope')
 need(spec['successor_source_ref']==C['source_commit'] and len(spec['successor_inputs'])==86,'published entire successor source census')
 for relative,want in spec['successor_inputs'].items():need(pin(read(repo/relative))==want,'every complete staged successor '+relative)
 supervisor=Path(C['supervisor']);need(pin(read(supervisor))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole unchanged original process supervisor');inputs[str(supervisor)]=pin(read(supervisor))
 sp=importlib.util.spec_from_file_location('binary3397_unchanged_original_process_supervisor',supervisor);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 logs=R/'process';logs.mkdir();argv=[sys.executable,'-I','-S','-B',str(control/'run.py')]
 save(logs/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=10800,original_controller_resource_profiles_unchanged=True))
 terminal=P.execute(argv,logs,10800,cwd=repo,mirror_stderr=True);save(logs/'terminal.json',terminal);result['process']=terminal
 for channel in ('stdout','stderr'):need(pin(read(logs/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'entire outer process '+channel)
 need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original96 controller must terminate successfully')
 summary_raw=read(G/'report.json');summary=json.loads(summary_raw)
 need(summary['status']=='PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_FULL_RAW_REPLAY' and summary['all_complete_source_inputs_unchanged'] and summary['complete_results_equal'],'complete original96 source/native/replay controller')
 need(summary['cases']==96 and summary['numeric_cases']==85 and summary['unchanged_scope_refusal_controls']==11 and summary['actual_backward_calls']==237 and summary['genuine_Saved_errors']==12 and summary['new_same_shape_both_grad_cases']==84 and summary['old_numeric_controls']==1,'unchanged original supported/control population')
 need(summary['source']==C['source'] and summary['native_image']==C['native'] and not summary['Torch_executed'] and not summary['new_cold_build_executed'] and not summary['all96_PyTorch_numeric_equivalence_claimed'],'exact actual image and independent qualification scope')
 transports=R/'transport';transports.mkdir();members=[]
 for mode in ('native','replay'):
  path=G/mode/'execution/report.json';data=read(path);need(pin(data)==summary[mode]['report'],'whole actual complete '+mode+' report')
  compressed=gzip.compress(data,mtime=0);need(gzip.decompress(compressed)==data,'entire actual '+mode+' gzip/CRC/EOF')
  target=transports/(mode+'-report.json.gz');target.write_bytes(compressed)
  members.append(dict(name=mode+'/report.json',path=str(path),raw=pin(data),transport=dict(path=str(target),gzip=pin(compressed))))
  del data,compressed
 tree={}
 for path in sorted(G.rglob('*')):
  need(not path.is_symlink(),'no indirect complete output member')
  if path.is_dir():continue
  data=read(path);tree[path.relative_to(G).as_posix()]=dict(**pin(data),mode=stat.S_IMODE(path.lstat().st_mode))
 save(R/'complete-output-tree.json',tree)
 paths=[p for p in G.iterdir() if p.is_file()]
 for name in ('source-check','requests','controls'):paths.extend(p for p in (G/name).rglob('*') if p.is_file())
 paths.extend([R/'successor-restoration.json',R/'complete-output-tree.json'])
 paths.extend(p for p in logs.iterdir() if p.is_file())
 need(len(paths)==len(set(paths)),'one-to-one complete controller/source/control readback files')
 bundle=[]
 for path in sorted(paths):
  data=read(path);name=('runtime/'+path.relative_to(G).as_posix()) if path.is_relative_to(G) else ('launcher/'+path.relative_to(R).as_posix())
  bundle.append(dict(name=name,path=str(path),pin=pin(data),text=data.decode()))
 payload=(json.dumps(bundle,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();compressed=gzip.compress(payload,mtime=0);need(gzip.decompress(compressed)==payload,'whole source/control bundle gzip/CRC/EOF')
 target=transports/'source-controller-and-streams.json.gz';target.write_bytes(compressed)
 members.append(dict(name='source-controller-and-streams.json',raw=pin(payload),files=len(bundle),transport=dict(path=str(target),gzip=pin(compressed))))
 for path,want in inputs.items():need(pin(read(path))==want,'all entire launch and source inputs unchanged '+path)
 result.update(status='PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_REPLAY',source_controller=pin(summary_raw),source_check=pin(read(G/'source-check/report.json')),cases=96,numeric_cases=85,refusal_controls=11,actual_backward_calls=237,genuine_Saved_errors=12,native_frames=summary['native']['frames'],native_Owner_reads=summary['native']['owner_reads'],replay_frames=summary['replay']['frames'],replay_Owner_reads=summary['replay']['owner_reads'],complete_original_controller_resource_and_numeric_predicates_unchanged=True,complete_results_equal=True,all_complete_inputs_unchanged=True,inputs=inputs,complete_output_tree=dict(path=str(R/'complete-output-tree.json'),identity=pin(read(R/'complete-output-tree.json')),files=len(tree)),transports=members,independent_readback_of_transports_pending=True)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','cases','numeric_cases','refusal_controls','actual_backward_calls','genuine_Saved_errors','native_frames','native_Owner_reads','source_controller','source_check','transports','error')}),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_REPLAY'))
