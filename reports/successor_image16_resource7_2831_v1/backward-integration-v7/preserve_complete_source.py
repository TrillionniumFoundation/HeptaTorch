#!/usr/bin/env python3
"""Archive every source-control original, including previous failures/corrections."""
from pathlib import Path
import gzip
import hashlib
import io
import json
import stat
import tarfile
import zipfile

ROOT=Path(__file__).resolve().parent
OUT=Path('/dev/shm/heptatorch-resource7-backward-checkpoint-c10d-v1')
NAME='HeptaTorch_Original7_Backward24_SourceIntegration_CompleteOriginals_V7'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def main():
    OUT.mkdir(exist_ok=False);entries=[];original={}
    for path in sorted(ROOT.rglob('*')):
        assert not path.is_symlink();st=path.stat();relative=path.relative_to(ROOT).as_posix()
        if path.is_dir():entries.append(dict(path=relative,type='directory',mode=stat.S_IMODE(st.st_mode)));continue
        assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
        raw=path.read_bytes();row=dict(path=relative,type='file',mode=stat.S_IMODE(st.st_mode),bytes=len(raw),sha256=sha(raw));entries.append(row);original[relative]=raw
    archive=OUT/(NAME+'.tar.xz')
    with tarfile.open(archive,'x:xz',format=tarfile.PAX_FORMAT,preset=6) as stream:
        for row in entries:
            item=tarfile.TarInfo(row['path']);item.mode=row['mode'];item.uid=item.gid=0;item.mtime=0
            if row['type']=='directory':item.type=tarfile.DIRTYPE;stream.addfile(item)
            else:item.size=row['bytes'];stream.addfile(item,io.BytesIO(original[row['path']]))
    manifest=OUT/(NAME+'.manifest.jsonl.gz')
    manifest_raw=b''.join((json.dumps(row,sort_keys=True,separators=(',',':'))+'\n').encode() for row in entries)
    manifest.write_bytes(gzip.compress(manifest_raw,mtime=0))
    observed=[]
    with tarfile.open(archive,'r:xz') as stream:
        for member in stream:
            assert member.isfile() or member.isdir()
            row=dict(path=member.name,type='file' if member.isfile() else 'directory',mode=member.mode)
            if member.isfile():
                raw=stream.extractfile(member).read();assert len(raw)==member.size
                row.update(bytes=len(raw),sha256=sha(raw));assert raw==original[member.name]
            observed.append(row)
    assert observed==entries
    for name,raw in original.items():assert (ROOT/name).read_bytes()==raw
    report=dict(schema='heptatorch.complete-source-originals-checkpoint.v1',status='PASS_ALL_ORIGINALS_FULL_BYTE_MODE_READBACK',source_root=str(ROOT),
        entries=len(entries),files=len(original),bytes=sum(len(x) for x in original.values()),
        archive=dict(filename=archive.name,bytes=archive.stat().st_size,sha256=sha(archive.read_bytes())),
        manifest=dict(filename=manifest.name,bytes=manifest.stat().st_size,sha256=sha(manifest.read_bytes()),raw_sha256=sha(manifest_raw)),
        all_members_full_sha256_and_mode_readback=True,all_original_files_rechecked=True,no_exclusions=True,
        native_or_Torch_executed_by_preserver=False,actual_backward_capture_qualified=False,original7_qualified=False)
    verification=OUT/(NAME+'.verification.json');verification.write_bytes(enc(report))
    zip_path=OUT/(NAME+'.zip')
    with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_STORED) as stream:
        for path in (archive,manifest,verification):stream.write(path,path.name)
    with zipfile.ZipFile(zip_path) as stream:
        assert stream.testzip() is None and stream.namelist()==[archive.name,manifest.name,verification.name]
        for path in (archive,manifest,verification):assert stream.read(path.name)==path.read_bytes()
    final=dict(report,zip=dict(path=str(zip_path),bytes=zip_path.stat().st_size,sha256=sha(zip_path.read_bytes())),
        all_zip_members_CRC_EOF_full_bytes_checked=True)
    (OUT/'package-report.json').write_bytes(enc(final));print(json.dumps({k:final[k] for k in ('status','entries','files','bytes','zip')},sort_keys=True))

if __name__=='__main__':main()
