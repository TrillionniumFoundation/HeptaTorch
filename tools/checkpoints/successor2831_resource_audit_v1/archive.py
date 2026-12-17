"""Preserve the complete source audit and independent lookup original files."""
from pathlib import Path
import hashlib
import json
import os
import stat
import time
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "HeptaTorch_Resource7_2831_ConditionalAuditSource_CompleteOriginals_v1.zip"
ROOTS = [("audit", Path("/tmp/heptatorch-resource-audit-source-c10d-v1")),
         ("lookup", Path("/tmp/heptatorch-resource-lookup-domain-c10d-v1"))]


def check(ok, label):
    if not ok:
        raise ValueError("resource audit checkpoint: " + label)


def identify(path):
    before = path.lstat()
    check(stat.S_ISREG(before.st_mode), "regular original file")
    digest = hashlib.sha256()
    length = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
            length += len(block)
    after = path.lstat()
    check((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
          (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
          "full original file unchanged during reading")
    check(length == before.st_size, "whole original file length")
    return dict(path=str(path), bytes=length, sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode),
                device=before.st_dev, inode=before.st_ino, mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return raw


def main():
    started = time.monotonic()
    check(not ARCHIVE.exists(), "new isolated archive destination")
    originals = []
    for prefix, root in ROOTS:
        check(root.is_dir(), "complete source root exists")
        for path in sorted(root.rglob("*")):
            if path.is_file() or path.is_symlink():
                originals.append(dict(member=prefix + "/" + path.relative_to(root).as_posix(), **identify(path)))
    originals.append(dict(member="archive-producer.py", **identify(Path(__file__).resolve())))
    check(len({row["member"] for row in originals}) == len(originals), "unique complete archive member population")
    manifest = dict(schema="heptatorch.successor2831.resource-audit-originals.v1", files=originals,
        source_only=True, native_executed=False, full_resource7_qualification_complete=False,
        status="COMPLETE_AUDIT_AND_LOOKUP_ORIGINALS", original_bytes=sum(row["bytes"] for row in originals))
    manifest_raw = save(ROOT / "complete-originals-manifest.json", manifest)
    with zipfile.ZipFile(ARCHIVE, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as archive:
        for row in originals:
            archive.write(row["path"], row["member"])
        info = zipfile.ZipInfo("complete-originals-manifest.json")
        info.create_system = 3
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, manifest_raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with ARCHIVE.open("rb") as stream:
        os.fsync(stream.fileno())
    with zipfile.ZipFile(ARCHIVE) as archive:
        check(len(archive.infolist()) == len(originals) + 1, "complete ZIP member population")
        check(len(archive.namelist()) == len(set(archive.namelist())), "no duplicate members")
        check(archive.read("complete-originals-manifest.json") == manifest_raw, "whole embedded manifest")
        for row in originals:
            info = archive.getinfo(row["member"])
            check(info.file_size == row["bytes"], "full member length")
            check(stat.S_IMODE(info.external_attr >> 16) == row["mode"], "full original member mode")
            digest = hashlib.sha256()
            length = 0
            with archive.open(info) as stream:
                for block in iter(lambda: stream.read(65536), b""):
                    digest.update(block)
                    length += len(block)
            check(length == row["bytes"] and digest.hexdigest() == row["sha256"], "complete member hash and CRC to EOF")
            check(identify(Path(row["path"])) == {k: v for k, v in row.items() if k != "member"},
                  "every complete original unchanged after all archive reads")
    proof = dict(schema="heptatorch.successor2831.resource-audit-checkpoint.v1",
        status="PASS_ALL_ORIGINAL_FILES_ZIP_SHA_MODE_CRC_AND_EOF_READBACK", archive=identify(ARCHIVE),
        manifest=identify(ROOT / "complete-originals-manifest.json"), original_files=len(originals),
        zip_members=len(originals) + 1, original_bytes=manifest["original_bytes"],
        all_originals_read_before_and_after=True, all_full_member_hashes_verified=True,
        source_only=True, native_executed=False, library_saved=False,
        full_resource7_qualification_complete=False, elapsed_seconds=time.monotonic() - started)
    save(ROOT / "complete-originals-verification.json", proof)
    print(json.dumps(proof, sort_keys=True))


if __name__ == "__main__":
    main()
