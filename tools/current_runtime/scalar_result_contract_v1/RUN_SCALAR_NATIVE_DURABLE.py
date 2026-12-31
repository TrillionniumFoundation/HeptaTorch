#!/usr/bin/env python3
"""Observe, independently replay, then atomically persist every actual output."""
import hashlib,json,os,signal,stat,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path('/tmp/scalar-result-fixed-reference-location-v1')
PERSIST=Path('/workspace/heptatorch-scalar-result-contract-v1')
OBS=Path('/tmp/heptatorch-scalar-result-owner-observation-v2')
REPLAY=Path('/tmp/heptatorch-scalar-result-owner-replay-v3')
STAGE=Path('/tmp/heptatorch-scalar-result-owner-stage-v2')
ARCHIVE=PERSIST/'OWNER_NATIVE_V2_COMPLETE.zip'
MAX_ARCHIVE=6*1024**2
MAX_DECODED=128*1024**2
RESERVE=2*1024**2
START=time.monotonic()
DEADLINE=START+1800
CONTROLS={'OBSERVE_SCALAR_HIA_OWNER.py':(12482,'544a1f85803ece01dc940fd8074b93c36557dfc99643e579119f9a35cda67d2b'),'VERIFY_SCALAR_REFERENCE_OWNER.py':(14100,'fa84e380ed4fc2df1d8a9c0daaf8b06c9868b4f51235332a51d34ab98290c433')}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def run(name,argv):
 timeout=min(1500,DEADLINE-time.monotonic());need(timeout>0,'remaining original1800 outer limit');start=time.monotonic();timed_out=False
 with (STAGE/(name+'.stdout')).open('xb') as out,(STAGE/(name+'.stderr')).open('xb') as err:
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,env={'PATH':''},cwd=ROOT,start_new_session=True)
  try:code=child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait(timeout=10)
 row={'name':name,'argv':argv,'pid':child.pid,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-start,'stdout':pin((STAGE/(name+'.stdout')).read_bytes()),'stderr':pin((STAGE/(name+'.stderr')).read_bytes()),'process_reaped':True,'stdout_EOF':True,'stderr_EOF':True,'timeout_seconds':timeout};dump(STAGE/(name+'.process.json'),row);return row
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated durable controller')
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 need(not ARCHIVE.exists() and not OBS.exists() and not REPLAY.exists() and not STAGE.exists(),'fresh actual observation and durable archive')
 v=os.statvfs(PERSIST);need(v.f_bavail*v.f_frsize>=MAX_ARCHIVE+RESERVE,'bounded durable archive space before execution');STAGE.mkdir()
 for name,(n,h) in CONTROLS.items():need(pin((ROOT/name).read_bytes())=={'bytes':n,'sha256':h},'entire exact observer/checker input')
 command=[sys.executable,'-I','-S','-B',str(ROOT/'OBSERVE_SCALAR_HIA_OWNER.py'),'--owner-root','/workspace/heptatorch-current110-scalartype-v1/r53-assets/repository/tests/f64_rankn_fill_cross40_v4','--capture-basis','/workspace/heptatorch-current110-scalartype-v1/r53-assets/observer-r53-v1/observe.py','--cases',str(ROOT/'reference-complete/attempt-v3/EXPLICIT_CPP_CASES.json'),'--binary',str(ROOT/'restored-image/heptatorch'),'--output',str(OBS)]
 native=run('native-observer',command);replay=None
 if native['exit_code']==0:
  command=[sys.executable,'-I','-S','-B',str(ROOT/'VERIFY_SCALAR_REFERENCE_OWNER.py'),'--native-root',str(OBS),'--reference-root',str(ROOT/'reference-complete/attempt-v3'),'--upstream-root',str(PERSIST/'upstream/target'),'--output',str(REPLAY)]
  replay=run('independent-replay',command)
 report={'schema':'heptatorch.scalar-result.new-native-durable-observation-stage.v1','status':'PASS_NEW_NATIVE_DIAGNOSTIC_AND_INDEPENDENT_REPLAY' if native['exit_code']==0 and replay and replay['exit_code']==0 else 'FAIL_NEW_NATIVE_DIAGNOSTIC_OR_REPLAY','native_process':native,'replay_process':replay,'source_cold_delivery_git':'ce2998d0ced76a56a5ff038ba5dfda8e71dcacfc','original_complete_reference_delivery_git':'76ec4499594d8d0c603286c6638158b3b8131d75','previous_reset_gap_git':'39345c66fc580432a95881e230128b64ff02a865','new_native_execution_after_reset':True,'reference_Torch_reexecuted':False,'original_child_seconds':1500,'outer_seconds':1800,'nice':os.getpriority(os.PRIO_PROCESS,0),'aggregate4GiB_formal_gate_claimed':False,'runtime_qualified':False,'elapsed_seconds_before_pack':time.monotonic()-START};dump(STAGE/'REPORT.json',report)
 files={}
 for role,root in (('native-observation',OBS),('independent-replay',REPLAY),('stage',STAGE)):
  if root.exists():
   for p in sorted(root.rglob('*')):
    if p.is_file():files[role+'/'+p.relative_to(root).as_posix()]=p
 for name in CONTROLS:files['controls/'+name]=ROOT/name
 owner=Path('/workspace/heptatorch-current110-scalartype-v1/r53-assets/repository/tests/f64_rankn_fill_cross40_v4')
 for p in sorted(owner.rglob('*')):
  if p.is_file():files['inputs/original-owner25/'+p.relative_to(owner).as_posix()]=p
 files['inputs/observe.py']=Path('/workspace/heptatorch-current110-scalartype-v1/r53-assets/observer-r53-v1/observe.py')
 rows=[];total=0;partial=ARCHIVE.with_suffix('.zip.partial');need(not partial.exists(),'new bounded durable partial')
 with zipfile.ZipFile(partial,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,path in sorted(files.items()):
   s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary whole original output/input');total+=s.st_size;need(total<=MAX_DECODED,'full128MiB archive source bound');raw=path.read_bytes();need(len(raw)==s.st_size and version(s)==version(path.lstat()),'whole unchanged actual archive member')
   info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compresslevel=6);rows.append({'path':name,'source_path':str(path),'physical_source_version':version(s),**pin(raw)});need(partial.stat().st_size<=MAX_ARCHIVE,'bounded6MiB durable archive')
 with zipfile.ZipFile(partial) as z:
  need(len(z.infolist())==len(rows),'all and only complete members')
  for row in rows:need(pin(z.read(row['path']))=={k:row[k] for k in ('bytes','sha256')},'every durable member full CRC and SHA256')
 with partial.open('rb') as stream:os.fsync(stream.fileno())
 os.replace(partial,ARCHIVE)
 census={'schema':'heptatorch.scalar-result.complete-durable-new-native-archive.v1','archive':pin(ARCHIVE.read_bytes()),'member_count':len(rows),'decoded_bytes':total,'members':rows,'all_members_CRC_SHA256_readback_equal':True,'stage_status':report['status'],'new_actual_native_identity_preserved':True,'original_Torch_not_reexecuted':True,'runtime_qualified':False};dump(PERSIST/'OWNER_NATIVE_V2_COMPLETE_CENSUS.json',census);print(json.dumps({'stage_status':report['status'],'archive':census['archive'],'members':len(rows),'decoded_bytes':total,'elapsed_seconds':time.monotonic()-START,'durable_archive':str(ARCHIVE)}),flush=True)
 return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
