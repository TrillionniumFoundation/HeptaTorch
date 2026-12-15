#!/usr/bin/env python3
"""Replay every retained frame and whole Owner without launching the application."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
def load(name):
    s=importlib.util.spec_from_file_location('diagonal_pure_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','source-package','build-report','execution','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True);a=p.parse_args()
    s=load('support');core=load('native_core');root=a.repository.resolve(strict=True);package=a.source_package.resolve(strict=True)
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'literal pure Python flags')
    inp,lock=s.sources(root,package,a.source_lock_sha256)
    execution=a.execution.resolve(strict=True);report=json.loads(inp.read(execution/'report.json'))
    original_inputs=json.loads(inp.read(execution/'inputs.json'))
    inventory=json.loads(inp.read(execution/'records.json'))
    s.need(inventory['schema']=='heptatorch.complete-native-output-inventory.v1','complete original output census schema')
    current=s.census(execution);current.pop('records.json')
    s.need(current==inventory['files'],'complete unaliased output population and all raw bytes/modes')
    for rel,fact in current.items():inp.read(execution/rel,fact)
    s.need(original_inputs['source_lock_sha256']==a.source_lock_sha256 and original_inputs['native']==s.NATIVE,'executed source and image binding')
    binder,bound=s.admit(root,package,a.build_report.resolve(strict=True),a.build_report.resolve(strict=True).parent/'heptatorch')
    s.need(original_inputs['build']==report['build']==bound,'whole original own-cold admission')
    for path,fact in original_inputs['source_inputs'].items():
        inp.read(path,fact)
    old=s.module(root/'tests/rankn_shape_views/native_replay.py','diagonal_original_independent_wire_decoder')
    observer=s.module(root/'tests/rankn_views/observer.py','diagonal_original_pure_whole_owner')
    storage=s.module(root/'tests/rankn_views/owner_cas.py','diagonal_original_pure_cas')
    cas=storage.Reader(execution/'owner-cas')
    records=[json.loads(line) for line in inp.read(execution/'cases.jsonl').decode().splitlines()]
    samples=core.cases.cases()[:original_inputs['cases']]
    s.need(core.cases.digest(core.cases.cases())==original_inputs['plan_sha256']==report['plan_sha256'],'entire fixed132 plan')
    s.need(len(records)==2*len(samples)==len(report['sessions']),'one complete row and process per release order')
    class ReplayRun:
        def __init__(self,session):
            self.session=session;self.observer=observer
            self.wire=types.SimpleNamespace(Payload=old.Payload,reference=old.ref)
        def call(self,commands,*,label,error=0):return self.session.call(commands,label,error)
        def owner(self,label):
            row,raw=self.session.owner(label);return dict(bytes=raw,pointer=row['pointer'],length=row['length'],live=row['live'])
    count=frames=owners=rollback=0
    for index,sample in enumerate(samples):
        for order in core.cases.RELEASE_ORDERS:
            name=f'case-{index:03d}-{order}'
            session=old.Session(execution/name,bound,cas,observer,report['sessions'][count])
            actual=core.execute(ReplayRun(session),sample,order);actual.update(index=index,session=name)
            s.need(actual==records[count],'entire case record reconstructed from original traffic and Owner')
            session.finish();expected_counts=core.cases.counts(sample)
            s.need(session.at==expected_counts['frames'] and session.owner_at==expected_counts['owners'],'all finite frame and Owner denominators')
            frames+=session.at;owners+=session.owner_at;rollback+=session.rollback_bytes;count+=1
    present_owners={p.stem for p in (execution/'owner-cas/owners').iterdir()}
    present_blocks={p.name[:-3] for p in (execution/'owner-cas/blocks').iterdir()}
    s.need(present_owners==cas.used_owners and present_blocks==cas.used_blocks,'every whole Owner and every raw block consumed')
    s.need(frames==report['frames'] and owners==report['owners'] and count==report['lifecycles']
           and report['snapshots']==count*8 and report['fields']==count*136,'whole original report counters')
    s.need(binder.bind_build(a.build_report.resolve(strict=True),a.build_report.resolve(strict=True).parent/'heptatorch')==bound,'complete cold unchanged after pure reading')
    inp.recheck()
    result=dict(schema='heptatorch.diagonal-backward60005.pure.v1',status='PASS_COMPLETE_RETAINED_NATIVE_REPLAY',
        recipes=len(samples),lifecycles=count,frames=frames,owners=owners,snapshots=count*8,fields=count*136,
        complete_rollback_bytes=rollback,output_files=len(current)+1,all_owner_blocks_consumed=True,
        original_report=dict(bytes=len(inp.read(execution/'report.json')),sha256=s.sha(inp.read(execution/'report.json'))),
        native_executed=False,Torch_executed=False,official_comparison_performed=False,inputs=inp.rows)
    s.save(a.output,result)
    print(json.dumps({k:result[k] for k in ('status','recipes','lifecycles','frames','owners','snapshots','fields','output_files')},sort_keys=True))

if __name__=='__main__':main()

