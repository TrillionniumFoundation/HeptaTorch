"""Deploy complete, fixed E48 admission components without executing HIA or Torch."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import time
import zipfile

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
PYTHON = "ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"
SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"

def need(ok, message):
    if not ok:
        raise ValueError("complete E48 components deployment: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def physical(info):
    return {key: getattr(info, key) for key in FIELDS}

def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete file path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link complete file")
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(before), "same opened input")
        raw = stream.read()
        need(physical(os.fstat(stream.fileno())) == physical(before), "stable entire opened input")
    need(physical(path.lstat()) == physical(before) and len(raw) == before.st_size,
         "whole file read and unchanged physical identity")
    row = dict(path=str(path), bytes=len(raw), sha256=sha(raw), git_blob_sha1=blob(raw),
               mode=stat.S_IMODE(before.st_mode), physical_identity=physical(before))
    if expected is not None:
        need(all(row[key] == expected[key] for key in ("bytes", "sha256", "git_blob_sha1", "mode")),
             "entire fixed bytes, Git blob and mode: " + str(path))
    return raw, row

def safe_relative(value):
    need(type(value) is str and value, "nonempty relative path")
    p = Path(value)
    need(not p.is_absolute() and not {"..", "."}.intersection(p.parts)
         and p.as_posix() == value and "\\" not in value, "canonical safe relative path")
    return p

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o644)
    got, row = read(path)
    need(got == raw, "complete published byte readback")
    return row

def census(root):
    names = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            p = Path(directory) / name
            need(not p.is_symlink() and p.is_dir(), "no linked component directory")
        for name in files:
            p = Path(directory) / name
            info = p.lstat()
            need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "no linked or special component")
            names.add(p.relative_to(root).as_posix())
    return names

def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--target", type=Path, required=True)
    ap.add_argument("--archive", type=Path, required=True)
    for name in ("expected-archive-sha256", "expected-manifest-sha256", "expected-script-sha256"):
        ap.add_argument("--" + name, required=True)
    args = ap.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "original assertions and Python -I -S -B")
    need(sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "fixed CPython 3.12.16")
    own = Path(__file__).resolve(strict=True)
    own_raw, own_row = read(own)
    need(own_row["sha256"] == args.expected_script_sha256, "entire explicit deployment program")
    python = Path(sys.executable).resolve(strict=True)
    python_raw, python_row = read(python)
    need(len(python_raw) == 13363368 and sha(python_raw) == PYTHON, "whole fixed Python ELF")
    archive, archive_row = read(args.archive)
    need(sha(archive) == args.expected_archive_sha256, "whole explicit deployment archive")
    z = zipfile.ZipFile(io.BytesIO(archive))
    infos = z.infolist()
    names = [i.filename for i in infos]
    need(len(names) == len(set(names)) and "components-manifest.json" in names, "unique complete ZIP population")
    need(all(not i.is_dir() and stat.S_IFMT(i.external_attr >> 16) == stat.S_IFREG
             and stat.S_IMODE(i.external_attr >> 16) == 0o644 for i in infos), "ordinary exact ZIP member modes")
    for name in names:
        safe_relative(name)
    manifest_raw = z.read("components-manifest.json")
    need(sha(manifest_raw) == args.expected_manifest_sha256, "entire explicit component manifest")
    manifest = parse(manifest_raw)
    need(manifest["schema"] == "heptatorch.noalias3485.complete-admission-components.v1"
         and manifest["source_sha256"] == SOURCE, "exact E48 source identity and manifest")
    rows = manifest["files"]
    need(type(rows) is list and len(rows) == manifest["files_count"]
         and len({r["path"] for r in rows}) == len(rows), "whole component count and unique paths")
    wanted = {"components-manifest.json"} | {"repository/" + r["path"] for r in rows}
    need(set(names) == wanted, "exact archive and component populations")
    payloads = {}
    for row in rows:
        safe_relative(row["path"])
        raw = z.read("repository/" + row["path"])
        need(type(row["bytes"]) is int and len(raw) == row["bytes"] and sha(raw) == row["sha256"]
             and blob(raw) == row["git_blob_sha1"] and row["mode"] == 0o644,
             "complete original member and Git blob: " + row["path"])
        payloads[row["path"]] = raw
    need(sum(map(len, payloads.values())) == manifest["files_bytes"] and z.testzip() is None,
         "whole archive byte count and all member CRC/EOF")
    target = args.target
    need(target.is_absolute() and target.parent.resolve(strict=True) == target.parent
         and not target.exists() and not target.is_symlink(), "new canonical independent deployment root")
    os.umask(0o022)
    target.mkdir(mode=0o755, exist_ok=False)
    repository = target / "repository"
    repository.mkdir(mode=0o755, exist_ok=False)
    started = time.monotonic()
    records = {}
    for row in rows:
        path = repository / row["path"]
        write(path, payloads[row["path"]])
        _, records[row["path"]] = read(path, row)
    need(census(repository) == {r["path"] for r in rows}, "whole deployed repository population")
    for row in rows:
        raw, after = read(repository / row["path"], row)
        need(raw == payloads[row["path"]] and after == records[row["path"]],
             "every complete deployed byte and physical identity unchanged")
    need(read(own)[0] == own_raw and read(own)[1] == own_row, "entire program physically unchanged")
    need(read(python)[0] == python_raw and read(python)[1] == python_row, "entire Python physically unchanged")
    need(read(args.archive)[0] == archive and read(args.archive)[1] == archive_row,
         "entire uploaded archive physically unchanged")
    controls = {}
    for name, raw in (("components-manifest.json", manifest_raw), ("components.zip", archive),
                      ("deploy-program.py", own_raw)):
        controls[name] = write(target / name, raw)
    report = dict(schema="heptatorch.noalias3485.actual-complete-components-deployment.v1",
        status="PASS_COMPLETE_SOURCE_COMPONENT_DEPLOYMENT_ONLY", root=str(target), repository=str(repository),
        source_sha256=SOURCE, elapsed_seconds=time.monotonic() - started,
        files_count=len(rows), files_bytes=sum(map(len, payloads.values())),
        complete_manifest_sha256=sha(manifest_raw), complete_archive_sha256=sha(archive),
        complete_archive_bytes=len(archive), original_components=manifest,
        deployed_components=records, deployment_inputs=controls,
        actual_deployment_program=own_row, actual_python=python_row, actual_uploaded_archive=archive_row,
        exact_deployed_population=True, every_whole_file_rechecked=True,
        all_whole_git_blobs_matched=True, all_actual_physical_identities_rechecked=True,
        compiler_executed=False, native_execution_performed=False, Torch_executed=False,
        profile_admission_executed=False, original35_numerically_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    report_row = write(target / "deployment.json", encoded(report))
    print(json.dumps(dict(status=report["status"], repository=str(repository), files_count=len(rows),
        files_bytes=report["files_bytes"], report=report_row), sort_keys=True))

if __name__ == "__main__":
    main()
