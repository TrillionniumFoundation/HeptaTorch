#!/usr/bin/env python3
"""Restore fixed historical fixture modes and verify every whole original resource source inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

MANIFEST_SHA = "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"
SOURCE_VERIFIER_SHA = "bcfd30c598e6e328b595c93047ffab6c989720a3fd9417c5027a0eaad9223724"

def need(ok, message):
    if not ok: raise ValueError(message)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete original source")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable complete original source")
    return raw

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated source inverse")
    repository = args.repository.resolve(strict=True)
    package = repository / "tests/common2019_originalresource7_v1"
    raw = read(package / "sources.json")
    need(hashlib.sha256(raw).hexdigest() == MANIFEST_SHA, "entire frozen original source manifest")
    manifest = json.loads(raw)
    prepared = []
    for relative, pin in manifest["files"].items():
        path = repository / relative
        need(path.resolve(strict=True).is_relative_to(repository), "fixed original source remains inside checkout")
        data = read(path)
        need(len(data) == pin["bytes"] and hashlib.sha256(data).hexdigest() == pin["sha256"],
             "whole original fixture byte identity: " + relative)
        prepared.append(dict(path=relative, bytes=len(data), sha256=pin["sha256"],
                             mode_before=stat.S_IMODE(path.stat().st_mode), mode_after=pin["mode"]))
    need(len(prepared) == 194, "all194 fixed original files")
    for row in prepared:
        (repository / row["path"]).chmod(row["mode_after"])
    verifier_path = package / "source.py"
    verifier_raw = read(verifier_path)
    need(hashlib.sha256(verifier_raw).hexdigest() == SOURCE_VERIFIER_SHA, "exact complete source inverse reader")
    module = types.ModuleType("resource7_ci_source_preparation")
    module.__file__ = str(verifier_path)
    exec(compile(verifier_raw, str(verifier_path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    inputs = module.Inputs()
    proof = module.verify(inputs, repository)
    checked = inputs.recheck()
    result = dict(schema="heptatorch.common2019.originalresource7.ci-source-preparation.v1",
                  status="PASS_COMPLETE_ORIGINAL_RESOURCE7_SOURCE_INVERSES_ONLY",
                  fixture_modes_restored_before_cold_build=True, complete_original_files=194,
                  source_proof=proof, original_mode_fixtures=prepared, checked_inputs=checked,
                  native_executed=False, Torch_executed=False, runtime_qualification_transferred=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], complete_original_files=194, native_executed=False), sort_keys=True))

if __name__ == "__main__":
    main()
