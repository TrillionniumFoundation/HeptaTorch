#!/usr/bin/env python3
"""Admit complete family sources, actual callables and the whole frozen workflow."""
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
OWN_PYTHON = {"sources.py", "derive.py", "run.py", "population.py", "verify.py",
              "custody.py", "transport.py", "join.py", "check.py"}
PINS = {
    "source-edits.json": {
        "bytes": 69801,
        "sha256": "9893545b0c4a616b16863ac1c8de8b1b025df7fc26081daad5efcdf81eeaa7f4"
    },
    "support-edits.json": {
        "bytes": 75762,
        "sha256": "92d248969716836aad8dc807c80ea089e26acd8fc11a3567b0d221058400b2ea"
    },
    "sources.py": {
        "bytes": 17059,
        "sha256": "27ade236118cf8e3e441f228c8dabe2a710a3654395357a7e2383def0a6a408c"
    },
    "derive.py": {
        "bytes": 4271,
        "sha256": "6eefbabaf7ddbb543e41d5e113c74ae0d15ff4e19c02544ff47e4dceabe82bd3"
    },
    "population.py": {
        "bytes": 2148,
        "sha256": "72b0ac2b6ffdaba12ccb66f135409e4e4d1eb91d49cdd8dcc9aaa3d3e464453a"
    },
    "run.py": {
        "bytes": 634,
        "sha256": "4683a022620617f327dad0e63f2f91781953d522e90b1ee73c1e971763eb1ab0"
    },
    "verify.py": {
        "bytes": 39749,
        "sha256": "b302dbc2d6c5777cb51f626d23c5a9718899ef7f8d4907aae74cef064676c8dc"
    },
    "custody.py": {
        "bytes": 6182,
        "sha256": "c6108d796460ddf86a813a7e80b5f16d15b2a710785051dbc4939b30be6bb18f"
    },
    "transport.py": {
        "bytes": 24546,
        "sha256": "92469f6b5877cdb14943d8c6f531c61d3feee53fec49f307c22bf2ceecd70150"
    },
    "join.py": {
        "bytes": 23210,
        "sha256": "c71859afd0da8551a4953273f148b034e1258ac900960d79575359d7e5024ed7"
    }
}
PARENT_CHECK = ROOT / "tests/typed_triangle_int32_reduction_qualification_v1/check.py"
PARENT_CHECK_SHA = "c1b954dfbc638ed7b232f2c2642a751844e6139cbaddafc6e9a80ad1f55fb5f8"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py"
PARENT_SOURCES_SHA = "b7e31b58b12b693ebe761c29c45343cfeaa440b2fe79065f44b38706be9d7d13"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-reduction2440.yml"
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-reduction-family.yml"
OLD_WORKFLOW_SHA = "681c566f928d2b8f32583699018303a10b76dbc7e90771f6087c7c0d1e1f1a6a"
OLD_ROOT = "hia-typed-triangle-int32-reduction2440"
NEW_ROOT = "hia-typed-triangle-int32-reduction-family"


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
         "all nine complete new family Python producers, without uncensused files")
    physical = {name: (HERE / name).read_bytes() for name in sorted(OWN_PYTHON)}
    for name, raw in physical.items():
        ast.parse(raw, filename=str(HERE / name))
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    for name, fact in PINS.items():
        need(identity((HERE / name).read_bytes()) == fact,
             "every entire fixed family source has its exact bytes and SHA: " + name)
    parent = load(PARENT_CHECK, "reduction_family_whole_frozen_preflight", PARENT_CHECK_SHA)
    original_preflight = parent.check()
    need(original_preflight["schema"] == "heptatorch.reduction2440.independent-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_REDUCTION2440_INDEPENDENT_SOURCE_PREFLIGHT"
         and original_preflight["own_python_source_count"] == 4
         and original_preflight["numerical_python_source_count"] == 22
         and original_preflight["total_new_python_source_count"] == 26
         and len(original_preflight["source_controls_rejected"]) == 11
         and original_preflight["host_budget_control_count"] == 5
         and len(original_preflight["host_budget_control_records"]) == 4
         and not original_preflight["host_budget_controls_executed_native"]
         and not original_preflight["native_executed"]
         and not original_preflight["actual_Torch_executed"],
         "the whole original four-plus-twenty-two-source preflight retains all eleven source and five host-budget controls")
    source = load(HERE / "sources.py", "reduction_family_full_source", PINS["sources.py"]["sha256"])
    originals, current, proof = source.derive()
    ledger_raw = (HERE / "source-edits.json").read_bytes()
    ledger = json.loads(ledger_raw)
    constructor = load(HERE / "derive.py", "reduction_family_actual_deriver", PINS["derive.py"]["sha256"])
    original_driver, derived_driver, driver_proof = constructor.derive()
    driver, actual_proof = constructor.module(HERE / "run.py")
    need(original_driver == originals["driver"] and derived_driver == current["driver"]
         and actual_proof == driver_proof and driver_proof["complete_entire_source_inverse"] == proof,
         "actual complete inherited coordinator is exactly the whole admitted selected-family program")
    driver_code = source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME)
    population = load(HERE / "population.py", "reduction_family_actual_population", PINS["population.py"]["sha256"])
    population_code = population.census()
    families = ("all","dim","multi","int32")
    family_stages = {name: population.family_required(name) for name in families}
    family_counts = {name: population.family_counts(name) for name in families}
    combined = set().union(*family_stages.values())
    need([len(family_stages[name]) for name in families] == [3,5,5,5]
         and sum(len(value) for value in family_stages.values()) == len(combined) == 18
         and combined == population.REQUIRED
         and encoded(family_counts) == encoded(ledger["original_per_family_counts"])
         and population_code["every_actual_population_callable_admitted"]
         and population.value.__file__ == str(ROOT / "tests/typed_triangle_int32_reduction_v1/execute.py"),
         "four disjoint complete original families retain every stage and original producer-relative path")
    numerical = population.source_check()
    need(encoded(numerical) == encoded(original_preflight["numerical_source_preflight"])
         and numerical["source_proof"]["complete_python_sources"] == 22,
         "population source_check returns the whole original numerical preflight without replacing its scope")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_I64_numerical_loop_byte_identical"]
         and proof["complete_original_I64_numerical_loop"] == {
             "bytes":9680,"sha256":"377ee5879ad5505653c40d0e33145f4ca19f295be1d75c1dcb61562b6352cd21"}
         and source.int32_body(originals["population"], False) == source.int32_body(current["population"], True)
         and proof["entire_original_Int32_block_only_four_space_guard"]
         and proof["complete_original_Int32_numerical_block"] == {
             "bytes":5500,"sha256":"729dc84c2d2ff279acd78b60b8dff360327320152f7199ad8d804c58038e66d9"},
         "every original I64 statement and the complete Int32 block retain all numeric, Owner, refusal and recovery predicates")
    support_raw = (HERE / "support-edits.json").read_bytes()
    support_ledger = json.loads(support_raw)
    need(support_ledger["schema"] == "heptatorch.reduction2440.complete-inherited-support-inverses.v1"
         and set(support_ledger["files"]) == {"sources.py","derive.py","population.py","run.py","custody.py","transport.py","join.py"},
         "all seven complete inherited constructor and support producers have whole-source inverses")
    support_facts = {}
    support_paths = set()
    for name, item in support_ledger["files"].items():
        path = ROOT / item["original_path"]
        original_support = path.read_bytes()
        receiving_support, preserved_support = source.apply(original_support, item)
        need(receiving_support == physical[name],
             "the entire actual support producer equals its exact admitted derivation: " + name)
        before_lines = original_support.splitlines(keepends=True)
        after_lines = receiving_support.splitlines(keepends=True)
        before_classes = {node.name: b"".join(before_lines[node.lineno - 1:node.end_lineno])
                          for node in ast.walk(ast.parse(original_support)) if isinstance(node, ast.ClassDef)}
        after_classes = {node.name: b"".join(after_lines[node.lineno - 1:node.end_lineno])
                         for node in ast.walk(ast.parse(receiving_support)) if isinstance(node, ast.ClassDef)}
        preserved_classes = {}
        for class_name in item.get("preserved_complete_classes", []):
            need(class_name in before_classes and before_classes[class_name] == after_classes.get(class_name),
                 "entire original class and every method preserved: " + name + ":" + class_name)
            preserved_classes[class_name] = identity(before_classes[class_name])
        support_paths.add(path)
        support_facts[name] = dict(original=item["original"],derived=item["derived"],
            preserved_complete_functions=preserved_support, preserved_complete_classes=preserved_classes,
            complete_original_source_inverse=True, complete_global_literal_inverse=True)
    need(len(support_facts["transport.py"]["preserved_complete_functions"]) == 17
         and set(support_facts["transport.py"]["preserved_complete_classes"]) == {"WholeStream"},
         "all seventeen complete transport functions and the whole class are checked separately")
    modules = {"sources.py": source, "derive.py": constructor, "population.py": population}
    actual_codes = {}
    for name in sorted(OWN_PYTHON - {"run.py", "check.py"}):
        module = modules.get(name)
        if module is None:
            module = load(HERE / name, "reduction_family_actual_" + name[:-3])
            modules[name] = module
        actual_codes[name] = source.live_code(module, physical[name], str(HERE / name))
    launcher = load(HERE / "run.py", "reduction_family_actual_entry")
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
    need(len(source_controls) == len(set(source_controls)) == 9,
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
    workflow_ledger_path = HERE / "workflow-edits.json"
    workflow_ledger_raw = workflow_ledger_path.read_bytes()
    workflow_ledger = json.loads(workflow_ledger_raw)
    old_workflow, workflow = OLD_WORKFLOW.read_bytes(), WORKFLOW.read_bytes()
    need(identity(old_workflow) == dict(bytes=215506,sha256=OLD_WORKFLOW_SHA)
         and workflow_ledger["schema"] == "heptatorch.reduction2440.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_cold_assertions_preserved"]
         and workflow_ledger["original_reduction_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-all", "produce-dim", "produce-multi", "produce-int32",
              "read-all", "read-dim", "read-multi", "read-int32", "join"],
         "complete old cancelled workflow is preserved by an explicit ten-job successor inverse")
    old_source = load(PARENT_SOURCES, "reduction_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    source.global_inverse(old_workflow, workflow, workflow_ledger["edits"])
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name, body in list(old_steps.items())[:8]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "complete original cold/source step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_cold_steps"],
         "all eight original source, toolchain, two-cold and complete assertion blocks are bound")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 10,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "support-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES} | support_paths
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
    return dict(schema="heptatorch.reduction2440.family-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION2440_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=9,
        original_coordinator_python_source_count=4, original_numerical_python_source_count=22,
        original_parent_python_source_count=26, original_source_control_count=11,
        original_host_budget_control_count=5, complete_original_numerical_source_preflight=numerical,
        original_family_stage_counts={name:len(family_stages[name]) for name in families},
        original_per_family_counts=family_counts, all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original_cold_steps=preserved, sources=inputs,
        complete_inherited_support_inverses=support_facts,
        each_original_family_selected_without_modifying_numeric_predicates=True,
        whole_I64_loop_byte_identical=True, whole_Int32_block_only_four_space_guard=True,
        complete_forward_positional_and_global_inverses=True,
        historical_and_restored_physical_custody_not_conflated=True,
        original_resource_limits_and_native_deadlines_unchanged=True,
        original5400_and14400_host_budgets_preserved=True,
        original_cancelled_eighteen_stage_workflow_preserved=True,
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
