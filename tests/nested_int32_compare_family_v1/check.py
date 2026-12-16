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
        "bytes": 26547,
        "sha256": "c65565287cafa4458a7b8344a97e2ee32f0aa65389cb504837a93cf051d6a27d"
    },
    "support-edits.json": {
        "bytes": 19066,
        "sha256": "bbc090e10b70f3dbd39787ae9519b642059733f24c52f93ac522de1cc0b13a95"
    },
    "sources.py": {
        "bytes": 13344,
        "sha256": "de45d969071d98d190341700fbfaddf306727d50d6bf0b147a4ae455d5e3440b"
    },
    "derive.py": {
        "bytes": 4152,
        "sha256": "df00ec5dc337547cde0088128f81e72911df4fa25c932bffcabb672e18373a17"
    },
    "population.py": {
        "bytes": 2055,
        "sha256": "0b8388900e998b6f8c35fa10a7b803a50f4f5412adb27c5a8090f0495b1c68a2"
    },
    "run.py": {
        "bytes": 633,
        "sha256": "7daa7f159732f03de041c047c48840f2c56d66ca400813a28f6bb64570101570"
    },
    "verify.py": {
        "bytes": 24041,
        "sha256": "8ebf223ba54c1d7231a26e7edd0971a4dfc3bc6885f4557b910b36dddc54058d"
    },
    "custody.py": {
        "bytes": 6180,
        "sha256": "f06868e1cb1291d802c1ab555eee16cd8a8b6342f0a10c8f7598313b2069ddb0"
    },
    "transport.py": {
        "bytes": 24522,
        "sha256": "7cb29b1c919c9afc05209ab40bf3ce624e6eeb21c3fa4e249bacea956ed92eaf"
    },
    "join.py": {
        "bytes": 18558,
        "sha256": "80604ccef2255a193d36dacd36f7ab09ec20603f87749c49f456731b9ccf5743"
    }
}
PARENT_CHECK = ROOT / "tests/nested_int32_compare_qualification_v1/check.py"
PARENT_CHECK_SHA = "1d18547d0fa41089e79c0e1562256fb98c3cf25bf8d1053c82d2bd3b9da56af0"
PARENT_SOURCES = ROOT / "tests/rankn_int32_compare_v1/sources.py"
PARENT_SOURCES_SHA = "789370ff614bd85ebb0122fa09bb47f6247f0c1254d0e7e3f01bc9090c5067b3"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-int32-compare2444.yml"
WORKFLOW = ROOT / ".github/workflows/hia-nested-int32-compare-family.yml"
OLD_WORKFLOW_SHA = "82b0f98904f7160d0da3b9f6c1a9b4a0d315b88259fd82c6f27465c64591f949"
OLD_ROOT = "hia-nested-options-int32-compare"
NEW_ROOT = "hia-nested-int32-compare-family"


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
    parent = load(PARENT_CHECK, "comparison_family_whole_frozen_preflight", PARENT_CHECK_SHA)
    original_preflight = parent.check()
    need(original_preflight["schema"] == "heptatorch.compare2444.independent-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_COMPARISON2444_INDEPENDENT_SOURCE_PREFLIGHT"
         and original_preflight["own_python_source_count"] == 4
         and original_preflight["numerical_python_source_count"] == 26
         and original_preflight["total_new_python_source_count"] == 30
         and original_preflight["source_control_count"] == 13
         and original_preflight["complete_current_launcher_positive_checked"]
         and not original_preflight["native_executed"]
         and not original_preflight["actual_Torch_executed"],
         "the entire original thirty-source comparison preflight and full workflow inverse still pass")
    source = load(HERE / "sources.py", "comparison_family_full_source", PINS["sources.py"]["sha256"])
    originals, current, proof = source.derive()
    ledger_raw = (HERE / "source-edits.json").read_bytes()
    ledger = json.loads(ledger_raw)
    constructor = load(HERE / "derive.py", "comparison_family_actual_deriver", PINS["derive.py"]["sha256"])
    original_driver, derived_driver, driver_proof = constructor.derive()
    driver, actual_proof = constructor.module(HERE / "run.py")
    need(original_driver == originals["driver"] and derived_driver == current["driver"]
         and actual_proof == driver_proof and driver_proof["complete_entire_source_inverse"] == proof,
         "actual complete inherited coordinator is exactly the whole admitted selected-family program")
    driver_code = source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME)
    population = load(HERE / "population.py", "comparison_family_actual_population", PINS["population.py"]["sha256"])
    population_code = population.census()
    first, second = population.family_required("int32"), population.family_required("i64")
    need(len(first) == len(second) == 6 and not first & second
         and first | second == population.REQUIRED and len(population.REQUIRED) == 12
         and population_code["every_actual_population_callable_admitted"]
         and population.value.__file__ == str(ROOT / "tests/rankn_int32_compare_v1/execute.py"),
         "two disjoint complete original six-stage populations retain original producer-relative paths")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_numerical_loop_byte_identical"]
         and proof["complete_original_numerical_loop"] == {
             "bytes": 13454, "sha256": "3576e08cd4a80efa67c3ce284a2f972d3b242b4bfca804d2c170a5a832ca902d"},
         "all original comparison, Bool-layout, raw-frame, mutation, resource and Owner loop statements are byte-identical")
    support_raw = (HERE / "support-edits.json").read_bytes()
    support_ledger = json.loads(support_raw)
    need(support_ledger["schema"] == "heptatorch.compare2444.complete-inherited-support-inverses.v1"
         and set(support_ledger["files"]) == {"derive.py","population.py","run.py","custody.py","transport.py","join.py"},
         "all six complete inherited support producers have explicit whole-source inverses")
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
            complete_original_source_inverse=True)
    modules = {"sources.py": source, "derive.py": constructor, "population.py": population}
    actual_codes = {}
    for name in sorted(OWN_PYTHON - {"run.py", "check.py"}):
        module = modules.get(name)
        if module is None:
            module = load(HERE / name, "comparison_family_actual_" + name[:-3])
            modules[name] = module
        actual_codes[name] = source.live_code(module, physical[name], str(HERE / name))
    launcher = load(HERE / "run.py", "comparison_family_actual_entry")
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
    need(identity(old_workflow)["sha256"] == OLD_WORKFLOW_SHA
         and workflow_ledger["schema"] == "heptatorch.compare2444.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_cold_assertions_preserved"]
         and workflow_ledger["original_two_family_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "complete old cancelled workflow is preserved by an explicit six-job successor inverse")
    old_source = load(PARENT_SOURCES, "comparison_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name, body in list(old_steps.items())[:9]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "complete original cold/source step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_cold_steps"],
         "all nine original source, toolchain, two-cold and complete assertion blocks are bound")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 6,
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
    return dict(schema="heptatorch.compare2444.family-source-preflight.v1",
        status="PASS_COMPLETE_COMPARISON2444_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=9,
        original_numerical_python_source_count=30, all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original_cold_steps=preserved, sources=inputs,
        complete_inherited_support_inverses=support_facts,
        each_original_family_selected_without_modifying_numeric_loop=True,
        historical_and_restored_physical_custody_not_conflated=True,
        original24MiB_and_native_deadlines_unchanged=True,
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
