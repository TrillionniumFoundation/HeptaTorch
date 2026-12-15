#!/usr/bin/env python3
"""Preserve complete union controls and map every raw batch to its whole archived bytes."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import shutil
import stat
import tarfile
import sys

SOURCE_SHA="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE_SHA="8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
def need(v,m):
    if not v:raise AssertionError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary immutable complete evidence")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole physical evidence unchanged during read")
    return raw
def identity(p):
    raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pin(p):
    q=Path(p);s=q.stat();return dict(**identity(q),mode=stat.S_IMODE(s.st_mode))
def document(p):return json.loads(read(p))
def save(p,v):
    with Path(p).open("x") as f:
        json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def files(root):
    root=Path(root).resolve(strict=True);out={}
    for p in sorted(root.rglob("*")):
        s=p.lstat();need(stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode),"regular evidence population without symlinks or special files")
        if p.is_file():out[str(p.relative_to(root))]=p
    return out
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("first","workers-manifest","union-output","authority-directory","union-authority","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated control archiving")
    os.umask(0o077);manifest_path=a.workers_manifest.resolve(strict=True);manifest=document(manifest_path)
    union_root=a.union_output.resolve(strict=True);union_path=union_root/"report.json";union=document(union_path)
    need(union["status"]=="PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RECOVERED_RAW_REPLAYS"
        and union["full29920_qualification_complete"] is True and union["completed_cases"]==29920
        and union["completed_batches"]==484 and union["source_sha256"]==SOURCE_SHA and union["native_sha256"]==NATIVE_SHA
        and union["workers_manifest"]==identity(manifest_path),"only complete actual unchanged numerical/Owner union may be archived")
    need(manifest["schema"]=="heptatorch.boundary215.accepted-recovery-workers.v1"
        and [x["worker_id"] for x in manifest["workers"]]==list(range(8)),"exact eight accepted worker outputs")
    authority_path=a.union_authority.resolve(strict=True);authority=document(authority_path)
    state=json.loads(authority["status_raw"]["content"][0]["text"])
    need(state["state"]=="succeeded" and state["exit_code"]==0 and state["output_complete"] is True
        and state["output_durable"] is True and state["terminal_publication_confirmed"] is True,
        "actual complete terminal union authority retained")
    out=a.output.absolute();need(out.is_relative_to(Path("/data")),"all new complete archive files on data")
    need(shutil.disk_usage(out.parent).free>=12*1024**3,"at least ten GiB remains plus two GiB archive margin")
    out.mkdir(parents=True,exist_ok=False)
    sources={};roots={};batches=[];raw_original={};seen_cases=set();seen_batches={0}
    def add(label,path):
        need(label not in sources and not Path(label).is_absolute() and ".." not in Path(label).parts,"unique confined complete control member")
        sources[label]=Path(path).resolve(strict=True)
    for label,root in (("first64",a.first),("union",union_root),("authorities",a.authority_directory)):
        root=Path(root).resolve(strict=True);population=files(root);roots[label]=(root,set(population))
        for name,path in population.items():add(label+"/"+name,path)
    add("inputs/workers-manifest.json",manifest_path)
    if authority_path not in sources.values():add("inputs/union-authority.json",authority_path)
    add("producer/seal_complete_boundary215_union_controls_v1.py",Path(__file__).resolve())
    native_excluded=0
    for entry in manifest["workers"]:
        i=entry["worker_id"];root=Path(entry["output"]).resolve(strict=True);record=root/"record";phase=document(record/"report.json")
        accepted=next(x for x in union["processes"] if x.get("worker_id")==i)
        need(accepted["output"]==str(root) and accepted["phase"]==identity(record/"report.json")
            and accepted["outer"]==identity(root/"report.json"),"whole accepted original worker reports")
        raw_files={};archive_paths={}
        expected=[b for b in phase["checkpoints"]]
        for cp in expected:
            batch=cp["batch"];index=batch["index"];name=batch["name"];archive=cp["archive"];count=len(batch["indices"])
            need(index>0 and (index-1)%8==i and index not in seen_batches
                and not seen_cases.intersection(batch["indices"]),"whole exact accepted raw batch population")
            seen_batches.add(index);seen_cases.update(batch["indices"])
            archive_path=record/archive["file"];raw=read(archive_path)
            blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            need(len(raw)==archive["bytes"] and hashlib.sha256(raw).hexdigest()==archive["sha256"]
                and blob==archive["git_blob_sha1"],"whole original complete compressed raw archive unchanged")
            mp=record/archive["manifest"];need(identity(mp)==archive["manifest_identity"],"whole original native file census")
            md=document(mp);native=md["original_native_files"];raw_root=Path(md["original_native_record"]).resolve(strict=True)
            need(set(native).issubset(md["files"]),"all captured native files are archive members")
            for rel,original in native.items():
                need(rel.startswith(name+"/"),"original complete native batch prefix")
                path=raw_root/rel;now=pin(path)
                need(now=={k:original[k] for k in ("bytes","sha256","mode")},"every original full native file still equals archived raw census")
                raw_original[str(path)]=now
                candidate=record/rel
                if candidate.exists():
                    need(pin(candidate)==now,"every current local native duplicate equals whole archived original")
                    raw_files[str(candidate.relative_to(root))]=dict(archive=index,member=rel,identity=now)
            archive_paths[str(archive_path.relative_to(root))]=dict(bytes=len(raw),sha256=archive["sha256"],git_blob_sha1=blob)
            batches.append(dict(batch=index,worker_id=i,cases=count,indices=batch["indices"],
                archive_source=str(archive_path),archive_identity=archive_paths[str(archive_path.relative_to(root))],
                git_path="reports/zero_stride_length2_native_v1/actual-recovered29920/worker-"+str(i)+"/batches/"+name+".tar.gz",
                manifest=identity(mp),raw_files=len(native),original_native_record=str(raw_root)))
        population=files(root);roots["worker-"+str(i)]=(root,set(population))
        for name,path in population.items():
            if name in raw_files:
                native_excluded+=1;continue
            if name in archive_paths:continue
            need(not name.startswith("record/batch-") and not name.startswith("record/sealed/"),"no unindexed native files or incomplete raw archive omitted")
            add("worker-"+str(i)+"/"+name,path)
    need(sorted(seen_batches)==list(range(484)) and sorted(seen_cases)==list(range(64,29920))
        and sum(x["cases"] for x in batches)==29856,"all remaining raw cases and batches exactly once after complete first64")
    coverage=dict(schema="heptatorch.boundary215.complete-control-archive-coverage.v1",
        actual_union=identity(union_path),first64_preserved_in_full=True,
        original_complete_native_files_mapped_without_deleting_anything=native_excluded,
        raw_batches=sorted(batches,key=lambda x:x["batch"]),raw_batch_count=483,raw_case_count=29856,
        complete_union_cases=29920,native_raw_omitted_from_all_evidence=False,
        raw_archives_still_require_separate_confirmed_remote_publication=True)
    coverage_path=out/"batch-coverage.json";save(coverage_path,coverage);add("batch-coverage.json",coverage_path)
    pins={name:pin(path) for name,path in sources.items()}
    manifest_output=out/"files.json";save(manifest_output,dict(schema="heptatorch.boundary215.union-control-files.v1",
        files=pins,control_source_paths={name:str(path) for name,path in sources.items()},
        total_original_bytes=sum(x["bytes"] for x in pins.values())))
    sources["files.json"]=manifest_output;pins["files.json"]=pin(manifest_output)
    temporary=out/"complete-controls.tar.xz.partial";archive=out/"complete-controls.tar.xz"
    with lzma.open(temporary,"xb",preset=6) as compressed:
        with tarfile.open(fileobj=compressed,mode="w|") as tar:
            for name,path in sorted(sources.items()):
                raw=read(path);need(pin(path)==pins[name],"all complete control bytes unchanged")
                member=tarfile.TarInfo(name);member.size=len(raw);member.mode=pins[name]["mode"];member.mtime=0
                tar.addfile(member,io.BytesIO(raw))
    os.rename(temporary,archive);seen=set()
    with tarfile.open(archive,"r:xz") as tar:
        for member in tar:
            need(member.isfile() and member.name in pins and member.name not in seen,"all and only complete ordinary archive members")
            raw=tar.extractfile(member).read();p=pins[member.name]
            need(len(raw)==member.size==p["bytes"] and hashlib.sha256(raw).hexdigest()==p["sha256"] and member.mode==p["mode"],
                "every full complete control archive member actually read back")
            seen.add(member.name)
    need(seen==set(pins),"whole control archive population")
    for label,(root,population) in roots.items():need(set(files(root))==population,"all source evidence populations unchanged")
    for name,path in sources.items():need(pin(path)==pins[name],"all complete source controls unchanged after archive")
    for path,p in raw_original.items():need(pin(path)==p,"every original complete raw native file remains unchanged after control archive")
    raw=read(archive);receipt=dict(schema="heptatorch.boundary215.complete-control-archive.receipt.v1",
        status="PASS_COMPLETE_UNION_CONTROL_ARCHIVE_AND_ALL_RAW_BATCH_MAPPING",
        files=len(pins),uncompressed_bytes=sum(x["bytes"] for x in pins.values()),
        archive=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()),
        manifest=identity(manifest_output),batch_coverage=identity(coverage_path),
        whole_actual_union_report=identity(union_path),whole_actual_union_authority=identity(authority_path),
        every_archive_member_fully_read_back=True,all_original_input_files_unchanged=True,
        native_executed_by_archiver=False,raw_remote_publication_complete_claimed=False,full_pytorch_rewrite_complete=False)
    save(out/"archive-receipt.json",receipt);print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=="__main__":main()
