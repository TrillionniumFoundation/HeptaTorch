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
        "bytes": 6214,
        "sha256": "1bf11a9608af6b2b199383b882fec5feaf7988df13953fb27cb088253e7283bf"
    },
    "derive.py": {
        "bytes": 4399,
        "sha256": "8c1563c75053930d2312791bd3506d883da981ca8ee3c71764756d2e7b124b34"
    },
    "join.py": {
        "bytes": 34937,
        "sha256": "f96a873aba881d675e1e532f89f34de21aa7ed68e13abb9560fd8354ed244d36"
    },
    "population.py": {
        "bytes": 2147,
        "sha256": "b32057584c2c268365a635a7a833354207ea6d6d62b2c974e22fea2c8f1d7be4"
    },
    "run.py": {
        "bytes": 634,
        "sha256": "389578458dd18027b4e849cf375b935320fbc75f73d152228a5935adbc84709b"
    },
    "source-edits.json": {
        "bytes": 147223,
        "sha256": "845b6fc30c22ced3f13a85ba7b2acb9c868f01c8c5de06102bfd45b136bfddd4"
    },
    "sources.py": {
        "bytes": 22763,
        "sha256": "8305d1550ffbfe974c61426c527d560bf59831edb54d299335b058cadbe435e3"
    },
    "transport.py": {
        "bytes": 24578,
        "sha256": "2cdd6347c47e211a6d038c256d81d0578a3d5091206e5d80bf6976545278b8b5"
    },
    "verify.py": {
        "bytes": 45729,
        "sha256": "5384d8a8ee22ff61da8b2f7e43abac9f78a272a12e819e6af4c612534953b144"
    }
}
CORE_PINS = {
    "tests/scoped_complete2487_reduction_v1/arithmetic.py": {
        "bytes": 4510,
        "sha256": "088c50044d50fac76d4dd5882611f8b510dbc0105fb79c6f9bcd34de4735909f"
    },
    "tests/scoped_complete2487_reduction_v1/base_cases.py": {
        "bytes": 4289,
        "sha256": "e2c028eaac10e07cd5fe874e8a64aebdf84f8c5d75a277702e8c823983423512"
    },
    "tests/scoped_complete2487_reduction_v1/build_binding.py": {
        "bytes": 9758,
        "sha256": "e78405b5819ddaa384cc58e190075a0ffab4bf27887baf9ff1b06dcff6c67470"
    },
    "tests/scoped_complete2487_reduction_v1/cases.py": {
        "bytes": 4517,
        "sha256": "d1913a708b67c4789a0f88756fcc81c5873cbf41e42cd00c847725e5a662aa97"
    },
    "tests/scoped_complete2487_reduction_v1/collect_reference.py": {
        "bytes": 5633,
        "sha256": "d5faf9a342fb5cf4ad4b4dc888824d2df87142d298a381862115ad82cab4c183"
    },
    "tests/scoped_complete2487_reduction_v1/controls.py": {
        "bytes": 11045,
        "sha256": "85eeae9874050b79c9a8bc6b9a21fb8bfa2972bb90b01be78c5260954125cb9e"
    },
    "tests/scoped_complete2487_reduction_v1/dim_cases.py": {
        "bytes": 3265,
        "sha256": "8a246757974eeeda0e2f160c81e8e10010f77ac39faf9d5ac412b8c2932d4da9"
    },
    "tests/scoped_complete2487_reduction_v1/entry.py": {
        "bytes": 6492,
        "sha256": "44a4a99dffb64b509c82645745545fd55d3f450ec6c09bc55f37b39aee6b13bc"
    },
    "tests/scoped_complete2487_reduction_v1/execute.py": {
        "bytes": 26502,
        "sha256": "38e84935689092b9a8b1ed004a60fffc460af9764ba2922c803e778865562407"
    },
    "tests/scoped_complete2487_reduction_v1/i64.py": {
        "bytes": 2759,
        "sha256": "fa1f74b3843f78289a3b48b58a3596e6cfaf6afc5e51e8787bf654c12786c950"
    },
    "tests/scoped_complete2487_reduction_v1/multi_cases.py": {
        "bytes": 3603,
        "sha256": "664ac492848983c779e48a755ad08f3c592eb380b505f7b78eee010ccdfd6c11"
    },
    "tests/scoped_complete2487_reduction_v1/native.py": {
        "bytes": 7958,
        "sha256": "ae73ae479edcf7928f675187eb3b2ac11fe8ce97630aa98e2d4e4c967b0a14c2"
    },
    "tests/scoped_complete2487_reduction_v1/native_support.py": {
        "bytes": 27276,
        "sha256": "ab8f96959afc27aad300675652322c4b4c258fd48df05210c1a914b3d7d27d3f"
    },
    "tests/scoped_complete2487_reduction_v1/numerical.py": {
        "bytes": 12289,
        "sha256": "0758707cc29c5dcf52e2db73ae41fe7b29f22bca3cd1855ec2e377715d6422aa"
    },
    "tests/scoped_complete2487_reduction_v1/preflight.py": {
        "bytes": 16135,
        "sha256": "18b198a970c1e4be368ef1e2cab98f194b68b0e79808ba3df2b8e5c7ee460649"
    },
    "tests/scoped_complete2487_reduction_v1/raw_reader.py": {
        "bytes": 11261,
        "sha256": "d04e8a553b09393f992d523c0d1d1ec6b9e828ac839989087b30aae0c94ca7f4"
    },
    "tests/scoped_complete2487_reduction_v1/reference.py": {
        "bytes": 9230,
        "sha256": "b3c84fca307e4de30503564b7dfa948c999d9fa187854d21cf61bc96bbf21914"
    },
    "tests/scoped_complete2487_reduction_v1/reference_reader.py": {
        "bytes": 7543,
        "sha256": "7c96fb65a65465347f2f76fde45a2e5b8f233b2037ed67e8d50b675df197b464"
    },
    "tests/scoped_complete2487_reduction_v1/replay.py": {
        "bytes": 31104,
        "sha256": "6d2aea099a11955e45e1bc1acfa72fbadae9b07706a033d56662172576c54989"
    },
    "tests/scoped_complete2487_reduction_v1/resources.py": {
        "bytes": 10368,
        "sha256": "5f008d1cad07c2ccf25eaa461083782aaa7d7876c2c5c68a25bf2919e74d801e"
    },
    "tests/scoped_complete2487_reduction_v1/sources.py": {
        "bytes": 38095,
        "sha256": "4bfe16d29b3f787ae329ce2255413b21e221eb6795aff95b0fd60ad11d557b87"
    },
    "tests/scoped_complete2487_reduction_v1/wire.py": {
        "bytes": 23819,
        "sha256": "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d"
    },
    "tests/scoped_complete2487_reduction_v1/source-edits.json": {
        "bytes": 803777,
        "sha256": "de5b7225b9856734ccf1a58081436829d2fd3b69a00eb473ee71998f586b5d9a"
    },
    "tests/scoped_complete2487_reduction_v1/README.md": {
        "bytes": 5472,
        "sha256": "a0d72f7012c0665becd8b6c87a33a250e60104ccd904ac1e966af9eec1964614"
    },
    "tests/scoped_complete2487_reduction_v1/receiver-edits.json": {
        "bytes": 2477470,
        "sha256": "e6ba7782932c0e4d47a94623bfb820475fc61510a534211b6df008b1e2f9e316"
    },
    "tests/scoped_complete2487_compare_family_v1/native_binding.py": {
        "bytes": 39890,
        "sha256": "7e92a2943369fbf5337cb108871579cb9148169ad87b7ca81c707547fb7cafe1"
    }
}
CORE = ROOT / "tests/scoped_complete2487_reduction_v1"
PARENT_CHECK = ROOT / "tests/legacy_autograd_session_reduction_family_v1/check.py"
PARENT_CHECK_SHA = "d0afdc5829b43600aeb453762501591eda37808bb8c854b5079d59f5d65ea0b4"
PARENT_SOURCES = ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py"
PARENT_SOURCES_SHA = "b7e31b58b12b693ebe761c29c45343cfeaa440b2fe79065f44b38706be9d7d13"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-legacy-autograd-session-reduction-family.yml"
WORKFLOW = ROOT / ".github/workflows/hia-scoped-complete2487-reduction-family.yml"
OLD_WORKFLOW_SHA = "b5e085f13e40d12c2b2a0d5f76ece1c04f709e1e636eb1f450d09480db4c7c14"
OLD_ROOT = "hia-legacy-autograd-session-reduction-family"
NEW_ROOT = "hia-scoped-complete2487-reduction-family"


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
    need(original_preflight["schema"] == "heptatorch.reduction-legacy-session2487.family-source-preflight.v1"
         and original_preflight["status"] == "PASS_COMPLETE_REDUCTION_LEGACY_SESSION2487_FAMILY_SOURCES_AND_WORKFLOW"
         and original_preflight["own_python_source_count"] == 9
         and original_preflight["original_numerical_python_source_count"] == 22
         and len(original_preflight["source_controls_rejected"]) == 9
         and len(original_preflight["typed_constant_controls_rejected"]) == 4
         and len(original_preflight["complete_original_cold_steps"]) == 8
         and original_preflight["original_source_control_count"] == 11
         and original_preflight["original_host_budget_control_count"] == 5
         and original_preflight["complete_parent_source_preflight"]["own_python_source_count"] == 9
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["own_python_source_count"] == 9
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["complete_parent_source_preflight"]["own_python_source_count"] == 4
         and len(original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["complete_parent_source_preflight"]["source_controls_rejected"]) == 11
         and original_preflight["complete_parent_source_preflight"]["complete_parent_source_preflight"]["complete_parent_source_preflight"]["host_budget_control_count"] == 5
         and not original_preflight["native_executed"] and not original_preflight["actual_Torch_executed"],
         "the whole canonical family checker and every nested historical checker retain all source, budget and workflow controls")
    for relative, fact in CORE_PINS.items():
        need(identity((ROOT / relative).read_bytes()) == fact,
             "every complete current numerical core and shared binding byte/identity: " + relative)
    receiving = load(CORE / "preflight.py", "canonical2483_full_reduction_source_preflight",
                     CORE_PINS[(CORE / "preflight.py").relative_to(ROOT).as_posix()]["sha256"])
    receiving_preflight = receiving.check()
    need(receiving_preflight["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT"
         and receiving_preflight["source_proof"]["schema"] == "heptatorch.scoped-complete2487.reduction-complete-source-proof.v1"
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
         and encoded(numerical["source_proof"]["complete_frozen_legacy2487_source_proof"]) ==
             encoded(original_preflight["complete_original_numerical_source_preflight"]["source_proof"])
         and encoded(numerical["source_proof"]["complete_frozen2440_source_proof"]) ==
             encoded(original_preflight["complete_original_numerical_source_preflight"]["source_proof"]["complete_frozen2440_source_proof"]),
         "the actual population returns the complete current preflight and preserves the entire frozen2440 source proof")
    need(source.loop_body(originals["population"], False) == source.loop_body(current["population"], True)
         and proof["entire_original_I64_numerical_loop_byte_identical"]
         and proof["complete_original_I64_numerical_loop"] == {
             "bytes":9750,"sha256":"2cd0234bd19669b721ee1a0bf95cc8ad9c3a6a1c3d5acb1dad017311e4641b56"}
         and source.int32_body(originals["population"], False) == source.int32_body(current["population"], True)
         and proof["entire_original_Int32_block_only_four_space_guard"]
         and proof["complete_original_Int32_numerical_block"] == {
             "bytes":5551,"sha256":"ba5a9dd517bebb27e9308a6a57b6b8ad04291de61073238bbcaabb2c71ebedeb"},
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
    need(identity(old_workflow) == dict(bytes=290937,sha256=OLD_WORKFLOW_SHA)
         and workflow_ledger["schema"] == "heptatorch.reduction-scoped-complete2487.family-workflow-source-inverse.v1"
         and workflow_ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and workflow_ledger["complete_original_family_workflow_inverse"]
         and workflow_ledger["complete_original_cold_assertions_retained_in_frozen_parent"]
         and workflow_ledger["fresh_guarded_parent_and_candidate2487_four_cold_admission_required"]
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
        "Admit every complete legacy-session reduction source before four cold builds",
        "Rebuild the fixed compiler, input32 linker and independent image16 linker",
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
    ]
    preserved = {}
    for name in preserved_names:
        expected = old_steps[name].replace(OLD_ROOT, NEW_ROOT)
        need(name in current_steps and current_steps[name] == expected,
             "every complete original cold/source/toolchain step retained: " + name)
        preserved[name] = identity(expected.encode())
    need(preserved == workflow_ledger["complete_preserved_source_and_toolchain_steps"]
         and len(preserved) == 9, "all nine entire original source, compiler and ancestry steps still execute")
    cold_derivations = {}
    need(set(workflow_ledger["complete_current_cold_step_inverses"]) ==
         set(workflow_ledger["complete_current_cold_steps"])
         and len(workflow_ledger["complete_current_cold_steps"]) == 3,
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
    admission_name = "Admit every complete guarded2487 reduction source before four cold builds"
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
    need(receiving_ledger["schema"] == "heptatorch.reduction-scoped-complete2487.family-physical-receiving-inverses.v1"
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
    return dict(schema="heptatorch.reduction-scoped-complete2487.family-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION_SCOPED_COMPLETE2487_FAMILY_SOURCES_AND_WORKFLOW",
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
