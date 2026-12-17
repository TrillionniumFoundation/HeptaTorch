#!/usr/bin/env python3
"""Execute all 262 existing noAD inputs, exact layouts and full Owner lifetimes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

s=module(ROOT/'tests/rankn_index_views/support.py','finite_full_original_support')
s.need(s.sha(Path(s.__file__).read_bytes())=='5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c','complete unchanged support')
binding=module(HERE/'binding.py','finite_full_binding')
reference=module(HERE/'reference.py','finite_full_reference')
OPCODES={0:173,4:174,5:179,6:180}

def source_paths():
    return sorted({Path(__file__).resolve(),HERE/'reference.py',Path(s.__file__).resolve(),*binding.source_paths(),*[ROOT/p for p in s.PINS]})

def allocation(root):
    seen=set();total=0
    for p in root.rglob('*'):
        if p.is_file():
            st=p.stat();key=(st.st_dev,st.st_ino)
            if key not in seen:seen.add(key);total+=st.st_blocks*512
    return total

def check_resources(output):
    free=shutil.disk_usage(output).free;tmp=shutil.disk_usage('/tmp').free;used=allocation(output)
    s.need(free>=700*(1<<20) and tmp>=700*(1<<20) and used<=100*(1<<20),'full native resource budget and reserve')
    return dict(output_free_bytes=free,tmp_free_bytes=tmp,allocated_bytes=used)

def command(source,dtype,action):return (OPCODES[dtype],1,action,source,0,0,0,0)

def execute(run,sample,index):
    name=sample['id'];expected_input=sample['input']['snapshot'];dtype=sample['dtype']
    recipe=dict(dtype=dtype,shape=expected_input['shape'],strides=expected_input['strides'],offset=expected_input['offset'],
                storage_elements=expected_input['storage_bytes']//expected_input['width'],physical_hex=expected_input['physical_hex'])
    replies=run.call([s.create(run.wire,recipe),(147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=name+'/create')
    source=replies[0]['value'];memory=run.observer.Memory(run.owner(name+'/created')['bytes']);memory.population([source],[source])
    input_tensor=s.observed_tensor(memory,source,expected_input,replies[1],replies[2],is_view=False,base_handle=0)
    witnesses={source:run.observer.source_witness(memory,source)};live=[source];outputs=[];tensors=[input_tensor]
    for action,expected in sample['results'].items():
        replies=run.call([command(source,dtype,action),(147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=name+f'/action{action}')
        result=replies[0]['value'];s.need(result not in live,'fresh distinct output handle')
        after=run.observer.Memory(run.owner(name+f'/action{action}-owner')['bytes']);after.population([*live,result],[*live,result])
        actual=s.observed_tensor(after,result,expected,replies[1],replies[2],is_view=False,base_handle=0)
        s.need(actual['dtype']==1 and not actual['requires_grad'],'literal fresh Bool/noAD result')
        s.need(all(actual['storage']!=x['storage'] and actual['version_handle']!=x['version_handle'] for x in tensors),'every input/output Storage and Version independent')
        for handle,witness in witnesses.items():s.need(run.observer.source_witness(after,handle)==witness,'every previous source/output descriptor and resource byte unchanged')
        live.append(result);outputs.append(result);tensors.append(actual);witnesses[result]=run.observer.source_witness(after,result);memory=after
    # The first valid output in this failed transaction must be fully rolled back.
    run.call([command(source,dtype,3),command(source,dtype,7)],label=name+'/late-output-then-bad-action',error=7)
    after=run.observer.Memory(run.owner(name+'/after-late-rollback')['bytes']);after.population(live,live)
    for h,w in witnesses.items():s.need(run.observer.source_witness(after,h)==w,'all exact witnesses after late transaction rollback')
    run.call([(147,1,5,source)],label=name+'/release-input')
    survived=run.observer.Memory(run.owner(name+'/results-survive-input')['bytes']);survived.population(outputs,outputs)
    replies=run.call([c for h in outputs for c in [(147,1,2,h),(147,1,3,h)]],label=name+'/read-results-after-input-release',readonly=True)
    for number,(h,expected) in enumerate(zip(outputs,sample['results'].values())):
        s.observed_tensor(survived,h,expected,replies[2*number],replies[2*number+1],is_view=False,base_handle=0)
        s.need(run.observer.source_witness(survived,h)==witnesses[h],'complete output survives source release unchanged')
    run.call([command(source,dtype,3)],label=name+'/stale-source-refusal',error=1)
    run.call([(147,1,5,h) for h in outputs],label=name+'/release-results')
    run.observer.Memory(run.owner(name+'/complete-reclamation')['bytes']).population([],[])
    return dict(index=index,id=name,status='PASS',numerical_calls=3,compared_elements=sum(x['numel'] for x in sample['results'].values()),
        actual_layout_and_physical_bytes=True,complete_population_and_84words=True,independent_Storage_and_Version=True,
        all_previous_witnesses_unchanged=True,outputs_survive_input=True,late_output_transaction_rollbacks=1,stale_rollbacks=1,
        readonly_whole_owner_checks=1,all_owners_reclaimed=True,end_frame=run.session.frames)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['binary','build-report','parent-source','reference','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();s.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated native-only producer')
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    initial=check_resources(output);s.need(initial['output_free_bytes']>=800*(1<<20),'startup reserve plus entire authorized output budget')
    s.pin_helpers();paths=source_paths();pins={str(x):reference.identity(x) for x in paths}
    numerical,gradient,refproof=reference.read(a.reference)
    proof=binding.bind(a.binary,a.build_report,a.parent_source)
    for x in paths:
        q=output/'producer'/x.relative_to(ROOT);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(x.read_bytes())
    s.save(output/'reference-readback.json',refproof);s.save(output/'gradient-reference-retained.json',gradient)
    s.save(output/'inputs.json',dict(sources=pins,binding=proof,initial_resources=initial))
    wire=s.load('tests/differentiable_view_native_review/protocol.py','finite_full_wire')
    observer=s.load('tests/rankn_views/observer.py','finite_full_owner')
    cas_module=s.load('tests/rankn_views/owner_cas.py','finite_full_cas')
    cas=cas_module.Writer(output/'cas');results=[];sessions=[];samples=[];active=None;started=time.monotonic()
    report=dict(schema='heptatorch.isfinite-layout.full-noAD-native.v1',status='RUNNING',source_sha256=binding.SOURCE,native_sha256=binding.NATIVE)
    try:
        for index,sample in enumerate(numerical):
            if index%32==0:
                if active:sessions.append(active.finish());active=None
                active=s.Run(a.binary.resolve(),output/f'session-{index//32:03d}',cas,wire,observer)
                active.call([],label='initialize')
            result=execute(active,sample,index);results.append(result)
            with (output/'cases.jsonl').open('a') as f:f.write(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
            resources=check_resources(output);resources['completed_cases']=len(results);samples.append(resources)
        if active:sessions.append(active.finish());active=None
        s.need(len(results)==262 and sum(x['numerical_calls'] for x in results)==786 and [x['id'] for x in results]==refproof['numerical_order'],'entire fixed noAD population in original order')
        s.need(binding.bind(a.binary,a.build_report,a.parent_source)==proof,'complete native build and source inverse unchanged after execution')
        s.need(reference.read(a.reference)[2]==refproof and pins=={str(x):reference.identity(x) for x in paths},'whole actual reference and every producer unchanged')
        report.update(status='PASS_COMPLETE_262_INPUT_786_CALL_NATIVE_POPULATION',cases=262,numerical_calls=786,
            compared_elements=sum(x['compared_elements'] for x in results),late_output_transaction_rollbacks=262,stale_rollbacks=262,
            complete_readonly_owner_checks=262,sessions=sessions,cas=cas.report(),reference=refproof,binding=proof,
            all_raw_owners_and_streams_retained=True,all_actual_snapshots_compared=True,gradient_reference_inputs_retained=10,
            gradient_refusal_controls_pending=True,torch_executed_here=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
    except BaseException:
        if active:active.failure()
        report.update(status='FAIL_RETAINED_FULL_GATE_ATTEMPT',completed_cases=len(results),traceback=traceback.format_exc(),sessions=sessions,cas=cas.report());raise
    finally:
        report['elapsed_seconds']=time.monotonic()-started
        s.save(output/'resource-samples.json',samples);s.save(output/'report.json',report)
    print(json.dumps({k:report[k] for k in ['status','cases','numerical_calls','compared_elements','late_output_transaction_rollbacks','stale_rollbacks','elapsed_seconds']},sort_keys=True))

if __name__=='__main__':main()
