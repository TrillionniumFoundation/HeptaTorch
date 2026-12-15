#!/usr/bin/env python3
"""Revalidate complete actual logical references through the original full reader functions."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINALS = {
    230: ("rankn_logical_reduce230_v1", "763997d0f96c2841225df6eef21f353c5fb850429a9e95c957b34323e02f7073", 489, 568),
    231: ("rankn_logical_axes231_v1", "3f63320090e16e194d109d8890576af89e9e214a10409780d7580d85bbadf8e8", 285, 330),
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reader(family):
    package, digest, old_count, new_count = ORIGINALS[family]
    original_path = ROOT / "tests" / package / "native.py"
    original = original_path.read_bytes()
    need(sha(original) == digest, "entire original native reference-reader source")
    source = original.decode()
    functions = [node for node in ast.parse(source).body
                 if isinstance(node, ast.FunctionDef) and node.name == "bind_reference"]
    need(len(functions) == 1, "one complete original reference-reading function")
    body = ast.get_source_segment(source, functions[0]).encode()
    old = ("== " + str(old_count)).encode()
    new = ("== " + str(new_count)).encode()
    need(body.count(old) == 1 and new not in body, "one explicit expanded population count")
    derived = body.replace(old, new, 1)
    need(derived.count(new) == 1 and derived.replace(new, old, 1) == body,
         "every original reference predicate byte recovered")
    current = ROOT / "tests" / ("rankn_int32_logical" + str(family) + "_v1")
    recipes = load(current / "cases.py", "int32_logical_reference_recipes_" + str(family))
    namespace = dict(__name__="int32_logical_original_reader_" + str(family),
        HERE=current, ROOT=ROOT, Path=Path, gzip=gzip, json=json,
        need=need, sha=sha, identity=identity, inputs=recipes)
    exec(compile(derived, str(original_path) + ":complete-population-extension",
                 "exec", dont_inherit=True, optimize=0), namespace)
    need(original_path.read_bytes() == original, "original complete reader file unchanged")
    proof = dict(original_path=str(original_path), entire_original_file=identity(original),
        original_complete_function=identity(body), current_complete_function=identity(derived),
        edit=dict(before=old.decode(), after=new.decode(), count=1),
        complete_original_function_inverse=True,
        original_reference_bytes_process_environment_and_input_predicates_preserved=True,
        native_application_executed=False, actual_Torch_executed_by_reader=False)
    return namespace["bind_reference"], proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use isolated Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    checker = load(HERE / "check.py", "int32_logical_complete_source_recheck")
    sources = checker.check()
    root = args.root.resolve(strict=True)
    families = {}
    for family, total, added, calls, gradients in (
        (230, 568, 79, 1704, 30),
        (231, 330, 45, 13960, 530),
    ):
        bind, proof = reader(family)
        directory = root / "evidence" / ("reference" + str(family))
        rows, binding = bind(directory)
        report = json.loads((directory / "report.json").read_bytes())
        need(len(rows) == binding["cases"] == report["cases"] == total
             and sum(row["input"]["dtype"] == 7 for row in rows) == added,
             "complete real extended dtype population")
        need(report["reduction_calls"] == 2 * calls
             and report["grad_input_cases"] == 5 and report["grad_input_reduction_calls"] == gradients,
             "every actual old/new source and alias reduction and original gradient input")
        if family == 231:
            need(report["native_reduction_population"] == calls and report["refused_cases"] == 105,
                 "complete dimension reduction and original refusal population")
        families[str(family)] = dict(cases=total, added_Int32_cases=added,
            actual_source_and_alias_reduction_calls=2*calls, original_grad_reduction_calls=gradients,
            complete_actual_reference_binding=binding, complete_original_reader_inverse=proof)
    need(checker.check() == sources, "all reference source and original recipes unchanged after complete readback")
    report = dict(schema="heptatorch.int32-logical.complete-actual-reference-readback.v1",
        status="PASS_COMPLETE_ACTUAL_SEVEN_DTYPE_LOGICAL_REFERENCES", populations=families,
        complete_source_proofs=sources, complete_actual_reference_runs_revalidated=True,
        actual_Torch_executed_by_this_reader=False, native_application_executed=False,
        native_numerical_qualification=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"],
        cases=sum(row["cases"] for row in families.values()),
        added_Int32_cases=sum(row["added_Int32_cases"] for row in families.values()),
        actual_source_and_alias_reduction_calls=sum(row["actual_source_and_alias_reduction_calls"] for row in families.values()),
        native_application_executed=False, native_numerical_qualification=False), sort_keys=True))


if __name__ == "__main__":
    main()
