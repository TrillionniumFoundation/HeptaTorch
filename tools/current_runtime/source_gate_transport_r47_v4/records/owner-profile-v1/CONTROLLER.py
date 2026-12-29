"""Sample the unchanged original Owner callable; never grant full SOURCE admission."""
import collections,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
ROOT=Path('/home/qian-qi/HeptaTorch-work/r47-owner-call-profile-39d4e389-v1')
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
counts=collections.Counter();hia=collections.Counter();stacks=collections.Counter();sample_ns=0;samples=0
class Deadline(Exception):pass
def alarm(signum,frame):raise Deadline('diagnostic Owner wall deadline 180 seconds')
def sample(signum,frame):
 global sample_ns,samples
 start=time.process_time_ns();samples+=1
 key=frame.f_code.co_filename+':'+frame.f_code.co_name+':'+str(frame.f_lineno);counts[key]+=1
 names=[];depth=0
 while frame is not None and depth<128:
  if frame.f_code.co_name=='call':
   name=frame.f_locals.get('name')
   if isinstance(name,str)and(name.startswith('native_')or name.replace('_','').isalnum()):
    if not names or name!=names[-1]:names.append(name)
  frame=frame.f_back;depth+=1
 if names:
  hia[names[0]]+=1;stacks[' <- '.join(names[:12])]+=1
 sample_ns+=time.process_time_ns()-start
report={'schema':'r47.original-owner-self-sampling.v1','status':'STARTED','fixed_owner_module':pin(files['OWNER_MODEL.py']),'baseline':pin(baseline),'spec':pin(spec),'preparation_seconds':time.monotonic()-preparation,'sampling_interval_cpu_seconds':0.02,'sampling_scope':'this diagnostic process only','observed_rlimit_as':list(resource.getrlimit(resource.RLIMIT_AS)),'owner_wall_deadline_seconds':180,'full_SOURCE_admission':None,'cgroup_qualification':None,'native_executed':False}
(ROOT/'CONTROLLER.py').write_text(Path(__file__).read_text())
signal.signal(signal.SIGPROF,sample);signal.signal(signal.SIGALRM,alarm)
wall=time.monotonic();cpu=time.process_time()
signal.setitimer(signal.ITIMER_PROF,0.02,0.02);signal.setitimer(signal.ITIMER_REAL,180)
try:
 result=module.verify(baseline,spec,files['SOURCE_MODEL.original.py'],files['ACTUAL_CASE991_SNAPSHOT.json'],files['ACTUAL_CASE991_WIRE.json'],files['ACTUAL_NAMED_CASES.json'])
 report['status']='PASS_COMPLETE_ORIGINAL_OWNER_CALLABLE_ONLY'
 report['original_result_status']=result['status'];report['result_keys']=list(result)
except BaseException as error:
 report['status']='INCOMPLETE_ORIGINAL_OWNER_CALLABLE_DIAGNOSTIC'
 report['error']={'type':type(error).__name__,'text':str(error),'traceback':traceback.format_exc()}
 result=None
finally:
 signal.setitimer(signal.ITIMER_PROF,0);signal.setitimer(signal.ITIMER_REAL,0)
 report.update(owner_wall_seconds=time.monotonic()-wall,owner_cpu_seconds=time.process_time()-cpu,sample_count=samples,sampling_handler_cpu_seconds=sample_ns/1e9,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if result is not None:
 raw=enc(result);packed=zlib.compress(raw,1);assert zlib.decompress(packed)==raw
 (ROOT/'RESULT.json.zlib').write_bytes(packed);report['complete_owner_result']={'compressed':pin(packed),'decoded':pin(raw)}
report['top_python_locations']=[{'location':k,'samples':v}for k,v in counts.most_common(80)]
report['top_hia_leaf_functions']=[{'name':k,'samples':v}for k,v in hia.most_common(80)]
report['top_hia_stacks']=[{'stack':k,'samples':v}for k,v in stacks.most_common(80)]
report['all_inputs_unchanged']=all(pin(Path(p).read_bytes())==value for p,value in watched.items());assert report['all_inputs_unchanged'];report['inputs']=watched
(ROOT/'REPORT.json').write_bytes(enc(report))
print(json.dumps({k:report[k]for k in ['status','owner_wall_seconds','owner_cpu_seconds','sample_count','sampling_handler_cpu_seconds','peak_rss_kib','top_python_locations','top_hia_leaf_functions']},sort_keys=True),flush=True)
raise SystemExit(0 if report['status']=='PASS_COMPLETE_ORIGINAL_OWNER_CALLABLE_ONLY'else 1)
