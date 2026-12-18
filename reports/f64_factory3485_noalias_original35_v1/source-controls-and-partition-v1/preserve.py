"""Preserve and independently reread every original source-control file."""
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import zipfile

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repository"
OUT = REPO / "reports/f64_factory3485_noalias_original35_v1/source-controls-and-partition-v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
sha = lambda raw: hashlib.sha256(raw).hexdigest()
encoded = lambda value: (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def record(path):
    before = path.lstat()
    if stat.S_ISLNK(before.st_mode):
        raw = os.fsencode(os.readlink(path))
        assert all(getattr(path.lstat(), k) == getattr(before, k) for k in FIELDS)
        return raw, dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode),
                        kind="symbolic-link-target-text-only", link_target=os.fsdecode(raw),
                        physical={k: getattr(before, k) for k in FIELDS})
    assert path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink >= 1
    with path.open("rb") as stream:
        assert all(getattr(os.fstat(stream.fileno()), k) == getattr(before, k) for k in FIELDS)
        raw = stream.read()
        assert all(getattr(os.fstat(stream.fileno()), k) == getattr(before, k) for k in FIELDS)
    assert all(getattr(path.lstat(), k) == getattr(before, k) for k in FIELDS) and len(raw) == before.st_size
    return raw, dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode), kind="regular-file", physical={k: getattr(before, k) for k in FIELDS})


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream: stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes() == raw


report = json.loads((ROOT / "actual-v1/report.json").read_bytes())
assert report["status"] == "PASS_E48_CANONICAL800_SOURCE_AND_FULL_DENSE_PARTITION_ONLY"
assert report["inputs_before"] == report["inputs_after"]
for spelling, original in report["inputs_before"].items():
    raw, current = record(Path(spelling))
    assert all(current[k] == original[k] for k in ("path", "bytes", "sha256", "physical"))
members = {}
for label, directory in (("repository", REPO), ("actual", ROOT / "actual-v1")):
    for path in sorted(directory.rglob("*")):
        if path.is_file() or path.is_symlink(): members[label + "/" + str(path.relative_to(directory))] = path
members["interpreter/python3.12"] = Path(report["interpreter"]["path"])
members["preservation/preserve.py"] = Path(__file__).resolve()
members["preparation/derive.py"] = ROOT / "derive.py"
members["execution/execute.py"] = ROOT / "execute.py"
members["source/aggregate.hepta"] = Path("/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta")
payloads, index = {}, []
for logical, path in members.items():
    raw, row = record(path)
    key = "payloads/" + row["sha256"]
    assert key not in payloads or payloads[key] == raw
    payloads[key] = raw
    index.append(dict(row, logical_path=logical, member=key))
file_index = encoded(dict(schema="heptatorch.complete-original-files.v1", files=index, all_original_source_inputs_rechecked=True,
                          content_addressing_only=True, compiler_executed=False, native_executed=False, Torch_executed=False))
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, raw in [("files.json", file_index), *sorted(payloads.items())]:
        info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
archive_raw = buffer.getvalue()
with zipfile.ZipFile(io.BytesIO(archive_raw)) as archive:
    assert archive.testzip() is None and archive.read("files.json") == file_index
    assert set(archive.namelist()) == {"files.json", *payloads}
    for row in index:
        full = archive.read(row["member"])
        assert len(full) == row["bytes"] and sha(full) == row["sha256"]
        after_raw, after = record(Path(row["path"]))
        assert after_raw == full and all(after[k] == row[k] for k in ("path", "bytes", "sha256", "mode", "physical"))
write(ROOT / "complete-originals.zip", archive_raw)
parts = []
for number, start in enumerate(range(0, len(archive_raw), 250000)):
    name = f"complete-originals.zip.part-{number:03d}"
    raw = archive_raw[start:start + 250000]
    write(OUT / name, raw)
    parts.append(dict(path=name, bytes=len(raw), sha256=sha(raw)))
assert b"".join((OUT / row["path"]).read_bytes() for row in parts) == archive_raw
write(OUT / "files.json", file_index)
write(OUT / "index.json", encoded(dict(schema="heptatorch.noalias3485.original35-and-partition-source-archive.v1",
    source=report["source"], archive_bytes=len(archive_raw), archive_sha256=sha(archive_raw),
    logical_files=len(index), unique_payloads=len(payloads), logical_bytes=sum(row["bytes"] for row in index),
    parts=parts, complete_member_CRC_and_EOF_checked=True, every_original_physical_input_rechecked=True,
    original_source_process=report["source_process"], original_controls_process=report["controls_process"], original_partition_process=report["partition_process"],
    source_only=True, compiler_executed=False, native_executed=False, Torch_executed=False,
    actual_two_cold_admitted=False, full_original35_qualified=False, numerical_qualification_transferred=False)))
for name in ("report.json", "process-source/request.json", "process-source/terminal.json", "process-source/stdout", "process-source/stderr",
             "process-controls/request.json", "process-controls/terminal.json", "process-controls/stdout", "process-controls/stderr",
             "outer-launch-tool-result.json", "outer-terminal-tool-result.json", "process-partition/request.json", "process-partition/terminal.json", "process-partition/stdout", "process-partition/stderr", "partition/report.json"):
    write(OUT / name, (ROOT / "actual-v1" / name).read_bytes())
write(OUT / "preserve.py", Path(__file__).read_bytes())
rows = []
for path in sorted(REPO.rglob("*")):
    if path.is_file() and path.relative_to(REPO).parts[:2] != ("tests", "common2019_sum_f32_v1") and str(path.relative_to(REPO)) != "tools/current_runtime/source/runtime.hepta":
        raw, row = record(path)
        rows.append(dict(path=str(path.relative_to(REPO)), bytes=len(raw), sha256=sha(raw),
                         git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()))
manifest = dict(repository="TrillionniumFoundation/HeptaTorch", files=rows, source=report["source"],
                all_added_only=True, archive_bytes=len(archive_raw), archive_sha256=sha(archive_raw))
write(ROOT / "publication-manifest.json", encoded(manifest))
print(json.dumps(dict(files=len(rows), bytes=sum(row["bytes"] for row in rows), archive_bytes=len(archive_raw),
                     archive_sha256=sha(archive_raw), logical_files=len(index), unique_payloads=len(payloads)), sort_keys=True))
