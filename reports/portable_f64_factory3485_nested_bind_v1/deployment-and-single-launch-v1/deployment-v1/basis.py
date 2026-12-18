"""Create-only deployment of eight fixed source files; does not execute a binding."""
import hashlib,json,os,re,stat,sys,time,urllib.request
from pathlib import Path

ROOT=Path('/tmp/heptatorch-noalias3485-optimized-bind-consumer-c10d-v1')
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_optimized_bind_v1'
FILES={'optimized_bind.py','adapter.py','custody_read_once.py','retained_graphs.py','basis-binding.py','basis-custody.py','basis-source.py','inputs.json'}
FIELDS=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def record(path,expected):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644,'independent exact-mode source')
 before={n:getattr(before,n) for n in FIELDS}
 with path.open('rb') as f:
  need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==before,'opened fixed source identity');raw=f.read()
  need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==before,'unchanged opened fixed source')
 need({n:getattr(path.lstat(),n) for n in FIELDS}==before and pin(raw)==expected,'whole original fixed source bytes')
 return dict(path=str(path),**pin(raw),mode=0o644,physical_identity=before)
def save(path,raw):
 need(not path.exists() and not path.is_symlink(),'new deployment file')
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644);return record(path,pin(raw))
raw_request=sys.stdin.buffer.read();plan=json.loads(raw_request)
need(set(plan)=={'schema','ref','files','expected_optimization_lock_sha256'},'complete deployment plan')
need(plan['schema']=='heptatorch.noalias3485.optimized-bind-fixed-deployment.v1' and re.fullmatch('[0-9a-f]{40}',plan['ref']) is not None,'fixed full commit')
need(set(plan['files'])==FILES,'complete eight-file source package')
need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'exact isolated original source interpreter')
need(ROOT.parent.resolve(strict=True)==ROOT.parent and not ROOT.exists() and not ROOT.is_symlink(),'fresh independent deployment root')
os.umask(0o022);ROOT.mkdir(mode=0o755);PACKAGE.mkdir(parents=True,mode=0o755)
save(ROOT/'request-payload.json',raw_request)
save(ROOT/'executed.py',Path(sys.argv[0]).read_bytes()) if len(sys.argv)>0 and sys.argv[0]!='-c' else None
started=time.monotonic();rows={};requests=[]
try:
 for name in sorted(FILES):
  expected=plan['files'][name];need(set(expected)=={'bytes','sha256'} and type(expected['bytes']) is int and expected['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',expected['sha256']) is not None,'fixed complete source pin')
  url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+plan['ref']+'/tools/current_runtime/portable_f64_factory3485_optimized_bind_v1/'+name
  request=urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-fixed-source-deployment/1'})
  t=time.monotonic()
  with urllib.request.urlopen(request,timeout=30) as response:
   need(response.status==200 and response.geturl()==url,'fixed Git full file response');raw=response.read()
  need(pin(raw)==expected,'full immutable Git source bytes')
  rows[name]=save(PACKAGE/name,raw)
  requests.append(dict(path=name,url=url,http_status=200,elapsed_seconds=time.monotonic()-t,**pin(raw)))
 need(rows['inputs.json']['sha256']==plan['expected_optimization_lock_sha256'],'caller complete runtime source lock')
 need({p.name for p in PACKAGE.iterdir()}==FILES,'exact deployed source population')
 for name in FILES:
  need(record(PACKAGE/name,plan['files'][name])==rows[name],'whole deployment postread identity')
  if name.endswith('.py'):compile((PACKAGE/name).read_bytes(),str(PACKAGE/name),'exec',dont_inherit=True,optimize=0)
 report=dict(schema='heptatorch.noalias3485.optimized-bind-source-deployment.v1',status='PASS_EIGHT_FIXED_SOURCE_FILES_DEPLOYED_ONLY',
             repository=str(ROOT/'repository'),package=str(PACKAGE),commit=plan['ref'],inputs=rows,requests=requests,
             expected_optimization_lock_sha256=plan['expected_optimization_lock_sha256'],elapsed_seconds=time.monotonic()-started,
             full_binding_executed=False,pair_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 save(ROOT/'report.json',(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
 print(json.dumps(dict(status=report['status'],files=len(rows),package=str(PACKAGE),lock_sha256=plan['expected_optimization_lock_sha256']),sort_keys=True),flush=True)
except BaseException:
 import traceback
 failure=dict(status='FAIL_SOURCE_ONLY_DEPLOYMENT',complete_traceback=traceback.format_exc(),completed_requests=requests)
 save(ROOT/'failure.json',(json.dumps(failure,indent=2,sort_keys=True)+'\n').encode());raise
