#!/usr/bin/env python3
"""Recompute the published206 inverses plus all three native-identity joins.

This is a source-only check. The previous actual resource-stage derivations
are entire fixed bytes; every original206 input is independently re-read.
Neither a native program, a reference engine nor an original resource case runs.
"""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

PREVIOUS_GIT_BLOB = "136515e9545555b59f24dd1503de28c4d76e8de8"
ORIGINAL_INVENTORY = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
CONSTRUCTOR = "tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("complete206 original process source check: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical ordinary input")
        before = path.stat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole unique input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, field) == getattr(after, field) for field in fields), "input stable while read")
        row = dict(bytes=len(raw), sha256=sha(raw), physical={field:getattr(after, field) for field in fields})
        need(expected is None or row["sha256"] == expected, "exact original whole input")
        need(str(path) not in self.records or self.records[str(path)] == row, "all bound inputs unchanged")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(Path(path), row["sha256"])


def load(path, name, inputs):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(inputs.bind(path), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--previous-derivations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B")
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    repo = args.repository.resolve(strict=True)
    out = args.output.absolute()
    need(not out.exists() and out.resolve() == out, "new independent source-control output")
    out.mkdir(parents=True)
    prior_raw = inputs.bind(args.previous_derivations.resolve(strict=True))
    need(hashlib.sha1(("blob " + str(len(prior_raw)) + "\0").encode() + prior_raw).hexdigest() == PREVIOUS_GIT_BLOB,
         "entire actually published previous206 derivation record")
    records = json.loads(gzip.decompress(prior_raw))
    inventory = json.loads(inputs.bind(repo / "tools/current_runtime/canonical972_admission/metadata/original-inputs.json",
                                      ORIGINAL_INVENTORY))
    pins = dict(inventory["original_files"])
    need(len(pins) == 205 and CONSTRUCTOR not in pins, "the entire original205 population")
    pins[CONSTRUCTOR] = CONSTRUCTOR_SHA
    original, derived = {}, {}
    for relative, expected in pins.items():
        raw = inputs.bind(repo / relative, expected)
        original[relative] = raw
        for stage in records["files"].get(relative, {}).get("stages", []):
            need(sha(raw) == stage["original_sha256"], "whole preceding source input")
            for row in stage["replacements"]:
                old, new = row["before"].encode(), row["after"].encode()
                need(row["count"] == 1 and raw.count(old) == 1, "one entire preceding forward edit")
                raw = raw.replace(old, new, 1)
            need(sha(raw) == stage["derived_sha256"], "whole preceding source output")
        derived[relative] = raw
    rewrite = load(repo / "tools/current_runtime/canonical972_admission/metadata/rewrite.py",
                   "identity_source_complete_original_inverse", inputs)
    helper_path = repo / "tools/current_runtime/successor_image16_v1/resource_process_sources.py"
    helper = load(helper_path, "identity_source_complete_case_join", inputs)
    for path in helper.source_paths():
        inputs.bind(path)
    proof = helper.apply(derived, records, rewrite)
    for relative, raw in derived.items():
        if relative.endswith(".py"):
            ast.parse(raw)
        restored = raw
        for stage in reversed(records["files"].get(relative, {}).get("stages", [])):
            need(sha(restored) == stage["derived_sha256"], "whole inverse stage starts at exact actual file")
            for row in reversed(stage["replacements"]):
                old, new = row["before"].encode(), row["after"].encode()
                need(row["count"] == 1 and restored.count(new) == 1, "one complete inverse edit")
                restored = restored.replace(new, old, 1)
            need(sha(restored) == stage["original_sha256"], "whole inverse stage restores exact original file")
        need(restored == original[relative], "every entire original observer byte and order restored")
        destination = out / "candidate" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    need(len(original) == len(derived) == 206 and len(records["files"]) == 51
         and sum(derived[name] == original[name] for name in original) == 155,
         "the full original206 population and all155 whole unchanged files")
    raw = encoded(records)
    (out / "complete206-derivations.json.gz").write_bytes(gzip.compress(raw, 9, mtime=0))
    inputs.recheck()
    report = dict(schema="heptatorch.original7.complete-process-source-check.v1",
        status="PASS_ALL206_INVERSES_AND_ALL_THREE_INDEPENDENT_PROCESS_SOURCE_JOINS",
        original_files=206, explicit_derivations=51, unchanged_files=155,
        original_group_count=35, original_case_count=16365,
        new_source_stage=proof, original_file_sha256={name:sha(raw) for name, raw in original.items()},
        derived_file_sha256={name:sha(raw) for name, raw in derived.items()},
        complete_derivation_bytes=len(raw), complete_derivation_sha256=sha(raw),
        all_inputs_unchanged=True, inputs=inputs.records,
        native_execution_performed=False, reference_execution_performed=False,
        original7_executed=False, family_observation_executed=False,
        full_original35_qualified=False, full_pytorch_rewrite_complete=False)
    (out / "report.json").write_bytes(encoded(report))
    print(json.dumps({name:report[name] for name in ("status", "original_files", "explicit_derivations", "unchanged_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
