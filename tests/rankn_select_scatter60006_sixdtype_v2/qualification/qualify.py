#!/usr/bin/env python3
"""Execute only the frozen130 public six-dtype recipes and48 separate public controls."""
import argparse,importlib.util,json,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location('select_scatter_qualify_'+name,HERE/(name+'.py'))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','source-package','build-report','binary','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True);a=p.parse_args()
    s=load('support');core=load('native_core');cases=core.cases
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    root=a.repository.resolve(strict=True);package=a.source_package.resolve(strict=True)
    inputs,lock=s.sources(root,package,a.source_lock_sha256)
    binder,bound=s.admit(root,package,a.build_report.resolve(strict=True),a.binary.resolve(strict=True))
    transport=s.module(root/'tests/rankn_index_views/support.py','select_scatter_original_full_transport');transport.pin_helpers()
    wire=transport.load('tests/differentiable_view_native_review/protocol.py','select_scatter_original_wire')
    observer=transport.load('tests/rankn_views/observer.py','select_scatter_original_whole_owner')
    storage=transport.load('tests/rankn_views/owner_cas.py','select_scatter_original_owner_cas')
    plan=cases.plan();s.need(json.loads(inputs.read(HERE/'plan.json'))==plan,'entire frozen public plan')
    out=a.output.absolute();s.need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'new canonical output')
    v=os.statvfs(out.parent);s.need(v.f_bavail*v.f_frsize>=512*1024**2,'512MiB minimum complete-record capacity')
    out.mkdir();cas=storage.Writer(out/'owner-cas');sessions=[];active=None;done=0;start=time.monotonic()
    s.save(out/'inputs.json',dict(schema='heptatorch.select-scatter60006.sixdtype-native-inputs.v2',argv=sys.argv,orig_argv=sys.orig_argv,
        native=s.NATIVE,source_lock_sha256=a.source_lock_sha256,source_inputs=inputs.rows,build=bound,
        plan_sha256=cases.digest(plan),cases=len(plan['cases']),controls=len(plan['controls']),
        release_orders=list(cases.RELEASE_ORDERS),control_release_orders=list(cases.CONTROL_RELEASE_ORDERS)))
    totals={k:0 for k in ('frames','owners','snapshots','fields','relations','relation_values','refusals','late_rollback','stale_refusals')}
    try:
        with (out/'cases.jsonl').open('x') as record:
            for control,samples,orders in ((False,plan['cases'],cases.RELEASE_ORDERS),(True,plan['controls'],cases.CONTROL_RELEASE_ORDERS)):
                for index,sample in enumerate(samples):
                    for order in orders:
                        name=('control' if control else 'case')+f'-{index:03d}-{order}'
                        active=transport.Run(a.binary.resolve(strict=True),out/name,cas,wire,observer)
                        row=(core.execute_control if control else core.execute)(active,sample,order)
                        terminal=active.finish();sessions.append(dict(terminal,name=name));active=None
                        count=cases.counts(sample,control)
                        s.need(terminal['frames']==count['frames'] and terminal['owner_observations']==count['owners'],'all fixed frame/Owner captures')
                        for key in totals:totals[key]+=count[key]
                        row.update(index=index,session=name)
                        record.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n');record.flush();done+=1
                        print(json.dumps(dict(stage='native-public-lifecycle',completed=done,id=sample['id'],release_order=order,control=control)),flush=True)
        s.need(done==356 and binder.bind_build(a.build_report.resolve(strict=True),a.binary.resolve(strict=True))==bound,'complete frozen356 and all cold artifacts unchanged')
        inputs.recheck()
        report=dict(schema='heptatorch.select-scatter60006.sixdtype-native.v2',status='PASS_FINITE_PUBLIC_NATIVE_MODEL_ONLY',
            accepted_recipes=130,accepted_lifecycles=260,separate_control_recipes=48,separate_control_lifecycles=96,
            lifecycles=done,**totals,sessions=sessions,owner_cas=cas.report(),build=bound,plan_sha256=cases.digest(plan),
            native_executed=True,Torch_executed=False,official_comparison_performed=False,full_declaration_qualified=False,
            candidate_initial_output_version=0,candidate_output_is_view=False,official_version_and_is_view=None,
            private_descriptor_or_fault_injection=False,elapsed_seconds=time.monotonic()-start)
        s.save(out/'report.json',report)
        s.save(out/'records.json',dict(schema='heptatorch.complete-native-output-inventory.v1',files=s.census(out)))
        print(json.dumps({k:report[k] for k in ('status','accepted_lifecycles','separate_control_lifecycles','frames','owners','snapshots','fields','relations','official_comparison_performed')},sort_keys=True))
    except BaseException:
        if active is not None:active.failure()
        s.save(out/'failure.json',dict(completed=done,traceback=traceback.format_exc(),owner_cas=cas.report()));raise
if __name__=='__main__':main()
