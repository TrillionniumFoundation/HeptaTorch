#!/usr/bin/env python3
"""Archive complete scalar1893 execution and all original fixed inputs."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile


def identity(path):
    before=path.lstat()
    if not stat.S_ISREG(before.st_mode):raise ValueError("ordinary file required")
    digest=hashlib.sha256();size=0
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):digest.update(block);size+=len(block)
    after=path.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    if sig(before)!=sig(after) or size!=before.st_size:raise ValueError("file changed")
    return dict(bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode))


def main():
    p=argparse.ArgumentParser();p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();root=args.repository.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    sources={}
    def directory(prefix,path):
        for file in sorted(path.rglob("*")):
            if file.is_file():sources[prefix+"/"+str(file.relative_to(path))]=file
    names=["scalar1893-cold1","scalar1893-cold2","scalar1893-cold1-process","scalar1893-cold2-process",
           "scalar1893-matrix-v1","scalar1893-matrix-v2","scalar1893-matrix-v1-process","scalar1893-matrix-v2-process",
           "scalar1893-smoke-v1","scalar1893-controllers"]
    for name in names:directory("builds/"+name,root/"builds"/name)
    directory("reference",args.reference.resolve(strict=True))
    for relative in ["tools/current_runtime/scalar_i64_decimal_v1","tests/scalar_i64_decimal_v1"]:
        directory("repository/"+relative,root/relative)
    sources["repository/tools/archive_scalar1893_v1.py"]=Path(__file__).resolve()
    for name in ["scalar1893-cold1","scalar1893-cold2"]:
        for rel,key in [("native/build.json","inputs"),("composed/source-admission.json","inputs"),("candidate.json","source_files")]:
            doc=json.loads((root/"builds"/name/rel).read_text())
            for file,entry in doc[key].items():
                path=Path(file);observed=identity(path)
                if observed["bytes"]!=entry["bytes"] or observed["sha256"]!=entry["sha256"]:
                    raise ValueError("whole original bound build input")
                sources["bound-inputs/"+str(path).lstrip("/")]=path
    entries={name:identity(path) for name,path in sorted(sources.items())}
    manifest=dict(schema="heptatorch.scalar1893.complete-original-archive.v1",files=entries,
                  count=len(entries),bytes=sum(x["bytes"] for x in entries.values()))
    raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(out/"MANIFEST.json").write_bytes(raw)
    archive=out/"scalar1893-complete-originals.tar.xz"
    with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,
                   filters=[dict(id=lzma.FILTER_LZMA2,dict_size=1<<24,preset=6)]) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
            def add(name,data,mode):
                info=tarfile.TarInfo(name);info.size=len(data);info.mode=mode;info.mtime=0
                tar.addfile(info,io.BytesIO(data))
            add("MANIFEST.json",raw,0o644)
            for name,path in sorted(sources.items()):
                if identity(path)!=entries[name]:raise ValueError("source changed before archive")
                add(name,path.read_bytes(),entries[name]["mode"])
    seen=set()
    with lzma.open(archive,"rb") as compressed:
        with tarfile.open(fileobj=compressed,mode="r|") as tar:
            for member in tar:
                if not member.isfile() or member.name in seen:raise ValueError("exact ordinary unique member")
                seen.add(member.name);body=tar.extractfile(member).read()
                if member.name=="MANIFEST.json":
                    if body!=raw:raise ValueError("whole embedded manifest")
                elif dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),mode=member.mode)!=entries[member.name]:
                    raise ValueError("whole original member readback")
    if seen!=set(entries)|{"MANIFEST.json"}:raise ValueError("complete original census")
    for name,path in sources.items():
        if identity(path)!=entries[name]:raise ValueError("live original changed after archive")
    receipt=dict(status="PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_CENSUS_READBACK",archive=identity(archive),
        originals=manifest["count"],original_bytes=manifest["bytes"],archive_members=len(seen),
        includes_two_complete_cold_builds=True,includes_both_successful_full_runs=True,
        includes_initial_unqualified_smoke_failure=True,original_smoke_child_terminal_receipt_missing=True,
        manifest=identity(out/"MANIFEST.json"),full_pytorch_rewrite_complete=False)
    (out/"READBACK.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print(json.dumps(receipt,sort_keys=True))


if __name__=="__main__":main()
