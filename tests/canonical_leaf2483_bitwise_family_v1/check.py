#!/usr/bin/env python3
"""Admit every original bitwise gate and the complete canonical2483 receiving workflow."""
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
        "bytes": 14965,
        "sha256": "228fbe8376f4ace928e1d08fe37767134ed178368ea1bd4bee04674d044ab06b"
    },
    "derive.py": {
        "bytes": 4333,
        "sha256": "cade7f5f73f7d2d65e3856edfc58c00bf7a240fc817de18f7cf5e813dbfc8c08"
    },
    "run.py": {
        "bytes": 621,
        "sha256": "f4069e57ca0fc050f8c3ff6603e21e5ca74cd3a65adc543cfd03c6408627bb08"
    },
    "population.py": {
        "bytes": 8793,
        "sha256": "a0f38214f027272601b3eaa36e6b46419af5c9f15fe23b62a1c0d789eaee2c80"
    },
    "entry.py": {
        "bytes": 8861,
        "sha256": "1c9e912dd80e87e1be46670fccfc9ef26c6c2dc6abfde7a2ccf872efc4761689"
    },
    "verify.py": {
        "bytes": 22326,
        "sha256": "0ca3ad71c3883903e9690a3aee86815b99161cff3a87f96416f53f5ee22d5124"
    },
    "custody.py": {
        "bytes": 6203,
        "sha256": "b1628df4af6f32de400ecd2cf71ae8ca3f1b88c7729a499ae66a0684fb9bd3ed"
    },
    "transport.py": {
        "bytes": 24542,
        "sha256": "524cf4ebcd144be002395b8b87843ef863f238dfa12c8bb4ee3e732dddf47d4a"
    },
    "join.py": {
        "bytes": 19360,
        "sha256": "46c96fd3f2d5bce4406ff5df6196263f9e57db4328ba1de45466d40215dc024d"
    },
    "source-edits.json": {
        "bytes": 79621,
        "sha256": "a0fd56eaf6b1433cc685911557b4b1768ba4db5560b1078e4391e3923c8d5a97"
    }
}
PARENT_CHECK = ROOT / "tests/union2469_bitwise_qualification_v1/check.py"
PARENT_CHECK_SHA = "ce8873cde47c46239be3307bfe913941deaf5f75912f8e99594129a4b55f53bb"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-union2469-bitwise-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-bitwise-family.yml"
OLD_WORKFLOW_SHA = "fcaf6918341e5185ca6f27f3eab9f6feec5ced4d5c99e39ed9573caca41eac57"
COLD_WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-binary-family.yml"
COLD_IDENTITY = {"bytes":128117,"sha256":"0c47aec82c309d089bc4d30bcfee4aae98a9ac283f53c9656a2989e7a565dad7"}
OLD_ROOT = "hia-union2469-bitwise-family"
NEW_ROOT = "hia-canonical-leaf2483-bitwise-family"
CANONICAL_ROOT = "hia-canonical-leaf2483-binary-family"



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
    need(original_preflight["schema"] == "heptatorch.bitwise2469.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_BITWISE2469_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 10
         and original_preflight["bitwise_numerical_python_source_count"] == 19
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
    need(core["status"] == "PASS_COMPLETE_CANONICAL2483_BITWISE_NUMERICAL_SOURCES_ONLY"
         and core["complete_receiving_inverse_count"] == 20
         and encoded(core["complete_frozen2469_source_proof"]) ==
             encoded(original_preflight["complete_core_source_preflight"])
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
    need(wrapper["schema"] == "heptatorch.canonical-leaf2483.bitwise.complete-family-wrapper-inverses.v1"
         and set(wrapper["files"]) == {"derive.py", "run.py", "check.py", "sources.py", "population.py"},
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
         and workflow_ledger["schema"] == "heptatorch.canonical-leaf2483.bitwise.family-workflow-source-inverse.v1"
         and workflow_ledger["path"] == workflow_ledger["original_path"] ==
             OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_canonical2483_cold_workflow"] == COLD_IDENTITY
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and not workflow_ledger["original_run49818328009_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "all six bitwise jobs preserve the complete old workflow and require the current canonical cold source")
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    workflow_inverse["complete_global_literal_inverse"] = source.literal_inverse(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name, body in list(old_steps.items())[:8]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "entire original source/compiler admission step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(len(preserved) == 8 and preserved == workflow_ledger["complete_preserved2469_source_steps"],
         "all eight complete original source and compiler admission blocks")
    canonical_steps = steps(original_cold)
    current_cold = {}
    for name in (
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Admit every full canonical-leaf2483 source and both cold images without numerical qualification"):
        row = workflow_ledger["canonical_cold_step_derivations"][name]
        before, after = canonical_steps[name].encode(), current_steps[name].encode()
        old_source.verify_derivation(before, after, row)
        source.literal_inverse(before, after, row)
        current_cold[name] = identity(after)
    need(current_cold == workflow_ledger["complete_canonical2483_cold_steps"],
         "all current ancestor/source/independent two-cold predicates and original deadlines are unchanged")
    before_transport = (ROOT / "tests/union2469_bitwise_qualification_v1/transport.py").read_bytes()
    def whole_class(raw, name):
        lines = raw.splitlines(keepends=True)
        found = [node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef) and node.name == name]
        need(len(found) == 1, "one complete original transport stream class")
        node = found[0]
        return b"".join(lines[node.lineno - 1:node.end_lineno])
    stream = whole_class(before_transport, "WholeStream")
    need(stream == whole_class(physical["transport.py"], "WholeStream"),
         "the entire original WholeStream class remains byte-identical in addition to all its callable CodeTypes")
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
    return dict(schema="heptatorch.canonical-leaf2483.bitwise.family-source-preflight.v1",
        status="PASS_COMPLETE_CANONICAL2483_BITWISE_FAMILY_SOURCES_AND_WORKFLOW",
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
        complete_original2469_source_steps=preserved, complete_canonical2483_cold_steps=current_cold,
        complete_transport_WholeStream_class=identity(stream),
        original_run49818328009_reclassified=False, sources=inputs,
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
