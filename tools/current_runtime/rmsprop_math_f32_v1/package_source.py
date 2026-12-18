#!/usr/bin/env python3
"""Freeze the complete reviewable source/math evidence bundle; no Git ref writes."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = "tools/current_runtime/rmsprop_math_f32_v1/"
REPORT = "reports/rmsprop_math_f32_v1/"
SOURCE = (
    "README.md", "interface.json", "upstream-pins.json", "emit.py", "helpers.hepta",
    "compose.py", "basis-checker.py", "source_model.py", "make_cases.py", "cases.json",
    "check_math.py", "reference.py", "run_reference.py", "reference-source-manifest.json",
    "package_source.py",
)
EVIDENCE = (
    "source-v1/source-admission.json", "source-v1/math-closure.hepta",
    "finite-invariants-v1/math-report.json", "reference-comparison-v1/math-report.json",
    "reference-observation-v1/reference.json", "reference-observation-v1/reference-custody.json",
    "attempts/initial-source-check.json", "attempts/initial-helpers.hepta",
)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    references = [s["local"] for s in json.loads((HERE / "upstream-pins.json").read_text())["sources"]]
    paths = {CODE + p: p for p in (*SOURCE, *references)}
    paths.update({REPORT + p: p for p in EVIDENCE})
    entries = {}
    for destination, relative in sorted(paths.items()):
        raw = (HERE / relative).read_bytes()
        target = a.output / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(0o644)
        assert target.read_bytes() == raw
        entries[destination] = {"mode": "100644", **identity(raw)}
    manifest = {
        "schema": "heptatorch.rmsprop-math.reviewable-source-bundle.v1",
        "status": "SOURCE_AND_FINITE_SOURCE_MODEL_EVIDENCE",
        "entries": entries,
        "entry_count_excluding_manifest": len(entries),
        "bytes_excluding_manifest": sum(x["bytes"] for x in entries.values()),
        "manifest_self_pin": "external receipt; manifest excludes only itself",
        "not_in_git_bundle": {
            "unchanged_3471_source": {"bytes": 11316532, "sha256": "5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f"},
            "composed_3487_source_reproducible_by_compose": {"bytes": 11334645, "sha256": "46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe"},
            "equal_reference_custody_before_and_after": {
                "bytes": 12636109, "sha256": "0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92",
                "retained_directory": "/tmp/HeptaTorch-rmsprop-math-reference-H-v1/observed",
                "host": "desktop",
            },
        },
        "HIA_native_compiled": False,
        "HIA_native_executed": False,
        "public_optimizer_API_integrated": False,
        "whole_3487_runtime_qualified": False,
        "full_PyTorch_rewrite_complete": False,
    }
    path = a.output / CODE / "source-bundle-manifest.json"
    raw = (json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    print(json.dumps({"entries_including_manifest": len(entries) + 1,
                      "bytes_including_manifest": manifest["bytes_excluding_manifest"] + len(raw),
                      "manifest": identity(raw)}, sort_keys=True))


if __name__ == "__main__":
    main()
