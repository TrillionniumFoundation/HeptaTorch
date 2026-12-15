#!/usr/bin/env python3
"""Pure full replay of the matched clone resource contrast and all kernel records."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('clone_resource_original_execution',HERE/'run.py')
execution=importlib.util.module_from_spec(spec);spec.loader.exec_module(execution)
old,native,need=execution.old,execution.native,execution.need


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('native','runtime','build-report','reference','output'):parser.add_argument('--'+name,type=Path,required=True)
    execution.admission.arguments(parser);options=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated assertion-enabled pure resource replay')
    root=options.native.resolve(strict=True);originals=old.inventory(root.parent)
    report=json.loads((root/'report.json').read_bytes())
    need(report['schema']=='heptatorch.strided-autograd2398.clone-resources.v5'
         and report['status']=='PASS_NATIVE2398_MATCHED_CLONE_RESOURCE_CONTRAST'
         and report['native_executed'] is True and report['fresh_Torch_executed'] is False
         and report['host_tensor_arithmetic'] is False and report['failures']==[],
         'exact predeclared successful native clone resource contrast')
    execution.admission.configure(options)
    build=execution.admission.bind(options.runtime,options.build_report)
    need(build==report['build']==report['post_execution_build'],'entire original paired native build and source')
    binding=execution.contract.verify(options.build_report)
    need(binding==report['source_contract'],'all complete compiled clone and original resource predicate sources')
    recipes,selected,reference=execution.population(options.reference)
    need(reference==report['reference'],'entire fixed112 actual reference reread')
    references=[dict(id=row['id'],recipe_sha256=execution.layout.digest(row),actual_sha256=execution.layout.digest(actual)) for row,actual in selected]
    need(references==report['reference_cases'],'both literal reference records and whole recipes')
    required={path.relative_to(execution.ROOT).as_posix() for path in execution.producer_paths()}
    need(set(report['sources'])==required,'exact whole native producer census')
    for name,pin in report['sources'].items():
        saved=root/'producers'/name;current=execution.ROOT/name
        need(native.reader.identity(saved)==native.reader.identity(current)==pin and saved.read_bytes()==current.read_bytes(),
             'each complete original native producer matches current bytes')
    supervisor=json.loads((root.parent/'supervisor-report.json').read_bytes())
    receipt=json.loads((root.parent/'process/runner.json').read_bytes())
    need(supervisor['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and supervisor['process']==receipt
         and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
         and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'],
         'complete successful native coordinator and both terminal streams')
    for channel in ('stdout','stderr'):
        need(native.reader.identity(root.parent/'process'/('runner.'+channel))==
             dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
             'all original coordinator stream bytes')
    need(receipt['stderr_bytes']==0 and supervisor['native_result']==native.reader.identity(root/'report.json')
         and supervisor['initial_complete_build']==build,'original coordinator binds this whole native result and build')
    need(supervisor['sources_before']==supervisor['sources_after'],'all original coordinator sources unchanged')
    for name,pin in supervisor['sources_before'].items():
        current=Path(name);saved=root.parent/'supervisor-producers'/current.relative_to(execution.ROOT.parent)
        need(native.reader.identity(current)==native.reader.identity(saved)==pin and current.read_bytes()==saved.read_bytes(),
             'all complete original coordinator sources retained')
    names=[kind for kind,_ in execution.PLAN]
    need([item['directory'] for item in report['sessions']]==names and len(report['cases'])==2,
         'exact two-child predeclared matched contrast')
    sessions=[];results=[]
    for (kind,identifier),(row,actual),expected,saved in zip(execution.PLAN,selected,report['sessions'],report['cases']):
        replay=old.Replay(root/expected['directory'],build)
        result=execution.execute(kind,replay,row,actual)
        need(result==saved,'entire original resource result, complete Owner, actual gradient, and kernel records')
        results.append(result);sessions.append(replay.finish(expected))
    need(results[0]['actual_error']==0 and results[1]['actual_error']==3
         and results[0]['free_storage_before']==results[1]['free_storage_before']==3
         and results[1]['whole_committed_owner_rollback'] is True
         and all(item['all_owners_reclaimed'] for item in results),
         'control succeeds while singleton clone rolls back and recovers with no retained owners')
    for key in ('frames','owner_observations','rollback_frames'):
        need(sum(item[key] for item in sessions)==report[key],'complete original '+key)
    need(report['rollback_frames']==1 and sum(item['complete_process_files'] for item in sessions)==24,
         'one actual rollback and every original complete kernel file')
    need(execution.admission.bind(options.runtime,options.build_report)==build
         and execution.population(options.reference)[2]==reference
         and execution.contract.verify(options.build_report)==binding,
         'entire build, reference and source contract unchanged after pure replay')
    need(old.inventory(root.parent)==originals,'whole original evidence file census and bytes unchanged')
    need(all(native.reader.identity(execution.ROOT/name)==pin for name,pin in report['sources'].items()),
         'every full reader and producer source unchanged throughout replay')
    result=dict(schema='heptatorch.strided2398.clone-resource-pure-readback.v5',
        status='PASS_COMPLETE_NATIVE2398_MATCHED_CLONE_RESOURCE_READBACK',
        original_report=native.reader.identity(root/'report.json'),original_inventory=originals,
        complete_original_files=len(originals),complete_original_bytes=sum(pin['bytes'] for pin in originals.values()),
        build=build,reference=reference,reference_cases=references,sessions=sessions,source_contract=binding,
        transport_derivation=old.TRANSPORT,frames=report['frames'],owner_observations=report['owner_observations'],
        rollback_frames=report['rollback_frames'],complete_owner_bytes_read=sum(item['complete_owner_bytes_read'] for item in sessions),
        complete_process_files=sum(item['complete_process_files'] for item in sessions),
        matched_canonical_successes=1,actual_clone_sensitive_oom_refusals=1,identical_request_recoveries=1,
        original_resource_case_and_complete_replay_classes_unchanged=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,prlimit_executed_by_reader=False,
        original_evidence_modified=False,exact_intermediate_allocation_site_instrumented=False,
        general_allocator_failure_coverage_claimed=False,full_pytorch_rewrite_complete=False)
    options.output.parent.mkdir(parents=True,exist_ok=True)
    with options.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps({key:result[key] for key in ('status','complete_original_files','frames','owner_observations',
        'rollback_frames','complete_owner_bytes_read','complete_process_files')}))


if __name__=='__main__':main()
