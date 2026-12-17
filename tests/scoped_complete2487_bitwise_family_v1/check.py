#!/usr/bin/env python3
"""Admit every complete original bitwise gate and both complete cold pairs for the2487 receiving family."""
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
OWN_PYTHON = set(["sources.py","derive.py","run.py","population.py","entry.py","verify.py","custody.py","transport.py","join.py","check.py","native_binding.py"])
PINS = {
    "sources.py": {
        "bytes": 15339,
        "sha256": "02bfe69f79a9f56bec7ab9deeccfca28a91ab3092a0f8c6454ba2e2d7f4469bb"
    },
    "derive.py": {
        "bytes": 4340,
        "sha256": "01d427e2245a2174d1dd2350274aefc2a3993f58a9741e9f1432c4200f43ff91"
    },
    "run.py": {
        "bytes": 621,
        "sha256": "72bc747df454b28881bc72a60398344444fc84bcdcb59bbae6a88d10c99c9b75"
    },
    "population.py": {
        "bytes": 8820,
        "sha256": "70864b6dab880ff2a6df0f28f216b54e9deba6b96b8533547c7d87667881c52d"
    },
    "entry.py": {
        "bytes": 9039,
        "sha256": "17b7145f45149cbd63b4b225de1aff149d8eea76a0f43fb8a10cadbb894c2322"
    },
    "verify.py": {
        "bytes": 24371,
        "sha256": "cb8d81491142540e9833ccc9cae1da9bb4723baa5c18c66463b93d389642d5b9"
    },
    "custody.py": {
        "bytes": 6205,
        "sha256": "19641c13eda867f11457ca9183918fd9a9b39cc785c4b429b426a1468b11c709"
    },
    "transport.py": {
        "bytes": 24544,
        "sha256": "52e9dae8358b7305ed5bc875a5cd3c3d699ebb716e150757b7298c66fed35ed2"
    },
    "join.py": {
        "bytes": 25207,
        "sha256": "695ea93eb177ce18d6015d68029ac04ecd38e19b903c1ba8670b8eea316a1148"
    },
    "source-edits.json": {
        "bytes": 206738,
        "sha256": "ec3d28cbc488a2fc3afb5ebac654cd43b5eed62c8eb930874d95e31612610300"
    },
    "native_binding.py": {
        "bytes": 39857,
        "sha256": "7e262ba91ac09e72d4493d60e511b6e9e70d35899b500267ff8ff20b3d908ce1"
    }
}
PARENT_CHECK = ROOT / "tests/legacy_autograd_session_bitwise_family_v1/check.py"
PARENT_CHECK_SHA = "0040fb1eedf372b2f70a342194db8a49fa349923f06ac3afc1818af8f35df98a"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-legacy-autograd-session-bitwise-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-scoped-complete2487-bitwise.yml"
OLD_WORKFLOW_SHA = "e6462e2ccb90db7189f5fa6ec958857c34210d9f0c7e7211a7e07aa7c15a4852"
COLD_WORKFLOW = ROOT / ".github/workflows/hia-scoped-complete2487-cold-build.yml"
COLD_IDENTITY = {"bytes":100915,"sha256":"adb9568e741b2d3367f94d9dfc227929bcd471703595b88326a6aa9f28b9bce4"}
OLD_ROOT = "hia-legacy-autograd-session-bitwise-family"
NEW_ROOT = "hia-scoped-complete2487-bitwise"
CANONICAL_ROOT = "hia-canonical-leaf2483-binary-family"
FOUR_COLD_WORKFLOW = ROOT / ".github/workflows/hia-scoped-complete2487-cold-build.yml"
FOUR_COLD_IDENTITY = {"bytes":100915,"sha256":"adb9568e741b2d3367f94d9dfc227929bcd471703595b88326a6aa9f28b9bce4"}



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


def physical_projection_controls(binding):
    """Exercise only the exact receiving record shape; these fixtures are never runtime evidence."""
    fixture = dict(
        schema="heptatorch.scoped-complete2487.paired-build-admission.v1",
        status="PASS_COMPLETE_SCOPED2487_PAIRED_SOURCE_FOUR_COLD_IMAGES_AND_ORIGINAL_BUILD_READERS",
        sides={}, complete_input_bindings={}, complete_cold_inventories={},
        unchanged_source_and_object_units=42, changed_source_and_object_units=["unit-a", "unit-b"],
        complete_original_canonical_parent_derivation={"unprojected_stat": {"st_ino": 91}},
        complete_legacy2487_base_derivation={}, complete_objects_read=176,
        native_compile_link_processes=180, complete_original_image16_derivation={},
        complete_actual_build_implementation={}, original_compiler_limits_unchanged=True,
        original_stack_limits_unchanged=True, native_executed_by_reader=False,
        Torch_executed_by_reader=False, old_runtime_qualification_transferred=False,
        runtime_qualified=False, public_qualification="HOLD")
    for index, side in enumerate(("parent", "candidate")):
        root = "/source-shape-control/" + side
        path = root + "/fixture.bin"
        fact = dict(bytes=1, sha256=hashlib.sha256(b"x").hexdigest(), mode=0o600)
        fixture["sides"][side] = dict(root=root)
        fixture["complete_cold_inventories"][side] = {"fixture.bin": dict(fact)}
        fixture["complete_input_bindings"][path] = dict(fact, stat=dict(
            st_dev=1, st_ino=index + 1, st_mode=0o100600, st_size=1,
            st_mtime_ns=10, st_ctime_ns=20, st_nlink=1))
    before = binding.paired_content_receipt(fixture)
    restored = copy.deepcopy(fixture)
    for row in restored["complete_input_bindings"].values():
        row["stat"].update(st_dev=4, st_ino=row["stat"]["st_ino"] + 50,
                           st_mtime_ns=100, st_ctime_ns=200)
    need(binding.paired_content_receipt(restored) == before
         and fixture != restored
         and before["complete_original_canonical_parent_derivation"] ==
             fixture["complete_original_canonical_parent_derivation"],
         "only the seven explicitly scoped current input stat fields are projected")
    path = "/source-shape-control/parent/fixture.bin"
    mutations = (
        ("missing-top-field", lambda x: x.pop("public_qualification")),
        ("extra-top-field", lambda x: x.update(unexpected=True)),
        ("missing-input-mode", lambda x: x["complete_input_bindings"][path].pop("mode")),
        ("extra-input-field", lambda x: x["complete_input_bindings"][path].update(extra=True)),
        ("missing-stat-field", lambda x: x["complete_input_bindings"][path]["stat"].pop("st_ctime_ns")),
        ("extra-stat-field", lambda x: x["complete_input_bindings"][path]["stat"].update(extra=1)),
        ("boolean-stat", lambda x: x["complete_input_bindings"][path]["stat"].update(st_ino=True)),
        ("wrong-stat-size", lambda x: x["complete_input_bindings"][path]["stat"].update(st_size=2)),
        ("wrong-mode", lambda x: x["complete_input_bindings"][path].update(mode=0o400)),
        ("hardlinked-input", lambda x: x["complete_input_bindings"][path]["stat"].update(st_nlink=2)),
        ("missing-cold-side", lambda x: x["complete_cold_inventories"].pop("parent")),
        ("extra-cold-field", lambda x: x["complete_cold_inventories"]["parent"]["fixture.bin"].update(extra=True)),
        ("different-cold-content", lambda x: x["complete_cold_inventories"]["parent"]["fixture.bin"].update(sha256="0" * 64)),
    )
    rejected = []
    for name, mutate in mutations:
        changed = copy.deepcopy(fixture)
        mutate(changed)
        try:
            binding.paired_content_receipt(changed)
        except (AssertionError, ValueError, KeyError, TypeError):
            rejected.append(name)
        else:
            raise AssertionError("invalid physical/content record admitted: " + name)
    need(len(rejected) == 13, "all exact-key, type, byte/mode and physical consistency controls reject")
    return dict(source_shape_only=True, runtime_evidence=False, native_executed=False,
                unchanged_nonprojected_fields=True, changed_restoration_inodes_kept_distinct=True,
                rejected=rejected, controls=len(rejected))


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "all static source checks use unoptimized Python -I -S -B")
    need({path.name for path in HERE.glob("*.py")} == OWN_PYTHON,
         "all eleven complete current bitwise family Python producers, without uncensused files")
    physical = {name: (HERE / name).read_bytes() for name in sorted(OWN_PYTHON)}
    for name, raw in physical.items():
        ast.parse(raw, filename=str(HERE / name))
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    for name, fact in PINS.items():
        need(identity((HERE / name).read_bytes()) == fact,
             "every entire fixed family source has its exact bytes and SHA: " + name)
    parent = load(PARENT_CHECK, "binary_family_whole_frozen_preflight", PARENT_CHECK_SHA)
    original_preflight = parent.check()
    need(original_preflight["schema"] == "heptatorch.legacy-session2487.bitwise.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_BITWISE_FAMILY_SOURCES_AND_WORKFLOW"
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
    need(core["status"] == "PASS_COMPLETE_SCOPED2487_BITWISE_NUMERICAL_SOURCES_ONLY"
         and core["complete_receiving_inverse_count"] == 20
         and encoded(core["complete_frozen_legacy2487_source_proof"]) ==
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
    physical_controls = physical_projection_controls(modules["native_binding.py"])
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
    need(wrapper["schema"] == "heptatorch.scoped-complete2487.bitwise.complete-family-wrapper-inverses.v1"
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
    receiving_path = HERE / "receiving-edits.json"
    receiving = json.loads(receiving_path.read_bytes())
    expected_receiving = OWN_PYTHON | {"source-edits.json", "wrapper-edits.json"}
    need(receiving["schema"] == "heptatorch.scoped-complete2487.bitwise.family-receiving-source-inverses.v1"
         and set(receiving["files"]) == expected_receiving
         and set(receiving["support_files"]) == {"README.md"}
         and receiving["complete_original_family_gate_required"]
         and not receiving["old_success_transferred"],
         "all thirteen complete receiving files and the complete original README remain invertible")
    complete_receiver = population.source_module()
    receiving_proofs = {}
    for name, row in {**receiving["files"], **receiving["support_files"]}.items():
        need(row["current_path"] == (HERE / name).relative_to(ROOT).as_posix(),
             "the receiving inverse binds its actual physical path")
        before = (ROOT / row["path"]).read_bytes()
        after = (HERE / name).read_bytes()
        receiving_proofs[name] = complete_receiver.recorded_inverse(before, after, row)
    workflow_ledger_path = HERE / "workflow-edits.json"
    workflow_ledger_raw = workflow_ledger_path.read_bytes()
    workflow_ledger = json.loads(workflow_ledger_raw)
    old_workflow, workflow = OLD_WORKFLOW.read_bytes(), WORKFLOW.read_bytes()
    original_cold = COLD_WORKFLOW.read_bytes()
    need(identity(old_workflow)["sha256"] == OLD_WORKFLOW_SHA and identity(original_cold) == COLD_IDENTITY
         and workflow_ledger["schema"] == "heptatorch.scoped-complete2487.bitwise.family-workflow-source-inverse.v1"
         and workflow_ledger["path"] == workflow_ledger["original_path"] ==
             OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_guarded2487_cold_workflow"] == COLD_IDENTITY
         and workflow_ledger["complete_four_cold_template"] == FOUR_COLD_IDENTITY
         and workflow_ledger["original_cold_images"] == workflow_ledger["repaired_cold_images"] == 2
         and workflow_ledger["complete_cold_images"] == 4
         and workflow_ledger["complete_native_tool_processes"] == 180
         and not workflow_ledger["original_success_transferred"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and not workflow_ledger["original_run49818328009_reclassified"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "all six bitwise jobs preserve the complete old workflow and require the current canonical cold source")
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    workflow_inverse["complete_global_literal_inverse"] = source.literal_inverse(old_workflow, workflow, workflow_ledger)
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    complete_receiver.recorded_inverse(old_workflow, workflow, workflow_ledger)
    preserved = {}
    for name, body in list(old_steps.items())[:8]:
        expected = body.replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "entire original source/compiler admission step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(len(preserved) == 8 and preserved == workflow_ledger["complete_preserved2469_source_steps"],
         "all eight complete original source and compiler admission blocks")
    guarded_steps = steps(original_cold)
    current_cold = {}
    for name in (
        "Cold-build the complete guarded parent2487 source twice with all original limits",
        "Cold-build the complete guarded candidate2487 source twice with all original limits",
        "Admit all four guarded2487 cold images through the complete bitwise receiving interface"):
        row = workflow_ledger["guarded_cold_step_derivations"][name]
        before = guarded_steps[row["original_step"]].encode()
        after = current_steps[name].encode()
        complete_receiver.recorded_inverse(before, after, row)
        current_cold[name] = identity(after)
    need(current_cold == workflow_ledger["complete_guarded2487_cold_steps"]
         and identity(FOUR_COLD_WORKFLOW.read_bytes()) == FOUR_COLD_IDENTITY,
         "all three complete shared guarded cold-build/admission steps and every original native limit")
    admission_name = "Admit every complete guarded2487 bitwise source before four cold builds"
    admission = current_steps[admission_name]
    pin_start = admission.index("          pins = ") + len("          pins = ")
    pin_end = admission.index("\n          assert len(pins) ==", pin_start)
    workflow_pins = ast.literal_eval(admission[pin_start:pin_end])
    need(len(workflow_pins) == workflow_ledger["source_pin_count"],
         "all declared complete source admission pins")
    for path, fact in workflow_pins.items():
        need(identity((ROOT / path).read_bytes()) == fact, "whole workflow source pin: " + path)
    need(all((HERE / name).relative_to(ROOT).as_posix() in workflow_pins
             for name in OWN_PYTHON | {"source-edits.json", "wrapper-edits.json", "receiving-edits.json", "README.md"}),
         "every current complete producer and receiving ledger is pinned before any cold process")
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
    path_set |= {HERE / name for name in ("source-edits.json", "wrapper-edits.json", "receiving-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, COLD_WORKFLOW, FOUR_COLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES}
    path_set |= {ROOT / path for path in workflow_pins}
    path_set |= {ROOT / row["path"] for row in receiving["files"].values()}
    path_set |= {ROOT / row["path"] for row in receiving["support_files"].values()}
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
    return dict(schema="heptatorch.scoped-complete2487.bitwise.family-source-preflight.v1",
        status="PASS_COMPLETE_SCOPED_COMPLETE2487_BITWISE_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        complete_core_source_preflight=core, complete_wrapper_source_inverses=wrapper_proofs,
        complete_receiving_source_inverses=receiving_proofs,
        complete_current_source_pin_count=len(workflow_pins),
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=11,
        bitwise_numerical_python_source_count=19, complete_bitwise_original_source_inverses=18,
        complete_bitwise_source_controls=49,
        original_numerical_python_source_count=24, all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_physical_content_projection_source_controls=physical_controls,
        complete_original2469_source_steps=preserved, complete_guarded2487_cold_steps=current_cold,
        original_cold_images=2, repaired_cold_images=2, complete_cold_images=4,
        complete_native_tool_processes=180, new_native_identity_predicted=False,
        original_success_transferred=False,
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
