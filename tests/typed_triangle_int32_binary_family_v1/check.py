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
        "bytes": 28918,
        "sha256": "42978fcf4f34299f330dc522edf92620f0f80d31b355794ebadbfd95b63c1744"
    },
    "sources.py": {
        "bytes": 13026,
        "sha256": "dfe1827b8db5cde1212f5f0e9633d468dd3e2a2e8a2039ea553efdb054c11b7b"
    },
    "derive.py": {
        "bytes": 4152,
        "sha256": "c8c011cf9271a5242b0369668be399e8e90ab1564eb40190fd0f28bf40bb1476"
    },
    "population.py": {
        "bytes": 2055,
        "sha256": "19880ab10bc2889926cee61ea2d051fe9b752636049d644dd6a62689b6fefacf"
    },
    "run.py": {
        "bytes": 628,
        "sha256": "bc8c6276129d0c9a38a15ccf3df34db558c62939a9b8b0fc5dee59a4f8266afc"
    },
    "verify.py": {
        "bytes": 24793,
        "sha256": "1429a268d834f8f3820d8192b58f742074dcf8c04b295c08bdb27952086c7c54"
    },
    "custody.py": {
        "bytes": 6170,
        "sha256": "5d589fb2e80790df6bb72ffe71d88506b07b1f8323baf2929f582d3616ed53cc"
    },
    "transport.py": {
        "bytes": 24508,
        "sha256": "77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"
    },
    "join.py": {
        "bytes": 18682,
        "sha256": "224f1ff3495151b50a1d767800876561f13400a5b4e66e5f2b6ed60e2724dc5f"
    }
}
PARENT_CHECK = ROOT / "tests/typed_triangle_int32_binary_qualification_v1/check.py"
PARENT_CHECK_SHA = "7eb18f71ce9f8711c386b96860321fa982aa3f3603c97893a7552742b07e9496"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-binary.yml"
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-binary-family.yml"
OLD_WORKFLOW_SHA = "99ce56a58ce8c0253997afbdbe43e07050704b4bbb74024eb0c7fba8675aad84"
OLD_ROOT = "hia-typed-triangle-int32-binary"
NEW_ROOT = "hia-typed-triangle-int32-binary-family"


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
    parent = load(PARENT_CHECK, "binary_family_whole_frozen_preflight", PARENT_CHECK_SHA)
    original_preflight = parent.check()
    need(original_preflight["schema"] == "heptatorch.binary2440.independent-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_BINARY2440_INDEPENDENT_SOURCE_PREFLIGHT"
         and original_preflight["own_python_source_count"] == 4
         and original_preflight["numerical_python_source_count"] == 20
         and original_preflight["total_new_python_source_count"] == 24
         and original_preflight["original_cold_workflow_assertions"] == 1420
         and original_preflight["complete_original_cold_workflow_inverse"]
         and not original_preflight["native_executed"]
         and not original_preflight["actual_Torch_executed"],
         "entire original twenty-four-source numerical and1420-assertion cold preflight still passes")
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
    need(len(first) == len(second) == 6 and not first & second
         and first | second == population.REQUIRED and len(population.REQUIRED) == 12
         and population_code["every_actual_population_callable_admitted"]
         and population.value.__file__ == str(ROOT / "tests/typed_triangle_int32_binary_v1/execute.py"),
         "two disjoint complete original six-stage populations retain original producer-relative paths")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_numerical_loop_byte_identical"]
         and proof["complete_original_numerical_loop"] == {
             "bytes": 11773, "sha256": "d7e24a643223c1e75b78c9d714e8a279b5efc5d0ac9ba47c8980010c686d9333"},
         "all numerical, geometry, huge-empty, resource and Owner statements in the original loop are byte-identical")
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
         and workflow_ledger["schema"] == "heptatorch.binary2440.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original1420_cold_assertions_preserved"]
         and workflow_ledger["original_two_family_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "complete old cancelled workflow is preserved by an explicit six-job successor inverse")
    old_source = load(PARENT_SOURCES, "binary_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name, body in list(old_steps.items())[:8]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "complete original cold/source step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_cold_steps"],
         "all eight original source, toolchain, two-cold and complete assertion blocks are bound")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 6,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES}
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
    return dict(schema="heptatorch.binary2440.family-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2440_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=9,
        original_numerical_python_source_count=24, all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original1420_cold_steps=preserved, sources=inputs,
        each_original_family_selected_without_modifying_numeric_loop=True,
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
