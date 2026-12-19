"""Archive every attempted original94 byte with original modes; no application/reference computation."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRODUCER = ROOT / "tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1"
_common_path = PRODUCER / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "4b16e5ef375d76e185e396a30e5fd189ed63c24e7a4f117f2d58bc76b4b7c2ff":
    raise ValueError("whole unchanged producer common module")
common = types.ModuleType("original94_complete_archive_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("producer common changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import base64
import io
import os
import stat
import tarfile
import zlib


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


def emit(root):
    # These are complete-file locators only. Original application reports remain
    # whole in the mode-preserving archive and are not accepted from this metadata.
    names = ["original94/admission/result.json", "original94/a/report.json",
             "original94/b/report.json", "original94/qualification/report.json"]
    rows = []
    for name in names:
        path = common.relative(root, name)
        if path.exists():
            raw = read(path)[0]
            rows.append(dict(path=name, identity=identity(raw), complete_payload_inline=False))
    text = common.canonical(dict(status="COMPLETE_ORIGINAL94_ARCHIVED_REPORT_LOCATORS_ONLY",
        files=rows, payload_received_by_host=False, numerical_execution_by_archiver=False,
        historical_Torch_execution_repeated=False, qualification="HOLD"))
    need(len(text.encode("utf-8")) <= 1048576 and len(text) <= 4194304,
         "original bounded inline metadata; no whole-report truncation")
    print(text, flush=True)

def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    root, output, base = args.root.absolute(), args.output.absolute(), args.base.absolute()
    need(root.resolve(strict=True) == root and base.resolve(strict=True) == base,
         "complete actual evidence root and fixed source checkout")
    need(not output.is_relative_to(root), "archive outside the actual evidence tree")
    contract_raw = read(HERE / "contract.json")[0]
    need(identity(contract_raw)["sha256"] == args.contract_sha256, "workflow-pinned whole contract")
    application = decode(contract_raw)
    need(application["schema"] == "heptatorch.int64-original94-combined3439.native-contract.v1"
         and application["execution_location"] == "same-producer-workspace-only"
         and application["Torch_executed_this_run"] is False, "whole original94 archive profile")
    gate_raw = read(PRODUCER / "contract.json")[0]
    need(identity(gate_raw) == application["producer_inputs"][
         "tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1/contract.json"],
         "complete unchanged actual native producer contract")
    inputs = common.bind_inputs(base, decode(gate_raw))
    for name, expected in application["local_inputs"].items():
        need(identity(read(common.relative(HERE, name))[0]) == expected,
             "whole archived application implementation")
    for name, expected in application["original_stage_inputs"].items():
        need(identity(read(common.relative(ROOT, name))[0]) == expected,
             "whole actual application shared source")
    workflow_raw = read(common.relative(ROOT, application["workflow_path"]))[0]
    output.mkdir(parents=True, exist_ok=False)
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
    result = dict(schema="heptatorch.int64-original94-combined3439.complete-attempted-evidence-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        archive=dict(bytes=total, sha256=digest.hexdigest()), complete_files=roster,
        independent_every_payload_readback=True, all_original_payloads_unchanged=True,
        complete_fixed_inputs=inputs.finish(), earlier_failure_conclusions_changed=False,
        application_executed_by_archiver=False, Torch_executed_by_archiver=False,
        complete_application_contract=identity(contract_raw), complete_workflow=identity(workflow_raw),
        runtime_qualified_by_archiver=False, qualification="HOLD")
    save(output / "complete-archive.json", result)
    emit(root)
    print(common.canonical(dict(status=result["status"], archive=result["archive"],
        complete_files=len(roster), application_executed_by_archiver=False, qualification="HOLD")), flush=True)


if __name__ == "__main__":
    main()
