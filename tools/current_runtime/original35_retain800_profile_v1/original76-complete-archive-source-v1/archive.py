#!/usr/bin/env python3
"""Archive all original76 failure and explicit-getter success records."""
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "one physical regular file: " + str(path))
    return [s.st_dev, s.st_ino, s.st_size, stat.S_IMODE(s.st_mode), s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]

def digest(path):
    h = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1048576), b""):
            count += len(raw)
            h.update(raw)
    return dict(bytes=count, sha256=h.hexdigest())

def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated archive coordinator with all assertions")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    lock = json.loads((package / "source-lock.json").read_bytes())
    for row in lock["files"]:
        path = package / row["path"]
        raw = path.read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"] and identity(path)[3] == row["mode"],
             "complete archive package source: " + row["path"])
    output = package.parent / "actual-v1"
    output.mkdir()
    roots = [(row["label"], Path(row["path"]).resolve(strict=True)) for row in policy["roots"]]
    sources = []
    physical = set()
    for label, root in roots:
        need(root.is_dir(), "entire actual result directory")
        for path in sorted(root.rglob("*")):
            if path.is_file() or path.is_symlink():
                sources.append((label + "/" + path.relative_to(root).as_posix(), path, identity(path)))
                need(str(path) not in physical, "no overlapping original roots")
                physical.add(str(path))
    reports = []
    all_inputs = {}
    for selected in policy["reports"]:
        path = Path(selected["path"])
        raw = path.read_bytes()
        need(len(raw) == selected["bytes"] and sha(raw) == selected["sha256"], "complete pinned original report")
        report = json.loads(raw)
        for key in ("status", "cases", "passed_cases", "failed_cases", "frames", "assertions"):
            need(report[key] == selected[key], "original result field preserved: " + key)
        need(report["native_sha256"] == policy["native_sha256"]
             and report["source_sha256"] == policy["source_sha256"]
             and report["expected_cases"] == 76 and report["native_executed"] is True
             and report["torch_executed"] is False, "same actual image and complete original population")
        need([(s["name"], s["cases"]) for s in report["native_suites"]] ==
             [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)],
             "all four original suites unchanged")
        for name, pin in report["inputs"].items():
            need(name not in all_inputs or all_inputs[name] == pin, "same physical input pin across both runs")
            all_inputs[name] = pin
        reports.append({k:selected[k] for k in selected})
    ctl = policy["controller"]
    ctl_raw = Path(ctl["path"]).read_bytes()
    need(len(ctl_raw) == ctl["bytes"] and sha(ctl_raw) == ctl["sha256"]
         and json.loads(ctl_raw)["status"] == ctl["status"], "entire actual supervising PASS record")
    for name, pin in sorted(all_inputs.items()):
        path = Path(name)
        before = identity(path)
        need(digest(path) == {k:pin[k] for k in ("bytes", "sha256")}, "every complete recorded actual input")
        if name not in physical:
            sources.append(("all-original-bound-inputs/" + path.as_posix().lstrip("/"), path, before))
            physical.add(name)
    for path in sorted(package.rglob("*")):
        if path.is_file() or path.is_symlink():
            sources.append(("archive-package/" + path.relative_to(package).as_posix(), path, identity(path)))
    need(len({row[0] for row in sources}) == len(sources), "unique complete archive member names")
    archive = output / "complete-records.tar.xz"
    records = []
    with archive.open("xb") as target, lzma.LZMAFile(target, "w", preset=6) as compressed, tarfile.open(fileobj=compressed, mode="w|") as tar:
        for name, path, before in sources:
            raw = path.read_bytes()
            need(identity(path) == before and len(raw) == before[2], "every original physical file stable")
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(raw), before[3]
            info.uid = info.gid = info.mtime = 0
            tar.addfile(info, io.BytesIO(raw))
            records.append(dict(path=name, original_path=str(path), bytes=len(raw), sha256=sha(raw),
                                git_blob=blob(raw), mode=before[3], source_identity=before))
    with tarfile.open(archive, "r|xz") as tar:
        for row in records:
            member = tar.next()
            need(member is not None and member.isfile() and member.name == row["path"]
                 and member.size == row["bytes"] and member.mode == row["mode"], "complete tar member order/size/mode")
            raw = tar.extractfile(member).read()
            need(sha(raw) == row["sha256"] and blob(raw) == row["git_blob"], "whole tar SHA and Git blob reread")
        need(tar.next() is None, "no unindexed tar member")
    for row, (_, path, before) in zip(records, sources):
        need(identity(path) == before and digest(path) == {k:row[k] for k in ("bytes", "sha256")},
             "all original files unchanged after full archive reread")
    report = dict(schema="heptatorch.original76.complete-failure-and-getter-success-archive.v1",
                  status="PASS_COMPLETE_ORIGINAL_RECORDS_AND_FULL_TAR_REREAD",
                  member_count=len(records), member_bytes=sum(r["bytes"] for r in records),
                  files=records, archive=digest(archive), original_reports=reports,
                  recorded_actual_inputs=len(all_inputs), original_controller=ctl,
                  all_four_frozen_references_included=True, all_raw_native_sessions_included=True,
                  old_failure_status_unchanged=True, new_getter_only_qualification=True,
                  native_or_Torch_executed_by_archiver=False,
                  whole35_status="OPEN", full_pytorch_rewrite_complete=False)
    data = json_bytes(report)
    (output / "index.json").write_bytes(data)
    with lzma.open(output / "index.json.xz", "wb", preset=6) as stream:
        stream.write(data)
    summary = dict(status=report["status"], member_count=report["member_count"],
                   member_bytes=report["member_bytes"], archive=report["archive"],
                   index=dict(bytes=len(data), sha256=sha(data)),
                   compressed_index=digest(output / "index.json.xz"))
    (output / "summary.json").write_bytes(json_bytes(summary))
    print(json.dumps(summary, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
