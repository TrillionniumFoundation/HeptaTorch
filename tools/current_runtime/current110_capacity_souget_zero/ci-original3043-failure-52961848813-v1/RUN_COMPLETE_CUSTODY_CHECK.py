"""Run the complete retained zero-failure reader with its original finite bounds."""
from pathlib import Path
import argparse,hashlib,json,os,resource,signal,stat,subprocess,sys,time

CONTROL_PINS={
 'CHECK_COMPLETE_ZERO_FAILURE_CUSTODY.py':(22083,'37ad9f0bc75667000e469990650d533465b82190e5d9f550f4a4ee9802bfa441'),
 'AUDIT_COMPLETE_ZERO_RECOVERY.py':(15070,'e234ca90db4b3d1943b6e2ae136b04f90cedbf3f59b15f508f6fcbea5814b582'),
 'VERIFY_COMPLETE_ZERO_OWNER_ORIGINALS.py':(14216,'87ecfa5dd56e8d11eb66d9fcd4f058c1828227346037e3e11944a09041c9a320'),
 'original-owner-observer.py':(14175,'663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'),
 'COMPLETE_OWNER_DECODER_DERIVATION.json':(21865,'9de3a5d143c6cb8f966733dcba8109c8e3fae053653544f2604a324020b679ab'),
 'COMPLETE_GIT_DELIVERY.json':(270486,'da890a08875de1acc3d777ab142ece1d76f45e80ed5d54360e93ad72889d499b'),
}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode),'ordinary fixed input')
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def put(path,raw):
 with path.open('xb')as stream:
  stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(path.read_bytes()==raw,'whole captured output')
def limits():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--custody',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);p.add_argument('--head',required=True);p.add_argument('--run-id',type=int,required=True);p.add_argument('--attempt',type=int,required=True);a=p.parse_args()
 need(len(a.head)==40 and all(c in '0123456789abcdef'for c in a.head)and a.run_id>0 and a.attempt>0,'complete actual CI identity')
 root=a.custody.resolve();a.output.mkdir(parents=True,exist_ok=False);begin=time.monotonic()
 versions={};checked=[];record=dict(schema='heptatorch.zero-failure.actual-complete-reader-supervision.v1',head=a.head,run_id=a.run_id,attempt=a.attempt,child_started=False,native_executed=False,original3043_pass=False,child_limits=dict(cpu_seconds=90,address_space_bytes=1<<30,wall_alarm_seconds=120),outer_capture_seconds=130)
 try:
  for name,(n,h)in CONTROL_PINS.items():
   path=root/name;before=version(path);raw=path.read_bytes();need(version(path)==before and pin(raw)==dict(bytes=n,sha256=h),'whole original control '+name);versions[name]=before
  ledger=json.loads((root/'COMPLETE_GIT_DELIVERY.json').read_bytes());need(ledger['file_count']==len(ledger['files'])==341 and ledger['total_bytes']==216267958,'complete original341 transport inventory')
  for row in ledger['files']:
   name=row['name'];relative=Path(name);need(not relative.is_absolute()and '..'not in relative.parts and str(relative)==name,'fixed relative transport path')
   path=root/relative;before=version(path);raw=path.read_bytes();need(version(path)==before and pin(raw)=={k:row[k]for k in('bytes','sha256')},'all whole original transport bytes')
   need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha'],'all original transport Git identities')
   versions[name]=before;checked.append(dict(name=name,**pin(raw),git_blob_sha=row['git_blob_sha']))
  put(a.output/'COMPLETE_INPUTS.json',enc(dict(controls={n:dict(bytes=v[0],sha256=v[1])for n,v in CONTROL_PINS.items()},all_transport=checked,initial_physical_versions=versions)))
  argv=[sys.executable,'-I','-S','-B',str(root/'CHECK_COMPLETE_ZERO_FAILURE_CUSTODY.py'),'--custody',str(root),'--report',str(a.output/'READER_REPORT.json')]
  before_usage=resource.getrusage(resource.RUSAGE_CHILDREN);started=time.monotonic()
  child=subprocess.Popen(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
  record.update(child_started=True,argv=argv,pid=child.pid);timed_out=False
  try:stdout,stderr=child.communicate(timeout=130)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate()
  elapsed=time.monotonic()-started;usage=resource.getrusage(resource.RUSAGE_CHILDREN)
  put(a.output/'stdout.log',stdout);put(a.output/'stderr.log',stderr)
  final_versions={name:version(root/name)for name in versions};unchanged=final_versions==versions
  put(a.output/'FINAL_INPUT_VERSIONS.json',enc(final_versions))
  record.update(exit_code=child.returncode,timed_out=timed_out,child_reaped=child.poll()is not None,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr),child_elapsed_seconds=elapsed,child_user_seconds=usage.ru_utime-before_usage.ru_utime,child_system_seconds=usage.ru_stime-before_usage.ru_stime,child_maxrss_KiB=usage.ru_maxrss,complete_input_versions_unchanged=unchanged)
  need(child.returncode==0 and not timed_out and not stderr and unchanged,'complete bounded reader terminal')
  report_raw=(a.output/'READER_REPORT.json').read_bytes();result=json.loads(report_raw)
  need(result['status']=='PASS_COMPLETE_RETAINED_FAILURE_BYTES_EVENTS_AND_CENSUSES'and result['actual_original3043_pass']is False and result['native_executed']is False,'original failure scope preserved')
  need(json.loads(stdout)==result,'whole stdout and complete reader report equality')
  need(result['complete_original_frame_events']==1515145 and result['complete_original_owner_censuses']==10130 and result['complete_original_index_records']==8974 and result['complete_unindexed_census_content_relations']==1156,'complete original semantic populations')
  record.update(status='PASS_COMPLETE_RETAINED_FAILURE_READER',complete_reader_report=pin(report_raw))
 except BaseException as error:
  record.update(status='FAIL_COMPLETE_RETAINED_FAILURE_READER',error_type=type(error).__name__,error=str(error))
 finally:
  record['total_supervision_seconds']=time.monotonic()-begin;put(a.output/'PROCESS.json',enc(record));print(json.dumps(record,sort_keys=True))
 if record['status']!='PASS_COMPLETE_RETAINED_FAILURE_READER':raise SystemExit(1)
if __name__=='__main__':main()
