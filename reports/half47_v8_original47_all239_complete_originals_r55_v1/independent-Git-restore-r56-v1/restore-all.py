#!/usr/bin/env python3
import hashlib,importlib.util,inspect,json,os,stat,sys
from pathlib import Path
R=Path("/tmp/heptatorch-half47-full1559-git-restored-r56-v1")
M=R/'materialized'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def write(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary unique physical input')
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=identity(p);raw=p.read_bytes();need(identity(p)==before and len(raw)==before[4],'whole stable file');return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated Git-only physical restoration')
mr=read(R/'materialization.json');need(pin(mr)=={"bytes":57471,"sha256":"c7120706311b7b0a5bf075397d43164a297a17f25e9eb86330e915769c6e0205","blob":"aa84712971474f79c27eea9cb66ab83afe364fa8"},'entire fixed Git readback map')
plan=json.loads(mr);need(plan['paths']==len(plan['files'])==98 and plan['unique_blobs']==91,'complete repository path and unique object census')
normalizations=[];inputs={}
for row in plan['files']:
 rel=Path(row['relative']);need(not rel.is_absolute() and '..' not in rel.parts,'contained fixed Git path');p=M/rel;raw=read(p);wanted={k:row[k] for k in ('bytes','sha256','blob')}
 if pin(raw)!=wanted:
  need(raw.endswith(b'\n') and pin(raw[:-1])==wanted,'only patch-added final newline may be removed after whole original Git pin')
  before=pin(raw);raw=raw[:-1];p.write_bytes(raw);normalizations.append(dict(path=str(p),before=before,after=pin(raw)))
 p.chmod(row['physical_mode']);need(pin(read(p))==wanted and stat.S_IMODE(p.stat().st_mode)==row['physical_mode'],'all98 exact Git bytes and original package modes')
 inputs[str(p)]=dict(pin=wanted,identity=identity(p))
need({p.relative_to(M).as_posix() for p in M.rglob('*') if p.is_file()}=={r['relative'] for r in plan['files']},'all and only98 materialized files')
write(R/'all-Git-materialization-report.json',dict(status='PASS_ALL98_WHOLE_GIT_BLOBS_AND_ORIGINAL_PACKAGE_MODES',files=98,unique_blobs=91,inputs=inputs,normalizations=normalizations,original_paths_read=False))
process=M/'files/source/process.py';restore=M/'files/source/restore.py'
need(pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',blob='d4341ebeaea9423433f92b1ea19807445a843724'),'whole original9586 supervisor')
need(pin(read(restore))==dict(bytes=3867,sha256='20be25886a9f997548df45fa59ca61b9508ec8bbe355636c3c0c301fec45ccac',blob='f798db6ffb9348ba3b3d59b9e3fed40a34c58a0a'),'whole unchanged original restore')
spec=importlib.util.spec_from_file_location('original_Git_restore9586',process);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
stages=[];total=0;logical=0
for row in plan['files']:
 if not row['relative'].endswith('-package/packet.json'):continue
 package=(M/row['relative']).parent;label=package.name.removesuffix('-package');out=R/('restored-'+label);authority=R/('restore-'+label+'-authority');authority.mkdir()
 command=[sys.executable,'-I','-S','-B',str(restore),'--package',str(package),'--packet-sha256',row['sha256'],'--output',str(out)]
 write(authority/'request-intent.json',dict(argv=command,cwd=str(M),timeout_seconds=600,original_physical_inputs_forbidden=True))
 inspect.signature(P.execute).bind(command,authority,600,cwd=M,mirror_stderr=True)
 receipt=P.execute(command,authority,600,cwd=M,mirror_stderr=True)
 need(receipt==json.loads(read(authority/'runner.json')) and receipt['argv']==command and receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt.get('execution_error') and not receipt.get('error') and not receipt.get('cleanup_errors') and not receipt.get('timed_out') and not receipt.get('terminated_process_groups') and not receipt.get('running_descendants_after_cleanup'),'whole actual restore process clean exit0')
 for channel in ('stdout','stderr'):
  raw=read(authority/('runner.'+channel));need(len(raw)==receipt[channel+'_bytes'] and pin(raw)['sha256']==receipt[channel+'_sha256'],'whole actual restore streams')
 report_raw=read(R/(out.name+'-restore-report.json'));report=json.loads(report_raw)
 need(report['status']=='PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED_WITHOUT_ORIGINAL_PATH' and report['packet']=={k:row[k] for k in ('bytes','sha256','blob')} and report['audit']==dict(process_attempts=0,original_path_read_attempts=0) and report['original_qualification_reexecuted'] is False,'every complete original restore predicate')
 total+=report['files'];logical+=report['logical_bytes'];stages.append(dict(label=label,report_pin=pin(report_raw),report=report,actual_receipt=receipt,receipt_pin=pin(read(authority/'runner.json'))))
need(len(stages)==4 and total==1559 and logical==131131274,'all original four roots restored with complete census')
for path,w in inputs.items():need(identity(Path(path))==w['identity'] and pin(read(Path(path)))==w['pin'],'every original Git material input unchanged')
result=dict(status='PASS_ALL1559_ORIGINAL_HALF47_239_FILES_RESTORED_FROM_ONLY_FULL_GIT_BLOBS',files=total,logical_bytes=logical,repository_paths=98,unique_blobs=91,stages=stages,all_original_modes_preserved=True,original_paths_read=False,new_native_executed=False,new_Torch_executed=False,original_qualification_reexecuted=False,source_map=pin(mr),materialization_report=pin(read(R/'all-Git-materialization-report.json')))
write(R/'report.json',result);print(json.dumps({k:v for k,v in result.items() if k!='stages'}),flush=True)
