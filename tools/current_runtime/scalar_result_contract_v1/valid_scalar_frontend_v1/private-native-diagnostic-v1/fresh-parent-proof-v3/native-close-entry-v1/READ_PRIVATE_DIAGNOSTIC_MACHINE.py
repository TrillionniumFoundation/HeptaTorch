#!/usr/bin/env python3
"""Independent complete native28 entry machine and original startup readback; no native invocation."""
import argparse,ast,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback,types,zlib
from pathlib import Path
COMMON_PIN={'bytes':17951,'sha256':'28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4'}
BUILD_PIN={"bytes":17832,"sha256":"061f795b11a3bfb0577fbd4b0e4e8ec7a48e3032b25a732d6df4780644f34000"}
STAGE_PIN={"bytes":6805,"sha256":"717e54fd86f85250efcf9fca01e110150def1f350ba87b3120f81fa4615bc54b"}
MACHINE64_PIN={'bytes':42216,'sha256':'e9a64099c2e37d790046763a09cec0bf0087fc3c9cc64b19cc743d89dd239f45'}
HEADER_PIN={'bytes':24974,'sha256':'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'}
SUPERVISOR_PIN={'bytes':21976,'sha256':'71fc879188f00fe4d264267285930b425a03f1dd03f7dd2cf9f29fe35ffe30d1'}
def load_common(root):
 p=root/'COMMON.py';b=p.read_bytes()
 if len(b)!=COMMON_PIN['bytes']or hashlib.sha256(b).hexdigest()!=COMMON_PIN['sha256']:raise AssertionError('whole unchanged common')
 spec=importlib.util.spec_from_file_location('private27_independent_common',p);m=importlib.util.module_from_spec(spec);exec(compile(b,str(p),'exec'),m.__dict__);return m
def no_native_or_network(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn","os.posix_spawn")):raise AssertionError("independent reader cannot execute native children or contact a network")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in('root','parent-actual','diagnostic-model','diagnostic-process','native-stage','official','output'):ap.add_argument('--'+name,type=Path,required=True)
 ap.add_argument('--parent-proof-profile',choices=('fresh-pair-proof-v3','live-ci-pair-v1'),default='fresh-pair-proof-v3')
 a=ap.parse_args();C=load_common(a.root)
 C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled readback')
 roots=[getattr(a,k).absolute()for k in('root','parent_actual','diagnostic_model','diagnostic_process','native_stage','official')];O=a.output.absolute()
 C.need(not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in roots),'fresh output outside every input root')
 O.mkdir(parents=True);started=time.monotonic();sys.addaudithook(no_native_or_network);report=dict(schema='heptatorch.private28.independent-machine-readback.v1',status='FAIL_PRIVATE28_READBACK',native_tool_executed=False,native_application_executed=False,Cpp_executed=False,Torch_executed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False,production_changed=False)
 watched={};proof=None
 def take(p,w=None):
  p=p.absolute();before=p.stat();raw=C.read(p,w);after=p.stat()
  fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
  C.need(fields(before)==fields(after),'independent full physical observation')
  row=dict(path=str(p),**C.pin(raw),nine_fields=fields(after),whole_EOF=True)
  C.need(str(p)not in watched or watched[str(p)][0]==row,'same current physical input role')
  watched[str(p)]=(row,raw);return raw
 def document(p,w=None):return C.parse(take(p,w))
 try:
  resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(1500,1500));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original1500second independent reader')));signal.alarm(1500)
  root=a.root.absolute();stage=a.native_stage.absolute();build=stage/'build';official=a.official.absolute()
  br=take(root/'BUILD_PRIVATE_DIAGNOSTIC.py',BUILD_PIN);B=C.module(br,root/'BUILD_PRIVATE_DIAGNOSTIC.py','fixed_private27_build_source_only');initial=B.cgroup(C)
  report['reader_cgroup_initial']=initial;report['actual_executed_controller']=C.pin(take(Path(__file__)))
  take(root/'COMMON.py',COMMON_PIN);take(root/'RUN_PRIVATE_NATIVE_STAGE.py',STAGE_PIN)
  inputs,Old,M,T,F,promotion,cpp,source_admission=C.sources(root)
  for name,w in C.PINS.items():take(root/name,w)
  take(root/'ADMIT_NATIVE_ENTRY_CLOSURE.py',B.NATIVE_ENTRY_PIN);take(root/'ADMIT_LIVE_CI_PARENT_PROOF.py',B.LIVE_PARENT_PIN)
  N=B.load_native_entry(C,root);take(root/'NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta',N.UNIT);take(root/'COMPLETE_NATIVE_CLOSE_COMPOSITION.json',N.RELATION)
  native_unit,native_entry_admission,native_names=N.admit(C,root,inputs)
  request=document(stage/'LAUNCH_REQUEST.json');outer_raw=take(stage/'REPORT.json');outer=C.parse(outer_raw);worker_raw=take(build/'REPORT.json');worker=C.parse(worker_raw)
  C.need(request['schema']=='heptatorch.private-typemeta.create-only-stage-launch.v1'and outer['schema']=='heptatorch.private-typemeta.actual-bounded-stage.v1','actual native stage roles')
  C.need(outer['status']=='PASS_PRIVATE_NATIVE_STAGE_ONLY'and worker['status']=='PASS_PRIVATE_ONE_OBJECT_LINK_AND_ALL28_MACHINE_RECORDS','actual completed private native build')
  C.need(outer['actual_executed_controller']==STAGE_PIN and worker['actual_executed_controller']==BUILD_PIN and request['launcher']==STAGE_PIN and request['worker']==BUILD_PIN,'whole exact actual native controls')
  C.need(outer['launch_request']==C.pin(take(stage/'LAUNCH_REQUEST.json'))and outer['worker_report']==C.pin(worker_raw),'complete stage report bindings')
  unit=request['unit'];C.need(isinstance(unit,str)and re.fullmatch(r'hepta-private-typemeta-[0-9a-f]{32}',unit)and outer['unit']==unit,'same unique actual service')
  properties=['MemoryMax=4294967296','MemoryAccounting=yes','RuntimeMaxSec=1800s','TimeoutStopSec=5s','KillMode=control-group','LimitCPU=infinity','Nice=19','User='+str(os.getuid()),'Group='+str(os.getgid()),'WorkingDirectory='+str(root)]
  C.need(request['systemd_properties']==properties and request['source_root']==str(root),'complete original native systemd configuration')
  child=[request['python_executable']['path'],'-I','-S','-B',str(root/'BUILD_PRIVATE_DIAGNOSTIC.py')]
  for flag,path in [('root',root),('parent-actual',a.parent_actual.absolute()),('diagnostic-model',a.diagnostic_model.absolute()),('diagnostic-process',a.diagnostic_process.absolute()),('compiler',official/'native/result/cold/toolchain/stack-module-compiler'),('linker',official/'native/result/cold/toolchain/stack-linker-session')]:child.extend(['--'+flag,str(path)])
  child.extend(['--parent-proof-profile',a.parent_proof_profile,'--output',str(build),'--execute-native'])
  expected=['sudo','--non-interactive','systemd-run','--unit='+unit,'--service-type=exec','--wait','--pipe','--collect',*['--property='+p for p in properties],'--',*child]
  C.need(request['worker_argv']==child and request['argv']==expected and request['no_native_application_execution']is True,'full actual argv roles and no native application')
  take(Path(request['python_executable']['path']),request['python_executable'])
  for row in(request,outer):
   for key,value in [('outer_seconds',1800),('worker_seconds',1500),('nice',19)]:C.need(row[key]==value,'unchanged recorded original resource '+key)
  C.need(request['memory_max_bytes']==outer['aggregate_memory_bytes']==4294967296,'same4GiB actual stage configuration')
  C.need(outer['returncode']==0 and not outer['timed_out']and outer['failure']is None and 0<outer['elapsed_seconds']<=1800,'actual native stage within original outer deadline')
  for key in('stdout_EOF','stderr_EOF','process_reaped','process_group_gone','all_launcher_inputs_unchanged'):C.need(outer[key]is True,'full stage completion '+key)
  launch_stdout=take(stage/'launcher.stdout',outer['stdout']);take(stage/'launcher.stderr',outer['stderr'])
  C.need(C.parse(launch_stdout)==worker,'complete actual worker stdout is its exact final report')
  for directory,expected_names in [(a.diagnostic_model,{'ORIGINAL_SOURCE_ADMISSION.json','COMPLETE_DIRECT_SOURCE_RELATIONS.json','COMPLETE_ACTUAL_MUTANTS.json','COMPLETE_PROOF.jsonl.gz','REPORT.json'}),(a.diagnostic_process,{'REQUEST.json','TERMINAL.json','stdout.bin','stderr.bin'})]:
   found={p.name for p in directory.iterdir()};C.need(found==expected_names,'entire original model/process directory membership')
   for name in sorted(found):take(directory/name)
  if a.parent_proof_profile=='fresh-pair-proof-v3':C.need({p.name for p in a.parent_actual.iterdir()}=={'complete.zip'},'exact complete fixed parent ZIP role')
  for path in sorted(a.parent_actual.rglob('*')):
   C.need(not path.is_symlink(),'ordinary complete selected parent evidence')
   if path.is_file():take(path)
  parent=B.admit_parent(C,root,a.parent_actual,a.parent_proof_profile);model=B.admit_model(C,root,a.diagnostic_model,a.diagnostic_process)
  C.need(worker['parent_proof_profile']==a.parent_proof_profile and worker['all_required_prior_complete_proofs_admitted']is True,'same explicit complete parent proof profile')
  for name,key,value in [('ORIGINAL_SOURCE_ADMISSION.json','source_admission',source_admission),('COMPLETE_PARENT_PROOF_CUSTODY.json','parent_complete_proof_admission',parent),('COMPLETE_DIAGNOSTIC_MODEL_CUSTODY.json','diagnostic_model_admission',model),('COMPLETE_NATIVE_ENTRY_SOURCE_ADMISSION.json','native_entry_source_admission',native_entry_admission)]:
   body=take(build/name,worker[key]);C.need(body==C.enc(value),'whole independent source/proof admission equality')
  C.need(worker['source']==C.pin(inputs['DIAGNOSTIC_AGGREGATE.hepta'])and worker['unit']==C.pin(native_unit)and worker['original_private_unit']==C.pin(inputs['DIAGNOSTIC_UNIT.hepta'])and worker['original14_limits']==C.LIMITS,'exact unchanged source and all14 limits')
  for k,n in [('native_tool_processes',2),('objects_compiled_this_stage',1),('linker_processes_this_stage',1),('source_unit_population',1),('complete_source_functions',28),('semantic_component_functions',27)]:C.need(worker[k]==n,'exact private actual population '+k)
  for k in('application_executed','Cpp_executed','Torch_executed','production_changed','runtime_qualified','complete64_or_fresh65_qualification'):C.need(worker[k]is False,'private-only worker scope '+k)
  C.need(worker['all_inputs_unchanged']is True and worker['aggregate_cgroup_qualified']is True and worker['worker_seconds']==1500 and worker['outer_seconds_required']==1800 and worker['aggregate_memory_bytes']==4294967296 and worker['nice']==19,'actual native worker bounded admission')
  before=worker['cgroup_initial'];after=worker['cgroup_final']
  C.need(before['path']==after['path']and before['proc_self_cgroup']==after['proc_self_cgroup']and before['memory_max_raw']==after['memory_max_raw']and before['memory_max_raw'].strip()=='4294967296'and before['nice']==after['nice']==19,'same actual native cgroup and limits')
  lines=[s.split(':',2)[2]for s in before['proc_self_cgroup'].splitlines()if s.startswith('0::')]
  C.need(len(lines)==1 and Path(lines[0]).name==unit+'.service'and Path(before['path']).name==unit+'.service','native resource sample belongs to the exact launched unit')
  def events(text):return{k:int(v)for k,v in(line.split()for line in text.splitlines())}
  e0=events(before['values']['memory.events']);e1=events(after['values']['memory.events'])
  C.need(set(e0)==set(e1)and all(e1[k]>=e0[k]for k in e0),'full monotone actual native memory event population')
  deltas={k:e1.get(k,0)-e0.get(k,0)for k in('oom','oom_kill','oom_group_kill')}
  C.need(all(v==0 for v in deltas.values())and deltas==worker['cgroup_oom_deltas'],'actual native complete stage no OOM increments')
  if'memory.peak'in after['values']:C.need(int(after['values']['memory.peak'])<=4294967296,'actual native aggregate peak within4GiB')
  processes={}
  for name,toolpin,role in [('compiler',B.COMPILER,'compiler_process'),('link',B.LINKER,'link_process')]:
   p=document(build/(name+'.PROCESS.json'));C.need(p==worker[role],'entire process record and worker report join')
   C.need(p['name']==name and p['started']is True and p['returncode']==0 and not p['timed_out']and p['failure']is None,'same actual native tool success')
   C.need(p['original_timeout_seconds']==120 and 0<=p['elapsed_seconds']<=125,'unchanged native timeout and bounded cleanup')
   C.need(all(p[k]is True for k in('stdout_EOF','stderr_EOF','process_reaped','process_group_gone')),'all actual native tool EOF and terminal observations')
   C.need(p['tool']==toolpin and p['observed_child_cgroup']==before['proc_self_cgroup'],'native child in exact aggregate with fixed tool')
   take(build/(name+'.request.bin'),p['input']);take(build/(name+'.stdout'),p['stdout']);C.need(take(build/(name+'.stderr'),p['stderr'])==b'','entire actual native tool stderr empty')
   snapshot=build/'toolchain'/('compiler'if name=='compiler'else'linker');take(snapshot,toolpin)
   take(official/'native/result/cold/toolchain'/('stack-module-compiler'if name=='compiler'else'stack-linker-session'),toolpin);processes[name]=p
  source=native_unit;obj=take(build/'compiler.stdout',worker['object']);image=take(build/'link.stdout',worker['native'])
  C.need(take(build/'compiler.request.bin')==source and len(obj)<=C.LIMITS['object_bytes']and processes['compiler']['output_cap']==C.LIMITS['object_bytes'],'exact complete compile input and cap')
  C.need(obj[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',obj,16)==(1,62),'full original relocatable x86_64 object')
  I={};exec(compile(inputs['ORIGINAL_INSPECTOR.py'],'<entire-original-private27-inspector>','exec'),I)
  view=I['inspect'](source,obj);stack=I['longest']([view])
  C.need(view['source_sha256']==C.pin(source)['sha256']and view['object_sha256']==C.pin(obj)['sha256']and view['function_count']==len(view['records'])==28 and not view['imports']and set(view['exports'])==native_names,'all28 complete source/machine frames and call matrices')
  C.need(take(build/'COMPLETE_MACHINE.json',worker['complete_machine'])==C.enc(view)and take(build/'COMPLETE_STACK.json',worker['complete_stack'])==C.enc(stack),'whole independent inspector and longest-path equality')
  C.need(stack['maximum_path_bytes']<=C.LIMITS['stack_path_bytes']and stack['required_stack_bytes']<=C.LIMITS['stack_bytes'],'unchanged original full stack bounds')
  payload=b'HIACGS01'+struct.pack('<3Q',1,4,0)+b'step'+struct.pack('<Q',len(obj))+obj
  C.need(take(build/'link.request.bin',worker['link_request'])==payload and len(payload)<=C.LIMITS['link_bytes'],'complete one-object link protocol reconstructed')
  C.need(C.pin(image)==processes['link']['stdout']and image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)and len(image)<=C.LIMITS['image_bytes']and processes['link']['output_cap']==C.LIMITS['image_bytes'],'same complete actual executable within16MiB')
  take(root/'ADMIT_FRESH_PAIR_PROOF.py',B.FRESH_PROOF_PIN);take(root/'CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py',B.MODEL_PIN)
  machine_row=C.emit(O/'COMPLETE_MACHINE.json',view);stack_row=C.emit(O/'COMPLETE_STACK.json',stack)
  report.update(complete_machine=machine_row,complete_stack=stack_row,complete28_records_checked=True,whole_machine_longest_path_recomputed=True)
  machine_control=take(root/'original-header/MACHINE64.original.py',MACHINE64_PIN);tree=ast.parse(machine_control);selected=[]
  for name in('need','pin','original_header_helper'):
   found=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name];C.need(len(found)==1,'one complete unchanged original header adapter');selected.append(found[0])
  N=dict(ast=ast,types=types,hashlib=hashlib,json=json,struct=struct)
  exec(compile(ast.Module(body=selected,type_ignores=[]),'<unchanged-original-machine-header-adapter>','exec',dont_inherit=True,optimize=0),N)
  supervisor_path=official/'native/result/CONTROLLER.py';supervisor=take(supervisor_path,SUPERVISOR_PIN);H=N['original_header_helper'](supervisor,supervisor_path)
  tool=official/'toolchain/build'
  fixed={
   'header_parent_source':dict(path=str(tool/'sources/parent-linker.hepta'),bytes=307129,sha256='cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),
   'header_candidate_source':dict(path=str(tool/'sources/candidate-linker.hepta'),bytes=309879,sha256='0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
   'header_source_derivation':dict(path=str(tool/'sources/page_stack_source.py'),bytes=7824,sha256='d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c'),
   'header_model':dict(path=str(root/'original-header/COMPLETE_ORIGINAL_HEADER.py'),**HEADER_PIN)}
  H.FRESH_STARTUP_FROZEN=fixed;H.EXPECTED_FILES={name:{k:fixed[key][k]for k in('bytes','sha256')}for name,key in[('PARENT_SOURCE.hepta','header_parent_source'),('CANDIDATE_SOURCE.hepta','header_candidate_source'),('page_stack_source.py','header_source_derivation')]}
  def header_read(row):return take(Path(row['path']),row)
  for row in fixed.values():header_read(row)
  report['original_startup_source_model_started']=True
  startup=H.fresh_image_stack(header_read,fixed,image,stack['maximum_path_bytes'],stack['required_stack_bytes'])
  C.need(startup['whole_actual_HIA_header_executed']is True and len(bytes.fromhex(startup['complete_header_hex']))==4096,'complete original HIA startup and all4096 actual header bytes')
  startup_row=C.emit(O/'COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json',startup)
  for p in sorted(stage.rglob('*')):
   C.need(not p.is_symlink(),'ordinary complete native-stage tree')
   if p.is_file():take(p)
  for path,(row,body)in watched.items():
   p=Path(path);s=p.stat();current=[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
   C.need(current==row['nine_fields']and C.read(p)==body,'all current full inputs and nine fields unchanged')
  C.need(C.all_inputs(root)==inputs,'all original private source inputs unchanged')
  final=B.cgroup(C);C.need(final['path']==initial['path']and final['proc_self_cgroup']==initial['proc_self_cgroup']and final['memory_max_raw']==initial['memory_max_raw'],'same actual4GiB reader cgroup')
  r0=events(initial['values']['memory.events']);r1=events(final['values']['memory.events'])
  C.need(set(r0)==set(r1)and all(r1[k]>=r0[k]for k in r0)and all(r1.get(k,0)==r0.get(k,0)for k in('oom','oom_kill','oom_group_kill')),'reader memory events complete and no OOM')
  if'memory.peak'in final['values']:C.need(int(final['values']['memory.peak'])<=4294967296,'reader actual peak within4GiB')
  proof=dict(schema='heptatorch.private28.complete-independent-machine-proof.v1',source_admission=source_admission,native_entry_source_admission=native_entry_admission,original_private_unit=C.pin(inputs['DIAGNOSTIC_UNIT.hepta']),semantic_component_functions=27,native_entry_closure_functions=28,parent_complete_proof=parent,private_complete_model=model,unit=C.pin(source),object=C.pin(obj),native=C.pin(image),full_machine=view,full_stack=stack,full_original_startup=startup,whole_link_request=C.pin(payload),actual_native_processes=processes,actual_native_stage_request=request,actual_native_stage_report=outer,actual_native_worker_report=worker,all_current_input_rows=[row for row,body in watched.values()],original14_limits=C.LIMITS,new_native_execution_by_reader=False,native_application_executed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False)
  decoded=C.enc(proof);C.need(len(decoded)<=67108864,'complete private machine certificate64MiB');packed=zlib.compress(decoded,9);C.need(zlib.decompress(packed)==decoded,'entire independent machine certificate inverse')
  proof_pin=dict(decoded=C.pin(decoded),compressed=C.put(O/'COMPLETE_PRIVATE27_MACHINE_PROOF.json.zlib',packed))
  report.update(status='PASS_COMPLETE_PRIVATE28_MACHINE_STACK_AND_ORIGINAL_STARTUP',unit=C.pin(source),object=C.pin(obj),native=C.pin(image),complete_source_admission=C.pin(C.enc(source_admission)),parent_proof_profile=a.parent_proof_profile,parent_full_certificate_custody=True,private_full_certificate_custody=True,complete_machine=machine_row,complete_stack=stack_row,complete_startup=startup_row,complete_proof=proof_pin,original14_limits=C.LIMITS,all28_frames_and_call_matrices_recomputed=True,semantic_component_functions=27,native_entry_closure_functions=28,entire_original_header_model_executed=True,all_inputs_unchanged=True,reader_cgroup_final=final,worker_seconds=1500,outer_seconds_required=1800,aggregate_memory_bytes=4294967296,nice=19,actual_native_tool_processes_observed=2,actual_native_object_population=1,aggregate_cgroup_admitted=True)
 except BaseException as e:report['error']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-started;report['complete_watched_inputs']=[row for row,body in watched.values()]
  C.emit(O/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status']=='PASS_COMPLETE_PRIVATE28_MACHINE_STACK_AND_ORIGINAL_STARTUP'else 1
if __name__=='__main__':raise SystemExit(main())
