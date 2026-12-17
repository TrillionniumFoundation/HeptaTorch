#!/usr/bin/env python3
"""Retain all completed linker CI files with a whole-file inventory and readback."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import zipfile

FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path):
    a=path.lstat()
    if not stat.S_ISREG(a.st_mode) or a.st_nlink!=1:raise ValueError("single-link regular original")
    b=path.read_bytes();c=path.lstat()
    if any(getattr(a,k)!=getattr(c,k) for k in FIELDS):raise ValueError("original changed during whole read")
    return b,dict(**identity(b),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k) for k in FIELDS})
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--name",required=True);a=ap.parse_args()
    root=a.root.resolve(strict=True);out=a.output.absolute()
    if root==out or root in out.parents or Path(a.name).name!=a.name:raise ValueError("separate fresh output and basename")
    out.mkdir(parents=True,exist_ok=False)
    records={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():raise ValueError("no symlinks in complete original population")
        if p.is_file():
            _,fact=stable(p);records[str(p.relative_to(root))]=dict(**fact,source_path=str(p))
    total=sum(r["bytes"] for r in records.values())
    if shutil.disk_usage(out).free<total+(256<<20):raise ValueError("enough complete-original archive space")
    manifest=dict(schema="heptatorch.linker-lookup-hoist.complete-original-archive.v1",
        files=records,file_count=len(records),complete_bytes=total,all_original_inputs_and_outputs=True,
        original_root=str(root),new_native_execution=False,full_pytorch_rewrite_complete=False)
    manifest_raw=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode()
    archive=out/a.name
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for name,row in records.items():
            raw,fact=stable(root/name)
            if fact!={k:v for k,v in row.items() if k!="source_path"}:raise ValueError("original changed before archive")
            info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|row["mode"])<<16
            info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw)
        info=zipfile.ZipInfo("MANIFEST.json");info.create_system=3;info.external_attr=(stat.S_IFREG|0o444)<<16
        info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,manifest_raw)
    with zipfile.ZipFile(archive) as z:
        if len(z.infolist())!=len(records)+1 or set(z.namelist())!=set(records)|{"MANIFEST.json"}:raise ValueError("whole archive population")
        if z.read("MANIFEST.json")!=manifest_raw:raise ValueError("complete archive manifest")
        for name,row in records.items():
            info=z.getinfo(name);raw=z.read(info)
            if identity(raw)!={k:row[k] for k in ("bytes","sha256")} or stat.S_IMODE(info.external_attr>>16)!=row["mode"]:raise ValueError("whole SHA/mode/CRC/EOF")
            _,fact=stable(root/name)
            if fact!={k:v for k,v in row.items() if k!="source_path"}:raise ValueError("whole original physical identity after archive")
    raw,fact=stable(archive)
    result=dict(status="PASS_COMPLETE_ORIGINALS_AND_ARCHIVE_READBACK",archive=str(archive),**fact,
        original_files=len(records),zip_members=len(records)+1,complete_original_bytes=total,
        manifest=identity(manifest_raw),every_SHA_mode_CRC_EOF=True,all_original_physical_identities_unchanged=True)
    (out/"readback.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()

