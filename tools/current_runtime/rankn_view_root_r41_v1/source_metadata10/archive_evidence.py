#!/usr/bin/env python3
"""Archive the verified source generation and complete metadata evidence without lossy rewrites."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def read(path):
    assert path.resolve(strict=True) == path
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        first = os.fstat(fd)
        assert stat.S_ISREG(first.st_mode) and first.st_nlink == 1
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        assert physical(first) == physical(os.fstat(fd)) == physical(path.lstat())
    finally:
        os.close(fd)
    return raw, dict(pin(raw), mode=stat.S_IMODE(first.st_mode), physical9=physical(first))


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def write_json(path, value):
    raw = encoded(value)
    with path.open("xb") as stream:
        stream.write(raw)
    return pin(raw)


def safe(name):
    path = PurePosixPath(name)
    assert path.parts and not path.is_absolute() and ".." not in path.parts
    assert "\\" not in name and str(path) == name
    return name


def emit(archive, name, raw, mode):
    item = tarfile.TarInfo(safe(name))
    item.size, item.mode, item.mtime = len(raw), mode, 0
    item.uid = item.gid = 0
    item.uname = item.gname = ""
    archive.addfile(item, io.BytesIO(raw))


def make_archive(path, sources, excluded, extra):
    assert not path.exists()
    rows = {}
    with tarfile.open(path, "w:xz", preset=6, format=tarfile.PAX_FORMAT) as archive:
        for name, source, expected in sources:
            raw, observed = read(source)
            assert expected is None or observed == expected, "changed archived source: " + str(source)
            assert name not in rows
            rows[name] = dict(observed, source_path=str(source))
            emit(archive, name, raw, observed["mode"])
        index = encoded(dict(schema="heptatorch.root64.metadata10.archive-members.v1",
                             members=rows, member_count=len(rows),
                             payload_bytes=sum(row["bytes"] for row in rows.values()),
                             all_source_bytes_and_nine_fields_read_stably=True, **extra))
        exclusions = encoded(dict(schema="heptatorch.root64.metadata10.archive-exclusions.v1",
                                  files=excluded, original_files_kept_on_host=True))
        emit(archive, "MEMBER_INDEX.json", index, 0o644)
        emit(archive, "EXCLUDED_INDEX.json", exclusions, 0o644)
    seen = set()
    with tarfile.open(path, "r:xz") as archive:
        for item in archive:
            safe(item.name)
            assert item.isfile() and item.name not in seen
            seen.add(item.name)
            raw = archive.extractfile(item).read()
            if item.name == "MEMBER_INDEX.json":
                assert raw == index and item.mode == 0o644
            elif item.name == "EXCLUDED_INDEX.json":
                assert raw == exclusions and item.mode == 0o644
            else:
                row = rows[item.name]
                assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")}
                assert item.size == row["bytes"] and item.mode == row["mode"]
    assert seen == set(rows) | {"MEMBER_INDEX.json", "EXCLUDED_INDEX.json"}
    for name, source, expected in sources:
        assert physical(source.lstat()) == rows[name]["physical9"]
    raw, archive_pin = read(path)
    git_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    result = dict(schema="heptatorch.root64.metadata10.verified-archive.v1",
                  status="PASS_COMPLETE_MEMBER_READBACK", archive=dict(archive_pin, path=str(path), git_blob_sha1=git_blob),
                  payload_files=len(rows), total_members=len(seen), member_index=pin(index),
                  excluded_index=pin(exclusions), excluded_files=len(excluded),
                  payload_bytes=sum(row["bytes"] for row in rows.values()),
                  every_member_size_sha256_mode_verified=True,
                  all_source_nine_fields_unchanged_through_archive=True,
                  under_11million_bytes=len(raw) <= 11000000)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "consumer", "evidence", "package"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert all(path.is_absolute() for path in vars(args).values())
    R, C, E, P = args.repository, args.consumer, args.evidence, args.package
    out = P / "evidence"
    out.mkdir(exist_ok=True)
    inventory = json.loads((E / "generation-restoration-r2/all-new-consumer-files.json").read_bytes())
    assert len(inventory) == 2362
    wheel_name = C / "build/pytorch-reference-wheel.whl"
    wheel_pin = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
    wheel_url = "https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
    sources, excluded = [], []
    for name, expected in sorted(inventory.items()):
        path = Path(name)
        relative = path.relative_to(C).as_posix()
        if path == wheel_name:
            assert {key: expected[key] for key in wheel_pin} == wheel_pin
            excluded.append(dict(path=str(path), pin=expected, reason="Exact official wheel retained separately; no wheel execution in this increment.", original_public_url=wheel_url))
        else:
            sources.append(("consumer/" + relative, path, expected))
    consumer_archive = out / "recovered-consumer-originals.tar.xz"
    consumer_result = make_archive(consumer_archive, sources, excluded,
                                  dict(scope="all 2362 recovered consumer files; only the pinned official wheel excluded",
                                       original_consumer_files=2362, original_bytes_except_wheel_complete=True))
    write_json(out / "RECOVERED_CONSUMER_ARCHIVE.json", consumer_result)
    reference_path = C / "validation/cat-metadata10-reference/complete.tar.xz"
    reference_raw, reference_pin = read(reference_path)
    assert pin(reference_raw) == dict(bytes=2170176, sha256="858e5d2b60aed8ee881c8b1b524c161b676e261f1176efe207b00e8af8e4b9ba")
    reference_payloads = {}
    with tarfile.open(fileobj=io.BytesIO(reference_raw), mode="r:xz") as archive:
        for item in archive:
            assert item.isfile()
            raw = archive.extractfile(item).read()
            reference_payloads[(len(raw), hashlib.sha256(raw).hexdigest())] = item.name
    sources, excluded = [], []
    for path in sorted(E.rglob("*")):
        if path.is_dir():
            assert not path.is_symlink()
            continue
        assert path.is_file() and not path.is_symlink()
        relative = path.relative_to(E).as_posix()
        if relative in ("source-wheel-recovery-r1/original.whl", "source-wheel-recovery-r1/report.json"):
            raw, observed = read(path)
            if relative.endswith(".whl"):
                assert pin(raw) == wheel_pin
                reason = "Exact official wheel retained on host and identified in recovered consumer excluded index."
            else:
                assert pin(raw) == dict(bytes=2071, sha256="9e5f7f9ac4d167cca0daf0c2f1cf847cfa0410a3ad0e032746f61e3fa4f2e1e4")
                reason = "HTTP response Set-Cookie omitted from publication; exact other JSON values are in public-provenance/wheel-download-redacted.json."
            excluded.append(dict(path=str(path), pin=observed, reason=reason))
            continue
        if path.name == "python3.12" and "/reference/interpreter/" in str(path):
            raw, observed = read(path)
            key = (len(raw), hashlib.sha256(raw).hexdigest())
            assert key in reference_payloads
            excluded.append(dict(path=str(path), pin=observed, reason="Exact duplicate frozen-reference interpreter; complete original bytes remain in the pinned reference archive included in recovered-consumer-originals.tar.xz.",
                                 consumer_archive=consumer_result["archive"],
                                 consumer_member="consumer/validation/cat-metadata10-reference/complete.tar.xz",
                                 frozen_reference_archive=pin(reference_raw),
                                 frozen_reference_member=reference_payloads[key]))
            continue
        sources.append(("active-evidence/" + relative, path, None))
    old_root = R / "build/default-promotion-v25-root64-source33"
    for name in ("metadata10-native-v1", "metadata10-native-v2"):
        root = old_root / name
        assert root.is_dir(), "historical failed run must remain available: " + str(root)
        for path in sorted(root.rglob("*")):
            if path.is_dir():
                assert not path.is_symlink()
                continue
            assert path.is_file() and not path.is_symlink()
            if path.name == "python3.12" and "/reference/interpreter/" in str(path):
                raw, observed = read(path)
                key = (len(raw), hashlib.sha256(raw).hexdigest())
                assert key in reference_payloads
                excluded.append(dict(path=str(path), pin=observed,
                                     reason="Exact duplicate frozen-reference interpreter retained in pinned source archive.",
                                     consumer_archive=consumer_result["archive"],
                                     consumer_member="consumer/validation/cat-metadata10-reference/complete.tar.xz",
                                     frozen_reference_member=reference_payloads[key]))
                continue
            sources.append(("historical-failed-native/" + name + "/" + path.relative_to(root).as_posix(), path, None))
    raw_result = make_archive(out / "metadata10-complete-evidence.tar.xz", sources, excluded,
                              dict(scope="complete observations, original owner snapshots, traces, process records, recovery lineage, original33 reports and preserved failed attempts",
                                   consumer_archive=consumer_result["archive"]))
    write_json(out / "RAW_EVIDENCE_ARCHIVE.json", raw_result)
    summary = dict(schema="heptatorch.root64.metadata10.complete-archive-set.v1",
                   status="PASS_ALL_MEMBERS_READ_BACK",
                   recovered_consumer=consumer_result, complete_raw_evidence=raw_result,
                   no_source_or_evidence_deleted=True)
    write_json(out / "ARCHIVE_SET.json", summary)
    print(json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
