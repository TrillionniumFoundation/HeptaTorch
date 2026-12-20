"""Prepare a complete small source and actual-summary packet without updating Git refs."""
from pathlib import Path
import hashlib, json

G=Path(__file__).resolve().parent
U=Path('/run/heptatorch-clone-dirty-combo-v1')
I=G.parent/'HeptaTorch-root-recovery-v1/scan-view-integration-v1'
PREFIX=Path('tools/current_runtime/f64_clone_dirty_view_ad_v1')

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw)
    assert path.read_bytes()==raw

def main():
    report=json.loads((U/'frozen535-v1/report.json').read_bytes())
    assert report['status']=='PASS'and report['passed']==report['expected_cases']==535
    stage=G/'source-publication-v1';stage.mkdir(exist_ok=False)
    repository=stage/'repository';root=repository/PREFIX
    for name in ['README.md','prepare.py','generate.py','check_interactions.py','frozen-interactions42.json',
                 'composition-report.json','prepare-derivation.json','derive_matrix_controller.py',
                 'runner-derivation.json','run_frozen535.py','prepare_source_packet.py']:
        save(root/name,(G/name).read_bytes())
    for name in ['build.py','check_pair.py','original-supervisor.py','run-archived-stage.py']:
        save(root/name,(I/name).read_bytes())
    for path in sorted((G/'delta-v1').rglob('*')):
        if path.is_file():save(root/'source'/path.relative_to(G/'delta-v1'),path.read_bytes())
    evidence=root/'evidence/source-and-535-v1'
    for name,path in {
        'source-report.json':U/'prepared-v1/source-report.json',
        'partition-measurements.json':U/'prepared-v1/partition-measurements.json',
        'native-report.json':U/'native-first-v1/report.json',
        'report535.json':U/'frozen535-v1/report.json',
        'interactions42-report.json':U/'frozen535-v1/interactions42/report.json',
        'baseline42-report.json':U/'baseline42-v2/report.json',
        'baseline-launch-v2.json':G/'baseline42-launch-v2.json',
        'native-launch-v1.json':G/'native-launch-v1.json',
        'frozen535-launch-v1.json':G/'frozen535-launch-v1.json',
    }.items():save(evidence/name,path.read_bytes())
    for path in sorted((G/'baseline42-control-v1').iterdir()):
        if path.is_file():save(evidence/'initial-input-refusal-v1'/path.name,path.read_bytes())
    for name in ['baseline42-archive-v2','source-archive-v1','native-archive-v1','frozen535-archive-v1']:
        save(evidence/'archive-results'/name/'result.json',(G/name/'result.json').read_bytes())
    status=dict(schema='heptatorch.clone-dirty-view.source-and-535-publication.v1',
                status='PASS_SOURCE_AND_ACTUAL_535_SUMMARIES',complete_source=True,
                fresh_native_cases=535,baseline_native_cases=42,baseline_passed=0,
                complete_raw_archives_verified_and_persisted_locally=True,
                complete_raw_archive_git_transport_pending=True,
                first_launch_refused_before_native_due_to_SHA_typo=True,
                original_first_launch_archive_wrapper_incomplete=True,
                previous_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(evidence/'status.json',(json.dumps(status,sort_keys=True,indent=2)+'\n').encode())
    rows=[]
    for path in sorted(repository.rglob('*')):
        if path.is_file():
            raw=path.read_bytes();assert raw.decode().encode()==raw
            rows.append(dict(path=path.relative_to(repository).as_posix(),mode='100644',
                             git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),**pin(raw)))
    manifest=dict(schema='heptatorch.clone-dirty-view.source-publication-manifest.v1',members=rows,member_count=len(rows))
    path=root/'source-publication-manifest.json';save(path,(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode())
    raw=path.read_bytes();rows.append(dict(path=path.relative_to(repository).as_posix(),mode='100644',
              git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),**pin(raw)))
    save(stage/'prepared-rows.json',(json.dumps([dict(source=str(repository/r['path']),**r)for r in rows],sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(repository=str(repository),files=len(rows),bytes=sum(r['bytes']for r in rows),manifest=pin(raw)),sort_keys=True))

if __name__=='__main__':main()
