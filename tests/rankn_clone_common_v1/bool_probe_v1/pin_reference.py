#!/usr/bin/env python3
"""Freeze all five complete reference/custody files, then run their strict reader."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    args = parser.parse_args()
    assert __debug__
    fixtures = module(HERE / "cases.py", "freeze_half_arithmetic_inputs")
    rows = fixtures.cases()
    files = {}
    for name in ("report.json", "observations.jsonl.gz", "copied-environment-manifest.json",
                 "private-installation-before.json", "private-installation-after.json"):
        data = (args.reference / name).read_bytes()
        files[name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    report = json.loads((args.reference / "report.json").read_text())
    assert report["status"] == "PASS_PINNED_TORCH_RANKN_CLONE_COMMON_BOOL_PROBE"
    assert report["cases"] == len(rows) and report["calls"] == len(rows)
    assert report["population_sha256"] == fixtures.digest(rows)
    manifest = dict(schema="heptatorch.rankn-clone-common-bool-probe.reference-manifest.v1",
        cases=len(rows), calls=len(rows), population_sha256=fixtures.digest(rows), files=files)
    path = HERE / "reference-manifest.json"
    with path.open("x") as stream:
        stream.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    reader = module(HERE / "native.py", "freeze_half_arithmetic_strict_reader")
    reader.reference_rows(args.reference.resolve())
    print(json.dumps(dict(status="PASS_COMPLETE_HALF_REFERENCE_PIN", **manifest), sort_keys=True))


if __name__ == "__main__":
    main()
