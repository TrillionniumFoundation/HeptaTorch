#!/usr/bin/env python3
"""Bind actual native resource and complete pure records without rerunning either runtime."""
import argparse
import hashlib
import json
from pathlib import Path


def identity(path):
    raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def read(path):return json.loads(Path(path).read_bytes())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();work=args.work.resolve(strict=True)
    actual=work/'resources2394-v3';pure=work/'resources2394-read-v3'
    n=read(actual/'native/report.json');r=read(pure/'readback.json')
    ns=read(actual/'supervisor-report.json');rs=read(pure/'supervisor-report.json')
    assert n['status']=='PASS_NATIVE_STRIDED_AD_RESOURCE_AND_VERSION_BOUNDARIES'
    assert r['status']=='PASS_COMPLETE_NATIVE_RESOURCE_VERSION_AND_KERNEL_LIMIT_READBACK'
    assert ns['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and rs['status']=='PASS_COMPLETE_RESOURCE_READER_EXECUTION'
    assert ns['native_result']==r['original_report']==identity(actual/'native/report.json')
    assert rs['report']==identity(pure/'readback.json')
    for directory,supervisor in ((actual/'process',ns),(pure,rs)):
        receipt=read(directory/'runner.json')
        assert receipt==supervisor['process'] and receipt['exit_code']==0 and receipt['stderr_bytes']==0
        assert receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
        assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        for channel in ('stdout','stderr'):
            assert identity(directory/('runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
    assert n['build']==n['post_execution_build']==r['build'] and n['reference']==r['reference']
    assert n['build']['functions']==2394 and n['build']['native_sha256']=='7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c'
    assert n['build']['source_sha256']=='896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3'
    assert (n['frames'],n['owner_observations'],n['rollback_frames'])==(r['frames'],r['owner_observations'],r['rollback_frames'])==(177,159,5)
    assert r['complete_original_files']==695 and r['complete_owner_bytes_read']==111144816 and r['complete_process_files']==48
    assert len(n['sessions'])==len(n['cases'])==5 and n['actual_oom_refusals']==n['identical_request_recoveries']==4
    for item in n['cases'][:4]:
        assert item['status']=='PASS_ACTUAL_OOM_AND_IDENTICAL_REQUEST_RECOVERY' and item['actual_error']==3
        assert item['whole_committed_owner_rollback'] and item['all_owners_reclaimed']
        assert item['address_space_limit']['original_limits']==item['restored_address_space_limit']['restored_limits']
    version=n['cases'][4]
    assert version['actual_error']==7 and version['whole_committed_owner_rollback'] and version['all_owners_reclaimed']
    assert version['upstream_mutation_refusal_equivalence_claimed'] is False
    f1=read(work/'resources2394-v1/failure.json');f2=read(work/'resources2394-v2/native/failure.json')
    assert 'full committed Owner/pointer unchanged' in f1['error']
    assert "'actual transaction status', 3, 8" in f2['error']
    assert f1['cleanup_error'] is None and f2['cleanup_error'] is None
    records={}
    for path in (actual/'native/report.json',actual/'supervisor-report.json',pure/'readback.json',pure/'supervisor-report.json',
                 work/'resources2394-v1/failure.json',work/'resources2394-v2/native/failure.json',
                 work/'resources2394-v2/supervisor-report.json'):
        records[str(path)]=identity(path)
    result=dict(schema='heptatorch.strided-autograd.resources.local-qualification.v3',
        status='PASS_ACTUAL_NATIVE_RESOURCE_RECOVERY_AND_COMPLETE_RAW_READBACK',producer=identity(__file__),
        source_sha256=n['build']['source_sha256'],native_sha256=n['build']['native_sha256'],functions=2394,
        complete_build=n['build']['complete_build_proof']['counts'],whole_build_and_reference_before_after_equal=True,
        cases=5,actual_native_processes=5,frames=177,owner_observations=159,rollback_frames=5,
        actual_oom_refusals=4,identical_request_recoveries=4,native_version_refusals=1,version_reconstruction_recoveries=1,
        all_complete_owners_reclaimed=True,complete_original_files=695,complete_original_bytes=r['complete_original_bytes'],
        complete_owner_bytes_read=111144816,complete_process_files=48,complete_original_records=records,
        native_process=ns['process'],pure_process=rs['process'],allocation_contract=n['allocation_contract'],
        resource_derivation=n['resource_derivation'],previous_derivation=n['previous_derivation'],
        reference_case=n['reference_case_id'],actual_reference_case_sha256=n['reference_case_sha256'],
        actual_reference_population=n['reference']['population_sha256'],
        preserved_first_failure=dict(status='HARNESS_FIXED_CAPACITY_ASSUMPTION_REJECTED',
            native_owner_automatically_grew_64_to_128=True,complete_outer_streams_retained=False,
            original_native_framed_transport_and_Owners_retained=True),
        preserved_second_failure=dict(status='HARNESS_EXPECTED_WRONG_ALLOCATION_STATUS',
            actual_allocation_status=3,incorrect_expected_status=8,complete_outer_streams_retained=True,
            native_owner_and_pointer_rollback_observed=True),
        existing_runtime_changed=False,native_or_Torch_executed_by_this_producer=False,
        upstream_mutation_refusal_equivalence_claimed=False,noncanonical_leaf_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps(dict(status=result['status'],output=str(args.output),**identity(args.output))))


if __name__=='__main__':main()
