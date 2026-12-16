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
    "custody.py": {
        "bytes": 6170,
        "sha256": "4e632097f52001ed8780a4cf54a0d60a297ccf4b5193c5ee835d6b4892ca4033"
    },
    "derive.py": {
        "bytes": 4136,
        "sha256": "263f75d316485ce197db3c6c4b15391e2e6bc6ccf91aa26ca7edf631ea39855a"
    },
    "join.py": {
        "bytes": 19894,
        "sha256": "0d34402f8a04e1d393565fc3769eec7e9605f7fb23583cf0a3fb04b0a15a47de"
    },
    "population.py": {
        "bytes": 2185,
        "sha256": "bf0e677fdf5debdcefd5769417a6857c454c341ac0c54c5c2b8cab6deb61b2fa"
    },
    "run.py": {
        "bytes": 628,
        "sha256": "5531e5e1eb1256fac9a34919c01e788fd272dbc2c603f608e39d628c61434599"
    },
    "source-edits.json": {
        "bytes": 15344,
        "sha256": "713dc56ddea5557b8edab38f973a69fa455bf88668d601f1f6391979ea087788"
    },
    "sources.py": {
        "bytes": 15517,
        "sha256": "2324d2e3612e165f78a3c9781c2c46b28c07db368375a13eae201cf8b0eba81b"
    },
    "transport.py": {
        "bytes": 24508,
        "sha256": "5dbb0cb2d55e53b8a6b67d3460da6207aaf0b1338856ef8589a3dbdfad7a0620"
    },
    "verify.py": {
        "bytes": 24779,
        "sha256": "a7139e125b346aa126797c64e723fce7b006b86e7d34b3a53b0f11dc64e655d7"
    }
}
CORE_PINS = {
    "tests/canonical_leaf2483_binary_v1/README.md": {
        "bytes": 3305,
        "sha256": "d61de01ca2f77c26f643e26360e29d9e9b1a9fda9612badc1c2e956f92e49295"
    },
    "tests/canonical_leaf2483_binary_v1/base_cases.py": {
        "bytes": 5416,
        "sha256": "7d9569795528ffde7e83c814f98a81646dac258742497252bd388a26a481776a"
    },
    "tests/canonical_leaf2483_binary_v1/binding.py": {
        "bytes": 36510,
        "sha256": "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
    },
    "tests/canonical_leaf2483_binary_v1/build_binding.py": {
        "bytes": 5134,
        "sha256": "0ff5446eed7e0f6cdf23d6831caed23a656ff9ed42ab9d3a95d51ab602d2e649"
    },
    "tests/canonical_leaf2483_binary_v1/cases.py": {
        "bytes": 4819,
        "sha256": "c47fcb936e4b6d011c58aefe131fe9f5a3a33c2eaea848acbf9283e93a5bb623"
    },
    "tests/canonical_leaf2483_binary_v1/collect_huge_empty_reference.py": {
        "bytes": 2496,
        "sha256": "12bb328683b4bd53378c4d45ba06b2fea662ee335dd80411882d8509ec3c93b9"
    },
    "tests/canonical_leaf2483_binary_v1/collect_reference.py": {
        "bytes": 2489,
        "sha256": "37a0693539d7a94d14b271c4079e083a4b4d20afda33d74ee35c27fa599d25da"
    },
    "tests/canonical_leaf2483_binary_v1/compare_huge_empty.py": {
        "bytes": 8676,
        "sha256": "8234dc672fd3938586f2a7ab79e1a8052f1776aef7af2e4fe206694d6afa2418"
    },
    "tests/canonical_leaf2483_binary_v1/entry.py": {
        "bytes": 9931,
        "sha256": "3f4e9236f162b4eb3c1d60ab78e10819310a433ffe889a09b5b898c2291275d8"
    },
    "tests/canonical_leaf2483_binary_v1/execute.py": {
        "bytes": 21883,
        "sha256": "73380df0e3d57e2d89e387cb635e783e92360b2f93f78c44169e258968e950eb"
    },
    "tests/canonical_leaf2483_binary_v1/geometry_control.py": {
        "bytes": 16491,
        "sha256": "f4c3b2f4a71ff7ace58a8bf0a7af6605c6c4c42a6a7cc5dd6b2cd0d831e886fa"
    },
    "tests/canonical_leaf2483_binary_v1/huge_empty_reference.py": {
        "bytes": 4726,
        "sha256": "55d7244960ba25b072fd4f00539d84f68b3d2b75c84fd0c4b6ba4c8b71c91e06"
    },
    "tests/canonical_leaf2483_binary_v1/i64_compare_huge_empty.py": {
        "bytes": 8647,
        "sha256": "015e3190edfbd14e13c6ca4e57505199530c126fc14eb00b4261c56409d83146"
    },
    "tests/canonical_leaf2483_binary_v1/i64_geometry_control.py": {
        "bytes": 16354,
        "sha256": "2de5bd59a85b7fa9c407f6eed2257396e5bc40f17f6aa0090db5a40704ba9ad3"
    },
    "tests/canonical_leaf2483_binary_v1/i64_qualify.py": {
        "bytes": 27109,
        "sha256": "f2436277241823032a0aa81e7c2572fc0b42f2f7c675515e9bd3ea4d2aa5ae1d"
    },
    "tests/canonical_leaf2483_binary_v1/preflight.py": {
        "bytes": 12808,
        "sha256": "804ada615c35b1e9679a188ca6ae86365aa7f54817128fbbbcd3742e204be16d"
    },
    "tests/canonical_leaf2483_binary_v1/qualify.py": {
        "bytes": 27208,
        "sha256": "2ed7d170b99d3d3cbb86f7a336c9a8bc895d81110d9252e9d01c1155c1cf5720"
    },
    "tests/canonical_leaf2483_binary_v1/receiver-edits.json": {
        "bytes": 294108,
        "sha256": "56af32bc365e159bfd271ca7e616bbeb4f318008c6112bf2d0145466ba6b8ba4"
    },
    "tests/canonical_leaf2483_binary_v1/reference.py": {
        "bytes": 6903,
        "sha256": "1426711d5d5615401b92c40c7bbc1d70e73de0ee634e0198bfb041f25fd3869f"
    },
    "tests/canonical_leaf2483_binary_v1/replay.py": {
        "bytes": 20522,
        "sha256": "29122a39f01db746d3b6da7d41561443eeec87f3c6b015e5fe59c5ce278fc2eb"
    },
    "tests/canonical_leaf2483_binary_v1/source-edits.json": {
        "bytes": 85841,
        "sha256": "052f931bfb584b0f995241ac36cc1ce4f4587d8c0faf47c23eb3bcd899babb3e"
    },
    "tests/canonical_leaf2483_binary_v1/sources.py": {
        "bytes": 11577,
        "sha256": "2a58d879b81675e39c04abf0c8756d42433e22bd6da631894a3f29dfb5f320ed"
    },
    "tests/canonical_leaf2483_binary_v1/support.py": {
        "bytes": 27075,
        "sha256": "8b4b750b28a8a0cd6029eeeb19658869f2eca76574bb4e214dc725402edf1da6"
    },
    "tests/canonical_leaf2483_binary_v1/wire.py": {
        "bytes": 23819,
        "sha256": "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d"
    }
}
CORE = ROOT / "tests/canonical_leaf2483_binary_v1"
PARENT_CHECK = ROOT / "tests/typed_triangle_int32_binary_family_v1/check.py"
PARENT_CHECK_SHA = "52962c19b382f3111d3eb2dadd3018987e87c244e470db2039bac95f77ae320e"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-binary-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-binary-family.yml"
OLD_WORKFLOW_SHA = "48aa1a829484c00d1f88398cfabdcbe9dab3e7cc32b30e70408f4d719b0a57a7"
OLD_ROOT = "hia-typed-triangle-int32-binary-family"
NEW_ROOT = "hia-canonical-leaf2483-binary-family"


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
    need(original_preflight["schema"] == "heptatorch.binary2440.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_BINARY2440_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 24
         and len(original_preflight["complete_original1420_cold_steps"]) == 8
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and original_preflight["complete_parent_source_preflight"]["original_cold_workflow_assertions"] == 1420
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the entire frozen family and its original source,1420-assertion,private and numeric admission still execute")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current binary core byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_binary_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["schema"] == "heptatorch.canonical-leaf2483.binary-complete-source-preflight.v1"
         and receiving_preflight["Python_sources"] == 21
         and len(receiving_preflight["source_controls_rejected"]) == 32
         and len(receiving_preflight["receiving_source_controls_rejected"]) == 44
         and len(receiving_preflight["complete_CLI_main_guards"]) == 16
         and receiving_preflight["complete_frozen2440_source_preflight"]["Python_sources"] == 20
         and len(receiving_preflight["complete_frozen2440_source_preflight"]["receiving_source_controls_rejected"]) == 42
         and not receiving_preflight["native_executed"] and not receiving_preflight["actual_Torch_executed"],
         "complete new source receiver and every entire original numeric/control producer execute without numerical claims")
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
         and population.value.__file__ == str(CORE / "execute.py"),
         "two disjoint complete original six-stage populations retain original producer-relative paths")
    old_loop = source.loop_body(originals["population"], True)
    new_loop = source.loop_body(current["population"], True)
    restored_loop = new_loop
    for row in reversed(proof["complete_numerical_loop_location_edits"]):
        need(restored_loop.count(row["after"].encode()) == row["count"],
             "all four actual complete receiving entry paths")
        restored_loop = restored_loop.replace(row["after"].encode(), row["before"].encode())
    need(restored_loop == old_loop
         and proof["entire_original_numerical_loop_restored_by_location_only_inverse"]
         and not proof["entire_original_numerical_loop_byte_identical"]
         and proof["complete_original_numerical_loop"] == {
             "bytes": 11773, "sha256": "d7e24a643223c1e75b78c9d714e8a279b5efc5d0ac9ba47c8980010c686d9333"},
         "all original numeric/Owner/resource statements remain exact outside four declared receiver locations")
    core_codes, core_modules = {}, {}
    for name in sorted(path.name for path in CORE.glob("*.py")):
        module = load(CORE / name, "canonical2483_binary_actual_" + name[:-3],
                      CORE_PINS[(CORE / name).relative_to(ROOT).as_posix()]["sha256"])
        core_modules[name] = module
        core_codes[name] = source.live_code(module, (CORE / name).read_bytes(), str(CORE / name))
    need(len(core_codes) == 21, "all21 actual receiving core modules use all19 immutable CodeType fields")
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
         and workflow_ledger["schema"] == "heptatorch.binary2483.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_family_workflow_inverse"]
         and workflow_ledger["complete_original1420_cold_assertions_retained_in_frozen_parent"]
         and workflow_ledger["fresh2483_union_and_canonical_two_cold_admission_required"]
         and workflow_ledger["original_two_family_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_numerical_qualification_transferred"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "entire frozen family workflow, explicit fresh2483 source/cold and unchanged family jobs")
    old_source = load(PARENT_SOURCES, "binary_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name in (
        "Check out the complete source constructors and inherited qualification code",
        "Check out the pinned HIA compiler source",
        "Preserve all original1025 source predicates and check the complete typed triangle union",
        "Preserve all1284 original source predicates and bind explicit public acquisition",
        "Parse all twenty-four binary numerical and independent coordinator sources",
        "Rebuild the fixed compiler, input32 linker and independent image16 linker"):
        expected = old_steps[name].replace(OLD_ROOT, NEW_ROOT)
        if name == "Check out the complete source constructors and inherited qualification code":
            expected = expected.replace("            .github/workflows\n",
                                        "            .github/workflows\n            reports\n")
        need(name in current_steps and current_steps[name] == expected,
             "complete original source/toolchain step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_source_and_toolchain_steps"],
         "all six complete old source/preflight/toolchain blocks are still executed")
    for name, fact in workflow_ledger["complete_current_cold_steps"].items():
        need(name in current_steps and identity(current_steps[name].encode()) == fact,
             "complete five-input ancestry, exact canonical cold builder and full fresh-cold reader: " + name)
    need(len(workflow_ledger["complete_current_cold_steps"]) == 3
         and workflow_ledger["original_native_request_deadlines_and56MiB_limits_unchanged"]
         and workflow_ledger["all_final_original_pure_entry_mains_reexecuted"]
         and workflow_ledger["whole_actual_ELF_and_HIA_bytes_compared_at_join"],
         "all current source/cold and complete original pure readback obligations remain required")
    receiving_ledger_path = HERE / "receiving-edits.json"
    receiving_ledger_raw = receiving_ledger_path.read_bytes()
    receiving_ledger = json.loads(receiving_ledger_raw)
    need(receiving_ledger["schema"] == "heptatorch.binary2483.family-physical-receiving-inverses.v1"
         and set(receiving_ledger["files"]) == OWN_PYTHON | {"source-edits.json", "README.md"}
         and receiving_ledger["all_original_numeric_Owner_private_and_resource_predicates_preserved"]
         and not receiving_ledger["historical_qualification_transferred"],
         "every physical family module and complete source ledger has a whole unchanged-parent inverse")
    physical_inverses = {}
    for name, item in receiving_ledger["files"].items():
        original_raw, current_raw = (ROOT / item["path"]).read_bytes(), (HERE / name).read_bytes()
        physical_inverses[name] = old_source.verify_derivation(original_raw, current_raw, item)
        restored = current_raw
        for change in reversed(item["edits"]):
            need(restored.count(change["after"].encode()) == change["count"],
                 "every physical whole-source global inverse multiplicity")
            restored = restored.replace(change["after"].encode(), change["before"].encode())
        need(restored == original_raw, "every physical complete original family producer restored")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 6,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "receiving-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES}
    path_set |= {Path(path) for path in proof["complete_inputs"]}
    path_set |= {Path(path) for path in original_preflight["sources"]}
    path_set |= {ROOT / relative for relative in CORE_PINS}
    path_set |= {Path(path) for path in receiving_preflight["complete_source_proof"]["complete_inputs"]}
    inputs = {str(path.resolve(strict=True)): identity(path.read_bytes()) for path in sorted(path_set)}
    need(constructor.derive() == (original_driver, derived_driver, driver_proof)
         and source.derive() == (originals, current, proof)
         and population.census() == population_code,
         "every entire producer and actual family population callable remains unchanged")
    for name, module in core_modules.items():
        need(source.live_code(module, (CORE / name).read_bytes(), str(CORE / name)) == core_codes[name],
             "every actual receiving core CodeType field unchanged through source controls")
    for name, module in modules.items():
        need(source.live_code(module, physical[name], str(HERE / name)) == actual_codes[name],
             "actual physical family callable remains unchanged through preflight: " + name)
    need(source.live_code(self_module, physical["check.py"], str(HERE / "check.py"))
         == actual_codes["check.py"]
         and source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME) == driver_code
         and all(identity(Path(path).read_bytes()) == fact for path, fact in inputs.items()),
         "all complete source and actual recursive CodeType inputs remain stable")
    return dict(schema="heptatorch.binary2483.family-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2483_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        complete_current_binary_source_preflight=receiving_preflight,
        complete_actual_core_producer_codes=core_codes, complete_physical_receiving_inverses=physical_inverses,
        complete_physical_receiving_ledger=identity(receiving_ledger_raw),
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=9,
        original_numerical_python_source_count=24, current_numerical_python_source_count=21,
        all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original1420_cold_steps=original_preflight["complete_original1420_cold_steps"],
        complete_preserved_source_and_toolchain_steps=preserved, sources=inputs,
        each_original_family_selected_without_modifying_numeric_loop=False,
        each_original_numerical_statement_preserved_by_receiver_location_inverse=True,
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
