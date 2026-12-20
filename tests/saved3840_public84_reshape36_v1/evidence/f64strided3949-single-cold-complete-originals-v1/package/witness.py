"""Read one actual3949 cold build; never grant paired or public-entry scope."""
from pathlib import Path
import hashlib,json,stat,struct
SCOPE='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED'
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def check(binding):
 inputs={}
 def read(p,want=None):
  p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)in(0o644,0o500),'ordinary full current input');raw=p.read_bytes();need(ident(s)==ident(p.lstat())and len(raw)==s.st_size,'stable complete input')
  if want is not None:
   need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole actual pin '+str(p))
   if 'mode'in want:need(stat.S_IMODE(s.st_mode)==want['mode'],'complete recorded mode')
   for name in('physical','identity'):
    if name in want:need(ident(s)==want[name],'complete current identity '+str(p))
  row=dict(**pin(raw),mode=stat.S_IMODE(s.st_mode),physical=ident(s));key=str(p.resolve());need(key not in inputs or inputs[key]==row,'all current inputs unchanged');inputs[key]=row;return raw
 need(binding['scope']==SCOPE and not binding['paired_qualification_granted']and not binding['public_entry_qualification_granted']and not binding['old_physical_qualification_transferred'],'explicit new single-cold scope')
 source_root=Path(binding['source_root']);build_root=Path(binding['build_root']);need(binding['image_path']==str(build_root/'heptatorch'),'explicit actual C executable')
 source_raw=read(source_root/'source-report.json',binding['source_report']);source=json.loads(source_raw);build_raw=read(build_root/'report.json',binding['first_build']);build=json.loads(build_raw);request_raw=read(build_root/'request.json',binding['build_request']);request=json.loads(request_raw)
 need(source['schema']=='heptatorch.f64-native-strided-view.source.v1'and source['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION','whole actual3949 source proof')
 need(source['full_functions']==3949 and source['projected_functions']==3745 and source['external_calls']==32334<=32768 and source['current_unit_count']==source['original_unit_count']==31,'complete fixed source population and capacity')
 need(source['changed_functions']==['to_strided_view','f64permview_relation_v1','f64permview_gradient_v1']and source['new_functions']==['f64stridedview_unique_v1','f64stridedview_construct_v1']and source['original_functions_removed']==[],'complete actual three replacements and two helpers')
 need(source['complete_source_inverses']and source['all_unchanged_bodies_preserved']and source['parser_derivation']['all_parser_function_bodies_unchanged']and source['parser_derivation']['whole_source_inverse']and source['parser_derivation']['original_limits_unchanged'],'complete source and parser inverse claims from actual fixed report')
 need(source['whole_function_relocations']==[dict(after='scan3920v1_03',before='scan3920v1_04',function='taddr')],'explicit whole-body relocation')
 need(source['source']==build['source']==request['source']==binding['projected']and source['full_source']==build['full_source']==binding['source']and build['native']==binding['image'],'all actual source/build/image joins')
 need(source['limits']==build['limits']==request['limits']==LIMITS and len(LIMITS)==14,'all original14 limits')
 need(source['source_admission']==build['source_admission']and source['source_admission']['complete_core_bodies_matched']==3745,'all actual projected bodies admitted')
 need(not source['native_executed']and not source['numerical_qualification']and not source['old_physical_qualification_transferred'],'actual source-only scope')
 need(build['schema']=='heptatorch.scan3940.native-cold-build.v1'and build['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and build['all_inputs_unchanged']and not build['object_reuse'],'one entire actual cold build')
 need(build['units']==31 and build['tool_processes']==len(build['processes'])==32 and build['external_calls']==32334 and build['phase_timeout_seconds']==request['phase_timeout_seconds']==1200 and build['per_tool_timeout_seconds']==request['per_tool_timeout_seconds']==120 and 0<=build['elapsed_seconds']<=1200,'original32 tools and deadlines')
 need(not build['numerical_qualification']and not build['old_physical_qualification_transferred']and not build['full_pytorch_rewrite_complete'],'single cold proof boundary')
 need(request['source_report']==pin(source_raw)and not request['object_reuse'],'whole source-report request join')
 for report in(source,build):
  for path,row in report['inputs'].items():read(Path(path),row)
 read(source_root/'full-aggregate.hepta',binding['source']);read(source_root/'runtime.hepta',binding['projected']);manifest_raw=read(source_root/'manifest.json',request['manifest']);need(read(build_root/'manifest.json',request['manifest'])==manifest_raw,'whole cold manifest copy');manifest=json.loads(manifest_raw)
 need(len(manifest['units'])==31 and request['command_order']==[r['name']for r in build['processes']],'whole original ordered command plan');objects=[]
 for unit,t in zip(manifest['units'],build['processes'][:-1]):
  need(unit['name']==t['name']and unit['sha256']==t['input']['sha256'],'whole unit/tool source join');read(Path(t['input_path']),t['input']);obj=read(build_root/'objects'/(t['name']+'.o'),t['stdout']);objects.append(obj)
  need(t['output_path']==str(build_root/'objects'/(t['name']+'.o'))and len(obj)<=LIMITS['object_bytes'],'actual bounded object path')
 for t in build['processes']:
  need(t['exit_code']==0 and not t['timed_out']and t['stdout_eof']and t['stderr_eof']and t['process_stopped']and 0<=t['elapsed_seconds']<=120,'all32 real tool terminals');need(not read(build_root/'processes'/t['name']/'stderr',t['stderr']),'all32 complete empty stderr streams');read(build_root/'processes'/t['name']/'request.json')
 link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects);last=build['processes'][-1];need(last['name']=='heptatorch'and read(build_root/'link.request.bin',last['input'])==link and len(link)<=LIMITS['link_bytes'],'whole single cold link request independently rebuilt')
 image=read(Path(binding['image_path']),binding['image']);need(pin(image)==last['stdout']and image[:6]==b'\x7fELF\x02\x01'and len(image)<=LIMITS['image_bytes']and inputs[binding['image_path']]['mode']==0o500,'whole actual C executable')
 read(build_root/'toolchain/stack-module-compiler',request['compiler']);read(build_root/'toolchain/stack-linker-session',request['linker']);stack=build['stack'];need(stack['maximum_path_bytes']<=LIMITS['stack_path_bytes']and stack['required_stack_bytes']<=LIMITS['stack_bytes']and stack['reserved_helper_and_startup_bytes']==4096,'all original stack limits')
 for row in binding['references'].values():read(Path(row['path']),row)
 for path,row in list(inputs.items()):read(Path(path),row)
 return dict(schema='f64strided3949.single-cold-84-36-witness.v1',status='PASS_SINGLE_COLD_CURRENT_BYTES_AND_COMPLETED_SOURCE_WITNESS',scope=SCOPE,source=binding['source'],projected=binding['projected'],image=binding['image'],source_report=pin(source_raw),first_build=pin(build_raw),build_request=pin(request_raw),actual_image_path=binding['image_path'],actual_units=31,actual_tools=32,whole_link_requests_reconstructed=1,all_original14_limits_unchanged=True,inputs=inputs,original_observer84_reshape36_main_paired_admission_executed=False,old_physical_qualification_transferred=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False,numerical_qualification_granted=False)
