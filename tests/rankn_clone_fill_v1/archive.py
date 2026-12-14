#!/usr/bin/env python3
"""Stream every fill gate original, failed attempt, bound input and selected build into xz."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REFERENCE_SHA="c3d27515bfe6543c0f466558d1a8673f0a132658ba53f91fe212c5d57a99f1e6"
raw=(HERE/"reference.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!=REFERENCE_SHA:raise AssertionError("whole reference/process reader")
ref=types.ModuleType("fill_archive_reference_reader");ref.__file__=str(HERE/"reference.py")
exec(compile(raw,ref.__file__,"exec"),ref.__dict__)
q=ref.q


def digest(stream):
    value=hashlib.sha256();count=0
    for block in iter(lambda:stream.read(1<<20),b""):value.update(block);count+=len(block)
    return dict(bytes=count,sha256=value.hexdigest())


def identity(path):
    path=Path(path);before=path.lstat()
    q.need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode),"ordinary canonical raw original")
    with path.open("rb") as stream:value=digest(stream)
    after=path.lstat();keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    q.need(all(getattr(before,k)==getattr(after,k)for k in keys) and value["bytes"]==before.st_size,
           "stable full raw original stream")
    return dict(value,mode=stat.S_IMODE(before.st_mode))


def observed(path):
    return {k:v for k,v in identity(path).items()if k!="mode"}


def matrix_receipts(matrix):
    report=q.document(q.read(matrix/"report.json"))
    q.need(report["schema"]=="heptatorch.clone-fill.supervised-matrix.v1"
           and report["status"]=="PASS_FILL43_STRICT_LEAF4_NATIVE_AND_COMPLETE_REPLAY"
           and report["complete_original_cases"]==48 and report["implemented_cases"]==43
           and report["held_original_cases"]==[36,37,38,39,42]
           and report["complete_original48_native_qualification"] is False,
           "successful implemented gate with entire original denominator and holds")
    q.need(observed(matrix/"inputs.json")==report["inputs"],"complete original matrix inputs")
    entry=q.document(q.read(matrix/"inputs.json"))
    q.need(len(entry["commands"])==len(report["processes"])==2,"two actual sequential supervised processes")
    children={}
    for index,(role,command,process) in enumerate(zip(("native","replay"),entry["commands"],report["processes"])):
        q.need(process["role"]==role and process["started_ns"]<process["ended_ns"],"actual process role/time interval")
        if index:q.need(report["processes"][index-1]["ended_ns"]<=process["started_ns"],"actual nonoverlap")
        ref.process_record(matrix/(role+"-process"),process["receipt"],command)
        child_path=matrix/role/"report.json"
        q.need(observed(child_path)==process["report"],"complete actual child report")
        children[role]=q.document(q.read(child_path))
        q.need(q.document(q.read(matrix/(role+"-process")/"runner.stdout").splitlines()[-1])==children[role],
               "whole child stdout result and original report agree")
    q.need(children["native"]["native_executed"] is True
           and children["replay"]["new_native_or_torch_execution"] is False
           and children["replay"]["all_original_evidence_consumed"] is True
           and children["replay"]["native_report"]==observed(matrix/"native/report.json"),
           "native output and its entire existing physical replay")
    inputs=q.document(q.read(matrix/"native/inputs.json"))
    q.need(inputs["build"]==children["native"]["build"]==children["replay"]["build"],"same whole selected build")
    return report,inputs,children


def main():
    parser=argparse.ArgumentParser()
    for name in ("evidence-root","matrix","build","output","report"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    for name,path in vars(args).items():setattr(args,name,path.resolve(strict=name not in ("output","report")))
    matrix,entry,children=matrix_receipts(args.matrix)
    q.need(args.matrix.is_relative_to(args.evidence_root)
           and Path(entry["reference"]).is_relative_to(args.evidence_root),"entire selected reference and matrix included")
    q.need(Path(entry["build_report"]).is_relative_to(args.build),"complete selected cold build root")
    target=entry["build"]
    q.need(observed(args.build/"native/heptatorch")["sha256"]==target["native_sha256"]
           and observed(args.build/"native/runtime.hepta")["sha256"]==target["source_sha256"],"complete selected image and source bytes")
    roots=[("evidence",args.evidence_root),("selected-build",args.build),
           ("repository/tests/rankn_clone_fill_v1",HERE)]
    sidecar=args.output.with_name(args.output.name.removesuffix(".tar.xz")+".manifest.json.xz")
    q.need(args.output.name.endswith(".tar.xz") and
           all(not args.output.is_relative_to(path)and not sidecar.is_relative_to(path)for _,path in roots),
           "new archive and separate full manifest outside every original")
    def collect():
        result={}
        for prefix,root in roots:
            for path in sorted(root.rglob("*")):
                if path==args.report:continue
                if path.is_dir():
                    q.need(not path.is_symlink(),"ordinary original directory");continue
                name=prefix+"/"+str(path.relative_to(root))
                q.need(name not in result and not Path(name).is_absolute() and ".." not in Path(name).parts,"unique safe full original path")
                result[name]=path
        return result
    originals=collect();path_names={path:name for name,path in originals.items()};binding_map={}
    for value,record in sorted(target["all_bound_inputs"].items()):
        path=Path(value)
        q.need(observed(path)==record,"every actual complete build-binding input unchanged")
        if path not in path_names:
            name="bound-inputs/"+str(path).lstrip("/")
            q.need(name not in originals,"one complete bound input archive name")
            originals[name]=path;path_names[path]=name
        binding_map[value]=path_names[path]
    inventory={name:identity(path)for name,path in sorted(originals.items())}
    manifest=dict(schema="heptatorch.clone-fill.complete-raw-evidence.v1",
        original_files=len(inventory),original_bytes=sum(x["bytes"]for x in inventory.values()),files=inventory,
        original_roots={name:str(path)for name,path in roots},all_complete_build_binding_inputs=binding_map,
        selected_matrix=str(args.matrix),matrix_report=observed(args.matrix/"report.json"),
        complete_original_reference_cases=48,implemented_native_cases=43,held_original_cases=[36,37,38,39,42],
        complete_original_reference_and_custody_replay_included=True,
        all_failed_attempt_sources_and_raw_outputs_included=True,complete_selected_cold_build_included=True,
        every_recorded_complete_build_binding_input_included=True,
        full_private_installation_or_original_wheel_included=False,
        reference_recollected=False,complete_original48_native_qualification=False,
        full_pytorch_rewrite_complete=False)
    payload=(json.dumps(manifest,sort_keys=True,separators=(",",":"))+"\n").encode()
    args.output.parent.mkdir(parents=True,exist_ok=True)

    with args.output.open("xb") as sink,lzma.LZMAFile(sink,"wb",preset=3)as compressed:
        with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)as archive:
            first=tarfile.TarInfo("MANIFEST.json");first.size=len(payload);first.mode=0o644;first.mtime=0
            archive.addfile(first,io.BytesIO(payload))
            for index,(name,path)in enumerate(sorted(originals.items()),1):
                item=tarfile.TarInfo(name);item.size=inventory[name]["bytes"];item.mode=inventory[name]["mode"];item.mtime=0
                with path.open("rb")as stream:archive.addfile(item,stream)
                if index%2000==0:print(json.dumps(dict(stage="archive-fill-originals",files=index)),flush=True)
    seen=set()
    with lzma.open(args.output,"rb")as compressed,tarfile.open(fileobj=compressed,mode="r|")as archive:
        for member in archive:
            q.need(member.isfile()and member.name not in seen,"unique ordinary archived file");seen.add(member.name)
            stream=archive.extractfile(member)
            if member.name=="MANIFEST.json":
                q.need(stream.read()==payload,"entire raw manifest roundtrip");continue
            q.need(member.name in inventory,"no undeclared archive payload")
            q.need(digest(stream)=={k:inventory[member.name][k]for k in ("bytes","sha256")}
                   and member.mode==inventory[member.name]["mode"],"all original bytes and file modes read back")
    q.need(seen==set(inventory)|{"MANIFEST.json"},"all exact original members consumed")
    current=collect()
    q.need(all(current.get(name)==path for name,path in originals.items()if not name.startswith("bound-inputs/"))
           and set(current)=={name for name in originals if not name.startswith("bound-inputs/")},
           "all original raw source trees have the same complete name inventory")
    for name,path in originals.items():q.need(identity(path)==inventory[name],"every complete original unchanged after readback")
    sidecar.open("xb").write(lzma.compress(payload,preset=3))
    q.need(lzma.decompress(sidecar.read_bytes())==payload,"entire separate compressed manifest readback")
    receipt=dict(schema="heptatorch.clone-fill.raw-evidence-readback.v1",
        status="PASS_ALL_FILL_ORIGINALS_AND_FAILED_ATTEMPTS_ARCHIVED_AND_READ_BACK",
        artifact=dict(name=args.output.name,**identity(args.output)),
        manifest_file=dict(name=sidecar.name,**identity(sidecar)),
        manifest_raw=dict(bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest()),
        original_files=len(inventory),original_bytes=manifest["original_bytes"],archive_members=len(seen),
        original_build_binding_inputs=len(binding_map),all_original_bytes_sha256_and_modes_verified=True,
        all_original_names_verified=True,all_originals_unchanged_after_readback=True,
        complete_original_reference_cases=48,implemented_native_cases=43,held_original_cases=[36,37,38,39,42],
        actual_matrix_report=observed(args.matrix/"report.json"),source=identity(Path(__file__).resolve()),
        compression="xz preset 3; complete bounded streaming",
        original_private_installation_or_wheel_included=False,
        new_native_or_torch_execution=False,complete_original48_native_qualification=False,
        full_pytorch_rewrite_complete=False)
    args.report.parent.mkdir(parents=True,exist_ok=True);q.save(args.report,receipt)
    print(json.dumps(receipt,sort_keys=True),flush=True)


if __name__=="__main__":main()
