#!/usr/bin/env python3
"""Seal the actual failed v2 raw publication controls without requalifying it."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import shutil
import stat
import sys
import tarfile

ASSEMBLER_SHA="0f30a499d50c258f7e9a1ac0070abdb9bfafe223ae2db1a7fbd27d0a2f90cd7c"
REPORT_SHA="6c36756d07a36b728b609c5db7645b8477550a749a74deb61932af6c5af01759"
JOB="1a278f5e829-10ced-1cdf3"
ROOT=Path("/data/heptatorch-1b03-sum2-publication-v2/complete-assembly-v2")
def need(v,m):
    if not v:raise AssertionError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete failed publication evidence")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete failed evidence")
    return raw
def identity(p):
    raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(p):return dict(**identity(p),mode=stat.S_IMODE(Path(p).stat().st_mode))
def load(p):return json.loads(read(p))
def save(p,value):
    with Path(p).open("x") as f:
        json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def population(root):
    result={}
    for directory,dirs,names in os.walk(root,followlinks=False):
        here=Path(directory)
        if here==root:dirs[:]=[d for d in dirs if d!="objects"]
        for d in dirs:need((here/d).is_dir() and not (here/d).is_symlink(),"ordinary original evidence directory")
        for name in names:
            p=here/name;need(p.is_file() and not p.is_symlink(),"ordinary original evidence file");result[str(p.relative_to(root))]=p
    return result
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("assembly","assembler","authority","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original failure sealing")
    os.umask(0o077);root=a.assembly.resolve(strict=True);assembler=a.assembler.resolve(strict=True);authority=a.authority.resolve(strict=True)
    need(root==ROOT and identity(assembler)["sha256"]==ASSEMBLER_SHA,"exact failed producer and output")
    need(identity(root/"report.json")==dict(bytes=594225,sha256=REPORT_SHA),"whole original terminal failure report")
    report=load(root/"report.json");doc=load(authority)
    need(report["status"]=="FAIL_OR_INDETERMINATE_COMPLETE_RAW_PUBLICATION" and report["source"]==identity(assembler)
        and not (root/"prepared.json").exists(),"preserve actual pre-commit failure")
    q=doc["request"];launch=json.loads(doc["launch_raw"]["content"][0]["text"]);job=launch["job"];state=json.loads(doc["status_raw"]["content"][0]["text"])
    need(q["host"]==job["host"]=="desktop" and q["executable"]==job["executable"]=="/usr/bin/python3.12"
        and q["args"]==job["args"] and q["idempotency_key"]==job["idempotency_key"]
        and job["id"]==state["job_id"]==JOB and job["launch_state"]=="launched"
        and job["launch_error"] is None and launch["launch"]["ok"] is True and launch["local_record_pending"] is False
        and job["env_keys"]==[] and job["cwd"] is None,"actual original exact failed launch")
    need(q["args"][:3]==["-I","-S","-B"] and q["args"][3]==str(assembler)
        and q["args"][q["args"].index("--output")+1]==str(root),"original failed argv producer and destination")
    need(state["state"]=="failed" and state["exit_code"]==1 and state["output_complete"] is True and state["output_durable"] is True
        and state["terminal_publication_confirmed"] is True and state["cancelled"] is False and state["timed_out"] is False,"actual failed terminal remains failed")
    streams={"stdout":bytearray(),"stderr":bytearray()};offsets={"stdout":0,"stderr":0};last={}
    for raw in doc["pages_raw"]:
        page=json.loads(raw["content"][0]["text"]);need(page["job_id"]==JOB,"original failed stream identity")
        for name in offsets:
            item=page[name];data=bytes.fromhex(item["bytes_hex"])
            need(data==item["text"].encode() and item["offset"]==offsets[name] and item["next_offset"]==offsets[name]+len(data),"complete original failed stream pagination")
            offsets[name]=item["next_offset"];streams[name].extend(data);last[name]=item
    for name in offsets:
        need(last[name]["eof"] is True and last[name]["size"]==offsets[name]
            and state["log_bytes"][name]==dict(seen=offsets[name],stored=offsets[name])
            and state["log_synced"][name] is True and state["log_truncated"][name] is False
            and state["log_errors"][name] is None,"complete durable failed stdout and stderr")
    need(offsets==dict(stdout=0,stderr=1110) and b"AssertionError: Git assembly operation failed;" in streams["stderr"],"exact original failed terminal streams")
    need(len(report["steps"])==39 and report["steps"][-1]["argv"][0]=="read-tree"
        and report["steps"][-1]["argv"][1].startswith("--prefix=") and report["steps"][-1]["exit_code"]==128,"original failed lazy-fetch operation")
    for i,step in enumerate(report["steps"]):
        for name in ("stdout","stderr"):
            need(identity(root/"git"/(str(i).zfill(3)+"."+name))==step[name],"all complete original raw Git command streams")
    manifest=Path(q["args"][q["args"].index("--manifest")+1]).resolve(strict=True)
    need(identity(manifest)==report["input_manifest"],"same whole original input")
    out=a.output.absolute();need(out.is_relative_to(Path("/data")) and not out.is_relative_to(root),"new independent failure archive directory")
    need(shutil.disk_usage(out.parent).free>=12*1024**3,"ten GiB reserve plus archive margin");out.mkdir(parents=True,exist_ok=False)
    original=population(root);sources={"failed-assembly/"+name:p for name,p in original.items()}
    sources.update({"inputs/input-manifest.json":manifest,"inputs/actual-failure-authority.json":authority,
        "producer/assemble_complete_boundary215_raw_v2.py":assembler,"producer/seal_failed_boundary215_publication_v2.py":Path(__file__).resolve()})
    pins={name:pin(path) for name,path in sources.items()}
    manifest_path=out/"files.json";save(manifest_path,dict(schema="heptatorch.boundary215.failed-publication-files.v1",
        files=pins,source_paths={name:str(p) for name,p in sources.items()},excluded_directory="failed-assembly/objects",
        excluded_reason="regenerable Git object database retained at its original path; all original failed publication control bytes included",
        total_original_bytes=sum(x["bytes"] for x in pins.values())))
    sources["files.json"]=manifest_path;pins["files.json"]=pin(manifest_path)
    partial=out/"complete.tar.xz.partial";archive=out/"complete.tar.xz"
    with lzma.open(partial,"xb",preset=6) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|") as tar:
            for name,path in sorted(sources.items()):
                raw=read(path);need(pin(path)==pins[name],"all original failed evidence bytes unchanged")
                m=tarfile.TarInfo(name);m.size=len(raw);m.mode=pins[name]["mode"];m.mtime=0;tar.addfile(m,io.BytesIO(raw))
    os.rename(partial,archive);seen=set()
    with tarfile.open(archive,"r:xz") as tar:
        for m in tar:
            need(m.isfile() and m.name in pins and m.name not in seen,"all and only ordinary failed proof members")
            raw=tar.extractfile(m).read();p=pins[m.name]
            need(m.size==len(raw)==p["bytes"] and hashlib.sha256(raw).hexdigest()==p["sha256"] and m.mode==p["mode"],"every original failed proof member fully read back");seen.add(m.name)
    need(seen==set(pins) and set(population(root))==set(original),"whole original failed proof census unchanged")
    for name,path in sources.items():need(pin(path)==pins[name],"every original failed proof input unchanged after archive")
    raw=read(archive);receipt=dict(schema="heptatorch.boundary215.failed-publication-archive-receipt.v1",
        status="PASS_COMPLETE_FAILED_PUBLICATION_ARCHIVE_READBACK",original_publication_state="failed",original_publication_exit_code=1,
        original_publication_requalified=False,original_job_id=JOB,original_report=identity(root/"report.json"),
        archive=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()),
        manifest=identity(manifest_path),files=len(pins)-1,tar_members=len(pins),total_original_bytes=sum(x["bytes"] for n,x in pins.items() if n!="files.json"),
        all_original_inputs_unchanged=True,every_archive_member_fully_read_back=True,all_git_command_streams_preserved=True,
        native_executed=False,remote_publication_claimed=False)
    save(out/"archive-receipt.json",receipt);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=="__main__":main()
