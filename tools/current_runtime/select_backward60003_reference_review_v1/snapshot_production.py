#!/usr/bin/env python3
"""Copy original production bytes to a deterministic archive; never launch them."""
import difflib
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import tarfile


BASE = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "evidence"
ROOTS = ("native_select_backward60003_v2", "native_select_backward60003_v2a")


def pins(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def main():
    archive = OUT / "original-production-v2-v2a.tar.gz"
    assert not archive.exists(), "Fresh output required; never replace an original snapshot"
    paths = []
    excluded = []
    for root_name in ROOTS:
        root = BASE / root_name
        assert root.is_dir() and not root.is_symlink()
        for dirname, dirnames, filenames in os.walk(root, followlinks=False):
            accepted = []
            for name in sorted(dirnames):
                p = Path(dirname) / name
                if "fault_fixture" in name:
                    excluded.append(str(p.relative_to(BASE)))
                else:
                    assert not p.is_symlink(), p
                    accepted.append(name)
            dirnames[:] = accepted
            for name in sorted(filenames):
                p = Path(dirname) / name
                if "fault_fixture" in name:
                    excluded.append(str(p.relative_to(BASE)))
                    continue
                assert p.is_file() and not p.is_symlink(), p
                paths.append(p)
    entries = []
    with archive.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream, mode="wb", mtime=0, filename="", compresslevel=9) as zipped:
            with tarfile.open(fileobj=zipped, mode="w|", format=tarfile.PAX_FORMAT) as tar:
                for p in sorted(paths):
                    before = p.stat()
                    raw = p.read_bytes()
                    after = p.stat()
                    assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns), p
                    name = str(p.relative_to(BASE))
                    info = tarfile.TarInfo(name)
                    info.size = len(raw)
                    info.mode = 0o755 if before.st_mode & 0o111 else 0o644
                    info.mtime = 0
                    tar.addfile(info, io.BytesIO(raw))
                    entries.append({"path": name, "mode": oct(info.mode), **pins(raw)})
    # Verify every archived member and then prove all source files remain identical.
    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        assert len(members) == len(entries)
        for member, entry in zip(members, entries):
            assert member.isfile() and member.name == entry["path"]
            assert pins(tar.extractfile(member).read()) == {k:entry[k] for k in ("bytes","sha256","git_blob_sha1")}
    for entry in entries:
        assert pins((BASE / entry["path"]).read_bytes()) == {k:entry[k] for k in ("bytes","sha256","git_blob_sha1")}
    inventory = {
        "schema": "heptatorch.select60003.production-originals.v1",
        "operation": "read original files, archive original bytes, and verify without executing production code",
        "source_roots": list(ROOTS), "files": entries,
        "file_count": len(entries), "total_bytes": sum(x["bytes"] for x in entries),
        "archive": {"path": archive.name, **pins(archive.read_bytes())},
        "original_bytes_unchanged_after_capture": True,
        "excluded_without_opening": sorted(excluded),
        "native_or_reference_processes_launched": False,
    }
    dump(OUT / "original-production-inventory.json", inventory)
    maps = [{x["path"][len(root)+1:]: x for x in entries if x["path"].startswith(root+"/")} for root in ROOTS]
    source_prefixes = ("source/", "qualification/", "repository/", "boundary/", "inputs/", "toolchain/")
    keys = sorted({p for m in maps for p in m if p.startswith(source_prefixes)})
    differences = []
    same = []
    hunks = []
    for key in keys:
        pair = [m.get(key) for m in maps]
        assert all(pair), key
        if pair[0]["sha256"] == pair[1]["sha256"]:
            same.append(key)
        else:
            before, after = [(BASE / root / key).read_text() for root in ROOTS]
            differences.append({"path":key, "v2":pair[0], "v2a":pair[1]})
            hunks.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                           fromfile=ROOTS[0]+"/"+key, tofile=ROOTS[1]+"/"+key))
    expected = {"qualification/source-lock.json", "qualification/support.py", "source/artifacts42.py",
                "source/execution-sources.json", "source/profile.json"}
    assert {x["path"] for x in differences} == expected
    assert all(key in same for key in keys if key.endswith(".hepta"))
    (OUT / "v2-v2a-reader-identity.diff").write_text("".join(hunks))
    dump(OUT / "v2-v2a-byte-comparison.json", {
        "schema":"heptatorch.select60003.production-source-comparison.v1",
        "compared_paths": len(keys), "unchanged_paths":same,"changed_paths":differences,
        "all_hia_sources_byte_identical":True, "qualification_cases_byte_identical":True,
        "change_scope":"five reader identity/source manifest pin files; textual diff retained",
        "native_or_reference_processes_launched":False})
    print(json.dumps({"files":len(entries),"bytes":inventory["total_bytes"],"archive":inventory["archive"],
                      "same_source_files":len(same),"changed_source_files":[x["path"] for x in differences]},sort_keys=True))


if __name__ == "__main__":
    main()
