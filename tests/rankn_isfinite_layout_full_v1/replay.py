#!/usr/bin/env python3
"""Replay all native wire/Owner bytes through unchanged complete predicates."""
import argparse
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

native=load(HERE/'run.py','finite_replay_complete_native_controller')
gradient=load(HERE/'gradient_refusals_v2.py','finite_replay_complete_gradient_controller')
s=native.s
s.need(s.sha((ROOT/'tests/rankn_views/controls_replay.py').read_bytes())=='e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd','complete unchanged independent wire/Owner replay source')
wire=load(ROOT/'tests/rankn_views/controls_replay.py','finite_replay_independent_complete_wire')
observer=s.load('tests/rankn_views/observer.py','finite_replay_complete_owner')
storage=s.load('tests/rankn_views/owner_cas.py','finite_replay_complete_cas')

class Position:
    def __init__(self,session):self.session=session
    @property
    def frames(self):return self.session.at

class RetainedRun:
    def __init__(self,session):
        self.recorded=session;self.session=Position(session)
        self.wire=SimpleNamespace(Payload=wire.Payload,reference=wire.ref)
        self.observer=observer
    def call(self,commands,*,label,error=0,readonly=False):return self.recorded.call(commands,label,error,readonly)
    def owner(self,label):
        row,raw=self.recorded.owner(label)
        return dict(bytes=raw,pointer=row['pointer'],length=row['length'],live=row['live'])

def document(path):return json.loads(wire.read(path))
def verify_sources(execution,pins):
    for path,identity in pins.items():
        p=Path(path);saved=execution/'producer'/p.relative_to(ROOT)
        s.need(saved.read_bytes()==p.read_bytes() and native.reference.identity(p)==identity,'whole captured/current executed source '+path)

def finish_cas(root,cas,expected,counts):
    s.need({p.stem for p in (root/'owners').iterdir()}==cas.used_owners and {p.stem for p in (root/'blocks').iterdir()}==cas.used_blocks,'all retained full Owner objects and blocks consumed')
    s.need(expected['unique_owners']==len(cas.used_owners) and expected['unique_blocks']==len(cas.used_blocks),'whole physical evidence object census')
    s.need(expected['actual_observations']==counts['owners'] and expected['cumulative_raw_bytes']==counts['bytes'],'all actual physical Owner byte observations')

def add_session(counts,session):
    session.finish();counts['sessions']+=1;counts['frames']+=session.at;counts['owners']+=session.owner_at
    counts['bytes']+=session.observed_bytes;counts['rollback_bytes']+=session.rollback;counts['readonly_bytes']+=session.readonly

def empty_counts():return dict(sessions=0,frames=0,owners=0,bytes=0,rollback_bytes=0,readonly_bytes=0)

def replay_numerical(execution,args):
    report=document(execution/'report.json');inputs=document(execution/'inputs.json');verify_sources(execution,inputs['sources'])
    bound=native.binding.bind(args.repaired_build/'native/heptatorch',args.repaired_build/'native/build.json',args.parent_source)
    s.need(report['status']=='PASS_COMPLETE_262_INPUT_786_CALL_NATIVE_POPULATION' and report['binding']==inputs['binding']==bound,'exact complete numerical execution binding')
    samples,unused,proof=native.reference.read(args.reference);s.need(proof==report['reference'],'complete literal actual reference')
    saved=[json.loads(x) for x in (execution/'cases.jsonl').read_text().splitlines()]
    s.need(len(saved)==len(samples)==262 and len(report['sessions'])==9,'entire original population')
    cas=storage.Reader(execution/'cas');counts=empty_counts();session=None
    for i,sample in enumerate(samples):
        if i%32==0:
            if session:add_session(counts,session)
            path=execution/f'session-{i//32:03d}'
            session=wire.Session(path,bound['native'],observer,cas,dict(report['sessions'][i//32],name=path.name))
            session.call([],'initialize')
        actual=native.execute(RetainedRun(session),sample,i)
        s.need(actual==saved[i],'all original numerical/lifetime/rollback predicates re-executed on recorded wire and full Owner bytes')
    if session:add_session(counts,session)
    s.need(counts['frames']==2367 and counts['owners']==3406 and counts['sessions']==9,'entire unchanged numerical frame/Owner population')
    finish_cas(execution/'cas',cas,report['cas'],counts)
    return dict(status='PASS_COMPLETE_786_CALL_PHYSICAL_REPLAY',cases=262,numerical_calls=786,counts=counts,
        all_original_requests_responses_and_owners_consumed=True,original_numerical_and_Owner_functions_unchanged=True,
        independent_wire_decoder=True,second_independent_numerical_oracle=False)

def replay_gradient(execution,args):
    report=document(execution/'report.json');verify_sources(execution,report['sources'])
    s.need(report['status']=='PASS_ALL_TEN_GRAPH_INPUTS_RETAIN_ORIGINAL_REFUSALS','complete actual graph-refusal execution')
    unused,samples,proof=native.reference.read(args.reference);s.need(proof==report['reference'],'entire original actual gradient population')
    cas=storage.Reader(execution/'cas');counts=empty_counts()
    for name,build in [('baseline2544',args.baseline_build),('repaired2547',args.repaired_build)]:
        record=report['results'][name]
        if name=='baseline2544':
            bound=gradient.old_binding.bind(build/'native/build.json',build/'native/heptatorch',native.binding.PARENT,build/'mixed_compare/aggregate.hepta')
            reader_bound=bound
        else:
            bound=native.binding.bind(build/'native/heptatorch',build/'native/build.json',args.parent_source);reader_bound=bound['native']
        s.need(bound==record['binding'],'entire actual baseline/repaired build')
        path=execution/name;session=wire.Session(path,reader_bound,observer,cas,dict(record['session'],name=name));session.call([],'initialize')
        for sample,expected in zip(samples,record['cases']):
            actual=gradient.execute(RetainedRun(session),sample);s.need(actual==expected,'all original graph/physical/refusal predicates')
        s.need(len(samples)==len(record['cases'])==10,'entire exact graph population')
        add_session(counts,session)
    finish_cas(execution/'cas',cas,report['cas'],counts)
    return dict(status='PASS_COMPLETE_60_REFUSAL_PHYSICAL_REPLAY',actual_graph_cases_per_image=10,total_refusals=60,counts=counts,
        all_original_requests_responses_and_owners_consumed=True,independent_wire_decoder=True,
        exact_legacy_header_inverse=gradient.legacy.DERIVATION)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['execution','gradient-execution','reference','baseline-build','repaired-build','parent-source','output']:p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    own=[Path(__file__).resolve(),ROOT/'tests/rankn_views/controls_replay.py',*native.source_paths(),HERE/'gradient_refusals_v2.py',HERE/'legacy_observer.py']
    pins={str(x):native.reference.identity(x) for x in own}
    result=dict(schema='heptatorch.isfinite-layout.complete-native-and-gradient-replay.v1',status='PASS_COMPLETE_LITERAL_PHYSICAL_REPLAY',
        numerical=replay_numerical(args.execution,args),gradient=replay_gradient(args.gradient_execution,args),reader_sources=pins,
        native_executed=False,torch_executed=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
    s.need(pins=={str(x):native.reference.identity(x) for x in own},'whole replay sources unchanged')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','numerical','gradient']},sort_keys=True))

if __name__=='__main__':main()
