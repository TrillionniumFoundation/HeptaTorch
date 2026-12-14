#!/usr/bin/env python3
"""Read every native frame/Owner and pinned-Torch byte; run neither implementation."""
import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec'), value.__dict__)
    return value


q = module(HERE.parent / 'rankn_f64_binary_v1/independent.py', 'division_byte_reader')
fixed = module(HERE.parent / 'rankn_f64_binary_v1/read_reference.py', 'division_original_custody_checks')
inputs = module(HERE / 'cases.py', 'division_complete_inputs')
collector = module(HERE / 'collect_reference.py', 'division_actual_reference_collector')
oracle = module(HERE / 'oracle.py', 'division_integer_oracle')


def reference_records(reference, wheel):
    names = {'report.json','process.json','process.stdout','process.stderr',
             'maps-before.txt','maps-after.txt','observations.jsonl.gz'}
    q.need({p.name for p in reference.iterdir()} == names, 'complete seven-file reference collection')
    raw = {name:q.read(reference / name,64 << 20) for name in names}
    report, process = (q.document(raw[name]) for name in ('report.json','process.json'))
    q.need(report['status']=='PASS_DIRECT_RANKN_F64_DIVISION_PINNED_TORCH_REFERENCE'
           and report['cases']==report['calls']==report['lifetime_cases']==588
           and report['cases_sha256']==collector.POPULATION_SHA, 'complete division reference population')
    q.need(report['torch_version']=='2.15.0+cpu'
           and report['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
           and report['cpu_capability']=='AVX2' and report['threads']==report['interop_threads']==1
           and report['python_version'].startswith('3.12.') and report['native_executed'] is False
           and report['full_pytorch_rewrite_complete'] is False,'exact reference profile')
    q.need(process['exit_code']==0 and process['stdout_EOF'] is True and process['stderr_EOF'] is True
           and raw['process.stderr']==b'' and process['child_process_id']==report['process_id']
           and process['host']==report['host'],'successful captured actual reference process')
    for stream in ('stdout','stderr'):
        data=raw['process.'+stream]
        q.need(process[stream+'_bytes']==len(data) and process[stream+'_sha256']==q.sha(data),
               'complete process '+stream)
    q.need(raw['process.stdout'].endswith(b'\n'),'final stdout newline')
    printed=[q.document(line) for line in raw['process.stdout'].splitlines()]
    q.need(printed[-1]==report,'actual final stdout equals reference report')
    q.need(printed[:-1]==[dict(stage='actual-torch-f64-division',completed=n,calls=n)
                          for n in range(28,589,28)],'every original progress record')
    expected_sources=collector.own_sources()
    q.need(report['source_files_before']==report['source_files_after']==process['source_files_before']
           ==process['source_files_after']==expected_sources,'stable exact division producer sources')
    own=report['collector_source_before']
    q.need(own==report['collector_source_after']==process['collector_source_before']
           ==process['collector_source_after'] and own['sha256']==q.sha(q.read(HERE/'collect_reference.py')),
           'complete unchanged collector source')
    official=fixed.wheel_identity(wheel)
    q.need(report['wheel_before']==report['wheel_after'],'stable actual reference wheel')
    recorded=report['wheel_before']
    q.need(recorded['wheel']['sha256']==official['sha256']
           and recorded['wheel']['bytes']==official['bytes']
           and recorded['members']==official['members'],'entire fixed wheel and exact loaded members')
    package=report['package_files_before']
    q.need(package==report['package_files_after'] and set(package)==set(official['members']),
           'stable complete three-member core identity')
    for name,item in package.items():
        wanted=official['members'][name]
        q.need(item['sha256']==wanted['sha256'] and item['bytes']==wanted['bytes'],
               'loaded installed member equals fixed official wheel: '+name)
    for which in ('before','after'):
        data=raw['maps-'+which+'.txt']
        q.need(q.sha(data)==report['maps_'+which+'_sha256'],'complete '+which+' mappings')
        fixed.check_maps(data,package)
    q.need(report['lock']['flock']=='LOCK_EX|LOCK_NB' and report['lock']['held_before_torch_import'] is True,
           'shared reference serialization')
    observations=raw['observations.jsonl.gz']
    q.need(report['observations_sha256']==q.sha(observations)
           and report['observations']['sha256']==q.sha(observations)
           and report['observations']['bytes']==len(observations),'whole compressed observations')
    rows=q.gzip_lines(observations)
    samples=inputs.cases()
    q.need(len(rows)==len(samples)==588,'complete actual observation population')
    for row,sample in zip(rows,samples):
        q.need(row['input']==sample and row['input_sha256']==inputs.digest(sample),'actual inputs in fixed order')
        initial=row['initial']
        for name in ('left','right'):
            q.need(initial[name]['snapshot']==inputs.snapshot(sample[name]),'complete unchanged input snapshot')
            identity=initial[name]['identity']
            q.need(identity['dtype']=='torch.float64' and identity['device']=='cpu'
                   and identity['requires_grad'] is False and identity['grad_fn'] is None
                   and identity['is_leaf'] is True and identity['is_view'] is False,
                   'actual ordinary noAD input')
        q.need(len(row['calls'])==1 and row['calls'][0]['action']==1
               and row['calls'][0]['operation']=='div','one literal actual true-division call')
        call=row['calls'][0]
        predicted=oracle.expected(sample)
        q.need(sample['expected']['1']==predicted,'independent rational IEEE division agrees with fixed expectations')
        q.validate_snapshot(call['snapshot'],predicted)
        identity=call['identity']
        q.need(identity['dtype']=='torch.float64' and identity['device']=='cpu'
               and identity['requires_grad'] is False and identity['grad_fn'] is None
               and identity['is_leaf'] is True and identity['is_view'] is False
               and identity['version']==0,'actual fresh noAD output')
        for name in ('left','right'):
            q.need(identity['storage_impl']!=initial[name]['identity']['storage_impl']
                   and identity['tensor_impl']!=initial[name]['identity']['tensor_impl'],
                   'independent output storage and tensor identity')
        q.need(row['after_inputs_released']=={'out_div':{k:call[k] for k in ('snapshot','identity')}},
               'all output bytes and identity survive both input releases')
        in_names={'left','left_backing'} | (set() if sample['same_handle'] else {'right','right_backing'})
        all_names=in_names | {'out_div'}
        q.need(row['weak_alive_after_inputs']=={name:name=='out_div' for name in all_names}
               and row['final_weak_alive']=={name:False for name in all_names}
               and Counter(row['collected_callbacks'])==Counter(all_names),'actual complete lifetimes')
        q.need(row['complete_lifetime'] is True and row['inputs_unchanged'] is True
               and row['actual_binary_calls']==1,'complete reference case observations')
    return report,rows


def verify(execution,build_report,reference,wheel):
    ref,actual=reference_records(reference,wheel)
    replay=module(HERE/'native_replay.py','division_complete_native_replay')
    original=replay.verify(execution,build_report)
    q.need(original['cases']==588 and original['binary_calls']==588,
           'all native traffic and physical Owner snapshots read')
    native=[q.document(line) for line in q.read(execution/'cases.jsonl').splitlines()]
    samples=inputs.cases()
    q.need(len(native)==len(actual)==len(samples)==588,'same complete input population')
    words=0
    for number,(row,other,sample) in enumerate(zip(native,actual,samples)):
        q.need(row['index']==number and row['id']==sample['id']
               and row['input_sha256']==other['input_sha256']==inputs.digest(sample),'same original inputs')
        q.need(row['operations']==1 and set(row['outputs'])=={'1'},'one complete native output')
        snapshot=row['outputs']['1']
        words+=q.validate_snapshot(snapshot,oracle.expected(sample))
        q.need(snapshot==other['calls'][0]['snapshot'],(sample['id'],'all eleven actual output fields'))
        q.need(row['inputs_unchanged'] is True and row['outputs_survive_inputs'] is True
               and row['all_owners_reclaimed'] is True,'all native lifecycle checks')
    q.need(words==8562,'complete result-word population')
    return dict(schema='heptatorch.rankn-f64-division.native-torch-comparison.v1',
                status='PASS_RANKN_F64_DIVISION_NATIVE_TORCH_COMPARISON',cases=588,calls=588,
                logical_words=words,actual_torch_comparison=True,integer_rational_oracle=True,
                complete_output_fields=['dtype','shape','strides','offset','numel','width','storage_bytes',
                                        'physical_hex','logical_hex','version','is_view'],
                original_replay=original,native_sha256=original['native_sha256'],
                reference_report_sha256=q.sha(q.read(reference/'report.json')),
                native_report_sha256=q.sha(q.read(execution/'report.json')),
                source_sha256=original['source_sha256'],native_executed=False,torch_executed=False,
                original35_qualified=False,full_pytorch_rewrite_complete=False,
                scope='CPU F64; rank0..64; same-dtype tensor/tensor true division; no AD')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('execution','build-report','reference','wheel','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    q.need(__debug__ and not args.output.exists(),'assertions enabled and fresh output')
    result=verify(args.execution,args.build_report,args.reference,args.wheel)
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    main()
