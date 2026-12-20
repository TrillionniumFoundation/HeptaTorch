"""Prepare exact transport of all sixteen new physical stage archives."""
from pathlib import Path
import base64, hashlib, json

G=Path(__file__).resolve().parent
D=G.parent/'compatibility776_dirty_rebase_recovery_v1'
U=Path('/run/heptatorch-clone-dirty-combo-v1')
PREFIX=Path('tools/current_runtime/f64_clone_dirty_view_ad_v1')

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def write(path,value):
    raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw)
    assert path.read_bytes()==raw
    return pin(raw)

def main():
    stage=U/'full-publication-v1';stage.mkdir(exist_ok=False)
    persistent=G/'full-publication-v1';persistent.mkdir(exist_ok=False)
    repository=stage/'repository';root=repository/PREFIX
    roots=[('baseline42',G/'baseline42-archive-v2'),('source',G/'source-archive-v1'),
           ('native',G/'native-archive-v1'),('frozen535',G/'frozen535-archive-v1')]
    roots += [(path.name[:-len('-archive-v1')],path)for path in sorted((G/'frozen535-stages-v1').glob('*-archive-v1'))]
    assert len(roots)==16 and len({r[0]for r in roots})==16
    descriptors,summary=[],[]
    for name,directory in roots:
        index_raw=(directory/'index.json').read_bytes();index=json.loads(index_raw)
        archive_raw=(directory/'complete-originals.tar.gz').read_bytes()
        result_raw=(directory/'result.json').read_bytes();result=json.loads(result_raw)
        assert pin(archive_raw)==index['archive']==result['archive']
        assert index['complete_member_readback']and index['complete_population_unchanged']
        if name=='baseline42':
            assert result['status']=='FAIL_PROCESS_WITH_COMPLETE_ARCHIVE'and not index['process_success']and result['exit_code']==1
        else:
            assert result['status']=='PASS'and index['process_success']and result['exit_code']==0
        target=root/'evidence/full-originals-v1/archives'/name
        container=dict(schema='heptatorch.complete-archive.base64-transport.v1',name=name,
                       original_archive_path=str(directory/'complete-originals.tar.gz'),
                       original_index_path=str(directory/'index.json'),
                       original_member_count=index['member_count'],original_bytes=index['original_bytes'])
        for kind,raw in [('archive',archive_raw),('index',index_raw)]:
            chunks=[]
            for number,start in enumerate(range(0,len(raw),96000)):
                decoded=raw[start:start+96000];encoded=base64.b64encode(decoded)+b'\n'
                path=Path(kind+'-parts')/(str(number).zfill(6)+'.b64')
                write(target/path,encoded)
                chunks.append(dict(ordinal=number,path=path.as_posix(),decoded=pin(decoded),encoded=pin(encoded)))
            container[kind]=dict(identity=pin(raw),chunks=chunks)
        write(target/'result.json',result_raw)
        identity=write(target/'container.json',container)
        descriptors.append(dict(path=(target/'container.json').relative_to(repository).as_posix(),**identity))
        summary.append(dict(name=name,archive=pin(archive_raw),member_count=index['member_count'],
                            original_bytes=index['original_bytes'],original_process_status=result['status']))
    original=(D/'verify_physical_archives.py').read_bytes();current=original
    replacements=[
        (b'tools/current_runtime/f64_version_dirty_view_ad_v1',b'tools/current_runtime/f64_clone_dirty_view_ad_v1'),
        (b'physical-publication-manifest.json',b'complete-archive-publication-manifest.json'),
        (b'heptatorch.dirty-view-recovery.physical-publication.v1',b'heptatorch.clone-dirty-view.complete-archives.publication.v1')]
    for before,after in replacements:
        assert current.count(before)==1
        current=current.replace(before,after,1)
    back=current
    for before,after in reversed(replacements):back=back.replace(after,before,1)
    assert back==original
    compile(current,'verify_complete_archives.py','exec')
    write(root/'verify_complete_archives.py',current)
    write(root/'evidence/full-originals-v1/verifier-derivation.json',dict(before=pin(original),after=pin(current),
          replacements=[(a.decode(),b.decode())for a,b in replacements],whole_inverse=True,all_verification_predicates_unchanged=True))
    write(root/'evidence/full-originals-v1/prepare_full_packet.py',Path(__file__).read_bytes())
    readme=(G/'README.md').read_text()
    needle='The first publication contains complete source, inverses, frozen new test code, and actual summary reports. Complete compressed raw archives have already been verified and persisted locally; their full Git transport is a separate evidence packet. Summary reports alone are not claimed as complete raw custody.'
    replacement='The initial source-and-summary publication is now supplemented by all sixteen complete physical stage archives in `evidence/full-originals-v1`. Every encoded transport chunk, compressed container, member population, mode, byte count, and SHA256 is checked by `verify_complete_archives.py --repository <checkout>` without executing native code. The archives include the real 0/42 N baseline, new source admission, new cold build, complete combined 535-case execution, and all twelve per-group executions. Overlapping original members in combined and per-group archives are evidence duplicates, not additional tests. The older source-and-summary status file remains the truthful record of its earlier publication stage.'
    assert readme.count(needle)==1
    write(root/'README.md',readme.replace(needle,replacement,1).encode())
    status=dict(schema='heptatorch.clone-dirty-view.complete-physical-originals.v1',
                status='COMPLETE_FROZEN535_AND_BASELINE_ORIGINALS',archives=summary,
                archive_count=len(summary),original_member_occurrences=sum(r['member_count']for r in summary),
                original_byte_occurrences=sum(r['original_bytes']for r in summary),
                fresh_supported_cases=535,baseline_cases=42,baseline_passed=0,
                original_failed_baseline_preserved=True,native_replayed_for_archive=False,
                prior_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    write(root/'evidence/full-originals-v1/status.json',status)
    rows=[]
    for path in sorted(repository.rglob('*')):
        if path.is_file():
            raw=path.read_bytes();assert raw.decode().encode()==raw
            rows.append(dict(path=path.relative_to(repository).as_posix(),mode='100644',
                        git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),**pin(raw)))
    manifest=dict(schema='heptatorch.clone-dirty-view.complete-archives.publication.v1',
                  member_count=len(rows),members=rows,archives=descriptors,
                  prior_physical_qualification_transferred=False)
    path=root/'complete-archive-publication-manifest.json';write(path,manifest);raw=path.read_bytes()
    rows.append(dict(path=path.relative_to(repository).as_posix(),mode='100644',
                git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),**pin(raw)))
    write(persistent/'prepared-rows.json',[dict(source=str(repository/r['path']),**r)for r in rows])
    write(persistent/'complete-archive-publication-manifest.json',manifest)
    write(persistent/'status.json',status)
    print(json.dumps(dict(repository=str(repository),files=len(rows),bytes=sum(r['bytes']for r in rows),
                          archives=len(summary),original_members=status['original_member_occurrences'],manifest=pin(raw)),sort_keys=True))

if __name__=='__main__':main()
