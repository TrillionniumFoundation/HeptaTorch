#!/usr/bin/env python3
"""Verify the complete unchanged 1988 gate sources against explicit 2019 admission edits."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PATHS = {
    "tests/common2019_runtime_regressions_v1/build_admission.py",
    "tests/common2019_runtime_regressions_v1/admission.py",
    "tests/common2019_runtime_regressions_v1/decimal.py",
    "tests/common2019_runtime_regressions_v1/fill.py",
    "tests/common2019_adview_regression_v1/run.py",
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary whole source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "stable whole source")
    return raw

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def document(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)

def verify(root):
    root = root.resolve(strict=True)
    need(HERE == root / "tests/common2019_runtime_regressions_v1", "declared current repository")
    path = HERE / "migration.json"
    raw = read(path)
    migration = document(raw)
    need(migration["base_commit"] == "49412a8cbdf0e9f54e391ec48cb85e2c09f6bd2d"
         and migration["full_source_inverses"] is True
         and migration["numeric_or_owner_predicate_edits"] == 0
         and migration["prior_native_acceptance_inherited"] is False, "fixed complete original gate ancestry")
    entries = migration["files"]
    need(len(entries) == 5 and {entry["current_path"] for entry in entries} == PATHS, "all five current gate adapters")
    results = []
    for entry in entries:
        current_name, original_name = entry["current_path"], entry["original_path"]
        need(original_name == current_name.replace("common2019", "common1988"), "exact frozen parent path")
        original, current = read(root / original_name), read(root / current_name)
        need(identity(original) == entry["original_identity"]
             and identity(current) == entry["current_identity"], "complete original and current source identities")
        forward = original.decode("utf-8")
        for edit in entry["edits"]:
            before, after, count = edit["before"], edit["after"], edit["count"]
            need(isinstance(count, int) and count > 0 and before and after and before != after
                 and forward.count(before) == count and after not in forward, "exact complete forward edit")
            forward = forward.replace(before, after)
        need(forward.encode("utf-8") == current, "entire current source equals only the declared edits")
        inverse = current.decode("utf-8")
        for edit in reversed(entry["edits"]):
            need(inverse.count(edit["after"]) == edit["count"], "exact complete inverse edit")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse.encode("utf-8") == original, "entire original source reconstructed byte for byte")
        need(read(root / original_name) == original and read(root / current_name) == current,
             "all complete source bytes unchanged around inverse")
        results.append({k: entry[k] for k in ("original_path", "current_path", "original_identity", "current_identity")})
    need(read(path) == raw, "whole edit manifest unchanged")
    return dict(schema="heptatorch.common2019-regressions.full-source-inverse.v1",
        status="PASS_ALL_FIVE_COMPLETE_ORIGINAL_GATE_SOURCE_INVERSES", migration=identity(raw), files=results,
        numeric_or_owner_predicate_edits=0, prior_native_acceptance_inherited=False,
        native_executed=False, full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "isolated full-source verification")
    result = verify(args.repository)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], complete_source_inverses=5, native_executed=False), sort_keys=True))

if __name__ == "__main__":
    main()
