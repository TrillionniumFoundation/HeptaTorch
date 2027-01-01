#!/usr/bin/env python3
"""Stream every byte of the pinned fusion artifact without duplicate extraction."""
import hashlib
import json
import pathlib
import stat
import struct
import time
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
ARCHIVE = ROOT / "heptatorch-owner-fusion-53062821900-original.zip"
EXPECTED_BYTES = 94789383
EXPECTED_SHA256 = "6ad67ba2318cd03621ad60c2441729a3b5a33f72dc178d86908856481b85f117"
DEST = ROOT / "files"

def main():
    started = time.monotonic()
    h = hashlib.sha256()
    n = 0
    with ARCHIVE.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            n += len(chunk)
            h.update(chunk)
        assert stream.read(1) == b""
    assert (n, h.hexdigest()) == (EXPECTED_BYTES, EXPECTED_SHA256)
    with ARCHIVE.open("rb") as stream:
        stream.seek(max(0, n - 65557))
        tail = stream.read()
    offset = tail.rfind(b"PK\x05\x06")
    assert offset >= 0 and offset + 22 <= len(tail)
    comment_bytes = struct.unpack_from("<H", tail, offset + 20)[0]
    assert offset + 22 + comment_bytes == len(tail), "ZIP trailing bytes"
    census = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        members = archive.infolist()
        assert len(members) == 4932
        names = [entry.filename for entry in members]
        assert len(set(names)) == len(names)
        assert sum(entry.file_size for entry in members) == 325131509
        for entry in members:
            p = pathlib.PurePosixPath(entry.filename)
            assert not p.is_absolute() and ".." not in p.parts
            assert str(p) == entry.filename and not entry.is_dir()
            mode = entry.external_attr >> 16
            assert not stat.S_ISLNK(mode)
            assert not (entry.flag_bits & 1), "Encrypted member"
            sha256 = hashlib.sha256()
            git = hashlib.sha1(f"blob {entry.file_size}\0".encode("ascii"))
            size = 0
            with archive.open(entry, "r") as source:
                for chunk in iter(lambda: source.read(1048576), b""):
                    size += len(chunk)
                    assert size <= entry.file_size
                    sha256.update(chunk)
                    git.update(chunk)
                assert source.read(1) == b""
            assert size == entry.file_size
            census.append({"path": entry.filename, "bytes": size,
                           "sha256": sha256.hexdigest(), "git_blob_sha": git.hexdigest(),
                           "zip_crc32": f"{entry.CRC:08x}",
                           "compressed_bytes": entry.compress_size,
                           "whole_member_crc_sha_eof_verified": True})
    report = {"schema": "heptatorch.owner-fusion.full-artifact-readback.v1",
              "status": "PASS", "run_id": 53062821900, "attempt": 1,
              "head_sha": "b9a872a3533cccbbec79c74fc2f64aaba35e6681",
              "artifact_id": 18373106406,
              "archive": {"bytes": n, "sha256": h.hexdigest(),
                          "whole_read_eof": True, "zip_eocd_exact_eof": True},
              "members": len(census), "total_member_bytes": sum(x["bytes"] for x in census),
              "all_member_crc_sha_eof": True, "rows": census,
              "elapsed_wall_seconds": time.monotonic() - started,
              "execution_scope": "Read and hash complete archived evidence only; no model or native execution"}
    result = ROOT / "COMPLETE_ARTIFACT_READBACK.json"
    result.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    rb = result.read_bytes()
    print(json.dumps({"status": report["status"], "members": len(census),
                      "total_member_bytes": report["total_member_bytes"],
                      "elapsed_wall_seconds": report["elapsed_wall_seconds"],
                      "report": {"path": str(result), "bytes": len(rb),
                                 "sha256": hashlib.sha256(rb).hexdigest()}}))

if __name__ == "__main__":
    main()
