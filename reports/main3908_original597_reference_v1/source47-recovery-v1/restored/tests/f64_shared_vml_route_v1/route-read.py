#!/usr/bin/env python3
"""Independently replay complete recorded AD/noAD same-image forward routes.

This reader consumes every recorded request, response and whole Owner endpoint.
It keeps the original parity verdict, including an original FAIL. It neither
runs HIA/Torch nor computes mathematical expected outputs.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('gate-source','repository','observer-source','reference-source','build-report',
                 'source-package','reference-suite','native-producer','records','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    sys.path.insert(0,str(args.gate_source.resolve(strict=True)))
    import binding
    import evidence
    out=args.output.absolute();records=args.records.resolve(strict=True)
    binding.need(not out.is_relative_to(records) and not records.is_relative_to(out),'independent new reader output')
    out.mkdir(parents=True,exist_ok=False)
    attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise RuntimeError('no process during parity raw replay')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            raise RuntimeError('no Torch during parity raw replay')
    sys.addaudithook(audit)
    inputs=binding.initialize(args.observer_source)
    result=dict(schema='heptatorch.f64-shared-tanh.requires-grad-parity.raw-replay.v1',status='FAIL_INCOMPLETE',
        native_executed=False,Torch_executed=False,host_expected_values_computed=False,
        original_records_modified=False,original_parity_failure_reclassified=False)
    try:
        inputs.bind(Path(__file__).resolve());inventory=binding.census(records,inputs)
        native_raw=inputs.bind(records/'report.json');original_report=json.loads(native_raw)
        binding.need(original_report['status'] in ('PASS_REQUIRES_GRAD_FORWARD_PARITY','FAIL_REQUIRES_GRAD_FORWARD_PARITY')
            and original_report['all_inputs_unchanged'] is True and original_report['native_executed'] is True
            and original_report['Torch_executed'] is False and original_report['host_expected_values_computed'] is False
            and not original_report['structural_failures'],'entire complete real original parity execution')
        evidence.recorded_inputs(original_report,inputs)
        producer=args.native_producer.resolve(strict=True)
        binding.need(str(producer) in original_report['inputs'],'same actual complete native producer')
        probe=binding.module(producer,'f64_shared_parity_unchanged_native_producer',inputs,
            original_report['inputs'][str(producer)]['sha256'])
        context=binding.configure(args,inputs);reference=evidence.read_reference(args.reference_suite,context,inputs)
        binding.need(context['proof']==original_report['complete_build_before']==original_report['complete_build_after']
            and original_report['source_sha256']==binding.SOURCE and original_report['native_sha256']==binding.IMAGE,
            'same full paired image and complete source inverse')
        binding.need(reference['report_identity']==original_report['actual_reference'],
            'same complete fixed actual597 literal source')
        selected={324}
        for rank in range(5):
            selected.add(next(row['index'] for row in reference['report']['rows'] if row['spec']['operations']==[15]
                and len(row['spec']['shape'])==rank and row['spec']['logical_words']))
        binding.need(original_report['selected_original_case_ids']==sorted(selected)
            and [row['index'] for row in original_report['results']]==sorted(selected),
            'complete same rank0..4 and same-forward hard-case selection')
        original=context['original'];wire=original.load_wire(context['repository'],inputs.bind)
        _,Replay=context['sessions'];observed=[];totals=dict(frames=0,owner_reads=0,mapping_reads=0,checks=0)
        logical_owner_bytes=0;owner_files=0
        for saved in original_report['results']:
            index=saved['index'];directory=records/('case-%04d'%index)
            binding.need(saved==json.loads(inputs.bind(directory/'observation.json')),
                'all native per-case fields join the complete original report')
            session=Replay(context['build']/'heptatorch',wire,directory,inputs.bind)
            observer=original.Observer(session,wire,reference)
            value=probe.execute(observer,reference['report']['rows'][index])
            row=dict(index=index,result=value,
                status='PASS_BOTH_ROUTE_WORDS_EQUAL' if value['bitwise_equal'] else 'FAIL_REQUIRES_GRAD_FORWARD_PARITY',
                finish=session.finish(),frame_endpoints=session.frame_endpoints,checks=observer.checks)
            binding.need(row==saved,'entire original outputs, differences, cleanup, frames and both Owner endpoints')
            binding.need(len(row['frame_endpoints'])==row['finish']['frames'],'both full endpoints on every frame')
            owners=json.loads(inputs.bind(directory/'owners.json'));names={v['sha256']+'.owner.xz' for v in owners}
            binding.need(names=={path.name for path in directory.glob('*.owner.xz')},'all and only complete Owner archives')
            logical_owner_bytes+=sum(v['length'] for v in owners);owner_files+=len(names)
            for key in ('frames','owner_reads','mapping_reads'):totals[key]+=row['finish'][key]
            totals['checks']+=row['checks'];observed.append(row)
        qualified=all(row['result']['bitwise_equal'] for row in observed)
        binding.need((original_report['status']=='PASS_REQUIRES_GRAD_FORWARD_PARITY')==qualified,
            'original parity failure never reclassified')
        _,after=binding.admit(args.build_report,args.source_package,context['reader'],inputs)
        binding.need(after==context['proof'] and binding.census(records,inputs)==inventory,
            'all original complete source, build and raw files remain unchanged')
        inputs.recheck();binding.need(not attempts and 'torch' not in sys.modules,'reader-only process')
        result.update(status='PASS_COMPLETE_REQUIRES_GRAD_PARITY_RAW_REPLAY',
            original_native_status=original_report['status'],parity_qualified=qualified,
            selected_original_case_ids=sorted(selected),cases=len(observed),counts=totals,
            complete_native_inventory=inventory,complete_files_read=len(inventory),
            complete_owner_archives=owner_files,complete_owner_observation_bytes=logical_owner_bytes,
            every_frame_has_both_complete_Owner_endpoints=True,all_inputs_unchanged=True,
            original_report=binding.identity(native_raw),complete_build=context['proof'],
            source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,results=observed)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    result['inputs']=inputs.records;result['process_launch_attempts']=attempts
    binding.save(out/'report.json',result)
    print(json.dumps({key:result.get(key) for key in ('status','cases','parity_qualified','counts','complete_files_read','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_REQUIRES_GRAD_PARITY_RAW_REPLAY' else 1

if __name__=='__main__':raise SystemExit(main())
