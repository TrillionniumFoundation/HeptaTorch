"""Preserve all attempted Adam16 bytes, complete original reports and original file modes."""
import argparse
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import stat
import tarfile
import sys

HERE=Path(__file__).resolve().parent
BINDING={"bytes":14023,"sha256":"279bf1c48d44efde8798fe27d0d180423b2a25204b7c73978512763b08230514"}

def files_below(root):
    names = []
    for directory, subdirs, leaves in os.walk(root, followlinks=False):
        for name in subdirs:
            path = Path(directory) / name
            need(stat.S_ISDIR(path.lstat().st_mode) and path.resolve(strict=True) == path,
                 "canonical ordinary evidence directory")
        for name in leaves:
            path = Path(directory) / name
            need(path.is_relative_to(root), "contained complete attempted evidence")
            names.append(path.relative_to(root).as_posix())
    return sorted(names)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    for name in ("producer-root","root","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    args=parser.parse_args()
    binding_path=HERE/"build_admission.py";binding_raw=binding_path.read_bytes()
    if dict(bytes=len(binding_raw),sha256=hashlib.sha256(binding_raw).hexdigest())!=BINDING:
        raise ValueError("entire current build reader")
    spec=importlib.util.spec_from_file_location("adam16_archive_cold_reader",binding_path)
    B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
    C=B.common_module(args.producer_root.resolve(strict=True));C.environment()
    global need,identity,read,save,common
    common=C
    need,identity,read,save=C.need,C.identity,C.read,C.save
    root,output=args.root.absolute(),args.output.absolute()
    need(root.resolve(strict=True)==root and not output.exists() and not output.is_relative_to(root)
         and not root.is_relative_to(output),"fresh independent complete application archive")
    inputs=C.Inputs()
    contract_raw=inputs.read(HERE/"contract.json")
    need(identity(contract_raw)["sha256"]==args.contract_sha256,"entire workflow-pinned application contract")
    contract=C.decode(contract_raw)
    for name,pin in contract["files"].items():inputs.read(C.relative(HERE,name),pin)
    output.mkdir(parents=True,exist_ok=False)
    names = files_below(root)
    need(names and "run.json" in names, "complete attempted run evidence exists")
    bundle = output / "complete-evidence.tar.gz"
    roster = []
    with tarfile.open(bundle, "x:gz", compresslevel=1) as archive:
        for name in names:
            raw, fact = read(common.relative(root, name))
            member = tarfile.TarInfo("evidence/" + name)
            member.size = len(raw)
            member.mode = fact["mode"]
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            archive.addfile(member, io.BytesIO(raw))
            roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))
    need(files_below(root) == names, "complete evidence membership unchanged")
    with tarfile.open(bundle, "r:gz") as archive:
        members = archive.getmembers()
        need(len(members) == len(roster)
             and [m.name for m in members] == ["evidence/" + r["path"] for r in roster],
             "all archive payloads once, in exact recorded order")
        for member, row in zip(members, roster):
            need(member.isfile() and member.mode == row["mode"], "whole archived regular payload and original mode")
            stream = archive.extractfile(member)
            need(stream is not None, "whole archived payload reader")
            with stream:
                raw = stream.read()
            original, fact = read(common.relative(root, row["path"]))
            need(raw == original and identity(raw) == row["identity"]
                 and fact["mode"] == row["mode"] and fact["stat"] == row["physical"],
                 "complete independent archive readback and unchanged original payload")
    digest = hashlib.sha256()
    total = 0
    with bundle.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            total += len(chunk)
            digest.update(chunk)
    need(bundle.stat().st_size == total, "whole completed archive size")
    attempted=C.decode(read(root/"run.json")[0])
    result=dict(schema="heptatorch.main3884-original-adam16.complete-application-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        archive=dict(bytes=total,sha256=digest.hexdigest()),complete_files=roster,
        independent_every_payload_readback=True,all_original_payloads_unchanged=True,
        complete_fixed_inputs=inputs.finish(),earlier_failure_conclusions_changed=False,
        original_application_status=attempted["status"],
        original_application_qualification=attempted["qualification"],
        application_execution_attempted=attempted["application_attempted"],
        actual_Torch_reexecuted=False,qualification="TRANSPORT_ONLY")
    save(output/"complete-archive.json",result)
    print(C.canonical(dict(status=result["status"],archive=result["archive"],complete_files=len(roster),
        original_application_status=attempted["status"],qualification="TRANSPORT_ONLY")),flush=True)

if __name__=="__main__":
    main()
