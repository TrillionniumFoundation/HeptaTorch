"""Pure original112 binding; no native or H execution."""
import ast,copy,hashlib,json,types
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def unique(pairs):
 out={}
 for k,v in pairs:
  need(k not in out,'no duplicate object field');out[k]=v
 return out

def parse(raw):return json.loads(raw,object_pairs_hook=unique)

def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def ident(row):return{k:row[k]for k in('bytes','sha256')}

def whole_edits(before,changes):
 value=before;steps=[]
 for label,a,b in changes:
  a=a.encode()if type(a)is str else a;b=b.encode()if type(b)is str else b
  need(a!=b and value.count(a)==1,'unique complete edit: '+label);at=value.index(a)
  after=value[:at]+b+value[at+len(a):]
  steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(value),after=pin(after)));value=after
 inv=dict(schema='r54.copy112-autograd.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)
 verify_whole(inv);return value,inv

def verify_whole(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 need(pin(before)==ident(inv['before'])and pin(after)==ident(inv['after']),'both whole source endpoints')
 v=before
 for s in inv['steps']:
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode()
  need(pin(v)==s['before']and v[at:at+len(a)]==a,'forward whole source range');v=v[:at]+b+v[at+len(a):];need(pin(v)==s['after'],'forward whole intermediate')
 need(v==after,'whole forward result')
 for s in reversed(inv['steps']):
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode()
  need(pin(v)==s['after']and v[at:at+len(b)]==b,'reverse whole source range');v=v[:at]+a+v[at+len(b):];need(pin(v)==s['before'],'reverse whole intermediate')
 need(v==before,'entire original restored');return before,after

def object_inverse(before,after):
 a=parse(before);b=parse(after);changes=[]
 def walk(x,y,path):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],path+[k])
  elif type(x)!=type(y)or x!=y:changes.append(dict(path=path,before=x,after=y))
 walk(a,b,[])
 def apply(start,reverse):
  value=copy.deepcopy(start)
  for e in reversed(changes)if reverse else changes:
   old,new=(e['after'],e['before'])if reverse else(e['before'],e['after'])
   if not e['path']:need(value==old,'whole metadata root');value=copy.deepcopy(new);continue
   v=value
   for k in e['path'][:-1]:v=v[k]
   need(v[e['path'][-1]]==old,'whole metadata leaf');v[e['path'][-1]]=copy.deepcopy(new)
  return value
 need(enc(a)==before and enc(b)==after and enc(apply(a,False))==after and enc(apply(b,True))==before,'complete metadata forward and reverse bytes')
 return dict(schema='r54.copy112-autograd.complete-metadata-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)

INPUT_PINS = {'ADMISSION.py': {'bytes': 19478, 'sha256': 'fc25f27055fabe67e4d329f2c27fd99f687f6191159dddc3847ff375fa585a17'}, 'ORIGINAL_CONTROLLER.py': {'bytes': 12176, 'sha256': '5794d5bad47d7fd4bec16a89c33b663b452401166f7c554748d3eefe0f1be4b2'}, 'ORIGINAL_LAUNCH.json': {'bytes': 543750, 'sha256': '23dbc1d592cea19bd7ae43c7c4a3a51bdb2702c584f9e07be7b0f77e5ca81fd8'}, 'ORIGINAL_PATCH.json': {'bytes': 427867, 'sha256': 'aa9d8eb38543eed596dfadc931af74affba0a752e944dacc4c671bd0c5af32a3'}, 'ORIGINAL_PLAN.json': {'bytes': 58357, 'sha256': '432a394960e1523a9c09c3d53d7396eec71360fa3efc9ebeb2234f9af5d1c3d4'}, 'ORIGINAL_REQUEST.json': {'bytes': 503290, 'sha256': '87bddbaf86d871853defb0747c3ae3929202997f67adc443b2f40c93a2ea0d53'}, 'REQUIRED_TEN_FUNCTIONS.json': {'bytes': 103547, 'sha256': '45f891d288a03aa98d02d6a7d288b78ad0b014803499c1df272da34d2888a3be'}, 'CI_ADMISSION.py': {'bytes': 34546, 'sha256': '5a7c0e62e016078ff8c8bb8a1da72640ed75c2f87f811d3871ff0ab3ec36ffc3'}}
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
DEFAULT_OUTPUT=H+'/r54-complex-copy-logical-not-public-api-v1'

def api_function_bodies(raw):
 lines=raw.splitlines(keepends=True)
 return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}

def api_prepare_source(assets,source_lock,actual,read):
 need(type(actual)is dict and callable(read),'completed real CI source65/machine declarations required')
 oldq=parse(assets['ORIGINAL_REQUEST.json'])
 need(pin(enc(oldq['cases']))==pin(assets['ORIGINAL_PLAN.json'])and len(oldq['cases'])==112,'all112 original cases and order')
 need(parse(assets['ORIGINAL_PATCH.json'])['files']==oldq['patches']and len(oldq['patches'])==3,'all three original full interface patches')
 need(actual['source_index']==source_lock['source_index']and actual['source_report']==source_lock['source_report'],'same current CI source declaration')
 raw=read(actual['source_index']);need(pin(raw)==ident(actual['source_index']),'whole actual canonical source projection')
 index=parse(raw);lock=copy.deepcopy(source_lock)
 need({n:ident(r)for n,r in index['client14'].items()}=={n:ident(r)for n,r in oldq['base_clients'].items()}and len(index['client14'])==14,'all original14 interface preimages')
 required=parse(assets['REQUIRED_TEN_FUNCTIONS.json'])
 for name,value in required.items():need(pin(value['whole_utf8'].encode())==value['pin'],'whole original protected semantic function '+name)
 need(lock['required_functions']=={n:r['pin']for n,r in required.items()}and len(required)==10,'all three complex and seven copy bodies protected')
 lock.update(expected_clients=oldq['expected_clients'],original_cases=pin(assets['ORIGINAL_PLAN.json']),original_patches=pin(enc(oldq['patches'])))
 return index,oldq,lock

def api_render(assets,q,lock,actual):
 original=assets['ORIGINAL_CONTROLLER.py'];raw=enc(q);need(len(raw)<=1048576,'original complete request cap')
 pinline=next(l for l in original.splitlines(keepends=True)if l.startswith(b'REQUEST_PIN = '))
 rootline=next(l for l in original.splitlines(keepends=True)if l.startswith(b'ROOT = Path('))
 anchor=b'resource.setrlimit(resource.RLIMIT_CPU,(90,90)); resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))\n'
 definitions=assets['CI_ADMISSION.py']+b'\nAPI_SOURCE_LOCK=parse('+repr(json.dumps(lock,sort_keys=True,separators=(',',':'))).encode()+b')\nAPI_ACTUAL_LOCK='+(b'None'if actual is None else b'parse('+repr(json.dumps(actual,sort_keys=True,separators=(',',':'))).encode()+b')')+b'\n\n'
 parsed=b"RAW=sys.stdin.buffer.read(1048577); need(pin(RAW)==REQUEST_PIN,'complete frozen request'); Q=parse(RAW)\n"
 changes=[('exact request pin',pinline,b'REQUEST_PIN = '+repr(pin(raw)).encode()+b'\n'),('fresh output root',rootline,b'ROOT = Path('+repr(q['output']).encode()+b')\n'),('complete fixed admission definitions',anchor,definitions+anchor),('reject unbound before physical reads',parsed,parsed+b'ADMISSION=api_admit(read,Q,API_SOURCE_LOCK,API_ACTUAL_LOCK)\n'),('record complete admission',b'files={}\n',b"report['source65_machine_admission']=ADMISSION\nfiles={}\n")]
 changes.extend([('real CI source report field',
  b"need(build['native']==Q['native'] and build['source_index']==Q['source_index'] and build['error'] is None,'actual current native source binding')\n",
  b"need(build['native']==Q['native'] and build['source_binding']==API_SOURCE_LOCK['source_report'] and ADMISSION['source_index']==Q['source_index'] and build['error'] is None,'actual current native source binding')\n"),
  ('real CI65 success schema',
  b"need(build['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD','actual new65 build endpoint')\n",
  b"need(build['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD','actual new65 build endpoint')\n")])
 controller,inverse=whole_edits(original,changes)
 oldfn=api_function_bodies(original);newfn=api_function_bodies(controller)
 need(all(newfn[n]==b for n,b in oldfn.items()),'all original helpers, audit and pipe functions unchanged')
 start=original.index(b'started=time.monotonic(); results=[]; fatal=None\n');end=original.index(b'signal.alarm(0)\n',start)+len(b'signal.alarm(0)\n');worker=original[start:end]
 need(controller.count(worker)==1,'whole original112 worker, cleanup and traces unchanged')
 need(len(controller)+1<=131072,'one Linux exec argument retains original inline launch form')
 ast.parse(controller);compile(controller,'RUN_PUBLIC_API.py','exec',dont_inherit=True,optimize=0)
 return raw,controller,inverse,worker,oldfn

def derive(assets,source_lock,actual,read,output,executable='/usr/bin/python3'):
 need(type(assets)is dict and set(assets)==set(INPUT_PINS),'closed original112 plus exact CI adapter inputs')
 for name,b in assets.items():need(type(b)is bytes and pin(b)==INPUT_PINS[name],'whole frozen original input '+name)
 need(type(actual)is dict and callable(read),'no API request before completed genuine CI evidence')
 index,oldq,lock=api_prepare_source(assets,source_lock,actual,read)
 root=Path(output);package=Path(lock['package'])
 need(type(output)is str and root.is_absolute()and '..'not in root.parts and root!=package and package not in root.parents and root not in package.parents and output!=oldq['output'],'fresh CI result outside canonical input package')
 need(type(executable)is str and Path(executable).is_absolute()and '..'not in Path(executable).parts,'explicit CI Python executable')
 q=copy.deepcopy(oldq);q.update(output=output,source_index=lock['source_index'],base_clients=index['client14'],build_report=actual['cold_report'],native=actual['native'],ready=True,admission=copy.deepcopy(actual))
 scope=dict(__name__='_pure_current110_ci_api112_admission',__file__='CI_ADMISSION.py',need=need,pin=pin,parse=parse,enc=enc,Path=Path)
 exec(compile(assets['CI_ADMISSION.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 authority=scope['api_admit'](read,q,lock,actual)
 need(authority['units_decoded']==64 and authority['processes']==65 and authority['native_execution']is False,'whole actual admission before any API execution')
 raw,controller,inverse,worker,oldfn=api_render(assets,q,lock,actual)
 launch=dict(schema='heptatorch.current110.api112.ci-execution.v1',executable=executable,args=['-I','-S','-B','-c',controller.decode()],stdin=raw.decode(),cwd=str(Path(actual['cold']['controller']['path']).parents[2]),env={},resources=q['resources'],execution_origin='new-independent-CI-execution',historical_H_job_completion_claimed=False)
 need(q['resources']==oldq['resources']==dict(cpu_seconds=90,alarm_seconds=120,timeout_seconds=130,memory_max_bytes=536870912,nice=19),'all original API budgets')
 need(len([c for c in q['cases']if c['dtype']in('complex64','complex128')])==18,'all18 original complex cases')
 files={'RUN_PUBLIC_API.ready.py':controller,'REQUEST.ready.json':raw,'EXECUTION.ready.json':enc(launch),'CONTROLLER_WHOLE_INVERSE.json':enc(inverse),'REQUEST_WHOLE_INVERSE.json':enc(object_inverse(assets['ORIGINAL_REQUEST.json'],raw)),'EXECUTION_WHOLE_INVERSE.json':enc(object_inverse(assets['ORIGINAL_LAUNCH.json'],enc(launch))),'SOURCE_LOCK.json':enc(lock),'ORIGINAL112_WORKER.py.fragment':worker,'ADMISSION_PROOF.json':enc(authority)}
 fact=dict(schema='heptatorch.current110.api112.ci-preparation.v1',status='READY_AFTER_GENUINE_CI65_AND_FULL64_MACHINE',source_index=lock['source_index'],source_binding=lock['source_report'],source_counts=lock['counts'],original112_cases=lock['original_cases'],three_original_patches=lock['original_patches'],required_function_count=10,all_original_helpers={n:pin(b)for n,b in oldfn.items()},complete_original_worker=pin(worker),resources=q['resources'],output=output,ready=True,admission=authority,new_native=actual['native'],native_executed=False,API112_qualification=None,full_SOURCE_admission=None,original731_qualification=None,additional244_qualification=None,H_operations=0,historical_H_job_completion_claimed=False)
 files['PREPARATION.json']=enc(fact)
 return files,fact
