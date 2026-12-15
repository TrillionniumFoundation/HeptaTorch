#!/usr/bin/env python3
"""Check complete source inverses and every original input recipe before native execution."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPECTED_PYTHON = [
    "build_recheck.py",
    "cases.py",
    "counts_control.py",
    "i64.py",
    "native.py",
    "observer.py",
    "qualification.py",
    "reference.py",
    "reference_rows.py",
    "replay.py",
    "resources.py",
    "source_check.py",
    "support.py",
    "verify.py"
]
LEDGER_SHA = "6813a4d9b771b65d10143f129e533b6b8a7daa6e97160818de6429b97bfc76d2"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check():
    need(__debug__, "all complete original predicates enabled")
    names = {path.name for path in HERE.glob("*.py")}
    need(names == set(EXPECTED_PYTHON), "every entire new producer and no omitted Python file")
    inputs = {}
    def read(path):
        raw = path.read_bytes()
        previous = inputs.setdefault(str(path), identity(raw))
        need(previous == identity(raw), "whole source input stable")
        return raw
    for name in sorted(names):
        ast.parse(read(HERE / name), filename=str(HERE / name), mode="exec")
    raw = read(HERE / "source-edits.json")
    need(identity(raw)["sha256"] == LEDGER_SHA, "complete fixed source-edit ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.triidx32.complete-producer-derivations.v1"
         and len(ledger["files"]) == 10, "exact complete original producer derivation census")
    proofs = {}
    for name, row in ledger["files"].items():
        original = read(ROOT / row["path"])
        current = read(HERE / name)
        need(identity(original) == row["original"] and identity(current) == row["derived"],
             "entire original and current physical producer: " + name)
        body, offsets = original, []
        for edit in row["edits"]:
            a, b, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(a != b and body.count(a) == count, "all declared whole-file replacement contexts")
            cursor = 0
            for _ in range(count):
                at = body.index(a, cursor)
                body = body[:at] + b + body[at+len(a):]
                offsets.append((at,a,b))
                cursor = at+len(b)
        need(body == current, "complete physical derivative exactly reproduced")
        for at,a,b in reversed(offsets):
            need(body[at:at+len(b)] == b, "whole-source exact inverse offset")
            body = body[:at]+a+body[at+len(b):]
        need(body == original, "whole original producer restored byte for byte")
        ast.parse(current, filename=str(HERE / name), mode="exec")
        proofs[name] = dict(original=identity(original), derived=identity(current),
                           whole_original_source_inverse=True)
    i64 = load(HERE / "i64.py", "int32_original_i64_preflight")
    old_body, old_proof = i64.derive()
    ast.parse(old_body, filename="complete-original-i64-verifier:explicit2326")
    current = ROOT / "tools/current_runtime/rankn_triidx32_fill_v1"
    builder = load(current / "derive.py", "int32_complete_builder_preflight")
    build_body, build_proof = builder.derive()
    ast.parse(build_body, filename="complete-original-cold-builder:int32")
    need(build_proof["whole_original_source_inverse"], "complete original two-cold-build source")
    composer = load(current / "compose.py", "int32_current_source_function_count")
    fill = load(ROOT / "tools/current_runtime/rankn_int32_fill_v1/patch.py", "int32_complete_fill_policy_preflight")
    fill_proof = fill.check_sources()
    need(fill_proof["status"] == "PASS_COMPLETE_INT32_FILL_STATIC_POLICY_INVERSES"
         and fill_proof["existing_Int32_scalar_word_policy_unchanged"],
         "complete original and scoped fill policy source inverses")
    for path, fact in fill_proof["inputs"].items():
        need(identity(read(Path(path))) == fact, "every complete fill policy source input")
    bound_verifier = ast.parse(read(HERE / "verify.py"))
    bindings = [node for node in ast.walk(bound_verifier)
        if isinstance(node, ast.Compare) and len(node.ops) == len(node.comparators) == 1
        and isinstance(node.ops[0], ast.Eq) and isinstance(node.left, ast.Subscript)
        and isinstance(node.left.value, ast.Name) and node.left.value.id == "value"
        and isinstance(node.left.slice, ast.Constant) and node.left.slice.value == "functions"]
    need(len(bindings) == 1 and isinstance(bindings[0].comparators[0], ast.Constant)
         and bindings[0].comparators[0].value == composer.FUNCTIONS,
         "the fixed numerical source/ELF binding must match the complete candidate function count")
    for path in current.iterdir():
        if path.is_file():
            read(path)
    fixtures = load(HERE / "cases.py", "int32_full_population_preflight")
    all_rows = fixtures.cases()+fixtures.boundaries()
    need(len(all_rows) == len({row["id"] for row in all_rows}) == 1404,
         "all1354 actual-reference inputs and50 explicitly mathematical inputs")
    need(fixtures.cases()[:1318] == fixtures.old.cases()
         and fixtures.boundaries() == fixtures.old.boundaries(), "every complete original recipe retained")
    for recipe in fixtures.old.cases():
        previous, current = fixtures.old.expected(recipe), fixtures.expected(recipe)
        need(previous["status"] == current["status"], "original ordinary constructor outcomes")
        if not previous["status"]:
            a,b = previous["result"],current["result"]
            old_raw,new_raw = bytes.fromhex(a["logical_hex"]),bytes.fromhex(b["logical_hex"])
            count = a["numel"]
            need(a["shape"] == b["shape"] and a["strides"] == b["strides"]
                 and count == b["numel"] and b["dtype"] == 7 and b["width"] == 4
                 and struct.unpack("<"+"q"*count,old_raw) == struct.unpack("<"+"i"*count,new_raw),
                 "all original ordinary mathematical coordinates preserved at explicit32-bit width")
    errors = sum(bool(fixtures.expected(row)["status"]) for row in all_rows)
    need(errors == 12, "all eight original negative dimensions and four bounded-count refusals")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "complete producer custody unchanged")
    return dict(schema="heptatorch.triidx32.source-preflight.v1",
        status="PASS_COMPLETE_INT32_PRODUCER_INVERSES", complete_source_inputs=inputs,
        python_sources=len(names), complete_physical_inverses=proofs,
        complete_original_i64_inverse=old_proof, complete_original_builder_inverse=build_proof,
        ordinary_original_recipes_preserved=1318, added_actual_overflow_inputs=36,
        actual_reference_inputs=1354, mathematical_inputs=50, numerical_inputs=1404,
        expected_successes=1392, expected_argument_refusals=12,
        compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    report=check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","python_sources","numerical_inputs")},sort_keys=True))


if __name__=="__main__":
    main()
