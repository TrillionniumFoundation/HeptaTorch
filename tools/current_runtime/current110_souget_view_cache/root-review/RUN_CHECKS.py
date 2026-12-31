from pathlib import Path
import hashlib,json,os,resource,subprocess,time
ROOT=Path('/tmp/heptatorch-root-souget-view-formal-review-v1')
ROOT.mkdir(exist_ok=True)
repo='/dev/shm/heptatorch-souget-view-formal-v1/formal-combined/package'
stage='/dev/shm/heptatorch-souget-view-formal-v1/native-transport/build'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
commands=[('source-preflight',['python3','-I','-S','-B',repo+'/tests/current110_souget_view_cache/CHECK_FORMAL.py','--repo',repo,'--output',str(ROOT/'SOURCE_REPORT.json')]),('complete-native-reader',['python3','-I','-S','-B','/workspace/heptatorch-souget-view-formal-v1/VERIFY_FROZEN_COMBINED_BUILD.py','--repo',repo,'--stage-directory',stage,'--output',str(ROOT/'NATIVE_REPORT.json')])]
records=[]
for name,cmd in commands:
 out=ROOT/(name+'.stdout');err=ROOT/(name+'.stderr');start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with out.open('xb')as of,err.open('xb')as ef:
  p=subprocess.Popen(cmd,stdout=of,stderr=ef,cwd='/workspace',start_new_session=True)
  timeout=False
  try:rc=p.wait(timeout=120)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(p.pid,9);rc=p.wait()
 elapsed=time.monotonic()-start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 ob,eb=out.read_bytes(),err.read_bytes()
 row=dict(name=name,argv=cmd,pid=p.pid,exit_code=rc,timeout=timeout,elapsed_seconds=elapsed,child_user_seconds=after.ru_utime-before.ru_utime,child_system_seconds=after.ru_stime-before.ru_stime,stdout=pin(ob),stderr=pin(eb),stdout_EOF=True,stderr_EOF=True)
 records.append(row)
 (ROOT/(name+'.PROCESS.json')).write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
 print(json.dumps(row),flush=True)
 if rc!=0:raise SystemExit(rc if rc>0 else 1)
report=dict(schema='heptatorch.root-souget-view-formal-independent-checks.v1',status='PASS_BOTH_ORIGINAL_READERS',processes=records,new_native_execution=False,fresh65_qualification=None,original3043_qualification=None)
with (ROOT/'REPORT.json').open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
