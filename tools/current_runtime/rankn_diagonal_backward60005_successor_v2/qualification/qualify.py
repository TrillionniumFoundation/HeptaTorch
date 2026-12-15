#!/usr/bin/env python3
"""Run fixed132 recipes in both release orders on the exact own diagonal2379 native image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
def load(name):
    s=importlib.util.spec_from_file_location('diagonal_qualify_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','source-package','build-report','binary','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True)
    p.add_argument('--diagnostic-cases',type=int)
    a=p.parse_args();s=load('support');core=load('native_core');cases=core.cases
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    root=a.repository.resolve(strict=True);package=a.source_package.resolve(strict=True)
    inputs,lock=s.sources(root,package,a.source_lock_sha256)
    binder,bound=s.admit(root,package,a.build_report.resolve(strict=True),a.binary.resolve(strict=True))
    transport=s.module(root/'tests/rankn_index_views/support.py','diagonal_original_full_transport')
    transport.pin_helpers()
    wire=transport.load('tests/differentiable_view_native_review/protocol.py','diagonal_original_wire')
    observer=transport.load('tests/rankn_views/observer.py','diagonal_original_whole_owner')
    storage=transport.load('tests/rankn_views/owner_cas.py','diagonal_original_owner_cas')
    samples=cases.cases();s.need(a.diagnostic_cases is None or 1<=a.diagnostic_cases<=132,'bounded diagnostic selection')
    selected=samples if a.diagnostic_cases is None else samples[:a.diagnostic_cases]
    out=a.output.absolute();s.need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'new canonical output')
    out.mkdir();cas=storage.Writer(out/'owner-cas');sessions=[];active=None;done=0;start=time.monotonic()
    s.save(out/'inputs.json',dict(schema='heptatorch.diagonal-backward60005.native-inputs.v1',argv=sys.argv,orig_argv=sys.orig_argv,
        native=s.NATIVE,source_lock_sha256=a.source_lock_sha256,source_inputs=inputs.rows,build=bound,
        plan_sha256=cases.digest(samples),cases=len(selected),release_orders=list(cases.RELEASE_ORDERS),diagnostic=a.diagnostic_cases is not None))
    try:
        with (out/'cases.jsonl').open('x') as record:
            for index,sample in enumerate(selected):
                for order in cases.RELEASE_ORDERS:
                    name=f'case-{index:03d}-{order}'
                    active=transport.Run(a.binary.resolve(strict=True),out/name,cas,wire,observer)
                    row=core.execute(active,sample,order)
                    terminal=active.finish();sessions.append(dict(terminal,name=name));active=None
                    expected_counts=cases.counts(sample)
                    s.need(terminal['frames']==expected_counts['frames'] and terminal['owner_observations']==expected_counts['owners'],'complete finite frame/Owner captures per lifecycle')
                    row.update(index=index,session=name)
                    record.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');record.flush();done+=1
                    print(json.dumps(dict(stage='native-lifecycle',completed=done,id=sample['id'],release_order=order)),flush=True)
        s.need(binder.bind_build(a.build_report.resolve(strict=True),a.binary.resolve(strict=True))==bound,'all own cold artifacts unchanged')
        inputs.recheck()
        report=dict(schema='heptatorch.diagonal-backward60005.native.v1',status='PASS_FINITE_NATIVE_MODEL' if a.diagnostic_cases is None else 'PASS_NATIVE_DIAGNOSTIC_ONLY',
            recipes=len(selected),lifecycles=done,frames=sum(x['frames'] for x in sessions),owners=sum(x['owner_observations'] for x in sessions),
            snapshots=done*8,fields=done*136,sessions=sessions,owner_cas=cas.report(),build=bound,
            plan_sha256=cases.digest(samples),native_executed=True,Torch_executed=False,official_comparison_performed=False,
            full_declaration_qualified=False,explicit_helper_implemented=True,autograd_graph_integration=False,elapsed_seconds=time.monotonic()-start)
        s.save(out/'report.json',report);s.save(out/'records.json',dict(schema='heptatorch.complete-native-output-inventory.v1',files=s.census(out)))
        print(json.dumps({k:report[k] for k in ('status','recipes','lifecycles','frames','owners','snapshots','fields','official_comparison_performed')},sort_keys=True))
    except BaseException:
        if active is not None:active.failure()
        s.save(out/'failure.json',dict(completed=done,traceback=traceback.format_exc(),owner_cas=cas.report()));raise

if __name__=='__main__':main()

