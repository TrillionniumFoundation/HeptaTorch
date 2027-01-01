#!/usr/bin/env python3
"""Read and preserve the unique current native65's complete inputs and outputs."""
from pathlib import Path
import base64
import hashlib
import json
import os
import resource
import signal
import stat
import time
import zipfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
OUT = ROOT / "complete-native65-v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_uid", "st_gid", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink()
    fields = tuple(getattr(before, key) for key in FIELDS)
    raw = path.read_bytes()
    assert len(raw) == before.st_size and fields == tuple(getattr(path.lstat(), key) for key in FIELDS)
    return raw, fields

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.nice(0)))
    signal.alarm(90)
    start, cpu = time.monotonic(), time.process_time()
    OUT.mkdir(exist_ok=False)
    selected = {}
    for relative, target in [("source-v1/package", "package"), ("native-8b83e0a1-v2", "native65")]:
        directory = ROOT / relative
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                selected[target + "/" + path.relative_to(directory).as_posix()] = path
    assert sum(name.startswith("package/") for name in selected) == 113
    assert sum(name.startswith("native65/") for name in selected) == 204
    for name in ("stack-module-compiler", "stack-linker-session"):
        selected["toolchain/" + name] = BASE / "integration38b5-mov32-v1/toolchain" / name
    for name in ("RUN_NATIVE65_ONCE.v2.py", "PREPARE_NATIVE65.v2.py", "COMPLETE_NATIVE65_CONTROL_RELATION.json", "EXECUTOR_OBSERVATIONS.json", "CAPTURE_NATIVE65_INPUT_OUTPUT.v1.py"):
        selected["controls/" + name] = ROOT / name
    rows = []
    content_map = {}
    archive = OUT / "COMPLETE_NATIVE65.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for name, path in sorted(selected.items()):
            raw, fields = read(path)
            item = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = fields[2] << 16
            z.writestr(item, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
            row = {"member": name, "original_path": str(path), "original_physical_fields": fields, **pin(raw)}
            rows.append(row)
            content_map.setdefault((row["bytes"], row["sha256"]), []).append(name)
        original_index = {"schema": "heptatorch.native65.complete-original-files.v1", "native65_session": 84558, "original_files": rows, "original_files_count": len(rows), "original_bytes": sum(row["bytes"] for row in rows), "native_reexecuted": False, "compiler_or_linker_reexecuted": False, "original_mode_and_ns_preserved_in_index": True}
        manifest = enc(original_index)
        z.writestr("ORIGINAL_FILES.json", manifest, compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
    # Every original physical input and its complete byte payload remains unchanged.
    restored_rows = []
    with zipfile.ZipFile(archive) as z:
        assert z.namelist() == [row["member"] for row in rows] + ["ORIGINAL_FILES.json"]
        assert z.read("ORIGINAL_FILES.json") == manifest
        for row in rows:
            name, path = row["member"], Path(row["original_path"])
            raw, fields = read(path)
            restored = z.read(name)
            assert raw == restored and fields == tuple(row["original_physical_fields"])
            assert pin(restored) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha")}
            assert z.getinfo(name).external_attr >> 16 == fields[2]
            restored_rows.append({"member": name, "whole_original_bytes_equal": True, "CRC_verified": True})
    native_report = json.loads(read(ROOT / "native-8b83e0a1-v2/REPORT.json")[0])
    assert native_report["status"] == "PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"
    input_roles = []
    for path, identity in native_report["whole_inputs_before"].items():
        found = content_map.get((identity["bytes"], identity["sha256"]))
        assert found, path
        input_roles.append({"original_input_path": path, "complete_payload_members": found, "content": {key: identity[key] for key in ("bytes", "sha256", "git_blob_sha")}})
    assert len(input_roles) == 116
    archive_raw, _ = read(archive)
    pieces = []
    for index, offset in enumerate(range(0, len(archive_raw), 393216)):
        chunk = archive_raw[offset:offset + 393216]
        name = "parts/part-" + str(index).zfill(4) + ".json"
        body = enc({"schema": "heptatorch.native65.complete-original-zip-part.v1", "index": index, "offset": offset, "bytes": len(chunk), "sha256": hashlib.sha256(chunk).hexdigest(), "encoding": "base64", "data": base64.b64encode(chunk).decode()})
        put(OUT / name, body)
        decoded = base64.b64decode(json.loads(body)["data"], validate=True)
        assert decoded == chunk
        pieces.append({"path": name, **pin(body)})
    rebuilt = bytearray()
    for piece in pieces:
        body = read(OUT / piece["path"])[0]
        assert pin(body) == {key: piece[key] for key in ("bytes", "sha256", "git_blob_sha")}
        obj = json.loads(body)
        assert obj["offset"] == len(rebuilt)
        rebuilt.extend(base64.b64decode(obj["data"], validate=True))
    assert bytes(rebuilt) == archive_raw
    index = {"schema": "heptatorch.native65.complete-input-output-custody.v1", "status": "PASS_COMPLETE_NATIVE65_BYTES_AND_116_INPUT_ROLES", "original_files": rows, "original_files_count": len(rows), "original_bytes": sum(row["bytes"] for row in rows), "archive": pin(archive_raw), "archive_members": len(rows) + 1, "compression_level": 1, "complete_parts": pieces, "all_original_CRC_SHA_Git_and_modes_equal": True, "all116_input_roles_resolved_by_whole_content": input_roles, "native65_session": 84558, "native_reexecuted": False, "compiler_or_linker_reexecuted": False, "source_VM_reexecuted": False, "raw_reports_reencoded": False, "original_source11116": "UNKNOWN", "aggregate_cgroup_qualification": False, "full_PyTorch": False, "capture_CPU_seconds": time.process_time() - cpu, "capture_wall_seconds": time.monotonic() - start, "capture_limits": {"CPU_seconds": 60, "wall_seconds": 90, "AS_bytes": 2147483648, "nice": 19}}
    assert index["capture_CPU_seconds"] < 60 and index["capture_wall_seconds"] < 90
    put(OUT / "INDEX.json", enc(index))
    print(json.dumps({key: index[key] for key in ("status", "original_files_count", "original_bytes", "archive", "archive_members", "capture_CPU_seconds", "capture_wall_seconds")}), flush=True)

if __name__ == "__main__":
    main()
