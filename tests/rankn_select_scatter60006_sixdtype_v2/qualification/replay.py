#!/usr/bin/env python3
"""Consume all original60006 packets, Owner bytes and public records without launching native."""
import argparse,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location('select_scatter_pure_'+name,HERE/(name+'.py'))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','source-package','build-report','execution','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True);a=p.parse_args()
    s=load('support');core=load('native_core');cases=core.cases
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'literal pure Python flags')
    root=a.repository.resolve(strict=True);package=a.source_package.resolve(strict=True)
    inp,lock=s.sources(root,package,a.source_lock_sha256)
    execution=a.execution.resolve(strict=True)
    report=json.loads(inp.read(execution/'report.json'));original_inputs=json.loads(inp.read(execution/'inputs.json'))
    inventory=json.loads(inp.read(execution/'records.json'))
    s.need(inventory['schema']=='heptatorch.complete-native-output-inventory.v1','complete original output census schema')
    current=s.census(execution);current.pop('records.json')
    s.need(current==inventory['files'],'complete unaliased output population and raw bytes/modes')
    for rel,fact in current.items():inp.read(execution/rel,fact)
    s.need(original_inputs['source_lock_sha256']==a.source_lock_sha256 and original_inputs['native']==s.NATIVE,'executed complete source and image binding')
    build_report=a.build_report.resolve(strict=True)
    binder,bound=s.admit(root,package,build_report,build_report.parent/'heptatorch')
    s.need(original_inputs['build']==report['build']==bound,'whole original135 artifact admission')
    for path,fact in original_inputs['source_inputs'].items():inp.read(path,fact)
    old=s.module(root/'tests/rankn_shape_views/native_replay.py','select_scatter_original_independent_wire_decoder')
    observer=s.module(root/'tests/rankn_views/observer.py','select_scatter_original_pure_whole_owner')
    storage=s.module(root/'tests/rankn_views/owner_cas.py','select_scatter_original_pure_cas')
    cas=storage.Reader(execution/'owner-cas')
    records=[json.loads(line) for line in inp.read(execution/'cases.jsonl').decode().splitlines()]
    plan=cases.plan();s.need(json.loads(inp.read(HERE/'plan.json'))==plan,'entire frozen plan')
    s.need(cases.digest(plan)==original_inputs['plan_sha256']==report['plan_sha256'],'complete six-dtype130 plus independent48 plan identity')
    s.need(original_inputs['cases']==130 and original_inputs['controls']==48 and len(records)==356==len(report['sessions']),'fixed accepted/control denominators')
    class ReplayRun:
        def __init__(self,session):
            self.session=session;self.observer=observer
            self.wire=types.SimpleNamespace(Payload=old.Payload,reference=old.ref)
        def call(self,commands,*,label,error=0):return self.session.call(commands,label,error)
        def owner(self,label):
            row,raw=self.session.owner(label)
            return dict(bytes=raw,pointer=row['pointer'],length=row['length'],live=row['live'])
    total={k:0 for k in ('frames','owners','snapshots','fields','relations','relation_values','refusals','late_rollback','stale_refusals')}
    count=rollback=0
    for control,samples,orders in ((False,plan['cases'],cases.RELEASE_ORDERS),(True,plan['controls'],cases.CONTROL_RELEASE_ORDERS)):
        for index,sample in enumerate(samples):
            for order in orders:
                name=('control' if control else 'case')+f'-{index:03d}-{order}'
                session=old.Session(execution/name,bound,cas,observer,report['sessions'][count])
                actual=(core.execute_control if control else core.execute)(ReplayRun(session),sample,order)
                actual.update(index=index,session=name)
                s.need(actual==records[count],'entire record reconstructed from every raw public frame and Owner')
                session.finish();expected=cases.counts(sample,control)
                s.need(session.at==expected['frames'] and session.owner_at==expected['owners'],'all finite frame and Owner denominators')
                for key in total:total[key]+=expected[key]
                rollback+=session.rollback_bytes;count+=1
    present_owners={p.stem for p in (execution/'owner-cas/owners').iterdir()}
    present_blocks={p.name[:-3] for p in (execution/'owner-cas/blocks').iterdir()}
    s.need(present_owners==cas.used_owners and present_blocks==cas.used_blocks,'all whole Owners and raw CAS blocks consumed')
    s.need(count==report['lifecycles']==356 and all(report[k]==v for k,v in total.items()),'complete original report counts')
    s.need(report['accepted_recipes']==130 and report['accepted_lifecycles']==260
           and report['separate_control_recipes']==48 and report['separate_control_lifecycles']==96
           and report['native_executed'] and not report['Torch_executed'] and not report['official_comparison_performed']
           and not report['full_declaration_qualified'] and not report['private_descriptor_or_fault_injection']
           and report['official_version_and_is_view'] is None,'finite native model boundary unchanged')
    s.need(binder.bind_build(build_report,build_report.parent/'heptatorch')==bound,'complete cold unchanged after pure reading')
    inp.recheck()
    result=dict(schema='heptatorch.select-scatter60006.sixdtype-pure.v2',status='PASS_COMPLETE_RETAINED_NATIVE_REPLAY',
        accepted_recipes=130,accepted_lifecycles=260,separate_control_recipes=48,separate_control_lifecycles=96,
        lifecycles=count,**total,complete_rollback_bytes=rollback,output_files=len(current)+1,
        all_owner_blocks_consumed=True,original_report=dict(bytes=len(inp.read(execution/'report.json')),sha256=s.sha(inp.read(execution/'report.json'))),
        native_executed=False,Torch_executed=False,official_comparison_performed=False,
        full_declaration_qualified=False,inputs=inp.rows)
    s.save(a.output,result)
    print(json.dumps({k:result[k] for k in ('status','accepted_lifecycles','separate_control_lifecycles','frames','owners','snapshots','fields','relations','output_files')},sort_keys=True))
if __name__=='__main__':main()
