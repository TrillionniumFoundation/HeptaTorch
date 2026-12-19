#!/usr/bin/env python3
"""Run the complete source gate then the unchanged original native resource controller."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-f64-core3708-public16-consumers-H-v1')
BUILD=Path('/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/native-sampled-v1')
REPOSITORY=Path('/tmp/HeptaTorch-joint-training3471-H-v1/repository')
MANIFESTS={'f32':dict(bytes=28386,sha256='58bad63ab74b7b566e9aad5029e0914f48b28783baed97140233dc9e82dd079f'),'f64':dict(bytes=30597,sha256='cdbd546807fc38cf0b3c3f7d51a06acb18573adb209ba2015abab4cec6aeaa08')}
OUTPUTS={'f32':Path('/tmp/HeptaTorch-adam-f64-core3708-original-f32-public16-native-H-v1'),'f64':Path('/tmp/HeptaTorch-adam-f64-core3708-true-f64-public16-native-H-v1')}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and stat.S_IMODE(a.st_mode)==0o644,'ordinary complete mode0644 source')
 raw=path.read_bytes();b=path.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and pin(raw)==want,'stable whole original source');return raw
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--variant',choices=('f32','f64'),required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated unchanged native launch')
 os.umask(0o022);source=ROOT/'sources'/a.variant;output=OUTPUTS[a.variant];output.mkdir(parents=True,exist_ok=False)
 manifest_raw=read(source/'source-manifest.json',MANIFESTS[a.variant]);manifest=json.loads(manifest_raw)
 names={q.relative_to(source).as_posix() for q in source.rglob('*') if q.is_file()}
 need(names==set(manifest['files'])|{'source-manifest.json'},'complete closed actual frozen consumer source tree')
 for name,want in manifest['files'].items():read(source/name,want)
 supervisor=source/'native/basis-process.py';read(supervisor,SUPERVISOR)
 spec=importlib.util.spec_from_file_location('f64_original_source_gate_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 gate=output/'source-gate';gate.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(source/'check_source.py'),'--output',str(gate/'report.json')]
 save(output/'source-request.json',dict(argv=argv,timeout_seconds=1200,cwd=str(ROOT)))
 terminal=P.execute(argv,output/'source-control',1200,cwd=ROOT)
 save(output/'source-control/terminal.json',terminal)
 need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),'complete original source gate terminal and budget')
 for stream in ('stdout','stderr'):
  raw=(output/'source-control'/('runner.'+stream)).read_bytes();need(pin(raw)==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'entire original source gate streams')
 actual=json.loads((gate/'report.json').read_bytes());need(actual['status']=='PASS_COMPLETE3708_CONSUMER_SOURCES_AND_ALL_ORIGINAL_GATES' and actual['variant']==a.variant and not actual['native_executed'] and not actual['Torch_executed'],'whole actual source gate passed')
 for name,want in manifest['files'].items():read(source/name,want)
 native_manifest=manifest['files']['native/native-source-manifest.json']
 argv=[sys.executable,'-I','-S','-B',str(source/'native/run_native.py'),'--build-output',str(BUILD),'--supervisor',str(supervisor),'--repository',str(REPOSITORY),'--output',str(output/'native-sampled-v1'),'--manifest-sha256',native_manifest['sha256']]
 save(output/'native-request.json',dict(argv=argv,outer_timeout_seconds=1800,original_child_timeout_seconds=1200,original_resource_timeout_seconds=3600,umask='022',source_manifest=MANIFESTS[a.variant],native_manifest=native_manifest))
 os.execv(sys.executable,argv)
if __name__=='__main__':main()
