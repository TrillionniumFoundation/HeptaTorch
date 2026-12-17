#!/usr/bin/env python3
"""Capture every original product and independently restore each byte and mode."""
import hashlib
import json
import os
from pathlib import Path
import stat
import zipfile

BASE = Path(__file__).resolve().parent
OUT = BASE / "complete-capture-v1"
OUT.mkdir(exist_ok=False)
ROOTS = ["repository", "parent3128.hepta", "toolchain", "paired-v1", "paired-authority-v1",
         "normal18-v1", "normal18-authority-v1", "normal18-inputs.json", "supervise.py",
         "source-publication-complete-v1.json"]


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1
    raw = path.read_bytes()
    after = path.lstat()
    assert len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
        for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"))
    return raw, stat.S_IMODE(before.st_mode)


rows, directories = [], set()
for relative in ROOTS:
    path = BASE / relative
    if path.is_dir():
        paths = sorted(path.rglob("*"))
        directories.add(relative)
    else:
        paths = [path]
    for p in paths:
        assert not p.is_symlink()
        name = p.relative_to(BASE).as_posix()
        if p.is_dir():
            directories.add(name)
        else:
            raw, mode = read(p)
            rows.append(dict(path=name, mode=mode, **pin(raw)))
assert len(rows) == len({row["path"] for row in rows})
archive = OUT / "HeptaTorch_ElementaryMatmul3131_Normal18_Complete_r121_v1.zip"
with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for directory in sorted(directories):
        i = zipfile.ZipInfo(directory + "/")
        i.create_system = 3
        i.external_attr = ((stat.S_IFDIR | 0o755) << 16) | 0x10
        z.writestr(i, b"")
    for row in rows:
        raw, mode = read(BASE / row["path"])
        assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")} and mode == row["mode"]
        i = zipfile.ZipInfo(row["path"])
        i.create_system = 3
        i.external_attr = (stat.S_IFREG | mode) << 16
        i.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(i, raw)
restored = OUT / "restored"
restored.mkdir()
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    members = {i.filename: i for i in z.infolist()}
    assert len(members) == len(rows) + len(directories)
    assert set(members) == {r["path"] for r in rows} | {d + "/" for d in directories}
    for directory in sorted(directories):
        (restored / directory).mkdir(parents=True, exist_ok=True)
    for row in rows:
        name = row["path"]
        i = members[name]
        raw = z.read(i)
        assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")}
        assert stat.S_IMODE(i.external_attr >> 16) == row["mode"]
        p = restored / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f:
            f.write(raw)
        p.chmod(row["mode"])
for row in rows:
    raw, mode = read(restored / row["path"])
    assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")} and mode == row["mode"]
    original, original_mode = read(BASE / row["path"])
    assert original == raw and original_mode == mode
result = dict(schema="heptatorch.f64-elementary-matmul3131.complete-original-capture.v1",
              status="PASS_COMPLETE_CAPTURE_AND_INDEPENDENT_RESTORE", archive=pin(archive.read_bytes()),
              files=len(rows), directories=len(directories), uncompressed_bytes=sum(r["bytes"] for r in rows),
              members=rows, directory_names=sorted(directories),
              all_original_bytes_crc_sha_modes_verified=True, all_independent_restored_bytes_and_modes_verified=True,
              source_and_native_products_executed=False, Torch_executed=False, semantic_replay=False,
              full_pytorch_rewrite_complete=False)
manifest = OUT / "HeptaTorch_ElementaryMatmul3131_Normal18_Complete_r121_v1.manifest.json"
manifest.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
print(json.dumps({k: result[k] for k in ("status", "archive", "files", "directories", "uncompressed_bytes")}), flush=True)
