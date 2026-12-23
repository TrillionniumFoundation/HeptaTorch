#!/usr/bin/env python3
"""Archive all new unary12 evidence, with complete member readback."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def nine(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def data(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def files(directory):
    assert directory.is_dir() and directory.resolve(strict=True) == directory
    for p in sorted(directory.rglob("*")):
        assert not p.is_symlink()
        if p.is_file():
            yield p
        else:
            assert p.is_dir()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("evidence", "controls", "postcheck", "failure", "process", "output"):
        ap.add_argument("--" + name, required=True, type=Path)
    args = ap.parse_args()
    assert all(p.is_absolute() and p.resolve() == p for p in vars(args).values())
    report = json.loads((args.evidence / "report.json").read_bytes())
    assert report["status"] == "PASS_UNARY12_SOURCE_BINDING_OTHER15_HELD"
    post = json.loads((args.postcheck / "report.json").read_bytes())
    assert post["status"] == "PASS_SOURCE_BINDING_POSTCHECK"
    wanted = {}
    for label, root in (("source33-run", args.evidence), ("source-controls", args.controls),
                        ("independent-postcheck", args.postcheck),
                        ("preserved-prior-derive-failure", args.failure),
                        ("process", args.process)):
        for p in files(root):
            name = label + "/" + p.relative_to(root).as_posix()
            assert name not in wanted
            wanted[name] = p
    wanted["original16-17-baseline/report.json"] = Path(report["baseline"])
    index = {}
    for name, p in wanted.items():
        first = p.lstat()
        assert p.resolve(strict=True) == p and stat.S_ISREG(first.st_mode) and first.st_nlink == 1
        raw = p.read_bytes()
        last = p.lstat()
        assert nine(first) == nine(last)
        index[name] = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(last.st_mode),
                           physical9=nine(last), source_path=str(p))
    included_paths = {str(p) for p in wanted.values()}
    original_inputs = {}
    for root in (args.evidence, args.controls):
        for name, row in json.loads((root / "inputs-after.json").read_bytes()).items():
            assert name not in original_inputs or original_inputs[name] == row
            original_inputs[name] = row
    excluded = {name:dict(row, reason="Accepted input retained in its fixed original package, recovered consumer, or cold product; not a new execution output.")
                for name,row in original_inputs.items() if name not in included_paths}
    member_index = data(dict(
        schema="heptatorch.root64.unary12.complete-evidence-members.v1",
        members=index, payload_member_count=len(index),
        payload_bytes=sum(row["bytes"] for row in index.values()),
        all_new_execution_outputs_included=True,
        archive_metadata_members=["MEMBER_INDEX.json", "EXCLUDED_INPUTS.json"],
        original_source33=(18,15), native_executed_by_this_increment=False))
    excluded_raw = data(dict(
        schema="heptatorch.root64.unary12.excluded-reused-inputs.v1",
        inputs=excluded, reused_input_count=len(excluded),
        recovered_original_consumer_archive=dict(
            repository_path="tools/current_runtime/rankn_view_root_r41_v1/source_metadata10/evidence/recovered-consumer-originals.tar.xz",
            bytes=6588056, sha256="e441a0013feec3ce71e17e61aa861e6640e713619daf99391565ea108ea0ad0f"),
        original_consumer_archive_excludes_the_official_Torch_wheel=True,
        official_wheel_must_match_its_separately_recorded_complete_SHA=True,
        no_accepted_input_deleted=True))
    assert not args.output.exists()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(args.output, "x:xz", preset=6, format=tarfile.PAX_FORMAT) as archive:
        for name in sorted(wanted):
            p = wanted[name]
            raw = p.read_bytes()
            row = index[name]
            assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
            assert nine(p.lstat()) == row["physical9"]
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime, info.uid, info.gid = len(raw), row["mode"], 0, 0, 0
            archive.addfile(info, io.BytesIO(raw))
        for name, raw in (("MEMBER_INDEX.json", member_index), ("EXCLUDED_INPUTS.json", excluded_raw)):
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime, info.uid, info.gid = len(raw), 0o644, 0, 0, 0
            archive.addfile(info, io.BytesIO(raw))
    expected = set(index) | {"MEMBER_INDEX.json", "EXCLUDED_INPUTS.json"}
    seen = set()
    with tarfile.open(args.output, "r:xz") as archive:
        for member in archive:
            assert member.isfile() and member.name in expected and member.name not in seen
            assert not member.name.startswith("/") and ".." not in Path(member.name).parts
            seen.add(member.name)
            raw = archive.extractfile(member).read()
            if member.name in index:
                row = index[member.name]
                assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
                assert member.mode == row["mode"]
            else:
                assert raw == {"MEMBER_INDEX.json":member_index,"EXCLUDED_INPUTS.json":excluded_raw}[member.name]
    assert seen == expected
    for name,p in wanted.items():
        assert nine(p.lstat()) == index[name]["physical9"]
        assert sha(p.read_bytes()) == index[name]["sha256"]
    compressed = args.output.read_bytes()
    git_blob = hashlib.sha1(b"blob " + str(len(compressed)).encode() + b"\0" + compressed).hexdigest()
    result = dict(
        schema="heptatorch.root64.unary12.evidence-archive-readback.v1",
        status="PASS_ALL_MEMBERS_READ_BACK",
        archive=dict(path=str(args.output),bytes=len(compressed),sha256=sha(compressed),git_blob_sha1=git_blob),
        payload_members=len(index), total_members=len(expected),
        complete_payload_bytes=sum(row["bytes"] for row in index.values()),
        member_index=dict(bytes=len(member_index),sha256=sha(member_index)),
        excluded_inputs=dict(bytes=len(excluded_raw),sha256=sha(excluded_raw),count=len(excluded)),
        all_payload_bytes_and_modes_read_back=True, source_physical9_unchanged=True,
        no_original_evidence_deleted=True, native_execution_performed=False)
    for suffix, raw in ((".members.json",member_index),(".excluded-inputs.json",excluded_raw),
                        (".readback.json",data(result))):
        path = Path(str(args.output) + suffix)
        with path.open("xb") as stream:
            stream.write(raw)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
