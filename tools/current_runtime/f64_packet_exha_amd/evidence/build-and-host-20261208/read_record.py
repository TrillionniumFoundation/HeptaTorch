#!/usr/bin/env python3
"""Verify the complete serialized native-build report, without executing its code.

This portable reader checks the one canonical base64 part, one complete XZ
stream with no trailing input, the original JSON byte count/SHA256, and JSON
syntax. It does not verify a native build or numerical execution. The complete
raw execution archive is a separate requirement.
"""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path
import stat
import sys

PART = "native-build.json.xz.part-000.b64"
PART_SHA256 = "d2fa5b3bbf90d1a9f904889d28b696d70c37a04b0aa08dc49c1ca763311c5918"
NATIVE_BUILD = dict(
    base64_bytes=46712, parts=[PART], raw_bytes=212386,
    raw_sha256="7634d69c2a68fc51df946560f5327c8d5fb75c7f61b48a444a124a7a407d57ea",
    xz_bytes=35032,
    xz_sha256="6814c8c50c9652bfe21f2665b298651a5668317a622b0022861f51534d61bf09")


def need(value, message):
    if not value:
        raise ValueError("serialized EXHA build record: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def read_regular(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "no input symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular unique input file")
    descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(stamp(os.fstat(stream.fileno())) == stamp(before), "same opened input entity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stamp(before) == stamp(after) == stamp(path.lstat()) and len(raw) == after.st_size,
         "complete stable input bytes")
    return raw, stamp(after)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("serialized EXHA build record: non-finite JSON constant " + value)


def json_data(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant)


def read_record(directory, expected_manifest_sha256=None):
    directory = Path(directory).absolute()
    need(directory.resolve(strict=True) == directory, "physical publication directory")
    manifest_path = directory / "manifest.json"
    part_path = directory / PART
    manifest_raw, manifest_version = read_regular(manifest_path)
    need(expected_manifest_sha256 is None or sha(manifest_raw) == expected_manifest_sha256,
         "externally bound complete publication manifest")
    manifest = json_data(manifest_raw)
    need(isinstance(manifest, dict) and manifest.get("schema") in (
        "heptatorch.f64-packet-exha-publication.v1",
        "heptatorch.f64-packet-exha-publication.v2"), "known publication manifest")
    need(manifest.get("native_build") == NATIVE_BUILD, "complete independently fixed record identity")
    files = manifest.get("files")
    need(isinstance(files, list) and all(isinstance(row, dict) for row in files),
         "complete publication file list")
    part_rows = [row for row in files if row.get("encoding") == "base64-xz-part"]
    need(part_rows == [dict(name=PART, bytes=NATIVE_BUILD["base64_bytes"],
         sha256=PART_SHA256, encoding="base64-xz-part", sequence=0)]
         and sum(row.get("name") == PART for row in files) == 1,
         "one exact part with no omitted, duplicate, reordered, or extra encoded input")
    encoded, part_version = read_regular(part_path)
    need(len(encoded) == NATIVE_BUILD["base64_bytes"] and sha(encoded) == PART_SHA256,
         "complete original canonical base64 bytes")
    compressed = base64.b64decode(encoded, validate=True)
    need(base64.b64encode(compressed) == encoded, "canonical base64 without extra input")
    need(len(compressed) == NATIVE_BUILD["xz_bytes"]
         and sha(compressed) == NATIVE_BUILD["xz_sha256"], "complete original XZ bytes")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128 << 20)
    raw = decoder.decompress(compressed, max_length=NATIVE_BUILD["raw_bytes"] + 1)
    need(decoder.eof and decoder.unused_data == b"",
         "one completed XZ stream with no trailing bytes or second stream")
    need(len(raw) == NATIVE_BUILD["raw_bytes"] and sha(raw) == NATIVE_BUILD["raw_sha256"],
         "every original JSON byte with exact original length and SHA256")
    report = json_data(raw)
    need(isinstance(report, dict)
         and report.get("schema") == "heptatorch.f64-packet-exha-current-build.v1"
         and report.get("status") == "PASS_NATIVE_BUILD_ONLY",
         "complete original native-build JSON record schema")
    need(report.get("linked_objects") == 22 and len(report.get("current_units", [])) == 17
         and report.get("compiled_adapter_functions") == 3
         and report.get("compiled_profile_functions") == 32
         and len(report.get("processes", [])) == 12
         and report.get("native_numeric_qualification") is False
         and report.get("full_pytorch_rewrite_complete") is False,
         "original recorded build inventory and bounded claim")
    need(read_regular(manifest_path) == (manifest_raw, manifest_version)
         and read_regular(part_path) == (encoded, part_version),
         "all serialized inputs unchanged throughout decoding")
    return dict(schema="heptatorch.f64-packet-exha-serialized-build-readback.v1",
        status="PASS_SERIALIZED_BUILD_RECORD_ONLY",
        publication_manifest_sha256=sha(manifest_raw), publication_manifest_bytes=len(manifest_raw),
        part=PART, part_bytes=len(encoded), part_sha256=sha(encoded),
        xz_bytes=len(compressed), xz_sha256=sha(compressed),
        raw_bytes=len(raw), raw_sha256=sha(raw),
        canonical_base64_verified=True, complete_xz_streams=1, trailing_xz_bytes=0,
        complete_original_json_parsed=True, original_report_untruncated=True,
        recorded_build_status=report["status"],
        recorded_linked_objects=report["linked_objects"],
        recorded_current_units=len(report["current_units"]),
        recorded_tool_processes=len(report["processes"]),
        recorded_native_sha256=report["native_sha256"],
        other_publication_reports_verified=False,
        physical_native_build_verified=False, raw_execution_archive_verified=False,
        historical_reader_executed=False, source_or_native_executed=False,
        compiler_executed=False, Torch_imported=False, numeric_qualification=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--expected-manifest-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = read_record(args.directory, args.expected_manifest_sha256)
    raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output is None:
        sys.stdout.buffer.write(raw)
    else:
        with args.output.open("xb") as stream:
            stream.write(raw)
        print(json.dumps(dict(status=result["status"], raw_bytes=result["raw_bytes"],
            raw_sha256=result["raw_sha256"], output=str(args.output),
            bytes=len(raw), sha256=sha(raw)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
