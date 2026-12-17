"""Package the complete final source/control run without rerunning any native job."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import zipfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink()
    raw=path.read_bytes();after=path.stat()
    assert len(raw)==after.st_size and all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'))
    return raw,dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('root','marker-inputs','output'):
        parser.add_argument('--'+name,required=True,type=Path)
    args=parser.parse_args();root=args.root.resolve(strict=True);inputs=args.marker_inputs.resolve(strict=True)
    target=args.output;target.mkdir(exist_ok=False)
    files={}
    for relative in ('repo','supervised-controls-v2'):
        for path in sorted((root/relative).rglob('*')):
            assert not path.is_symlink()
            if path.is_file():files['originals/'+path.relative_to(root).as_posix()]=path
    for name in ('source_controls.py','archive.py','README.md','observation.json','publication-manifest.json',
                 'original-owner-r3.py','original-resource-sources.json'):
        files['originals/'+name]=root/name
    for name in ('actual.hepta','canonical.hepta','original-r3-fixture.py','original-r3-budget.json'):
        files['inputs/'+name]=inputs/name
    before={name:identity(path)[1] for name,path in files.items()}
    manifest=dict(schema='heptatorch.original-r3-marker-owner-binding-complete-local-originals.v1',
        files=before,original_files=len(files),original_bytes=sum(row['bytes'] for row in before.values()),
        scope='complete final source, final supervised controls, all inputs and outputs; no native/Torch execution',
        original_OOM_execution_included=False,complete_original7_qualification=False,Library_created=False)
    manifest_bytes=encoded(manifest)
    archive=target/'HeptaTorch_R3OOM_2831_CompleteOwnerMarkerBinding_Originals_v1.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,path in sorted(files.items()):
            raw,row=identity(path);assert row==before[name]
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.create_system=3
            info.external_attr=(stat.S_IFREG|row['mode'])<<16;info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        info=zipfile.ZipInfo('complete-originals-manifest.json',(1980,1,1,0,0,0));info.create_system=3
        info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,manifest_bytes,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    seen={}
    with zipfile.ZipFile(archive) as z:
        assert len(z.infolist())==len(files)+1 and len(set(z.namelist()))==len(z.namelist())
        assert set(z.namelist())==set(files)|{'complete-originals-manifest.json'}
        for info in z.infolist():
            with z.open(info) as stream:
                data=stream.read();assert stream.read(1)==b''
            mode=(info.external_attr>>16)&0o777
            assert info.file_size==len(data) and stat.S_IFMT(info.external_attr>>16)==stat.S_IFREG
            if info.filename=='complete-originals-manifest.json':
                assert data==manifest_bytes and mode==0o644
            else:
                row=dict(bytes=len(data),sha256=sha(data),mode=mode)
                assert row==before[info.filename];seen[info.filename]=row
    after={name:identity(path)[1] for name,path in files.items()};assert before==after==seen
    archive_raw,archive_pin=identity(archive)
    proof=dict(schema='heptatorch.original-r3-marker-owner-binding-complete-originals-readback.v1',
        status='PASS_ALL_ORIGINALS_AND_COMPLETE_ZIP_READBACK',archive=dict(path=str(archive),**archive_pin),
        zip_members=len(files)+1,original_files=len(files),original_bytes=manifest['original_bytes'],
        every_original_SHA256_and_mode_verified=True,every_zip_member_CRC_and_EOF_verified=True,
        whole_originals_unchanged_before_and_after_archive=True,all_original_member_results=seen,
        original_OOM_execution_included=False,complete_original7_qualification=False,Library_created=False)
    (target/'complete-originals-manifest.json').write_bytes(manifest_bytes)
    (target/'complete-originals-verification.json').write_bytes(encoded(proof))
    print(json.dumps({k:v for k,v in proof.items() if k!='all_original_member_results'},sort_keys=True))


if __name__=='__main__':
    main()
