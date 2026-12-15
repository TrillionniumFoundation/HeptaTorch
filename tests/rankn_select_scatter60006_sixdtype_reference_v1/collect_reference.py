#!/usr/bin/env python3
"""Supervise one actual private Torch process; never install or launch native HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SUPERVISOR_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','prefix','copied-manifest','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True);a=p.parse_args()
    s=load(HERE/'support.py','narrow_reference_source_io')
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'supervisor Python -I -S -B')
    root=a.repository.resolve(strict=True);prefix=a.prefix.resolve(strict=True)
    inp=s.Inputs();raw=inp.read(HERE/'reference-source-lock.json');s.need(s.sha(raw)==a.source_lock_sha256,'exact reference source lock')
    lock=json.loads(raw)
    s.need(lock['schema']=='heptatorch.select-scatter60006.sixdtype.reference-sources.v1'
           and lock['package_path']=='tests/rankn_select_scatter60006_sixdtype_reference_v1'
           and HERE==root/lock['package_path'],'actual collector in the exact staged repository namespace')
    for rel,fact in lock['local'].items():inp.read(HERE/rel,fact)
    for rel,fact in lock['repository'].items():inp.read(root/rel,fact)
    script=root/'tests/current_runtime_process.py';s.need(s.sha(inp.read(script))==SUPERVISOR_SHA,'original complete process-tree supervisor')
    python=prefix/'bin/python3.12';inp.read(python)
    manifest=a.copied_manifest.resolve(strict=True);inp.read(manifest)
    out=a.output.absolute();s.need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'new canonical reference capture')
    out.mkdir()
    command=[str(python),'-I','-B',str(HERE/'reference.py'),'--repository',str(root),'--prefix',str(prefix),
             '--wheel',str(prefix/'pytorch-reference-wheel.whl'),'--lock',str(prefix/'strict-oracle.lock'),
             '--copied-manifest',str(manifest),'--output',str(out/'reference')]
    s.save(out/'inputs.json',dict(schema='heptatorch.select-scatter60006.sixdtype.reference-inputs.v1',argv=sys.argv,orig_argv=sys.orig_argv,
        child_argv=command,source_lock_sha256=a.source_lock_sha256,source_inputs=inp.rows,timeout_seconds=900))
    supervisor=load(script,'narrow_reference_original_supervisor')
    receipt=supervisor.execute(command,out,900,cwd=root)
    stdout=inp.read(out/'runner.stdout');stderr=inp.read(out/'runner.stderr')
    s.need(receipt['argv']==command and receipt['started'] and receipt['exit_code']==0
           and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not stderr
           and receipt['stdout_bytes']==len(stdout) and receipt['stdout_sha256']==s.sha(stdout)
           and receipt['stderr_bytes']==0 and receipt['stderr_sha256']==s.sha(stderr)
           and not any(receipt.get(k) for k in ('timed_out','forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),
           'actual complete successful private reference process and both raw EOF streams')
    report=json.loads(inp.read(out/'reference/report.json'))
    s.need(report['schema']=='heptatorch.select-scatter60006.sixdtype.reference.v1'
           and report['status']=='CAPTURED_PINNED_TORCH_SELECT_SCATTER356'
           and report['pid']==receipt['pid'] and report['cases']==178 and report['calls']==356
           and report['accepted_recipes']==130 and report['separate_control_recipes']==48,
           'own actual reference population and child process identity')
    last=json.loads(stdout.splitlines()[-1])
    s.need(last=={k:report[k] for k in ('status','cases','calls','snapshots','fields','captured_exceptions','population_sha256')},
           'complete actual final stdout object equals actual reference report projection')
    inp.recheck()
    final=dict(schema='heptatorch.select-scatter60006.sixdtype.reference-supervision.v1',status='PASS_ORIGINAL_REFERENCE_CAPTURE',
        runner=receipt,reference_report=dict(bytes=len(inp.read(out/'reference/report.json')),sha256=s.sha(inp.read(out/'reference/report.json'))),
        source_inputs=inp.rows,official_observations_captured=True,compared_with_native=False,
        native_executed=False,full_declaration_qualified=False)
    s.save(out/'capture.json',final)
    s.save(out/'records.json',dict(schema='heptatorch.complete-reference-output-inventory.v1',files=s.census(out)))
    print(json.dumps(dict(status=final['status'],cases=178,calls=356,compared_with_native=False),sort_keys=True))

if __name__=='__main__':main()
