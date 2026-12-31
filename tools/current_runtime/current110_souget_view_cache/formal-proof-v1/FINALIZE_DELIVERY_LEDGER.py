"""Bind every complete Git readback and install target without changing refs."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/current110_souget_view_cache/formal-proof-v1'
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def need(v,m):
    if not v:raise AssertionError(m)
def row(path,target):
    b=path.read_bytes();return dict(name=path.name,path=str(path),**pin(b),git_blob_sha=gitsha(b),install_target=target,encoding='utf-8')
def put(name,j):
    b=enc(j);p=ROOT/name
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'whole ledger output');return row(p,'tools/current_runtime/current110_souget_view_cache/'+name)
def main():
    q=argparse.ArgumentParser(allow_abbrev=False);q.add_argument('mode',choices=['checkpoint','ledger']);a=q.parse_args()
    formal=json.loads((ROOT/'LOCAL_DELIVERY.json').read_bytes());native=json.loads((ROOT/'BUILD_TRANSPORT_FILES.json').read_bytes());extras=json.loads((ROOT/'ADDITIONAL_DELIVERY_FILES.json').read_bytes())
    files=formal['files']+native+extras+formal['binary_installations'];need(len({r['install_target']for r in files})==len(files),'unique all installation targets')
    checked=[]
    for r in files:
        b=Path(r['path']).read_bytes();need(pin(b)=={k:r[k]for k in('bytes','sha256')}and gitsha(b)==r['git_blob_sha'],'every whole frozen installation')
        if r.get('encoding')=='base64':
            receipt=json.loads((ROOT/'BINARY_COMPLETE_GIT_READBACK.json').read_bytes());need(receipt['created_blob_sha']==r['git_blob_sha']and receipt['whole_decoded_bytes_equal']and receipt['canonical_base64_equal_after_whitespace_removal']and receipt['ref_updated']is False,'whole decoded immutable binary readback');receipt_path=ROOT/'BINARY_COMPLETE_GIT_READBACK.json'
        else:
            receipt_path=ROOT/'git-receipts'/(r['git_blob_sha']+'.json');receipt=json.loads(receipt_path.read_bytes())
            need(receipt['whole_utf8_equal']and receipt['fetched_blob_sha']==r['git_blob_sha']and receipt['row']['sha256']==r['sha256']and receipt['row']['bytes']==r['bytes'],'complete existing whole Git readback receipt')
        checked.append(dict(install_target=r['install_target'],**pin(b),git_blob_sha=r['git_blob_sha'],whole_Git_readback_equal=True,receipt=pin(receipt_path.read_bytes())))
    if a.mode=='checkpoint':
        report=dict(schema='heptatorch.souget-view-cache.complete-git-custody-check.v1',status='PASS_ALL_COMPLETE_FROZEN_INSTALLATIONS',files=checked,files_count=len(files),total_bytes=sum(r['bytes']for r in files),all_whole_files_checked=True,all_whole_Git_readback_receipts_checked=True,ref_updated=False,fresh65_qualification=None,machine64_CI_qualification=None,original3043_qualification=None)
        result=put('COMPLETE_GIT_CUSTODY_CHECK.json',report)
    else:
        check_path=ROOT/'COMPLETE_GIT_CUSTODY_CHECK.json';check=json.loads(check_path.read_bytes());need(check['files']==checked and check['status']=='PASS_ALL_COMPLETE_FROZEN_INSTALLATIONS','entire completed custody check')
        cr=row(check_path,PREFIX+'/COMPLETE_GIT_CUSTODY_CHECK.json');receipt=json.loads((ROOT/'git-receipts'/(cr['git_blob_sha']+'.json')).read_bytes());need(receipt['whole_utf8_equal']and receipt['fetched_blob_sha']==cr['git_blob_sha'],'whole custody report Git readback');files.append(cr)
        build=json.loads((ROOT/'NATIVE_BUILD_REPORT.json').read_bytes());source=json.loads((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes());bridge=json.loads((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes())
        report=dict(schema='heptatorch.souget-view-cache.complete-formal-delivery.v1',status='READY_FOR_ROOT_PUBLICATION_AND_ORIGINAL3043',install_target_for_this_ledger='tools/current_runtime/current110_souget_view_cache/DELIVERY_LEDGER.json',files=files,files_count=len(files),total_bytes=sum(r['bytes']for r in files),all_complete_Git_readbacks_equal=True,complete_custody_check=cr,workflow='.github/workflows/current110-souget-view-cache.yml',workflow_trigger='main exact workflow path',source_files=110,source_bytes=33001299,changed_canonical_source_files=6,unchanged_canonical_source_files=104,source_counts=formal['source_counts'],all64_external_calls=26586,archive_forward_and_reverse_steps=65,cumulative_changed_archive_members=16,cumulative_unchanged_archive_members=94,source_preflight=dict(path='ACTUAL_SOURCE_PREFLIGHT.json',**pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),status=source['status'],negative_controls=len(source['negative_controls']),whole_adapter_inverse_chains=source['complete_inverse_chains']),original_bridge=dict(path='actual-original-bridge-checks/PROCESS.json',**pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),status=bridge['status'],tests=12,checks=91),actual_build=dict(report=pin((ROOT/'NATIVE_BUILD_REPORT.json').read_bytes()),native={k:build['native'][k]for k in('bytes','sha256')},fresh_provider_objects=2,reused_complete_objects=62,linked_objects=64,complete_stack_maximum_path_bytes=build['complete64_stack']['maximum_path_bytes'],image_headroom_bytes=4096,whole_raw_files=14,independent_reader=pin((ROOT/'COMPLETE_FROZEN_BUILD_CHECK.json').read_bytes())),original14_limits=build['all14_original_limits'],original3043_cases_per_client=3043,original3043_batches_per_client=24,original3043_native_processes_per_client=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,original_numerical_algorithms_unchanged=True,original_clients_unchanged=28,so_uput_included=False,whole_run_speedup_claimed=False,canonical_adoption=False,ref_updated_by_this_agent=False,fresh65_qualification=None,machine64_CI_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
        result=put('DELIVERY_LEDGER.json',report)
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
