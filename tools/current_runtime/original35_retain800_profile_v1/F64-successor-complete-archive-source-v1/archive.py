#!/usr/bin/env python3
"""Archive every original record of the successful full F64 successor chain."""
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile
import traceback

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    value = path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1, "one physical regular file: " + str(path))
    return [value.st_dev, value.st_ino, value.st_size, stat.S_IMODE(value.st_mode), value.st_mtime_ns, value.st_ctime_ns, value.st_nlink]

def digest_file(path):
    h = hashlib.sha256()
    n = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
            n += len(block)
    return dict(bytes=n, sha256=h.hexdigest())

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated archive coordinator")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    output = package.parent / "actual-v1"
    output.mkdir()
    sources = []
    for row in policy["roots"]:
        root = Path(row["path"]).resolve(strict=True)
        need(root.is_dir(), "complete input directory")
        paths = sorted(p for p in root.rglob("*") if p.is_file() or p.is_symlink())
        for path in paths:
            sources.append((row["label"] + "/" + path.relative_to(root).as_posix(), path, identity(path)))
    for row in policy["files"]:
        path = Path(row["path"]).resolve(strict=True)
        sources.append((row["label"], path, identity(path)))
    for path in sorted(package.rglob("*")):
        if path.is_file() or path.is_symlink():
            sources.append(("archive-package/" + path.relative_to(package).as_posix(), path, identity(path)))
    names = [row[0] for row in sources]
    need(len(names) == len(set(names)), "unique archive inventory")
    controller_path = Path(policy["controller_report"])
    controller_raw = controller_path.read_bytes()
    need(sha(controller_raw) == policy["controller_report_sha256"], "complete actual controller report")
    controller = json.loads(controller_raw)
    physical_raw = Path(policy["physical_report"]).read_bytes()
    need(sha(physical_raw) == policy["physical_report_sha256"], "complete original physical report")
    physical = json.loads(physical_raw)
    need(controller["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
         and physical["status"] == "PASS_PHYSICAL_F64_VIEW"
         and controller["cases"] == physical["cases"] == 1124
         and controller["native_sessions"] == physical["native_sessions"] == 1175
         and physical["frames"] == 55588 and physical["checks"] == 392364
         and physical["native_sha256"] == policy["native_sha256"], "actual complete unchanged population")
    records = []
    archive = output / "complete-records.tar.xz"
    with archive.open("xb") as raw_output, lzma.LZMAFile(raw_output, "w", preset=6) as compressed, tarfile.open(fileobj=compressed, mode="w|") as tar:
        for name, path, before in sources:
            raw = path.read_bytes()
            need(identity(path) == before and len(raw) == before[2], "original stable complete file")
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            info.mode = before[3]
            info.uid = info.gid = info.mtime = 0
            tar.addfile(info, io.BytesIO(raw))
            records.append(dict(path=name, original_path=str(path), bytes=len(raw), sha256=sha(raw),
                                git_blob=blob(raw), mode=before[3], source_identity=before))
    with tarfile.open(archive, "r|xz") as tar:
        for record in records:
            member = tar.next()
            need(member is not None and member.isfile() and member.name == record["path"]
                 and member.size == record["bytes"] and member.mode == record["mode"], "complete exact tar order and modes")
            raw = tar.extractfile(member).read()
            need(sha(raw) == record["sha256"] and blob(raw) == record["git_blob"], "complete tar byte reread")
        need(tar.next() is None, "no unindexed archive member")
    for record, (_, path, before) in zip(records, sources):
        need(identity(path) == before and digest_file(path)["sha256"] == record["sha256"], "all original physical sources still unchanged")
    report = dict(schema="heptatorch.original35.complete-F64-successor-records.v1",
                  status="PASS_COMPLETE_ORIGINAL_RECORDS_AND_FULL_TAR_REREAD",
                  member_count=len(records), member_bytes=sum(row["bytes"] for row in records),
                  files=records, archive=digest_file(archive),
                  original_cases=1124, original_sessions=1175, frames=55588, checks=392364,
                  actual_native_and_physical_status="PASS",
                  controller_report=dict(bytes=len(controller_raw), sha256=sha(controller_raw)),
                  physical_report=dict(bytes=len(physical_raw), sha256=sha(physical_raw)),
                  full_per_session_original_records_included=True,
                  original_failed_98e1_retained_separately=True,
                  original35_groups_status="OPEN", full_pytorch_rewrite_complete=False)
    data = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    (output / "index.json").write_bytes(data)
    with lzma.open(output / "index.json.xz", "wb", preset=6) as stream:
        stream.write(data)
    summary = dict(status=report["status"], member_count=report["member_count"], member_bytes=report["member_bytes"],
                   archive=report["archive"], index=dict(bytes=len(data), sha256=sha(data)),
                   compressed_index=digest_file(output / "index.json.xz"))
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
