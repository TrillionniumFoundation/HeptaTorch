"""Supervise one explicit original control successor and all unchanged original33 source gates."""
import argparse,hashlib,json,stat,sys,types,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
CANDIDATE=Path('/var/tmp/HeptaTorch-current35-complete-oracle-assembly-v1/candidate')
BASIS=Path('/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate')
SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def facts(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'complete independent regular source')
 h=hashlib.sha256();count=0
 with p.open('rb')as f:
  while b:=f.read(1<<20):h.update(b);count+=len(b)
 t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)and count==s.st_size,'stable entire source')
 return dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode))
def catalog(root):return{p.relative_to(root).as_posix():facts(p)for p in sorted(root.rglob('*'))if p.is_file()}
def source_gate(expected):
 raw=(HERE/'source-lock.json').read_bytes();need(pin(raw)['sha256']==expected,'frozen entire source closure')
 lock=json.loads(raw);need(set(catalog(HERE))==set(lock['files'])|{'source-lock.json'},'complete frozen source population')
 for rel,want in lock['files'].items():need(facts(HERE/rel)==want,'whole frozen source bytes and mode: '+rel)
 checkerpath=HERE/'source_check.py';checker=types.ModuleType('current35_whole_source_checker');checker.__file__=str(checkerpath);sys.modules[checker.__name__]=checker
 exec(compile(checkerpath.read_bytes(),str(checkerpath),'exec',dont_inherit=True,optimize=0),checker.__dict__);checker.check(HERE,expected)
 return raw
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--expected-source-lock-sha256',required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unchanged exact isolated CPython3.12.16')
 lock=source_gate(args.expected_source_lock_sha256)
 process=(HERE/'basis-process.py').read_bytes();need(pin(process)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')and(BASIS/'tests/current_runtime_process.py').read_bytes()==process,'whole unchanged original process supervisor before independent candidate creation')
 supervisor=types.ModuleType('constructor_original_supervisor');supervisor.__file__=str(HERE/'basis-process.py');sys.modules[supervisor.__name__]=supervisor;exec(compile(process,supervisor.__file__,'exec',dont_inherit=True,optimize=0),supervisor.__dict__)
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False);controls=out/'controls';controls.mkdir();terminals=[]
 def execute(name,argv,cwd,bound):
  directory=controls/name;directory.mkdir();put(directory/'request-intent.json',enc(dict(argv=argv,cwd=str(cwd),timeout_seconds=bound)))
  result=supervisor.execute(argv,directory,bound,cwd=cwd);put(directory/'terminal.json',enc(result));terminals.append(dict(name=name,**result))
  return bool(result['started']and result['stdout_EOF']and result['stderr_EOF']and result['stderr_bytes']==0 and not any(result.get(k)for k in BAD)),result['exit_code']
 row=None;proof=None;complete=False;code=None;integration_ok=False;unchanged=False;error=None
 try:
  complete,code=execute('complete-current35-oracle-dependency-binding',[sys.executable,'-I','-S','-B',str(HERE/'integrate.py'),'--output',str(out/'integrated')],HERE,1200)
  integration_ok=complete and code==0
  if integration_ok:
   proof=json.loads((out/'integrated/report.json').read_bytes())
   need(proof['status']=='PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY'and proof['all206_original_files_verified']is True and proof['actual_original_runtime_inverses_executed']==52 and proof['unchanged_original_files']==154 and proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE,'complete206 original source proof and unchanged actual image')
   actual=catalog(CANDIDATE);need(actual==proof['derived_files']and len(actual)==18840,'whole18837 original-source/reference and exact three fixed oracle helpers')
   need((CANDIDATE/'tests/current_runtime_process.py').read_bytes()==process,'same complete original supervisor after candidate creation')
   entry=CANDIDATE/'tools/current_runtime/successor_admission/preflight_original.py';original=(HERE/'basis-preflight-original.py').read_bytes()
   need(pin(original)==dict(bytes=16124,sha256='d78109e3f3cfc40621a6ba5812059bce5bcf8de846dec5cc56bee91e4c2d6478')and entry.read_bytes()==original,'whole unchanged original33 preflight entry and every assertion')
   put(out/'source-admission-before.json',enc(dict(complete_candidate_files=actual,complete206_integration=pin((out/'integrated/report.json').read_bytes()),source_lock=pin(lock),original33_entry=pin(original),original_supervisor=pin(process),Torch_executed=False,native_executed=False)))
   complete,code=execute('all-original33-source-gates',[sys.executable,'-I','-S','-B',str(entry),'--output',str(out/'original33')],CANDIDATE,1800)
   path=out/'original33/report.json'
   if path.is_file():row=json.loads(path.read_bytes())
   unchanged=catalog(CANDIDATE)==actual;need(unchanged,'entire candidate and every original expected source and reference input unchanged through all33')
 except BaseException:error=traceback.format_exc()
 census=row is not None and len(row['stages'])==33 and row['original_case_count']==16365 and row['original_group_count']==35 and row['mandatory_f64_cases']==1124 and row['mandatory_f64_sessions']==1175 and row['source_sha256']==SOURCE and row['native_sha256']==IMAGE
 passed=error is None and integration_ok and complete and code==0 and census and row['status']=='PASS_SOURCE_ADMISSION_ONLY'and row['failures']==[]
 need(source_gate(args.expected_source_lock_sha256)==lock,'all frozen controller and original source files unchanged')
 result=dict(schema='heptatorch.current35.oracle-closure-supervised-complete-source-gates.v1',status='PASS_ALL_ORIGINAL33_SOURCE_GATES_ONLY'if passed else'FAIL_ACTUAL_ORIGINAL33_SOURCE_GATES',integration_complete=integration_ok,terminals=terminals,original_integration_child_seconds=1200,original_full33_child_seconds=1800,original_outer_seconds=3600,original_stage_count=len(row['stages'])if row else None,failures=row['failures']if row else None,error=error,all_candidate_files_unchanged=unchanged,all_original_denominators_preserved=bool(census),source_sha256=SOURCE,native_sha256=IMAGE,original33_report=pin((out/'original33/report.json').read_bytes())if row else None,Torch_executed=False,native_executed=False,numerical_qualification_transferred=False,original35_qualified=False,same_image_F64_qualified=False)
 raw=enc(result);put(out/'report.json',raw);print(json.dumps(dict(status=result['status'],stages=result['original_stage_count'],failures=result['failures'],error=error,report=pin(raw))),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
