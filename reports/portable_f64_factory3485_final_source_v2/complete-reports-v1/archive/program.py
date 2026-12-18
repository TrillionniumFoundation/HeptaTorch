#!/usr/bin/env python3
"""Preserve complete original source reports; no source or native execution."""
from pathlib import Path
import gzip, hashlib, json, os, stat, traceback
OUT=Path("/tmp/heptatorch-final3485-ordered-source-reports-archive-c10d-v2")
FILES=[
("source-prepare-report.json","/tmp/heptatorch-final3485-desktop-ordered-complete-source-c10d-v2/report.json",87528321,"706414c8943aa5f7bef909df93ed304ca79894699a3491efcbad873d3aaedf3a","2050:43830344:87528321:1797602982324470931:1797602982717350038"),
("source-independent-verify.json","/tmp/heptatorch-final3485-desktop-ordered-source-independent-verify-c10d-v2.json",117415792,"7ba49b25552884952fdd60eeeefd691b48de9e18831519435afd8872077b4352","2050:37035830:117415792:1797603333292320553:1797603333740240531")]
def need(value,message):
    if not value: raise AssertionError(message)
def meta(path):
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link file")
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def version(row):
    return ":".join(str(row[k]) for k in ("device","inode","bytes","mtime_ns","ctime_ns"))
def digest_stream(stream,writer=None):
    h=hashlib.sha256(); size=0
    while True:
        raw=stream.read(1048576)
        if not raw: break
        h.update(raw); size+=len(raw)
        if writer is not None: writer.write(raw)
    return size,h.hexdigest()
def whole(path):
    before=meta(path)
    with path.open("rb") as stream: size,digest=digest_stream(stream)
    need(meta(path)==before and size==before["bytes"],"full stable physical read")
    return dict(path=str(path),sha256=digest,**before)
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(),0o644); stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    return whole(path)
def main():
    need(not OUT.exists() and not OUT.is_symlink(),"fresh independent archive directory")
    OUT.mkdir(mode=0o755); rows=[]
    for name,source,size,digest,expected_version in FILES:
        source=Path(source); before=meta(source)
        need(before["mode"]==0o644 and before["bytes"]==size and version(before)==expected_version,"exact completed report identity")
        target=OUT/(name+".gz")
        with source.open("rb") as reader,target.open("xb") as writer:
            os.fchmod(writer.fileno(),0o644)
            with gzip.GzipFile(fileobj=writer,mode="wb",filename="",mtime=0,compresslevel=6) as compressed:
                copied,actual=digest_stream(reader,compressed)
            writer.flush(); os.fsync(writer.fileno())
        need(copied==size and actual==digest and meta(source)==before,"whole fixed original compressed")
        compressed_record=whole(target)
        with gzip.open(target,"rb") as reader: restored,restored_sha=digest_stream(reader)
        need(restored==size and restored_sha==digest and whole(target)==compressed_record,"full gzip CRC EOF and original SHA readback")
        source_after=whole(source)
        need(source_after["sha256"]==digest and version(source_after)==expected_version and all(source_after[k]==before[k] for k in before),"original final whole read and metadata unchanged")
        rows.append(dict(name=name,source=source_after,expected_version=expected_version,compressed=compressed_record,decompressed_bytes=restored,decompressed_sha256=restored_sha,whole_original_and_compressed_readback=True))
    result=dict(schema="heptatorch.final3485.complete-source-reports-archive.v1",status="PASS_TWO_COMPLETE_ORIGINAL_REPORT_GZIP_READBACK",files=rows,original_bytes=sum(x[2] for x in FILES),all_original_files_unchanged=True,numeric_or_cold_qualification=False,source_gates_reexecuted=False)
    receipt=save(OUT/"manifest.json",result)
    print(json.dumps(dict(status=result["status"],manifest=receipt,compressed_bytes=sum(r["compressed"]["bytes"] for r in rows)),sort_keys=True),flush=True)
if __name__=="__main__":
    try: main()
    except BaseException:
        if OUT.is_dir() and not (OUT/"failure.json").exists():
            save(OUT/"failure.json",dict(status="FAIL_ARCHIVE_READBACK",traceback=traceback.format_exc(),numeric_or_cold_qualification=False))
        raise
