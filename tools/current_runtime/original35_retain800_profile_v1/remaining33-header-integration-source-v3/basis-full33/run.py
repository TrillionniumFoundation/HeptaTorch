"""Run all original 33 source gates on the exact seven-stage-admitted candidate."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/tmp/HeptaTorch-original35-retain800-ai395-command-integration-v1')
CANDIDATE=ROOT/'actual-v1/integrated/candidate'
SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
PREFLIGHT='d78109e3f3cfc40621a6ba5812059bce5bcf8de846dec5cc56bee91e4c2d6478'
SUPERVISOR='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644)
def facts(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,'whole independent regular candidate file')
 raw=path.read_bytes();t=path.lstat()
 need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'stable complete candidate file')
 return dict(**pin(raw),mode=stat.S_IMODE(s.st_mode))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--expected-source-lock-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original exact CPython3.12.16 unoptimized -I -S -B')
 lockraw=(HERE/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.expected_source_lock_sha256,'entire frozen controller source lock')
 lock=json.loads(lockraw);names=set(lock['files'])
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names|{'source-lock.json'},'closed complete source package')
 for rel,want in lock['files'].items():need(facts(HERE/rel)==want,'entire frozen source bytes and modes: '+rel)
 gate_path=ROOT/'actual-v1/report.json';gate_raw=gate_path.read_bytes()
 need(pin(gate_raw)==dict(bytes=3842,sha256='c36d8812e3b00c09d6be0941291db4e39f8a5ce7653105861819d603f115f63e'),'complete actual original7 terminal report')
 gate=json.loads(gate_raw);need(gate['status']=='PASS_ALL_SEVEN_ORIGINAL_SOURCE_STAGES_ONLY'and gate['blocked_stages']==0 and gate['original_stages']==7,'all seven original gates actually completed')
 proof_path=ROOT/'actual-v1/integrated/report.json';proof_raw=proof_path.read_bytes()
 need(pin(proof_raw)==dict(bytes=2703852,sha256='f490c2a9a22b92310eed498345c615f89710f1de0a8793062cea2590c813fa06'),'entire actual206 integration report')
 proof=json.loads(proof_raw);need(proof['status']=='PASS_COMPLETE_COMMAND_SOURCE_INTEGRATION_ONLY'and proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE and proof['all206_original_files_verified']and proof['actual_original_runtime_inverses_executed']==52 and proof['unchanged_original_files']==154,'same actual source/image and complete206 inverse')
 wanted=proof['derived_files'];actual={p.relative_to(CANDIDATE).as_posix():facts(p)for p in sorted(CANDIDATE.rglob('*'))if p.is_file()}
 need(actual==wanted,'every complete admitted candidate source and no extra files')
 entry=CANDIDATE/'tools/current_runtime/successor_admission/preflight_original.py'
 original=(HERE/'basis-preflight-original.py').read_bytes()
 need(pin(original)==dict(bytes=16124,sha256=PREFLIGHT)and entry.read_bytes()==original,'complete original33 entry unchanged')
 process=(HERE/'basis-process.py').read_bytes()
 need(pin(process)==dict(bytes=9586,sha256=SUPERVISOR)and(CANDIDATE/'tests/current_runtime_process.py').read_bytes()==process,'complete unchanged original child supervisor')
 P=types.ModuleType('original33_unchanged_supervisor');P.__file__=str(HERE/'basis-process.py');sys.modules[P.__name__]=P;exec(compile(process,P.__file__,'exec',dont_inherit=True,optimize=0),P.__dict__)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/'control';control.mkdir()
 put(out/'source-admission-before.json',enc(dict(complete_candidate_files=actual,previous_original7=pin(gate_raw),complete206_integration=pin(proof_raw),source_lock=pin(lockraw),original33_entry=pin(original),original_supervisor=pin(process),Torch_executed=False,native_executed=False)))
 argv=[sys.executable,'-I','-S','-B',str(entry),'--output',str(out/'original33')]
 put(control/'request-intent.json',enc(dict(argv=argv,cwd=str(CANDIDATE),timeout_seconds=1800)))
 t=P.execute(argv,control,1800,cwd=CANDIDATE);put(control/'terminal.json',enc(t))
 row=None;report_path=out/'original33/report.json'
 if report_path.is_file():row=json.loads(report_path.read_bytes())
 unchanged={p.relative_to(CANDIDATE).as_posix():facts(p)for p in sorted(CANDIDATE.rglob('*'))if p.is_file()}==actual
 need(unchanged and gate_path.read_bytes()==gate_raw and proof_path.read_bytes()==proof_raw and(HERE/'source-lock.json').read_bytes()==lockraw,'entire candidate and all prior actual records unchanged')
 complete=bool(t['started']and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and not any(t.get(k)for k in BAD))
 census=row is not None and len(row['stages'])==33 and row['original_case_count']==16365 and row['original_group_count']==35 and row['mandatory_f64_cases']==1124 and row['mandatory_f64_sessions']==1175 and row['source_sha256']==SOURCE and row['native_sha256']==IMAGE
 passed=complete and t['exit_code']==0 and census and row['status']=='PASS_SOURCE_ADMISSION_ONLY'and row['failures']==[]
 result=dict(schema='heptatorch.original35.actual-full33-source-gate-controller.v1',status='PASS_ALL_ORIGINAL33_SOURCE_GATES_ONLY'if passed else'FAIL_ACTUAL_ORIGINAL33_SOURCE_GATES',original_supervisor_terminal=t,original_1800_child_seconds=1800,original_3600_outer_seconds=3600,all_candidate_files_unchanged=unchanged,actual_report=pin(report_path.read_bytes())if row else None,original_stage_count=len(row['stages'])if row else None,failures=row['failures']if row else None,all_original_denominators_preserved=bool(census),source_sha256=SOURCE,native_sha256=IMAGE,Torch_executed=False,native_executed=False,numerical_qualification_transferred=False,original35_qualified=False,same_image_F64_qualified=False)
 raw=enc(result);put(out/'report.json',raw);print(json.dumps(dict(status=result['status'],stages=result['original_stage_count'],failures=result['failures'],report=pin(raw)),sort_keys=True),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
