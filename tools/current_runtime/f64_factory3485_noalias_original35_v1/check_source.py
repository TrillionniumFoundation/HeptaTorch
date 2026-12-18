#!/usr/bin/env python3
"""Read the complete fixed3485 source and recover canonical800 without execution."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INVERSE_SHA = "46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9"
BASIS_SHA = "4507620242c5616ad71611d11aea724ffc55337e0a8bf47c90eef097223c8de6"
MANIFEST_SHA = "82fba302ebeb52468ac60d956f1c83e5492454b00be08f2a7542b6e8d9404589"
EDITS_SHA = "e36ec8781811f25bfba7c4d81f717063fcbf45050b0ff4b825685e3e575ec75e"
SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"

def need(ok, message):
    if not ok:
        raise ValueError("complete3485 source inverse: " + message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
def identity(path):
    info = path.lstat()
    return {key: getattr(info, key) for key in
        ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}
class Inputs:
    def __init__(self):
        self.records = {}
    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input")
        before = identity(path)
        need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "regular single-link input")
        raw = path.read_bytes()
        need(before == identity(path) and len(raw) == before["st_size"], "complete stable source read")
        digest = sha(raw)
        need(expected is None or digest == expected, "entire expected source SHA256: " + str(path))
        row = dict(bytes=len(raw), sha256=digest, mode=stat.S_IMODE(before["st_mode"]), physical=before)
        need(str(path) not in self.records or self.records[str(path)] == row, "previously bound physical input")
        self.records[str(path)] = row
        return raw
    def recheck(self):
        for spelling, row in tuple(self.records.items()):
            self.bind(Path(spelling), row["sha256"])
            need(self.records[spelling] == row, "all source inputs remain unchanged")

def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def checked_callback(inputs):
    current = inputs.bind(HERE / "source_inverse.py", INVERSE_SHA)
    basis = inputs.bind(HERE / "basis-source_inverse.py", BASIS_SHA)
    edits = json.loads(inputs.bind(HERE / "source-inverse-edits.json", EDITS_SHA))
    need(edits["schema"] == "heptatorch.f64-factory3485.source-inverse-derivation.v1"
         and len(edits["edits"]) == 11, "all eleven declared callback source edits")
    restored = current
    for row in reversed(edits["edits"]):
        start, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(type(start) is int and start >= 0 and restored[start:start+len(after)] == after,
             "whole replacement extent at its actual byte offset")
        restored = restored[:start] + before + restored[start+len(after):]
    need(restored == basis, "all original callback bytes recovered")
    def definitions(raw):
        text = raw.decode()
        return {node.name:ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = definitions(basis), definitions(current)
    need(old.keys() == new.keys() and [n for n in old if old[n] != new[n]] == ["verify"],
         "same declarations and unchanged original helpers")
    manifest = json.loads(inputs.bind(HERE / "basis-inputs.json", MANIFEST_SHA))
    need(manifest["schema"] == "heptatorch.f64-factory3485.source-inverse-fixed-inputs.v1"
         and manifest["source_ref"] == "0eed51343a919fdf15775ef25a3b4135dfda0519"
         and set(manifest["files"]) == {
             "tests/common2019_sum_f32_v1/source_binding.py",
             "tests/common2019_sum_f32_v1/source-delta.json",
             "tools/current_runtime/source/runtime.hepta"}, "all three complete fixed original sources")
    for relative, expected in manifest["files"].items():
        path = ROOT / relative
        raw = inputs.bind(path, expected["sha256"])
        need(len(raw) == expected["bytes"] and inputs.records[str(path)]["mode"] == expected["mode"]
             and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == expected["git_sha1"],
             "complete original Git blob, byte count and source mode")
    return module(HERE / "source_inverse.py", current, "full3485_canonical800_callback"), edits

def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated Python -I -S -B")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_symlink(),
         "fresh canonical output without a symbolic parent")
    need(not output.is_relative_to(HERE), "output outside immutable callback package")
    output.mkdir(parents=True)
    inputs = Inputs()
    report = dict(schema="heptatorch.f64-factory3485.canonical800-source-admission.v1", status="RUNNING",
        native_executed=False, Torch_executed=False, compiler_executed=False,
        actual_two_cold_admitted=False, original33_source_gates_passed=False,
        original35_numerically_qualified=False, f64_view_numerically_qualified=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    failed = False
    try:
        inputs.bind(Path(__file__).resolve())
        callback, edits = checked_callback(inputs)
        source = inputs.bind(args.source.absolute(), SOURCE)
        need(len(source) == 11598882, "complete candidate byte count")
        canonical, proof = callback.verify(source, inputs.bind)
        need(len(canonical) == 2664217 and sha(canonical) == CANONICAL,
             "every recovered canonical800 byte")
        need(proof["source_sha256"] == SOURCE and proof["source_bytes"] == 11598882
             and proof["functions"] == 3485 and proof["canonical_functions"] == 800
             and len(proof["modified"]) == 100 and len(proof["added"]) == 2685
             and proof["unchanged_functions"] == 700 and proof["all_68_original_numerical_bodies_byte_identical"] is True
             and proof["whole_actual_to_original800_source_chain_verified"] is True
             and proof["whole_forward_roundtrip_verified"] is True
             and proof["source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence"] is True
             and proof["numerical_qualification_transferred"] is False,
             "entire original inverse predicate, inventories and explicit textual scope")
        inputs.recheck()
        report.update(status="PASS_COMPLETE3485_TO_CANONICAL800_TEXTUAL_INVERSE_ONLY",
            source_inverse=proof, callback_source_derivation=edits,
            recovered_canonical=dict(bytes=len(canonical), sha256=sha(canonical)),
            all_inputs_unchanged=True)
    except BaseException:
        failed = True
        report.update(status="FAIL_COMPLETE3485_TO_CANONICAL800_SOURCE_INVERSE", error=traceback.format_exc())
    finally:
        report["inputs"] = inputs.records
        with (output / "report.json").open("xb") as stream:
            stream.write(encoded(report))
        print(json.dumps({key:report[key] for key in ("status", "native_executed", "original33_source_gates_passed",
            "original35_numerically_qualified", "numerical_qualification_transferred")}, sort_keys=True), flush=True)
    return int(failed)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    raise SystemExit(run(parser.parse_args()))
