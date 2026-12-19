#!/usr/bin/env python3
"""Reconstruct the complete3837 retained800 runtime from immutable public inputs."""
import argparse,hashlib,importlib.util,json,os,platform,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
NATIVE=dict(bytes=13361152,sha256='c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25')
PROJECTED=dict(bytes=11431630,sha256='3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete new report')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def relative(name):
 p=Path(name);need(not p.is_absolute()and p.parts and'..'not in p.parts and'\\'not in name,'closed repository input path');return p
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run with python3 -I -S -B')
 need(sys.version_info>=(3,11)and sys.platform=='linux'and platform.machine()=='x86_64','Linux x86-64 and Python3.11 or newer')
 os.umask(0o022);parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repository',type=Path,default=HERE.parents[3]);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 repository=a.repository.resolve(strict=True);output=a.output.absolute();need(not output.exists()and not output.is_symlink(),'choose a new output directory');inputs={}
 def read(path,expected=None,mode=None):
  path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1,'ordinary complete input '+str(path))
  if mode is not None:need(stat.S_IMODE(before.st_mode)==mode,'original input mode')
  raw=path.read_bytes();need(identity(before)==identity(path.lstat())and len(raw)==before.st_size,'whole stable input '+str(path))
  if expected is not None:need(pin(raw)=={k:expected[k]for k in('bytes','sha256')},'complete frozen input '+str(path))
  key=str(path.resolve());row=dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=identity(before));need(key not in inputs or inputs[key]==row,'same physical input throughout');inputs[key]=row;return raw
 lock=json.loads(read(HERE/'source-lock.json',mode=0o644))
 need(len(lock['files'])==3 and not any(p.is_symlink()for p in HERE.rglob('*'))and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'complete closed public entry source package')
 for row in lock['files']:read(HERE/relative(row['path']),row,0o644)
 config=json.loads(read(HERE/'candidate.json',mode=0o644));need(config['schema']=='heptatorch.joint3837.portable-complete-build-inputs.v1'and config['source']==SOURCE and config['native']==NATIVE and config['projected']==PROJECTED,'complete frozen3837 build contract')
 need(len({r['path']for r in config['repository_inputs']})==len(config['repository_inputs']),'unique complete repository manifest')
 for row in config['repository_inputs']:
  raw=read(repository/relative(row['path']),row,0o644);need(hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==row['git_blob'],'complete committed Git object')
 paths={k:repository/relative(v)for k,v in config['entry_paths'].items()};need(pin(read(paths['supervisor']))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged original supervisor');P=module(paths['supervisor'],'joint3837_original_complete_process')
 output.mkdir(parents=True,exist_ok=False);phases=[]
 def phase(name,args,timeout):
  control=output/(name+'-control');control.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)];save(control/'request-intent.json',dict(argv=argv,cwd=str(output),timeout_seconds=timeout,original_supervisor=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')))
  terminal=P.execute(argv,control,timeout,cwd=output,mirror_stderr=False);save(control/'terminal.json',terminal);phases.append(dict(name=name,terminal=terminal));print(json.dumps(dict(phase=name,exit_code=terminal.get('exit_code'),seconds=terminal.get('elapsed_seconds'))),flush=True)
  need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0,'complete successful phase '+name);need(not any(terminal.get(k)for k in BAD),'original normal termination '+name)
 try:
  parent=output/'parent';phase('parent',[paths['parent_build'],'--repository',repository,'--output',parent],4800);pr=json.loads(read(parent/'report.json'))
  need(pr['status']=='PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD'and pr['source']==config['parent_source']and pr['native']==config['parent_native']and pr['all_original800_definitions_retained']and pr['paired_products']==66 and pr['compiler_linker_processes']==64,'fresh complete original parent source and paired native build')
  capture=output/'capture';phase('capture',[paths['capture'],'--repository',repository,'--output',capture,'--aggregate',parent/'source/aggregate.hepta'],1200)
  prepared=output/'prepared-stage';phase('prepare-source',[paths['source_preparer'],'--repository',repository,'--output',prepared],1200);component=prepared/'package';need(pin(read(component/'stage-lock.json'))==config['prepared_source_lock'],'exact46 successor source package')
  source=output/'source';phase('source',[component/'source_stage.py','--parent-source-root',parent/'source','--parent-build-root',parent/'native/build','--parent-source-package',parent/'inputs/package','--basis',parent/'inputs/build-basis','--current-body-capture',capture/'capture.json.gz','--output',source],1200)
  source_raw=read(source/'source-admission.json');sr=json.loads(source_raw);need(sr['status']=='PASS_COMPLETE_CURRENT_PARENT_AND_FULL_SUCCESSOR_SOURCE'and sr['source']==SOURCE and sr['functions']==3837 and sr['whole_parent_source_inverse']and sr['audit']==dict(process_attempts=0,Torch_import_attempts=0),'entire fresh parent and successor source admission')
  projection=output/'projection';phase('projection',[paths['projection_preparer'],'--basis',parent/'inputs/build-basis','--source-root',source,'--parent-source',parent/'source/aggregate.hepta','--parent-original-projection',parent/'native/build/reachable/original-project/aggregate.hepta','--adapter',parent/'native-package/projection-package','--canonical-source',parent/'canonical800.hepta','--component',component,'--source-proof-bytes',len(source_raw),'--source-proof-sha256',pin(source_raw)['sha256'],'--output',projection],1200)
  preflight_path=projection/'actual-preflight/preflight/report.json';pf=json.loads(read(preflight_path));need(pf['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY'and pf['source']==SOURCE and pf['projected']==PROJECTED and pf['functions']==3633 and len(pf['units'])==31 and pf['all_original800_in_actual_partition']and pf['partition_capacity']['external_call_sites']==31560,'complete retained800 projection and original partition')
  native=output/'native';phase('native',[paths['native_guard'],'--source-root',source,'--source-package',component,'--base',parent/'inputs/build-basis','--preflight',preflight_path,'--output',native,'--compiler',parent/'inputs/build-basis/inputs/toolchain/stack-module-compiler','--linker',parent/'inputs/build-basis/inputs/toolchain/stack-linker-session','--projection-package',projection/'projection-package','--canonical-source',parent/'canonical800.hepta','--source-control',output/'source-control','--preparer-package',paths['projection_preparer'].parent,'--preparer-control',output/'projection-control'],4800)
  outer=json.loads(read(native/'report.json'));pair_raw=read(native/'build/paired.json',outer['paired_report']);pair=json.loads(pair_raw)
  need(outer['status']=='PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY'and outer['source']==pair['source']==SOURCE and outer['native']==pair['native']==NATIVE and pair['projected_source']==PROJECTED and outer['outer_timeout_seconds']==3600 and outer['child_phase_timeout_seconds']==1200 and pair['products_count']==len(pair['products'])==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged'],'entire original source-capacity-guard-paired-build linkage')
  for row in pair['products']:
   first,second=[native/'build'/side/row['path']for side in('native-first','native-second')];need(read(first,row,row['mode'])==read(second,row,row['mode']),'entire66 paired products')
  for side,descriptor in zip(('native-first','native-second'),pair['build_reports'],strict=True):
   need(descriptor['path']==side+'/build.json','original complete build receipt order');built=json.loads(read(native/'build'/descriptor['path'],descriptor))
   need(built['status']=='PASS_NATIVE_BUILD_ONLY'and built['link_exit']==0 and built['all_inputs_unchanged']and not built['objects_reused']and built['limits']==config['original_limits']and built['units_planned']==len(built['units'])==31 and len(built['processes'])==32,'all original compiler and linker limits')
   for process in built['processes']:need(process['started']and process['exit_code']==0 and process['stdout_EOF']and process['stderr_EOF']and process['stderr_bytes']==0 and not any(process.get(k)for k in BAD),'all64 original compiler/linker terminals')
  read(native/'source-capacity-admission.json',outer['source_capacity_admission']);read(native/'portable-inputs.json',outer['portable_binding'])
  for path,row in list(inputs.items()):read(Path(path),row,row['mode'])
  report=dict(schema='heptatorch.joint3837.complete-portable-paired-build.v1',status='PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD',source=SOURCE,native=NATIVE,projected=PROJECTED,functions=3837,projected_functions=3633,units=31,paired_products=66,compiler_linker_processes=64,all_original800_definitions_retained=True,original_limits=config['original_limits'],original_child_timeout_seconds=1200,original_paired_timeout_seconds=3600,external_call_sites=31560,parent_report=pin(read(parent/'report.json')),source_report=pin(source_raw),preflight_report=pin(read(preflight_path)),outer_report=pin(read(native/'report.json')),paired_report=pin(pair_raw),phases=phases,inputs=inputs,all_inputs_unchanged=True,binary=str(native/'build/native-first/heptatorch'),Torch_executed=False,runtime_protocol_executed=False,numerical_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
  save(output/'report.json',report);print(json.dumps({k:report[k]for k in('status','source','native','binary','functions','units','paired_products','compiler_linker_processes')},sort_keys=True),flush=True)
 except BaseException:
  save(output/'failure.json',dict(status='FAIL_COMPLETE_PORTABLE3837_BUILD',error=traceback.format_exc(),phases=phases));raise
if __name__=='__main__':main()
