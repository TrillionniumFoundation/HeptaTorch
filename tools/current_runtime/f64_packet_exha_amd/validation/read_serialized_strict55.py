#!/usr/bin/env python3
"""Restore complete strict55 records; this decoder does not replay numerical cases."""
import argparse
import base64
import hashlib
import json
import lzma
from pathlib import Path

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    def bad(value):
        raise ValueError("non-finite JSON value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=bad)

def restore(directory, output, expected_manifest):
    manifest_path = directory / "serialized-reports.json"
    manifest_raw = manifest_path.read_bytes()
    need(sha(manifest_raw) == expected_manifest, "complete external manifest SHA-256")
    manifest = parse(manifest_raw)
    need(manifest["schema"] == "heptatorch.f64-strict55.serialized-records.v1",
         "exact serialized report schema")
    rows = manifest["records"]
    need([r["name"] for r in rows] == [
        "worker-report.json", "physical-readback.json", "observed-rne-deviations.jsonl"],
        "all three original report roles in their declared order")
    output.mkdir(parents=True, exist_ok=False)
    saved, bindings = {}, []
    used = set()
    for row in rows:
        need(type(row["bytes"]) is int and 0 < row["bytes"] <= 64 << 20,
             "bounded original record length")
        pieces = []
        for part in row["parts"]:
            name = part["name"]
            need(isinstance(name, str) and Path(name).name == name and name not in used,
                 "unique direct encoded part name")
            used.add(name)
            path = directory / name
            need(path.is_file() and not path.is_symlink(), "regular encoded part")
            raw = path.read_bytes()
            need(len(raw) == part["bytes"] <= 60000 and sha(raw) == part["sha256"],
                 "every exact complete encoded part")
            pieces.append(raw)
        encoded = b"".join(pieces)
        need(len(encoded) == row["encoded_bytes"] and sha(encoded) == row["encoded_sha256"],
             "complete ordered base64 content")
        compressed = base64.b64decode(encoded, validate=True)
        need(len(compressed) == row["xz_bytes"] and sha(compressed) == row["xz_sha256"],
             "complete exact XZ bytes")
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 << 20)
        raw = decoder.decompress(compressed, max_length=row["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and len(raw) == row["bytes"]
             and sha(raw) == row["sha256"], "one complete XZ stream and every original record byte")
        target = output / row["name"]
        with target.open("xb") as stream:
            stream.write(raw)
        need(target.read_bytes() == raw, "restored output byte equality")
        saved[row["name"]] = raw
        bindings.append(dict(name=row["name"], bytes=len(raw), sha256=sha(raw)))
    worker = parse(saved["worker-report.json"])
    replay = parse(saved["physical-readback.json"])
    need(worker["schema"] == "heptatorch.f64-packet-exha-strict55.v1"
         and replay["schema"] == "heptatorch.f64-packet-exha-strict55-physical-readback.v1",
         "the actual original worker and independent readback record schemas")
    need(worker["status"] == replay["status"] == "PASS"
         and worker["cases"] == replay["cases"] == 55
         and worker["failed_cases"] == replay["failed_cases"] == 0
         and replay["report_sha256"] == sha(saved["worker-report.json"]),
         "recorded 55-case result and its exact worker/readback binding")
    need(worker["native_sha256"] == replay["native_sha256"]
         and worker["rne_observations"] == replay["rne_observations"],
         "same native image and unchanged separate RNE classification")
    rne = worker["rne_observations"]
    need(sha(saved["observed-rne-deviations.jsonl"]) == rne["deviation_sha256"]
         and len(saved["observed-rne-deviations.jsonl"]) == rne["deviation_bytes"]
         and len(saved["observed-rne-deviations.jsonl"].splitlines()) == rne["non_rne_values"],
         "entire original separate RNE deviation record")
    need(manifest_path.read_bytes() == manifest_raw, "manifest unchanged after decoding")
    return dict(schema="heptatorch.f64-strict55.serialized-record-readback.v1",
        status="PASS_SERIALIZED_REPORTS_ONLY", records=bindings,
        manifest_sha256=expected_manifest, complete_single_xz_per_record=True,
        recorded_original_cases=55, recorded_native_processes=replay["native_processes"],
        recorded_reference_batches=replay["reference_batches"],
        mathematical_RNE_status=rne["observed_positive_sqrt_rne_status"],
        original_RNE_failures_reclassified=False,
        numerical_comparisons_replayed_by_this_decoder=False,
        native_or_Torch_or_compiler_executed=False, full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--output-directory", required=True, type=Path)
    parser.add_argument("--expected-manifest-sha256", required=True)
    args = parser.parse_args()
    result = restore(args.directory.resolve(strict=True), args.output_directory.absolute(),
                     args.expected_manifest_sha256)
    raw = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    with (args.output_directory / "serialized-readback.json").open("xb") as stream:
        stream.write(raw)
    print(raw.decode(), end="")

if __name__ == "__main__":
    main()
