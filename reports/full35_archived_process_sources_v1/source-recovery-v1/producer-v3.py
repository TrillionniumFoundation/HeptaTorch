"""Recover three fixed original client source capsules for source-only review."""
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tarfile
import traceback

ROOT = Path("/tmp/heptatorch-full35-archive-client-source-c10d-v3")
FIXED = {
    "half47": (471936, "875d8dc72d0e8c7d15b3aa0f9c90176cbe4c90a532895d5a85d73395e4a87c0b",
               28252, "6a0b3541412976672e7b4abeddc714aa198139f9ec705fcaa769748e7e72f9a0", 146, 11400278),
    "f6448": (488232, "10029f4ee37980f435f562795c5a7e7a51e10762248f1780a460c76c9741135d",
              21105, "29c36cfe0b0b2861419457e69918d7e1382ecce96a7d46a1a7ac1c841fbc2edc", 110, 7735468),
    "baseline": (281676, "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
                 2854, "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca", 10, 2439403),
}

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)

def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         "complete published source bytes and mode")

def main(expected_tag):
    envelope_path = Path("/tmp/heptatorch-full35-archive-client-" + expected_tag + "-input-v3.json")
    with envelope_path.open("rb") as envelope:
        raw_config = envelope.read(1048577)
    need(len(raw_config) <= 1048576, "bounded source envelope")
    config = strict(raw_config)
    need(set(config) == {"tag", "archive_base64", "manifest_base64"} and config["tag"] in FIXED,
         "one declared immutable capsule")
    tag = config["tag"]
    need(tag == expected_tag, "fixed independently selected source capsule")
    size, digest, msize, mdigest, count, payload = FIXED[tag]
    archive = base64.b64decode(config["archive_base64"], validate=True)
    manifest_raw = base64.b64decode(config["manifest_base64"], validate=True)
    need(base64.b64encode(archive).decode() == config["archive_base64"]
         and base64.b64encode(manifest_raw).decode() == config["manifest_base64"],
         "canonical source envelope")
    need(len(archive) == size and sha(archive) == digest
         and len(manifest_raw) == msize and sha(manifest_raw) == mdigest,
         "entire original archive and manifest fixed identities")
    manifest = strict(manifest_raw)
    need(manifest["file_count"] == len(manifest["files"]) == count
         and manifest["payload_bytes"] == payload
         and sum(row["bytes"] for row in manifest["files"].values()) == payload,
         "entire fixed source population")
    need(manifest["archive"]["bytes"] == size and manifest["archive"]["sha256"] == digest
         and manifest["archive"]["path"] == "complete.tar.xz", "original archive declaration")
    need(shutil.disk_usage("/tmp").free >= 20 * 1024**3, "original 20 GiB free-space floor")
    root = ROOT / tag
    need(not root.exists() and not root.is_symlink(), "independent fresh source destination")
    root.mkdir(parents=True, exist_ok=False)
    write(root / "request.json", raw_config)
    need(sys.orig_argv[-2] == "-c", "explicit source-only Python invocation")
    producer = sys.orig_argv[-1].encode()
    write(root / "producer.py", producer)
    write(root / "invocation.json", encoded(dict(argv=sys.orig_argv,
          stdin_bytes=len(raw_config), stdin_sha256=sha(raw_config),
          producer_bytes=len(producer), producer_sha256=sha(producer))))
    write(root / "complete.tar.xz", archive)
    write(root / "manifest.json", manifest_raw)
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    tar_bytes = decoder.decompress(archive, max_length=payload + (count + 2) * 10240)
    need(decoder.eof and decoder.unused_data == b"", "whole XZ integrity and no trailing stream")
    seen, identities = set(), {}
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as package:
        for member in package:
            path = PurePosixPath(member.name)
            need(member.isfile() and member.name not in seen and member.name in manifest["files"]
                 and path.parts and not path.is_absolute() and ".." not in path.parts
                 and "\\" not in member.name and str(path) == member.name,
                 "every and only safe regular original member")
            expected = manifest["files"][member.name]
            content = package.extractfile(member).read()
            row = dict(bytes=len(content), sha256=sha(content), mode=member.mode)
            need(member.size == row["bytes"] == expected["bytes"]
                 and row["sha256"] == expected["sha256"] and row["mode"] == expected["mode"],
                 "entire original member SHA, bytes, mode and EOF")
            write(root / "source" / member.name, content, member.mode)
            seen.add(member.name)
            identities[member.name] = row
    need(seen == set(manifest["files"]), "complete original member population")
    for name, identity in identities.items():
        path = root / "source" / name
        need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1
             and dict(bytes=path.stat().st_size, sha256=sha(path.read_bytes()),
                      mode=stat.S_IMODE(path.stat().st_mode)) == identity,
             "whole restored source independent final readback")
    need((root / "complete.tar.xz").read_bytes() == archive
         and (root / "manifest.json").read_bytes() == manifest_raw, "immutable inputs unchanged")
    report = dict(schema="heptatorch.full35.archive-client-source-recovery.v1",
        status="PASS_COMPLETE_FIXED_SOURCE_CAPSULE_ONLY", tag=tag,
        archive=dict(bytes=size, sha256=digest), manifest=dict(bytes=msize, sha256=mdigest),
        complete_original_files=count, complete_original_payload_bytes=payload, files=identities,
        native_executed=False, Torch_executed=False, runtime_qualification_transferred=False)
    write(root / "report.json", encoded(report))
    print(json.dumps({key: report[key] for key in
          ("status", "tag", "complete_original_files", "complete_original_payload_bytes")}))

if __name__ == "__main__":
    for selected_tag in ("f6448", "baseline"):
        main(selected_tag)
