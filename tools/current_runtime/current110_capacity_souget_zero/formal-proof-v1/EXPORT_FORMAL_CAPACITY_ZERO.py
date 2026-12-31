"""Freeze source, original-controller inverses and observed complete local checks."""
import base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PREPARED=Path('/dev/shm/heptatorch-capacity-souget-zero-formal-v1/formal-combined')
PREFIX='tools/current_runtime/current110_capacity_souget_zero/formal-proof-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    out=Path('/dev/shm/heptatorch-capacity-souget-zero-formal-v1/formal-delivery');assert not out.exists();out.mkdir();rows=[];binary=[]
    def put(name,b,target):
        b.decode('utf-8');p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(b)
        assert p.read_bytes()==b
        row=dict(name=name,path=str(p),**pin(b),git_blob_sha=gitsha(b),install_target=target,encoding='utf-8');rows.append(row);return row
    report=json.loads((PREPARED/'REPORT.json').read_bytes())
    assert len(report['files'])==25
    for row in report['files']:
        target=row['path'];p=PREPARED/'package'/target;b=p.read_bytes();assert pin(b)=={k:row[k]for k in('bytes','sha256')}
        if target.endswith('.gz'):
            decoded=gzip.decompress(b);assert len(decoded)<16000000
            envelope=enc(dict(schema='heptatorch.capacity-souget-zero-formal.complete-overlay-binary.v1',encoding='gzip-base64',binary=pin(b),binary_git_blob_sha=gitsha(b),decoded=pin(decoded),install_target=target,data_base64=base64.b64encode(b).decode()))
            e=put('COMPLETE_OVERLAY_INVERSES.envelope.json',envelope,PREFIX+'/COMPLETE_OVERLAY_INVERSES.envelope.json')
            binary.append(dict(name=target,path=str(p),**pin(b),git_blob_sha=gitsha(b),install_target=target,encoding='base64',envelope=e))
        else:put('package/'+target,b,target)
    target='tests/current110_capacity_souget_zero/CHECK_FORMAL.py';put('package/'+target,(PREPARED/'package'/target).read_bytes(),target)
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file()or p.is_relative_to(out)or p.name=='EXPORT_FORMAL_CAPACITY_ZERO.py'or '__pycache__'in p.parts or 'git-receipts'in p.parts:continue
        name=str(p.relative_to(ROOT));put('proof/'+name,p.read_bytes(),PREFIX+'/'+name)
    put('proof/EXPORT_FORMAL_CAPACITY_ZERO.py',Path(__file__).read_bytes(),PREFIX+'/EXPORT_FORMAL_CAPACITY_ZERO.py')
    put('proof/ACTUAL_PREPARATION_REPORT.json',(PREPARED/'REPORT.json').read_bytes(),PREFIX+'/ACTUAL_PREPARATION_REPORT.json')
    root_control=Path('/workspace/heptatorch-root-capacity-souget-zero-v1')
    for name in('NATIVE_BUILD_REPORT.json','SOURCE_PREPARATION_REPORT.json'):
        put('proof/ROOT_'+name,(root_control/name).read_bytes(),PREFIX+'/ROOT_'+name)
    local=dict(schema='heptatorch.capacity-souget-zero-formal.local-delivery.v1',files=rows,binary_installations=binary,
               source110=110,changed_canonical_source_files=6,unchanged_canonical_source_files=104,
               original_archive_forward_reverse_steps=67,cumulative_changed_archive_members=16,cumulative_unchanged_archive_members=94,
               source_counts=dict(functions=4470,blocks=44442,instructions=210408,units_planned=64),external_calls=26596,owners_external_calls=66,aggregate_call_instructions=51403,
               local_source_preflight=pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),
               local_materializer=pin((ROOT/'ACTUAL_SOURCE_MATERIALIZATION.json').read_bytes()),
               local_bridge=pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),
               workflow='.github/workflows/current110-capacity-souget-zero.yml',workflow_push_trigger='main exact workflow path',
               original3043_cases_per_client=3043,original3043_batches_per_client=24,original3043_native_processes_per_client=48,
               original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,
               original14limits_unchanged=True,original_numerical_algorithms_unchanged=True,
               canonical_modified=False,diagnostic_qualification_inherited=False,
               fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
    (out/'LOCAL_DELIVERY.json').write_bytes(enc(local));print(json.dumps(dict(files=len(rows),binary_installations=len(binary),total_utf8_bytes=sum(r['bytes']for r in rows),ledger=pin(enc(local))),sort_keys=True))
if __name__=='__main__':main()
