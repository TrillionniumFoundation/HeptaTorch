#!/usr/bin/env python3
"""Verify and optionally restore the complete original source-controls report.

This reader performs only base64/XZ decoding, byte hashing and JSON checks.
It executes no native image, compiler, Torch or source-control suite.
"""
import argparse
import base64
import hashlib
import json
import lzma
from pathlib import Path

REPORT_SHA256 = "cfcf9a5ce8afa54af39dbae48f43c0b4af85f67058d47a86371b1c00ae5c3b2d"
REPORT_BYTES = 145544
PAYLOAD = "source-controls-report.json.xz.b64"
SOURCE = "54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE = "955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_regular(path, maximum):
    path = Path(path).absolute()
    need(path.is_file() and not path.is_symlink()
         and path.resolve(strict=True) == path and path.stat().st_size <= maximum,
         "an ordinary bounded package file is required: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    attrs = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(attrs(before) == attrs(after), "package input changed during reading")
    return raw


def verify(directory, output=None):
    directory = Path(directory).resolve(strict=True)
    raw_manifest = read_regular(directory / "report-transport.json", 16384)
    manifest = json.loads(raw_manifest)
    need(manifest["schema"] == "heptatorch.complete-source-controls-report-transport.v1"
         and manifest["report"] == dict(name="source-controls-report.json",
                                       bytes=REPORT_BYTES, sha256=REPORT_SHA256)
         and manifest["encoding"] == "canonical-base64-of-one-complete-XZ-stream"
         and manifest["native_execution_performed"] is False,
         "the exact full original report and source-only transport contract")
    row = manifest["payload"]
    need(row["name"] == PAYLOAD and 0 < row["bytes"] <= 65536,
         "one fixed bounded report payload")
    encoded = read_regular(directory / PAYLOAD, 65536)
    need(len(encoded) == row["bytes"] and sha(encoded) == row["sha256"],
         "complete base64 payload identity")
    need(encoded.endswith(b"\n") and encoded.count(b"\n") == 1,
         "one canonical base64 line and its final newline")
    compressed = base64.b64decode(encoded[:-1], validate=True)
    need(base64.b64encode(compressed) + b"\n" == encoded
         and len(compressed) == manifest["xz"]["bytes"]
         and sha(compressed) == manifest["xz"]["sha256"],
         "canonical complete XZ transport bytes")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 * 1024 * 1024)
    raw = decoder.decompress(compressed, max_length=REPORT_BYTES + 1)
    need(decoder.eof and decoder.unused_data == b"" and len(raw) == REPORT_BYTES
         and sha(raw) == REPORT_SHA256,
         "one complete XZ stream, exact full report, and no extra/truncated bytes")
    report = json.loads(raw)
    proof = report["positive_source_admission"]
    need(report["status"] == "PASS_SOURCE_CONTROLS_ONLY"
         and report["source_refusal_controls"] == len(report["controls"]) == 23
         and all(item["status"] == "REJECTED" for item in report["controls"])
         and report["current35_numeric_cases_executed"] == 0
         and report["native_execution_performed"] is False
         and report["Torch_executed"] is False
         and report["numerical_qualification_transferred"] is False
         and report["all_inputs_unchanged"] is True
         and proof["actual_source_sha256"] == SOURCE
         and proof["actual_native_sha256"] == IMAGE
         and proof["selected_whole_bodies"] == 27
         and proof["actual_functions"] == 933 and proof["actual_units"] == 17,
         "the original source-controls result retains its exact bounded scope")
    if output is not None:
        output = Path(output).absolute()
        need(not output.exists() and output.parent.resolve(strict=True) == output.parent,
             "restoration must name a new file in an existing physical directory")
        with output.open("xb") as stream:
            stream.write(raw)
        need(read_regular(output, REPORT_BYTES) == raw, "every restored report byte")
    return dict(
        schema="heptatorch.complete-source-controls-report-readback.v1",
        status="PASS_COMPLETE_SOURCE_REPORT_READBACK_ONLY",
        report_sha256=REPORT_SHA256, report_bytes=len(raw),
        manifest_sha256=sha(raw_manifest), payload_sha256=sha(encoded),
        xz_sha256=sha(compressed), complete_single_XZ_EOF=True,
        restored_path=str(output) if output is not None else None,
        historical_source_controls_status=report["status"],
        historical_source_refusal_controls=23, historical_selected_whole_bodies=27,
        current35_numeric_cases_executed=0, native_execution_performed=False,
        Torch_executed=False, source_controls_reexecuted=False,
        original_v4_current35_failure_rescored=False,
        full_pytorch_rewrite_complete=False,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.directory, args.output), indent=2, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
