#!/usr/bin/env python3
"""Verify and materialize every original member of one actual CI artifact."""
import hashlib,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
p=ROOT/"ORIGINAL_ARTIFACT.zip";before=p.stat();h=hashlib.sha256()
with p.open("rb")as f:
    for b in iter(lambda:f.read(1048576),b""):h.update(b)
assert before.st_size==119966031 and h.hexdigest()=="91dfacfa6330feca97a364aa8a9613ed2e0167fb8488bf97aa0e9f213f777429"
out=ROOT/"complete";out.mkdir(exist_ok=False);rows=[]
with zipfile.ZipFile(p)as z:
    info=z.infolist();assert len(info)==967 and sum(i.file_size for i in info)==381134573
    assert len({i.filename for i in info})==len(info)
    for i in info:
        q=PurePosixPath(i.filename)
        assert not q.is_absolute() and ".." not in q.parts and str(q)==i.filename.rstrip("/") and "\\" not in i.filename
        kind=stat.S_IFMT(i.external_attr>>16);assert kind in (0,stat.S_IFREG,stat.S_IFDIR)
        dest=out.joinpath(*q.parts)
        if i.is_dir():dest.mkdir(parents=True,exist_ok=True);continue
        assert not any(x.is_symlink() for x in (dest,*dest.parents))
        raw=z.read(i);assert len(raw)==i.file_size;dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
        assert dest.read_bytes()==raw
        rows.append(dict(path=i.filename,zip_CRC32=i.CRC,compressed_bytes=i.compress_size,external_attributes=i.external_attr,**pin(raw)))
after=p.stat();assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
report=dict(schema="heptatorch.actual-ci-complete-artifact-readback.v1",status="PASS_WHOLE_ZIP_AND_EVERY_ORIGINAL_MEMBER",run_id=53126787313,artifact_id=18397036082,actual_head="40599bb23ad2c1f91b7902d57a74c1f87bbbf3ac",zip=dict(bytes=119966031,sha256=h.hexdigest()),file_count=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),every_member_CRC_EOF_SHA1_SHA256_checked=True,original_actual_CI_status="FAIL_AT_MACHINE_IDENTITY_CHECK",CI_retried=False,files=rows)
raw=enc(report)
with (ROOT/"COMPLETE_ARTIFACT_READBACK.json").open("xb")as f:f.write(raw)
assert (ROOT/"COMPLETE_ARTIFACT_READBACK.json").read_bytes()==raw
print(json.dumps(dict(status=report["status"],file_count=len(rows),decoded_bytes=report["decoded_bytes"],report=pin(raw)),sort_keys=True))
