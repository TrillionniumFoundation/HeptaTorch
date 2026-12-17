#!/usr/bin/env python3
"""Check whole comparison sources, actual live entry guards and complete recipe populations."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT_PREFLIGHT = ROOT / "tests/legacy_autograd_session_compare_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "edb0ba86761e1566f3da75ce45bf1b41f673691c989771052b04db2d803b6f0b"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def image_guard(raw):
    tree = ast.parse(raw)
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    found = []
    for node in main.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        if not isinstance(call.func, ast.Name) or call.func.id != "need" or not call.args:
            continue
        expression = call.args[0]
        if (isinstance(expression, ast.Compare) and isinstance(expression.left, ast.Subscript)
                and isinstance(expression.left.value, ast.Name)
                and expression.left.value.id == "build_binding"
                and isinstance(expression.left.slice, ast.Constant)
                and expression.left.slice.value == "functions"):
            found.append(node)
    need(len(found) == 1, "one actual complete main image guard")
    return found[0]


def run_guard(node, functions):
    tree = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    exec(compile(tree, "<entire-actual-comparison-main-image-guard>", "exec",
                 dont_inherit=True, optimize=0),
         {"build_binding": {"functions": functions}, "need": need})


def recipe_projection(row):
    result = copy.deepcopy(row)
    for side in ("left", "right"):
        for field in ("dtype", "width", "physical_hex"):
            del result[side][field]
    return result


def boundary_check(rows):
    words = [0,1,2,3,32767,32768,65535,65536,2147483646,2147483647,
             2147483648,2147483649,4294967295,4294967294,4294934528,
             4294934527,4294901760,4294901759]
    need(len(rows) == 3, "all three complete signed32 boundary ranks")
    expected = b"".join(word.to_bytes(4, "little") for word in words).hex()
    for rank, row in zip((2,5,64), rows):
        need(row["id"] == f"extra-signed32-cartesian-r{rank:02d}"
             and row["rank"] == rank and row["relation"] == "independent",
             "exact independent Cartesian boundary input")
        for side, shape in (("left", [1]*(rank-2)+[18,1]),
                            ("right", [1]*(rank-2)+[1,18])):
            desc = row[side]
            need(desc["dtype"] == 7 and desc["width"] == 4
                 and desc["shape"] == shape and desc["offset"] == 0
                 and desc["storage_elements"] == 18 and desc["physical_hex"] == expected,
                 "all eighteen exact signed32 raw words on each Cartesian side")
    return dict(ranks=[2,5,64], words=words, input_pairs_per_rank=324,
                comparison_values_per_rank=1944, actual_Torch_executed=False)


def check(inputs=None):
    need(__debug__, "unoptimized source preflight")
    parent_raw = PARENT_PREFLIGHT.read_bytes()
    need(hashlib.sha256(parent_raw).hexdigest() == PARENT_PREFLIGHT_SHA,
         "complete immutable original2444 source and population preflight")
    parent = load(PARENT_PREFLIGHT, "canonical2483_whole_original_comparison_preflight")
    parent_proof = parent.check(inputs)
    need(PARENT_PREFLIGHT.read_bytes() == parent_raw
         and parent_proof["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_I64_AND_INT32_COMPARISON_SOURCE"
         and parent_proof["complete_live_module_count"] == 26
         and parent_proof["source_entry_population_control_count"] == 8
         and parent_proof["complete_original_I64_cases"] == 2566
         and parent_proof["complete_Int32_cases"] == 2569
         and parent_proof["receiving_functions"] == 2487
         and not parent_proof["native_executed"] and not parent_proof["actual_Torch_executed"],
         "every original complete recipe, live entry, numerical source and source rejection gate")
    if inputs is not None:
        inputs.read(PARENT_PREFLIGHT, dict(sha256=PARENT_PREFLIGHT_SHA))
    source = load(HERE / "sources.py", "complete_comparison_sources")
    proof = source.check(inputs)
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    live = {}
    for folder, names in ((HERE, ledger["required_python"]),
                          (source.I64, ledger["required_I64_python"])):
        for name in names:
            tree = ast.parse((folder / name).read_bytes(), filename=str(folder / name))
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == "need"):
                    need(len(node.args) == 2 and not node.keywords,
                         "each complete assertion has its condition and required reason")
            module = load(folder / name, "comparison_source_" + folder.name + "_" + name[:-3])
            live[str((folder / name).relative_to(ROOT))] = source.live_code(module)
    old = load(ROOT / "tests/rankn_i64_compare/cases.py", "whole_original_I64_recipes")
    old_rows = old.cases()
    original = load(source.I64 / "cases.py", "whole_receiving_I64_recipes")
    current = load(HERE / "cases.py", "whole_signed32_comparison_recipes")
    rows64, rows32 = original.cases(), current.cases()
    need(len(old_rows) == len(rows64) == 2566 and old_rows == rows64
         and original.digest(rows64) == old.digest(old_rows),
         "all original I64 cases, actual order and complete operands unchanged")
    need(len(rows32) == len({row["id"] for row in rows32}) == 2569
         and [recipe_projection(row) for row in rows32[:2566]] ==
             [recipe_projection(row) for row in old_rows],
         "every original rank, shape, stride, offset, extent, alias relation and case remains")
    for row in rows32:
        for side in ("left", "right"):
            desc = row[side]
            need(desc["dtype"] == 7 and desc["width"] == 4
                 and len(bytes.fromhex(desc["physical_hex"])) == 4*desc["storage_elements"]
                 and 0 <= len(desc["shape"]) <= 64
                 and len(desc["shape"]) == len(desc["strides"]),
                 "complete signed32 physical extent and rank-N geometry")
    need(current.MIN == original.MIN == -(1 << 63)
         and current.MAX == original.MAX == (1 << 63)-1
         and current.MASK == original.MASK == (1 << 64)-1,
         "source geometry and wire words retain the complete signed64/unsigned64 range")
    boundary = boundary_check(rows32[2566:])
    expected_guard = ast.dump(image_guard((HERE / "qualify.py").read_bytes()), include_attributes=False)
    need(expected_guard == ast.dump(image_guard((source.I64 / "qualify.py").read_bytes()),
                                   include_attributes=False),
         "both complete physical native mains demand exactly the same current source")
    run_guard(image_guard((HERE / "qualify.py").read_bytes()), 2487)
    run_guard(image_guard((source.I64 / "qualify.py").read_bytes()), 2487)
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted altered comparison source or population: " + label)
    reject("old-I64-main-guard-on-current2487",
           lambda: run_guard(image_guard((ROOT / "tests/rankn_i64_compare/qualify.py").read_bytes()), 2487))
    reject("current-main-guard-on-old1421",
           lambda: run_guard(image_guard((HERE / "qualify.py").read_bytes()), 1421))
    reject("current-main-guard-on-frozen2483",
           lambda: run_guard(image_guard((HERE / "qualify.py").read_bytes()), 2483))
    item = ledger["Int32_files"]["base_cases.py"]
    original_raw = (ROOT / item["original_path"]).read_bytes()
    current_raw = (HERE / "base_cases.py").read_bytes()
    reject("unregistered-source-suffix",
           lambda: source.verify_derivation(original_raw, current_raw+b"\n", item))
    reject("wrong-signed32-storage-width",
           lambda: source.verify_derivation(original_raw, current_raw.replace(b'.to_bytes(4, "little")',
                                                                               b'.to_bytes(8, "little")'), item))
    reject("missing-Cartesian-rank", lambda: boundary_check(rows32[2566:-1]))
    altered = copy.deepcopy(rows32[2566:])
    altered[0]["left"]["physical_hex"] = "01" + altered[0]["left"]["physical_hex"][2:]
    reject("changed-Cartesian-boundary-word", lambda: boundary_check(altered))
    decoder = ledger["complete_decoder_inverses"][0]
    reject("wrong-Owner-dtype7-width",
           lambda: source.verify_derivation((ROOT / decoder["original_path"]).read_bytes(),
               (ROOT / decoder["path"]).read_bytes().replace(b"7: 4}", b"7: 8}"), decoder))
    need(len(rejected) == 8, "all seven original controls and the additional frozen2483 image rejection")
    predicates = load(source.PREDICATES, "comparison_stable_code_predicates")
    stable = predicates.code_reference_stability()
    constant_controls = predicates.code_constant_controls()
    patch_path = ROOT / "tools/current_runtime/rankn_int32_compare_v1/patch.py"
    patch = load(patch_path, "comparison_complete_native_source_proof")
    native = patch.check_sources()
    need(native["status"] == "PASS_COMPLETE_INT32_COMPARE_SOURCE_INVERSES"
         and native["rejected_source_control_count"] == 9
         and native["complete_prior_unary_source"]["rejected_source_control_count"] == 7
         and native["whole_original_function_inverses"] == 4
         and not native["native_executed"] and not native["actual_Torch_executed"],
         "all nine comparison and seven inherited actual source controls remain required")
    native_inputs = {}
    def retain(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "inputs" and isinstance(item, dict):
                    for path, fact in item.items():
                        raw = Path(path).read_bytes()
                        need(source.identity(raw) == fact, "entire retained native source dependency")
                        native_inputs[str(Path(path).resolve(strict=True))] = fact
                        if inputs is not None:
                            inputs.read(path, fact)
                else:
                    retain(item)
        elif isinstance(value, list):
            for item in value:
                retain(item)
    retain(native)
    need(source.check(inputs) == proof, "all complete numerical sources stable after every control")
    return dict(schema="heptatorch.scoped-complete2487.compare-complete-numerical-source-preflight.v1",
        status="PASS_COMPLETE_SCOPED2487_I64_AND_INT32_COMPARISON_SOURCE",
        complete_source_proof=proof, actual_live_code_census=live,
        complete_frozen2444_preflight=parent_proof["complete_frozen2444_preflight"],
        complete_frozen2483_preflight=parent_proof["complete_frozen2483_preflight"],
        complete_frozen_legacy2487_preflight=parent_proof,
        complete_original_preflight_source=dict(bytes=len(parent_raw), sha256=PARENT_PREFLIGHT_SHA),
        complete_live_module_count=len(live),
        complete_original_I64_recipe_digest=original.digest(rows64),
        complete_Int32_recipe_digest=current.digest(rows32),
        complete_original_I64_cases=2566, complete_original_I64_calls=15396,
        complete_Int32_cases=2569, complete_Int32_calls=15414,
        complete_signed32_Cartesian_boundaries=boundary,
        source_entry_population_controls=rejected, source_entry_population_control_count=8,
        actual_current_main_guards_executed=2, original_native_mains_executed=False,
        stable_CodeType_reference_control=stable, typed_constant_controls=constant_controls,
        complete_native_source_proof=native, complete_native_source_inputs=native_inputs,
        receiving_functions=2487, source_only=True, native_executed=False,
        actual_Torch_executed=False, original_I64_numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in (
        "status", "complete_live_module_count", "complete_original_I64_cases",
        "complete_Int32_cases", "source_entry_population_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
