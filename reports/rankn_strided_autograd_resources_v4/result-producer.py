#!/usr/bin/env python3
"""Bind actual native2398 resource recovery and complete independent readback."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

def identity(path):
    path=Path(path);before=path.lstat();assert stat.S_ISREG(before.st_mode)
    h=hashlib.sha256();size=0
    with path.open('rb') as f:
        while b:=f.read(1<<20):h.update(b);size+=len(b)
    after=path.lstat()
    assert size==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
    return dict(bytes=size,sha256=h.hexdigest())
def read(path):return json.loads(Path(path).read_bytes())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();work=a.work.resolve(strict=True)
    actual=work/'resources2398-v4';pure=work/'resources2398-read-v4'
    n=read(actual/'native/report.json');r=read(pure/'readback.json')
    ns=read(actual/'supervisor-report.json');rs=read(pure/'supervisor-report.json')
    assert n['status']=='PASS_NATIVE_STRIDED_AD2398_FOUR_RESOURCE_RECOVERIES'
    assert r['status']=='PASS_COMPLETE_NATIVE2398_FOUR_RESOURCE_AND_KERNEL_LIMIT_READBACK'
    assert ns['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and rs['status']=='PASS_COMPLETE_RESOURCE_READER_EXECUTION'
    assert ns['native_result']==r['original_report']==identity(actual/'native/report.json')
    assert rs['report']==identity(pure/'readback.json')
    assert ns['initial_complete_build']==n['build']==n['post_execution_build']==r['build']
    assert n['reference']==r['reference'] and n['reference']['population_sha256']=='0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a'
    assert n['build']['functions']==2398
    assert n['build']['source_sha256']=='99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d'
    assert n['build']['native_sha256']=='28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95'
    for directory,supervisor in ((actual/'process',ns),(pure,rs)):
        receipt=read(directory/'runner.json')
        assert receipt==supervisor['process'] and receipt['exit_code']==0 and receipt['stderr_bytes']==0
        assert receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
        assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        for channel in ('stdout','stderr'):
            assert identity(directory/('runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
    assert (n['frames'],n['owner_observations'],n['rollback_frames'])==(r['frames'],r['owner_observations'],r['rollback_frames'])==(164,152,4)
    assert len(n['sessions'])==len(n['cases'])==4
    assert n['actual_oom_refusals']==n['identical_request_recoveries']==r['actual_oom_refusals']==r['identical_request_recoveries']==4
    assert n['version_population_executed'] is r['version_population_executed'] is False
    assert n['native_version_refusals']==n['version_reconstruction_recoveries']==r['native_version_refusals']==r['version_reconstruction_recoveries']==0
    assert [x['id'] for x in n['cases']]==['forward-storage-free-0','backward-storage-free-0','backward-storage-free-1','backward-storage-free-2']
    for item in n['cases']:
        assert item['status']=='PASS_ACTUAL_OOM_AND_IDENTICAL_REQUEST_RECOVERY' and item['actual_error']==3
        assert item['whole_committed_owner_rollback'] and item['all_owners_reclaimed']
        assert item['address_space_limit']['original_limits']==item['restored_address_space_limit']['restored_limits']
    assert r['complete_original_files']==742 and r['complete_owner_bytes_read']==106251648 and r['complete_process_files']==48
    census={p.relative_to(actual).as_posix():identity(p) for p in sorted(actual.rglob('*')) if p.is_file()}
    assert census==r['original_inventory'] and len(census)==r['complete_original_files']
    assert sum(x['bytes'] for x in census.values())==r['complete_original_bytes']
    assert ns['sources_before']==ns['sources_after']
    for pins in (ns['sources_before'],rs['sources'],r['reader_sources']):
        for path,pin in pins.items():assert identity(path)==pin
    paths=[actual/'native/report.json',actual/'supervisor-report.json',pure/'readback.json',pure/'supervisor-report.json',work/'admission2398-source-proof.json',work/'resource-supervisor-v2-source-proof.json',work/'resource2398-reader-supervisor-source-proof.json']
    records={str(path):identity(path) for path in paths}
    result=dict(schema='heptatorch.strided-autograd2398.resources.local-qualification.v4',
        status='PASS_FOUR_ACTUAL_NATIVE2398_OOM_ROLLBACK_RECOVERIES_AND_COMPLETE_RAW_READBACK',producer=identity(__file__),
        source_sha256=n['build']['source_sha256'],native_sha256=n['build']['native_sha256'],functions=2398,
        build_counts=n['build']['counts'],complete_build_files=n['build']['complete_files_rechecked'],complete_build_parent_mode=n['build']['complete_build_proof']['parent_mode'],
        whole_build_and_reference_before_after_equal=True,cases=4,actual_native_processes=4,frames=164,owner_observations=152,rollback_frames=4,actual_oom_refusals=4,identical_request_recoveries=4,
        complete_original_files=742,complete_original_bytes=r['complete_original_bytes'],complete_owner_bytes_read=106251648,complete_process_files=48,complete_original_records=records,
        all_complete_original_files_rehashed_by_producer=True,native_process=ns['process'],pure_process=rs['process'],allocation_contract=n['allocation_contract'],resource_derivation=n['resource_derivation'],previous_derivation=n['previous_derivation'],
        reference_case=n['reference_case_id'],actual_reference_case_sha256=n['reference_case_sha256'],actual_reference_population=n['reference']['population_sha256'],all_complete_owners_reclaimed=True,
        new_layout_clone_allocation_path_qualified=False,Version60_qualification_transferred=False,original2394_failures_and_scope_preserved=True,original2394_reports_modified=False,native_or_Torch_executed_by_this_producer=False,full_pytorch_rewrite_complete=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(dict(status=result['status'],output=str(a.output),**identity(a.output))))
if __name__=='__main__':main()
