#!/usr/bin/env python3
"""Archive every source and raw output of the completed actual roll reference run."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tarfile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link original")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete original")
    return raw, dict(**identity(raw), mode=stat.S_IMODE(before.st_mode))


def main():
    work, output = (Path(v).resolve(strict=True) if i == 0 else Path(v).absolute()
                    for i, v in enumerate(sys.argv[1:3]))
    need(not output.exists(), "new exclusive archive destination")
    output.mkdir(parents=True, exist_ok=False)
    authority = json.load(sys.stdin)
    need(authority["state"] == "succeeded" and authority["exit_code"] == 0
         and authority["output_complete"] and authority["output_durable"]
         and authority["terminal_publication_confirmed"] and not authority["timed_out"],
         "terminal actual collection authority supplied by the process-status tool")
    authority_raw = (json.dumps(authority, sort_keys=True, indent=2) + "\n").encode()
    (output / "actual-collection-authority.json").write_bytes(authority_raw)
    source_manifest = json.loads(read(work / "source-manifest.json")[0])
    report = json.loads(read(work / "report.json")[0])
    need(source_manifest["commit"] == "84d98e03e57dc938c032dbac1d3ed57c9e85d48c"
         and len(source_manifest["files"]) == 19,
         "exact fixed source commit and all nineteen original producers")
    need(identity(read(work / "driver.py")[0])["sha256"] == source_manifest["driver_sha256"],
         "complete externally pinned original collection driver")
    need(report["status"] == "PASS_ACTUAL_PRIVATE_TORCH_ROLL4602"
         and report["fresh_Torch_execution"] is True and report["native_executed"] is False
         and report["failures"] == [] and set(report["gates"]) == {"roll"}
         and report["source_commit"] == source_manifest["commit"]
         and sum(row["cases"] for row in report["gates"].values()) == 4602,
         "completed complete actual reference run")
    need(report["source_before"] == report["source_after"]
         and report["reference_before"] == report["reference_after"]
         and report["private_inventory_before"] == report["private_inventory_after"],
         "complete source and private installation checks unchanged")
    paths = {"run/" + p.name: p for p in work.iterdir() if p.is_file()}
    for name, pin in source_manifest["files"].items():
        path = work / "source" / name
        raw, row = read(path)
        need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}, "whole original producer source")
        paths["source/" + name] = path
    for path in (work / "observations").rglob("*"):
        if path.is_dir():
            need(not path.is_symlink(), "ordinary output directories")
            continue
        paths["observations/" + str(path.relative_to(work / "observations"))] = path
    paths["authority/actual-collection-authority.json"] = output / "actual-collection-authority.json"
    rows = {}
    for name, path in sorted(paths.items()):
        raw, row = read(path)
        rows[name] = dict(row, original_path=str(path))
    manifest = dict(schema="heptatorch.roll.actual-reference-complete-archive.v1",
        source_commit=report["source_commit"], collection_job_id=authority["job_id"],
        cases=4602, source_files=len(source_manifest["files"]), files=rows,
        total_files=len(rows), total_bytes=sum(row["bytes"] for row in rows.values()),
        native_executed=False, fresh_Torch_execution=True, private_reference_binaries_included=False,
        all_original_collection_sources_and_outputs_included=True, full_pytorch_rewrite_complete=False)
    manifest_raw = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    (output / "files.json").write_bytes(manifest_raw)
    target = output / "complete.tar.gz"
    with target.open("xb") as destination:
        with gzip.GzipFile(filename="", mode="wb", fileobj=destination, mtime=0, compresslevel=6) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|") as archive:
                for name, path in sorted(paths.items()):
                    raw, row = read(path)
                    need(row == {k: rows[name][k] for k in ("bytes", "sha256", "mode")}, "original unchanged during archive")
                    member = tarfile.TarInfo(name)
                    member.size, member.mode, member.mtime = len(raw), row["mode"], 0
                    archive.addfile(member, io.BytesIO(raw))
                member = tarfile.TarInfo("FILES.json")
                member.size, member.mode, member.mtime = len(manifest_raw), 0o644, 0
                archive.addfile(member, io.BytesIO(manifest_raw))
    seen = set()
    with tarfile.open(target, "r:gz") as archive:
        for member in archive:
            need(member.isfile() and member.name not in seen, "unique regular retained member")
            seen.add(member.name)
            raw = archive.extractfile(member).read()
            if member.name == "FILES.json":
                need(raw == manifest_raw, "whole embedded archive manifest")
            else:
                row = rows[member.name]
                need(identity(raw) == {k: row[k] for k in ("bytes", "sha256")}
                     and member.mode == row["mode"] and raw == read(paths[member.name])[0],
                     "whole archive member equals the unchanged original")
    need(seen == set(paths) | {"FILES.json"}, "complete actual output archive census")
    receipt = dict(schema="heptatorch.roll.actual-reference-archive-readback.v1",
        status="PASS_COMPLETE_ACTUAL_REFERENCE_ARCHIVE", archive=read(target)[1],
        manifest=identity(manifest_raw), source_commit=report["source_commit"],
        original_files=len(rows), original_bytes=manifest["total_bytes"], tar_members=len(seen),
        collection_job_id=authority["job_id"], all_original_bytes_read_back=True,
        actual_Torch_cases=4602, native_executed=False, full_pytorch_rewrite_complete=False)
    (output / "receipt.json").write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps(receipt, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
