#!/usr/bin/env python3
"""Restore an externally pinned regular-file snapshot into a fresh directory."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def restore(archive,catalog,output,expected_archive_sha256,expected_catalog_sha256):
    archive,catalog,output=map(Path,(archive,catalog,output))
    raw=archive.read_bytes();cat=catalog.read_bytes()
    need(sha(raw)==expected_archive_sha256 and sha(cat)==expected_catalog_sha256,"external whole archive/catalog pins")
    doc=json.loads(cat);rows=doc["members"];expected={}
    for row in rows:
        name=row["path"];p=PurePosixPath(name)
        need(type(name) is str and not p.is_absolute() and p.as_posix()==name
             and all(x not in ("","..",".") for x in p.parts) and name not in expected,"safe unique member")
        need(type(row["mode"]) is int and 0<=row["mode"]<=0o777 and type(row["bytes"]) is int and row["bytes"]>=0,"regular mode and size")
        expected[name]=row
    need(len(expected)==doc["member_count"] and sum(r["bytes"] for r in rows)==doc["original_bytes"],"complete catalog denominators")
    need(output.is_absolute() and not output.exists() and not output.is_symlink() and output.parent.resolve()==output.parent,"fresh physical absolute output")
    with tarfile.open(archive,"r:xz") as tf:
        members=tf.getmembers()
        need(len(members)==len(expected) and len({m.name for m in members})==len(expected)
             and {m.name for m in members}==set(expected),"exact archive member census")
        for m in members:
            row=expected[m.name]
            need(m.isfile() and not m.issym() and not m.islnk() and m.size==row["bytes"]
                 and stat.S_IMODE(m.mode)==row["mode"],"regular exact member")
            with tf.extractfile(m) as f:buf=f.read()
            need(len(buf)==row["bytes"] and sha(buf)==row["sha256"],"whole member bytes")
        output.mkdir()
        for m in members:
            row=expected[m.name];p=output/m.name;p.parent.mkdir(parents=True,exist_ok=True)
            with tf.extractfile(m) as f,p.open("xb") as w:w.write(f.read())
            os.chmod(p,row["mode"]);st=p.lstat();buf=p.read_bytes()
            need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not p.is_symlink()
                 and stat.S_IMODE(st.st_mode)==row["mode"] and st.st_size==row["bytes"]
                 and sha(buf)==row["sha256"],"independent complete restored file")
    need({p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}==set(expected),"restored census")
    return dict(status="PASS_FULL_MEMBER_ROUNDTRIP",restored_files=len(expected),restored_bytes=doc["original_bytes"],
                all_bytes_modes_sha256_match=True,all_regular_single_link=True,
                archive_sha256=expected_archive_sha256,catalog_sha256=expected_catalog_sha256,native_executed=False)
def main():
    p=argparse.ArgumentParser()
    for n in ("archive","catalog","output","expected-archive-sha256","expected-catalog-sha256"):p.add_argument("--"+n,required=True)
    a=p.parse_args();print(json.dumps(restore(a.archive,a.catalog,a.output,a.expected_archive_sha256,a.expected_catalog_sha256),sort_keys=True))
if __name__=="__main__":main()
