#!/usr/bin/env python3
"""Bind the actual clone resource contrast to its complete independent raw replay."""
import argparse
import hashlib
import json
from pathlib import Path
import stat


def identity(path):
    path=Path(path);before=path.lstat();assert stat.S_ISREG(before.st_mode)
    digest=hashlib.sha256();count=0
    with path.open('rb') as stream:
        while chunk:=stream.read(1<<20):digest.update(chunk);count+=len(chunk)
    after=path.lstat()
    assert count==before.st_size and all(getattr(before,key)==getattr(after,key) for key in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
    return dict(bytes=count,sha256=digest.hexdigest())


def read(path):return json.loads(Path(path).read_bytes())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    options=parser.parse_args();work=options.work.resolve(strict=True)
    actual=work/'resources2398-v5';pure=work/'resources2398-read-v5'
    report=read(actual/'native/report.json');replay=read(pure/'readback.json')
    native_supervisor=read(actual/'supervisor-report.json');pure_supervisor=read(pure/'supervisor-report.json')
    assert report['status']=='PASS_NATIVE2398_MATCHED_CLONE_RESOURCE_CONTRAST'
    assert replay['status']=='PASS_COMPLETE_NATIVE2398_MATCHED_CLONE_RESOURCE_READBACK'
    assert native_supervisor['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION'
    assert pure_supervisor['status']=='PASS_COMPLETE_RESOURCE_READER_EXECUTION'
    assert native_supervisor['native_result']==replay['original_report']==identity(actual/'native/report.json')
    assert pure_supervisor['report']==identity(pure/'readback.json')
    build=report['build']
    assert native_supervisor['initial_complete_build']==build==report['post_execution_build']==replay['build']
    assert build['functions']==2398 and build['source_sha256']=='99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d'
    assert build['native_sha256']=='28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95'
    assert report['reference']==replay['reference'] and report['reference_cases']==replay['reference_cases']
    assert report['reference']['population_sha256']=='6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41'
    assert report['source_contract']==replay['source_contract'] and report['failures']==[]
    assert (report['frames'],report['owner_observations'],report['rollback_frames'])==(replay['frames'],replay['owner_observations'],replay['rollback_frames'])==(79,71,1)
    assert len(report['sessions'])==len(report['cases'])==2
    control,clone=report['cases']
    assert control['status']=='PASS_MATCHED_CANONICAL_BACKWARD_WITH_THREE_FREE_STORAGE_ROWS'
    assert clone['status']=='PASS_ACTUAL_OOM_AND_IDENTICAL_REQUEST_RECOVERY'
    assert control['actual_error']==0 and clone['actual_error']==3
    assert control['free_storage_before']==clone['free_storage_before']==3
    assert control['bounded_owner_after']['free']['2']==1 and clone['whole_committed_owner_rollback'] is True
    for case in (control,clone):
        assert case['all_owners_reclaimed'] and case['intermediate_allocation_failure_site_instrumented'] is False
        assert case['address_space_limit']['original_limits']==case['restored_address_space_limit']['restored_limits']
    assert replay['matched_canonical_successes']==replay['actual_clone_sensitive_oom_refusals']==replay['identical_request_recoveries']==1
    assert replay['complete_original_files']==454 and replay['complete_owner_bytes_read']==49630704 and replay['complete_process_files']==24
    for directory,supervisor in ((actual/'process',native_supervisor),(pure,pure_supervisor)):
        receipt=read(directory/'runner.json')
        assert receipt==supervisor['process'] and receipt['exit_code']==0 and receipt['stderr_bytes']==0
        assert receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
        assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        for channel in ('stdout','stderr'):
            assert identity(directory/('runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
    census={path.relative_to(actual).as_posix():identity(path) for path in sorted(actual.rglob('*')) if path.is_file()}
    assert census==replay['original_inventory'] and len(census)==replay['complete_original_files']
    assert sum(pin['bytes'] for pin in census.values())==replay['complete_original_bytes']
    assert native_supervisor['sources_before']==native_supervisor['sources_after']
    for pins in (native_supervisor['sources_before'],pure_supervisor['sources']):
        for path,pin in pins.items():assert identity(path)==pin
    records=[actual/'native/report.json',actual/'supervisor-report.json',pure/'readback.json',pure/'supervisor-report.json',
        work/'resource2398-v5-reader-supervisor-source-proof.json']
    result=dict(schema='heptatorch.strided2398.clone-resource-qualification.v5',
        status='PASS_NATIVE2398_MATCHED_CLONE_OOM_ROLLBACK_RECOVERY_AND_COMPLETE_RAW_READBACK',
        producer=identity(__file__),source_sha256=build['source_sha256'],native_sha256=build['native_sha256'],functions=2398,
        build_counts=build['counts'],complete_build_files=build['complete_files_rechecked'],parent_mode=build['complete_build_proof']['parent_mode'],
        whole_build_and_reference_before_after_equal=True,cases=2,actual_native_processes=2,frames=79,owner_observations=71,rollback_frames=1,
        matched_canonical_successes=1,actual_clone_sensitive_oom_refusals=1,identical_request_recoveries=1,
        complete_original_files=454,complete_original_bytes=replay['complete_original_bytes'],complete_owner_bytes_read=49630704,
        complete_process_files=24,all_complete_original_files_rehashed_by_producer=True,
        native_process=native_supervisor['process'],pure_process=pure_supervisor['process'],
        reference_cases=report['reference_cases'],whole_actual_reference_population=report['reference']['population_sha256'],
        source_contract=report['source_contract'],complete_original_records={str(path):identity(path) for path in records},
        same_geometry_and_values_except_first_singleton_stride=True,all_complete_owners_reclaimed=True,
        original_resource_failure_and_recovery_function_unchanged=True,original_complete_transport_Owner_kernel_replay_classes_unchanged=True,
        source_based_clone_allocation_interpretation=True,exact_intermediate_allocation_site_instrumented=False,
        general_allocator_failure_coverage_claimed=False,original_v1_to_v4_evidence_modified=False,
        native_or_Torch_executed_by_this_producer=False,full_pytorch_rewrite_complete=False)
    options.output.parent.mkdir(parents=True,exist_ok=True)
    with options.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps(dict(status=result['status'],output=str(options.output),**identity(options.output))))


if __name__=='__main__':main()
