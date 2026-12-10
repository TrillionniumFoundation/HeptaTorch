#!/usr/bin/env python3
"""Retain all Half47 producer/reader bytes, including the first failed admission."""
from pathlib import Path
import hashlib
import io
import json
import stat
import tarfile

BASE = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PREPARED = BASE / "dtype-execution-prepared-v1"
DRIVER = BASE / "HeptaTorch/tools/current_runtime/successor_dtype_observers"
DEST = BASE / "half47-unique-evidence-v2"
PINS = {
    BASE / "half47-unique-execution-v2/report.json":"535010a5271965c5a615a5dc14115fc5ef7f6f4078e10ef6b14a0251655f7888",
    BASE / "half47-unique-execution-v2/native/report.json":"bc24dac45e601855ca751ab7754b87fde221cccf3e406fb980e11152b6d8331c",
    BASE / "half47-unique-execution-v2/readback/report.json":"467d8f04b5cd0e44128a858979cbc76a11ffa18af36fcf39b6d9cd1d9364f78d",
    PREPARED / "preparation.json":"e088f66fc713952e9f10039f9b3bce898614176c72206aa3efd19925536c7bc0",
    PREPARED / "unique-reference-preparation.json":"748a6573dab5f748f8067959ad6a17751474a58907db14cb30b0cbacb1fe2681",
    DRIVER / "prepare_unique_reference.py":"365afbe3016156771daa23b1e4fd71e650dec0a931fe2fcad34c8941297f14a1",
    DRIVER / "run_half.py":"4c6bc84dc6339a09280a9e4aa3926516e3b9d4d909eabaef4e745387a0857d4c",
    DRIVER / "run_half_v2.py":"c208940bd52faa04a1deb4e12d74f42a0c5390e018c9306ab2e1bc762c67d371",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


for path, expected in PINS.items():
    assert sha(path.read_bytes()) == expected, path
assert not DEST.exists()
DEST.mkdir()
sources = {}


def add(path, prefix, root):
    st = path.lstat()
    assert stat.S_ISREG(st.st_mode), path
    name = prefix + "/" + str(path.relative_to(root))
    assert name not in sources or sources[name] == path
    sources[name] = path


counts = {}
for prefix, name, expected_count, expected_bytes in [
    ("failed-admission-and-strict-companions-v1", "half47-unique-execution-v1", 163, 238238973),
    ("successful-native-and-physical-readback-v2", "half47-unique-execution-v2", 6993, 114795882)]:
    directory = BASE / name
    files = sorted(p for p in directory.rglob("*") if p.is_file())
    assert len(files) == expected_count and sum(p.stat().st_size for p in files) == expected_bytes
    for p in files:
        add(p, prefix, directory)
for p in sorted(PREPARED.iterdir()):
    if p.is_file():
        add(p, "source-preparation", PREPARED)
current = PREPARED / "candidate/tools/current_runtime/successor_admission"
originals = json.loads((current / "original-inputs.json").read_bytes())["original_files"]
config = json.loads((current / "run-config.json").read_bytes())
for relative in set(originals) | set(config["additional_original_inputs"]):
    for side in ("original", "candidate"):
        add(PREPARED / side / relative, "source-preparation", PREPARED)
for relative in config["helper_inputs"]:
    p = PREPARED / "candidate" / relative
    if p.suffix in (".py", ".json", ".hepta") and p.is_file():
        add(p, "source-preparation", PREPARED)
for directory in ("metadata", "candidate/tools/current_runtime/successor_admission"):
    for p in sorted((PREPARED / directory).rglob("*")):
        if p.is_file():
            add(p, "source-preparation", PREPARED)
for name in ("prepare_unique_reference.py", "run_half.py", "run_half_v2.py"):
    add(DRIVER / name, "executed-coordinators", DRIVER)
oracle = BASE / "parallel-v3"
for name in ("report.json", "preparation/physical-inventory.json.gz",
             "preparation/create-venv/runner.json", "preparation/validate-installed/runner.json"):
    add(oracle / name, "private-oracle-preparation", oracle)
rows, category_files, category_bytes = [], {}, {}
for name, path in sorted(sources.items()):
    raw = path.read_bytes()
    mode = stat.S_IMODE(path.stat().st_mode)
    prefix = name.split("/", 1)[0]
    category_files[prefix] = category_files.get(prefix, 0) + 1
    category_bytes[prefix] = category_bytes.get(prefix, 0) + len(raw)
    rows.append(dict(member=name, physical_path=str(path), bytes=len(raw), sha256=sha(raw), mode=mode))
manifest = dict(schema="heptatorch.half47.complete-evidence-manifest.v1",
    complete_execution_v1_and_v2_directories=True, prior_failure_status_preserved=True,
    all_original47_native_and_reader_files_included=True,
    external_wheel_installed_and_cold_build_trees_included=False,
    external_dependencies="Complete physical paths, bytes, modes and hashes remain bound by the original physical reader and unique-reference preparation.",
    original_files=len(rows), original_bytes=sum(row["bytes"] for row in rows),
    category_files=category_files, category_bytes=category_bytes, members=rows)
mraw = encoded(manifest)
(DEST / "complete-half47-manifest.json").write_bytes(mraw)
archive = DEST / "complete-half47-execution-and-preparation.tar.xz"
with tarfile.open(archive, "w:xz", preset=6) as tar:
    for row in rows:
        raw = sources[row["member"]].read_bytes()
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
        info = tarfile.TarInfo(row["member"])
        info.size, info.mode, info.mtime = len(raw), row["mode"], 0
        tar.addfile(info, io.BytesIO(raw))
    info = tarfile.TarInfo("complete-half47-manifest.json")
    info.size, info.mode, info.mtime = len(mraw), 0o644, 0
    tar.addfile(info, io.BytesIO(mraw))
with tarfile.open(archive, "r:xz") as tar:
    assert tar.getnames() == [row["member"] for row in rows] + ["complete-half47-manifest.json"]
    for row in rows:
        member = tar.getmember(row["member"])
        assert member.isfile() and member.mode == row["mode"] and member.size == row["bytes"]
        assert sha(tar.extractfile(member).read()) == row["sha256"]
        p = sources[row["member"]]
        assert p.stat().st_size == row["bytes"] and stat.S_IMODE(p.stat().st_mode) == row["mode"]
        assert sha(p.read_bytes()) == row["sha256"]
    assert tar.extractfile("complete-half47-manifest.json").read() == mraw
raw = archive.read_bytes()
receipt = dict(schema="heptatorch.half47.complete-evidence-export.v1",
    status="PASS_COMPLETE_RAW_HALF47_EXECUTION_AND_PREPARATION_ARCHIVE",
    archive_path=str(archive), archive_bytes=len(raw), archive_sha256=sha(raw),
    manifest_path=str(DEST / "complete-half47-manifest.json"), manifest_bytes=len(mraw), manifest_sha256=sha(mraw),
    original_files=len(rows), original_bytes=manifest["original_bytes"],
    category_files=category_files, category_bytes=category_bytes,
    every_member_bytes_mode_sha256_verified=True, all_original_files_unchanged_after_archiving=True,
    complete_execution_v1_and_v2_directories=True, old_native_failure_preserved=True,
    external_wheel_installed_and_cold_build_trees_included=False)
(DEST / "complete-half47-bundle.json").write_bytes(encoded(receipt))
print(json.dumps(receipt, sort_keys=True), flush=True)
