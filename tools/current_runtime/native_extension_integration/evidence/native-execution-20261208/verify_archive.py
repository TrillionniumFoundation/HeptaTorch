#!/usr/bin/env python3
"""Read and verify a complete evidence archive without extracting or executing it."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile

HEX = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_SUITES = {'half-scalar', 'half-sign', 'half-transpose', 'reciprocal-seed-layouts', 'half-view-arithmetic', 'square', 'leaky-relu-f32', 'retain', 'half-exp', 'half-square', 'reciprocal-autograd', 'direct-half-view', 'seed_layouts', 'empty-f32-view', 'half-sqrt', 'half-view-abs', 'half-view-sqrt', 'qualify', 'half-rank2', 'half-sigmoid', 'square-seed-layouts', 'half-view-unary', 'half-rounding', 'mixed', 'half-log', 'half-tanh', 'reciprocal-strided', 'half-reciprocal', 'unary'}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def canonical(name):
    need(isinstance(name, str) and name and "\\" not in name, "invalid member path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and all(x not in ("", ".", "..") for x in p.parts),
         "noncanonical member path")
    return name


def strict_xz_footer(archive, logical_end):
    """Reject additional XZ streams, truncation, or nonzero tar trailing data."""
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    total = 0
    with archive.open("rb") as source:
        while not decoder.eof:
            data = source.read(65536) if decoder.needs_input else b""
            need(data or not decoder.needs_input, "truncated XZ stream")
            block = decoder.decompress(data, max_length=1 << 20)
            if total + len(block) > logical_end:
                need(not any(block[max(0, logical_end - total):]), "nonzero data after tar payload")
            total += len(block)
        need(not decoder.unused_data and not source.read(1), "extra compressed stream or trailing bytes")
    need(total >= logical_end + 1024 and total % 512 == 0, "missing or incomplete tar end marker")
    return total

def verify(archive, expected_sha256):
    need(HEX.fullmatch(expected_sha256) is not None, "an explicit trusted archive SHA-256 is required")
    actual = digest(archive)
    need(actual == expected_sha256, "compressed archive SHA-256 mismatch")
    observed, captured = {}, {}
    logical_end = 0
    keep_names = {
        "output-manifest.json", "provenance-manifest.json", "raw/run.json",
        "raw/first/native/build.json", "raw/second/native/build.json", "provenance/process-status.json",
    }
    with lzma.LZMAFile(archive, "rb") as decoded:
        with tarfile.open(fileobj=decoded, mode="r|") as tf:
            for member in tf:
                name = canonical(member.name)
                need(member.isfile() and name not in observed, "nonregular or duplicate archive member")
                need(0 <= member.mode <= 0o777, "unsafe file mode")
                need(len(observed) < 1000000, "archive member inventory exceeds bound")
                keep = name in keep_names
                need(not keep or member.size <= 32 << 20, "semantic report exceeds bound")
                data, h, count = ([] if keep else None), hashlib.sha256(), 0
                with tf.extractfile(member) as stream:
                    for block in iter(lambda: stream.read(1 << 20), b""):
                        h.update(block)
                        count += len(block)
                        if keep:
                            data.append(block)
                need(count == member.size, "truncated member")
                observed[name] = {"bytes": count, "mode": member.mode, "sha256": h.hexdigest()}
                if keep:
                    captured[name] = json.loads(b"".join(data))
                logical_end = max(logical_end, member.offset_data + (member.size + 511) // 512 * 512)
        for _ in iter(lambda: decoded.read(1 << 20), b""):
            pass
    decompressed = strict_xz_footer(archive, logical_end)
    raw_manifest = captured["output-manifest.json"]
    provenance_manifest = captured["provenance-manifest.json"]
    need(raw_manifest.get("schema") == "heptatorch.native909.complete-output-manifest.v1", "unknown raw schema")
    need(provenance_manifest.get("schema") == "heptatorch.native909.provenance-manifest.v1",
         "unknown provenance schema")
    need(raw_manifest.get("symlinks_accepted") is False, "raw inventory may not admit symlinks")
    expected = {}
    for prefix, manifest in (("raw/", raw_manifest), ("provenance/", provenance_manifest)):
        entries = manifest["entries"]
        need(isinstance(entries, list) and len(entries) <= 1000000, "invalid inventory")
        for row in entries:
            name = prefix + canonical(row["path"])
            need(name not in expected, "duplicate inventory path")
            need(type(row["bytes"]) is int and row["bytes"] >= 0, "invalid inventory size")
            need(type(row["mode"]) is int and 0 <= row["mode"] <= 0o777, "invalid inventory mode")
            need(isinstance(row["sha256"], str) and HEX.fullmatch(row["sha256"]) is not None,
                 "invalid inventory SHA-256")
            expected[name] = {key: row[key] for key in ("bytes", "mode", "sha256")}
    manifest_names = {"output-manifest.json", "provenance-manifest.json"}
    need(set(observed) == set(expected) | manifest_names, "missing or unregistered archive member")
    need(all(observed[name] == row for name, row in expected.items()), "member SHA, size, or mode differs")
    raw_rows = raw_manifest["entries"]
    need(len(raw_rows) == raw_manifest["file_count"], "raw inventory count differs")
    need(sum(row["bytes"] for row in raw_rows) == raw_manifest["bytes"], "raw byte total differs")
    terminal = captured["provenance/process-status.json"]
    need(terminal.get("state") == "succeeded" and terminal.get("exit_code") == 0
         and terminal.get("output_complete") is True and not terminal.get("timed_out"),
         "successful complete native terminal receipt is required")
    run = captured["raw/run.json"]
    need(run.get("status") == "SCOPED_PASS" and run.get("full_candidate_qualified") is True
         and run.get("inputs_unchanged") is True and run.get("all_suites_same_image") is True,
         "complete original numerical qualification is required")
    need(run["functions"] == 909 and len(run["suites"]) == 29
         and {row["suite"] for row in run["suites"]} == REQUIRED_SUITES
         and all(row["status"] in {"PASS", "SCOPED_PASS"} for row in run["suites"]),
         "all 29 exact passing suites are required")
    first, second = [captured["raw/" + label + "/native/build.json"] for label in ("first", "second")]
    need(first["units"] == second["units"] and len(first["units"]) == 17,
         "cold-build object inventories differ")
    for label, built in (("first", first), ("second", second)):
        need(built["source_sha256"] == run["source_sha256"] and built["native_sha256"] == run["native_sha256"]
             and built["functions"] == 909, "cold-build report identity differs")
        need(expected["raw/" + label + "/native/runtime.hepta"]["sha256"] == run["source_sha256"]
             and expected["raw/" + label + "/native/heptatorch"]["sha256"] == run["native_sha256"],
             "actual source or ELF bytes differ")
        for unit in built["units"]:
            need(expected["raw/" + label + "/native/" + unit["name"] + ".o"]["sha256"] == unit["object_sha256"],
                 "actual object bytes differ")
    need(all(row["source_sha256"] == run["source_sha256"] and row["native_sha256"] == run["native_sha256"]
             for row in run["suites"]), "one or more suites used another image")
    json_hashes = {row["sha256"] for name, row in expected.items() if name.startswith("raw/") and name.endswith(".json")}
    need(all(row["report_sha256"] in json_hashes for row in run["suites"]),
         "suite report bytes absent from archive")
    return {
        "schema": "heptatorch.native909.public-offline-verification.v1", "status": "PASS",
        "archive_sha256": actual, "archive_bytes": archive.stat().st_size,
        "output_manifest_sha256": observed["output-manifest.json"]["sha256"],
        "provenance_manifest_sha256": observed["provenance-manifest.json"]["sha256"],
        "members_verified": len(observed), "member_bytes_verified": sum(row["bytes"] for row in observed.values()),
        "raw_file_count": len(raw_rows), "raw_bytes": raw_manifest["bytes"],
        "single_xz_stream": True, "decompressed_bytes_to_xz_eof": decompressed,
        "tar_footer_zero_only": True, "symlinks_or_hardlinks_accepted": False,
        "functions": 909, "same_image_suites": 29, "two_cold_builds": 2, "native_objects": 17,
        "source_sha256": run["source_sha256"], "native_sha256": run["native_sha256"],
        "run_sha256": observed["raw/run.json"]["sha256"],
        "inherited27_sha256": observed["raw/inherited27.json"]["sha256"],
        "inherited19_sha256": observed["raw/inherited19.json"]["sha256"],
        "native_execution_performed": False, "extraction_performed": False,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.archive, args.expected_sha256), indent=2, sort_keys=True))
