#!/usr/bin/env python3
"""Original complete1200 supervisor around one explicit new-host diagnostic phase."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--phase',choices=('native','pure'),required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022)
 gate=module('primary480_source_gate',HERE/'source_check.py').check(HERE)
 before={str(q):pin(q.read_bytes())for q in HERE.iterdir()if q.is_file()}
 out=ROOT/(a.phase+'-control-v1');out.mkdir(parents=True,exist_ok=False)
 if a.phase=='native':cmd=[sys.executable,'-I','-S','-B',str(HERE/'run.py')]
 else:cmd=[sys.executable,'-I','-S','-B',str(ROOT/'pure/run.py'),'--request',str(ROOT/'pure-request-v1.json')]
 (out/'request.json').write_bytes(encode(dict(schema='primary480.diagnostic.phase-request.v1',scope='PRIMARY_NEW_HOST_DIAGNOSTIC',argv=cmd,cwd=str(ROOT),timeout_seconds=1200,source_check=gate,inputs=before,reference_reexecuted=False,old_desktop_job='1a29085effc-774e-9e83',old_desktop_job_status='UNKNOWN')))
 P=module('primary480_original_supervisor',HERE/'process-supervisor.py')
 receipt=P.execute(cmd,out,1200,cwd=ROOT)
 after={str(q):pin(q.read_bytes())for q in HERE.iterdir()if q.is_file()}
 assert before==after,'whole source reread'
 natural=bool(receipt['started']and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt['forced_cleanup']and not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup']and not receipt['terminated_process_groups'])
 report=dict(schema='primary480.diagnostic.phase.v1',scope='PRIMARY_NEW_HOST_DIAGNOSTIC',phase=a.phase,status='PASS'if natural and receipt['exit_code']==0 else'FAIL',receipt=receipt,whole_source_unchanged=True,source_check=gate,production_qualification_granted=False,original35_qualified=False,desktop9e83_status='UNKNOWN')
 (out/'report.json').write_bytes(encode(report));print(json.dumps(dict(scope=report['scope'],phase=a.phase,status=report['status'],receipt_exit=receipt['exit_code'],report=pin(encode(report))),sort_keys=True),flush=True)
 return 0 if report['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
