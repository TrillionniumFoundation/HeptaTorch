#!/usr/bin/env python3
"""Prove the whole Sum32 worker inverse and retain the original fixture and final predicates."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BASE_COMMIT = "f08fb9678c61be0d9a4ca536cda6ae8ba4a93de0"
FROZEN_SHA = {
    "tests/current_runtime_legacy/sum32.py": "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca",
    "tests/current_runtime_legacy/run.py": "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42",
    "tests/qualify_current_runtime.py": "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618",
    "tests/current_runtime_fixtures.py": "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/current_runtime_legacy/identity-proof.json": "cea99a513d9e85378eef24d6f6e3de163e95027dba402b911ea786ab8148cc38",
    "validation/current-runtime-baseline/complete.tar.xz": "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8",
    "validation/current-runtime-baseline/manifest.json": "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca",
    "validation/current-runtime-references/complete.tar.xz": "3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea",
    "validation/current-runtime-references/manifest.json": "666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e",
    "continuation/20261117/evidence/root-sum-integral-native24-reviewed-intent-v2.json":
        "4050bf41236f33080d590d0b65bbf1359f9834d4001eb64883a62cbef2153efc",
}
FILES = {"build_bridge.py", "worker.py", "fixture_gate.py", "source.py", "run.py", "README.md"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


class Inputs:
    """Whole physical input custody, including mode and before/after stat identity."""
    def __init__(self):
        self.rows = {}

    def bind(self, requested, expected=None):
        requested = Path(requested)
        need(not requested.is_symlink(), "input is not a symlink: " + str(requested))
        path = requested.resolve(strict=True)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "entire ordinary input: " + str(path))
        raw = path.read_bytes()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
        after = path.lstat()
        need(fields(before) == fields(after) and len(raw) == before.st_size,
             "input stable during whole read: " + str(path))
        row = dict(path=str(path), bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"] == expected, "exact input hash: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == row, "input unchanged: " + str(path))
        self.rows[str(path)] = row
        return raw

    def recheck(self):
        errors = []
        for path, row in list(self.rows.items()):
            try:
                self.bind(path, row["sha256"])
            except BaseException as error:
                errors.append(dict(path=path, error=repr(error)))
        return errors


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def block(source, name, parent=None):
    nodes = ast.parse(source).body
    if parent is not None:
        parents = [n for n in nodes if isinstance(n, ast.ClassDef) and n.name == parent]
        need(len(parents) == 1, "one complete original class")
        nodes = parents[0].body
    matches = [n for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
    need(len(matches) == 1, "one complete original function: " + name)
    node = matches[0]
    return "".join(source.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def verify(inputs):
    frozen = {name: inputs.bind(ROOT / name, pin) for name, pin in FROZEN_SHA.items()}
    manifest_raw = inputs.bind(HERE / "manifest.json")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.common2019.original-sum32.source-inverse.v1"
         and manifest["base_commit"] == BASE_COMMIT and manifest["case_count"] == 32
         and manifest["reference_events"] == 626 and manifest["predicate_edits"] == []
         and manifest["old_PASS_transferred"] is False,
         "complete finite original Sum32 adaptation scope")
    need(set(manifest["files"]) == FILES
         and {p.name for p in HERE.iterdir()} == FILES | {"manifest.json"},
         "entire new producer file census, without extra files")
    authored = {}
    for name, identity in manifest["files"].items():
        raw = inputs.bind(HERE / name, identity["sha256"])
        need(len(raw) == identity["bytes"] and stat.S_IMODE((HERE / name).stat().st_mode) == identity["mode"],
             "complete producer bytes and mode")
        authored[name] = raw
        if name.endswith(".py"):
            ast.parse(raw)
    original = frozen["tests/current_runtime_legacy/sum32.py"].decode()
    worker = authored["worker.py"].decode()
    edits = [
        dict(before='LEGACY_RUNNER_SHA = "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"',
             after='LEGACY_RUNNER_SHA = "' + sha(authored["build_bridge.py"]) + '"', count=1),
        dict(before='helper_path = Path(__file__).with_name("run.py")',
             after='helper_path = Path(__file__).with_name("build_bridge.py")', count=1),
    ]
    expected = original
    for edit in edits:
        need(expected.count(edit["before"]) == edit["count"], "one explicit build-admission substitution")
        expected = expected.replace(edit["before"], edit["after"])
    need(expected == worker, "entire original Sum32 worker plus exactly two build-admission substitutions")
    inverse = worker
    for edit in reversed(edits):
        need(inverse.count(edit["after"]) == edit["count"], "one exact inverse substitution")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == frozen["tests/current_runtime_legacy/sum32.py"],
         "complete byte-for-byte original Sum32 worker inverse")
    original_functions = {n.name: block(original, n.name) for n in ast.parse(original).body
                          if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    derived_functions = {n.name: block(worker, n.name) for n in ast.parse(worker).body
                         if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(original_functions.keys() == derived_functions.keys()
         and [name for name in original_functions if original_functions[name] != derived_functions[name]] == ["main"],
         "all original numeric, Owner, reference and transport helper bodies are byte-identical")
    qualifier = frozen["tests/qualify_current_runtime.py"].decode()
    fixture_gate = authored["fixture_gate.py"].decode()
    retained = {
        "Fixtures.shared": (block(qualifier, "shared", "Fixtures"), block(fixture_gate, "shared", "Fixtures")),
        "qualify_sum32": (block(qualifier, "qualify_sum32"), block(fixture_gate, "qualify_sum32")),
    }
    for name in ("require", "sha", "dump"):
        retained[name] = (block(original, name), block(fixture_gate, name))
    for name, (before, after) in retained.items():
        need(before == after, "whole unchanged original predicate or fixture method: " + name)
    need(manifest["worker_edits"] == edits, "the exact declared two-part inverse")
    return dict(
        schema="heptatorch.common2019.original-sum32.source-inverse-report.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_ONLY", base_commit=BASE_COMMIT,
        complete_worker_inverse=True, original_worker_sha256=sha(original.encode()),
        adapted_worker_sha256=sha(worker.encode()), worker_edits=edits,
        unchanged_original_function_bodies=len(original_functions) - 1,
        exact_original_blocks={name: dict(bytes=len(pair[0].encode()), sha256=sha(pair[0].encode()))
                               for name, pair in retained.items()},
        predicate_edits=[], case_count=32, reference_events=626, old_PASS_transferred=False,
        source_inputs=inputs.rows.copy(), native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated no-optimization source admission")
    inputs = Inputs()
    report = verify(inputs)
    errors = inputs.recheck()
    need(not errors, "all complete source inputs unchanged after inverse verification")
    report.update(all_inputs_unchanged=True, input_recheck_errors=errors)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    dump(args.output, report)
    print(json.dumps(dict(status=report["status"], original_cases=32, reference_events=626,
                          native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()

