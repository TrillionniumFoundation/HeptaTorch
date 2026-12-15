#!/usr/bin/env python3
"""Restore exact retained sixdtype select_scatter archives; no compiler, native, replay or Torch process."""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback

MAX_LZMA_MEMORY = 256 << 20
MAX_TAR_BYTES = 128 << 20
MAX_MEMBER_BYTES = 16 << 20
SOURCE_SCHEMA = "heptatorch.select-scatter60006.sixdtype.retained-archive-transport.v1"

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def physical(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink,
            st.st_size, st.st_mtime_ns, st.st_ctime_ns]

def relative(value):
    p=PurePosixPath(value)
    need(isinstance(value,str) and value and "\\" not in value and not p.is_absolute()
         and str(p)==value and ".." not in p.parts, "canonical contained relative name")
    return p

def read(path):
    path=Path(path).absolute();before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,
         "canonical original single-link input")
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),"same opened input")
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),"stable entire input fd")
    need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,"stable entire input path")
    return raw,dict(**identity(raw),mode=stat.S_IMODE(before.st_mode),physical=physical(before))

def document(raw):
    def pairs(rows):
        result={}
        for key,value in rows:
            need(key not in result,"unique JSON keys");result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))

def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(),0o600);need(stream.write(raw)==len(raw),"whole report write")
        stream.flush();os.fsync(stream.fileno())
    return identity(raw)

def whole_file(path):
    before=path.lstat();sha=hashlib.sha256();git=hashlib.sha1()
    git.update(b"blob "+str(before.st_size).encode()+b"\0");count=0
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),"same full fd")
        for chunk in iter(lambda:stream.read(1<<20),b""):
            count+=len(chunk);sha.update(chunk);git.update(chunk)
        need(physical(os.fstat(stream.fileno()))==physical(before),"stable EOF fd")
    need(physical(path.lstat())==physical(before) and count==before.st_size,"stable complete whole file")
    return dict(bytes=count,sha256=sha.hexdigest(),git_blob_sha1=git.hexdigest())

def unpack_xz(archive, target, cap):
    need(0<cap<=MAX_TAR_BYTES,"fixed complete decoded tar limit")
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=MAX_LZMA_MEMORY)
    total=0
    with archive.open("rb") as source, target.open("xb") as output:
        os.fchmod(output.fileno(),0o600)
        while not decoder.eof:
            data=source.read(65536) if decoder.needs_input else b""
            need(data or not decoder.needs_input,"complete original compressed stream")
            raw=decoder.decompress(data,max_length=min(1<<20,cap-total+1))
            total+=len(raw);need(total<=cap,"decoded-byte limit before any tar parsing")
            need(output.write(raw)==len(raw),"entire decoded block")
        need(not decoder.unused_data and not source.read(1),"one complete XZ stream and exact raw EOF")
        output.flush();os.fsync(output.fileno())
    need(total==target.stat().st_size,"whole decoded tar written")
    return total

def restore_stage(repo,out,stage,spec,inputs):
    relative(stage);manifest_name=str(relative(spec["manifest_path"]))
    raw,fact=read(repo/manifest_name)
    need(identity(raw)==spec["manifest"],"whole original complete member manifest")
    inputs[manifest_name]=fact;manifest=document(raw);members=manifest["members"]
    count=manifest["member_count"] if stage=="cold" else manifest["files"]
    size=manifest["member_bytes"] if stage=="cold" else manifest["bytes"]
    need(count==len(members)==spec["files"]
         and size==sum(row["bytes"] for row in members.values())==spec["member_bytes"],
         "all original manifest members")
    need(manifest["full_readback"] is True if stage=="cold" else
         manifest["original_files_unchanged"] is True and manifest["whole_archive_member_reread"] is True,
         "original cold or finite complete-readback declaration")
    archive=out/"archives"/(stage+".tar.xz")
    offset=0;seen_parts=set()
    with archive.open("xb") as stream:
        os.fchmod(stream.fileno(),0o600)
        for part in spec["parts"]:
            name=str(relative(part["path"]));need(name not in seen_parts,"unique transport part")
            seen_parts.add(name);carrier,cfact=read(repo/name);inputs[name]=cfact
            need(identity(carrier)==part["carrier"],"complete immutable base64 carrier")
            need(carrier.endswith(b"\n") and carrier.count(b"\n")==1,
                 "one complete canonical base64 line")
            decoded=base64.b64decode(carrier[:-1],validate=True)
            need(base64.b64encode(decoded)+b"\n"==carrier and identity(decoded)==part["raw"]
                 and part["offset"]==offset,"entire canonical transport chunk and position")
            need(stream.write(decoded)==len(decoded),"whole original chunk written")
            offset+=len(decoded)
        stream.flush();os.fsync(stream.fileno())
    need(whole_file(archive)==spec["archive"] and offset==spec["archive"]["bytes"],
         "original complete compressed archive bytes, SHA256 and Git identity")
    tar_path=out/"archives"/(stage+".original.tar")
    decoded=unpack_xz(archive,tar_path,spec["max_tar_bytes"])
    destination=out/"stages"/stage;destination.mkdir(mode=0o700)
    seen=set();rows={};total=0
    with tarfile.open(tar_path,"r:") as archive_reader:
        for item in archive_reader:
            name=str(relative(item.name));need(name in members and name not in seen,"exact original member population")
            expected=members[name];seen.add(name)
            need(item.isfile() and not item.islnk() and not item.issym()
                 and item.size==expected["bytes"] and 0<=item.size<=MAX_MEMBER_BYTES
                 and item.mode==expected["mode"],"ordinary complete original member type, length and mode")
            path=destination/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            need(path.parent.resolve(strict=True)==path.parent and not path.exists(),"new canonical destination")
            source=archive_reader.extractfile(item);need(source is not None,"complete original member stream")
            h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(item.size).encode()+b"\0");size=0
            with path.open("xb") as target:
                os.fchmod(target.fileno(),item.mode)
                while chunk:=source.read(1<<20):
                    size+=len(chunk);need(size<=item.size,"bounded member EOF")
                    h.update(chunk);g.update(chunk);need(target.write(chunk)==len(chunk),"whole original member write")
                target.flush();os.fsync(target.fileno())
            got=dict(bytes=size,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest())
            need(got=={k:expected[k] for k in got},"whole original member byte identities")
            check=whole_file(path)
            need(check==got and stat.S_IMODE(path.stat().st_mode)==expected["mode"] and path.stat().st_nlink==1,
                 "independent full restored member readback")
            rows[name]=dict(**got,mode=expected["mode"],restored_physical=physical(path.stat()),
                            original_physical=expected["physical"])
            total+=size
    need(seen==set(members) and total==spec["member_bytes"],"all original members read without omission")
    actual={str(p.relative_to(destination)) for p in destination.rglob("*") if p.is_file()}
    need(actual==set(members),"no extra restored regular file")
    need(not any(p.is_symlink() for p in destination.rglob("*")),"no restored symbolic alias")
    decoded_tar=whole_file(tar_path)
    need(decoded_tar["bytes"]==decoded,"complete bounded decoded temporary tar identity")
    tar_path.unlink()  # Only our new decoded temporary; immutable original XZ and every member remain.
    return dict(status="PASS_WHOLE_ORIGINAL_ARCHIVE_READBACK",archive=spec["archive"],
                decoded_tar=decoded_tar,decoded_temporary_removed_after_complete_readback=True,
                decoded_tar_bytes=decoded,files=len(rows),member_bytes=total,members=rows,
                original_physical_metadata_retained_as_history_only=True,
                restored_metadata_not_claimed_equal_to_history=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository",required=True,type=Path);p.add_argument("--config",required=True,type=Path)
    p.add_argument("--config-sha256",required=True);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated read-only archive transport process")
    repo=a.repository.resolve(strict=True);config_path=a.config.resolve(strict=True)
    need(config_path.is_relative_to(repo),"fixed config within full source repository")
    raw,fact=read(config_path);need(identity(raw)["sha256"]==a.config_sha256,"exact complete transport config")
    config=document(raw);need(config["schema"]==SOURCE_SCHEMA and set(config["stages"])==
                             {"cold","finite-native-v2","finite-pure-v2"},"exact three original execution stages")
    out=a.output.absolute();need(out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_relative_to(repo) and not repo.is_relative_to(out),"new disjoint restoration directory")
    out.mkdir(mode=0o700);(out/"archives").mkdir();(out/"stages").mkdir()
    inputs={str(config_path.relative_to(repo)):fact};result=dict(
        schema="heptatorch.select-scatter60006.sixdtype.restored-original-archives.v1",status="RUNNING",
        argv=sys.argv,orig_argv=sys.orig_argv,source_config=identity(raw),stages={},inputs=inputs,
        compiler_executed=False,native_executed=False,Torch_executed=False,original_process_rerun=False)
    try:
        for stage,spec in config["stages"].items():
            result["stages"][stage]=restore_stage(repo,out,stage,spec,inputs)
        for rel,before in inputs.items():
            _,after=read(repo/rel);need(after==before,"all original carriers and sources unchanged")
        result.update(status="PASS_ALL_THREE_RETAINED_ARCHIVES",
                      files=sum(x["files"] for x in result["stages"].values()),
                      member_bytes=sum(x["member_bytes"] for x in result["stages"].values()))
    except BaseException as error:
        result.update(status="FAIL_RESTORE_ORIGINALS_RETAINED",exception_type=type(error).__name__,
                      message=str(error),traceback=traceback.format_exc());raise
    finally:
        save(out/"restore-report.json",result)
    print(json.dumps({k:result[k] for k in ("status","files","member_bytes","compiler_executed","native_executed","Torch_executed")},sort_keys=True))
if __name__=="__main__":main()
