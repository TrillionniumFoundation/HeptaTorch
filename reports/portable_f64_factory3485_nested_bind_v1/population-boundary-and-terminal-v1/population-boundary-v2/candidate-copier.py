"""Create-only deployment of 48 fixed source files; does not execute a binding."""
import hashlib,json,os,re,stat,sys,time,urllib.request
from pathlib import Path

ROOT=Path('/tmp/heptatorch-noalias3485-nested-bind-consumer-c10d-v1')
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_nested_bind_v1'
FILES={'adapter.py','basis-binding.py','basis-custody.py','basis-nested/compose3476.py','basis-nested/e891-common.py','basis-nested/e891-source.py','basis-nested/factory-common.py','basis-nested/factory-consumer-source.py','basis-nested/final-common.py','basis-nested/final-source.py','basis-nested/parent-common.py','basis-nested/parent-compose.py','basis-nested/parent-custody.py','basis-nested/parent-source-binding.py','basis-optimized/adapter.py','basis-optimized/basis-binding.py','basis-optimized/basis-custody.py','basis-optimized/basis-source.py','basis-optimized/custody_read_once.py','basis-optimized/inputs.json','basis-optimized/optimized_bind.py','basis-optimized/retained_graphs.py','basis-source.py','consumer-inverse.json','custody_read_once.py','inputs.json','integration.py','nested-loader-rules.json','nested_context.py','nested_derivation.py','optimized_bind.py','parent-pin/README.md','parent-pin/basis-original-custody.py','parent-pin/basis-original-derive.py','parent-pin/basis-parent-custody.py','parent-pin/controls.py','parent-pin/derive.py','parent-pin/inputs.json','parent-pin/prepare.py','parser/README.md','parser/basis/guard_relations.py','parser/basis/join3470.py','parser/cache.py','parser/controls.py','parser/derive.py','parser/inputs.json','parser/source.py','retained_graphs.py'}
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
 path.parent.mkdir(parents=True,exist_ok=True)
 need(path.parent.resolve(strict=True)==path.parent and path.is_relative_to(ROOT),'canonical new deployment path')
 need(not path.exists() and not path.is_symlink(),'new deployment file')
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644);return record(path,pin(raw))
raw_request=sys.stdin.buffer.read();plan=json.loads(raw_request)
need(set(plan)=={'schema','ref','files','expected_optimization_lock_sha256'},'complete deployment plan')
need(plan['schema']=='heptatorch.noalias3485.nested-bind-fixed-deployment.v1' and re.fullmatch('[0-9a-f]{40}',plan['ref']) is not None,'fixed full commit')
need(set(plan['files'])==FILES,'complete 48-file source package')
need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'exact isolated original source interpreter')
need(ROOT.parent.resolve(strict=True)==ROOT.parent and not ROOT.exists() and not ROOT.is_symlink(),'fresh independent deployment root')
os.umask(0o022);ROOT.mkdir(mode=0o755);PACKAGE.mkdir(parents=True,mode=0o755)
save(ROOT/'request-payload.json',raw_request)
save(ROOT/'executed.py',Path(sys.argv[0]).read_bytes()) if len(sys.argv)>0 and sys.argv[0]!='-c' else None
started=time.monotonic();rows={};requests=[]
try:
 for name in sorted(FILES):
  expected=plan['files'][name];need(set(expected)=={'bytes','sha256'} and type(expected['bytes']) is int and expected['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',expected['sha256']) is not None,'fixed complete source pin')
  url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+plan['ref']+'/tools/current_runtime/portable_f64_factory3485_nested_bind_v1/'+name
  request=urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-fixed-source-deployment/1'})
  t=time.monotonic()
  with urllib.request.urlopen(request,timeout=30) as response:
   need(response.status==200 and response.geturl()==url,'fixed Git full file response');raw=response.read()
  need(pin(raw)==expected,'full immutable Git source bytes')
  rows[name]=save(PACKAGE/name,raw)
  requests.append(dict(path=name,url=url,http_status=200,elapsed_seconds=time.monotonic()-t,**pin(raw)))
 need(rows['inputs.json']['sha256']==plan['expected_optimization_lock_sha256'],'caller complete runtime source lock')
 population=list(PACKAGE.rglob('*'));expected_dirs={str(p) for name in FILES for p in Path(name).parents if str(p)!='.'}
 need(all(not p.is_symlink() and (stat.S_ISREG(p.lstat().st_mode) or stat.S_ISDIR(p.lstat().st_mode)) for p in population) and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_file()}==FILES and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_dir()}==expected_dirs,'exact deployed source population')
 for name in FILES:
  need(record(PACKAGE/name,plan['files'][name])==rows[name],'whole deployment postread identity')
  if name.endswith('.py'):compile((PACKAGE/name).read_bytes(),str(PACKAGE/name),'exec',dont_inherit=True,optimize=0)
 report=dict(schema='heptatorch.noalias3485.nested-bind-source-deployment.v1',status='PASS_48_FIXED_SOURCE_FILES_DEPLOYED_ONLY',
             repository=str(ROOT/'repository'),package=str(PACKAGE),commit=plan['ref'],inputs=rows,requests=requests,
             expected_optimization_lock_sha256=plan['expected_optimization_lock_sha256'],elapsed_seconds=time.monotonic()-started,
             full_binding_executed=False,pair_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 save(ROOT/'report.json',(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
 print(json.dumps(dict(status=report['status'],files=len(rows),package=str(PACKAGE),lock_sha256=plan['expected_optimization_lock_sha256']),sort_keys=True),flush=True)
except BaseException:
 import traceback
 failure=dict(status='FAIL_SOURCE_ONLY_DEPLOYMENT',complete_traceback=traceback.format_exc(),completed_requests=requests)
 save(ROOT/'failure.json',(json.dumps(failure,indent=2,sort_keys=True)+'\n').encode());raise
