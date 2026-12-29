"""Restore the exact native HIA compiler and linker from the committed archive."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import sys
import tarfile

ARCHIVE = "artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz"
ARCHIVE_SHA = "1cc9148d69bab714fc0698a0c1f6bbf840072ff1950cecf79415c5e9043b7059"
TAR_SHA = "8a1f528622eee52bed4a9c948735cea91d209598c76a519d4094468b159b548e"
MEMBERS = {
    "parent2849/aggregate.hepta": (9302597, "80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07", 0o600),
    "toolchain/stack-module-compiler": (729088, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f", 0o500),
    "toolchain/stack-linker-session": (450560, "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68", 0o500),
    "manifest.json": (961, "32528157be00b87eefc2a963c4d9587e6a3d5ffed3d378c265fb44370e5a84a1", 0o644),
}

def require(value, message):
    if not value:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def physical(info):
    return tuple(getattr(info, field) for field in ("st_dev", "st_ino", "st_mode", "st_nlink",
        "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns"))

def clean(path):
    require(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path refused")

def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.repository / ARCHIVE
    clean(source)
    clean(args.output)
    require(not args.output.exists() and args.output.parent.is_dir(), "absent output with existing parent required")
    before = source.stat()
    require(stat.S_ISREG(before.st_mode) and before.st_size == 855820, "pinned regular archive required")
    compressed = source.read_bytes()
    require(physical(before) == physical(source.stat()) and digest(compressed) == ARCHIVE_SHA, "complete stable archive required")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(compressed, max_length=10496001)
    require(decoder.eof and not decoder.unused_data and len(raw) == 10496000 and digest(raw) == TAR_SHA,
            "single complete pinned archive stream required")
    tools = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        members = archive.getmembers()
        require(len(members) == 4 and {member.name for member in members} == set(MEMBERS), "exact four-member archive required")
        for member in members:
            size, expected, mode = MEMBERS[member.name]
            require(member.isfile() and not member.pax_headers and member.size == size and member.mode == mode,
                    "ordinary pinned archive member required")
            value = archive.extractfile(member).read()
            require(len(value) == size and digest(value) == expected, "complete member bytes required")
            if member.name.startswith("toolchain/"):
                tools[Path(member.name).name] = value
    require(physical(before) == physical(source.stat()) and source.read_bytes() == compressed, "archive changed during verification")
    args.output.mkdir(mode=0o700)
    records = {}
    for name, value in tools.items():
        path = args.output / name
        with path.open("xb") as stream:
            require(stream.write(value) == len(value), "short tool write")
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(0o500)
        require(path.read_bytes() == value and stat.S_IMODE(path.stat().st_mode) == 0o500, "tool readback failed")
        records[name] = {"path": str(path), "bytes": len(value), "sha256": digest(value)}
    report = {"schema": "heptatorch.rankn-f64-tools.r41.v1", "status": "PASS_EXACT_TOOLCHAIN_RECOVERY",
              "archive_sha256": ARCHIVE_SHA, "all_four_members_verified": True,
              "tools": records, "tools_rebuilt": False, "native_executed": False}
    with (args.output / "toolchain.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(report, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
