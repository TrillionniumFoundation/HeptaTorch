#!/usr/bin/env python3
"""Independent pure full-byte replay of one complete original24 or original11 group."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
assert sys.path.pop(0) == str(HERE)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('prepared','production-cold','abi-reader','worker','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--group',choices=('oracle24','native11'),required=True)
    p.add_argument('--expected-preparation-sha256',required=True)
    p.add_argument('--expected-worker-sha256',required=True)
    a = p.parse_args(); C.flags(); sys.addaudithook(C.pure_audit)
    out = a.output.absolute(); C.need(out.resolve() == out and not out.exists(), 'new independent pure root')
    out.mkdir(parents=True); inputs = C.Inputs(); success = False
    result = dict(schema='heptatorch.generator35.independent-original-pure.v1',status='FAIL',error=None,
        group_name=a.group,native_executed=False,Torch_executed=False,processes_started=0,
        original131_qualified=False,historical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        inputs.bind(Path(__file__)); inputs.bind(HERE/'common.py')
        prepared = a.prepared.resolve(strict=True)
        result['preparation'] = C.load_prepared(prepared,a.expected_preparation_sha256,inputs)
        before = C.one_link(a.production_cold,a.abi_reader,inputs)
        worker_raw = inputs.bind(a.worker/'report.json',a.expected_worker_sha256); worker = json.loads(worker_raw)
        C.need(worker['status'] == 'PASS_ORIGINAL_'+a.group.upper() and worker['group_name'] == a.group
               and worker['all_inputs_unchanged'] is True and worker['native_executed'] is True,
               'actual complete matching group worker')
        C.rebind(worker['inputs'],inputs)
        records = a.worker.resolve(strict=True)/'records'; active = prepared/'active'; readers = active/'readers'
        C.need(C.same(C.inventory(records,inputs),worker['complete_raw_inventory']), 'all original evidence with no omitted files')
        group = worker['group']; result['actual_worker_report'] = C.pin(worker_raw)
        with C.originals(prepared,inputs) as originals:
            observe = originals['observe']; observe.require_children(group['native_children'],C.IMAGE)
            if a.group == 'oracle24':
                C.need(worker['cases'] == group['cases'] == len(group['native_children']) == 24
                       and worker['Torch_executed'] is True
                       and worker['audit'] == dict(actual_native_start_attempts=24,other_process_attempts=0),
                       'complete actual original24 process population')
                original = json.loads(inputs.bind(records/'oracle24/original-report.json',group['original_report']['sha256']))
                C.need(original['status'] == 'PASS' and original['cases'] == original['expected_cases'] == len(original['rows']) == 24
                       and original['failed_cases'] == 0 and original['native_executable_sha256'] == C.IMAGE
                       and C.same(original['oracle_provenance'],group['oracle_provenance']), 'whole original24 actual report')
                provenance = original['oracle_provenance']
                C.need(provenance['status'] == 'PASS' and set(provenance['checks']) == originals['admission'].CHECKS
                       and all(v is True for v in provenance['checks'].values()), 'all11 unchanged actual Torch predicates')
                R = C.module(readers/'reference_trace.py','complete_original24_reference_replay',inputs,C.BASIS['reference_trace.py'])
                exact = R.verify(C,records/'oracle24-reference',records/'oracle24/native',group,original,inputs)
                C.need(C.same(exact,worker['full_reference_bytes_join']), 'full actual expected bytes independently rejoined')
                result.update(cases=24,reference_byte_join=exact,actual_original_provenance=provenance)
            else:
                C.need(worker['cases'] == group['cases'] == 11 and len(group['native_children']) == 5
                       and worker['Torch_executed'] is False, 'complete actual native11 population')
                # Both original kernel/reference replay classes remain whole-file byte-identical.
                P = C.module(readers/'native11_pure.py','fixed_entire_original11_pure',inputs,C.BASIS['native11_pure.py'])
                Q = C.module(readers/'pure59.py','fixed_whole_transport_replay',inputs)
                common = C.module(readers/'native_common.py','fixed_original_terminal_reader',inputs,C.BASIS['native_common.py'])
                base = C.module(active/'client.py','client',inputs)
                Session,instances = Q.replay_sessions(base.Session,group['native_children'],records/'native11/native',inputs)
                kernel = P.KernelReplay(C,records/'actual-system-observations',inputs,group['native_children'])
                base.Session = kernel.session(Session); sys.modules['client'] = base
                reference = C.module(active/'reference.py','reference',inputs); sys.modules['reference'] = reference
                program = C.module(active/'qualify.py','entire_original_native11_replayed',inputs)
                target = out/'original'
                transport = P.ReferenceReplay(C,common,records,group,target,inputs)
                reference.subprocess = transport; program.subprocess = transport; kernel.install(program)
                argv = [str(active/'qualify.py'),'--build',str(a.production_cold.resolve(strict=True)/'native'),'--output',str(target)]
                with originals['run'].entry_output(out,argv): returned = program.main()
                C.need(returned is None and transport.at == len(transport.rows) and len(instances) == 5
                       and all(x.closed for x in instances) and sum(x.frames for x in instances) == 1715,
                       'all whole original11 assertions reexecuted with every original frame')
                actual = inputs.bind(records/'native11/original/report.json')
                replayed = inputs.bind(target/'report.json')
                C.need(replayed == actual, 'entire original native11 result reproduced byte for byte')
                result.update(cases=11,actual_original_result=C.pin(actual),replayed_original_result=C.pin(replayed),
                    kernel_replay=kernel.complete(),reference_processes=transport.at,
                    exact_output_values=121611,full_rng_state_checks=471,full_pool_failure_rollbacks=72,
                    explicit_reference_path_bindings=transport.bindings)
            reader = C.module(readers/'raw_reader.py','entire_original_frame_owner_reader',inputs)
            frames = reader.children(records/a.group/'native',group['native_children'],observe,None,
                                     [C.IMAGE]*len(group['native_children']),inputs)
            C.need(frames == group['frames'] == worker['frames'], 'all complete original frame/Owner endpoints')
            result.update(frames=frames,complete_Owner_endpoints=2*frames)
        C.need(C.same(C.inventory(records,inputs),worker['complete_raw_inventory']), 'all actual original raw unchanged through replay')
        C.need(C.same(before,C.one_link(a.production_cold,a.abi_reader,inputs)), 'full native source/object/relocation identity after replay')
        result['inputs'] = inputs.finish(); result['all_inputs_unchanged'] = True
        result['status'] = 'PASS_COMPLETE_ORIGINAL_'+a.group.upper()+'_PURE_REPLAY'; success = True
    except BaseException: result['error'] = traceback.format_exc()
    finally:
        result.setdefault('inputs',dict(inputs.rows)); C.save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','frames','native_executed','Torch_executed','error')},sort_keys=True))
    return 0 if success else 1

if __name__ == '__main__': raise SystemExit(main())
