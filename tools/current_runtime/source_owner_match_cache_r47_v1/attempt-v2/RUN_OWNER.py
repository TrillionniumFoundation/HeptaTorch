"""Run the complete original Owner with a disclosed, bounded exact parser cache."""
import collections,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
ROOT=Path('/home/qian-qi/HeptaTorch-work/r47-owner-match-cache-39d4e389-v2')
BASE=Path('/home/qian-qi/HeptaTorch-work/r47-source-transport-39d4e389-v4-r2/proposal/full-semantic-core')
FIXED=Path('/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/query8106-source-controls-v2/semantic_core')
ROOT.mkdir(exist_ok=False)
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
watched={}
def read(path,expected=None):
 raw=path.read_bytes();p=pin(raw)
 if expected is not None:assert p=={k:expected[k]for k in ('bytes','sha256')}
 watched[str(path)]=p
 return raw
preparation=time.monotonic()
fixed_index=json.loads(read(FIXED.parent/'FULL_SEMANTIC_INPUTS.json',{'bytes':5535,'sha256':'e91f9f045204dafe70792b91396183de8844971ad25f291a38723659c25766f0'}))
files={name:read(FIXED/name,fixed_index['files'][name])for name in ['OWNER_MODEL.py','SOURCE_MODEL.original.py','ACTUAL_CASE991_SNAPSHOT.json','ACTUAL_CASE991_WIRE.json','ACTUAL_NAMED_CASES.json']}
relation_raw=read(BASE/'OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib',{'bytes':7653697,'sha256':'8d7f5b4d60431d865c3ff108c3c9c93677b3a789493a39dcac8bfd9ea2cb0235'})
relation=json.loads(zlib.decompress(relation_raw));baseline=relation['baseline']['whole_utf8'].encode();assert pin(baseline)=={k:relation['baseline'][k]for k in ('bytes','sha256')}
spec=read(BASE/'OWNER_CURRENT_COMPOSED_SPEC.json',{'bytes':530687,'sha256':'389971a1883642bf88fa7d3eaefdfbd7fa2aeb39a9d72a4d295d48069fa96e3f'})
assert pin(spec)=={k:relation['current_spec'][k]for k in ('bytes','sha256')}
del relation,relation_raw
module=types.ModuleType('_original_owner_self_profile');module.__file__=str(FIXED/'OWNER_MODEL.py')
exec(compile(files['OWNER_MODEL.py'],module.__file__,'exec'),module.__dict__)
from MATCH_CACHE import ExactOwnerFullmatch
from VERIFY_CACHE import verify as verify_cache
controls=Path(__file__).parent
derived=read(controls/'DERIVED_VM.py',{'bytes':16524,'sha256':'c675c6eadf05691a9a239973d4138e86b8462f22243ea962c810ca12e53150aa'})
for name in ['MATCH_CACHE.py','VERIFY_CACHE.py','RUN_OWNER.py']:
 raw=read(controls/name);(ROOT/name).write_bytes(raw)
cache_controls=verify_cache(derived);(ROOT/'CACHE_CONTROLS.json').write_bytes(enc(cache_controls))
class Deadline(Exception):pass
def alarm(signum,frame):raise Deadline('independent Owner wall deadline 180 seconds')
report={'schema':'r47.original-owner-exact-match-cache.v2','status':'STARTED','baseline':pin(baseline),'spec':pin(spec),'original_owner':pin(files['OWNER_MODEL.py']),'original_vm':pin(files['SOURCE_MODEL.original.py']),'preparation_seconds':time.monotonic()-preparation,'observed_rlimit_as':list(resource.getrlimit(resource.RLIMIT_AS)),'owner_wall_deadline_seconds':180,'sampling_enabled':False,'full_SOURCE_admission':None,'cgroup_qualification':None,'original_callable_source_changed':False,'native_executed':False}
cache=ExactOwnerFullmatch(derived)
signal.signal(signal.SIGALRM,alarm);wall=time.monotonic();cpu=time.process_time();signal.setitimer(signal.ITIMER_REAL,180)
try:
 with cache:
  result=module.verify(baseline,spec,files['SOURCE_MODEL.original.py'],files['ACTUAL_CASE991_SNAPSHOT.json'],files['ACTUAL_CASE991_WIRE.json'],files['ACTUAL_NAMED_CASES.json'])
 report['status']='PASS_COMPLETE_ORIGINAL_OWNER_WITH_EXACT_MATCH_CACHE_ONLY';report['original_result_status']=result['status']
except BaseException as error:
 result=None;report['status']='INCOMPLETE_OWNER_MATCH_CACHE_DIAGNOSTIC';report['error']={'type':type(error).__name__,'message':str(error),'traceback':traceback.format_exc()}
finally:
 signal.setitimer(signal.ITIMER_REAL,0);report.update(owner_wall_seconds=time.monotonic()-wall,owner_cpu_seconds=time.process_time()-cpu,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cache=cache.info())
if result is not None:
 encoded=enc(result)
 reference_packed=read(Path('/home/qian-qi/HeptaTorch-work/r47-owner-call-profile-39d4e389-v1/RESULT.json.zlib'),{'bytes':431419,'sha256':'b9673ea396d0849e2a8555e844f11ecdea472c12953358b0e4423ccc1e0eb461'})
 reference=zlib.decompress(reference_packed);assert pin(reference)=={'bytes':2956006,'sha256':'1bae00715b3ae2b220e4d008f99696d649a3fb670395a84369251b00276657de'};assert encoded==reference
 packed=zlib.compress(encoded,1);assert zlib.decompress(packed)==encoded;(ROOT/'RESULT.json.zlib').write_bytes(packed)
 report['complete_result']={'decoded':pin(encoded),'compressed':pin(packed)};report['entire_result_byte_equal_to_original_standalone']=True
report['all_inputs_unchanged']=all(pin(Path(p).read_bytes())==value for p,value in watched.items());assert report['all_inputs_unchanged'];report['inputs']=watched
(ROOT/'REPORT.json').write_bytes(enc(report))
print(json.dumps({k:report[k]for k in ['status','owner_wall_seconds','owner_cpu_seconds','peak_rss_kib','cache']},sort_keys=True),flush=True)
raise SystemExit(0 if report['status']=='PASS_COMPLETE_ORIGINAL_OWNER_WITH_EXACT_MATCH_CACHE_ONLY'else 1)
