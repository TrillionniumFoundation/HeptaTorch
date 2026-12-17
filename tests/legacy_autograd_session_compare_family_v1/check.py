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
        "bytes": 6180,
        "sha256": "11aa2b64ff960ac0c19fb6019b7ccc492fc5ae6039eefa5e59b910c5751e28b7"
    },
    "derive.py": {
        "bytes": 4155,
        "sha256": "6f7e074678bc8356b3b30edd76ae10a176927f887263b544f73d7955cc79d87b"
    },
    "join.py": {
        "bytes": 25171,
        "sha256": "9516d5db597edabb3ee961840b9d8fae3209a45b7a3bee2309309ccfda4c2b1a"
    },
    "population.py": {
        "bytes": 2199,
        "sha256": "33042a4922ac2a11265360c3a4c65839e66f88761a86de8304989c4fe3350964"
    },
    "run.py": {
        "bytes": 633,
        "sha256": "134a56ee4d71326893ba20c6b96d621d50898d7a82ad59a77aaae1764b012dd9"
    },
    "source-edits.json": {
        "bytes": 22359,
        "sha256": "3275314a26d44967b0d4e486449d3c960b53ef605c1c58e47e8fd14c84bc7e5b"
    },
    "sources.py": {
        "bytes": 16789,
        "sha256": "864c862fdb6f9db8bc7f47b43df04f5713a1bc976f75986a75a1a9af39c758ac"
    },
    "transport.py": {
        "bytes": 24522,
        "sha256": "fe4d710c7aaeb2f0f53b5d86500d5ce3937f24b86d3254b516baf6adb3b519ea"
    },
    "verify.py": {
        "bytes": 24116,
        "sha256": "491ed04a39be7d4b66b4985844114a870d7e429e0085224ef7dc50c1a64ff8aa"
    }
}
CORE_PINS = {
    "tests/legacy_autograd_session_compare_v1/base_cases.py": {
        "bytes": 5485,
        "sha256": "685030d0277fe5003c2f9bda583f55ba7064130a6fd8c2b6b9594d0071120eab"
    },
    "tests/legacy_autograd_session_compare_v1/build_binding.py": {
        "bytes": 11613,
        "sha256": "a7d5e15cca38ad7d7c3123b761b7572cfa2bf5adac7dcd7020bb231345587679"
    },
    "tests/legacy_autograd_session_compare_v1/cases.py": {
        "bytes": 2912,
        "sha256": "f13822a31f721481cf442643fc886be10d77ab720319ed6f765695b6bfb06a39"
    },
    "tests/legacy_autograd_session_compare_v1/collect_reference.py": {
        "bytes": 2482,
        "sha256": "d4cf1f0999a1be1d95b706ef4e8d235b97affc28173e0afcf0e49067c2a0267a"
    },
    "tests/legacy_autograd_session_compare_v1/controls.py": {
        "bytes": 5302,
        "sha256": "0e08aab81507edb42dd67dfb98b7f28c4879ffbc4beac76979aa5b218bca70fe"
    },
    "tests/legacy_autograd_session_compare_v1/default_cases.py": {
        "bytes": 4751,
        "sha256": "77dcdf92cb07383055c8633c34c617ebdbf5ff2de1c1b6fac8438103e77d85bb"
    },
    "tests/legacy_autograd_session_compare_v1/entry.py": {
        "bytes": 10043,
        "sha256": "363ff391a60e681507977909ce6da40ffd583a30d5caa715a5c5ec6bf62e98f5"
    },
    "tests/legacy_autograd_session_compare_v1/execute.py": {
        "bytes": 20033,
        "sha256": "87b6c4cbb2d85561f4ea36fc97cf9d69bd166e84058d95e3795d54df1f562421"
    },
    "tests/legacy_autograd_session_compare_v1/preflight.py": {
        "bytes": 13179,
        "sha256": "edb0ba86761e1566f3da75ce45bf1b41f673691c989771052b04db2d803b6f0b"
    },
    "tests/legacy_autograd_session_compare_v1/qualify.py": {
        "bytes": 25972,
        "sha256": "f07204e8c3632bb929f01896e373cad63adfd7e3cf938b24a3c630753c14f433"
    },
    "tests/legacy_autograd_session_compare_v1/reference.py": {
        "bytes": 6702,
        "sha256": "312e888fbcef0b4ccd39e7bcc0fd72b459275bfd5233fea06ee4261c9e8d7267"
    },
    "tests/legacy_autograd_session_compare_v1/replay.py": {
        "bytes": 21703,
        "sha256": "e38788d132242bf809058d8202952710460544b83d9dc4a11f5a227c128be69f"
    },
    "tests/legacy_autograd_session_compare_v1/replay_resources.py": {
        "bytes": 6903,
        "sha256": "ac336ccace74b8d2713f5a71fffe94e945a6d272a282a30c6a6871b9871553cc"
    },
    "tests/legacy_autograd_session_compare_v1/resources.py": {
        "bytes": 5810,
        "sha256": "ebb33fe5e337fff3dc798736a8806b731c78f0d9aca71b0760cd549d899308cd"
    },
    "tests/legacy_autograd_session_compare_v1/sources.py": {
        "bytes": 18873,
        "sha256": "ca4d0a5f4eccbc41e1067e3133ec050ac341de76cee251185d24fbe60d4f5a59"
    },
    "tests/legacy_autograd_session_compare_i64_v1/base_cases.py": {
        "bytes": 5371,
        "sha256": "4d933ef5319aeacf7882353987542a99892f08cb2a108de8ce2552e72e0c14ca"
    },
    "tests/legacy_autograd_session_compare_i64_v1/build_binding.py": {
        "bytes": 11613,
        "sha256": "a7d5e15cca38ad7d7c3123b761b7572cfa2bf5adac7dcd7020bb231345587679"
    },
    "tests/legacy_autograd_session_compare_i64_v1/cases.py": {
        "bytes": 1835,
        "sha256": "ce62a16ebae1922b4720b80d69deb8d6fdf73fe37d1da82b6d6ec1cd9fac161a"
    },
    "tests/legacy_autograd_session_compare_i64_v1/collect_reference.py": {
        "bytes": 2480,
        "sha256": "3873325cf28a40824e5a40f9359f57a729ea9d9dae3a4c31ca898c92cb9f8f2b"
    },
    "tests/legacy_autograd_session_compare_i64_v1/controls.py": {
        "bytes": 5300,
        "sha256": "95587d9a03d169138afe00d7bfee12c60688fa93a9277288889e1ec18d36c894"
    },
    "tests/legacy_autograd_session_compare_i64_v1/default_cases.py": {
        "bytes": 4741,
        "sha256": "9b819b28d283a6bea7ca878922f4a5ca3ddfbdf1f07849feba51a6f6812a5143"
    },
    "tests/legacy_autograd_session_compare_i64_v1/qualify.py": {
        "bytes": 25913,
        "sha256": "3bc867b7b0ac99b7888bda1d41d858e52ab6478d8c6afa12e569e84980c75a37"
    },
    "tests/legacy_autograd_session_compare_i64_v1/reference.py": {
        "bytes": 6657,
        "sha256": "11cf30521f3b49fa2aff9e8b8edba537899f391191e2431c045254fcd4b07d98"
    },
    "tests/legacy_autograd_session_compare_i64_v1/replay.py": {
        "bytes": 21508,
        "sha256": "d38a14c43fc2982ad0add182fd47a76568830751c5ff8e5ed29da29d1b417fd2"
    },
    "tests/legacy_autograd_session_compare_i64_v1/replay_resources.py": {
        "bytes": 6891,
        "sha256": "97254c9df9b8076e993cefeaa7bb0c66b2d029c8d4b85a73695905b93a69ddb6"
    },
    "tests/legacy_autograd_session_compare_i64_v1/resources.py": {
        "bytes": 5799,
        "sha256": "03d16cbfb35ad9928dcf9d113e7af52fae2d502cf5d1c1a6351347997cba8e28"
    },
    "tests/legacy_autograd_session_compare_v1/source-edits.json": {
        "bytes": 346663,
        "sha256": "106d657a146aeb389a35b8d65c86008f90fa1a8d286866d6c3419a785dcd81c3"
    },
    "tests/legacy_autograd_session_compare_v1/README.md": {
        "bytes": 5090,
        "sha256": "6b89a2ee591d9cf0a49ec68fb831dc082afdd47c388ac352d82a8911730ffa5a"
    },
    "tests/legacy_autograd_session_compare_v1/receiver-edits.json": {
        "bytes": 1054731,
        "sha256": "033bade4fddd21e48fdf2241cb61906970cfb15d53d3b45e604c1f779d607508"
    }
}
CORE = ROOT / "tests/legacy_autograd_session_compare_v1"
PARENT_CHECK = ROOT / "tests/canonical_leaf2483_compare_family_v1/check.py"
PARENT_CHECK_SHA = "5bbdd538f46b47b613023e83c44c913f302101cca77713e8a50666f6c5ebaccd"
PARENT_SOURCES = ROOT / "tests/rankn_int32_compare_v1/sources.py"
PARENT_SOURCES_SHA = "789370ff614bd85ebb0122fa09bb47f6247f0c1254d0e7e3f01bc9090c5067b3"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-compare-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-legacy-autograd-session-compare-family.yml"
OLD_WORKFLOW_SHA = "609098f0677be38545495b25370485e455198f2cef8d1592d34cead2dd37a197"
CANONICAL_COLD_WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-binary-family.yml"
OLD_ROOT = "hia-canonical-leaf2483-compare-family"
NEW_ROOT = "hia-legacy-autograd-session-compare-family"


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
    need(original_preflight["schema"] == "heptatorch.compare2483.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_COMPARISON2483_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 30
         and len(original_preflight["complete_original_cold_steps"]) == 9
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["source_control_count"] == 13
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["numerical_python_source_count"] == 26
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the entire original family, all30 source producers,13 parent controls and nine frozen cold/source steps still execute")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current binary core byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_comparison_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["schema"] == "heptatorch.legacy-session2487.compare-complete-numerical-source-preflight.v1"
         and receiving_preflight["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_I64_AND_INT32_COMPARISON_SOURCE"
         and receiving_preflight["complete_live_module_count"] == 26
         and receiving_preflight["source_entry_population_control_count"] == 8
         and receiving_preflight["complete_frozen2483_preflight"]["source_entry_population_control_count"] == 7
         and receiving_preflight["complete_frozen2483_preflight"]["receiving_functions"] == 2483
         and receiving_preflight["complete_original_I64_cases"] == 2566
         and receiving_preflight["complete_Int32_cases"] == 2569
         and receiving_preflight["complete_original_I64_calls"] == 15396
         and receiving_preflight["complete_Int32_calls"] == 15414
         and receiving_preflight["receiving_functions"] == 2487
         and receiving_preflight["complete_source_proof"]["complete_receiving_inverse_count"] == 27
         and receiving_preflight["complete_source_proof"]["complete_original_inverse_count"] == 24
         and receiving_preflight["complete_frozen2444_preflight"]["complete_live_module_count"] == 26
         and receiving_preflight["complete_frozen2444_preflight"]["source_entry_population_control_count"] == 7
         and not receiving_preflight["native_executed"] and not receiving_preflight["actual_Torch_executed"],
         "all26 current complete comparison modules,27 receiving and24 original inverses and all seven full-population controls")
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
         and population.value.__file__ == str(CORE / "execute.py")
         and not population_code["all_original_producer_relative_paths_preserved"]
         and population_code["current_receiving_producer_relative_paths_verified"]
         and population_code["original_paths_recovered_by_complete_source_inverse"],
         "two disjoint complete six-stage populations use exact current receiver paths and preserve all original paths by inverse")
    old_loop = source.loop_body(originals["population"], True)
    new_loop = source.loop_body(current["population"], True)
    restored_loop = new_loop
    for row in reversed(proof["complete_numerical_loop_receiver_edits"]):
        need(restored_loop.count(row["after"].encode()) == row["count"],
             "all five current entry paths and one current receipt status")
        restored_loop = restored_loop.replace(row["after"].encode(), row["before"].encode())
    need(restored_loop == old_loop
         and proof["entire_original_numerical_loop_restored_by_receiver_only_inverse"]
         and not proof["entire_original_numerical_loop_byte_identical"]
         and proof["complete_original_numerical_loop"] == {
             "bytes": 13489, "sha256": "eb2b41ca076a0bccb29d845149b1432094a326a3d67426e6384dccd587d87eb1"},
         "all original numeric/Owner/resource statements remain exact outside the two complete entry/status edits")
    core_codes, core_modules = {}, {}
    for relative in sorted(path for path in CORE_PINS if path.endswith(".py")):
        path = ROOT / relative
        module = load(path, "canonical2483_comparison_actual_" + path.parent.name + "_" + path.stem,
                      CORE_PINS[relative]["sha256"])
        core_modules[relative] = module
        core_codes[relative] = source.live_code(module, path.read_bytes(), str(path))
    need(len(core_codes) == 26, "all26 actual receiving modules use all19 immutable recursive CodeType fields")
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
         and workflow_ledger["schema"] == "heptatorch.compare2487.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_family_workflow_inverse"]
         and workflow_ledger["complete_original_cold_assertions_preserved"]
         and workflow_ledger["fresh_original2483_and_repaired2487_four_cold_admission_required"]
         and workflow_ledger["original_two_family_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_numerical_qualification_transferred"]
         and not workflow_ledger["new_native_identity_predicted"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-int32", "produce-i64", "read-int32", "read-i64", "join"],
         "entire original six-job workflow and complete fresh original/repaired four-cold admission")
    old_source = load(PARENT_SOURCES, "comparison_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    restored_workflow = workflow
    for change in reversed(workflow_ledger["edits"]):
        need(restored_workflow.count(change["after"].encode()) == change["count"],
             "every complete workflow global inverse multiplicity")
        restored_workflow = restored_workflow.replace(change["after"].encode(), change["before"].encode())
    need(restored_workflow == old_workflow, "every byte of the entire original workflow is restored globally")
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved_names = [
        "Check out the complete source constructors and inherited qualification code",
        "Check out the pinned HIA compiler source",
        "Preserve all original1025 source predicates and check the complete typed triangle union",
        "Preserve all1284 original source predicates and bind explicit public acquisition",
        "Preserve all1420 source predicates and bind all four private Int32 comparison bodies",
        "Parse every comparison producer and verify whole original custody before native construction",
        "Admit all complete family producers and six-job inverse before cold construction",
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
         and len(preserved) == 11, "all eleven entire original preflight and two-cold steps still execute")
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
    admission_name = "Admit every complete legacy-session comparison source before four cold builds"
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
    need(workflow_ledger["original_native_request_deadlines_and24MiB_limits_unchanged"]
         and workflow_ledger["all_final_original_pure_entry_mains_reexecuted"]
         and workflow_ledger["whole_actual_ELF_and_HIA_bytes_compared_at_join"]
         and workflow_ledger["original_cold_images"] == workflow_ledger["repaired_cold_images"] == 2
         and workflow_ledger["complete_cold_images"] == 4
         and workflow_ledger["native_compiler_linker_children"] == 180
         and workflow_ledger["complete_join_selected_members"] == 13,
         "all cold, independent raw-readback, exact image join and original resource obligations remain required")
    receiving_ledger_path = HERE / "receiving-edits.json"
    receiving_ledger_raw = receiving_ledger_path.read_bytes()
    receiving_ledger = json.loads(receiving_ledger_raw)
    need(receiving_ledger["schema"] == "heptatorch.compare2487.family-physical-receiving-inverses.v1"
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
        journal, rebuilt = [], original_raw
        for change in item["edits"]:
            before, after, count = change["before"].encode(), change["after"].encode(), change["count"]
            need(rebuilt.count(before) == count, "all recorded complete physical forward contexts")
            cursor = 0
            for _ in range(count):
                offset = rebuilt.index(before, cursor)
                journal.append([offset, change["before"], change["after"]])
                rebuilt = rebuilt[:offset] + after + rebuilt[offset + len(before):]
                cursor = offset + len(after)
        need(journal == item["positions"] and rebuilt == current_raw,
             "all physical positions are the exact sequential replacement journal")
        retained, classes = {}, {}
        if name.endswith(".py"):
            before_defs, after_defs = source.definitions(original_raw), source.definitions(current_raw)
            for qualified in item["preserved_complete_functions"]:
                need(qualified in before_defs and before_defs[qualified] == after_defs[qualified],
                     "whole unchanged original physical callable: " + name + ":" + qualified)
                retained[qualified] = identity(before_defs[qualified])
            for class_name in item.get("preserved_complete_classes", []):
                complete = []
                for raw in (original_raw, current_raw):
                    nodes = [node for node in ast.walk(ast.parse(raw))
                             if isinstance(node, ast.ClassDef) and node.name == class_name]
                    need(len(nodes) == 1, "one whole preserved physical class")
                    lines = raw.splitlines(keepends=True)
                    complete.append(b"".join(lines[nodes[0].lineno - 1:nodes[0].end_lineno]))
                need(complete[0] == complete[1], "entire original class and every method retained")
                classes[class_name] = identity(complete[0])
        else:
            need(not item["preserved_complete_functions"] and not item.get("preserved_complete_classes"),
                 "complete JSON and README inverses are checked as bytes, never compiled as Python")
        physical_inverses[name].update(complete_recorded_positions=journal,
            complete_global_inverse=True, unchanged_complete_functions=retained,
            unchanged_complete_classes=classes)
    need(workflow.decode().count("    timeout-minutes: 360\n") == 6,
         "every complete cold, family production, pure readback and join job has a separate host budget")
    path_set = {HERE / name for name in sorted(OWN_PYTHON)}
    path_set |= {HERE / name for name in ("source-edits.json", "receiving-edits.json", "workflow-edits.json", "README.md")}
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES, CANONICAL_COLD_WORKFLOW}
    path_set |= {Path(path) for path in proof["complete_inputs"]}
    path_set |= {Path(path) for path in original_preflight["sources"]}
    path_set |= {ROOT / relative for relative in CORE_PINS}
    path_set |= {ROOT / relative for relative in workflow_pins}
    path_set |= {Path(path) for path in receiving_preflight["complete_source_proof"]["complete_inputs"]}
    path_set |= {Path(path) for path in receiving_preflight["complete_native_source_inputs"]}
    inputs = {str(path.resolve(strict=True)): identity(path.read_bytes()) for path in sorted(path_set)}
    need(constructor.derive() == (original_driver, derived_driver, driver_proof)
         and source.derive() == (originals, current, proof)
         and population.census() == population_code,
         "every entire producer and actual family population callable remains unchanged")
    for relative, module in core_modules.items():
        path = ROOT / relative
        need(source.live_code(module, path.read_bytes(), str(path)) == core_codes[relative],
             "every actual receiving core CodeType field unchanged through source controls")
    for name, module in modules.items():
        need(source.live_code(module, physical[name], str(HERE / name)) == actual_codes[name],
             "actual physical family callable remains unchanged through preflight: " + name)
    need(source.live_code(self_module, physical["check.py"], str(HERE / "check.py"))
         == actual_codes["check.py"]
         and source.live_code(driver, derived_driver, constructor.COMPILE_FILENAME) == driver_code
         and all(identity(Path(path).read_bytes()) == fact for path, fact in inputs.items()),
         "all complete source and actual recursive CodeType inputs remain stable")
    return dict(schema="heptatorch.compare2487.family-source-preflight.v1",
        status="PASS_COMPLETE_COMPARISON2487_FAMILY_SOURCES_AND_WORKFLOW",
        complete_parent_source_preflight=original_preflight, complete_entire_source_inverse=proof,
        complete_current_comparison_source_preflight=receiving_preflight,
        complete_actual_core_producer_codes=core_codes, complete_physical_receiving_inverses=physical_inverses,
        complete_physical_receiving_ledger=identity(receiving_ledger_raw),
        driver_source_inverse=driver_proof, actual_derived_driver_code=driver_code,
        complete_actual_population_code=population_code, actual_family_producer_codes=actual_codes,
        actual_physical_launcher=identity(physical["run.py"]),
        complete_actual_launcher_helper=actual_codes["derive.py"],
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=9,
        original_numerical_python_source_count=30, current_numerical_python_source_count=26,
        all19_live_CodeType_fields_required=True,
        all_typed_constant_bits_preserved=True, typed_constant_controls_rejected=constant_controls,
        source_controls_rejected=source_controls, complete_original_workflow_inverse=workflow_inverse,
        complete_original_cold_steps=original_preflight["complete_original_cold_steps"],
        complete_preserved_source_and_toolchain_steps=preserved,
        complete_current_canonical_cold_step_inverses=cold_derivations, sources=inputs,
        original_cold_images_required=2, repaired_cold_images_required=2,
        complete_cold_images_required=4, new_native_identity_predicted=False,
        complete_current_workflow_pins=workflow_pins,
        each_original_family_selected_without_modifying_numeric_loop=False,
        each_original_numerical_statement_preserved_by_receiver_entry_and_status_inverse=True,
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
