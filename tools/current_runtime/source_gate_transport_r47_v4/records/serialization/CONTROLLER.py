"""Exact canonical serialization cost; no SOURCE qualification."""
import base64,gc,hashlib,io,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path('/home/qian-qi/HeptaTorch-work/r47-source-json-serialization-benchmark-39d4e389-v1')
EXPECTED={"bytes":46926677,"path":"/home/qian-qi/HeptaTorch-work/r47-f32-view-owned-graph-precision-v1/source-c6d8-proposal-v3/physical-gate-child/RESULT.json","sha256":"088dbc52103b6ade9b1364cad0335a6d7596fae79d5a16f226053d109b4626ca"}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def unique(rows):
 d={}
 for k,v in rows:
  assert k not in d
  d[k]=v
 return d
def phase(name,work,rows):
 wall=time.monotonic_ns();cpu=time.process_time_ns();value=work()
 rows.append({'name':name,'wall_ns':time.monotonic_ns()-wall,'cpu_ns':time.process_time_ns()-cpu,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
 return value
if len(sys.argv)>1:
 mode=sys.argv[1];resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));rows=[]
 raw=phase('read_complete_original',lambda:Path(EXPECTED['path']).read_bytes(),rows)
 assert pin(raw)=={k:EXPECTED[k]for k in ('bytes','sha256')}
 obj=phase('parse_all_original_fields',lambda:json.loads(raw,object_pairs_hook=unique),rows)
 def enc(value):
  if mode=='original':return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
  assert mode=='stringio'
  with io.StringIO()as stream:
   stream.writelines(json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(value))
   stream.write('\n')
   return stream.getvalue().encode()
 encoded=phase('encode_complete_original',lambda:enc(obj),rows)
 assert encoded==raw
 def roundtrip():
  value=enc(json.loads(encoded,object_pairs_hook=unique))
  assert value==encoded
  return len(value)
 phase('complete_original_canonical_roundtrip',roundtrip,rows)
 assert pin(Path(EXPECTED['path']).read_bytes())==pin(raw)
 result={'mode':mode,'status':'PASS_EXACT_ORIGINAL_CANONICAL_BYTES_AND_ROUNDTRIP','input':EXPECTED,'phases':rows,'output':pin(encoded),'observed_rlimit_as':list(resource.getrlimit(resource.RLIMIT_AS)),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'full_SOURCE_admission':None}
 (ROOT/(mode+'.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps(result,sort_keys=True),flush=True)
 raise SystemExit(0)
ROOT.mkdir(exist_ok=False)
(ROOT/'CONTROLLER.py').write_text(Path(__file__).read_text())
results=[]
for mode in ('original','stringio'):
 command=['/usr/bin/python3','-I','-S','-B',str(ROOT/'CONTROLLER.py'),mode]
 started=time.monotonic()
 with(ROOT/(mode+'.stdout')).open('xb')as out,(ROOT/(mode+'.stderr')).open('xb')as err:
  proc=subprocess.Popen(command,stdout=out,stderr=err,cwd=ROOT,env={'PATH':'','LC_ALL':'C'},start_new_session=True)
  timed_out=False
  try:proc.wait(timeout=60)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(proc.pid,signal.SIGKILL);proc.wait()
 results.append({'mode':mode,'command':command,'cwd':str(ROOT),'environment':{'PATH':'','LC_ALL':'C'},'pid':proc.pid,'exit_code':proc.returncode,'timed_out':timed_out,'wall_seconds':time.monotonic()-started,'stdout':pin((ROOT/(mode+'.stdout')).read_bytes()),'stderr':pin((ROOT/(mode+'.stderr')).read_bytes())})
assert all(r['exit_code']==0 and not r['timed_out']for r in results)
report={'schema':'r47.source-canonical-serialization-measurement.v1','status':'PASS_MEASURED_EXACT_CANONICAL_BYTES_ONLY','input':EXPECTED,'processes':results,'results':{mode:json.loads((ROOT/(mode+'.json')).read_text())for mode in ('original','stringio')},'full_SOURCE_admission':None,'original_model_callables_executed':False,'cgroup_qualification':None}
(ROOT/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,sort_keys=True),flush=True)
