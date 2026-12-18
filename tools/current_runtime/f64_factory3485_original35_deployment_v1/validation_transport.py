#!/usr/bin/env python3
"""Create a complete fixed validation input tree; no native or numerical work."""
import argparse
import concurrent.futures
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback
import types
import urllib.parse
import urllib.request

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
BASIS_COMMIT = "0eed51343a919fdf15775ef25a3b4135dfda0519"
COMMIT = "a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a"
TREE = "1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544"
BASIS = {
    "validation_inputs.py": (7751, "24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a",
                             "127a1b40cc6460da7ca873eac6c9264870f8d96e"),
    "frozen-validation-tree.json": (743177, "95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd",
                                    "9458e9cc6e055584c13aec2c8da59136ab16df01"),
}
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("complete fixed validation transport: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def relative(name):
    path = Path(name)
    need(type(name) is str and name and not path.is_absolute() and path.as_posix() == name
         and all(part not in ("", ".", "..") for part in path.parts), "canonical relative path")
    return path


def identity(path):
    observed = path.lstat()
    return {name: getattr(observed, name) for name in PHYSICAL}


def stable(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical file")
    before = identity(path)
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "one regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, name) == value for name, value in before.items()), "opened same physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), name) == value for name, value in before.items()), "open file remains unchanged")
    need(identity(path) == before and len(raw) == before["st_size"], "whole stable file read")
    return raw, before


def verify_bytes(raw, size, git_sha1, sha256=None):
    need(type(raw) is bytes and len(raw) == size, "entire fixed blob size")
    need(git(raw) == git_sha1, "entire fixed Git blob identity")
    if sha256 is not None:
        need(sha(raw) == sha256, "entire independent SHA256 pin")
    return dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=git_sha1)


def fetch(ref, path, size, git_sha1, sha256=None):
    relative(path)
    need(ref in (COMMIT, BASIS_COMMIT), "only the two immutable fixed input commits")
    url = "https://raw.githubusercontent.com/" + REPOSITORY + "/" + ref + "/" + urllib.parse.quote(path, safe="/")
    request = urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-complete-fixed-validation-inputs"})
    with urllib.request.urlopen(request, timeout=60) as response:
        need(response.status == 200 and response.geturl() == url, "one fixed whole public Git response")
        raw = response.read(size + 1)
    return raw, dict(verify_bytes(raw, size, git_sha1, sha256), source_url=url, ref=ref)


def put(path, raw, mode=0o644):
    need(mode in (0o644, 0o755) and not path.exists() and not path.is_symlink(), "create-only regular destination")
    need(path.parent.resolve(strict=True) == path.parent, "physical destination parent")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    actual, physical = stable(path)
    need(actual == raw and stat.S_IMODE(physical["st_mode"]) == mode, "whole created bytes and exact mode")
    return physical


def census(root, manifest):
    expected_files = {row["path"] for row in manifest["entries"] if row["type"] == "blob"}
    expected_dirs = {row["path"] for row in manifest["entries"] if row["type"] == "tree"}
    files, directories = set(), set()
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        mode = path.lstat().st_mode
        need(not path.is_symlink(), "no linked entry in the fixed validation population")
        if stat.S_ISDIR(mode):
            directories.add(name)
        else:
            need(stat.S_ISREG(mode), "no non-regular fixture")
            files.add(name)
    need(files == expected_files and directories == expected_dirs, "all 2829 blobs and all 603 directories, without extras")
    return dict(files=len(files), directories=len(directories), entries=len(files) + len(directories))


def original(path, raw):
    module = types.ModuleType("unchanged_original_validation_inputs")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(output, workers):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "active isolated source assertions")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12), "CPython 3.12")
    need(type(workers) is int and 1 <= workers <= 4, "at most four bounded network readers")
    need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent
         and not output.exists() and not output.is_symlink(), "new independent output tree")
    need(shutil.disk_usage(output.parent).free >= 21 * (1 << 30), "retain the original initial 21 GiB disk floor")
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    output.mkdir()
    basis_dir, fixture_dir = output / "basis", output / "validation"
    basis_dir.mkdir()
    fixture_dir.mkdir()
    producer_raw, producer_identity = stable(Path(__file__).resolve(strict=True))
    put(output / "executed.py", producer_raw)
    sources, rows = {}, []
    report = dict(schema="heptatorch.final3485.complete-fixed-validation-transport.v1",
                  status="FAIL_COMPLETE_FIXED_VALIDATION_TRANSPORT",
                  repository=REPOSITORY, commit=COMMIT, validation_tree_sha1=TREE,
                  output=str(output), validation_source=str(fixture_dir), expected_files=2829,
                  expected_bytes=708963896, source_gates_executed=False, compiler_executed=False,
                  native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    try:
        for name, (size, digest, blob) in BASIS.items():
            raw, pin = fetch(BASIS_COMMIT, "tools/current_runtime/successor_admission/" + name, size, blob, digest)
            physical = put(basis_dir / name, raw)
            sources[name] = dict(pin, path=str(basis_dir / name), physical=physical)
        reader_raw, _ = stable(basis_dir / "validation_inputs.py")
        reader = original(basis_dir / "validation_inputs.py", reader_raw)
        manifest_raw, _ = stable(basis_dir / "frozen-validation-tree.json")
        manifest = json.loads(manifest_raw)
        fixed = reader.verify_manifest(manifest)
        need(reader.COMMIT == COMMIT and reader.TREE == TREE and len(fixed) == 2829, "entire unchanged original manifest reader")
        for row in sorted((row for row in manifest["entries"] if row["type"] == "tree"),
                          key=lambda row: (len(Path(row["path"]).parts), row["path"])):
            (fixture_dir / relative(row["path"])).mkdir()
        def one(item):
            name, wanted = item
            raw, pin = fetch(COMMIT, "validation/" + name, wanted["size"], wanted["sha"])
            target = fixture_dir / relative(name)
            mode = int(wanted["mode"], 8) & 0o777
            physical = put(target, raw, mode)
            return dict(pin, relative=name, path=str(target), mode=mode, physical=physical)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            pending = [pool.submit(one, item) for item in sorted(fixed.items())]
            for future in concurrent.futures.as_completed(pending):
                rows.append(future.result())
                if len(rows) % 250 == 0:
                    print(json.dumps(dict(status="TRANSPORT_IN_PROGRESS",complete_files=len(rows))), flush=True)
        rows.sort(key=lambda row: row["relative"])
        before_census = census(fixture_dir, manifest)
        files, matched, inventory = reader.inventory(fixture_dir)
        need(files == fixed and len(matched) == len(rows) == 2829 and not inventory["missing"]
             and not inventory["mismatched"], "the unchanged original inventory reads every complete fixed payload")
        for row in rows:
            raw, physical = stable(Path(row["path"]))
            expected = matched[row["relative"]]
            need(physical == row["physical"] and tuple(physical[name] for name in PHYSICAL) == tuple(expected["source_identity"]),
                 "original inventory and final full read identify the same physical file")
            need(verify_bytes(raw, row["bytes"], row["git_blob_sha1"])["sha256"] == row["sha256"] == expected["sha256"]
                 and stat.S_IMODE(physical["st_mode"]) == row["mode"], "every whole payload, mode and SHA256 remains unchanged")
        need(census(fixture_dir, manifest) == before_census, "the entire directory population remains unchanged")
        for name, row in sources.items():
            raw, physical = stable(Path(row["path"]))
            need(physical == row["physical"] and verify_bytes(raw, row["bytes"], row["git_blob_sha1"], row["sha256"]),
                 "both complete original source inputs remain unchanged")
        own, current_identity = stable(Path(__file__).resolve(strict=True))
        need(own == producer_raw and current_identity == producer_identity, "the whole actual transport producer remains unchanged")
        need(shutil.disk_usage(output).free >= 20 * (1 << 30), "retain the original final 20 GiB disk floor")
        report.update(status="PASS_COMPLETE_IMMUTABLE2829_VALIDATION_INPUTS_ONLY", complete_files=len(rows),
                      complete_bytes=sum(row["bytes"] for row in rows), original_inventory=inventory,
                      complete_directory_census=before_census, files=rows, original_source_inputs=sources,
                      producer=dict(bytes=len(own),sha256=sha(own),physical=producer_identity),
                      all_whole_file_postreads_and_identities_unchanged=True)
    except BaseException:
        report.update(error=traceback.format_exc(),completed_files=rows,original_source_inputs=sources)
    raw = encoded(report)
    put(output / "report.json", raw)
    compressed = gzip.compress(raw, mtime=0)
    put(output / "report.json.gz", compressed)
    summary = dict(status=report["status"],report_bytes=len(raw),report_sha256=sha(raw),
                   gzip_bytes=len(compressed),gzip_sha256=sha(compressed),output=str(output),
                   validation_source=str(fixture_dir),complete_files=len(rows),native_executed=False,Torch_executed=False)
    put(output / "summary.json", encoded(summary))
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_IMMUTABLE2829_VALIDATION_INPUTS_ONLY" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    return run(args.output, args.workers)


if __name__ == "__main__":
    raise SystemExit(main())

