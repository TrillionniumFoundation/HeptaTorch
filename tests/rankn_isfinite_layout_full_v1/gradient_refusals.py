#!/usr/bin/env python3
"""Replay all ten actual F32 graph inputs and retain the old classification refusals."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

s=load(ROOT/'tests/rankn_index_views/support.py','finite_ad_support')
binding=load(HERE/'binding.py','finite_ad_binding')
reference=load(HERE/'reference.py','finite_ad_reference')
FROZEN={
 'tests/rankn_mixed_compare_v1/gradient.py':'68c38f9c0c9cfdcc4e70ec641f8ee132ed4e157e8b591ef090bffbb1ae0685c4',
 'tests/rankn_mixed_compare_v1/observer.py':'6f9d08d103ba8e7efb5916dba1a1212b7ec284b6383ef4e49815460196a634f1',
 'tests/differentiable_view_native_review/native_observer_direct02.py':'1e9c197867cab126ec6022e4316505288ab79e63cccc95fc9ecec02f8c884814',
 'tests/rankn_logical_binary_v1/binding.py':'ad7c3b7b8c98dca38d4e8b58f1d61652ac6a88afdd7dfc1715d6b56e84dcc06f',
}
for path,digest in FROZEN.items():s.need(s.sha((ROOT/path).read_bytes())==digest,'whole frozen graph helper')
graph=load(ROOT/'tests/rankn_mixed_compare_v1/gradient.py','finite_ad_existing_graph_helpers')
union=graph.observer
legacy=load(ROOT/'tests/differentiable_view_native_review/native_observer_direct02.py','finite_ad_legacy_physical_reader')
old_binding=load(ROOT/'tests/rankn_logical_binary_v1/binding.py','finite_ad_baseline_binding')

def snapshot_recipe(snapshot):
    return dict(dtype=0,shape=snapshot['shape'],strides=snapshot['strides'],offset=snapshot['offset'],
        storage_elements=snapshot['storage_bytes']//4,physical_hex=snapshot['physical_hex'])

def lowrank_state(run,handle,expected,raw,label):
    # This is the complete inherited physical legacy decoder. It is kept separate
    # from the high-rank union decoder, whose domain excludes low-rank AD views.
    m=legacy.Memory(raw);node=m.node(m.public_node(handle));value=m.tensor(m.public_node(handle))
    snap,ident=expected['snapshot'],expected['identity']
    fields={'dtype':'dtype','width':'element_size','shape':'shape','strides':'strides','numel':'numel','offset':'storage_offset_elements',
            'storage_bytes':'storage_bytes','physical_hex':'storage_bytes_hex','logical_hex':'logical_bytes_hex','version':'version','is_view':'is_view'}
    for a,b in fields.items():s.need(snap[a]==value[b],('complete original legacy physical observation',label,a))
    s.need(value['requires_grad'] is ident['requires_grad'] and value['is_leaf'] is ident['is_leaf'] and value['is_view'] is ident['is_view'],'actual legacy graph structural state')
    if ident['grad_fn']=='CloneBackward0':s.need(node[5]==17,'actual original clone operation history')
    if ident['grad_fn'] is not None:s.need(node[5]>0,'actual retained legacy graph edge')
    replies=run.call([(13,handle),(96,handle,0),(98,handle,0,snap['numel'])],label=label+'/legacy-read',readonly=True)
    rank=len(snap['shape'])
    words=(rank,snap['numel'],int(ident['requires_grad']),*snap['shape'],*([0]*(4-rank)),*snap['strides'],*([0]*(4-rank)),
           value['native_storage_id'],value['native_version_id'],snap['version'],snap['offset']*4,snap['storage_bytes'])
    s.need(replies[0]['payload']==struct.pack('<16Q',*words),'whole old public metadata matches actual bytes and resource identities')
    s.need(replies[1]['payload']==struct.pack('<4Q',0,4,node[40],int(ident['is_leaf'])),'complete old dtype/incarnation/leaf metadata')
    s.need(replies[2]['payload'].hex()==snap['logical_hex'],'complete old public logical bytes')
    return value

def execute(run,sample):
    name=sample['id'];input_state=sample['input'];rank=len(input_state['snapshot']['shape'])
    mode='clone' if input_state['identity']['grad_fn']=='CloneBackward0' else 'view' if input_state['identity']['is_view'] else 'leaf'
    root_state=sample['tracked'][1] if mode!='leaf' else input_state
    recipe=snapshot_recipe(root_state['snapshot'])
    replies=run.call([s.create(run.wire,recipe),(147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=name+'/factory')
    root=source=replies[0]['value'];owned=[root];states={root:root_state};inline={}
    raw=run.owner(name+'/factory-owner')['bytes'];plain=run.observer.Memory(raw)
    expected_factory=dict(root_state['snapshot'],is_view=False)
    factory=s.observed_tensor(plain,root,expected_factory,replies[1],replies[2],is_view=False,base_handle=0)
    plain.population(owned,owned)
    expected=copy.deepcopy(run.observer.source_witness(plain,root));words=list(expected['node']);words[4]=1;expected['node']=tuple(words)
    run.call([(202,1,1,root)],label=name+'/requires-grad')
    raw=run.owner(name+'/leaf-owner')['bytes'];s.need(run.observer.source_witness(run.observer.Memory(raw),root)==expected,'only the complete leaf requires-grad word changed')
    if rank<=4:inline[root]=dict(witness=expected,tensor=factory)
    current=union.Memory(raw,inline);current.population(owned,owned)
    replies=run.call([(147,1,2,root),(147,1,3,root)],label=name+'/leaf-read',readonly=True)
    graph.checked_input(current,root,root_state,*replies)
    lower_graph=rank<=4 and mode!='leaf'
    if mode!='leaf':
        view_state=sample['tracked'][2] if mode=='clone' else input_state
        view_snapshot=view_state['snapshot']
        if rank<=4:
            cfg=struct.pack('<10Q',rank,*view_snapshot['shape'],*([0]*(4-rank)),*view_snapshot['strides'],*([0]*(4-rank)),view_snapshot['offset'])
            record=run.call([(111,root,run.wire.Payload(cfg),80)],label=name+'/legacy-view')[0]
        else:
            geometry=dict(shape=view_snapshot['shape'],strides=view_snapshot['strides'],offset=view_snapshot['offset'],storage_elements=factory['storage_bytes']//4)
            record=run.call([graph.view_command(run.wire,root,geometry)],label=name+'/rankn-view')[0]
        source=record['value'];owned.append(source);states[source]=view_state
        if mode=='clone':
            record=run.call([(18,source)] if rank<=4 else [(60020,1,1,source,0,0,0,0)],label=name+'/clone')[0]
            source=record['value'];owned.append(source);states[source]=input_state
    raw=run.owner(name+'/ready')['bytes'];plain=run.observer.Memory(raw)
    s.need(set(plain.owned_tokens())==set(owned),'complete live Tensor row census')
    if lower_graph:
        for h,state in states.items():lowrank_state(run,h,state,raw,name+f'/handle-{h}')
        decoder='complete original legacy physical reader plus live-row census/native audit/all-84-word source witnesses'
    else:
        current=union.Memory(raw,inline);current.population(owned,owned)
        for h,state in states.items():
            replies=run.call([(147,1,2,h),(147,1,3,h)],label=name+f'/handle-{h}-read',readonly=True)
            graph.checked_input(current,h,state,*replies)
        decoder='complete original noAD/clone union with complete global census'
    audit=run.call([(53,)],label=name+'/complete-native-audit',readonly=True)
    s.need(audit[0]['value']==1,'native whole resource/graph audit')
    witnesses={h:run.observer.source_witness(plain,h) for h in owned}
    for action in (1,2,3):run.call([(173,1,action,source,0,0,0,0)],label=name+f'/existing-classification-refusal-{action}',error=7)
    after_raw=run.owner(name+'/after-refusals')['bytes'];after=run.observer.Memory(after_raw)
    s.need(set(after.owned_tokens())==set(owned),'no refused operation publishes a Tensor')
    for h,witness in witnesses.items():s.need(run.observer.source_witness(after,h)==witness,'all graph input/Storage/Version/84 descriptor bytes unchanged')
    if not lower_graph:union.Memory(after_raw,inline).population(owned,owned)
    run.call([(41,h) if rank<=4 else (147,1,5,h) for h in reversed(owned)],label=name+'/release-complete-graph')
    run.observer.Memory(run.owner(name+'/reclaimed')['bytes']).population([],[])
    return dict(id=name,status='PASS',rank=rank,mode=mode,classification_refusals=3,exact_status=7,
        actual_reference_graph_preserved=True,source_graph_decoder=decoder,all_refusal_owner_bytes_identical=True,
        all_source_witnesses_unchanged=True,complete_graph_reclaimed=True,end_frame=run.session.frames)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['baseline-build','repaired-build','parent-source','reference','output']:p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();s.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated native-only graph refusal producer')
    out=a.output.resolve();out.mkdir(exist_ok=False);s.need(shutil.disk_usage(out).free>=710*(1<<20),'complete graph-control budget/reserve')
    s.pin_helpers();numerical,samples,refproof=reference.read(a.reference)
    paths={Path(__file__).resolve(),HERE/'binding.py',HERE/'reference.py',Path(s.__file__).resolve(),*[ROOT/n for n in FROZEN],*binding.source_paths(),*old_binding.source_paths(),*union.source_paths(),*[ROOT/n for n in s.PINS],ROOT/'tests/rankn_mixed_compare_v1/native.py',ROOT/'tests/rankn_mixed_compare_v1/cases.py'}
    pins={str(x):reference.identity(x) for x in sorted(paths)}
    for x in paths:
        q=out/'producer'/x.relative_to(ROOT);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(x.read_bytes())
    wire=s.load('tests/differentiable_view_native_review/protocol.py','finite_ad_wire')
    observer=s.load('tests/rankn_views/observer.py','finite_ad_plain_reader')
    cas_module=s.load('tests/rankn_views/owner_cas.py','finite_ad_cas')
    cas=cas_module.Writer(out/'cas');reports={};active=None
    try:
        for name,build in [('baseline2544',a.baseline_build),('repaired2547',a.repaired_build)]:
            binary=build/'native/heptatorch'
            proof=old_binding.bind(build/'native/build.json',binary,binding.PARENT,build/'mixed_compare/aggregate.hepta') if name=='baseline2544' else binding.bind(binary,build/'native/build.json',a.parent_source)
            active=s.Run(binary.resolve(),out/name,cas,wire,observer);active.call([],label='initialize');results=[]
            for sample in samples:results.append(execute(active,sample))
            termination=active.finish();active=None
            s.need(len(results)==10 and sum(x['classification_refusals'] for x in results)==30,'all ten actual graph inputs and three old refusals')
            reports[name]=dict(status='PASS_UNCHANGED_EXISTING_GRADIENT_REFUSALS',binding=proof,cases=results,session=termination)
        s.need(pins=={str(x):reference.identity(x) for x in sorted(paths)} and reference.read(a.reference)[2]==refproof,'complete producers and actual reference unchanged')
        report=dict(schema='heptatorch.isfinite-layout.paired-gradient-refusals.v1',status='PASS_ALL_TEN_GRAPH_INPUTS_RETAIN_ORIGINAL_REFUSALS',
            actual_cases_per_image=10,actual_refusals_per_image=30,all_actual_refusals=60,results=reports,cas=cas.report(),sources=pins,
            reference=refproof,inline_leaf_cases_per_image=2,high_rank_cases_per_image=6,legacy_rank4_graph_cases_per_image=2,
            original_numeric_classification_domain_not_expanded=True,torch_executed_here=False,qualification_transferred=False)
        s.save(out/'report.json',report)
    except BaseException:
        if active:active.failure()
        s.save(out/'failure.json',dict(status='FAIL_RETAINED_GRAPH_REFUSAL_ATTEMPT',traceback=traceback.format_exc(),completed=reports,cas=cas.report()));raise
    print(json.dumps({k:report[k] for k in ['status','actual_cases_per_image','actual_refusals_per_image','all_actual_refusals']},sort_keys=True))

if __name__=='__main__':main()
