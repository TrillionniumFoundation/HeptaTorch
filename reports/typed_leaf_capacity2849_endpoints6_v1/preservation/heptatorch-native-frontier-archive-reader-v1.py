#!/usr/bin/env python3
"""Verify immutable H chunks and every byte/member of a preserved PAX archive."""
import argparse
import base64
import gzip
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile
import zipfile

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(path):
    path=Path(path)
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,"sha256").hexdigest())

def stream_pin(stream):
    digest=hashlib.sha256();size=0
    while True:
        block=stream.read(1024*1024)
        if not block:break
        digest.update(block);size+=len(block)
    return dict(bytes=size,sha256=digest.hexdigest())

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parts",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--expected-bytes",type=int,required=True)
    p.add_argument("--expected-sha256",required=True)
    p.add_argument("--expected-version",required=True)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    need(not a.output.exists() and not a.report.exists(),"fresh immutable reconstruction and report")
    offset=0;chunks=[];remote_path=None
    with a.output.open("xb") as output:
        for meta_path in sorted(a.parts.glob("*.json")):
            row=json.loads(meta_path.read_bytes())
            need(row["offset"]==offset and row["size"]==a.expected_bytes
                 and row["version"]==a.expected_version,"complete immutable-version contiguous chunks")
            need(meta_path.stem==str(offset).zfill(9),"exact named chunk offset")
            encoded=meta_path.with_suffix(".b64").read_bytes()
            if encoded.endswith(b"\n"):encoded=encoded[:-1]
            raw=base64.b64decode(encoded,validate=True)
            need(hashlib.sha256(raw).hexdigest()==row["chunk_sha256"]
                 and row["next_offset"]==offset+len(raw),"whole exact returned chunk bytes")
            need(row["eof"]==(row["next_offset"]==a.expected_bytes),"true immutable EOF")
            if remote_path is None:remote_path=row["path"]
            need(row["path"]==remote_path,"one exact original remote file")
            output.write(raw);offset=row["next_offset"]
            chunks.append({k:row[k]for k in ("offset","next_offset","chunk_sha256","eof")})
    need(offset==a.expected_bytes,"entire expected original file reconstructed")
    expected=dict(bytes=a.expected_bytes,sha256=a.expected_sha256)
    need(pin(a.output)==expected,"whole immutable original ZIP identity")
    with zipfile.ZipFile(a.output) as archive:
        infos=archive.infolist()
        names=[info.filename for info in infos]
        need(len(infos)==4 and len(set(names))==4,"all four exact checkpoint components")
        for info in infos:
            path=PurePosixPath(info.filename)
            need(not path.is_absolute() and ".." not in path.parts and len(path.parts)==1
                 and not info.is_dir() and not stat.S_ISLNK(info.external_attr>>16),
                 "regular bounded checkpoint ZIP member name")
        identities={}
        for info in infos:
            with archive.open(info) as stream:identities[info.filename]=stream_pin(stream)
            need(identities[info.filename]["bytes"]==info.file_size,"every complete ZIP member and CRC/EOF")
        def unique(suffix):
            matches=[name for name in names if name.endswith(suffix)]
            need(len(matches)==1,"one fixed checkpoint component "+suffix)
            return matches[0]
        xz_name=unique(".tar.xz")
        manifest_name=unique(".manifest.jsonl.gz")
        verification_name=unique(".verification.json")
        compression_name=unique("compression-readback.json")
        verification=json.loads(archive.read(verification_name))
        compression=json.loads(archive.read(compression_name))
        need(verification["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK"
             and verification["exclusions"]==[]
             and verification["all_original_paths_bytes_modes_and_links_retained"] is True
             and verification["full_gzip_crc_read"] is True
             and verification["original_inputs_unchanged"] is True,
             "complete original packaging admission without exclusions")
        tar_expected=compression.get("tar",compression.get("original_tar"))
        need(tar_expected is not None,"complete original uncompressed PAX identity")
        xz_expected={k:compression["xz"][k]for k in ("bytes","sha256")}
        need(identities[xz_name]==xz_expected,"entire frozen XZ component")
        need(identities[manifest_name]=={k:verification["manifest"][k]for k in ("bytes","sha256")},
             "exact complete original inventory")
        before={}
        with archive.open(manifest_name) as member,gzip.open(member,"rt",encoding="utf-8") as stream:
            for line in stream:
                row=json.loads(line);path=row.pop("path")
                need(path not in before and (path=="." or
                    (not PurePosixPath(path).is_absolute() and ".." not in PurePosixPath(path).parts)),
                    "one bounded original inventory path")
                before[path]=row
        need(len(before)==verification["entries"],"entire original inventory row count")
        with archive.open(xz_name) as member,lzma.open(member,"rb") as stream:
            actual_tar=stream_pin(stream)
        need(actual_tar==tar_expected,"every complete original PAX byte and XZ CRC/EOF")
        observed={}
        with archive.open(xz_name) as member,lzma.open(member,"rb") as stream:
            with tarfile.open(fileobj=stream,mode="r|") as tar:
                for member_info in tar:
                    need(member_info.name in before and member_info.name not in observed,
                         "one complete original PAX member")
                    row=dict(mode=member_info.mode)
                    if member_info.isfile():
                        with tar.extractfile(member_info) as data:
                            identity=stream_pin(data)
                        need(identity["bytes"]==member_info.size,"every full original file payload")
                        row.update(type="file",**identity)
                    elif member_info.isdir():
                        row.update(type="directory")
                    elif member_info.issym():
                        row.update(type="symlink",target=member_info.linkname)
                    else:
                        raise AssertionError("unsupported original member type")
                    need(row==before[member_info.name],"every original byte, mode and link target: "+member_info.name)
                    observed[member_info.name]=row
            while stream.read(1024*1024):pass
        need(observed==before,"entire original PAX member census")
    need(pin(a.output)==expected,"reconstructed ZIP unchanged after complete readback")
    files=sum(row["type"]=="file"for row in before.values())
    total=sum(row.get("bytes",0)for row in before.values())
    need(files==verification["files"] and total==verification["original_bytes"],
         "complete original file and logical-byte totals")
    report=dict(status="PASS_COMPLETE_IMMUTABLE_TRANSFER_ZIP_XZ_PAX_AND_EVERY_ORIGINAL_MEMBER",
        archive=dict(path=str(a.output),**expected),source_remote_path=remote_path,
        source_remote_version=a.expected_version,chunks=chunks,whole_original_zip_sha256_verified=True,
        every_zip_member_crc_and_eof=True,entire_original_pax=tar_expected,
        all_original_paths_bytes_modes_and_links_verified=True,
        entries=len(before),files=files,original_bytes=total,zip_members=identities,
        original_gzip_bytes_downloaded=False,whole_original_pax_bytes_preserved=True,
        numerical_qualification_added_by_preservation=False,library_saved=False,
        verifier=pin(Path(__file__).resolve()))
    a.report.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in ("status","archive","entries","files","original_bytes")},sort_keys=True))

if __name__=="__main__":main()
