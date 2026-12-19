#!/usr/bin/env python3
"""Reconstruct and admit the complete3838 HIA runtime from committed inputs."""
import argparse,base64,hashlib,importlib.util,json,os,platform,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
PREVIOUS=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
PREVIOUS_NATIVE=dict(bytes=13361152,sha256='c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25')
PROJECTED=dict(bytes=11435500,sha256='d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def relative(name):
 p=Path(name);need(not p.is_absolute()and p.parts and'..'not in p.parts and'\\'not in name,'closed repository-relative path');return p
def save(p,value):
 b=value if isinstance(value,bytes)else encoded(value);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete new output readback')
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run with python3 -I -S -B')
 need(sys.version_info>=(3,11)and sys.platform=='linux'and platform.machine()=='x86_64','Linux x86-64 and Python3.11 or newer')
 os.umask(0o022);parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repository',type=Path,default=HERE.parents[3]);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 repo=a.repository.resolve(strict=True);out=a.output.absolute();need(not out.exists()and not out.is_symlink(),'choose a new output directory');inputs={}
 def read(p,want=None,mode=0o644):
  p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary exact-mode input '+str(p));b=p.read_bytes()
  need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'entire stable input')
  if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole fixed input '+str(p))
  key=str(p.resolve());row=dict(**pin(b),mode=mode,physical=identity(s));need(key not in inputs or inputs[key]==row,'same physical input throughout');inputs[key]=row;return b
 lock=json.loads(read(HERE/'source-lock.json'));need(len(lock['files'])==3 and not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'complete closed public entry')
 for row in lock['files']:read(HERE/relative(row['path']),row)
 config=json.loads(read(HERE/'candidate.json'));need(config['schema']=='heptatorch.joint3838.complete-portable-build-inputs.v1'and config['source']==SOURCE and config['native']==NATIVE and config['projected']==PROJECTED,'complete current3838 contract')
 need(len({r['path']for r in config['repository_inputs']})==len(config['repository_inputs']),'unique complete committed inputs')
 for row in config['repository_inputs']:
  b=read(repo/relative(row['path']),row,row['mode']);need(hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==row['git_blob'],'complete committed Git object')
 paths={k:repo/relative(v)for k,v in config['entry_paths'].items()};P=module(paths['supervisor'],'public3838_original_process');read(paths['supervisor'],SUPERVISOR)
 out.mkdir(parents=True,exist_ok=False);phases=[]
 def phase(name,args,timeout=1200,control=None,cwd=None):
  control=out/(name+'-control')if control is None else control;cwd=out if cwd is None else cwd;control.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',*map(str,args)];save(control/'request-intent.json',dict(argv=argv,cwd=str(cwd),timeout_seconds=timeout,original_supervisor=SUPERVISOR))
  terminal=P.execute(argv,control,timeout,cwd=cwd,mirror_stderr=False);save(control/'terminal.json',terminal);phases.append(dict(name=name,terminal=terminal))
  print(json.dumps(dict(phase=name,exit_code=terminal.get('exit_code'),seconds=terminal.get('elapsed_seconds')),sort_keys=True),flush=True)
  need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in BAD),'complete original phase '+name)
  return terminal
 def admitted(path,source,native,calls):
  raw=read(path);r=json.loads(raw);need(r['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and r['source']==source and r['native']==native,'complete current source/native admission')
  need(r['units']==31 and r['products_per_side']==66 and r['processes']==64 and r['external_call_sites']==calls and r['original_global_patch_capacity']==32768 and r['all_inputs_whole_bytes_and_identity_rechecked'],'all original source/capacity/physical predicates')
  need(r['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not r['new_native_executed']and not r['Torch_executed'],'complete read-only admission audit');return raw,r
 try:
  previous=out/'previous3837';phase('previous3837',[paths['parent_build'],'--repository',repo,'--output',previous],4800)
  previous_raw=read(previous/'report.json');pr=json.loads(previous_raw);need(pr['status']=='PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD'and pr['source']==PREVIOUS and pr['native']==PREVIOUS_NATIVE and pr['all_original800_definitions_retained']and pr['paired_products']==66 and pr['compiler_linker_processes']==64,'entire fresh3837 public reconstruction')
  parent=previous/'parent';basis=parent/'inputs/build-basis';canonical=parent/'canonical800.hepta'
  cold=paths['historical_archive'];index=json.loads(read(cold/'archive-index.json'));pieces=[]
  for row in index['parts']:
   b=read(cold/relative(row['path']),row);need(b.endswith(b'\n')and b.count(b'\n')==1,'complete archive text part');pieces.append(b[:-1])
  packed=base64.b64decode(b''.join(pieces),validate=True);need(pin(packed)==index['archive']==dict(bytes=892307,sha256='b47f69583a1a642fb53230f9dfdef8715235fb410751d67405027d654825792c'),'entire historical source-function reference archive')
  save(out/'historical-source-reference.tar.gz',packed);phase('historical-source-reference',[cold/'recover.py','--archive',out/'historical-source-reference.tar.gz','--output',out/'historical-source-reference/original'])
  original_J=out/'historical-source-reference/original/admission-v2/admission.json';read(original_J,dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b'))
  source=out/'source';phase('source',[paths['run_source'],'--parent',parent/'source/aggregate.hepta','--parent-source-package',parent/'inputs/package','--joint-package',paths['joint_package'],'--incoming-package',paths['incoming_package'],'--verifier-package',paths['source_verifier_package'],'--parent-admission-original',original_J,'--output',source])
  source_raw=read(source/'source-report.json');sr=json.loads(source_raw);need(sr['status']=='PASS_COMPLETE_GRAFT_AND_ORIGINAL_SOURCE_GATES_ONLY'and sr['source']==SOURCE and sr['functions']==3838 and sr['all_inputs_rechecked']and sr['audit']==dict(process_attempts=0,Torch_import_attempts=0),'complete original source gate')
  preparation=out/'preparation';original_preparer=read(paths['projection_preparer_basis'],dict(bytes=11429,sha256='f332bbc25748217a0f164f6e5edc717edba9a745c35cef410a913363d6b54f86'))
  before="SOURCE_PROOF=dict(bytes=55041,sha256='3ad05679ca1609686623a476e15068c7b1a057144320c18fdca86dd78f1298eb')";after="SOURCE_PROOF=dict(bytes="+str(len(source_raw))+",sha256='"+pin(source_raw)['sha256']+"')"
  need(original_preparer.count(before.encode())==1,'one whole source-proof binding line');preparer=original_preparer.replace(before.encode(),after.encode(),1)
  need(preparer.count(after.encode())==1 and preparer.replace(after.encode(),before.encode(),1)==original_preparer,'entire original preparer inverse')
  save(preparation/'basis-prepare_projection.py',original_preparer);save(preparation/'prepare_projection.py',preparer);save(preparation/'prepare-projection-inverse.json',dict(original=pin(original_preparer),derived=pin(preparer),changes=[dict(before=before,after=after,count=1)],whole_forward_and_reverse_equal=True))
  original_status=read(paths['old_status_source'],dict(bytes=10435,sha256='462c57eddb8ce000a967bf36667b4abf1c70fc53f7de868e348b34187bec807f'));save(preparation/'basis-old_admit_readonly.py',original_status)
  projection=out/'projection';phase('projection',[preparation/'prepare_projection.py','--source-root',source,'--parent-source',parent/'source/aggregate.hepta','--parent-projection',parent/'native/build/reachable/original-project/aggregate.hepta','--adapter',parent/'native-package/projection-package','--joint-package',paths['joint_package'],'--incoming-package',paths['incoming_package'],'--basis',basis,'--canonical-source',canonical,'--old-status-source',preparation/'basis-old_admit_readonly.py','--output',projection])
  preflight_path=projection/'actual-preflight/preflight/report.json';preflight_raw=read(preflight_path);pf=json.loads(preflight_raw);need(pf['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY'and pf['source']==SOURCE and pf['projected']==PROJECTED and pf['functions']==3634 and len(pf['units'])==31 and pf['all_original800_in_actual_partition']and pf['partition_capacity']['external_call_sites']==31568,'complete original3838 projection and capacity')
  native=out/'native';package=native/'package';native_lock=read(paths['native_package']/'source-lock.json',dict(bytes=583,sha256='2be393e564bfe3679d9265057f8d5256a5b153b8232e637b232df091cb79ada2'));nl=json.loads(native_lock);need(len(nl['files'])==3 and not any(p.is_symlink()for p in paths['native_package'].rglob('*'))and{p.relative_to(paths['native_package']).as_posix()for p in paths['native_package'].rglob('*')if p.is_file()}=={r['path']for r in nl['files']}|{'source-lock.json'},'complete unchanged four-file native package')
  for row in nl['files']:save(package/relative(row['path']),read(paths['native_package']/relative(row['path']),row))
  save(package/'source-lock.json',native_lock);build=native/'build'
  phase('native',[package/'build.py','--source',source/'joint3838/aggregate.hepta','--base',basis,'--projection-package',projection/'projection-package','--canonical-source',canonical,'--compiler',basis/'inputs/toolchain/stack-module-compiler','--linker',basis/'inputs/toolchain/stack-linker-session','--output',build],control=native/'control',cwd=native)
  pair_raw=read(build/'paired.json');pair=json.loads(pair_raw);need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['source']==SOURCE and pair['projected_source']==PROJECTED and pair['native']==NATIVE and pair['products_count']==len(pair['products'])==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged']and pair['original_phase_timeout_seconds']==1200 and pair['original_native_image_limit_bytes']==16777216,'complete original paired native result')
  for row in pair['products']:need(read(build/'native-first'/row['path'],row,row['mode'])==read(build/'native-second'/row['path'],row,row['mode']),'all66 full product pairs')
  need(len(pair['build_reports'])==2,'both complete build reports')
  for side,descriptor in zip(('native-first','native-second'),pair['build_reports'],strict=True):
   need(descriptor['path']==side+'/build.json','original report order');r=json.loads(read(build/descriptor['path'],descriptor))
   need(r['status']=='PASS_NATIVE_BUILD_ONLY'and r['link_exit']==0 and r['all_inputs_unchanged']and not r['objects_reused']and r['limits']==config['original_limits']and r['units_planned']==len(r['units'])==31 and len(r['processes'])==32,'all14 original limits and31 units')
   for process in r['processes']:need(process['started']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and process['stderr_bytes']==0 and not any(process.get(k)for k in BAD),'all64 original process terminals')
  current_package=paths['admission_package'];parent_package=current_package/'basis3837';parent_admission_path=out/'previous3837-admission/admission.json'
  phase('previous3837-admission',[parent_package/'run_admission.py','--source-root',previous/'source','--build-root',previous/'native/build','--basis',basis,'--source-package',previous/'prepared-stage/package','--output',parent_admission_path])
  parent_J_raw,parent_J=admitted(parent_admission_path,PREVIOUS,PREVIOUS_NATIVE,31560)
  roots=dict(source_root=source,source_package=paths['incoming_package'],basis=basis,build_root=build,previous_source_root=previous/'source',previous_build_root=previous/'native/build',previous_source_package=previous/'prepared-stage/package',previous_admission_package=parent_package,previous_admission_report=parent_admission_path,source_request=out/'source-control/request-intent.json',source_control=out/'source-control',projection_package=projection/'projection-package',preflight=preflight_path,projection_preparer=preparation/'prepare_projection.py',projection_preparer_basis=preparation/'basis-prepare_projection.py',original_projection_package=parent/'native-package/projection-package',original_parent_projection=parent/'native/build/reachable/original-project/aggregate.hepta',original_status_source=preparation/'basis-old_admit_readonly.py',canonical=canonical)
  context_args=[paths['prepare_context'],'--admission-package',current_package]
  for name,value in roots.items():context_args+=['--'+name.replace('_','-'),value]
  phase('current-context',context_args)
  admission_path=out/'admission/admission.json';phase('current-admission',[current_package/'run_admission.py','--source-root',source,'--build-root',build,'--basis',basis,'--source-package',paths['incoming_package'],'--output',admission_path])
  current_J_raw,current_J=admitted(admission_path,SOURCE,NATIVE,31568)
  for path,row in list(inputs.items()):read(Path(path),row,row['mode'])
  report=dict(schema='heptatorch.joint3838.complete-portable-admitted-build.v1',status='PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION',source=SOURCE,native=NATIVE,projected=PROJECTED,functions=3838,projected_functions=3634,units=31,paired_products=66,compiler_linker_processes=64,external_call_sites=31568,all_original800_definitions_retained=True,original_limits=config['original_limits'],original_child_timeout_seconds=1200,previous_public_entry_report=pin(previous_raw),source_report=pin(source_raw),preflight_report=pin(preflight_raw),paired_report=pin(pair_raw),previous_admission_report=pin(parent_J_raw),current_admission_report=pin(current_J_raw),phases=phases,inputs=inputs,all_inputs_unchanged=True,binary=str(build/'native-first/heptatorch'),source_root=str(source),build_root=str(build),basis=str(basis),source_package=str(paths['incoming_package']),admission_package=str(current_package),admission_report=str(admission_path),Torch_executed=False,runtime_protocol_executed=False,numerical_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
  save(out/'report.json',report);print(json.dumps({k:report[k]for k in('status','source','native','binary','functions','units','paired_products','compiler_linker_processes','current_admission_report')},sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',dict(status='FAIL_COMPLETE_PORTABLE3838_BUILD',error=traceback.format_exc(),phases=phases));raise
if __name__=='__main__':main()
