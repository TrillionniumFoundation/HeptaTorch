#!/usr/bin/env python3
"""Capture every actual CI input, source, native stream and result with original modes."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tarfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support as S
assert sys.path.pop(0) == str(HERE)


def observed(path):
    path = Path(path).absolute()
    S.need(path.resolve(strict=True) == path, "ordinary canonical captured input")
    before = path.lstat()
    S.need(stat.S_ISREG(before.st_mode), "regular captured file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    physical = {k: getattr(after, k) for k in fields}
    S.need(physical == {k: getattr(before, k) for k in fields}, "stable entire captured file")
    return raw, dict(S.pin(raw), mode=stat.S_IMODE(after.st_mode), original_path=str(path),
                     original_physical=physical)


def main():
    S.flags()
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "repository", "support", "upstream", "capsule-repository", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--pipeline-status", required=True)
    args = parser.parse_args()
    for name in ("run", "repository", "support", "upstream", "capsule_repository"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    out = args.output.absolute()
    S.need(not out.exists(), "fresh complete CI physical capture")
    out.mkdir(parents=True)
    selected, physical = {}, {}
    roots = [("run", args.run), ("fixed-support", args.support), ("fixed-hepta", args.upstream),
             ("capsule-checkout", args.capsule_repository)]

    def add(logical, path):
        S.need(not Path(logical).is_absolute() and ".." not in Path(logical).parts
               and logical not in selected, "unique safe complete capture name")
        _, row = observed(path)
        selected[logical] = row
        physical.setdefault(row["original_path"], []).append(logical)

    for label, root in roots:
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root)
            if ".git" in rel.parts:
                continue
            S.need(not path.is_symlink(), "no undeclared checkout or run symlinks")
            if path.is_file():
                add(label + "/" + rel.as_posix(), path)
            else:
                S.need(path.is_dir(), "ordinary captured directory")
    source_roots = (HERE, args.repository / "tools/current_runtime/generator_abi_workspace32_v2")
    for root in source_roots:
        for path in sorted(root.rglob("*")):
            S.need(not path.is_symlink(), "whole CI source has no symlinks")
            if path.is_file():
                add("project/" + path.relative_to(args.repository).as_posix(), path)
    workflow = args.repository / ".github/workflows/hia-workspace32-original59.yml"
    add("project/.github/workflows/hia-workspace32-original59.yml", workflow)
    sources = (
        args.run / "ci-report.json", args.run / "toolchain/build.json",
        args.run / "abi-first/build.json", args.run / "abi-second/build.json",
        args.run / "pair-before.json", args.run / "pair-after.json",
        args.run / "source-stage/report.json", args.run / "native59/report.json",
        args.run / "pure59/report.json",
    )
    external = []
    for source in sources:
        if not source.is_file():
            continue
        value = json.loads(source.read_bytes())
        for name, wanted in value.get("inputs", {}).items():
            path = Path(name)
            S.need(path.is_absolute(), "actual input reports retain their original absolute paths")
            raw, row = observed(path)
            S.need(row["sha256"] == wanted["sha256"] and row["bytes"] == wanted["bytes"]
                   and row["mode"] == wanted["mode"], "every reported input still matches complete bytes and mode")
            if str(path) not in physical:
                logical = "external-inputs/" + str(len(external)).zfill(4) + "/" + path.name
                add(logical, path)
                external.append(dict(path=str(path), captured_as=logical, source_report=str(source)))
    archive_path = out / "complete.tar.xz"
    with tarfile.open(archive_path, "w:xz", format=tarfile.PAX_FORMAT, preset=6) as archive:
        for name in sorted(selected):
            wanted = selected[name]
            raw, actual = observed(wanted["original_path"])
            S.need(actual == wanted, "whole capture input unchanged before tar member")
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(raw), wanted["mode"]
            entry.uid = entry.gid = entry.mtime = 0
            entry.uname = entry.gname = ""
            archive.addfile(entry, io.BytesIO(raw))
    for name, wanted in selected.items():
        _, actual = observed(wanted["original_path"])
        S.need(actual == wanted, "whole capture input unchanged after tar completion")
    archive_raw = archive_path.read_bytes()
    manifest = dict(schema="heptatorch.workspace32.original59.complete-CI-physical.v1",
        status="CAPTURE_COMPLETE_ORIGINAL_FILES", pipeline_status=args.pipeline_status,
        files=selected, file_count=len(selected), payload_bytes=sum(r["bytes"] for r in selected.values()),
        archive=dict(path=archive_path.name, **S.pin(archive_raw)),
        original_absolute_paths_retained=True, original_modes_retained=True,
        external_actual_input_files=external, source_and_native_reports_reclassified=False,
        historical_full20_source_lineage_replayed=False, original131_qualified=False,
        full_pytorch_rewrite_complete=False)
    S.save(out / "manifest.json", manifest)
    restore = (HERE / "restore-ci.py").read_bytes()
    (out / "restore.py").write_bytes(restore)
    report = dict(schema="heptatorch.workspace32.original59.complete-CI-capture-result.v1",
        status="PASS_COMPLETE_PHYSICAL_CAPTURE", archive=S.pin(archive_raw),
        manifest=S.pin((out / "manifest.json").read_bytes()), restore=S.pin(restore),
        file_count=len(selected), payload_bytes=manifest["payload_bytes"],
        pipeline_status=args.pipeline_status, numerical_qualification_claimed_by_capture=False)
    S.save(out / "capture-report.json", report)
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
