#!/usr/bin/env python3
"""Export exactly the original frozen2829 validation tree; execute no runtime.

Every original blob, Git tree, byte count, file mode and repeated physical read
is required. Old reports in this tree remain inputs, never numerical credit.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile

COMMIT = "a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a"
TREE = "1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544"
READER_SHA = "24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a"
MANIFEST_SHA = "95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd"
BLOCK = 1024 * 1024
PART = 96 * BLOCK


def need(ok, message):
    if not ok:
        raise ValueError("complete original validation export: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary independent input")
    with path.open("rb") as stream:
        value = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), "whole physical identity unchanged")
    return dict(bytes=before.st_size, sha256=value, mode=stat.S_IMODE(before.st_mode),
                physical={k: getattr(before, k) for k in fields})


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def fixed_reader(repository):
    folder = repository / "tools/current_runtime/successor_admission"
    reader_path = folder / "validation_inputs.py"
    manifest_path = folder / "frozen-validation-tree.json"
    reader_raw, manifest_raw = reader_path.read_bytes(), manifest_path.read_bytes()
    need(sha(reader_raw) == READER_SHA and sha(manifest_raw) == MANIFEST_SHA,
         "complete unchanged original validation reader and tree manifest")
    spec = importlib.util.spec_from_file_location("original_entire_validation_tree_reader", reader_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    pins = module.verify_manifest(json.loads(manifest_raw))
    need(len(pins) == 2829 and sum(x["size"] for x in pins.values()) == 708963896,
         "complete original 2829-file denominator")
    return module, pins, reader_path, manifest_path


def readback(archive_path, pins, reader):
    actual = {}
    directories, expected_directories = set(), {"."}
    for name in pins:
        expected_directories.update(str(p) for p in Path(name).parents)
    with tarfile.open(archive_path, "r|xz") as archive:
        for member in archive:
            name = member.name
            need(name and Path(name).as_posix() == name and not Path(name).is_absolute()
                 and ".." not in Path(name).parts, "canonical archive name")
            if member.isdir():
                need(name in expected_directories and name not in directories, "one exact original parent directory")
                directories.add(name)
                continue
            need(member.isfile() and name in pins and name not in actual, "one original regular blob")
            pin = pins[name]
            need(member.size == pin["size"] and member.mode == int(pin["mode"], 8) & 0o777,
                 "complete original size and Git mode")
            git = hashlib.sha1(b"blob " + str(member.size).encode() + b"\0")
            digest, size = hashlib.sha256(), 0
            with archive.extractfile(member) as stream:
                while raw := stream.read(BLOCK):
                    git.update(raw)
                    digest.update(raw)
                    size += len(raw)
            need(size == member.size and git.hexdigest() == pin["sha"], "complete original Git blob")
            actual[name] = dict(bytes=size, sha256=digest.hexdigest(), git_blob_sha1=git.hexdigest(),
                                mode=member.mode)
    with lzma.open(archive_path, "rb") as stream:
        while stream.read(BLOCK):
            pass
    need(directories == expected_directories and set(actual) == set(pins) and len(actual) == 2829
         and sum(row["bytes"] for row in actual.values()) == 708963896,
         "every original member and complete compressed stream EOF")
    return dict(files=actual, file_count=len(actual), original_bytes=708963896,
                directories=len(directories), complete_xz_checksum_and_EOF=True,
                every_git_blob_size_sha1_sha256_mode_verified=True,
                numerical_qualification_transferred=False)


def execute(repository, checkout, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "all original assertions with isolated Python")
    need(sys.version_info[:2] == (3, 12), "original Python3.12 source reader environment")
    need(not output.exists() and output == output.resolve(), "new independent output")
    need(shutil.disk_usage(output.parent).free >= 20 * 1024 ** 3, "original 20GiB free-space floor")
    reader, pins, reader_path, manifest_path = fixed_reader(repository)
    producer_paths = [Path(__file__).resolve(), reader_path, manifest_path]
    before = {str(p): identity(p) for p in producer_paths}
    source = checkout / "validation"
    output.mkdir()
    processes = []
    for label, arguments, expected in (
            ("fixed-commit", ["rev-parse", "HEAD"], COMMIT),
            ("fixed-tree", ["rev-parse", "HEAD:validation"], TREE)):
        folder = output / "processes" / label
        folder.mkdir(parents=True)
        argv = ["git", *arguments]
        save(folder / "request.json", dict(argv=argv, cwd=str(checkout), timeout_seconds=60))
        result = subprocess.run(argv, cwd=checkout, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        (folder / "stdout.bin").write_bytes(result.stdout)
        (folder / "stderr.bin").write_bytes(result.stderr)
        terminal = dict(exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True,
                        stdout=dict(bytes=len(result.stdout), sha256=sha(result.stdout)),
                        stderr=dict(bytes=len(result.stderr), sha256=sha(result.stderr)), timed_out=False)
        save(folder / "terminal.json", terminal)
        need(result.returncode == 0 and not result.stderr and result.stdout == (expected + "\n").encode(),
             "exact original commit/tree before any packaging")
        processes.append(dict(label=label, **terminal))
    _, matched, inventory = reader.inventory(source)
    need(not inventory["missing"] and not inventory["mismatched"] and len(matched) == 2829,
         "entire unmodified original inventory reader")
    regular = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}
    need(regular == set(pins), "all and only original source files")
    for name, row in matched.items():
        need(row["source_mode"] == int(pins[name]["mode"], 8) & 0o777, "every original Git file mode")
    archive_path = output / "complete-validation2829.tar.xz"
    dirs = {"."}
    for name in pins:
        dirs.update(str(p) for p in Path(name).parents)
    with tarfile.open(archive_path, "w:xz", format=tarfile.PAX_FORMAT, preset=3) as archive:
        for name in sorted(dirs):
            path = source if name == "." else source / name
            st = path.stat()
            need(path.is_dir() and not path.is_symlink(), "original ordinary parent directory")
            info = tarfile.TarInfo(name)
            info.type, info.mode, info.mtime = tarfile.DIRTYPE, stat.S_IMODE(st.st_mode), st.st_mtime
            archive.addfile(info)
        for name, pin in sorted(pins.items()):
            raw, state = reader.stable(source / name)
            need(tuple(matched[name]["source_identity"]) == state and sha(raw) == matched[name]["sha256"],
                 "every original source before archive writing")
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), int(pin["mode"], 8) & 0o777, (source / name).stat().st_mtime
            import io
            archive.addfile(info, io.BytesIO(raw))
    archived = readback(archive_path, pins, reader)
    for name, row in archived["files"].items():
        need(row["sha256"] == matched[name]["sha256"], "independent archive hash equals original full-file read")
    _, final_matched, final_inventory = reader.inventory(source)
    need(final_matched == matched and not final_inventory["missing"] and not final_inventory["mismatched"],
         "second entire original reader, every original byte and physical identity")
    archive_id = identity(archive_path)
    parts, rejoined = [], hashlib.sha256()
    with archive_path.open("rb") as stream:
        index = 1
        while raw := stream.read(PART):
            need(index <= 8, "bounded eight complete transport slots")
            folder = output / "parts" / ("%02d" % index)
            folder.mkdir(parents=True)
            part = folder / "complete-validation2829.part"
            part.write_bytes(raw)
            check = part.read_bytes()
            need(check == raw, "complete retained part bytes independently reread")
            rejoined.update(check)
            row = dict(index=index, offset=(index-1) * PART, bytes=len(check), sha256=sha(check),
                       file=part.name)
            parts.append(row)
            index += 1
    need(sum(x["bytes"] for x in parts) == archive_id["bytes"] and rejoined.hexdigest() == archive_id["sha256"],
         "all transport parts reconstruct the complete verified archive")
    need(before == {str(p): identity(p) for p in producer_paths}, "all producer/manifest/reader bytes unchanged")
    summary = output / "summary"
    summary.mkdir()
    table = dict(schema="heptatorch.original-validation2829.complete-transport.v1",
                 source_commit=COMMIT, source_tree=TREE, archive={k:archive_id[k] for k in ("bytes","sha256")},
                 parts=parts, original_files=2829, original_bytes=708963896,
                 native_executed=False, Torch_executed=False, historical_statuses_credited=False)
    save(summary / "transport-index.json", table)
    for row in parts:
        save(output / "parts" / ("%02d" % row["index"]) / "transport-index.json", table)
    report = dict(schema="heptatorch.original-validation2829.complete-hosted-export.v1",
                  status="PASS_COMPLETE_FIXED_TREE_SOURCE_INPUTS_AND_ALL_TRANSPORT_BYTES_ONLY",
                  inputs_before=before, inputs_after={str(p): identity(p) for p in producer_paths},
                  original_reader_inventory=inventory, all_original_physical_files=matched,
                  complete_archive_readback=archived, transport=table, processes=processes,
                  native_executed=False, Torch_executed=False, full_original35_qualified=False,
                  historical_statuses_credited=False, source_inputs_only=True)
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    (summary / "complete-report.json.gz").write_bytes(gzip.compress(raw, 9, mtime=0))
    for p in producer_paths:
        shutil.copyfile(p, summary / p.name)
    save(summary / "result.json", dict(status=report["status"], original_files=2829, original_bytes=708963896,
         source_commit=COMMIT, source_tree=TREE, parts=len(parts), archive=table["archive"],
         complete_report=dict(bytes=len(raw), sha256=sha(raw)), free_bytes=shutil.disk_usage(output).free,
         native_executed=False, Torch_executed=False, full_original35_qualified=False))
    print(json.dumps(json.loads((summary / "result.json").read_bytes()), sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--checkout", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    execute(args.repository.resolve(), args.checkout.resolve(), args.output.absolute())


if __name__ == "__main__":
    main()
