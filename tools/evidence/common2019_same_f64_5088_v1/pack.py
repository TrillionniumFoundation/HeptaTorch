#!/usr/bin/env python3
"""Archive original5088, its sources and ancestry, and verify every tar/XZ byte."""
import argparse, contextlib, hashlib, io, json, lzma, os, stat, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={"archive_evidence.py":"6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598","archive_readback.py":"8f14de7c1d0b79a21afb6560c26fb7f2e3f8fa9b0bb39644ded8a8f6d6b151ed"}
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(path):
    with Path(path).open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()
def load(name):
    path=HERE/name;raw=path.read_bytes()
    need(sha(path)==PINS[name],"fixed complete transport source")
    m=types.ModuleType("transport_"+path.stem);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def dump(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,indent=2,sort_keys=True,allow_nan=False);stream.write("\n")
def original_census(manifest):
    names=[]
    def visit(p,name):
        names.append(name)
        if p.is_dir() and not p.is_symlink():
            for child in sorted(p.iterdir(),key=lambda q:os.fsencode(q.name)):
                visit(child,name+"/"+child.name)
    for name in manifest["requested_inputs"]:
        root,rel=name.split("/",1);visit(Path(manifest["source_roots"][root])/rel,name)
    need(names==[r["path"] for r in manifest["members"]],"entire original census unchanged")
    for r in manifest["members"]:
        label,rel=r["path"].split("/",1);p=Path(manifest["source_roots"][label])/rel;s=p.lstat()
        need(format(stat.S_IMODE(s.st_mode),"04o")==r["mode"] and s.st_uid==r["uid"]
             and s.st_gid==r["gid"] and s.st_mtime_ns==r["mtime_ns"],"exact original metadata")
        if r["kind"]=="file":
            need(stat.S_ISREG(s.st_mode) and s.st_size==r["size"] and sha(p)==r["sha256"],
                 "whole original file unchanged")
        elif r["kind"]=="directory":need(stat.S_ISDIR(s.st_mode),"original directory")
        else:need(r["kind"]=="symlink" and p.is_symlink() and os.readlink(p)==r["target"],"original link")

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--plan",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated strict archive")
    raw=a.plan.read_bytes();plan=json.loads(raw)
    need(set(plan)=={"roots","includes","required_reports"},"complete explicit archive plan")
    for path,minimum in ((str(a.output.absolute().parent),20*(1<<30)),("/",1<<30)):
        s=os.statvfs(path);need(s.f_bavail*s.f_frsize>=minimum,"required free capacity "+path)
    required=[]
    for item in plan["required_reports"]:
        data=Path(item["path"]).read_bytes();report=json.loads(data)
        need(report["status"]==item["status"],"retain exact original success or failure status")
        if "sha256" in item:need(hashlib.sha256(data).hexdigest()==item["sha256"],"exact required report pin")
        required.append(dict(item,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"plan.json",plan)
    original=load("archive_evidence.py").pack(a.output/"original-tar",plan["roots"],plan["includes"])
    need(original["missing_inputs"]==[],"every requested source and raw record exists")
    prior=sys.argv;printed=io.StringIO()
    try:
        sys.argv=[str(HERE/"archive_readback.py"),"--directory",str(a.output/"original-tar")]
        with contextlib.redirect_stdout(printed):code=load("archive_readback.py").main()
    finally:sys.argv=prior
    (a.output/"original-readback.stdout").write_text(printed.getvalue())
    proof=json.loads((a.output/"original-tar/archive-readback.json").read_bytes())
    need(code==0 and proof["status"]=="PASS_COMPLETE_ARCHIVE_MEMBER_READBACK"
         and proof["missing_inputs"]==[] and proof["archive"]==original["archive"],"complete original archive readback")
    plain=a.output/"original-tar/native-evidence.tar";packed=a.output/"complete.tar.xz"
    with plain.open("rb") as incoming,lzma.open(packed,"wb",preset=6) as outgoing:
        for block in iter(lambda:incoming.read(1<<20),b""):outgoing.write(block)
    h=hashlib.sha256();size=0
    with lzma.open(packed,"rb") as incoming:
        for block in iter(lambda:incoming.read(1<<20),b""):h.update(block);size+=len(block)
    need(size==original["archive"]["size"] and h.hexdigest()==original["archive"]["sha256"],
         "every decoded XZ tar byte and final CRC identical to verified original")
    original_census(original);need(a.plan.read_bytes()==raw,"fixed input archive plan unchanged")
    packed_pin={"path":packed.name,"bytes":packed.stat().st_size,"sha256":sha(packed)}
    files={"schema":"heptatorch.common2019.same-f645088.complete-archive.v1","qualification":"transport-only",
           "compressed_archive":packed_pin,"original_archive_manifest":original,
           "original_archive_readback":proof,"required_reports":required}
    dump(a.output/"files.json",files)
    receipt={"schema":"heptatorch.common2019.same-f645088.archive-receipt.v1",
             "status":"PASS_COMPLETE_ORIGINAL_TAR_AND_XZ_READBACK","qualification":"transport-only",
             "archive":packed_pin,"manifest":{"bytes":(a.output/"files.json").stat().st_size,
                 "sha256":sha(a.output/"files.json")},"files":proof["files"],
             "original_file_bytes":proof["file_bytes_read"],"members":proof["members"],
             "all_member_names_modes_metadata_and_bytes_read":True,"all_decoded_tar_bytes_read":True,
             "all_original_inputs_unchanged":True,"missing_inputs":[],"native_qualification_inferred":False,
             "transport_sources":dict(PINS,driver={"bytes":Path(__file__).stat().st_size,"sha256":sha(__file__)})}
    dump(a.output/"archive-receipt.json",receipt);print(json.dumps(receipt,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
