"""One explicit source-owned binding under the entire unchanged original supervisor."""
import hashlib,json,os,resource,stat,sys,time,traceback,types
from pathlib import Path

OUT=Path('/tmp/heptatorch-noalias3485-nested-single-bind-A-c10d-v1')
PACKAGE=Path('/tmp/heptatorch-noalias3485-nested-bind-consumer-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_nested_bind_v1')
REPO=Path('/tmp/heptatorch-noalias-original35-integration-c10d-v2/repository')
RUNNER=REPO/'tools/current_runtime/f64_factory3485_noalias_profile_v1/basis/source_runner.py'
RUNNER_PIN=dict(bytes=9416,sha256='4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e')
PYTHON=Path('/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12')
PYTHON_PIN=dict(bytes=13363368,sha256='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796')
DEPLOYMENT=PACKAGE.parents[3]/'report.json'
FIELDS=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
def need(ok,message):
 if not ok:raise AssertionError('explicit full-bind execution: '+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def record(path,expected=None,mode=None):
 need(path.is_absolute() and path.resolve(strict=True)==path,'canonical complete original input')
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'independent regular original')
 before={n:getattr(s,n) for n in FIELDS}
 if mode is not None:need(stat.S_IMODE(s.st_mode)==mode,'original exact mode')
 h=hashlib.sha256();size=0
 with path.open('rb') as f:
  need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==before,'opened original identity')
  while True:
   raw=f.read(1<<20)
   if not raw:break
   h.update(raw);size+=len(raw)
  need({n:getattr(os.fstat(f.fileno()),n) for n in FIELDS}==before,'opened original unchanged')
 need({n:getattr(path.lstat(),n) for n in FIELDS}==before and size==s.st_size,'complete stable original read')
 p=dict(bytes=size,sha256=h.hexdigest())
 if expected is not None:need(p==expected,'whole pinned original bytes')
 return dict(path=str(path),**p,mode=stat.S_IMODE(s.st_mode),physical_identity=before)
def save(path,value):
 raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644);return record(path,pin(raw),0o644)
def observation():
 names=('meminfo','loadavg','stat','self/status','self/cgroup','pressure/cpu','pressure/memory')
 result={}
 for name in names:
  p=Path('/proc')/name
  try:result[name]=p.read_text()
  except OSError as exc:result[name]=dict(error_type=type(exc).__name__,message=str(exc))
 return dict(monotonic=time.monotonic(),wall_time_ns=time.time_ns(),affinity=sorted(os.sched_getaffinity(0)),proc=result)

def execute(plan):
 need(set(plan)=={'schema','files','deployment','command','expected_output'},'complete explicit execution plan')
 need(plan['schema']=='heptatorch.noalias3485.nested-single-bind-execution-plan.v1','independent execution profile')
 need(len(plan['files'])==48 and 'inputs.json' in plan['files'],'entire forty-eight-source input set')
 command=[str(PYTHON),'-I','-S','-B',str(PACKAGE/'optimized_bind.py'),
  '--original-package','/tmp/heptatorch-final3485-noalias-python31216-cold-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_cold_v1',
  '--build','/tmp/heptatorch-final3485-noalias-python31216-cold-A-c10d-v1',
  '--source-package','/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_source_v1',
  '--expected-lock-sha256','2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5',
  '--expected-source-report-sha256','d2207be11ff762f627fe87b9d3bc4eaa3939abd85d303479c871f3db0ab94e64',
  '--expected-successor-report-sha256','3e4a46ededd9b43ceab2f25e400983d6e336a7e6ba7dd0208240f775f0992533',
  '--expected-optimization-lock-sha256','40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56',
  '--original-result-reference','/tmp/heptatorch-final3485-noalias-python31216-cold-A-independent-bind-c10d-v2.json',
  '--expected-original-result-sha256','f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda',
  '--output',str(OUT/'result.json')]
 need(plan['command']==command,'all original single binding arguments and independent reference')
 need(plan['expected_output']==dict(bytes=288169229,sha256='f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda'),'entire original A report')
 need(plan['deployment']==dict(bytes=50244,sha256='bf1d26f63cac979e12a18ca28732cecaee522f389934a8e240eaeba924281600'),'actual successful complete source deployment')
 paths={name:(PACKAGE/name,want,0o644) for name,want in plan['files'].items()}
 paths.update(original_runner=(RUNNER,RUNNER_PIN,0o644),interpreter=(PYTHON,PYTHON_PIN,None),
              original_deployment=(DEPLOYMENT,plan['deployment'],0o644),launcher=(Path(__file__).resolve(),None,None))
 before={name:record(*item) for name,item in paths.items()}
 population=list(PACKAGE.rglob('*'))
 expected_dirs={str(p) for name in plan['files'] for p in Path(name).parents if str(p)!='.'}
 need(all(not p.is_symlink() and (stat.S_ISREG(p.lstat().st_mode) or stat.S_ISDIR(p.lstat().st_mode)) for p in population) and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_file()}==set(plan['files'])
  and {p.relative_to(PACKAGE).as_posix() for p in population if p.is_dir()}==expected_dirs,'no missing or extra deployed source or directory')
 original=RUNNER.read_bytes();need(pin(original)==RUNNER_PIN,'full unchanged original supervisor bytes')
 runner=types.ModuleType('unchanged_original_full_binding_supervisor');runner.__file__=str(RUNNER)
 exec(compile(original,str(RUNNER),'exec',dont_inherit=True,optimize=0),runner.__dict__)
 save(OUT/'original-supervisor.py',original)
 save(OUT/'inputs-before.json',before);save(OUT/'resource-before.json',observation())
 old_affinity=os.sched_getaffinity(0);need(old_affinity,'one available CPU')
 os.sched_setaffinity(0,{min(old_affinity)})
 save(OUT/'selected-cpu.json',dict(original_affinity=sorted(old_affinity),selected=min(old_affinity),
  rule='unchanged original min(available affinity)',cpu_count=1))
 usage_before=resource.getrusage(resource.RUSAGE_CHILDREN)
 started=time.monotonic()
 try:terminal=runner.process(command,REPO,OUT/'process')
 finally:
  save(OUT/'resource-after.json',observation());os.sched_setaffinity(0,old_affinity)
 elapsed=time.monotonic()-started
 usage_after=resource.getrusage(resource.RUSAGE_CHILDREN)
 evidence_path=OUT/'result.json.optimization/report.json';evidence=json.loads(evidence_path.read_bytes())
 need(evidence['status']=='PASS_EXPLICIT_NESTED_OPTIMIZED_COMPLETE_SINGLE_BIND_ONLY'
  and evidence['derived_reader_main_attempted'] is True and evidence['derived_reader_main_returned_normally'] is True,
  'entire derived single binding returned successfully')
 need(evidence['whole_original_result_comparison']['all_bytes_equal'] is True
  and {n:evidence['whole_original_result_comparison'][n] for n in ('bytes','sha256')}==plan['expected_output'],
  'complete new result byte-for-byte equal to independent pre-existing original result')
 result=record(OUT/'result.json',plan['expected_output'],0o644)
 after={name:record(*item) for name,item in paths.items()};need(before==after,'every physical source input unchanged')
 save(OUT/'inputs-after.json',after)
 return dict(schema='heptatorch.noalias3485.nested-single-bind-actual.v1',status='PASS_COMPLETE_NESTED_SINGLE_BIND_AND_ORIGINAL_BYTES',
  terminal=terminal,result=result,optimization_evidence=record(evidence_path,None,0o644),
  original_supervisor=before['original_runner'],inputs_before=before,inputs_after=after,
  measured_process_and_observation_seconds=elapsed,child_resource_usage=dict(user_seconds=usage_after.ru_utime-usage_before.ru_utime,system_seconds=usage_after.ru_stime-usage_before.ru_stime,maxrss_before=usage_before.ru_maxrss,maxrss_after=usage_after.ru_maxrss),limits=dict(timeout_seconds=1200,cleanup_seconds=15,address_space_bytes=4*(1<<30),cpus=1),
  compiler_executed=False,native_executed=False,Torch_executed=False,pair_executed=False,runtime_qualified=False)

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),'unchanged exact asserted source interpreter')
 need(Path(sys.executable)==PYTHON and PYTHON.resolve(strict=True)==PYTHON,'exact original interpreter argv0')
 raw=sys.stdin.buffer.read();plan=json.loads(raw)
 need(OUT.is_absolute() and OUT.parent.resolve(strict=True)==OUT.parent and not OUT.exists() and not OUT.is_symlink(),'fresh independent actual output')
 old_mask=os.umask(0o022);OUT.mkdir(mode=0o755);failed=False
 save(OUT/'request-payload.json',raw);save(OUT/'executed.py',Path(__file__).read_bytes())
 try:report=execute(plan)
 except BaseException:
  failed=True;report=dict(schema='heptatorch.noalias3485.nested-single-bind-actual.v1',status='FAIL_EXPLICIT_NESTED_SINGLE_BIND_EXECUTION',
   complete_traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False,pair_executed=False,runtime_qualified=False)
  terminal=OUT/'process/terminal.json'
  if terminal.exists():report['actual_child_terminal']=json.loads(terminal.read_bytes())
 report['output_root']=str(OUT)
 row=save(OUT/'report.json',report)
 print(json.dumps(dict(status=report['status'],report=row),sort_keys=True),flush=True)
 os.umask(old_mask);return int(failed)
if __name__=='__main__':raise SystemExit(main())


