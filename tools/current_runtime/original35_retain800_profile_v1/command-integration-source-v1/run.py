"""Supervise whole command-domain integration and all unchanged original light7 gates."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644)
def source_gate(expected):
 raw=(HERE/'source-lock.json').read_bytes();need(pin(raw)['sha256']==expected,'whole frozen integration source lock')
 lock=json.loads(raw);wanted={r['path']:r for r in lock['files']}
 need(len(wanted)==len(lock['files'])and{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(wanted)|{'source-lock.json'},'whole closed integration source population')
 for rel,r in wanted.items():
  p=HERE/rel;s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==r['mode']==0o644,'whole regular source modes')
  need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')},'all complete integration source bytes')
 return raw
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--expected-source-lock-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.implementation.name=='cpython'and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated unoptimized CPython3.12 contract')
 lock=source_gate(a.expected_source_lock_sha256)
 old=json.loads((HERE/'basis-light7/inputs.json').read_bytes());prepared=Path(old['prepared']);basis=Path('/tmp/HeptaTorch-original35-retain800-ai395-owner-integration-v1/actual-v1/integrated/candidate')
 preparation=(prepared/'preparation.json').read_bytes();need(pin(preparation)==old['preparation'],'complete actual206 preparation before integration')
 original=(HERE/'basis-light7/original-preflight.py').read_bytes();need(pin(original)==old['preflight']and(Path(old['repository'])/'tools/current_runtime/successor_admission/preflight.py').read_bytes()==original,'entire unchanged original7 preflight')
 process=(HERE/'basis-light7/basis-process.py').read_bytes();need(pin(process)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'entire original child supervisor')
 P=module(HERE/'basis-light7/basis-process.py',process,'reader_bridge_original_supervisor')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);controls=out/'controls';controls.mkdir();terminals=[]
 def execute(name,argv,cwd):
  d=controls/name;d.mkdir();put(d/'request-intent.json',enc(dict(argv=argv,cwd=str(cwd),timeout_seconds=1200)))
  t=P.execute(argv,d,1200,cwd=cwd);put(d/'terminal.json',enc(t));terminals.append(dict(name=name,**t))
  return bool(t['started']and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and not any(t.get(k)for k in BAD)),t['exit_code']
 integrated=out/'integrated';argv=[sys.executable,'-I','-S','-B',str(HERE/'integrate.py'),'--basis-candidate',str(basis),'--commands',str(HERE/'command-domains'),'--output',str(integrated)]
 complete,exitcode=execute('complete-original-reader-integration',argv,HERE)
 integration_ok=complete and exitcode==0;row=None
 if integration_ok:
  proof=json.loads((integrated/'report.json').read_bytes());need(proof['status']=='PASS_COMPLETE_COMMAND_SOURCE_INTEGRATION_ONLY'and proof['all206_original_files_verified']and proof['actual_original_runtime_inverses_executed']==52 and proof['unchanged_original_files']==154 and len(proof['whole_original_source_inverses'])==206,'all206 original files verified, with52 full inverses and154 unchanged sources')
  entry=Path(old['repository'])/'tools/current_runtime/successor_admission/preflight.py';need(entry.read_bytes()==original,'whole original7 entry unchanged after integration')
  argv=[sys.executable,'-I','-S','-B',str(entry),'--prepared',str(integrated),'--output',str(out/'original-light7-report.json')]
  complete,exitcode=execute('all-seven-original-source-gates',argv,integrated/'candidate')
  if(out/'original-light7-report.json').is_file():
   row=json.loads((out/'original-light7-report.json').read_bytes())
   need(len(row['rows'])==7 and row['original_groups']==35 and row['original_cases']==16365 and row['additional_f64_cases']==1124 and row['additional_f64_sessions']==1175,'all original stages and numerical denominators')
   need(row['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'and row['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057','same retained800 source and unchanged b689 native image')
 need(source_gate(a.expected_source_lock_sha256)==lock and(prepared/'preparation.json').read_bytes()==preparation,'all original source and preparation inputs unchanged')
 passed=integration_ok and complete and exitcode==0 and row is not None and row['status']=='PASS_SOURCE_PREFLIGHT_ONLY'and row['blocked_stages']==0
 result=dict(schema='heptatorch.original35.ai395-owner-domain-integration-supervision.v1',status='PASS_ALL_SEVEN_ORIGINAL_SOURCE_STAGES_ONLY'if passed else'FAIL_ACTUAL_ORIGINAL_SOURCE_PREFLIGHT',source_lock=pin(lock),terminals=terminals,integration_completed=integration_ok,original_stages=7 if row else None,blocked_stages=row['blocked_stages']if row else None,original_report=pin((out/'original-light7-report.json').read_bytes())if row else None,original33_complete_source_gate_pending=True,reference_custody_pending=True,original35_qualified=False,same_image_F64_qualified=False,numerical_qualification_transferred=False)
 put(out/'report.json',enc(result));print(json.dumps(dict(status=result['status'],integration_completed=integration_ok,blocked_stages=result['blocked_stages'],report=pin((out/'report.json').read_bytes())),sort_keys=True),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
