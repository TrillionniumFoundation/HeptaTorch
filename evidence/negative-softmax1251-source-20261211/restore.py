#!/usr/bin/env python3
"""Restore the complete source-only publication archive without links or overwrite."""
import argparse, hashlib, json, os, pathlib, stat, tarfile

def sha(data): return hashlib.sha256(data).hexdigest()
def gitsha(data): return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def need(ok, why):
    if not ok: raise ValueError(why)
def safe_name(value):
    p=pathlib.PurePosixPath(value)
    need(isinstance(value,str) and value and not p.is_absolute() and ".." not in p.parts and str(p)==value, "unsafe archive path")
    return p
def run(catalog_path, archive_path, archive_index_path, output):
    catalog_raw=catalog_path.read_bytes()
    catalog=json.loads(catalog_raw)
    index=json.loads(archive_index_path.read_bytes())
    need(index["catalog_sha256"]==sha(catalog_raw),"catalog SHA")
    archive_raw=archive_path.read_bytes()
    need(index["archive"]["sha256"]==sha(archive_raw) and index["archive"]["bytes"]==len(archive_raw)
         and index["archive"]["git_blob_sha1"]==gitsha(archive_raw),"archive full bytes")
    need(catalog["schema"]=="heptatorch.complete-source-originals.v1","catalog schema")
    rows=catalog["members"]
    names=[x["archive_path"] for x in rows]
    need(len(names)==len(set(names))==catalog["member_count"],"member census")
    need(sum(x["bytes"] for x in rows)==catalog["original_bytes"],"byte census")
    for row in rows: safe_name(row["archive_path"])
    need(not output.exists() and not output.is_symlink(),"output must be absent")
    output.mkdir(parents=True)
    expected={x["archive_path"]:x for x in rows}
    seen=set()
    with tarfile.open(archive_path,"r:xz") as archive:
        for member in archive:
            name=member.name
            safe_name(name)
            need(member.isfile() and not member.islnk() and not member.issym(),"regular files only")
            need(name in expected and name not in seen,"unexpected or duplicate archive member")
            row=expected[name]
            need(member.size==row["bytes"] and stat.S_IMODE(member.mode)==row["mode"],"tar header")
            reader=archive.extractfile(member)
            need(reader is not None,"missing member reader")
            data=reader.read()
            need(len(data)==row["bytes"] and sha(data)==row["sha256"] and gitsha(data)==row["git_blob_sha1"],"member contents")
            target=output.joinpath(*pathlib.PurePosixPath(name).parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            need(target.resolve().is_relative_to(output.resolve()),"escaped target")
            fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row["mode"])
            try:
                with os.fdopen(fd,"wb",closefd=True) as stream:
                    stream.write(data); stream.flush(); os.fsync(stream.fileno())
                os.chmod(target,row["mode"])
            except BaseException:
                raise
            st=target.lstat()
            need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not target.is_symlink(),"restored single-link regular file")
            need(stat.S_IMODE(st.st_mode)==row["mode"],"restored mode")
            restored=target.read_bytes()
            need(restored==data and sha(restored)==row["sha256"],"restored full bytes")
            seen.add(name)
    need(seen==set(expected),"missing archive members")
    actual={p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    need(actual==set(expected),"output exact census")
    need(not any(p.is_symlink() for p in output.rglob("*")),"output symlinks")
    return {"status":"PASS_COMPLETE_MEMBER_ROUNDTRIP","members":len(rows),
            "original_bytes":catalog["original_bytes"],"archive_sha256":index["archive"]["sha256"],
            "catalog_sha256":sha(catalog_raw),"all_bytes_sha256_git_sha1_modes_verified":True,
            "all_restored_files_are_independent_regular_single_link":True,
            "output":str(output),"source_or_native_qualification":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--catalog",required=True,type=pathlib.Path)
    p.add_argument("--archive",required=True,type=pathlib.Path)
    p.add_argument("--index",required=True,type=pathlib.Path)
    p.add_argument("--out",required=True,type=pathlib.Path)
    p.add_argument("--report",required=True,type=pathlib.Path)
    a=p.parse_args()
    result=run(a.catalog,a.archive,a.index,a.out)
    raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    with a.report.open("xb") as f: f.write(raw)
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__": main()
