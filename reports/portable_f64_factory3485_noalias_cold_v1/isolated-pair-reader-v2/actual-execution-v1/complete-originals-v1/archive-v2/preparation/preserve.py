"""Archive only the existing failed633f execution and its declared source inputs."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import resource
import shutil
import stat
import struct
import sys
import time
import traceback
import zipfile
import zlib

EXECUTION = Path("/tmp/heptatorch-final3485-noalias-python31216-isolated-pair-c10d-v2.json.execution")
OUTPUT = Path("/tmp/heptatorch-pair633f-complete-originals-c10d-v2")
METADATA = Path("/tmp/heptatorch-pair633f-h-originals-c10d-v1.zip")
METADATA_PIN = (23336, "2dc35659eb10e242effd55d9fd20e96fe51fd2f9d867cd5c94af7f2d064b27de")
FAILED_ARCHIVE = Path("/tmp/heptatorch-pair633f-archive-first-failure-c10d-v1.zip")
FAILED_ARCHIVE_PIN = (12606, "5067fc1fca676f3178d002e6cf5f7c04fdbfabf88f1dc1414bd9d88447f13903")
PYTHON = Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
PYTHON_PIN = (13363368, "ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
REPORT_PIN = (1825, "e991b50c0259f2fd647f49fa41f7b4dc3853588a7a07b3e414f7c9ac24c83db4")
REPORT_VERSION = "2050:44231899:1825:1797623547091067647:1797623547091067647"
PLAN_PIN = (51738, "8818fb13f5390ab7d71dd646f4756ee55e471e154fa586e82884d5b984e1a5e6")
JOB = "1a28aa46262-774e-633f"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
BLOCK = 1 << 20


def need(value, message):
    if not value:
        raise ValueError("existing633f complete archive: " + message)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(path, directory=False):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical source path")
    s = path.lstat()
    need((stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)), "ordinary source kind")
    if not directory:
        need(s.st_nlink == 1, "independent ordinary source file")
    need(not s.st_mode & (stat.S_ISUID | stat.S_ISGID), "ordinary source execution flags")
    xattrs = {name: base64.b64encode(os.getxattr(path, name, follow_symlinks=False)).decode()
              for name in sorted(os.listxattr(path, follow_symlinks=False))}
    return dict(path=str(path), physical_identity={k: getattr(s, k) for k in FIELDS},
                mode=stat.S_IMODE(s.st_mode), uid=s.st_uid, gid=s.st_gid, xattrs_base64=xattrs,
                kind="directory" if directory else "file")


def fd_identity(stream):
    s = os.fstat(stream.fileno())
    return {k: getattr(s, k) for k in FIELDS}


def opened(path):
    return os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb")


def inspect_file(path, expected=None):
    before = identity(path)
    digest, crc, count = hashlib.sha256(), 0, 0
    with opened(path) as f:
        need(fd_identity(f) == before["physical_identity"], "opened immutable file")
        while True:
            chunk = f.read(BLOCK)
            if not chunk:
                break
            digest.update(chunk)
            crc = zlib.crc32(chunk, crc)
            count += len(chunk)
        need(fd_identity(f) == before["physical_identity"], "complete unchanged file descriptor")
    need(identity(path) == before and count == before["physical_identity"]["st_size"], "whole stable source")
    if expected is not None:
        need((count, digest.hexdigest()) == tuple(expected), "whole fixed input pin")
    return dict(before, bytes=count, sha256=digest.hexdigest(), crc32=crc & 0xFFFFFFFF)


def read_small(path, expected=None):
    row = inspect_file(path, expected)
    need(row["bytes"] <= 1 << 20, "bounded small JSON or metadata")
    with opened(path) as f:
        need(fd_identity(f) == row["physical_identity"], "same small input")
        raw = f.read()
        need(fd_identity(f) == row["physical_identity"], "small input complete")
    need(identity(path)["physical_identity"] == row["physical_identity"]
         and len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
         "complete small second read")
    return raw, row


def tree(root, prefix):
    root = Path(root)
    dirs = {prefix.rstrip("/") + "/": identity(root, True)}
    files = {}
    for current, child_dirs, child_files in os.walk(root, followlinks=False):
        child_dirs.sort()
        child_files.sort()
        for name in child_dirs:
            p = Path(current) / name
            rel = p.relative_to(root).as_posix()
            dirs[prefix.rstrip("/") + "/" + rel + "/"] = identity(p, True)
        for name in child_files:
            p = Path(current) / name
            rel = p.relative_to(root).as_posix()
            files[prefix.rstrip("/") + "/" + rel] = inspect_file(p)
    return dirs, files


def info(name, row, directory=False):
    i = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    i.create_system = 3
    i.external_attr = ((stat.S_IFDIR if directory else stat.S_IFREG) | row["mode"]) << 16
    if directory:
        i.external_attr |= 0x10
    i.compress_type = zipfile.ZIP_STORED if directory else zipfile.ZIP_DEFLATED
    i.file_size = 0 if directory else row["bytes"]
    return i


def stream_to_zip(archive, name, row):
    p = Path(row["path"])
    need(identity(p) == {k: row[k] for k in identity(p)}, "original identity before ZIP write")
    h, crc, count = hashlib.sha256(), 0, 0
    with opened(p) as source, archive.open(info(name, row), "w", force_zip64=True) as dest:
        need(fd_identity(source) == row["physical_identity"], "ZIP source descriptor")
        while True:
            data = source.read(BLOCK)
            if not data:
                break
            h.update(data)
            crc = zlib.crc32(data, crc)
            count += len(data)
            dest.write(data)
        need(fd_identity(source) == row["physical_identity"], "ZIP source unchanged descriptor")
    need(count == row["bytes"] and h.hexdigest() == row["sha256"] and (crc & 0xFFFFFFFF) == row["crc32"],
         "ZIP input complete bytes SHA CRC")
    need(identity(p)["physical_identity"] == row["physical_identity"], "ZIP source unchanged path")


def write_zip(path, directories, files, manifest):
    raw_manifest = json_bytes(manifest)
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for name, row in sorted(directories.items()):
            z.writestr(info(name, row, True), b"")
        for name, row in sorted(files.items()):
            stream_to_zip(z, name, row)
        row = {"mode": 0o644, "bytes": len(raw_manifest)}
        z.writestr(info("_archive/complete-file-manifest.json", row), raw_manifest)
    Path(path).chmod(0o644)
    return raw_manifest


def verify_zip(path, directories, files, raw_manifest):
    # Our writer uses no ZIP comment. Checking the exact final EOCD forbids trailing bytes.
    with Path(path).open("rb") as f:
        f.seek(-22, os.SEEK_END)
        ending = f.read()
    need(len(ending) == 22 and ending[:4] == b"PK\x05\x06" and ending[-2:] == b"\x00\x00",
         "unique complete ZIP EOF without comment or trailing bytes")
    expected = set(directories) | set(files) | {"_archive/complete-file-manifest.json"}
    observed = {}
    with zipfile.ZipFile(path) as z:
        items = z.infolist()
        need(len(items) == len(expected) and {x.filename for x in items} == expected, "entire ZIP population without duplicate names")
        for i in items:
            name = i.filename
            need(not (i.flag_bits & 1), "no encrypted member")
            if name in directories:
                row = directories[name]
                need(i.is_dir() and i.file_size == 0 and (i.external_attr >> 16) == (stat.S_IFDIR | row["mode"]), "complete directory type mode")
                need(z.read(i) == b"", "empty directory bytes CRC")
                observed[name] = {"kind": "directory", "mode": row["mode"]}
                continue
            if name == "_archive/complete-file-manifest.json":
                need((i.external_attr >> 16) == (stat.S_IFREG | 0o644), "manifest regular mode")
                need(z.read(i) == raw_manifest, "entire archive manifest bytes CRC EOF")
                observed[name] = {"kind": "file", "bytes": len(raw_manifest), "sha256": hashlib.sha256(raw_manifest).hexdigest(), "mode": 0o644}
                continue
            row = files[name]
            need(not i.is_dir() and i.file_size == row["bytes"]
                 and (i.external_attr >> 16) == (stat.S_IFREG | row["mode"]), "complete member type size mode")
            need(i.CRC == row["crc32"], "recorded whole original CRC")
            h, crc, count = hashlib.sha256(), 0, 0
            p = Path(row["path"])
            need(identity(p)["physical_identity"] == row["physical_identity"], "original path before member comparison")
            with z.open(i) as packed, opened(p) as original:
                need(fd_identity(original) == row["physical_identity"], "original comparison descriptor")
                while True:
                    data = packed.read(BLOCK)
                    original_data = original.read(BLOCK)
                    need(data == original_data, "every original member byte equal")
                    if not data:
                        break
                    h.update(data)
                    crc = zlib.crc32(data, crc)
                    count += len(data)
                need(packed.read(1) == b"" and original.read(1) == b"", "both member and original physical EOF")
                need(fd_identity(original) == row["physical_identity"], "original unchanged through EOF")
            need(identity(p)["physical_identity"] == row["physical_identity"], "original path after member comparison")
            need(count == row["bytes"] and h.hexdigest() == row["sha256"] and (crc & 0xFFFFFFFF) == row["crc32"],
                 "complete independent member size SHA CRC")
            observed[name] = {"kind": "file", "bytes": count, "sha256": h.hexdigest(), "crc32": crc & 0xFFFFFFFF, "mode": row["mode"]}
    return observed


def save(path, value):
    raw = value if type(value) is bytes else json_bytes(value)
    with Path(path).open("xb") as f:
        f.write(raw)
    Path(path).chmod(0o644)
    row = inspect_file(path)
    need(row["bytes"] == len(raw) and row["sha256"] == hashlib.sha256(raw).hexdigest(), "whole own output readback")
    return row


def metadata_originals():
    raw, row = read_small(METADATA, METADATA_PIN)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        need(len(names) == len(set(names)), "all H receipt members distinct")
        manifest = json.loads(z.read("manifest.json"))
        need(manifest["schema"] == "heptatorch.original633f.tool-receipt-bundle.v1"
             and manifest["original_job_id"] == JOB, "same original H job")
        need(set(names) == set(manifest["files"]) | {"manifest.json"}, "whole original H receipt population")
        data = {}
        for name, expected in manifest["files"].items():
            b = z.read(name)
            need((len(b), hashlib.sha256(b).hexdigest()) == (expected["bytes"], expected["sha256"]), "entire original H receipt")
            need((z.getinfo(name).external_attr >> 16) == (stat.S_IFREG | expected["mode"]), "original H copied member mode")
            data[name] = b
    terminal, streams = (json.loads(data[name]) for name in ("terminal-original.json", "streams-original.json"))
    need(terminal["job_id"] == JOB and terminal["state"] == "failed" and terminal["exit_code"] == 1
         and terminal["timed_out"] is False and terminal["output_complete"] is True
         and terminal["output_durable"] is True, "preserve authoritative original failure, not outer timeout")
    for label in ("stdout", "stderr"):
        stream = streams[label]
        original = bytes.fromhex(stream["bytes_hex"])
        need(stream["offset"] == 0 and stream["next_offset"] == stream["size"] == len(original)
             and stream["eof"] is True and original.decode() == stream["text"], "all original H stream bytes and EOF")
        data["outer-" + label + ".bin"] = original
    return row, manifest, data


def original_terminal_bytes(label, data, current):
    """Use complete original transport bytes, never whitespace-normalized JSON."""
    names = {"first-before": "first-terminal-transport.json",
             "second-before": "second-terminal-transport.json"}
    if label not in names:
        return data[label + "-terminal.json"]
    original = json.loads(data[names[label]])
    raw = base64.b64decode(original["data_base64"], validate=True)
    need(original["path"] == str(EXECUTION / label / "terminal.json")
         and original["offset"] == 0 and original["eof"] is True
         and original["next_offset"] == original["size"] == len(raw)
         and hashlib.sha256(raw).hexdigest() == original["chunk_sha256"],
         "entire original terminal transport bytes offset SHA EOF")
    p = current["physical_identity"]
    version = ":".join(str(p[k]) for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"))
    need(version == original["version"], "original terminal transport immutable version")
    need(data[label + "-terminal.json"] == raw + b"\n",
         "preserve observed local copy with its exact single extra LF")
    return raw


def main():
    started = time.monotonic()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "Python -I -S -B with ordinary assertions")
    need(Path(sys.executable).resolve(strict=True) == PYTHON, "fixed archive Python path")
    python_before = inspect_file(PYTHON, PYTHON_PIN)
    need(python_before["mode"] == 0o755, "fixed archive Python mode")
    need(not OUTPUT.exists() and OUTPUT.parent.resolve(strict=True) == OUTPUT.parent
         and not OUTPUT.is_relative_to(EXECUTION), "new independent archive destination")
    OUTPUT.mkdir(mode=0o755)
    try:
        meta_row, meta_manifest, meta_data = metadata_originals()
        report_raw, original_report = read_small(EXECUTION / "report.json", REPORT_PIN)
        p = original_report["physical_identity"]
        need(":".join(str(p[k]) for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")) == REPORT_VERSION,
             "same original failed report immutable version")
        plan_raw, plan_row = read_small(EXECUTION / "plan.json", PLAN_PIN)
        report, plan = json.loads(report_raw), json.loads(plan_raw)
        need(report["status"] == "FAIL_FOUR_ISOLATED_ORIGINAL_BINDINGS"
             and report["aggregate_timeout_seconds"] == 1200
             and report["aggregate_address_space_bytes"] == 4 << 30
             and report["native_execution_performed"] is False, "whole failed pair scope retained")
        need(report_raw == meta_data["report.json"] and plan_raw == meta_data["plan.json"], "whole previously observed original report and plan")
        for label in ("first-before", "second-before", "first-after", "second-after"):
            raw, terminal_row = read_small(EXECUTION / label / "terminal.json")
            expected_terminal = original_terminal_bytes(label, meta_data, terminal_row)
            need(raw == expected_terminal, "whole originally observed child terminal")
            t = json.loads(raw)
            need(t["stdout_eof"] is True and t["stderr_eof"] is True and t["output_complete"] is True, "all child EOF")
            if label == "second-after":
                need(t["returncode"] == -15 and t["timed_out"] is True and t["cleanup_signals"] == ["SIGTERM"],
                     "fourth original timed-out child remains failed")
            else:
                need(t["returncode"] == 0 and t["timed_out"] is False and (EXECUTION / label / "binding.json").is_file(),
                     "three existing complete successful binding outputs")
        comparison_raw, _ = read_small(EXECUTION / "complete-original96-comparison.json")
        need(comparison_raw == meta_data["complete-original96-comparison.json"], "entire existing96 comparison")
        comparison = json.loads(comparison_raw)
        need(comparison["compared_files"] == 96 and comparison["actual_artifacts_compared_byte_for_byte"] is True,
             "retain existing96 observation, no re-execution")
        directories, files = tree(EXECUTION, "execution")
        execution_files = dict(files)
        for role in ("reader_inputs_before", "complete_original_consumer_inputs_before"):
            for name, expected in sorted(plan[role].items()):
                p = Path(expected["path"])
                row = inspect_file(p, (expected["bytes"], expected["sha256"]))
                need(row["mode"] == expected["mode"] and row["physical_identity"] == expected["physical_identity"],
                     "every original declared consumer input physical identity and bytes")
                if role == "reader_inputs_before":
                    rel = p.name
                else:
                    rel = name
                alias = "declared-source/" + role + "/" + rel
                need(alias not in files and not rel.startswith("/") and ".." not in Path(rel).parts, "safe distinct complete source member")
                files[alias] = row
        files["_archive/preserve.py"] = inspect_file(Path(__file__).resolve(strict=True))
        files["_archive/h-originals.zip"] = meta_row
        files["_archive/failed-first-complete.zip"] = inspect_file(FAILED_ARCHIVE, FAILED_ARCHIVE_PIN)
        source_before = {"directories": directories, "files": files}
        manifest = dict(schema="heptatorch.existing633f.complete-original-file-manifest.v1",
                        original_job_id=JOB, original_execution_root=str(EXECUTION),
                        source_before=source_before, h_originals=meta_manifest,
                        native_or_binding_reexecuted=False, original_pair_qualified=False)
        manifest_record = save(OUTPUT / "complete-file-manifest.json", manifest)
        disk = shutil.disk_usage(OUTPUT)
        required = sum(row["bytes"] for row in files.values()) + (256 << 20)
        need(disk.free >= required, "archive worst-case output capacity plus reserve")
        save(OUTPUT / "preflight.json", dict(free_bytes=disk.free, required_bytes=required,
             python=python_before, original_pair_report=original_report, original_plan=plan_row,
             total_input_files=len(files), execution_files=len(execution_files),
             input_bytes=sum(row["bytes"] for row in files.values()), source_tree_reexecuted=False))
        target = OUTPUT / "complete-originals.zip"
        raw_manifest = write_zip(target, directories, files, manifest)
        need(raw_manifest == (OUTPUT / "complete-file-manifest.json").read_bytes(), "same complete manifest in ZIP and sidecar")
        observed = verify_zip(target, directories, files, raw_manifest)
        dirs_after, execution_after = tree(EXECUTION, "execution")
        need(dirs_after == directories and execution_after == execution_files, "entire original execution tree unchanged after archive")
        for alias, row in files.items():
            need(inspect_file(Path(row["path"])) == row, "every original declared/source input unchanged after full ZIP readback")
        need(inspect_file(PYTHON, PYTHON_PIN) == python_before, "same complete archive interpreter after work")
        zip_record = inspect_file(target)
        verification_record = save(OUTPUT / "complete-member-readback.json", observed)
        result = dict(schema="heptatorch.existing633f.complete-original-custody.v1",
             status="PASS_COMPLETE_FAILED_PAIR_ORIGINALS_CUSTODY",
             original_job_id=JOB, original_pair_status=report["status"], original_pair_qualified=False,
             complete_original_execution_tree=True, original_execution_files=len(execution_files),
             original_execution_bytes=sum(x["bytes"] for x in execution_files.values()),
             original_execution_directories=len(directories),
             declared_and_archive_source_files=len(files)-len(execution_files),
             whole_zip_member_count=len(observed), whole_zip_file_count=len(files)+1,
             whole_zip_uncompressed_bytes=sum(x["bytes"] for x in files.values())+len(raw_manifest),
             original_successful_bind_reports=3, original_failed_fourth_child_preserved=True,
             original96_existing_comparison_preserved=True, all_members_full_bytes_sha_mode_crc_eof=True,
             original_inputs_before_after_identical=True, complete_h_original_files=len(meta_manifest["files"]),
             archive=zip_record, complete_manifest=manifest_record, complete_readback=verification_record,
             elapsed_seconds=time.monotonic()-started, max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             binding_reader_executed=False, compiler_executed=False, HIA_executed=False, Torch_executed=False,
             numerical_qualification_transferred=False)
        save(OUTPUT / "report.json", result)
        print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException:
        failure = dict(schema="heptatorch.existing633f.archive-failure.v1",
                       status="FAIL_ARCHIVE_ONLY_ORIGINALS_UNCHANGED", original_job_id=JOB,
                       complete_traceback=traceback.format_exc(), elapsed_seconds=time.monotonic()-started,
                       original_pair_qualified=False, binding_reader_executed=False)
        if not (OUTPUT / "failure.json").exists():
            save(OUTPUT / "failure.json", failure)
        print(json.dumps(failure, sort_keys=True), flush=True)
        raise


if __name__ == "__main__":
    main()
