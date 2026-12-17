#!/usr/bin/env python3
"""Recompute every original206 inverse and the complete resource entry joins.

This source-only gate does not execute native, Torch, original7 or original35.
The independently required family observation remains pending.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("complete resource source-entry check: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, name) == getattr(after, name) for name in fields),
             "input unchanged during whole read")
        row = dict(bytes=len(raw), sha256=sha(raw), physical={name:getattr(after, name) for name in fields})
        need(expected is None or row["sha256"] == expected, "fixed complete input: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row, "bound physical input unchanged")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, row["sha256"])


def load(path, bind, name, expected):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(bind(path, expected), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stage-one", required=True, type=Path)
    parser.add_argument("--preceding", required=True, type=Path)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "CPython3.12 -I -S -B with original assertions enabled")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "new independent source evidence output")
    out.mkdir(parents=True)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    stage = args.stage_one.resolve(strict=True)
    preceding = args.preceding.resolve(strict=True)
    repo = args.repository.resolve(strict=True)
    metadata = json.loads(inputs.bind(stage / "preparation.json",
        "18501301acf44bfd6a8f41c272ee42c87aa93c005ecf2f4e91e6bc4158934c19"))
    need(metadata["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_ONLY"
         and metadata["original_files"] == metadata["derived_files"] == 206
         and metadata["original_groups"] == 35 and metadata["original_cases"] == 16365,
         "all original206, 35 groups and 16365 cases remain the source subject")
    previous = json.loads(inputs.bind(preceding / "report.json",
        "448aad9d6ab9d5ed7103506fe515a2f0384fd09ab8b1dd51284fc5346f053ccf"))
    need(previous["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_AND_ACTUAL_FE_PARAMETER_DOMAINS",
         "explicit preceding source-only report")
    records = json.loads(gzip.decompress(inputs.bind(preceding / "complete206-derivations.json.gz",
        "edc6ab9239607fbaabb25b2930f0aa75bd8b464009f068c785b5fa3c7c10063a")))
    originals = {name:inputs.bind(stage / "original" / name, expected)
                 for name, expected in metadata["original_file_sha256"].items()}
    derived = {name:inputs.bind(preceding / "candidate" / name,
        records["files"][name]["derived_sha256"] if name in records["files"] else sha(raw))
        for name, raw in originals.items()}
    rewrite = load(stage / "metadata/rewrite.py", inputs.bind, "resource_entry_original_rewrite",
        "3bbaca9f6d9d1205f402ba7d31a87fcdd68405e5afcb5738df6c76fd46530b92")
    preparer = load(stage / "metadata/prepare.py", inputs.bind, "resource_entry_original_preparer",
        "f3acc0f97249f49a77ece1eb442db0d69be508ee3376b13bfe84ef96ec991a11")
    preparer.verify_derivations(originals, derived, records)
    helper = load(repo / "tools/current_runtime/successor_image16_v1/resource_source_entries.py",
        inputs.bind, "actual_resource_entry_deriver",
        "0bdab9b432c77ec550d17314f629368afcc76528fe970b762bed7c9329db0e7e")
    resource_join = helper.apply(derived, records, rewrite)
    preparer.verify_derivations(originals, derived, records)
    untouched = set(originals) - set(records["files"])
    need(len(originals) == len(derived) == 206 and len(records["files"]) == 51
         and len(untouched) == 155 and all(derived[name] == originals[name] for name in untouched),
         "every whole original206 byte inverse and all155 whole unchanged files")
    old_command = inputs.bind(repo / "tools/current_runtime/canonical933_admission/command_routes.py",
        "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9")
    new_command, command_proof = helper.command_routes(old_command, rewrite)
    need(command_proof["whole_file_inverse_exact"], "entire command reader inverse")
    for name, raw in derived.items():
        write(out / "candidate" / name, raw)
    write(out / "candidate/tools/current_runtime/successor_admission/command_routes.py", new_command)
    proof_raw = encoded(records)
    write(out / "complete206-derivations.json.gz", gzip.compress(proof_raw, 9, mtime=0))
    inputs.recheck()
    report = dict(schema="heptatorch.actual2831.complete-resource-source-entry-check.v1",
        status="PASS_COMPLETE206_INVERSES_AND_FULL_RESOURCE_SOURCE_ENTRY_DERIVATIONS_ONLY",
        original_files=206, actual_files=206, explicit_derivations=51, unchanged_files=155,
        original_groups=35, original_cases=16365,
        command_entry_derivation=command_proof, resource_join_derivation=resource_join,
        complete206_proof=dict(path="complete206-derivations.json.gz", bytes=len(proof_raw), sha256=sha(proof_raw)),
        all_inputs_unchanged=True, inputs=inputs.records,
        all33_source_gates_executed=False, original7_executed=False, native_executed=False,
        Torch_executed=False, family_trace_pending=True, full_original35_qualified=False)
    write(out / "report.json", encoded(report))
    print(json.dumps({name:report[name] for name in ("status", "original_files", "explicit_derivations",
                                                  "unchanged_files", "family_trace_pending")}, sort_keys=True))


if __name__ == "__main__":
    main()
