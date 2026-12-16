#!/usr/bin/env python3
"""Before compilation: prove whole gate inverses, real observer ABI and all frozen populations."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name, expected=None):
    raw = path.read_bytes()
    assert expected is None or hashlib.sha256(raw).hexdigest() == expected, str(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    assert path.read_bytes() == raw
    return value


admission = module(HERE / "admission.py", "triangle2409_source_admission",
    "67be9b7ecfbe069b57a240e808904cefc85c78aa0f6e58745ee1ff2d37c98125")
deriver = module(HERE / "derive.py", "triangle2409_source_deriver",
    "29888d0de2bb9ab86d13d4eba0a1d42c07791cfc9f34ba82057d3b60097759c0")


def encoded(value):
    if isinstance(value, types.CodeType):
        return dict(kind="code", argcount=value.co_argcount,
            posonlyargcount=value.co_posonlyargcount, kwonlyargcount=value.co_kwonlyargcount,
            nlocals=value.co_nlocals, stacksize=value.co_stacksize, flags=value.co_flags,
            name=value.co_name, qualname=value.co_qualname, bytecode=value.co_code.hex(),
            exceptiontable=value.co_exceptiontable.hex(), names=value.co_names, varnames=value.co_varnames,
            freevars=value.co_freevars, cellvars=value.co_cellvars,
            constants=[encoded(item) for item in value.co_consts])
    if type(value) is tuple:
        return dict(kind="tuple", items=[encoded(item) for item in value])
    if type(value) is frozenset:
        items = [encoded(item) for item in value]
        return dict(kind="frozenset", items=sorted(items, key=lambda row: json.dumps(row, sort_keys=True)))
    return dict(kind=type(value).__name__, value=repr(value))


def actual_definition(left, right, name):
    if isinstance(left, type):
        admission.need(isinstance(right, type), "actual complete observer class: " + name)
        left_methods = {key: value for key, value in left.__dict__.items()
                        if isinstance(value, (types.FunctionType, staticmethod, classmethod))}
        right_methods = {key: value for key, value in right.__dict__.items()
                         if isinstance(value, (types.FunctionType, staticmethod, classmethod))}
        admission.need(set(left_methods) == set(right_methods), "entire declared observer method census")
        count = 0
        for key in left_methods:
            a, b = left_methods[key], right_methods[key]
            admission.need(type(a) is type(b), "same descriptor role: " + key)
            if isinstance(a, (staticmethod, classmethod)):
                a, b = a.__func__, b.__func__
            count += actual_definition(a, b, name + "." + key)
        return count
    admission.need(isinstance(left, types.FunctionType) and isinstance(right, types.FunctionType)
                   and encoded(left.__code__) == encoded(right.__code__),
                   "entire actual original function bytecode and nested constants: " + name)
    return 1


def source_identity(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    admission.need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                   "ordinary independent complete producer")
    raw = path.read_bytes()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    after = path.lstat()
    admission.need(all(getattr(before, key) == getattr(after, key) for key in fields)
                   and len(raw) == before.st_size, "complete producer stable during read")
    return admission.gate_identity(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    own_python = sorted(path.name for path in HERE.glob("*.py"))
    expected_python = sorted(name for name in admission.OWN_FILES if name.endswith(".py"))
    admission.need(own_python == expected_python and len(own_python) == 11,
                   "entire explicit current source census")
    for name in own_python:
        raw = (HERE / name).read_bytes()
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    ledger_raw = (HERE / "edits.json").read_bytes()
    admission.need(admission.sha(ledger_raw) == deriver.LEDGER_SHA, "entire frozen source-edit ledger")
    ledger = json.loads(ledger_raw)
    proofs, modules, actual_code_count, rejected = {}, {}, 0, []
    timeout_main_proof = None

    def reject(label, call):
        try:
            call()
        except (ValueError, AssertionError, SyntaxError, KeyError, TypeError) as error:
            rejected.append(dict(label=label, rejected=True,
                exception=type(error).__name__, message=str(error)))
        else:
            raise ValueError("required whole-source rejection accepted: " + label)

    for index, name in enumerate(deriver.PARENTS):
        source, proof = deriver.derive(name)
        proofs[name] = proof
        parent = deriver.PARENTS[name]
        original_path = ROOT / parent["path"]
        original = original_path.read_bytes()
        previous = module(original_path, "triangle2409_actual_original_" + str(index), parent["sha256"])
        current = module(HERE / name, "triangle2409_actual_current_" + str(index))
        modules[name] = current
        admission.need(current.ORIGINAL_SOURCE_DERIVATION == proof,
                       "executing wrapper exposes this whole original derivation")
        for definition in proof["unchanged_complete_definitions"]:
            actual_code_count += actual_definition(getattr(previous, definition),
                getattr(current, definition), name + ":" + definition)
        if name == "counts_control.py":
            old_code, actual_code = previous.main.__code__, current.main.__code__
            admission.need(len(old_code.co_consts) == len(actual_code.co_consts)
                           and proof["complete_count_main_preserved_except_host_timeout"]
                           and proof["original_negative_count_reader_timeout_seconds"] == 120
                           and proof["receiving_negative_count_reader_timeout_seconds"] == 1200
                           and not proof["complete_original_main_unchanged"],
                           "only the explicit host count-reader timeout differs from the original main")
            changed_constants = [at for at, (left, right) in
                enumerate(zip(old_code.co_consts, actual_code.co_consts))
                if type(left) is int and left == 120 and type(right) is int and right == 1200]
            admission.need(len(changed_constants) == 1,
                           "one actual main CodeType constant changes from120 to1200")
            restored_constants = list(actual_code.co_consts)
            at = changed_constants[0]
            restored_constants[at] = old_code.co_consts[at]
            restored = types.FunctionType(
                actual_code.replace(co_consts=tuple(restored_constants)), current.main.__globals__)
            actual_code_count += actual_definition(previous.main, restored,
                "counts_control.py:main:complete-single-timeout-inverse")
            timeout_main_proof = dict(
                original=admission.sha(json.dumps(encoded(old_code), sort_keys=True).encode()),
                actual=admission.sha(json.dumps(encoded(actual_code), sort_keys=True).encode()),
                restored=admission.sha(json.dumps(encoded(restored.__code__), sort_keys=True).encode()),
                changed_constant_index=at, original_seconds=120, current_seconds=1200,
                whole_original_callable_comparison_retained=True,
                all_original_callable_comparison_fields_and_nested_constants_preserved=True,
                actual_main_invoked=False)
        spec = ledger["entries"][name]
        reject(name + ":whole-original-one-byte-corruption",
               lambda name=name, original=original, spec=spec:
                   deriver.apply(name, bytes([original[0] ^ 1]) + original[1:], spec))
        reject(name + ":whole-original-truncation",
               lambda name=name, original=original, spec=spec:
                   deriver.apply(name, original[:-1], spec))
        changed = copy.deepcopy(spec)
        changed["derived_sha256"] = "0" * 64
        reject(name + ":changed-complete-derived-target",
               lambda name=name, original=original, changed=changed:
                   deriver.apply(name, original, changed))
        if name in ("native.py", "verify.py"):
            for edit_index in range(len(spec["edits"])):
                changed = copy.deepcopy(spec)
                changed["edits"][edit_index]["before"] += "\n# missing frozen preimage"
                reject(name + ":wrong-complete-edit-" + str(edit_index),
                       lambda name=name, original=original, changed=changed:
                           deriver.apply(name, original, changed))
    admission.need(len(rejected) == 19, "all nineteen whole-source rejection controls")
    admission.need(actual_code_count == 26 and timeout_main_proof is not None
                   and timeout_main_proof["original"] == timeout_main_proof["restored"],
                   "the actual changed count main preserves the complete original callable after one literal inverse")
    launcher = module(HERE / "launch.py", "triangle2413_actual_host_budget_plan")
    host_plan = launcher.plan(Path("runtime"), Path("candidate.json"), Path("reference"), Path("output"))
    admission.need([row[0] for row in host_plan] ==
                       ["native", "replay", "resource-native", "resource-replay", "counts-control"]
                   and [row[4] for row in host_plan] == [2400, 2400, 1200, 1200, 1500]
                   and host_plan[-1][4] > timeout_main_proof["current_seconds"],
                   "only the bounded host count-control supervisor grows; all actual native and resource budgets stay fixed")

    native, replay, resource = modules["native.py"], modules["replay.py"], modules["verify.py"]
    recipes = native.cases.cases()
    coverage = native.cases.coverage(recipes)
    admission.need(len(recipes) == coverage["cases"] == 4944
                   and native.cases.digest(recipes) == native.cases.FROZEN_POPULATION_SHA256
                   and coverage["categories"] == dict(geometry=3960, ranks=756, **{"rank-errors":108, "raw-bool":120})
                   and coverage["dtype_ids"] == [0, 1, 2, 4, 5, 6]
                   and coverage["ranks"] == list(range(65)), "entire frozen original numerical population")
    resource_rows = resource.recipes()
    admission.need(len(resource_rows) == 12 and resource.LIMIT == (20 << 20)
                   and [row["id"] for row in resource_rows] == [f"d{dtype}-a{action}"
                       for dtype in (0, 1, 2, 4, 5, 6) for action in (1, 2)],
                   "entire original six-dtype two-action bounded resource population")
    admission.need(replay.native.ORIGINAL_SOURCE_DERIVATION == proofs["native.py"]
                   and resource.replay.ORIGINAL_SOURCE_DERIVATION == proofs["replay.py"]
                   and resource.native.ORIGINAL_SOURCE_DERIVATION == proofs["native.py"]
                   and replay.native.bind.__code__.co_names == ("current_admission", "bind"),
                   "actual current replay/resource imports reach the complete current-image admission")
    controls = deriver.definitions((ROOT / deriver.PARENTS["native.py"]["path"]).read_bytes())["controls"]
    loops = {node.target.id: ast.literal_eval(node.iter)
             for node in ast.walk(ast.parse(controls))
             if isinstance(node, ast.For) and isinstance(node.target, ast.Name)
             and node.target.id in ("dtype", "rank", "action")}
    admission.need(loops == dict(dtype=(0, 4, 5, 6), rank=(2, 5, 64), action=(1, 2)),
                   "unchanged exact original gradient-refusal loop population")
    ad_refusals = len(loops["dtype"]) * len(loops["rank"]) * len(loops["action"])
    admission.need(ad_refusals == 24, "all original twenty-four AD refusals")
    originals = module(ROOT / "tests/rankn_triangle_v1/native.py", "triangle2409_original_producer_census",
                       admission.ORIGINAL_PINS["tests/rankn_triangle_v1/native.py"])
    original_paths = set(originals.producer_paths())
    current_paths = native.producer_paths()
    admission.need(original_paths <= set(current_paths) and len(current_paths) == len(set(current_paths)),
                   "retain every original producer and all actual current source bytes")
    selected = sorted(set(current_paths) | set(admission.producer_paths()))
    sources = {str(path.resolve(strict=True)): source_identity(path) for path in selected}
    for relative, expected in admission.ORIGINAL_PINS.items():
        admission.need(sources[str((ROOT / relative).resolve())]["sha256"] == expected,
                       "exact original producer " + relative)
    admission.need(sources[str(admission.BINDING_PATH.resolve())]["sha256"] == admission.BINDING_SHA,
                   "entire complete2409 build binding")
    result = dict(schema="heptatorch.nested-triangle.original-gate-source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL_TRIANGLE_GATE_SOURCE_ADMISSION",
        own_python_sources=own_python, own_python_source_count=len(own_python),
        derivations=proofs, actual_original_callable_code_checks=actual_code_count,
        rejected_source_control_count=len(rejected), rejected_source_controls=rejected,
        original_cases=len(recipes), original_population_sha256=native.cases.digest(recipes),
        original_coverage=coverage, original_resource_cases=len(resource_rows),
        original_resource_limit_bytes=resource.LIMIT, original_ad_refusals=ad_refusals,
        original_producer_count=len(original_paths), current_producer_count=len(current_paths),
        every_original_numerical_owner_resource_main_body_preserved=True,
        complete_reference_private_custody_body_preserved=True,
        count_control_actual_main_timeout_inverse=timeout_main_proof,
        original_count_control_main_preserved_except_host_timeout=True,
        count_control_host_reader_timeout_seconds=1200,
        count_control_host_supervisor_timeout_seconds=1500,
        sources=sources, native_executed=False, torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    admission.need(all(source_identity(path) == fact for path, fact in sources.items()),
                   "all actual source bytes unchanged after complete ABI checks")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "own_python_source_count", "actual_original_callable_code_checks",
         "rejected_source_control_count", "original_cases", "original_resource_cases",
         "original_ad_refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
