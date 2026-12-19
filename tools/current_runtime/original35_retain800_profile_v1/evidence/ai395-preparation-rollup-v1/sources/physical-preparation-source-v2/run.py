"""Original 1200 second supervisor for explicit complete ai395 source bindings."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as stream:stream.write(b)
 p.chmod(0o644)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--expected-source-lock-sha256',required=True);a=ap.parse_args()
 need(__debug__ and sys.implementation.name=='cpython'and sys.version_info[:2]==(3,12)
      and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unchanged original interpreter and assertion contract')
 lockraw=(HERE/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.expected_source_lock_sha256,'complete preparation controller lock');lock=json.loads(lockraw)
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'closed whole preparation controller population')
 for row in lock['files']:need(pin((HERE/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'each whole preparation controller file')
 need(pin((HERE/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor')
 spec=importlib.util.spec_from_file_location('original35_unchanged_physical_preparation_supervisor',HERE/'basis-process.py');P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 config=json.loads((HERE/'inputs.json').read_bytes());out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/'control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(HERE/'prepare.py'),'--output',str(out/'prepared'),'--expected-source-lock-sha256',a.expected_source_lock_sha256]
 for key in('source-basis','fresh','materials','originals','parents'):argv.extend(['--'+key,config[key]])
 put(control/'request-intent.json',enc(dict(argv=argv,cwd=str(out),timeout_seconds=1200)))
 terminal=P.execute(argv,control,1200,cwd=out);put(control/'terminal.json',enc(terminal))
 complete=terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in BAD)
 result=dict(schema='heptatorch.original35.ai395-physical-preparation-supervisor.v1',status='PASS_COMPLETE_PHYSICAL_SOURCE_PREPARATION_ONLY'if complete else'FAIL_ACTUAL_PHYSICAL_SOURCE_PREPARATION',
     terminal=terminal,source_lock=pin(lockraw),original_child_timeout_seconds=1200,original_outer_timeout_seconds=3600,original35_qualified=False,numerical_qualification_transferred=False)
 if complete:result['complete_preparation_report']=pin((out/'prepared/report.json').read_bytes())
 put(out/'report.json',enc(result));print(json.dumps(dict(status=result['status'],child_exit=terminal['exit_code'],report=pin((out/'report.json').read_bytes())),sort_keys=True));return 0 if complete else 1
if __name__=='__main__':raise SystemExit(main())
