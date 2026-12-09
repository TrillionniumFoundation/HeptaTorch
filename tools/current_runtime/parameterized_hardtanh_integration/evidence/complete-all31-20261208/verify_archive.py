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
REQUIRED_SUITES = {'half-scalar', 'half-sign', 'half-transpose', 'reciprocal-seed-layouts', 'half-view-arithmetic', 'square', 'leaky-relu-f32', 'retain', 'half-exp', 'half-square', 'reciprocal-autograd', 'direct-half-view', 'seed_layouts', 'empty-f32-view', 'half-sqrt', 'half-view-abs', 'half-view-sqrt', 'qualify', 'half-rank2', 'half-sigmoid', 'square-seed-layouts', 'half-view-unary', 'half-rounding', 'mixed', 'half-log', 'half-tanh', 'clamp-activations-f32', 'parameterized-hardtanh-f32', 'reciprocal-strided', 'half-reciprocal', 'unary'}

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
    need(HEX.fullmatch(expected_sha256) is not None, "an explicit archive SHA-256 is required")
    actual = digest(archive)
    need(actual == expected_sha256, "compressed archive SHA-256 mismatch")
    captured = {}
    seen = set()
    verified_bytes = 0
    logical_end = 0
    with lzma.LZMAFile(archive, "rb") as decoded:
        with tarfile.open(fileobj=decoded, mode="r|") as tf:
            first = tf.next()
            need(first is not None and first.isfile() and first.name == "MANIFEST.json",
                 "first archive member must be MANIFEST.json")
            need(0 < first.size <= 32 << 20, "manifest size exceeds the permitted bound")
            with tf.extractfile(first) as stream:
                manifest_bytes = stream.read(first.size + 1)
            need(len(manifest_bytes) == first.size, "incomplete manifest member")
            logical_end = first.offset_data + (first.size + 511) // 512 * 512
            manifest = json.loads(manifest_bytes)
            need(manifest.get("schema") == "heptatorch.execution-evidence.archive.v1", "unknown archive schema")
            entries = manifest.get("entries")
            need(isinstance(entries, list) and len(entries) <= 1000000, "invalid member inventory")
            expected = {}
            for row in entries:
                name = canonical(row["path"])
                need(name != "MANIFEST.json" and name not in expected, "duplicate inventory path")
                need(isinstance(row["bytes"], int) and row["bytes"] >= 0, "invalid member size")
                need(isinstance(row["mode"], int) and 0 <= row["mode"] <= 0o777, "unsafe file mode")
                need(HEX.fullmatch(row["sha256"]) is not None, "invalid member SHA-256")
                expected[name] = row
            for member in tf:
                # TarFile iteration reuses the first member already returned by next().
                if member.name == "MANIFEST.json" and member.offset == first.offset:
                    continue
                name = canonical(member.name)
                need(member.isfile() and name in expected and name not in seen,
                     "unregistered, duplicate, or nonregular archive member")
                row = expected[name]
                need(member.size == row["bytes"] and stat.S_IMODE(member.mode) == row["mode"],
                     "archive member size or mode mismatch: " + name)
                h = hashlib.sha256()
                count = 0
                keep = name in {"BINDINGS.json", "WATCH_INPUTS.json", "raw/run.json",
                                "raw/first/native/build.json", "raw/second/native/build.json"}
                need(not keep or member.size <= 16 << 20, "semantic report exceeds bound")
                kept = [] if keep else None
                with tf.extractfile(member) as stream:
                    for block in iter(lambda: stream.read(1 << 20), b""):
                        h.update(block)
                        count += len(block)
                        if keep:
                            kept.append(block)
                need(count == row["bytes"] and h.hexdigest() == row["sha256"],
                     "archive member SHA-256 mismatch: " + name)
                if keep:
                    captured[name] = json.loads(b"".join(kept))
                verified_bytes += count
                seen.add(name)
                logical_end = max(logical_end, member.offset_data + (member.size + 511) // 512 * 512)
            need(seen == set(expected), "archive does not contain the entire declared inventory")
        # Drain the underlying XZ stream through EOF, including its integrity footer.
        for _ in iter(lambda: decoded.read(1 << 20), b""):
            pass
        decompressed_bytes = decoded.tell()
    need(strict_xz_footer(archive, logical_end) == decompressed_bytes, "complete single XZ byte count differs")
    raw_entries = [row for name, row in expected.items() if name.startswith("raw/")]
    need(len(raw_entries) == manifest["raw_file_count"], "raw file inventory count differs")
    need(sum(row["bytes"] for row in raw_entries) == manifest["raw_bytes"], "raw byte total differs")
    bindings = captured["BINDINGS.json"]
    watches = captured["WATCH_INPUTS.json"]
    intact_inputs = 0
    for row in watches["inputs"]:
        member = row.get("archive_member")
        if member is None:
            continue
        need(member in expected and expected[member]["sha256"] == row["observed_sha256"],
             "input snapshot does not match the archive inventory")
        if row["observed_sha256"] in row["expected_sha256s"] and len(row["expected_sha256s"]) == 1:
            intact_inputs += 1
    qualified = bindings["native_qualified"]
    if qualified:
        terminal = bindings["terminal_process_status"]
        need(terminal.get("state") == "succeeded" and terminal.get("exit_code") == 0
             and terminal.get("output_complete") is True and not terminal.get("timed_out"),
             "qualified archive requires a successful complete terminal process receipt")
        run = captured["raw/run.json"]
        need(run.get("status") == "SCOPED_PASS" and run.get("full_candidate_qualified") is True
             and run.get("inputs_unchanged") is True and run.get("all_suites_same_image") is True,
             "qualified archive lacks the complete original numerical qualification")
        need(run["functions"] == 927 and len(run["suites"]) == 31
             and {row["suite"] for row in run["suites"]} == REQUIRED_SUITES
             and all(row["status"] in {"PASS", "SCOPED_PASS"} for row in run["suites"]),
             "all 31 exact passing suites are required")
        need(not bindings["integrity_issues"] and intact_inputs == len(watches["inputs"]),
             "qualified archive contains missing, changed, or conflicting execution inputs")
        first, second = [captured["raw/" + label + "/native/build.json"] for label in ("first", "second")]
        need(first["units"] == second["units"] and len(first["units"]) == 17, "cold-build object inventory differs")
        for label, built in (("first", first), ("second", second)):
            need(built["source_sha256"] == run["source_sha256"]
                 and built["native_sha256"] == run["native_sha256"] and built["functions"] == 927,
                 "cold-build report identity differs from the qualified run")
            need(expected["raw/" + label + "/native/runtime.hepta"]["sha256"] == run["source_sha256"]
                 and expected["raw/" + label + "/native/heptatorch"]["sha256"] == run["native_sha256"],
                 "actual source or ELF bytes differ from the qualified run")
            for unit in built["units"]:
                need(expected["raw/" + label + "/native/" + unit["name"] + ".o"]["sha256"] == unit["object_sha256"],
                     "actual compiled object bytes differ from the qualified run")
        need(all(row["source_sha256"] == run["source_sha256"] and row["native_sha256"] == run["native_sha256"]
                 for row in run["suites"]), "one or more numerical suites used another image")
    return {"schema": "heptatorch.execution-evidence.offline-verification.v1",
            "verification_status": "PASS", "native_qualified": qualified,
            "native_report_status": bindings["native_report_status"],
            "archive_sha256": actual, "archive_bytes": archive.stat().st_size,
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "members_verified": len(seen) + 1, "payload_bytes_verified": verified_bytes,
            "decompressed_bytes_to_xz_eof": decompressed_bytes,
            "raw_file_count": manifest["raw_file_count"], "raw_bytes": manifest["raw_bytes"],
            "declared_execution_inputs": len(watches["inputs"]), "intact_input_snapshots": intact_inputs,
            "integrity_issues": bindings["integrity_issues"],
            "extraction_performed": False, "native_execution_performed": False,
            "single_xz_stream": True, "tar_footer_zero_only": True}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.archive, args.expected_sha256), indent=2, sort_keys=True))
