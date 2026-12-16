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


admission = module(HERE / "admission.py", "trianglecapacity2409_source_admission",
    "c46203e65972aea28cdad7dfe2441f3c8c97518f603cbd7e52daffd15d263ffa")
deriver = module(HERE / "derive.py", "trianglecapacity2409_source_deriver",
    "120035247fca8ab59c0960a59c9329019518959ab9ae7d3bd523b6a0ac1e5f25")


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
        previous = module(original_path, "trianglecapacity2409_actual_original_" + str(index), parent["sha256"])
        current = module(HERE / name, "trianglecapacity2409_actual_current_" + str(index))
        modules[name] = current
        admission.need(current.ORIGINAL_SOURCE_DERIVATION == proof,
                       "executing wrapper exposes this whole original derivation")
        for definition in proof["unchanged_complete_definitions"]:
            actual_code_count += actual_definition(getattr(previous, definition),
                getattr(current, definition), name + ":" + definition)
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
        if name in ("native.py", "resources.py"):
            for edit_index in range(len(spec["edits"])):
                changed = copy.deepcopy(spec)
                changed["edits"][edit_index]["before"] += "\n# missing frozen preimage"
                reject(name + ":wrong-complete-edit-" + str(edit_index),
                       lambda name=name, original=original, changed=changed:
                           deriver.apply(name, original, changed))
    admission.need(len(rejected) == 18, "all eighteen whole-source rejection controls")

    native, replay, resource = modules["native.py"], modules["replay.py"], modules["resources.py"]
    recipes = native.cases.cases()
    coverage = native.cases.coverage(recipes)
    admission.need(len(recipes) == coverage["cases"] == 906
                   and native.cases.digest(recipes) == native.cases.POPULATION
                   and coverage["categories"] == dict(leaf=546, chain=120, branch=120, transpose=120)
                   and coverage["dtype_ids"] == [0] and coverage["ranks"] == [2, 3, 4]
                   and coverage["backward_attempts_per_case"] == 4,
                   "entire frozen original graph and backward population")
    resource_rows = resource.recipes()
    admission.need(len(resource_rows) == 12 and resource.LOW == (20 << 20)
                   and resource.HIGH == (128 << 20)
                   and [row["id"] for row in resource_rows] == [f"rank{rank}-a{action}-{profile}"
                       for rank in (2, 3, 4) for action in (1, 2) for profile in ("limited", "capacity")]
                   and all(row["forward_side"] == 512 and row["backward_side"] == 128
                           and row["recovery_side"] == 32
                           and row["address_limit"] == (resource.LOW if row["profile"] == "limited" else resource.HIGH)
                           for row in resource_rows),
                   "entire original forward/backward OOM, recovery and capacity population")
    expected_totals = dict(forward_oom=12, backward_oom=18, forward_prefix_rollbacks=6,
        gradient_prefix_rollbacks=6, same_process_recoveries=6,
        larger_budget_forward_successes=12, larger_budget_backward_successes=12, stale_refusals=6)
    admission.need(resource.TOTALS == expected_totals and set(resource.FIELDS) == set(expected_totals),
                   "all original resource outcome denominators")
    admission.need(replay.native.ORIGINAL_SOURCE_DERIVATION == proofs["native.py"]
                   and resource.replay.ORIGINAL_SOURCE_DERIVATION == proofs["replay.py"]
                   and resource.native.ORIGINAL_SOURCE_DERIVATION == proofs["native.py"]
                   and modules["negative.py"].replay.ORIGINAL_SOURCE_DERIVATION == proofs["replay.py"]
                   and replay.native.bind.__code__.co_names == ("current_admission", "bind"),
                   "actual replay/resource/negative imports reach the complete current-image admission")
    controls = deriver.definitions((ROOT / deriver.PARENTS["native.py"]["path"]).read_bytes())["controls"]
    loops = {node.target.id: ast.literal_eval(node.iter)
             for node in ast.walk(ast.parse(controls))
             if isinstance(node, ast.For) and isinstance(node.target, ast.Name)
             and node.target.id in ("dtype", "rank")}
    admission.need(loops == dict(dtype=(1, 2, 4, 5, 6), rank=(0, 1, 5, 64)),
                   "unchanged original unsupported dtype and rank refusals")
    unsupported_refusals = len(loops["dtype"]) + len(loops["rank"])
    admission.need(unsupported_refusals == 9, "all original nine unsupported-domain refusals")
    originals = module(ROOT / "tests/rankn_triangle_autograd_v1/native.py", "trianglecapacity2409_original_producer_census",
                       admission.ORIGINAL_PINS["tests/rankn_triangle_autograd_v1/native.py"])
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
                   "entire completecapacity2409 build binding")
    result = dict(schema="heptatorch.nested-triangle-autograd.original-gate-source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL_TRIANGLE_AUTOGRAD_GATE_SOURCE_ADMISSION",
        own_python_sources=own_python, own_python_source_count=len(own_python),
        derivations=proofs, actual_original_callable_code_checks=actual_code_count,
        rejected_source_control_count=len(rejected), rejected_source_controls=rejected,
        original_cases=len(recipes), original_population_sha256=native.cases.digest(recipes),
        original_coverage=coverage, original_resource_cases=len(resource_rows),
        original_resource_low_bytes=resource.LOW, original_resource_high_bytes=resource.HIGH,
        original_resource_totals=expected_totals, original_unsupported_refusals=unsupported_refusals,
        original_producer_count=len(original_paths), current_producer_count=len(current_paths),
        every_original_numerical_owner_resource_main_body_preserved=True,
        complete_reference_private_custody_body_preserved=True,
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
         "original_unsupported_refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
