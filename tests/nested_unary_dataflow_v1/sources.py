#!/usr/bin/env python3
"""Whole original source inverses and complete actual-reference custody."""
import ast
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "9d7fafda489a9dfbb6f4d3f5451b00a7f381d7cc4b7cfc7ac8962ff80ae0ed63"
NAMES = ("sha", "need", "Test", "numerical_case", "refusal_cases")
PYTHON_FILES = {"cases.py", "reference.py", "collect_reference.py", "sources.py", "native.py", "replay.py", "check.py"}
PINS = {
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/unified_owned_sgd_v1/gate_support.py": "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49",
    "tests/rankn_int32_logical_v1/observer.py": "b3c2e3b6467041e9dd5985f0a469ba040efdbbdec19388a62fc0f6ddea6a3024",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    path = Path(path).resolve(strict=True)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def changed(original, edits):
    body, offsets = original, []
    for before, after, count in edits:
        old, new = before.encode(), after.encode()
        need(old != new and count > 0 and body.count(old) == count, "complete declared literal population")
        cursor = 0
        for _ in range(count):
            at = body.index(old, cursor)
            body = body[:at] + new + body[at+len(old):]
            offsets.append((at, old, new))
            cursor = at + len(new)
    derived = body
    for at, old, new in reversed(offsets):
        need(body[at:at+len(new)] == new, "exact complete inverse edit position")
        body = body[:at] + old + body[at+len(new):]
    need(body == original, "entire original source recovered")
    return derived


def selected(body, path):
    tree = ast.parse(body, filename=str(path))
    nodes = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in NAMES]
    need([node.name for node in nodes] == list(NAMES), "complete original class and numerical/refusal functions")
    lines = body.decode().splitlines(keepends=True)
    facts = {node.name: identity("".join(lines[node.lineno-1:node.end_lineno]).encode()) for node in nodes}
    return nodes, facts


def proof():
    need(__debug__, "unoptimized whole-source assertions")
    raw = (HERE / "source-edits.json").read_bytes()
    need(identity(raw)["sha256"] == LEDGER_SHA, "complete fixed source ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.int32-dataflow.complete-source-derivations.v1"
         and set(ledger["files"]) == {"cases", "reference", "collector", "predicate", "observer"}
         and ledger["selected_original_predicates"] == list(NAMES), "complete explicit source population")
    bound, bodies, facts = {}, {}, {}
    def read(path):
        path = Path(path).resolve(strict=True)
        need(path.is_file() and not path.is_symlink(), "ordinary source")
        value = path.read_bytes()
        need(bound.setdefault(str(path), identity(value)) == identity(value), "whole input stable")
        return value
    read(HERE / "source-edits.json")
    read(Path(__file__))
    for name, row in ledger["files"].items():
        original = read(ROOT / row["original_path"])
        need(identity(original) == row["original"], "entire frozen original " + name)
        derived = changed(original, row["edits"])
        need(identity(derived) == row["derived"], "complete derived file " + name)
        if row["current_path"] is not None:
            need(read(ROOT / row["current_path"]) == derived, "complete physically retained derived source")
        ast.parse(derived, filename=row["current_path"] or row["original_path"] + ":int32-refusal8")
        bodies[name] = derived
        facts[name] = dict(original=row["original"], derived=row["derived"], edits=row["edits"],
                           complete_original_byte_inverse=True, current_path=row["current_path"])
    old_cases = module(ROOT / ledger["files"]["cases"]["original_path"], "int32_factory_original1656_inputs")
    cases = module(HERE / "cases.py", "int32_factory_all1940_inputs")
    original, expanded = old_cases.cases(), cases.cases()
    need(len(original) == 1656 and len(expanded) == 1940
         and [row for row in expanded if row["dtype"] != 7] == original,
         "every old recipe, ordering and raw byte preserved")
    extra = [row for row in expanded if row["dtype"] == 7]
    need(len(extra) == 284 and len({row["id"] for row in expanded}) == 1940
         and set(len(row["shape"]) for row in extra) == set(range(65))
         and sum(row["layout"] == "boundary" for row in extra) == 8
         and cases.BITS[7] == [0, 1, 0xffffffff, 0x80000000, 0x7fffffff, 0x80000001, 0x7ffffffe, 0xfffffffe],
         "all ranks, exact eight Int32 boundary words and complete added population")
    original_predicate = read(ROOT / ledger["files"]["predicate"]["original_path"])
    _, old_nodes = selected(original_predicate, "original-qualify.py")
    _, new_nodes = selected(bodies["predicate"], "current-qualify.py")
    need(all(old_nodes[name] == new_nodes[name] for name in NAMES if name != "refusal_cases"),
         "entire original Test and numerical predicate bodies unchanged")
    for relative, pin in PINS.items():
        need(identity(read(ROOT / relative))["sha256"] == pin, "whole pinned helper " + relative)
    for path, fact in bound.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete inputs unchanged")
    return bodies, dict(schema="heptatorch.int32-dataflow.source-proof.v1",
        complete_inputs=bound, files=facts, selected_original_bodies=old_nodes,
        selected_current_bodies=new_nodes, original_case_count=1656, current_case_count=1940,
        original_case_digest=old_cases.digest(original), current_case_digest=cases.digest(expanded),
        added_Int32_cases=284, mutation_cases=284, successful_fill_calls=852,
        all_original_six_dtype_recipes_preserved_in_order=True,
        complete_original_source_inverses=True, old_main_and_build_reader_executed=False,
        native_executed=False, qualification_transferred=False)


def predicates():
    bodies, bound = proof()
    nodes, _ = selected(bodies["predicate"], ROOT / "tests/rankn_tensor/qualify.py")
    result = types.ModuleType("int32_factory_original_complete_predicates")
    result.__file__ = str(ROOT / "tests/rankn_tensor/qualify.py")
    result.__dict__.update(gzip=gzip, hashlib=hashlib, json=json, os=os, Path=Path,
        struct=struct, sys=sys, time=time,
        inputs=module(HERE / "cases.py", "int32_factory_active_inputs"),
        observe=module(ROOT / "tests/rankn_int32_logical_v1/observer.py", "int32_factory_full_physical_reader"))
    exec(compile(ast.Module(body=nodes, type_ignores=[]), result.__file__ + ":complete-refusal8",
                 "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, bound


def retain(output, expected=None):
    _, source_proof = proof()
    need({p.name for p in HERE.glob("*.py")} == PYTHON_FILES, "complete seven-file focused Python census")
    paths = {Path(path) for path in source_proof["complete_inputs"]}
    paths |= {HERE / name for name in PYTHON_FILES} | {HERE / "README.md"}
    result = {}
    for path in sorted(paths):
        raw = path.read_bytes()
        relative = str(path.relative_to(ROOT))
        result[relative] = identity(raw)
        target = Path(output) / "producer" / relative
        if expected is None:
            target.parent.mkdir(parents=True, exist_ok=True)
            need(not target.exists(), "fresh complete retained producer file")
            target.write_bytes(raw)
        else:
            need(expected.get(relative) == identity(raw) == identity(target.read_bytes()),
                 "whole live and retained producer unchanged")
    need(expected is None or expected == result, "complete unchanged producer population")
    return result


def reference(directory):
    directory = Path(directory).resolve(strict=True)
    _, current_sources = proof()
    report_raw = (directory / "report.json").read_bytes()
    report = json.loads(report_raw)
    raw, packed = (directory / "observations.jsonl").read_bytes(), (directory / "observations.jsonl.gz").read_bytes()
    need(gzip.decompress(packed) == raw and identity(raw) == report["observations"]
         and identity(packed) == report["observations_archive"]
         and identity(raw)["sha256"] == report["observations_sha256"], "all actual Torch raw observations")
    need(report["schema"] == "heptatorch.int32-dataflow.reference.v1"
         and report["status"] == "PASS_INT32_FACTORY_PINNED_TORCH_REFERENCE"
         and report["cases"] == 1940 and report["full_matrix"] is True
         and report["original_six_dtype_cases"] == 1656 and report["added_Int32_cases"] == 284
         and report["mutation_cases"] == 284 and report["actual_successful_fill_calls"] == 852
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["installed_members"] == 12567 and report["complete_installed_members_unchanged"] is True
         and report["native_executed"] is False and report["cpu_capability"] == "AVX2",
         "complete fresh fixed CPU Torch population and member custody")
    need(report["official_wheel"] == dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
         and (directory / "installed-before.json").read_bytes() == (directory / "installed-after.json").read_bytes(),
         "complete official wheel and installed member manifest unchanged")
    need(report["complete_original_recipe_derivation"] == current_sources, "whole actual reference source derivation")
    capture_raw = (directory / "capture-process.json").read_bytes()
    capture = json.loads(capture_raw)
    stdout, stderr = (directory / "capture.stdout").read_bytes(), (directory / "capture.stderr").read_bytes()
    need(capture["started"] is True and capture["exit_code"] == 0 and capture["timed_out"] is False
         and capture["stdout_EOF"] is True and capture["stderr_EOF"] is True and stderr == b""
         and capture["stdout"] == identity(stdout) and capture["stderr"] == identity(stderr)
         and capture["producer"] == identity((HERE / "reference.py").read_bytes())
         and json.loads(stdout.splitlines()[-1]) == report,
         "complete actual child invocation, clean process streams and whole report")
    for path, fact in report["inputs"].items():
        need(identity(Path(path).read_bytes()) == {key: fact[key] for key in ("bytes", "sha256")},
             "whole actual reference input unchanged")
    recipes = module(HERE / "cases.py", "int32_factory_reference_recipe_binding")
    rows = [json.loads(line) for line in raw.splitlines()]
    need([row["input"] for row in rows] == recipes.cases()
         and report["cases_sha256"] == recipes.digest(recipes.cases()), "entire actual reference recipe sequence")
    mutation_rows = [row for row in rows if "mutation" in row]
    need(len(mutation_rows) == 284
         and [row["input"]["id"] for row in mutation_rows] == [row["id"] for row in recipes.cases() if row["dtype"] == 7],
         "all and only explicit Int32 mutation records")
    for row in rows:
        need(row["shared_alias_storage"] is True and row["independent_copy_storage"] is True,
             "actual Torch storage ownership observations")
        for name in ("source", "alias", "copy"):
            need(row[name]["dtype"] == "torch." + row["input"]["dtype_name"], "actual declared Torch dtype")
        if "mutation" in row:
            m = row["mutation"]
            need(m["actual_successful_fill_calls"] == 3 and m["source_object_reclaimed"] is True
                 and m["shared_alias_version"] is True and m["independent_copies_after_original_release"] is True,
                 "actual completed Int32 mutation and lifetime observations")
    return rows, dict(report=identity(report_raw), observations=identity(raw), archive=identity(packed),
        capture=identity(capture_raw), stdout=identity(stdout), cases=1940,
        original_six_dtype_cases=1656, Int32_cases=284, mutation_cases=284, fill_calls=852,
        source_proof=current_sources, complete_actual_Torch_custody=True)
