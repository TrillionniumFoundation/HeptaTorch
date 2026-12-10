#!/usr/bin/env python3
"""Archive every F64 successor producer/reader byte and its complete source preparation."""
from pathlib import Path
import hashlib
import io
import json
import stat
import tarfile

BASE = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PREPARED = BASE / "f64-successor-execution-prepared-v1"
DRIVER = BASE / "HeptaTorch/tools/current_runtime/successor_dtype_observers"
DEST = BASE / "f64-original87-evidence-v1"
PINS = {
    BASE / "f64-original87-successor-execution-v1/report.json":"46d85480e030d40089d75d4d7c2241bab6951fcdaa7af8b978bfdf601ded6de8",
    BASE / "f64-original87-successor-execution-v1/native/report.json":"d18282d20a441ec993881843ca3deee63fac937f73f73ce5fed9d9384dd27c80",
    BASE / "f64-original87-successor-execution-v1/readback/report.json":"2acf239aa5e3ef504f5659710913d91a9a3c2a4e41d84e1aa8c5458dbd66461f",
    BASE / "f64-original87-successor-execution-v1/mandatory-F64/report.json":"6e0b1ce26ff25701ae1738a5467844f9a9afa89f04360de82cd84979576b335e",
    PREPARED / "preparation.json":"ad73b1678c7d9158d0f6007a1c5341f16c5a5d053bb9bbf4d7c5b181dcb1691e",
    PREPARED / "unique-reference-preparation.json":"9e14854c47a43555cd08d04005fb41e27d0881821961954c4dc5779e71ee0842",
    PREPARED / "f64-successor-preparation.json":"b6115d4603f4fb38725034d78a10f91f59cd3e0bc4173a87df0bda237b941499",
    DRIVER / "f64-source-contract.json":"43e57ae97bf810fa21bbdaa3039e5b8d27b464edfc4d27fde2c69c897c490951",
    DRIVER / "run_f64.py":"060a637778284c8bdad95fbfaad924385c9b6a4e66430bb259d10f457b82e8e5",
}
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
for path, digest in PINS.items():
    assert sha(path.read_bytes()) == digest, path
assert not DEST.exists()
DEST.mkdir()
sources = {}
def add(path, prefix, root):
    assert stat.S_ISREG(path.lstat().st_mode), path
    name = prefix + "/" + str(path.relative_to(root))
    assert name not in sources or sources[name] == path
    sources[name] = path
execution = BASE / "f64-original87-successor-execution-v1"
files = sorted(p for p in execution.rglob("*") if p.is_file())
assert len(files) == 25200 and sum(p.stat().st_size for p in files) == 819772383
for p in files:
    add(p, "complete-successor-execution", execution)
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
for directory in ("metadata", "candidate/tools/current_runtime/successor_admission",
                  "f64-successor-predecessor-inputs"):
    for p in sorted((PREPARED / directory).rglob("*")):
        if p.is_file():
            add(p, "source-preparation", PREPARED)
contract = json.loads((DRIVER / "f64-source-contract.json").read_bytes())
for name, expected in contract["inputs"].items():
    assert sha((DRIVER / name).read_bytes()) == expected
for name in sorted(set(contract["inputs"]) | {"f64-source-contract.json", "run_f64.py", "prepare_unique_reference.py"}):
    add(DRIVER / name, "executed-coordinators", DRIVER)
legacy = BASE / "original35-complete-chain-v3/original35/native"
for name in ("f64-48-source", "references/f64-48"):
    for p in sorted((legacy / name).rglob("*")):
        if p.is_file():
            add(p, "original-frozen-observer-and-reference", legacy)
failure = legacy / "f64_48/report.json"
assert sha(failure.read_bytes()) == "3340f88c8a68ba36237d2cc1c86f628953cadd1e8f2ac7411fb7cb96f9d224d9"
add(failure, "retained-prior-failure-report-only", legacy)
oracle = BASE / "parallel-v3"
for name in ("report.json", "preparation/physical-inventory.json.gz",
             "preparation/create-venv/runner.json", "preparation/validate-installed/runner.json"):
    add(oracle / name, "private-oracle-preparation", oracle)
rows, counts, sizes = [], {}, {}
for name, path in sorted(sources.items()):
    raw = path.read_bytes()
    prefix = name.split("/", 1)[0]
    counts[prefix] = counts.get(prefix, 0) + 1
    sizes[prefix] = sizes.get(prefix, 0) + len(raw)
    rows.append(dict(member=name, physical_path=str(path), bytes=len(raw),
                     sha256=sha(raw), mode=stat.S_IMODE(path.stat().st_mode)))
manifest = dict(schema="heptatorch.original87-f64.complete-evidence-manifest.v1",
    original_files=len(rows), original_bytes=sum(row["bytes"] for row in rows),
    complete_execution_directory=True, includes_all48_producer_and_full_physical_reader=True,
    includes_full_mandatory_F64_1124_native_execution=True,
    prior_failure_in_archive="complete report only; full failed producer remains in original35-complete-chain-v3",
    external_wheel_installed_and_cold_build_trees_included=False,
    external_dependencies="Complete physical paths, bytes, modes and hashes remain bound by the original physical reader and unique-reference preparation.",
    category_files=counts, category_bytes=sizes, members=rows)
mraw = encoded(manifest)
manifest_path = DEST / "complete-f64-manifest.json"
manifest_path.write_bytes(mraw)
archive = DEST / "complete-f64-execution-and-preparation.tar.xz"
with tarfile.open(archive, "w:xz", preset=6) as tar:
    for row in rows:
        raw = sources[row["member"]].read_bytes()
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256"]
        info = tarfile.TarInfo(row["member"])
        info.size, info.mode, info.mtime = len(raw), row["mode"], 0
        tar.addfile(info, io.BytesIO(raw))
    info = tarfile.TarInfo("complete-f64-manifest.json")
    info.size, info.mode, info.mtime = len(mraw), 0o644, 0
    tar.addfile(info, io.BytesIO(mraw))
with tarfile.open(archive, "r:xz") as tar:
    assert tar.getnames() == [row["member"] for row in rows] + ["complete-f64-manifest.json"]
    for row in rows:
        member = tar.getmember(row["member"])
        assert member.isfile() and member.mode == row["mode"] and member.size == row["bytes"]
        assert sha(tar.extractfile(member).read()) == row["sha256"]
        p = sources[row["member"]]
        assert p.stat().st_size == row["bytes"] and stat.S_IMODE(p.stat().st_mode) == row["mode"]
        assert sha(p.read_bytes()) == row["sha256"]
    assert tar.extractfile("complete-f64-manifest.json").read() == mraw
raw = archive.read_bytes()
receipt = dict(schema="heptatorch.original87-f64.complete-evidence-export.v1",
    status="PASS_COMPLETE_RAW_F64_EXECUTION_AND_PREPARATION_ARCHIVE",
    archive_path=str(archive), archive_bytes=len(raw), archive_sha256=sha(raw),
    manifest_path=str(manifest_path), manifest_bytes=len(mraw), manifest_sha256=sha(mraw),
    original_files=len(rows), original_bytes=manifest["original_bytes"],
    category_files=counts, category_bytes=sizes,
    every_member_bytes_mode_sha256_verified=True, all_original_files_unchanged_after_archiving=True,
    complete_execution_directory=True, old_native_failure_report_preserved=True,
    external_wheel_installed_and_cold_build_trees_included=False)
(DEST / "complete-f64-bundle.json").write_bytes(encoded(receipt))
print(json.dumps(receipt, sort_keys=True), flush=True)
