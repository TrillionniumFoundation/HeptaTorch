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
        "bytes": 6182,
        "sha256": "020f872187639eb4b23f1dca8340ce39640fa4a97689a72e79c6f3d085500947"
    },
    "derive.py": {
        "bytes": 4360,
        "sha256": "0205857b9e4b93c2d5dc82fc6a25d7a283288ab388eed55fbbce55881d238047"
    },
    "join.py": {
        "bytes": 24422,
        "sha256": "70ddabf0ecb0b9e8b9e6cde4f04be9cb204f39d1ed910665b9a0fcb47a275923"
    },
    "population.py": {
        "bytes": 2146,
        "sha256": "3e330a6ccd0b60369df682cfd0f42c8b70f05c540cd4abc2a2f24f5a10368454"
    },
    "run.py": {
        "bytes": 634,
        "sha256": "5acf597573d0e917890f0c7564e41da550e039b3d4aa5d5c80395a3107c24680"
    },
    "source-edits.json": {
        "bytes": 30471,
        "sha256": "01e7c9f9b8498219cc31f2c9b0eb3ed299972a085ee57d59519bf463dc4e8952"
    },
    "sources.py": {
        "bytes": 20390,
        "sha256": "8f7736e117814e1774f01df9639a1a17a812234b72247357a4ebcf19d71a1143"
    },
    "transport.py": {
        "bytes": 24546,
        "sha256": "9e04c97966d1a50f65c5bffa32a800eeea9b1cb05924085b5f19182df3077c01"
    },
    "verify.py": {
        "bytes": 39714,
        "sha256": "90475423a4ab9150aa26304479d184ab3d43f687392dbb59aafa4d31fc31526b"
    }
}
CORE_PINS = {
    "tests/canonical_leaf2483_reduction_v1/arithmetic.py": {
        "bytes": 4510,
        "sha256": "088c50044d50fac76d4dd5882611f8b510dbc0105fb79c6f9bcd34de4735909f"
    },
    "tests/canonical_leaf2483_reduction_v1/base_cases.py": {
        "bytes": 4289,
        "sha256": "e2c028eaac10e07cd5fe874e8a64aebdf84f8c5d75a277702e8c823983423512"
    },
    "tests/canonical_leaf2483_reduction_v1/build_binding.py": {
        "bytes": 4986,
        "sha256": "acce04c938e3c0a0ffb650c81b44500df83d0914441dcd3c113d75afa04b9f36"
    },
    "tests/canonical_leaf2483_reduction_v1/cases.py": {
        "bytes": 4517,
        "sha256": "d1913a708b67c4789a0f88756fcc81c5873cbf41e42cd00c847725e5a662aa97"
    },
    "tests/canonical_leaf2483_reduction_v1/collect_reference.py": {
        "bytes": 5618,
        "sha256": "7522afa82a1194d9da303562f786dab40edaaa925d930ba8a27e4ad361199819"
    },
    "tests/canonical_leaf2483_reduction_v1/controls.py": {
        "bytes": 11045,
        "sha256": "85eeae9874050b79c9a8bc6b9a21fb8bfa2972bb90b01be78c5260954125cb9e"
    },
    "tests/canonical_leaf2483_reduction_v1/dim_cases.py": {
        "bytes": 3265,
        "sha256": "8a246757974eeeda0e2f160c81e8e10010f77ac39faf9d5ac412b8c2932d4da9"
    },
    "tests/canonical_leaf2483_reduction_v1/entry.py": {
        "bytes": 6238,
        "sha256": "5ae48493260ec7af7dde453244914058e9c18b8ca3ff9504cbeb16088bae107d"
    },
    "tests/canonical_leaf2483_reduction_v1/execute.py": {
        "bytes": 23136,
        "sha256": "8d77d0376d045ef3eb9a0418a79378b1f16c662e93b5c1b7a9fec84a229bc511"
    },
    "tests/canonical_leaf2483_reduction_v1/i64.py": {
        "bytes": 2739,
        "sha256": "5ed624ae1486a4195bd2bd5752a7642b1da4e2f287ea42d73f27a933db4fc80b"
    },
    "tests/canonical_leaf2483_reduction_v1/multi_cases.py": {
        "bytes": 3603,
        "sha256": "664ac492848983c779e48a755ad08f3c592eb380b505f7b78eee010ccdfd6c11"
    },
    "tests/canonical_leaf2483_reduction_v1/native_support.py": {
        "bytes": 27276,
        "sha256": "ab8f96959afc27aad300675652322c4b4c258fd48df05210c1a914b3d7d27d3f"
    },
    "tests/canonical_leaf2483_reduction_v1/native.py": {
        "bytes": 7713,
        "sha256": "738c7059501ac4791bf7734e290d3d38325826b4bc2961bbf8ab46c21b372953"
    },
    "tests/canonical_leaf2483_reduction_v1/numerical.py": {
        "bytes": 12289,
        "sha256": "0758707cc29c5dcf52e2db73ae41fe7b29f22bca3cd1855ec2e377715d6422aa"
    },
    "tests/canonical_leaf2483_reduction_v1/preflight.py": {
        "bytes": 13361,
        "sha256": "1b179d4529c8f69cfdc3beb8789f379f8e128147e510ba96f16cb8f33624ec2d"
    },
    "tests/canonical_leaf2483_reduction_v1/raw_reader.py": {
        "bytes": 11261,
        "sha256": "d04e8a553b09393f992d523c0d1d1ec6b9e828ac839989087b30aae0c94ca7f4"
    },
    "tests/canonical_leaf2483_reduction_v1/README.md": {
        "bytes": 3828,
        "sha256": "72eda6f6447fcfdf78da08c6cc5b8ac8e123a9258ceac52f41bb91ef8298c226"
    },
    "tests/canonical_leaf2483_reduction_v1/receiver-edits.json": {
        "bytes": 99676,
        "sha256": "b2af3d941ab32647e2e83512d58ccf3971246208ebfdb85adb52ab0775a3a149"
    },
    "tests/canonical_leaf2483_reduction_v1/reference_reader.py": {
        "bytes": 7543,
        "sha256": "7c96fb65a65465347f2f76fde45a2e5b8f233b2037ed67e8d50b675df197b464"
    },
    "tests/canonical_leaf2483_reduction_v1/reference.py": {
        "bytes": 9230,
        "sha256": "b3c84fca307e4de30503564b7dfa948c999d9fa187854d21cf61bc96bbf21914"
    },
    "tests/canonical_leaf2483_reduction_v1/replay.py": {
        "bytes": 29461,
        "sha256": "813d8e3eac05f1581b9663b5b847b1d09fe11b4188f5de47eca29768d1d457b0"
    },
    "tests/canonical_leaf2483_reduction_v1/resources.py": {
        "bytes": 10153,
        "sha256": "c8c373c282432cb019e3cf65ce7c8907e1c878b3f2a4924dd052af81e90a20f3"
    },
    "tests/canonical_leaf2483_reduction_v1/source-edits.json": {
        "bytes": 38125,
        "sha256": "530a0de78caa14f600617fe7d5da5775b7dd1bc6fd1a181019ea9204da2b4f9b"
    },
    "tests/canonical_leaf2483_reduction_v1/sources.py": {
        "bytes": 20823,
        "sha256": "429f50a69fee0f79f7b671f5cf2aee713e1e30651d4648bfef30e3d915cabc16"
    },
    "tests/canonical_leaf2483_reduction_v1/wire.py": {
        "bytes": 23819,
        "sha256": "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d"
    },
    "tests/canonical_leaf2483_binary_v1/binding.py": {
        "bytes": 36510,
        "sha256": "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
    }
}
CORE = ROOT / "tests/canonical_leaf2483_reduction_v1"
PARENT_CHECK = ROOT / "tests/typed_triangle_int32_reduction_family_v1/check.py"
PARENT_CHECK_SHA = "49238da86d1268e8c042c0834fd843c41b305fa7746f16bbe919af1a4d6eec3e"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py"
PARENT_SOURCES_SHA = "b7e31b58b12b693ebe761c29c45343cfeaa440b2fe79065f44b38706be9d7d13"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-reduction-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-canonical-leaf2483-reduction-family.yml"
OLD_WORKFLOW_SHA = "04feea0e66d8e3088e8bf5db60b10092dc626e513b6793b43d7fab40dcfd9c1c"
OLD_ROOT = "hia-typed-triangle-int32-reduction-family"
NEW_ROOT = "hia-canonical-leaf2483-reduction-family"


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
    need(original_preflight["schema"] == "heptatorch.reduction2440.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_REDUCTION2440_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 22
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and len(original_preflight["complete_original_cold_steps"]) == 8
         and original_preflight["original_source_control_count"] == 11
         and original_preflight["original_host_budget_control_count"] == 5
         and original_preflight["complete_parent_source_preflight"]["own_python_source_count"] == 4
         and len(original_preflight["complete_parent_source_preflight"]["source_controls_rejected"]) == 11
         and original_preflight["complete_parent_source_preflight"]["host_budget_control_count"] == 5
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the complete frozen family checker retains its four-plus-twenty-two ancestors and every source, budget and workflow control")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current numerical core and shared binding byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_reduction_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT"
         and receiving_preflight["source_proof"]["schema"] == "heptatorch.canonical-leaf2483.reduction-complete-source-proof.v1"
         and receiving_preflight["source_proof"]["complete_python_sources"] == 22
         and receiving_preflight["source_proof"]["complete_original_inverse_count"] == 11
         and receiving_preflight["source_proof"]["complete_receiving_inverse_count"] == 24
         and receiving_preflight["negative_controls"] == len(receiving_preflight["complete_source_counterexamples"]) == 12
         and receiving_preflight["receiving_negative_controls"] == len(receiving_preflight["complete_receiving_counterexamples"]) == 24
         and len(receiving_preflight["complete_CLI_main_guards"]) == 16
         and len(receiving_preflight["CLI_guard_counterexamples"]) == 3
         and receiving_preflight["I64_receiving_guard_controls"] == len(receiving_preflight["I64_receiving_guard_counterexamples"]) == 2
         and receiving_preflight["current_receiving_functions"] == 2483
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
         and encoded(numerical["source_proof"]["complete_frozen2440_source_proof"]) ==
             encoded(original_preflight["complete_original_numerical_source_preflight"]["source_proof"]),
         "the actual population returns the complete current preflight and preserves the entire frozen2440 source proof")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_I64_numerical_loop_byte_identical"]
         and proof["complete_original_I64_numerical_loop"] == {
             "bytes":9670,"sha256":"52d5a3b4d8b21d9f38e2b0443a3f488c134a7058fc0301014cc0014c5629fea3"}
         and source.int32_body(originals["population"], False) == source.int32_body(current["population"], True)
         and proof["entire_original_Int32_block_only_four_space_guard"]
         and proof["complete_original_Int32_numerical_block"] == {
             "bytes":5490,"sha256":"99182924a7d13a47c1a7fac7df7c53e41b30853c761180de36a2f5d5e5eecd2e"},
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
    need(identity(old_workflow) == dict(bytes=318108,sha256=OLD_WORKFLOW_SHA)
         and workflow_ledger["schema"] == "heptatorch.reduction2483.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_family_workflow_inverse"]
         and workflow_ledger["complete_original_cold_assertions_retained_in_frozen_parent"]
         and workflow_ledger["fresh2483_union_and_canonical_two_cold_admission_required"]
         and workflow_ledger["original_reduction_numerical_blocks_retained_by_inverse"]
         and not workflow_ledger["old_cancelled_workflow_reclassified"]
         and not workflow_ledger["old_numerical_qualification_transferred"]
         and workflow_ledger["new_execution_stages"] ==
             ["cold", "produce-all", "produce-dim", "produce-multi", "produce-int32",
              "read-all", "read-dim", "read-multi", "read-int32", "join"],
         "the entire frozen ten-job family is retained with explicit fresh2483 ancestry and both complete cold images")
    old_source = load(PARENT_SOURCES, "reduction_family_original_whole_inverse_reader", PARENT_SOURCES_SHA)
    workflow_inverse = old_source.verify_derivation(old_workflow, workflow, workflow_ledger)
    source.global_inverse(old_workflow, workflow, workflow_ledger["edits"])
    old_steps, current_steps = steps(old_workflow), steps(workflow)
    preserved = {}
    for name in (
        "Check out the complete source constructors and inherited qualification code",
        "Check out the pinned HIA compiler source",
        "Preserve all original1025 source predicates and check the complete typed triangle union",
        "Preserve all1284 original source predicates and bind explicit public acquisition",
        "Parse all complete reduction numerical and independent coordinator sources",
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
         and workflow_ledger["original5400_and14400_host_budgets_preserved"]
         and workflow_ledger["all_seven_original_final_pure_entry_mains_reexecuted"]
         and workflow_ledger["whole_actual_ELF_and_HIA_bytes_compared_at_join"],
         "all current source/cold and original complete resource/pure obligations remain required")
    receiving_ledger_path = HERE / "receiving-edits.json"
    receiving_ledger_raw = receiving_ledger_path.read_bytes()
    receiving_ledger = json.loads(receiving_ledger_raw)
    need(receiving_ledger["schema"] == "heptatorch.reduction2483.family-physical-receiving-inverses.v1"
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
    return dict(schema="heptatorch.reduction2483.family-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION2483_FAMILY_SOURCES_AND_WORKFLOW",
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
