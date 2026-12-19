"""Original1200-second source child and unchanged complete-stream supervision."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('source','canonical','support','output'):ap.add_argument('--'+name,type=Path,required=True)
 ap.add_argument('--expected-source-lock-sha256',required=True);a=ap.parse_args()
 assert __debug__ and sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12)
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 spec=importlib.util.spec_from_file_location('retained800_complete_owner_source_gate',HERE/'check.py')
 C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);lock=C.source_gate(a.expected_source_lock_sha256)
 raw=(HERE/'basis-process.py').read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('retained800_original_source_supervisor',HERE/'basis-process.py')
 P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/'control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(HERE/'check.py'),'--expected-source-lock-sha256',a.expected_source_lock_sha256,'--source',str(a.source),'--canonical',str(a.canonical),'--support',str(a.support),'--output',str(out/'source-report.json')]
 put(control/'request-intent.json',enc(dict(argv=argv,cwd=str(HERE),timeout_seconds=1200)))
 terminal=P.execute(argv,control,1200,cwd=HERE);put(control/'terminal.json',enc(terminal))
 passed=terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k) for k in BAD)
 assert C.source_gate(a.expected_source_lock_sha256)==lock
 report_path=out/'source-report.json';report=pin(report_path.read_bytes())if report_path.exists()else None
 if passed:
  parsed=json.loads(report_path.read_bytes());assert parsed['status']=='PASS_ALL99_FE_AND_ALL27_CONSTRUCTOR_SOURCE_DOMAINS_ONLY'
 result=dict(schema='heptatorch.original35.retained800-owner-domain-source-supervision.v1',status='PASS_COMPLETE_SOURCE_DOMAIN_CHILD_ONLY'if passed else'FAIL_ACTUAL_SOURCE_DOMAIN_CHILD',terminal=terminal,source_lock=pin(lock),source_report=report,original_groups=35,original_cases=16365,original_F64_cases=1124,original_F64_sessions=1175,native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 put(out/'report.json',enc(result));print(json.dumps(dict(status=result['status'],report=pin((out/'report.json').read_bytes())),sort_keys=True),flush=True)
 return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
