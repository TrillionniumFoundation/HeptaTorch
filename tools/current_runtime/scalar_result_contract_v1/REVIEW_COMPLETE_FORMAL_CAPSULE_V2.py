#!/usr/bin/env python3
"""Read a complete fixed CI capsule and re-execute its unchanged machine algorithms."""
import argparse,ast,gzip,hashlib,json,os,stat,struct,sys,time,traceback,types,zipfile,zlib
from pathlib import Path,PurePosixPath
ARCHIVE={'bytes':31513520,'sha256':'501f921e4ff9f14518dfe1e91efc75c8acb2b0bd1095942e7b46fe1e8f936eb3'}
CENSUS={'bytes':190194,'sha256':'759614a69b504e8e651b95a08340bb5e7e7c7a7094576d9c07252e73549b97dc'}
HEAD='12faa3d153c694a0a2d277a34966b81cbbefbaff'
BASE='/home/runner/work/_temp/heptatorch-scalar-result-52972355076-1/'
LIMITS={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
COUNTS={'functions':4482,'blocks':44491,'instructions':210595,'external_calls':26586,'unit_count':64}
BLOCK={'bytes':9315,'sha256':'e4ffbe664e41de5bd56fa4c8029feb0e4d465dcf9280010de0b66a9c7cf53d0b'}
MACHINE={'bytes':42177,'sha256':'62c4ecb30578c10eb2a93e3a075a81ea06f119d29150985cc9e850016dd59314'}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def ident(row):return {k:row[k]for k in('bytes','sha256')}
def unique(rows):
 result={}
 for key,value in rows:
  need(key not in result,'duplicate JSON key');result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def store(path,raw):
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,'complete create-only output inverse')
def load_module(name,raw,path):
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--archive',type=Path,required=True);p.add_argument('--census',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated original assertion-enabled reader')
 need(not a.output.exists(),'fresh independent readback output');a.output.mkdir(parents=True)
 start=time.monotonic();report={'schema':'heptatorch.scalar-result.complete-formal-capsule-replay.v1','status':'FAIL','head':HEAD,'run_id':52972355076,'job_id':164011171471,'artifact_id':18333865392,'archive':ARCHIVE,'native_executed':False,'Torch_executed':False,'compiler_executed':False,'linker_executed':False,'new_local_aggregate_memory_claimed':False,'runtime_qualified':False,'production_registry_changed':False}
 store(a.output/'CONTROLLER.py',Path(__file__).read_bytes())
 try:
  archive_before=version(a.archive);need(pin(a.archive.read_bytes())==ARCHIVE,'entire fixed official ZIP');census_raw=a.census.read_bytes();need(pin(census_raw)==CENSUS,'entire original full member census');census=parse(census_raw)
  need(census['member_count']==536 and census['decoded_bytes']==173128857 and census['archive']==ARCHIVE and census['all_member_CRC_SHA256_GitSHA_EOF_checked']is True,'complete original census population')
  members={r['path']:r for r in census['members']};need(len(members)==536,'unique complete member census')
  seen_reads={}
  with zipfile.ZipFile(a.archive)as z:
   need(len(z.infolist())==536 and [r.filename for r in z.infolist()]==[r['path']for r in census['members']],'all ordered original ZIP members')
   for entry in z.infolist():
    name=PurePosixPath(entry.filename);need(not name.is_absolute()and'..'not in name.parts,'contained archive member')
    raw=z.read(entry);r=members[entry.filename];need(pin(raw)==ident(r)and entry.CRC==r['CRC32']and entry.compress_size==r['compressed_bytes'],'whole member CRC SHA and compressed count')
    need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob_sha'],'whole member Git identity')
   def data(name):
    need(name in members,'fixed contained member '+name);raw=z.read(name);need(pin(raw)==ident(members[name]),'whole repeated archive read')
    seen_reads[name]=ident(members[name]);return raw
   def obj(name):return parse(data(name))
   def read(row):
    name=row['path'];need(type(name)is str and name.startswith(BASE),'historical path mapped only inside fixed archive')
    relative=name[len(BASE):];raw=data(relative);need(pin(raw)==ident(row),'complete historical logical input identity')
    return raw
   def metadata(row,path):
    need(row['path']==str(path),'exact historical logical metadata path')
    raw=read(row);return parse(raw),raw
   stages={}
   expected={'source':(0,'PASS_COMPLETE110_SOURCE_ONLY'),'toolchain':(19,'PASS_NEW_EXACT_TOOLCHAIN_BUILD'),'native':(0,'PASS_INDEPENDENT_NATIVE_BUILD_ONLY'),'machine':(19,'PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY')}
   for stage,(nice,status)in expected.items():
    r=obj(stage+'/REPORT.json');child=obj(stage+'/CHILD.json');limits=obj(stage+'/OBSERVED_LIMITS.json')
    need(r['stage']==stage and r['head']==HEAD and r['status']==status and r['process']==child and r['limits']==limits,'whole original stage/report/child/limits relation')
    need(r['runtime_qualified']is False and r['full_pytorch_rewrite_complete']is False and r['all_watched_inputs_unchanged']is True,'no inherited runtime qualification')
    need(child['exit_code']==0 and child['child_reaped']is True and child['all_child_processes_terminated']is True and child['stdout_EOF']is True and child['stderr_EOF']is True and child['elapsed_seconds']<600,'complete original stage terminal')
    need(child['child_cgroups']==[]and child['cgroup_members_after_child_exit'].strip()==limits['properties']['ExecMainPID'],'only original supervisor remains in aggregate cgroup')
    need(limits['aggregate_memory_max_bytes']==4294967296 and limits['runtime_max_seconds']==600 and limits['nice']==nice,'observed original600s aggregate4GiB policy')
    properties=limits['properties'];need(properties['MemoryMax']=='4294967296'and properties['RuntimeMaxUSec']=='10min'and properties['Nice']==str(nice)and properties['KillMode']=='control-group'and properties['CPUQuotaPerSecUSec']=='infinity','complete original systemd properties')
    need(limits['service_CPU_quota']is None and all(v['quota']=='max'for v in limits['ancestor_CPU_limits']),'all ancestor CPU quotas unbounded')
    for events in(limits['memory_events_before'],r['memory_events_after']):
     need(all(int(line.split()[1])==0 for line in events.splitlines()),'complete original memory events have no OOM or limit hits')
    need(read(child['stderr'])==b''and pin(read(child['stdout']))==ident(child['stdout']),'entire original stage streams')
    stages[stage]={'status':status,'limits':limits,'process':child,'memory_events_after':r['memory_events_after']}
   source=obj('source/REPORT.json')['source_result'];need(source['source_files']==110 and source['source_bytes']==32994865 and source['original14_limits']==LIMITS,'all110 original sources and original14 caps')
   tool=obj('toolchain/build/build.json');need(tool['actual_native_processes']==4 and len(tool['processes'])==4 and tool['new_independent_build']is True,'all four actual toolchain children')
   need([p['label']for p in tool['processes']]==['compile-parent','link-parent','compile-candidate','link-candidate'],'exact original toolchain order')
   for process in tool['processes']:
    prefix='toolchain/build/processes/'+process['label']+'/'
    need(process==obj(prefix+'terminal.json'),'complete original tool terminal')
    need(process['exit_code']==0 and process['started']is True and process['timed_out']is False and process['stdout_EOF']is True and process['stderr_EOF']is True and process['deadline_seconds']==120,'full tool process success under original120s')
    need(process['actual_executable_observed']is True and process['actual_proc_exe']==process['tool'],'complete real executable observed')
    for role,filename in(('input','input.bin'),('stdout','stdout.bin'),('stderr','stderr.bin'),('birth','birth.proc-stat.bin'),('actual_proc_exe','actual-exe.bin')):
     need(pin(data(prefix+filename))==process[role],'entire original tool '+role)
    need(data(prefix+'stderr.bin')==b'','whole empty tool stderr')
   S=obj('native/result/REPORT.json');J=obj('native/result/cold/build.json');machine=obj('machine/result/REPORT.json')
   product=obj('native/result/ORIGINAL65_PRODUCT_READBACK.json');binding=obj('native/result/COMPLETE110_INPUT_BINDING.json');input_readback=obj('native/result/COMPLETE_INPUT_READBACK.json');I=obj('machine/result/CANONICAL_SOURCE_INDEX.json');profile=obj('preparation/package/PROFILE.json')
   need(pin(data('preparation/package/PROFILE.json'))=={'bytes':21792,'sha256':'547793c686ccb480b44bbe193117dc69ffa79b3581caa926819588bd8b9d6a5c'},'whole candidate profile identity')
   need(J['limits']==machine['original_limits']==binding['original14_limits']==LIMITS and len(J['processes'])==65 and len(J['units'])==64,'all65 records and all14 caps')
   need(J['processes']==S['preserved_original_process_records']==product['all65_original_records'],'complete original65 records equal across carriers')
   need(S['children']==product['children']and len(S['children'])==65,'all65 original runtime argv cwd environment records')
   need(J['source_sha256']=='647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451'and J['complete_core_bodies_matched']==4482,'exact4482 full core')
   need(all(J[k]==COUNTS[k]for k in('functions','blocks','instructions'))and J['units_planned']==64,'whole source counts')
   need(J['objects_reused']is False and J['result_executable_executed']is False and S['runtime_qualified']is False and machine['runtime_qualified']is False,'fresh build and no numerical claim')
   for process in J['processes']:
    need(process['started']is True and process['exit_code']==0 and process['stdout_EOF']is True and process['stderr_EOF']is True and process['stderr_bytes']==0 and not process.get('timed_out',False),'all65 actual terminal EOFs')
   for number,child in enumerate(S['children']):
    executable=BASE+'native/result/cold/toolchain/'+('stack-module-compiler'if number<64 else'stack-linker-session')
    need(child=={'argv':[executable],'executable':executable,'cwd':BASE+'native/result/cold','env':{'PATH':''}},'all65 actual original invocation identities')
   source_rows=binding['rows'];groups={}
   for group,count in(('source82',82),('client14',14),('canonical_client14',14)):
    need(len(source_rows[group])==count and I[group]==source_rows[group],'entire original source group')
    groups[group]={name:read(row)for name,row in source_rows[group].items()}
   need(sum(map(len,groups.values()))==110 and binding['all64_imported_call_occurrences']==26586,'whole110 and imported-call population')
   need(input_readback['all_watched_rechecks_completed']is True and input_readback['readback_error']is None and input_readback['canonical_versions_before']==binding['versions_before'],'original physical-version closure retained as historical evidence')
   need(input_readback['watched_inputs']==S['watched_inputs']and len(S['watched_inputs'])==120,'entire120 original watched-input set')
   for row in S['watched_inputs'].values():read(row)
   need(len(J['inputs'])==70,'whole70 original builder inputs')
   for path,identity in J['inputs'].items():read({'path':path,**identity})
   proof_raw=zlib.decompress(read(machine['complete_machine_proof']['compressed']));need(pin(proof_raw)==machine['complete_machine_proof']['decoded'],'complete zlib proof inverse');proof=parse(proof_raw)
   need(len(proof['units'])==64 and proof['original_processes']==J['processes']and proof['runtime_observed_children']==S['children'],'all64 complete proof and original65 terminals')
   controller=data('machine/result/CONTROLLER.py');need(pin(controller)==MACHINE,'exact entire original machine controller')
   tree=ast.parse(controller);bodies=[x.body for x in tree.body if isinstance(x,ast.Try)];body=next(v for v in bodies if any(isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='mr'for t in n.targets)for n in v))
   def assignment(name):return next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets))
   nodes=body[assignment('mr'):assignment('startup_row')];lines=controller.splitlines(keepends=True);block=b''.join(lines[nodes[0].lineno-1:nodes[-1].end_lineno])
   need(len(nodes)==49 and pin(block)==BLOCK,'entire original four computational blocks retained without edits')
   original_builder=groups['source82']['tools/current_runtime/build.py'];original_inspector=groups['source82']['tools/stack_budget/inspect_stack.py']
   need(pin(original_builder)=={'bytes':18797,'sha256':'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}and pin(original_inspector)=={'bytes':4962,'sha256':'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'},'entire unchanged source checker and machine decoder/stack engine')
   M=load_module('_formal_capsule_original_builder',original_builder,I['source82']['tools/current_runtime/build.py']['path']);inspector=load_module('_formal_capsule_original_inspector',original_inspector,I['source82']['tools/stack_budget/inspect_stack.py']['path'])
   need(M.LIMITS==LIMITS,'original checker caps unchanged')
   request=obj('native/result/REQUEST.json');supervisor_raw=data('formal/current110_supervised65.py');SUPERVISOR=Path(request['controller']['path'])
   Q={'source_index':machine['source_index'],'native':S['native'],'build':S['build'],'expected_source_counts':COUNTS,'limits':LIMITS}
   for role in('compiler','linker'):Q[role]={'path':request[role],**profile['toolchain'][role]}
   builder_row=S['executed_builder'];derived_inspector_row={'path':BASE+'preparation/package/'+profile['stack_inspector']['path'],**ident(profile['stack_inspector'])}
   need(read(builder_row)==original_builder.replace(b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n',b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n',1),'whole actual builder linker-only relation')
   ns=dict(ast=ast,types=types,hashlib=hashlib,json=json,struct=struct,Path=Path,need=need,pin=pin,ident=ident,parse=parse,encode=encode,read=read,metadata=metadata,M=M,inspector=inspector,I=I,J=J,S=S,Q=Q,groups=groups,source_rows=source_rows,profile=profile,builder_row=builder_row,derived_inspector_row=derived_inspector_row,expected_counts=COUNTS,product=product,binding=binding,supervisor_raw=supervisor_raw,SUPERVISOR=SUPERVISOR,request=request,tool_root=Path(BASE+'toolchain/build'),BUILD_ROOT=Path(BASE+'native/result'),R={})
   helper=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='original_header_helper'];need(len(helper)==1,'one whole original startup helper selector')
   exec(compile(ast.Module(body=helper,type_ignores=[]),'<entire-original-startup-helper>','exec',dont_inherit=True,optimize=0),ns)
   exec(compile(ast.Module(body=[body[assignment('fixed_header')]],type_ignores=[]),'<entire-original-fixed-header-inputs>','exec',dont_inherit=True,optimize=0),ns);Q.update(ns['fixed_header'])
   replay_started=time.monotonic();exec(compile(ast.Module(body=nodes,type_ignores=[]),'<entire-original-machine-four-blocks>','exec',dont_inherit=True,optimize=0),ns);replay_elapsed=time.monotonic()-replay_started
   need(ns['units']==proof['units']and ns['budget']==proof['complete_stack']and ns['startup']==proof['complete_current_startup'],'all original64 decoded records, every path, and whole startup are independently identical')
   need(ns['whole_counts']==machine['whole_machine_counts']=={'functions':4510,'blocks':44638,'instructions':211289}and ns['imported_calls']==26586,'complete original machine and call populations')
   need(ns['source_summary']==machine['source_summary']==source['source'],'all4482 full source summaries independently equal')
   need(pin(ns['image'])=={'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}and 16777216-len(ns['image'])==8192,'whole exact formal image and original headroom')
   complete={'schema':'heptatorch.scalar-result.complete-original-algorithm-replay.v1','complete_original_four_blocks':BLOCK,'entire_original_machine_controller':MACHINE,'source_summary':ns['source_summary'],'units':ns['units'],'complete_stack':ns['budget'],'complete_current_startup':ns['startup'],'complete_link_payload':pin(ns['link']),'entire_original_proof':pin(proof_raw),'all_decoded_records_equal':True,'native_executed':False,'Torch_executed':False,'runtime_qualified':False}
   raw=encode(complete);packed=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(packed)==raw,'whole independent proof compression inverse');store(a.output/'COMPLETE_REPLAY.json.gz',packed)
   report.update(status='PASS_COMPLETE_FORMAL_CAPTURE_AND_UNCHANGED_MACHINE_ALGORITHM_REPLAY',complete_members=536,decoded_bytes=173128857,complete_CRC_SHA_GitSHA_EOF=True,original_stages=stages,original_tool_processes=tool['processes'],original65_processes=J['processes'],original65_runtime_children=S['children'],source_files=110,builder_inputs=70,watched_inputs=120,source_counts=S['source_counts'],machine_counts=ns['whole_counts'],imported_calls=ns['imported_calls'],native=ident(S['native']),image_headroom_bytes=8192,original14_limits=LIMITS,stack=ns['stack'],original_four_blocks=BLOCK,original_four_blocks_AST_nodes=49,replay_seconds=replay_elapsed,complete_replay={'compressed':pin(packed),'decoded':pin(raw)},repeated_whole_member_reads=seen_reads,historical_physical_versions_not_reassigned=True,new_scalar1500_1800_runtime_gate_satisfied=False)
  need(version(a.archive)==archive_before and pin(a.archive.read_bytes())==ARCHIVE,'complete current restored archive physical identity unchanged')
  report['actual_restored_archive_version']=archive_before
 except BaseException:
  report['error']=traceback.format_exc()
 report['elapsed_seconds']=time.monotonic()-start;store(a.output/'REPORT.json',encode(report));print(json.dumps({k:report.get(k)for k in('status','complete_members','source_files','machine_counts','imported_calls','native','image_headroom_bytes','replay_seconds','elapsed_seconds','error')},sort_keys=True),flush=True)
 return int(not report['status'].startswith('PASS_'))
if __name__=='__main__':raise SystemExit(main())

