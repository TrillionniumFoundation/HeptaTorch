#!/usr/bin/env python3
"""Admit complete bitwise producers, original custody and the whole2469 cold workflow."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OWN_PYTHON = set(["sources.py","derive.py","run.py","population.py","entry.py","verify.py","custody.py","transport.py","join.py","check.py"])
PINS = {
    "sources.py": {
        "bytes": 14927,
        "sha256": "32e1038cd73e1a134d504f689ad2bc7d01964a4885e83849ba27c2ad965e4da7"
    },
    "derive.py": {
        "bytes": 4309,
        "sha256": "e31c414de20f3773484b0a8324d5048142c153e4c6ac9d5dda37c59a5b413cbf"
    },
    "run.py": {
        "bytes": 621,
        "sha256": "371bbde9db05586193df9a761d0cc5b1b2bde63a8feab23dc944c6d967418743"
    },
    "population.py": {
        "bytes": 8725,
        "sha256": "85326a20f19bdf140e670f23d712f4740baa5f693d8f3c49579079986537e4d5"
    },
    "entry.py": {
        "bytes": 8821,
        "sha256": "79aa8ec71c265ddbc407cd514557a3774d4e98a924e8ccddb7696e6bb3985582"
    },
    "verify.py": {
        "bytes": 22329,
        "sha256": "98d306306c205291f25bed7a956251895086c3b383424c8b3a396253dac4ab3d"
    },
    "custody.py": {
        "bytes": 6173,
        "sha256": "ea34e48bb8c8eaa110c53f75b2c3048dca1d80c120968433e5ce5b1584a78eb4"
    },
    "transport.py": {
        "bytes": 24512,
        "sha256": "b6f700ebb57b394d436691c6785e9c513ce484113be3cf2a961a4bf59114e727"
    },
    "join.py": {
        "bytes": 18357,
        "sha256": "8861277aa18ff05677fb46bdabcb3fd18f7f1598bbe3ccf7f94c5aa9028da606"
    },
    "source-edits.json": {
        "bytes": 71446,
        "sha256": "634bf41b1f2e33f3583a2e961ecbbb20227a13cad138edb4ba08e6335a21c2f9"
    }
}
PARENT_CHECK = ROOT / "tests/typed_triangle_int32_binary_family_v1/check.py"
PARENT_CHECK_SHA = "52962c19b382f3111d3eb2dadd3018987e87c244e470db2039bac95f77ae320e"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-binary-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-union2469-bitwise-family.yml"
OLD_WORKFLOW_SHA = "48aa1a829484c00d1f88398cfabdcbe9dab3e7cc32b30e70408f4d719b0a57a7"
COLD_WORKFLOW = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-ieee-compare-bitwise.yml"
COLD_IDENTITY = {"bytes":349967,"sha256":"cdbb3ff3f03198e07f80824bcedbbc8eb5c7fe693ad4538a18ef85b724da6885"}
OLD_ROOT = "hia-nested-options-int32-public-ad-direct-ieee-compare-bitwise"
NEW_ROOT = "hia-union2469-bitwise-family"



def need(ok, reason):
    if not ok:
        raise AssertionError("complete selected-family preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "entire fixed physical module")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "entire module unchanged during actual import")
    return module


def steps(raw):
    text = raw.decode("utf-8")
    matches = list(re.finditer(r"(?m)^      - name: (.+)\n", text))
    answer = {}
    for index, item in enumerate(matches):
        name = item.group(1)
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        need(name not in answer, "unique complete workflow step name")
        answer[name] = text[item.start():end]
    return answer


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "all static source checks use unoptimized Python -I -S -B")
    need({path.name for path in HERE.glob("*.py")} == OWN_PYTHON,
         "all ten complete new bitwise family Python producers, without uncensused files")
    physical = {name: (HERE / name).read_bytes() for name in sorted(OWN_PYTHON)}
    for name, raw in physical.items():
        ast.parse(raw, filename=str(HERE / name))
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    for name, fact in PINS.items():
        need(identity((HERE / name).read_bytes()) == fact,
             "every entire fixed family source has its exact bytes and SHA: " + name)
    parent = load(PARENT_CHECK, "binary_family_whole_frozen_preflight", PARENT_CHECK_SHA)
    original_preflight = parent.check()
    need(original_preflight["schema"] == "heptatorch.binary2440.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_BINARY2440_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 24
         and original_preflight["all19_live_CodeType_fields_required"]
         and original_preflight["original56MiB_and_native_deadlines_unchanged"]
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "all complete original family source, typed code and cancelled-workflow custody remains")
    source = load(HERE / "sources.py", "binary_family_full_source", PINS["sources.py"]["sha256"])
    originals, current, proof = source.derive()
    ledger_raw = (HERE / "source-edits.json").read_bytes()
    ledger = json.loads(ledger_raw)
    constructor = load(HERE / "derive.py", "binary_family_actual_deriver", PINS["derive.py"]["sha256"])
    original_driver, derived_driver, driver_proof = constructor.derive()
    driver, actual_proof = constructor.module(HERE / "run.py")
    need(original_driver == originals["driver"] and derived_driver == current["driver"]
         and actual_proof == driver_proof and driver_proof["complete_entire_source_inverse"] == proof,
         "actual complete inherited coordinator is exactly the whole admitted selected-family program")
    driver_code = source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME)
    population = load(HERE / "population.py", "binary_family_actual_population", PINS["population.py"]["sha256"])
    population_code = population.census()
    first, second = population.family_required("int32"), population.family_required("i64")
    core = proof["complete_original_bitwise_numeric_source_proof"]
    need(len(first) == len(second) == 3 and not first & second
         and first | second == population.REQUIRED and len(population.REQUIRED) == 6
         and population_code["all19_CodeType_fields_equal"]
         and population_code["all_typed_constant_bits_preserved"]
         and population.source_check() == core,
         "two disjoint complete bitwise2559 families use their whole original numerical producers")
    need(core["status"] == "PASS_COMPLETE2469_BITWISE_NUMERICAL_SOURCES_ONLY"
         and core["complete_python_sources"] == 19 and len(core["complete_original_source_inverses"]) == 18
         and core["complete_source_rejection_count"] == 49
         and core["original_56MiB_native_resource_limit_unchanged"]
         and not core["native_executed"] and not core["actual_Torch_executed"],
         "all19 bitwise producers, eighteen complete inverses and49 original source controls")
    modules = {"sources.py": source, "derive.py": constructor, "population.py": population}
    actual_codes = {}
    for name in sorted(OWN_PYTHON - {"run.py", "check.py"}):
        module = modules.get(name)
        if module is None:
            module = load(HERE / name, "binary_family_actual_" + name[:-3])
            modules[name] = module
        actual_codes[name] = source.live_code(module, physical[name], str(HERE / name))
    launcher = load(HERE / "run.py", "binary_family_actual_entry")
    need(source.live_code(launcher.helper, physical["derive.py"], str(HERE / "derive.py"))
         == actual_codes["derive.py"],
         "actual physical launcher executes the complete admitted constructor")
    self_module = types.SimpleNamespace(**globals())
    actual_codes["check.py"] = source.live_code(self_module, physical["check.py"], str(HERE / "check.py"))
    source_controls = []
    for name, item in ledger["files"].items():
        for kind in ("entire-original-byte", "entire-derived-identity", "missing-edit-context"):
            damaged = copy.deepcopy(item)
            before = originals[name]
            if kind == "entire-original-byte":
                before += b"\n"
            elif kind == "entire-derived-identity":
                damaged["derived"]["sha256"] = "0" * 64
            else:
                damaged["edits"][0]["before"] += "__missing_complete_source_context__"
            try:
                source.apply(before, damaged)
            except (AssertionError, ValueError, KeyError, SyntaxError):
                source_controls.append(name + ":" + kind)
            else:
                raise AssertionError("changed complete family source admitted: " + name + ":" + kind)
    need(len(source_controls) == len(set(source_controls)) == 18,
         "all complete producer inverse boundaries reject all three real corruptions")
    prototype = (lambda: None).__code__
    def constant_code(value):
        return source.code_record(prototype.replace(co_consts=(None, value)))
    nan_left = struct.unpack(">d", bytes.fromhex("7ff8000000000001"))[0]
    nan_right = struct.unpack(">d", bytes.fromhex("7ff8000000000002"))[0]
    constant_controls = []
    for label, left, right in (
            ("boolean-versus-integer", True, 1),
            ("adjacent-wide-integers", (1 << 63) - 1, (1 << 63) - 2),
            ("signed-zero-bits", 0.0, -0.0),
            ("distinct-NaN-payload-bits", nan_left, nan_right)):
        need(constant_code(left) != constant_code(right),
             "actual all19-field typed-constant census rejects: " + label)
        constant_controls.append(label)
    old_source = load(PARENT_SOURCES, "bitwise_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    wrapper_path = HERE / "wrapper-edits.json"
    wrapper = json.loads(wrapper_path.read_bytes())
    need(wrapper["schema"] == "heptatorch.bitwise2469.complete-family-wrapper-inverses.v1"
         and set(wrapper["files"]) == {"derive.py", "run.py", "check.py"},
         "entire old source constructor, actual wrapper and complete source gate remain inverse-preserved")
    wrapper_proofs = {}
    for name, row in wrapper["files"].items():
        old = (ROOT / row["original_path"]).read_bytes()
        wrapper_proofs[name] = old_source.verify_derivation(old, physical[name], row)
        wrapper_proofs[name]["complete_global_literal_inverse"] = source.literal_inverse(old, physical[name], row)
        before, after = source.definitions(old), source.definitions(physical[name])
        for callable_name in row["preserved_complete_functions"]:
            need(before[callable_name] == after[callable_name],
                 "complete unchanged wrapper/source-reader helper: " + callable_name)
    workflow_ledger_path = HERE / "workflow-edits.json"
    workflow_ledger_raw = workflow_ledger_path.read_bytes()
    workflow_ledger = json.loads(workflow_ledger_raw)
    old_workflow, workflow = OLD_WORKFLOW.read_bytes(), WORKFLOW.read_bytes()
    original_cold = COLD_WORKFLOW.read_bytes()
    need(identity(old_workflow)["sha256"] == OLD_WORKFLOW_SHA and identity(original_cold) == COLD_IDENTITY
         and workflow_ledger["schema"] == "heptatorch.bitwise2469.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete2469_cold_workflow"] == COLD_IDENTITY
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "six complete bitwise jobs preserve the original workflow and exact2469 cold source")
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    workflow_inverse["complete_global_literal_inverse"] = source.literal_inverse(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(original_cold), steps(workflow)
    preserved = {}
    for name, body in list(old_steps.items())[:13]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        if name == "Check out the complete source constructors and inherited qualification code":
            expected = expected.replace("            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n",
                "            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n"
                "            reports/rankn_i64_empty_contract_diagnostic_v1\n")
        need(name in current_steps and current_steps[name] == expected,
             "complete original2469 cold/source step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(len(preserved) == 13 and preserved == workflow_ledger["complete_preserved2469_cold_steps"],
         "all thirteen whole source, toolchain, cold and current-image predicate blocks are bound")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 6,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "wrapper-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, COLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES}
    path_set |= {Path(path) for path in proof["complete_inputs"]}
    path_set |= {Path(path) for path in original_preflight["sources"]}
    inputs = {str(path.resolve(strict=True)): identity(path.read_bytes()) for path in sorted(path_set)}
    need(constructor.derive() == (original_driver, derived_driver, driver_proof)
         and source.derive() == (originals, current, proof)
         and population.census() == population_code,
         "every entire producer and actual family population callable remains unchanged")
    for name, module in modules.items():
        need(source.live_code(module, physical[name], str(HERE / name)) == actual_codes[name],
             "actual physical family callable remains unchanged through preflight: " + name)
    need(source.live_code(self_module, physical["check.py"], str(HERE / "check.py"))
         == actual_codes["check.py"]
         and source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME) == driver_code
         and all(identity(Path(path).read_bytes()) == fact for path, fact in inputs.items()),
         "all complete source and actual recursive CodeType inputs remain stable")
    return dict(schema="heptatorch.bitwise2469.family-source-preflight.v1",
        status="PASS_COMPLETE_BITWISE2469_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        complete_core_source_preflight=core, complete_wrapper_source_inverses=wrapper_proofs,
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=10,
        bitwise_numerical_python_source_count=19, complete_bitwise_original_source_inverses=18,
        complete_bitwise_source_controls=49,
        original_numerical_python_source_count=24, all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original2469_cold_steps=preserved, sources=inputs,
        full_original_I64_and_new_Int32_bitwise_populations_per_dtype=2559,
        original_bitwise_calls_per_dtype=7677, actual_native_children_per_dtype=82,
        historical_and_restored_physical_custody_not_conflated=True,
        original56MiB_and_native_deadlines_unchanged=True,
        original_cancelled_two_family_workflow_preserved=True,
        numerical_qualification_transferred=False, native_executed=False,
        actual_Torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "status", "own_python_source_count", "original_numerical_python_source_count",
        "all19_live_CodeType_fields_required", "native_executed", "actual_Torch_executed")},
        sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
