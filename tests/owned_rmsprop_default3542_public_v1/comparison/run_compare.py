#!/usr/bin/env python3
"""Run the read-only comparator under the complete original supervisor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
BAD=('timed_out','error','execution_error','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,obj):
    with path.open('x') as stream:stream.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('root','supervisor','prior-public-root','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated comparison supervisor')
    here=Path(__file__).resolve().parent;manifest_raw=(here/'compare-source-manifest.json').read_bytes()
    need(pin(manifest_raw)['sha256']==a.manifest_sha256,'whole comparison source manifest')
    manifest=json.loads(manifest_raw)
    for name,want in manifest['files'].items():need(pin((here/name).read_bytes())==want,'whole comparison producer '+name)
    raw=a.supervisor.read_bytes();need(pin(raw)==SUPERVISOR,'whole unchanged original supervisor')
    spec=importlib.util.spec_from_file_location('rmsprop_exact_original_supervisor',a.supervisor)
    P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    a.output.mkdir(parents=True,exist_ok=False)
    command=[sys.executable,'-I','-S','-B',str(here/'compare_public.py'),
        '--cases',str(a.root/'public-native-source-v1/cases.json'),
        '--reference-output',str(a.root/'public-reference-observed-v2'),
        '--native-output',str(a.root/'public-native-observed-v1'),
        '--reference-source',str(a.root/'public-reference-source-v2'),
        '--native-source',str(a.root/'public-native-source-v1'),'--prior-public-root',str(a.prior_public_root),'--output',str(a.output/'comparison')]
    save(a.output/'request.json',dict(argv=command,cwd=str(here),timeout_seconds=1200))
    (a.output/'process').mkdir()
    receipt=P.execute(command,a.output/'process',1200,cwd=here)
    save(a.output/'terminal.json',receipt)
    for stream in ('stdout','stderr'):
        need(pin((a.output/'process'/('runner.'+stream)).read_bytes())==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),
             'whole actual comparison process stream')
    good=receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not any(receipt.get(k) for k in BAD)
    report=dict(schema='heptatorch.owned-rmsprop-default3542.public-exact-supervised.v1',
        status='PASS_SUPERVISED_PUBLIC_COMPARISON' if good else 'FAIL_RETAINED_COMPARISON',process=receipt,
        supervisor=SUPERVISOR,comparison_manifest=pin(manifest_raw))
    output=a.output/'comparison/report.json'
    if output.exists():report['comparison']=pin(output.read_bytes())
    for name,want in manifest['files'].items():need(pin((here/name).read_bytes())==want,'comparison producer unchanged '+name)
    need(pin(a.supervisor.read_bytes())==SUPERVISOR,'entire original supervisor unchanged')
    save(a.output/'report.json',report)
    print(json.dumps(dict(status=report['status'],exit_code=receipt['exit_code'])),flush=True)
    return int(not good)
if __name__=='__main__':raise SystemExit(main())
