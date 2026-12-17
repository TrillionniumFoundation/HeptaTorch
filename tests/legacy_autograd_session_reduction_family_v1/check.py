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
        "bytes": 6212,
        "sha256": "4278b4cac49503b81e65371440e629dd114e98b8ecff076548fd7da943e3334e"
    },
    "derive.py": {
        "bytes": 4391,
        "sha256": "02478ae95332e1dfb33a799d801c75f794ea237aee0fdeb0e67d7079afefb28e"
    },
    "join.py": {
        "bytes": 30141,
        "sha256": "caa55429f854bcae4298f700e6320c5bdfed59511dda314a1c1592044b16e00c"
    },
    "population.py": {
        "bytes": 2151,
        "sha256": "8aad592277c121af9142e5dc422ad7204ad4caed2b9a272936d647337a8109e9"
    },
    "run.py": {
        "bytes": 634,
        "sha256": "fef1bea1becfc47108a2c4c2a6df4d6e1bf7325ef208f52054a1006db762347b"
    },
    "source-edits.json": {
        "bytes": 78613,
        "sha256": "d6dbed2929d635ede2ad5f1377572aac17731940c3609fda1f7d6408ff200868"
    },
    "sources.py": {
        "bytes": 21541,
        "sha256": "f5b03c2f53bb6d5dcf8dd1207e07581b0403fcd69e61df38aafaab10418ef88e"
    },
    "transport.py": {
        "bytes": 24576,
        "sha256": "a81813b8020d78bc607edf4f0a196a5637f9a1c44b0fe0faa1b1391bafd5090e"
    },
    "verify.py": {
        "bytes": 40058,
        "sha256": "e96126f59d7e36b24a6123ba7c2b5f14d9ff22c52802bb036b39ef93254f2c44"
    }
}
CORE_PINS = {
    "tests/legacy_autograd_session_reduction_v1/collect_reference.py": {
        "bytes": 5632,
        "sha256": "09d204089e7cceaaa7e319bb6200f868ec4d5f9b6652044c3b3d131587231a66"
    },
    "tests/legacy_autograd_session_reduction_v1/reference_reader.py": {
        "bytes": 7543,
        "sha256": "7c96fb65a65465347f2f76fde45a2e5b8f233b2037ed67e8d50b675df197b464"
    },
    "tests/legacy_autograd_session_reduction_v1/native_support.py": {
        "bytes": 27276,
        "sha256": "ab8f96959afc27aad300675652322c4b4c258fd48df05210c1a914b3d7d27d3f"
    },
    "tests/legacy_autograd_session_reduction_v1/build_binding.py": {
        "bytes": 9863,
        "sha256": "5085da4f6715b7e2336bc2ccacd6b7731726528a7186e0bbc276b6083feea3fc"
    },
    "tests/legacy_autograd_session_reduction_v1/raw_reader.py": {
        "bytes": 11261,
        "sha256": "d04e8a553b09393f992d523c0d1d1ec6b9e828ac839989087b30aae0c94ca7f4"
    },
    "tests/legacy_autograd_session_reduction_v1/reference.py": {
        "bytes": 9230,
        "sha256": "b3c84fca307e4de30503564b7dfa948c999d9fa187854d21cf61bc96bbf21914"
    },
    "tests/legacy_autograd_session_reduction_v1/multi_cases.py": {
        "bytes": 3603,
        "sha256": "664ac492848983c779e48a755ad08f3c592eb380b505f7b78eee010ccdfd6c11"
    },
    "tests/legacy_autograd_session_reduction_v1/cases.py": {
        "bytes": 4517,
        "sha256": "d1913a708b67c4789a0f88756fcc81c5873cbf41e42cd00c847725e5a662aa97"
    },
    "tests/legacy_autograd_session_reduction_v1/numerical.py": {
        "bytes": 12289,
        "sha256": "0758707cc29c5dcf52e2db73ae41fe7b29f22bca3cd1855ec2e377715d6422aa"
    },
    "tests/legacy_autograd_session_reduction_v1/execute.py": {
        "bytes": 23388,
        "sha256": "7ab3a309aef35dbcaf19585557b03831bd19b5ccd58fbe82f70c0719103da706"
    },
    "tests/legacy_autograd_session_reduction_v1/replay.py": {
        "bytes": 29518,
        "sha256": "ab9b16875c054069507835935ccafa3a2ca85d17a223ce4d073960d80578e188"
    },
    "tests/legacy_autograd_session_reduction_v1/i64.py": {
        "bytes": 2783,
        "sha256": "03c8f761db165eaf77684da241e810cdea5052a795890fa5bf3950e592ddd15a"
    },
    "tests/legacy_autograd_session_reduction_v1/resources.py": {
        "bytes": 10181,
        "sha256": "9a24da1c19263c318a4f9a853895af99472ba0317b9dcdd70588d1f04fd41b23"
    },
    "tests/legacy_autograd_session_reduction_v1/sources.py": {
        "bytes": 28312,
        "sha256": "3d3693696bd9f4938a7a33d4ecdbc9f4e6919453dd0bb9d2bee91839417370a0"
    },
    "tests/legacy_autograd_session_reduction_v1/arithmetic.py": {
        "bytes": 4510,
        "sha256": "088c50044d50fac76d4dd5882611f8b510dbc0105fb79c6f9bcd34de4735909f"
    },
    "tests/legacy_autograd_session_reduction_v1/dim_cases.py": {
        "bytes": 3265,
        "sha256": "8a246757974eeeda0e2f160c81e8e10010f77ac39faf9d5ac412b8c2932d4da9"
    },
    "tests/legacy_autograd_session_reduction_v1/entry.py": {
        "bytes": 6295,
        "sha256": "e0ad55a58413032bec5992c90601c3bbe5fd86f4dd7a39cef08d0857fb370466"
    },
    "tests/legacy_autograd_session_reduction_v1/native.py": {
        "bytes": 7771,
        "sha256": "aacd8f36dd83621a4d32f30c846f206536f71b3b354d93b18df32bfc1464aff6"
    },
    "tests/legacy_autograd_session_reduction_v1/wire.py": {
        "bytes": 23819,
        "sha256": "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d"
    },
    "tests/legacy_autograd_session_reduction_v1/controls.py": {
        "bytes": 11045,
        "sha256": "85eeae9874050b79c9a8bc6b9a21fb8bfa2972bb90b01be78c5260954125cb9e"
    },
    "tests/legacy_autograd_session_reduction_v1/preflight.py": {
        "bytes": 14429,
        "sha256": "422fb2d98d47f5c1f0199b9dbcf6876386eb7bbd07a1de5ed9dad9a0875735d4"
    },
    "tests/legacy_autograd_session_reduction_v1/base_cases.py": {
        "bytes": 4289,
        "sha256": "e2c028eaac10e07cd5fe874e8a64aebdf84f8c5d75a277702e8c823983423512"
    },
    "tests/legacy_autograd_session_reduction_v1/source-edits.json": {
        "bytes": 280238,
        "sha256": "c7eae3010e38916605e4d0cb928dd63a1c4d116a346273ce0d883a37a465c602"
    },
    "tests/legacy_autograd_session_reduction_v1/README.md": {
        "bytes": 4733,
        "sha256": "e93c4b7cdf90e2bb6a526932e8d2b8bcddf86b78d9fb4ae8c5d31647ed56fdd9"
    },
    "tests/legacy_autograd_session_reduction_v1/receiver-edits.json": {
        "bytes": 797466,
        "sha256": "53957d7d32b3c9e6807f2c8c37b7a629a534d3858b2826b5290c2e61c17be2dd"
    },
    "tests/legacy_autograd_session_backward422_v1/native_binding.py": {
        "bytes": 40185,
        "sha256": "a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9"
    }
}
CORE = ROOT / "tests/legacy_autograd_session_reduction_v1"
PARENT_CHECK = ROOT / "tests/canonical_leaf2483_reduction_family_v1/check.py"
PARENT_CHECK_SHA = "28c40c917b022294a74ea7b04fd47ab0ed35416831d89cfbd0492a84266e1c2a"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py"
PARENT_SOURCES_SHA = "b7e31b58b12b693ebe761c29c45343cfeaa440b2fe79065f44b38706be9d7d13"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-reduction-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-legacy-autograd-session-reduction-family.yml"
OLD_WORKFLOW_SHA = "c405da118f9f6f78e39f5ff664a0f018ef9e7355619bfd4ea0542ddcee73fd19"
OLD_ROOT = "hia-canonical-leaf2483-reduction-family"
NEW_ROOT = "hia-legacy-autograd-session-reduction-family"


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
    need(original_preflight["schema"] == "heptatorch.reduction2483.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_REDUCTION2483_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 22
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and len(original_preflight["complete_original_cold_steps"]) == 8
         and original_preflight["original_source_control_count"] == 11
         and original_preflight["original_host_budget_control_count"] == 5
         and original_preflight["complete_parent_source_preflight"]["own_python_source_count"] == 9
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["own_python_source_count"] == 4
         and len(original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["source_controls_rejected"]) == 11
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["host_budget_control_count"] == 5
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the whole canonical family checker and every nested historical checker retain all source, budget and workflow controls")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current numerical core and shared binding byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_reduction_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT"
         and receiving_preflight["source_proof"]["schema"] == "heptatorch.legacy-session2487.reduction-complete-source-proof.v1"
         and receiving_preflight["source_proof"]["complete_python_sources"] == 22
         and receiving_preflight["source_proof"]["complete_original_inverse_count"] == 11
         and receiving_preflight["source_proof"]["complete_receiving_inverse_count"] == 24
         and receiving_preflight["negative_controls"] == len(receiving_preflight["complete_source_counterexamples"]) == 12
         and receiving_preflight["receiving_negative_controls"] == len(receiving_preflight["complete_receiving_counterexamples"]) == 24
         and len(receiving_preflight["complete_CLI_main_guards"]) == 16
         and len(receiving_preflight["CLI_guard_counterexamples"]) == 3
         and receiving_preflight["I64_receiving_guard_controls"] == len(receiving_preflight["I64_receiving_guard_counterexamples"]) == 2
         and receiving_preflight["canonical2483_guard_controls"] == len(receiving_preflight["canonical2483_guard_counterexamples"]) == 2
         and receiving_preflight["current_receiving_functions"] == 2487
         and receiving_preflight["total_native_processes"] == 676
         and not receiving_preflight["native_executed"] and not receiving_preflight["actual_Torch_executed"],
         "the complete new22-source receiver preserves every original mathematical, CLI, stale-image and receiving-source check")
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
         and population.value.__file__ == str(CORE / "execute.py"),
         "four disjoint complete original families retain every stage and original producer-relative path")
    numerical = population.source_check()
    need(encoded(numerical) == encoded(receiving_preflight)
         and numerical["source_proof"]["complete_python_sources"] == 22
         and encoded(numerical["source_proof"]["complete_frozen2483_source_proof"]) ==
             encoded(original_preflight["complete_original_numerical_source_preflight"]["source_proof"])
         and encoded(numerical["source_proof"]["complete_frozen2440_source_proof"]) ==
             encoded(original_preflight["complete_original_numerical_source_preflight"]["source_proof"]["complete_frozen2440_source_proof"]),
         "the actual population returns the complete current preflight and preserves the entire frozen2440 source proof")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_I64_numerical_loop_byte_identical"]
         and proof["complete_original_I64_numerical_loop"] == {
             "bytes":9765,"sha256":"764352912766b0cdd3455eb82dd0532698765a4aa345029f74396871fe618fa1"}
         and source.int32_body(originals["population"], False) == source.int32_body(current["population"], True)
         and proof["entire_original_Int32_block_only_four_space_guard"]
         and proof["complete_original_Int32_numerical_block"] == {
             "bytes":5571,"sha256":"38c44ef204641ecab4cad9f90fb06bb4aa28f928e30a429fd1811da46609aa26"},
         "every original I64 statement and the complete Int32 block retain all numeric, Owner, refusal and recovery predicates")
    core_codes, core_modules = {}, {}
    for name in sorted(path.name for path in CORE.glob("*.py")):
        module = load(CORE / name, "canonical2483_reduction_actual_" + name[:-3],
                      CORE_PINS[(CORE / name).relative_to(ROOT).as_posix()]["sha256"])
        core_modules[name] = module
        core_codes[name] = source.live_code(module, (CORE / name).read_bytes(), str(CORE / name))
    need(len(core_codes) == 22, "all22 actual receiving modules use all19 immutable CodeType fields")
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
    need(identity(old_workflow) == dict(bytes=179756,sha256=OLD_WORKFLOW_SHA)
         and workflow_ledger["schema"] == "heptatorch.reduction-legacy-session2487.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_family_workflow_inverse"]
         and workflow_ledger["complete_original_cold_assertions_retained_in_frozen_parent"]
         and workflow_ledger["fresh_original2483_and_repaired2487_four_cold_admission_required"]
         and workflow_ledger["original_reduction_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and not workflow_ledger["old_numerical_qualification_transferred"]
         and not workflow_ledger["new_native_identity_predicted"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-all", "produce-dim", "produce-multi", "produce-int32",
              "read-all", "read-dim", "read-multi", "read-int32", "join"],
         "the entire frozen ten-job family is retained with explicit fresh2483 ancestry and both complete cold images")
    old_source = load(PARENT_SOURCES, "reduction_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    source.global_inverse(old_workflow, workflow, workflow_ledger["edits"])
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved_names = [
        "Check out the complete source constructors and inherited qualification code",
        "Check out the pinned HIA compiler source",
        "Preserve all original1025 source predicates and check the complete typed triangle union",
        "Preserve all1284 original source predicates and bind explicit public acquisition",
        "Parse all complete reduction numerical and independent coordinator sources",
        "Admit all complete reduction family producers and ten-job inverse before cold construction",
        "Rebuild the fixed compiler, input32 linker and independent image16 linker",
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Admit every full canonical-leaf2483 source and both cold images without numerical qualification",
    ]
    preserved = {}
    for name in preserved_names:
        expected = old_steps[name].replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "every complete original cold/source/toolchain step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_source_and_toolchain_steps"]
         and len(preserved) == 10, "all ten entire original preflight and two-cold steps still execute")
    cold_derivations = {}
    need(set(workflow_ledger["complete_current_cold_step_inverses"]) ==
         set(workflow_ledger["complete_current_cold_steps"])
         and len(workflow_ledger["complete_current_cold_steps"]) == 2,
         "both added repaired cold build and complete four-cold reader have full source inverses")
    for name, item in workflow_ledger["complete_current_cold_step_inverses"].items():
        before, after = old_steps[item["original_step"]].encode(), current_steps[name].encode()
        need(identity(after) == workflow_ledger["complete_current_cold_steps"][name],
             "exact entire added cold stage bytes")
        cold_derivations[name] = old_source.verify_derivation(before, after, item)
        restored = after
        for change in reversed(item["edits"]):
            need(restored.count(change["after"].encode()) == change["count"],
                 "complete cold-step global inverse multiplicity")
            restored = restored.replace(change["after"].encode(), change["before"].encode())
        need(restored == before, "each whole original cold stage restored")
    admission_name = "Admit every complete legacy-session reduction source before four cold builds"
    need(admission_name in current_steps
         and identity(current_steps[admission_name].encode()) == workflow_ledger["complete_added_source_admission"],
         "one complete additional source admission before all native construction")
    pin_text = re.search(r"(?ms)^          pins = (\{.*?^          \})\n", current_steps[admission_name])
    need(pin_text is not None, "complete explicit current workflow source pin dictionary")
    workflow_pins = json.loads(pin_text.group(1))
    need(workflow_pins == workflow_ledger["complete_source_pins"]
         and len(workflow_pins) == workflow_ledger["complete_source_pin_count"],
         "all and only the entire frozen source population is pinned before construction")
    for path, fact in workflow_pins.items():
        need(identity((ROOT / path).read_bytes()) == fact, "entire workflow-pinned source: " + path)
    need(workflow_ledger["original_native_request_deadlines_and56MiB_limits_unchanged"]
         and workflow_ledger["all_seven_original_final_pure_entry_mains_reexecuted"]
         and workflow_ledger["original5400_and14400_host_budgets_preserved"]
         and workflow_ledger["whole_actual_ELF_and_HIA_bytes_compared_at_join"]
         and workflow_ledger["original_cold_images"] == workflow_ledger["repaired_cold_images"] == 2
         and workflow_ledger["complete_cold_images"] == 4
         and workflow_ledger["native_compiler_linker_children"] == 180
         and workflow_ledger["complete_join_selected_members"] == 13,
         "all cold, independent raw-readback, exact image join and original resource obligations remain required")
    receiving_ledger_path = HERE / "receiving-edits.json"
    receiving_ledger_raw = receiving_ledger_path.read_bytes()
    receiving_ledger = json.loads(receiving_ledger_raw)
    need(receiving_ledger["schema"] == "heptatorch.reduction-legacy-session2487.family-physical-receiving-inverses.v1"
         and set(receiving_ledger["files"]) == OWN_PYTHON | {"source-edits.json", "README.md"}
         and receiving_ledger["all_original_numeric_Owner_private_and_resource_predicates_preserved"]
         and not receiving_ledger["historical_qualification_transferred"],
         "every complete physical family module, source ledger and README has an exact immutable-parent inverse")
    physical_inverses, receiving_paths = {}, set()
    for name, item in receiving_ledger["files"].items():
        original_path = ROOT / item["path"]
        original_raw, current_raw = original_path.read_bytes(), (HERE / name).read_bytes()
        receiving_paths.add(original_path)
        physical_inverses[name] = old_source.verify_derivation(original_raw, current_raw, item)
        source.global_inverse(original_raw, current_raw, item["edits"])
        if name.endswith(".py"):
            before_definitions, after_definitions = source.definitions(original_raw), source.definitions(current_raw)
            protected = {}
            for definition in item["preserved_complete_functions"]:
                need(before_definitions[definition] == after_definitions[definition],
                     "entire protected original family definition remains byte-identical: " + name + ":" + definition)
                protected[definition] = identity(before_definitions[definition])
            physical_inverses[name]["preserved_complete_functions"] = protected
            before_lines, after_lines = original_raw.splitlines(keepends=True), current_raw.splitlines(keepends=True)
            before_classes = {node.name: b"".join(before_lines[node.lineno - 1:node.end_lineno])
                              for node in ast.walk(ast.parse(original_raw)) if isinstance(node, ast.ClassDef)}
            after_classes = {node.name: b"".join(after_lines[node.lineno - 1:node.end_lineno])
                             for node in ast.walk(ast.parse(current_raw)) if isinstance(node, ast.ClassDef)}
            protected_classes = {}
            for class_name in item.get("preserved_complete_classes", []):
                need(before_classes[class_name] == after_classes[class_name],
                     "entire protected original family class remains byte-identical")
                protected_classes[class_name] = identity(before_classes[class_name])
            physical_inverses[name]["preserved_complete_classes"] = protected_classes
    need(len(physical_inverses["transport.py"]["preserved_complete_functions"]) == 17
         and set(physical_inverses["transport.py"]["preserved_complete_classes"]) == {"WholeStream"},
         "all17 complete inherited transport helpers and its whole class remain byte-identical")
    need(workflow.decode().count("    timeout-minutes: 360\n") == 10,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "receiving-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES} | receiving_paths
    path_set |= {Path(path) for path in proof["complete_inputs"]}
    path_set |= {Path(path) for path in original_preflight["sources"]}
    path_set |= {ROOT / relative for relative in CORE_PINS}
    path_set |= {ROOT / relative for relative in workflow_pins}
    path_set |= {Path(path) for path in receiving_preflight["source_proof"]["complete_inputs"]}
    inputs = {str(path.resolve(strict=True)): identity(path.read_bytes()) for path in sorted(path_set)}
    need(constructor.derive() == (original_driver, derived_driver, driver_proof)
         and source.derive() == (originals, current, proof)
         and population.census() == population_code,
         "every entire producer and actual family population callable remains unchanged")
    for name, module in core_modules.items():
        need(source.live_code(module, (CORE / name).read_bytes(), str(CORE / name)) == core_codes[name],
             "every actual current numerical CodeType field remains unchanged through all source controls")
    for name, module in modules.items():
        need(source.live_code(module, physical[name], str(HERE / name)) == actual_codes[name],
             "actual physical family callable remains unchanged through preflight: " + name)
    need(source.live_code(self_module, physical["check.py"], str(HERE / "check.py"))
         == actual_codes["check.py"]
         and source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME) == driver_code
         and all(identity(Path(path).read_bytes()) == fact for path, fact in inputs.items()),
         "all complete source and actual recursive CodeType inputs remain stable")
    return dict(schema="heptatorch.reduction-legacy-session2487.family-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION_LEGACY_SESSION2487_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        complete_current_reduction_source_preflight=receiving_preflight,
        complete_actual_core_producer_codes=core_codes,
        complete_physical_receiving_inverses=physical_inverses,
        complete_physical_receiving_ledger=identity(receiving_ledger_raw),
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
        complete_original_cold_steps=original_preflight["complete_original_cold_steps"], sources=inputs,
        complete_preserved_source_and_toolchain_steps=preserved,
        complete_current_cold_steps=workflow_ledger["complete_current_cold_steps"],
        complete_added_cold_step_inverses=cold_derivations,
        complete_added_source_admission=workflow_ledger["complete_added_source_admission"],
        complete_workflow_source_pins=workflow_pins,
        complete_fresh_original_and_repaired_cold_images=4, native_identity_predicted=False,
        complete_inherited_support_inverses=original_preflight["complete_inherited_support_inverses"],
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
