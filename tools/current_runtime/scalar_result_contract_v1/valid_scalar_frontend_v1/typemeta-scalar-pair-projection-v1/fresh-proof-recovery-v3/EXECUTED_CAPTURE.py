#!/usr/bin/env python3
"""One new observation of unchanged pair model; all output goes directly to durable storage."""
import argparse,contextlib,gzip,hashlib,io,json,os,runpy,stat,sys,time,traceback,zipfile
from pathlib import Path
PYTHON=Path('/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3')
MODEL={'bytes':34602,'sha256':'e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6'}
LAUNCHER={'bytes':2335,'sha256':'3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59'}
EXE={'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'}
BUNDLE={'bytes':430398,'sha256':'42f5b8359c39e0261f0afc4a4616bf90ad82b61b5b2a910221289326f5e61f7d'}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 need(p.is_file()and not p.is_symlink(),'ordinary complete input');a=fields(p.stat());b=p.read_bytes();need(a==fields(p.stat())and len(b)==a[6],'stable complete input');return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'complete create-only output');return pin(b)
def streamed(p):
 a=fields(p.stat());h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(a[6]).encode()+b'\0');n=0
 with p.open('rb')as f:
  while True:
   b=f.read(262144)
   if not b:break
   h.update(b);g.update(b);n+=len(b)
 need(n==a[6]and fields(p.stat())==a,'complete stable EOF')
 return dict(bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),nine_fields=a,whole_EOF=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--durable',type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled capture')
 W=a.work.resolve();D=a.durable.resolve();need(not W.exists()and not D.exists(),'fresh independent observation')
 need(str(W).startswith('/tmp/')and str(D).startswith('/workspace/'),'separate temporary source and durable evidence')
 free={}
 for root,minimum in[(W.parent,67108864),(D.parent,75497472)]:
  fs=os.statvfs(root);free[str(root)]=fs.f_bavail*fs.f_frsize;need(free[str(root)]>=minimum,'original reserve plus bounded capture disk')
 need(not Path('/tmp/heptatorch-typemeta-scalar-pair-model-v1').exists(),'old temporary tree actually absent')
 matches=[]
 for p in Path('/proc').iterdir():
  if not p.name.isdigit():continue
  try:cmd=(p/'cmdline').read_bytes()
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
  if b'CHECK_COMPLETE_SOURCE_MODEL_V2.py'in cmd:matches.append(int(p.name))
 need(not matches,'no visible old pair model process')
 raw=read(a.bundle);need(pin(raw)==BUNDLE,'complete frozen source bundle');bundle=json.loads(raw);need(len(bundle['files'])==16,'all16 fixed files')
 W.mkdir();D.mkdir();write(D/'EXECUTED_CAPTURE.py',read(Path(__file__)));write(D/'SOURCE_BUNDLE.json',raw);sources={}
 for r in bundle['files']:
  need(Path(r['name']).name==r['name'],'flat exact source path');b=r['whole_utf8'].encode()
  need(pin(b)=={k:r[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha'],'whole original body')
  write(W/r['name'],b);sources[r['name']]=streamed(W/r['name'])
 need(pin(read(W/'CHECK_COMPLETE_SOURCE_MODEL_V2.py'))==MODEL and pin(read(W/'RUN_ISOLATED_DIAGNOSTIC.py'))==LAUNCHER and pin(read(PYTHON.resolve()))==EXE,'exact executed controls and Python')
 request=dict(argv=[str(PYTHON),'-I','-S','-B',str(W/'CHECK_COMPLETE_SOURCE_MODEL_V2.py'),'--root',str(W),'--output',str(D/'actual-model')],cwd=str(W),capture=str(D/'actual-process'),environment={'PATH':'/usr/bin:/bin','LC_ALL':'C'},cpu_seconds=90,address_space_bytes=268435456,outer_seconds=150)
 write(D/'REQUEST.json',enc(request));write(D/'PREFLIGHT.json',enc(dict(schema='heptatorch.pair-proof.fresh-preflight.v1',status='PASS',old_directory_absent=True,no_visible_old_model_process=True,source_bundle=BUNDLE,source_files=sources,request=pin(enc(request)),disk_free_bytes=free,new_observation=True,old_complete_proof_still_missing=True,original_limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=19),model_output_directly_durable=True,aggregate_resource_admission=False)))
 launch_out=io.StringIO();launch_err=io.StringIO();start=time.monotonic();code=None;error=None;oldargv=sys.argv[:]
 try:
  sys.argv=[str(W/'RUN_ISOLATED_DIAGNOSTIC.py'),str(D/'REQUEST.json')]
  with contextlib.redirect_stdout(launch_out),contextlib.redirect_stderr(launch_err):
   try:runpy.run_path(str(W/'RUN_ISOLATED_DIAGNOSTIC.py'),run_name='__main__')
   except SystemExit as e:code=e.code if isinstance(e.code,int)else(0 if e.code is None else 1)
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:sys.argv=oldargv
 elapsed=time.monotonic()-start;write(D/'launcher.stdout',launch_out.getvalue().encode());write(D/'launcher.stderr',launch_err.getvalue().encode())
 terminal=None;proof=None;verification_error=None
 try:
  terminal=json.loads(read(D/'actual-process/TERMINAL.json'));report=json.loads(read(D/'actual-model/REPORT.json'))
  need(code==0 and error is None and terminal['exit_code']==0 and not terminal['timed_out'],'one original model completed')
  need(all(terminal[k]is True for k in('process_reaped','process_group_gone','stdout_EOF','stderr_EOF')),'actual child and pipe EOF cleanup')
  need(terminal['executable_before']==terminal['executable_after']==EXE and terminal['stderr']==pin(b''),'same Python and empty stderr')
  for name in('stdout','stderr'):need(pin(read(D/'actual-process'/(name+'.bin')))==terminal[name],'entire actual stream')
  need(json.loads(read(D/'actual-process/stdout.bin'))==report,'whole stdout equals final report')
  need(report['status']=='PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY'and report['actual_executed_controller']==MODEL,'complete unchanged source execution')
  for k,v in [('CPU_seconds',90),('alarm_seconds',120),('outer_seconds',150),('address_space_bytes',268435456),('nice',19)]:need(report[k]==v,'original budget '+k)
  pp=D/'actual-model/COMPLETE_PROOF.jsonl.gz';p=streamed(pp);need({k:p[k]for k in('bytes','sha256')}==report['complete_proof']['compressed'],'full compressed proof')
  h=hashlib.sha256();n=0;lines=0
  with gzip.open(pp,'rb')as f:
   for b in f:
    need(len(b)<=1048576 and b.endswith(b'\n'),'complete bounded JSON row');json.loads(b);h.update(b);n+=len(b);lines+=1;need(n<=268435456,'original256MiB decoded cap')
  need(dict(bytes=n,sha256=h.hexdigest())==report['complete_proof']['decoded']and lines==report['complete_proof']['complete_rows'],'all gzip rows CRC EOF identity')
  proof=dict(compressed={k:p[k]for k in('bytes','sha256')},decoded=dict(bytes=n,sha256=h.hexdigest()),complete_rows=lines,all_rows_parsed=True,gzip_EOF_and_CRC_verified=True)
  for name,before in sources.items():need(streamed(W/name)==before,'all complete source bytes and nine fields unchanged')
 except BaseException as e:verification_error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 result=dict(schema='heptatorch.pair-proof.new-observation.complete-capture.v1',status='PASS_COMPLETE_NEW_PAIR_MODEL_AND_PROOF'if verification_error is None else'CAPTURED_FAILED_OR_INCOMPLETE_NEW_PAIR_OBSERVATION',original_launcher_exit=code,launcher_error=error,verification_error=verification_error,launcher_elapsed_seconds=elapsed,terminal=terminal,complete_proof=proof,executed_model=MODEL,new_observation=True,prior_incomplete_observation_unchanged=True,aggregate_resource_admission=False,native_executed=False,runtime_qualified=False)
 write(D/'NEW_OBSERVATION_REPORT.json',enc(result))
 entries=[]
 for prefix,root in [('source',W),('observation',D)]:
  for p in sorted(root.rglob('*')):
   need(not p.is_symlink(),'no capture symlink')
   if p.is_file():entries.append((prefix+'/'+p.relative_to(root).as_posix(),p,streamed(p)))
 need(sum(r['bytes']for name,p,r in entries)<=67108864,'bounded complete decoded capture')
 census=dict(schema='heptatorch.pair-proof.complete-capture-census.v1',files=[dict(path=name,**r)for name,p,r in entries],file_count=len(entries),bytes=sum(r['bytes']for name,p,r in entries))
 census_raw=enc(census);write(D/'ARCHIVE_MEMBER_CENSUS.json',census_raw);archive=D/'complete.zip'
 with archive.open('xb')as fd:
  with zipfile.ZipFile(fd,'w',compression=zipfile.ZIP_STORED,allowZip64=False)as z:
   for name,p,r in entries:z.write(p,name)
   z.writestr('ARCHIVE_MEMBER_CENSUS.json',census_raw)
  fd.flush();os.fsync(fd.fileno())
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==len(entries)+1 and len({e.filename for e in infos})==len(infos),'whole unique member set')
  want={name:r for name,p,r in entries};want['ARCHIVE_MEMBER_CENSUS.json']=pin(census_raw)
  for e in infos:
   h=hashlib.sha256();n=0
   with z.open(e)as f:
    while True:
     b=f.read(262144)
     if not b:break
     h.update(b);n+=len(b)
   need(n==e.file_size==want[e.filename]['bytes']and h.hexdigest()==want[e.filename]['sha256'],'every ZIP member CRC SHA EOF')
 final=dict(schema='heptatorch.pair-proof.new-observation.archive-readback.v1',status=result['status'],archive=streamed(archive),members=len(entries)+1,decoded_member_bytes=census['bytes']+len(census_raw),whole_member_CRC_SHA_EOF=True,report=pin(read(D/'NEW_OBSERVATION_REPORT.json')),new_actual_model_elapsed=None if terminal is None else terminal['elapsed_seconds'],complete_proof=proof,old_observation_promoted=False)
 write(D/'ARCHIVE_READBACK.json',enc(final));print(json.dumps(final,sort_keys=True),flush=True)
 return 0 if verification_error is None else 1
if __name__=='__main__':raise SystemExit(main())
