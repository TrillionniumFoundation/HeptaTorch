#!/usr/bin/env python3
"""One immutable parent/source/preflight/paired job with original phase and resource limits."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
SUPERVISOR=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,value,raw=False):
 p.parent.mkdir(parents=True,exist_ok=True);b=value if raw else encode(value)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole output bytes')
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()and stat.S_IMODE(a.st_mode)==0o644,'ordinary frozen source')
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))and len(b)==a.st_size,'stable whole source');return b
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated supervisor')
 os.umask(0o022)
 ap=argparse.ArgumentParser(allow_abbrev=False)
 arguments=('parent-source-root','parent-build-root','basis','parent-source-package','parent-admission-package','parent-admission-original','parent-projection-package','canonical-source')
 for n in(*arguments,'output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();out=a.output.absolute();need(not out.exists(),'independent immutable output root');out.mkdir(parents=True)
 S=module('saved3840_closed_runtime_source',HERE/'source_stage.py');own_lock=S.package(read);S.native_inverse(read)
 need(pin(read(HERE/'basis-process.py'))==SUPERVISOR,'complete original process supervisor')
 P=module('saved3840_original_process',HERE/'basis-process.py');phases=[]
 request=dict(argv=sys.argv,original_phase_seconds=1200,outer_timeout_seconds=3600,source_package_lock=own_lock,original_supervisor=SUPERVISOR)
 save(out/'request.json',request)
 def run(name,argv,control,cwd):
  control.mkdir(parents=True,exist_ok=False)
  intent=dict(argv=list(map(str,argv)),cwd=str(cwd),timeout_seconds=1200,original_supervisor=SUPERVISOR)
  save(control/'request-intent.json',intent)
  terminal=P.execute(list(map(str,argv)),control,1200,cwd=cwd);save(control/'terminal.json',terminal)
  need(terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in BAD),'complete original1200 phase '+name)
  row=dict(name=name,request=pin(read(control/'request-intent.json')),terminal=terminal);phases.append(row);save(out/('phases-through-'+name+'.json'),phases)
  return terminal
 source_argv=[sys.executable,'-I','-S','-B',HERE/'source_stage.py']
 for n in arguments:source_argv.extend(['--'+n,getattr(a,n.replace('-','_')).resolve(strict=True)])
 source_argv.extend(['--output',out/'source'])
 run('source',source_argv,out/'source-control',out)
 source=json.loads(read(out/'source/report.json'));need(source['status']=='PASS_COMPLETE_ORIGINAL_PARENT_AND_CURRENT_SOURCE_ONLY'and source['source']==S.SOURCE,'entire actual current source gate')
 projection=out/'source/projection-package';candidate=out/'source/grafted/aggregate.hepta'
 preflight_argv=[sys.executable,'-I','-S','-B',projection/'run_supervised.py','--source',candidate,'--basis',a.basis.resolve(strict=True),'--canonical-source',a.canonical_source.resolve(strict=True),'--expected-source-lock-sha256',S.PROJECTION_LOCK['sha256'],'--output',out/'projection']
 save(out/'source/original-supervisor-request.json',dict(argv=list(map(str,preflight_argv)),outer_timeout_seconds=3600,original_phase_seconds=1200))
 run('preflight',preflight_argv,out/'projection-control',out)
 preflight=json.loads(read(out/'projection/report.json'));need(preflight['status']=='PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY','entire supervised original projection/capacity')
 inner=json.loads(read(out/'projection/preflight/report.json'));need(inner['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY','complete original projection source gate')
 native=out/'native';native.mkdir()
 argv=[sys.executable,'-I','-S','-B',HERE/'native-package/build.py','--source',candidate,'--base',a.basis.resolve(strict=True),'--projection-package',projection,'--canonical-source',a.canonical_source.resolve(strict=True),'--compiler',a.basis.resolve(strict=True)/'inputs/toolchain/stack-module-compiler','--linker',a.basis.resolve(strict=True)/'inputs/toolchain/stack-linker-session','--output',native/'build']
 terminal=run('native',argv,native/'control',native)
 pair=json.loads(read(native/'build/paired.json'))
 need(pair['schema']=='heptatorch.joint3840-retain800.paired-native.v1'and pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['source']==S.SOURCE and pair['projection_package']==S.PROJECTION_LOCK and pair['canonical']==S.CANONICAL and pair['products_count']==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged'],'whole actual paired native source/products')
 need(S.package(read)==own_lock,'complete runtime source package reread unchanged')
 native_report=dict(schema='heptatorch.saved3840.supervised-direct-paired-native.v1',status='PASS_ORIGINAL_DIRECT_PAIRED_NATIVE_BUILD_ONLY',process=terminal,paired=pin(read(native/'build/paired.json')),source=pair['source'],native=pair['native'],units=31,products_per_side=66,original_phase_seconds=1200,original_outer_seconds=3600,numeric_qualification_granted=False)
 save(native/'report.json',native_report)
 report=dict(schema='heptatorch.saved3840.complete-source-and-paired-production.v1',status='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY',source=pair['source'],projected_source=pair['projected_source'],native=pair['native'],source_report=pin(read(out/'source/report.json')),preflight=pin(read(out/'projection/preflight/report.json')),supervised_preflight=pin(read(out/'projection/report.json')),paired=pin(read(native/'build/paired.json')),native_report=pin(read(native/'report.json')),source_package_lock=own_lock,phases=phases,units=31,products_per_side=66,compiler_linker_processes=64,original_phase_seconds=1200,original_outer_seconds=3600,original_image_bytes=16777216,original_global_patch_capacity=32768,numeric_qualification_granted=False,Torch_executed=False,original14_qualified=False,original35_qualified=False)
 save(out/'report.json',report)
 print(json.dumps({k:v for k,v in report.items()if k!='phases'},sort_keys=True),flush=True)
if __name__=='__main__':main()
