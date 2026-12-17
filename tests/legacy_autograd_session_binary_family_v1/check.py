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
        "sha256": "ab0410ab8197d4ee2861be3b98226307946719e1806ceb3b43dbbe6cba57db1d"
    },
    "derive.py": {
        "bytes": 4139,
        "sha256": "5d71a41ffbf9ffa304092bd9e689877ed0451100fc51eca2329788d48bf1926f"
    },
    "join.py": {
        "bytes": 25270,
        "sha256": "7070e2b9fa7e43179c56bc0b8a0e14dd0a7813aaee570212fdbe5c78c1a2d103"
    },
    "population.py": {
        "bytes": 2190,
        "sha256": "e51787bea612a41248d98d29662def92912f300bf432010de86bee0ef2d74248"
    },
    "run.py": {
        "bytes": 628,
        "sha256": "b35da31eb0f0f12f85c100c31dcc8db2a3e6f3b1751cb32a7637cb2636e03b25"
    },
    "source-edits.json": {
        "bytes": 20759,
        "sha256": "3ce7d87575c7f64116c39c5654bb88cfcd45a238677d8999259f13d89c725e52"
    },
    "sources.py": {
        "bytes": 16394,
        "sha256": "abed4b1072d2a9aa0f08b3d50881035ecbd4c413cc8d0c7bf556a2f6e7675d49"
    },
    "transport.py": {
        "bytes": 24508,
        "sha256": "e1abc170b37d75b3b01463785fbf4fa82261d5b9fbcefd565c1a3805c7638e0e"
    },
    "verify.py": {
        "bytes": 24777,
        "sha256": "bef74d945c7655b78a14fc1d159bb53b5ce60e26b3ba0ffcbbd1eb9afd203ca4"
    }
}
CORE_PINS = {
    "tests/legacy_autograd_session_binary_v1/base_cases.py": {
        "bytes": 5416,
        "sha256": "7d9569795528ffde7e83c814f98a81646dac258742497252bd388a26a481776a"
    },
    "tests/legacy_autograd_session_binary_v1/cases.py": {
        "bytes": 4819,
        "sha256": "c47fcb936e4b6d011c58aefe131fe9f5a3a33c2eaea848acbf9283e93a5bb623"
    },
    "tests/legacy_autograd_session_binary_v1/collect_huge_empty_reference.py": {
        "bytes": 2496,
        "sha256": "12bb328683b4bd53378c4d45ba06b2fea662ee335dd80411882d8509ec3c93b9"
    },
    "tests/legacy_autograd_session_binary_v1/collect_reference.py": {
        "bytes": 2489,
        "sha256": "37a0693539d7a94d14b271c4079e083a4b4d20afda33d74ee35c27fa599d25da"
    },
    "tests/legacy_autograd_session_binary_v1/compare_huge_empty.py": {
        "bytes": 8676,
        "sha256": "8178f7f8f28ae6ae940de3ccff716dd82b0d89db4dfc77793b5bec52ac4abdaa"
    },
    "tests/legacy_autograd_session_binary_v1/geometry_control.py": {
        "bytes": 16491,
        "sha256": "1772e0432b6585046ffe5456c8b595553c0a71de1eae44c7f480ba13bb9c3a97"
    },
    "tests/legacy_autograd_session_binary_v1/huge_empty_reference.py": {
        "bytes": 4726,
        "sha256": "55d7244960ba25b072fd4f00539d84f68b3d2b75c84fd0c4b6ba4c8b71c91e06"
    },
    "tests/legacy_autograd_session_binary_v1/i64_compare_huge_empty.py": {
        "bytes": 8647,
        "sha256": "a5fd4c0a4ee57186db6efc5b5ff9bf7fccc7985a9e112d4e72c80888d8ab9d96"
    },
    "tests/legacy_autograd_session_binary_v1/i64_geometry_control.py": {
        "bytes": 16354,
        "sha256": "f6762a9eea22fa5685d190d0bf4b874531191259156cac4e22220c74e8fe4727"
    },
    "tests/legacy_autograd_session_binary_v1/i64_qualify.py": {
        "bytes": 27109,
        "sha256": "b571c53a1bd2376d7f27bc4d93822b8f77e8c8d8b3fbab6ef5980faaeb7b41e1"
    },
    "tests/legacy_autograd_session_binary_v1/qualify.py": {
        "bytes": 27213,
        "sha256": "165da8195ccd68effd2e569e4759051a16e00cf8fd62f36c81625f9a4e11209a"
    },
    "tests/legacy_autograd_session_binary_v1/reference.py": {
        "bytes": 6903,
        "sha256": "1426711d5d5615401b92c40c7bbc1d70e73de0ee634e0198bfb041f25fd3869f"
    },
    "tests/legacy_autograd_session_binary_v1/replay.py": {
        "bytes": 20522,
        "sha256": "29122a39f01db746d3b6da7d41561443eeec87f3c6b015e5fe59c5ce278fc2eb"
    },
    "tests/legacy_autograd_session_binary_v1/support.py": {
        "bytes": 27075,
        "sha256": "8b4b750b28a8a0cd6029eeeb19658869f2eca76574bb4e214dc725402edf1da6"
    },
    "tests/legacy_autograd_session_binary_v1/wire.py": {
        "bytes": 23819,
        "sha256": "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d"
    },
    "tests/legacy_autograd_session_binary_v1/entry.py": {
        "bytes": 9931,
        "sha256": "160800e0acdd70a4961184eb4623cc6ba7e2065c05d57be12564c6f11d830c61"
    },
    "tests/legacy_autograd_session_binary_v1/binding.py": {
        "bytes": 40185,
        "sha256": "a484e7c63d21c84ed1cf144b11156d13cc57ba3609fa6fc4b96db139dd3c81f9"
    },
    "tests/legacy_autograd_session_binary_v1/build_binding.py": {
        "bytes": 9997,
        "sha256": "4b00b0f6e0e7c68ad9a547ba10d0a2a51ba1df79d516ca394b944eb62933c0de"
    },
    "tests/legacy_autograd_session_binary_v1/source-edits.json": {
        "bytes": 323558,
        "sha256": "50aae5aedab4baf6ee7de1e71c88fbf9294e255328b633554ad59099f254dd40"
    },
    "tests/legacy_autograd_session_binary_v1/sources.py": {
        "bytes": 20130,
        "sha256": "03e74afafa69dd37516a83c58e026235e35cca466b129ff0921b03e6d5724f87"
    },
    "tests/legacy_autograd_session_binary_v1/preflight.py": {
        "bytes": 14034,
        "sha256": "539f0fc0857bbf22c45b0e270099e3af997c083c73729085f9e8e27b95661e14"
    },
    "tests/legacy_autograd_session_binary_v1/execute.py": {
        "bytes": 21903,
        "sha256": "42ec1e4fef6032e3ae8375b519fc726d498e927b8c619b3d950b78d6ffb9a69e"
    },
    "tests/legacy_autograd_session_binary_v1/README.md": {
        "bytes": 5791,
        "sha256": "1574f14326b9347a170ec13b93fba0501e491a7d7dcde54e0ea71170d3c95160"
    },
    "tests/legacy_autograd_session_binary_v1/receiver-edits.json": {
        "bytes": 1105752,
        "sha256": "0a3424feb0e8216e634d4580539fa0f17e5b1ebdb5902c02f9e4600536c7dc21"
    }
}
CORE = ROOT / "tests/legacy_autograd_session_binary_v1"
PARENT_CHECK = ROOT / "tests/canonical_leaf2483_binary_family_v1/check.py"
PARENT_CHECK_SHA = "b85d68a56e69974e95be3f458219e7e0671d98fb28c90c63e51ad6422a01ec4c"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_binary_v1/sources.py"
PARENT_SOURCES_SHA = "88f02ebb1bdb1c54475c28a838d11f4c348bac78bbf59583c96363b9216fec0b"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-binary-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-legacy-autograd-session-binary-family.yml"
OLD_WORKFLOW_SHA = "0c47aec82c309d089bc4d30bcfee4aae98a9ac283f53c9656a2989e7a565dad7"
OLD_ROOT = "hia-canonical-leaf2483-binary-family"
NEW_ROOT = "hia-legacy-autograd-session-binary-family"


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
    need(original_preflight["schema"] == "heptatorch.binary2483.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_BINARY2483_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 24
         and len(original_preflight["complete_original1420_cold_steps"]) == 8
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["original_cold_workflow_assertions"] == 1420
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the entire frozen family and its original source,1420-assertion,private and numeric admission still execute")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current binary core byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_binary_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["schema"] == "heptatorch.legacy-session2487.binary-complete-source-preflight.v1"
         and receiving_preflight["Python_sources"] == 21
         and receiving_preflight["complete_frozen2483_source_preflight"]["Python_sources"] == 21
         and receiving_preflight["original_and_repaired_four_cold_admission_required"]
         and not receiving_preflight["original2483_numerical_qualification_transferred"]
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
             "bytes": 11765, "sha256": "f6949f73883f91b7e3bff7871d82d7d33c3a852eb9f1524b18fbe6adfdc4855a"},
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
         and workflow_ledger["schema"] == "heptatorch.binary2487.family-workflow-source-inverse.v1"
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
    old_source = load(PARENT_SOURCES, "binary_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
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
        "Parse all twenty-four binary numerical and independent coordinator sources",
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
    admission_name = "Admit every complete legacy-session binary source before four cold builds"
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
    need(receiving_ledger["schema"] == "heptatorch.binary2487.family-physical-receiving-inverses.v1"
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
    path_set |= {OLD_WORKFLOW, WORKFLOW, PARENT_CHECK, PARENT_SOURCES}
    path_set |= {Path(path) for path in proof["complete_inputs"]}
    path_set |= {Path(path) for path in original_preflight["sources"]}
    path_set |= {ROOT / relative for relative in CORE_PINS}
    path_set |= {ROOT / relative for relative in workflow_pins}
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
    return dict(schema="heptatorch.binary2487.family-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2487_FAMILY_SOURCES_AND_WORKFLOW",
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
        complete_preserved_source_and_toolchain_steps=preserved,
        complete_current_cold_step_inverses=cold_derivations, sources=inputs,
        original_cold_images_required=2, repaired_cold_images_required=2,
        complete_cold_images_required=4, new_native_identity_predicted=False,
        complete_current_workflow_pins=workflow_pins,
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
