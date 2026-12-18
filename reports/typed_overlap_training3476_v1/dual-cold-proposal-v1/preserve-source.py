#!/usr/bin/env python3
"""Preserve this complete source-only proposal, including deliberate link-negative fixtures."""
from pathlib import Path
import hashlib
import json
import lzma
import stat
import tarfile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / (ROOT.name + ".tar.xz")


def census(include_manifest):
    rows = []
    for path in sorted(ROOT.rglob("*")):
        s = path.lstat()
        relative = str(path.relative_to(ROOT))
        if stat.S_ISDIR(s.st_mode) or (relative == "manifest.json" and not include_manifest):
            continue
        row = {"path": relative, "mode": stat.S_IMODE(s.st_mode), "device": s.st_dev,
               "inode": s.st_ino, "nlink": s.st_nlink, "mtime_ns": s.st_mtime_ns, "ctime_ns": s.st_ctime_ns}
        if stat.S_ISLNK(s.st_mode):
            row.update(kind="symlink", target=str(path.readlink()))
            assert not path.readlink().is_absolute() and path.resolve().is_relative_to(ROOT)
        else:
            assert stat.S_ISREG(s.st_mode)
            raw = path.read_bytes()
            row.update(kind="regular", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                       git_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
        rows.append(row)
    return rows


assert not OUTPUT.exists()
(ROOT / "manifest.json").write_text(json.dumps({
    "schema": "heptatorch.complete-source-proposal-manifest.v2", "files": census(False),
    "test_symlinks_and_hardlinks_preserved": True}, indent=2) + "\n")
before = census(True)
with tarfile.open(OUTPUT, "x:xz", format=tarfile.PAX_FORMAT, dereference=False, preset=9) as archive:
    for row in before:
        archive.add(ROOT / row["path"], arcname=row["path"], recursive=False)
assert census(True) == before
packed = OUTPUT.read_bytes()
decompressor = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
tar_bytes = decompressor.decompress(packed)
assert decompressor.eof and not decompressor.unused_data
with tarfile.open(OUTPUT, "r:xz") as archive:
    members = archive.getmembers()
    assert len(members) == len(before)
    by_name = {member.name: member for member in members}
    assert len(by_name) == len(before)
    for row in before:
        member = by_name[row["path"]]
        assert member.mode == row["mode"]
        if row["kind"] == "symlink":
            assert member.issym() and member.linkname == row["target"]
        else:
            assert member.isfile() or member.islnk()
            stream = archive.extractfile(member)
            raw = stream.read()
            assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]
            assert stream.read() == b""
assert census(True) == before
result = {"status": "PASS_COMPLETE_SOURCE_PROPOSAL_TAR_XZ_MEMBERS_AND_MODES",
          "archive": {"path": str(OUTPUT), "bytes": len(packed), "sha256": hashlib.sha256(packed).hexdigest(),
                      "git_sha1": hashlib.sha1(b"blob " + str(len(packed)).encode() + b"\0" + packed).hexdigest()},
          "tar_bytes": len(tar_bytes), "tar_sha256": hashlib.sha256(tar_bytes).hexdigest(),
          "members": len(before), "regular": sum(row["kind"] == "regular" for row in before),
          "test_symlinks": sum(row["kind"] == "symlink" for row in before),
          "all_regular_members_whole_read": True, "input_before_after_physical_equal": True,
          "xz_EOF": True, "xz_trailing_bytes": 0, "HIA_or_Torch_executed": False}
(ROOT.parent / (ROOT.name + "-archive-readback.json")).write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result))
