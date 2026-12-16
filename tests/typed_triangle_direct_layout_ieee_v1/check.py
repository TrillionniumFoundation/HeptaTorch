#!/usr/bin/env python3
"""Bind the complete frozen104 model and its actual two-operand geometry successor."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = ROOT / "tests/typed_triangle_direct_layout_v1"
MODEL_SHA = "d95c106559ba2bcfd192de9e7a9698515e97e59224934f24b40e06b1d6154657"
LEDGER_SHA = "437d5f542cfdaba3e41876859bda7aa61b6019a8b509130f029467ea0f18e890"
PREDICATES = "tests/typed_triangle60011_native_v1/predicates.py"
PREDICATES_SHA = "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
DIAGNOSTIC = "tools/current_runtime/direct104_reference_failure_diagnostic_v1/read.py"
DIAGNOSTIC_SHA = "2a9aea246a42f34f351bec023c2cf0056fa23169f638e46c4258e5e2fe9722f7"
READER_SHA = "2a5ca9896a605e3d081503477ab962e54d9d5e196a1fc7c4d31dfeb5dea26950"


def need(value, reason):
    if not value:
        raise ValueError("direct104 actual operand model: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, label, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected, "entire physical module identity: " + str(path))
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "physical module bytes unchanged after complete import")
    return module


def edit(raw, rows, inverse=False):
    for row in reversed(rows) if inverse else rows:
        before, after = row["before"].encode(), row["after"].encode()
        if inverse:
            before, after = after, before
        need(before and after and before != after and raw.count(before) == 1,
             "one exact whole-source literal, with no wildcard or dropped branch")
        raw = raw.replace(before, after, 1)
    return raw


def definitions(raw):
    tree = ast.parse(raw)
    text = raw.decode("utf-8")
    declared = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    result = {node.name: ast.get_source_segment(text, node).encode() for node in declared}
    need(len(result) == len(declared) and result, "complete unique top-level definition census")
    return result


def geometry_controls(model):
    rows = (
        ("canonical33", [3, 11], [11, 1], [11, 1], 33),
        ("actual_F33", [3, 11], [1, 3], [11, 1], 1),
        ("actual_F65536", [256, 256], [1, 256], [256, 1], 1),
        ("shared_inner64", [2, 3, 64], [64, 128, 1], [192, 64, 1], 64),
        ("shared_inner33", [2, 3, 33], [33, 66, 1], [99, 33, 1], 33),
        ("noncanonical_singleton", [1, 3, 11], [999, 1, 3], [33, 11, 1], 1),
        ("all_singletons", [1, 1, 1], [99, 7, 1], [1, 1, 1], 1),
        ("empty_has_no_lanes", [0, 11], [11, 1], [11, 1], 11),
    )
    checked = []
    for name, shape, result, right, expected in rows:
        actual = model.accumulation_inner(shape, result, result, right)
        need(actual == expected, "independent original TensorIterator geometry control: " + name)
        checked.append(dict(name=name, shape=shape, result_strides=result, left_strides=result,
                            right_strides=right, inner=actual))
    try:
        model.accumulation_inner([2, 2], [1, 1], [1, 1], [2, 1])
    except ValueError:
        rejected = True
    else:
        raise ValueError("overlapping output falsely admitted as a dense gradient")
    need(model.IEEE.add(0x7e01, 0xfe02, 5, 0, 33) == 0xfe02
         and model.IEEE.add(0x7e01, 0xfe02, 5, 0, 1) == 0x7e01,
         "unchanged complete IEEE helper distinguishes the actual first failed raw16 words")
    need(model.IEEE.add(0x7fc1, 0xffc2, 6, 0, 33) == 0xffff
         and model.IEEE.add(0x7fc1, 0xffc2, 6, 0, 1) == 0x7fc0,
         "unchanged BFloat16 vector and scalar NaN encodings remain distinct")
    return dict(geometry=checked, overlapping_result_rejected=rejected,
                actual_Half_nan_pair=[0x7e01, 0xfe02],
                inherited_Half_vector_result=0xfe02, inherited_Half_scalar_result=0x7e01,
                inherited_BFloat16_vector_result=0xffff, inherited_BFloat16_scalar_result=0x7fc0)


def check():
    need(__debug__ and "torch" not in sys.modules, "unoptimized pure source verification")
    original_raw = (FROZEN / "model.py").read_bytes()
    current_raw = (HERE / "model.py").read_bytes()
    ledger_raw = (HERE / "source-edits.json").read_bytes()
    need(hashlib.sha256(current_raw).hexdigest() == MODEL_SHA
         and hashlib.sha256(ledger_raw).hexdigest() == LEDGER_SHA,
         "complete new model and full-source inverse ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.direct104.actual-two-operand-model-inverse.v1"
         and ledger["frozen_model"]["path"] == "tests/typed_triangle_direct_layout_v1/model.py"
         and {key:ledger["frozen_model"][key] for key in ("bytes", "sha256")} == identity(original_raw)
         and {key:ledger["current_model"][key] for key in ("bytes", "sha256")} == identity(current_raw)
         and len(ledger["whole_source_edits"]) == 6
         and edit(original_raw, ledger["whole_source_edits"]) == current_raw
         and edit(current_raw, ledger["whole_source_edits"], True) == original_raw,
         "all22512 frozen bytes and all24005 current bytes recover through exactly six edits")
    before, after = definitions(original_raw), definitions(current_raw)
    need(set(after) - set(before) == {"accumulation_inner"}
         and not set(before) - set(after)
         and {name for name in before if before[name] != after[name]} == {"gradients"}
         and ledger["changed_original_functions"] == ["gradients"]
         and ledger["added_functions"] == ["accumulation_inner"],
         "all original complete validators and lifetime/alias/storage functions remain byte identical")
    gradient_edits = ledger["whole_source_edits"][-2:]
    need(edit(before["gradients"], gradient_edits) == after["gradients"]
         and edit(after["gradients"], gradient_edits, True) == before["gradients"],
         "entire original first layout, Version, eight backpropagations and clear/rebind gradient body retained")
    geometry = ledger["geometry_source"]
    need(identity((ROOT / geometry["path"]).read_bytes()) ==
         {key:geometry[key] for key in ("bytes", "sha256")},
         "whole original native geometry function used by the mapped accumulation")
    diagnostic = load(ROOT / DIAGNOSTIC, "direct104_complete_original_archive_reader", DIAGNOSTIC_SHA)
    frozen_sources = diagnostic.fixed_sources()
    predicates = load(ROOT / PREDICATES, "direct104_complete_19_field_CodeType", PREDICATES_SHA)
    predicates.code_reference_stability()
    predicates.code_constant_controls()
    model = load(HERE / "model.py", "direct104_actual_operands_model", MODEL_SHA)
    reader = load(FROZEN / "reference_rows.py", "direct104_original_complete_observer", READER_SHA)
    census = {name:predicates.assert_actual_module(module) for name,module in
              (("model", model), ("fixtures", model.fixtures), ("IEEE", model.IEEE),
               ("reader", reader), ("diagnostic", diagnostic), ("predicates", predicates))}
    original_code = model.gradients.__code__
    model.gradients.__code__ = (lambda recipe: []).__code__
    try:
        try:
            predicates.assert_actual_module(model)
        except ValueError:
            code_rejected = True
        else:
            raise ValueError("actual replacement gradient CodeType accepted")
    finally:
        model.gradients.__code__ = original_code
    need(predicates.assert_actual_module(model) == census["model"],
         "actual original complete current CodeType restored after negative control")
    controls = geometry_controls(model)
    need(diagnostic.fixed_sources() == frozen_sources
         and (FROZEN / "model.py").read_bytes() == original_raw
         and (HERE / "model.py").read_bytes() == current_raw
         and (HERE / "source-edits.json").read_bytes() == ledger_raw
         and "torch" not in sys.modules,
         "all original producer, current reader and complete source bytes remain unchanged")
    proof = dict(status="PASS_DIRECT104_COMPLETE_ACTUAL_OPERAND_MODEL_SOURCE",
                 whole_original_model=identity(original_raw), whole_current_model=identity(current_raw),
                 full_source_inverse=True, exact_edits=6,
                 unchanged_original_definitions=len(before) - 1,
                 changed_original_definitions=["gradients"], added_definitions=["accumulation_inner"],
                 original_IEEE_and_all_actual_lifetime_predicates_unchanged=True,
                 geometry_controls=controls, actual_changed_CodeType_rejected=code_rejected,
                 complete_actual_CodeTypes=census, frozen_source_census=frozen_sources,
                 source_only=True, Torch_executed=False, native_executed=False,
                 original_full_run_reclassified=False)
    return model, reader, predicates, diagnostic, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    model, reader, predicates, diagnostic, proof = check()
    if args.output is not None:
        need(not args.output.exists(), "new source proof path")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key:proof[key] for key in
          ("status", "exact_edits", "unchanged_original_definitions",
           "actual_changed_CodeType_rejected", "source_only")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
