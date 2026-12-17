#!/usr/bin/env python3
"""Preserve every existing original7 output and verify the complete archive."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile
import traceback


def need(ok, why):
    if not ok:
        raise ValueError("original7 preservation: " + why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    path.chmod(0o644)


def census(root):
    records = {}
    for path in sorted(root.rglob("*")):
        st = path.lstat()
        need(not path.is_symlink(), "no symbolic links")
        relative = path.relative_to(root).as_posix()
        if stat.S_ISDIR(st.st_mode):
            records[relative] = dict(kind="directory", mode=stat.S_IMODE(st.st_mode))
        else:
            need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "independent ordinary file")
            digest = hashlib.sha256()
            size = 0
            with path.open("rb") as source:
                while block := source.read(1 << 20):
                    size += len(block)
                    digest.update(block)
            after = path.lstat()
            need(all(getattr(st, key) == getattr(after, key) for key in
                     ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")),
                 "complete unchanged read")
            records[relative] = dict(kind="file", mode=stat.S_IMODE(st.st_mode),
                                     bytes=size, sha256=digest.hexdigest())
    return records


def preserve(root, output):
    root = root.resolve(strict=True)
    output = output.absolute()
    need(root.is_dir() and not output.exists() and output.resolve() == output
         and not output.is_relative_to(root) and not root.is_relative_to(output),
         "new independent archive directory")
    output.mkdir(parents=True)
    before = census(root)
    save(output / "manifest.json", before)
    archive = output / "complete-originals.tar.xz"
    with tarfile.open(archive, "x:xz", preset=6, format=tarfile.PAX_FORMAT) as target:
        for name, record in before.items():
            path = root / name
            info = tarfile.TarInfo(name)
            info.mode = record["mode"]
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            if record["kind"] == "directory":
                info.type = tarfile.DIRTYPE
                target.addfile(info)
            else:
                info.size = record["bytes"]
                with path.open("rb") as stream:
                    target.addfile(info, stream)
    archive.chmod(0o644)
    compressed = hashlib.sha256()
    decoded = hashlib.sha256()
    compressed_bytes = decoded_bytes = 0
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128 * (1 << 20))
    with archive.open("rb") as stream:
        while block := stream.read(1 << 16):
            need(not decoder.eof, "no additional stream after XZ EOF")
            compressed.update(block)
            compressed_bytes += len(block)
            raw = decoder.decompress(block)
            decoded.update(raw)
            decoded_bytes += len(raw)
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         "complete single XZ CRC64 and EOF")
    recovered = {}
    with tarfile.open(archive, "r:xz") as source:
        for member in source:
            path = PurePosixPath(member.name)
            need(str(path) == member.name and not path.is_absolute()
                 and ".." not in path.parts and "\\" not in member.name
                 and member.name not in recovered, "canonical unique archive member")
            if member.isdir():
                row = dict(kind="directory", mode=member.mode)
            else:
                need(member.isfile(), "ordinary archive file")
                digest = hashlib.sha256()
                size = 0
                with source.extractfile(member) as stream:
                    while block := stream.read(1 << 20):
                        digest.update(block)
                        size += len(block)
                need(size == member.size, "entire archive member")
                row = dict(kind="file", mode=member.mode, bytes=size, sha256=digest.hexdigest())
            recovered[member.name] = row
    need(recovered == before and census(root) == before,
         "every original and archived byte, mode and member remains equal")
    files = sum(row["kind"] == "file" for row in before.values())
    report = dict(schema="heptatorch.original7.ci.complete-originals-readback.v1",
        status="PASS_ALL_ORIGINAL_FILES_AND_COMPLETE_ARCHIVE",
        source_directory=str(root), entries=len(before), files=files,
        original_bytes=sum(row.get("bytes", 0) for row in before.values()),
        archive=dict(bytes=compressed_bytes, sha256=compressed.hexdigest(),
                     format="single XZ CRC64 with complete PAX tar"),
        tar=dict(bytes=decoded_bytes, sha256=decoded.hexdigest()),
        manifest=dict(bytes=(output / "manifest.json").stat().st_size,
                      sha256=sha((output / "manifest.json").read_bytes())),
        every_member_SHA_size_mode_and_population_replayed=True,
        complete_compressed_CRC64_EOF_checked=True, all_originals_unchanged=True,
        exclusions=[], physical_execution_identity_transferred=False)
    if (root / "report.json").is_file():
        actual = json.loads((root / "report.json").read_bytes())
        report["original_execution_status"] = actual.get("status")
        report["original7_qualified"] = actual.get("original7_qualified") is True
        report["full_original35_qualified"] = False
    save(output / "verification.json", report)
    print(json.dumps(report, sort_keys=True))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        preserve(args.root, args.output)
    except BaseException:
        if args.output.is_dir():
            save(args.output / "preservation-failure.json",
                 dict(status="FAIL_COMPLETE_ORIGINALS_PRESERVATION",
                      traceback=traceback.format_exc(), originals_deleted=False))
        raise


if __name__ == "__main__":
    main()
