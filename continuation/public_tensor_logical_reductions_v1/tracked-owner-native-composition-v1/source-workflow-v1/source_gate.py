#!/usr/bin/env python3
"""Validate complete stopped canonical HELD SOURCE bytes and preserve native refusal."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import os
import stat
import sys
import traceback
import types

FIXED_SOURCE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/source_controls.py","blob_sha":"6287783f5393a2a5039dacca2ecd9041aa1d95f3","bytes":22835,"sha256":"d4780d967b70605fad23997d9e8d47b4e16ac0df72a82d83df68531af943cd92"}''')
FIXED_FIXTURE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/fixture-input.json","blob_sha":"2c4352749a84926eced3e69da9ef90f3e264e4c1","bytes":425870,"sha256":"dbb4f679a2f0998a0c287a20522ef5e01cd8eedcd6f11bb3860740aff6829ce1"}''')
FIXED_EXECUTION = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/source-execution-contract.json","blob_sha":"fef45b8fefc7ec11e39142faebf8a018ebf4b6e1","bytes":4130,"sha256":"c8377f4adb7a9f554fe1461bf291c2cf4ff9792b6c547004f1f8d0eefa57f142"}''')
EXPECTED_ACCESSORS = json.loads(r'''[{"name":"Tensor.grad","occurrence":0,"decorators":["property"],"identity":{"blob_sha":"c86c077f7be387a55a17b874cc5d75ed6122a5c6","bytes":158,"sha256":"638a1d11a5c272ed9e9f03916f9fa9e4891523253a9ce7eceb19b3d7198fa674"}},{"name":"Tensor.grad","occurrence":1,"decorators":["grad.setter"],"identity":{"blob_sha":"6925efa8498f6cdc84c478ee43b9aed1758356ae","bytes":200,"sha256":"4e49ffa9dc4c993373cc8970110d74691e3d967236b7ffca194b637afce65f2c"}}]''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/source-workflow-v1/source_gate.py"
INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/source-workflow-v1/workflow-input.json"
INPUT_SCHEMA = "heptatorch.public-logical.canonical-held-source-workflow-input.v1"
GATE_SCHEMA = "heptatorch.public-logical.canonical-held-source-workflow-gate.v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path = Path(path).absolute()
    assert path.resolve(strict=True) == path and not path.is_symlink()
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= 1024 * 1024
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        assert all(getattr(opened, key) == getattr(before, key) for key in FIELDS)
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    assert len(raw) == before.st_size
    assert all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS)
    return raw


def need(value, message):
    if not value:
        raise ValueError("canonical HELD SOURCE gate: " + message)


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    value = json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON constant")))
    encoded = json.dumps(value, allow_nan=False, ensure_ascii=False)
    need(json.loads(encoded) == value, "exact JSON-native gate input")
    return value


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def validate_exit(value):
    need(value["schema"] == "heptatorch.public-logical.canonical-held-source-exit.v1"
         and type(value["exit_code"]) is int and value["exit_code"] == 0
         and type(value["pin_exit_code"]) is int and value["pin_exit_code"] == 0
         and value["source_invoked"] is True and value["source_only"] is True
         and value["composition_is_HELD"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["child_seconds"] == 600 and value["kill_after_seconds"] == 30,
         "original source process exited exactly zero within fixed contract")


def validate_report(report, W, F, component, root, fixture_fact):
    need(report["schema"] == W["expected_report"]["schema"]
         and report["status"] == W["expected_report"]["status"]
         and report["error"] is None, "report schema/status and no error")
    need(report["fixture"] == FIXED_FIXTURE and report["fixture_custody"] == fixture_fact
         and report["repository"] == str(root) and report["cwd"] == str(root),
         "exact current fixture, whole custody and repository cwd")
    need(report["composition_is_HELD"] is True and report["actual_CPython"] is True
         and report["actual_file_IO"] is True, "actual SOURCE execution remains HELD")
    for key in ("native_admission_granted", "actual_native", "actual_Torch",
                "actual_HIA_compiler", "actual_Runtime_or_Tensor_Owner_operations",
                "numerical_comparators_executed", "old_qualification_transferred",
                "full_PyTorch_qualification", "actual_original322_method_controls_reexecuted",
                "complete_Runtime_constructor_executed"):
        need(report[key] is False, "all native qualification flags remain false: " + key)
    need(report["exact_complete_Runtime_constructor_AST_guard_executed"] is True
         and report["current_complete_original_finite_helpers_and_plans_preserved"] is True,
         "complete AST guard and retained original finite sources")
    registry = {pin["path"]: pin for pin in F["files"]}
    before, after = report["complete_inputs_before"], report["complete_inputs_after"]
    need(type(before) is dict and type(after) is dict and len(registry) == 854
         and set(before) == set(after) == set(registry) and before == after
         and report["complete_fixed_file_count"] == 854
         and report["complete_source_bytes"] == sum(pin["bytes"] for pin in F["files"]),
         "complete854 input identities and physical custody unchanged")
    for path, pin in registry.items():
        fact = before[path]
        need(fact["path"] == str(root / path) and fact["identity"] == wanted(pin)
             and type(fact["physical"]) is dict and set(fact["physical"]) == set(FIELDS)
             and all(type(value) is int for value in fact["physical"].values())
             and fact["physical"]["st_nlink"] == 1 and stat.S_ISREG(fact["physical"]["st_mode"])
             and fact["physical"]["st_size"] == pin["bytes"],
             "every complete registered input has original single-link physical custody")
    python = [pin for pin in F["files"] if pin["path"].endswith(".py")]
    need(len(python) == 322 and report["whole_program_compilation"] == python
         and report["complete_fixed_Python_file_count"] == 322,
         "all322 exact complete Python bodies compiled")
    groups = (("held_native_entry_controls", 18), ("negative_binding_controls", 10),
              ("original_finite_binding_controls", 2), ("exact_empty_binary_boundary_controls", 4))
    need(type(report["executed_guard_and_rejection_controls"]) is int
         and report["executed_guard_and_rejection_controls"] == 34,
         "all34 original HELD rejection and boundary controls")
    for key, count in groups:
        rows = report[key]
        need(type(rows) is list and len(rows) == count
             and len({row["name"] for row in rows}) == count
             and all(row["status"] == "PASS" for row in rows),
             "all34 original HELD rejection and boundary controls: " + key)
    binary = [pin for pin in F["files"] if pin["path"].startswith(W["original_binary_prefix"])]
    need(len(binary) == 23 and sum(pin["bytes"] for pin in binary) == 131192
         and report["complete_original_binary_inputs"] ==
            [dict(pin=pin, fact=after[pin["path"]]) for pin in binary],
         "all23 complete binary originals including exact zero-byte exception")
    proof = report["complete_source_relation_proof"]
    need(proof["source_verifier_status"] == "PASS_COMPLETE_HELD_NATIVE_COMPOSITION_SOURCE"
         and all(key in proof and proof[key] == value for key, value in component.items()),
         "complete current component and all three source derivations retained")
    need(proof["complete_runtime_declarations"] == 216
         and proof["complete_runtime_qualified_names"] == 215
         and proof["unchanged_runtime_declarations"] == 214
         and proof["changed_runtime_declarations"] ==
            [dict(name="Runtime.__init__", occurrence=0, decorators=[]),
             dict(name="Runtime._load", occurrence=0, decorators=[])],
         "all216 declarations and215 names preserve214 unchanged occurrences")
    accessors = proof["preserved_duplicate_accessor_declarations"]
    need(type(accessors) is list and len(accessors) == 2,
         "both complete original getter/setter declarations preserved")
    for actual, expected in zip(accessors, EXPECTED_ACCESSORS, strict=True):
        declaration = {key: expected[key] for key in ("name", "occurrence", "decorators")}
        need(actual["declaration"] == declaration
             and type(actual["declaration"]) is dict
             and type(actual["declaration"]["decorators"]) is list
             and actual["complete_before"] == actual["complete_after"] == expected["identity"]
             and type(actual["complete_source_before"]) is str
             and actual["complete_source_before"] == actual["complete_source_after"]
             and identity(actual["complete_source_before"].encode("utf-8")) == expected["identity"]
             and actual["whole_original_accessor_unchanged"] is True,
             "both complete original getter/setter declarations preserved")
    plans = proof["complete_original_finite_plans"]
    need(len(plans) == 8 and len(proof["complete_original_finite_programs"]) == 7
         and sum(row["paired"] for row in plans) == 840
         and sum(row["reference"] for row in plans) == 1680
         and sum(row["cold"] for row in plans) == 840
         and all(row["child_seconds"] == 600 for row in plans)
         and report["original_complete_finite_counts"] == component["finite_counts"]
         and report["original_complete_native_source_predictions"] == component["native_counts"]
         and report["whole_public_refusal_owner_scope"] == component["whole_public_refusal_owner_scope"],
         "all eight original finite plans and seven helpers retain1680/840/600 and strict Owner refusal")
    historical = proof["complete_historical123_original_report_verification"]
    need(historical["manifest"] == W["historical123_manifest"]
         and historical["source_run"] == 51446512745
         and historical["source_job"] == 158976921256
         and historical["source_head"] == "3223a65c25a477a7e7369b398bdb614fba6d974b"
         and historical["complete_original_identities"] == W["historical123_original_identities"]
         and historical["complete_parts"] == 11 and historical["complete_bytes"] == 4162100
         and historical["original_raw_not_JSON_reserialized"] is True
         and historical["CPython_arbitrary_precision_JSON_integers"] is True
         and historical["original_main_controls"] == dict(methods=322, composition=18,
                                                         report_boundary=7, tuple_fields=684)
         and historical["original_main_inputs"] == 679 and historical["original_main_Python"] == 270
         and historical["original_tracked_classifier"] == dict(total=277, positive=97, fallback=180)
         and historical["original_tracked_inputs"] == 144 and historical["original_tracked_Python"] == 23
         and historical["current_common_SOURCE_gate_granted"] is False
         and historical["current_native_qualification_granted"] is False,
         "both whole original123 reports preserve exact integer and SOURCE scope")
    need(report["current_required_actual_evidence"] == F["required_actual_evidence"]
         and report["common_SOURCE_attempt"] == F["common_SOURCE_attempt"]
         and F["admitted_composition"] is None and F["native_execution_enabled"] is False,
         "unproven current common and native evidence remains pending")


def gate_controls(report, source_exit, validate):
    rows = []
    mutations = [
        ("wrong-report-schema", lambda value: value.update(schema="wrong"),
         "report schema/status"),
        ("wrong-current-fixture", lambda value: value["fixture"].update(blob_sha="0" * 40),
         "exact current fixture"),
        ("native-qualification-inflation", lambda value: value.update(actual_native=True),
         "all native qualification flags remain false"),
        ("missing-source-control", lambda value: value.update(executed_guard_and_rejection_controls=33),
         "all34"),
        ("collapsed-declaration-count", lambda value: value["complete_source_relation_proof"].update(
            complete_runtime_declarations=215), "all216"),
        ("missing-grad-setter", lambda value: value["complete_source_relation_proof"][
            "preserved_duplicate_accessor_declarations"].pop(), "both complete original getter/setter"),
        ("missing-input-custody", lambda value: value["complete_inputs_before"].pop(
            next(iter(value["complete_inputs_before"]))), "complete854"),
        ("omitted-compiled-body", lambda value: value["whole_program_compilation"].pop(), "all322")]
    for name, mutation, fragment in mutations:
        value = copy.deepcopy(report)
        mutation(value)
        try:
            validate(value)
        except ValueError as error:
            need(fragment in str(error), "intended gate rejection: " + name)
            rows.append(dict(name=name, status="PASS", complete_error=str(error)))
        else:
            raise ValueError("gate failed to reject " + name)
    value = copy.deepcopy(source_exit)
    value["exit_code"] = 1
    try:
        validate_exit(value)
    except ValueError as error:
        need("source process exited exactly zero" in str(error), "intended nonzero-exit rejection")
        rows.append(dict(name="nonzero-source-exit", status="PASS", complete_error=str(error)))
    else:
        raise ValueError("gate accepted nonzero source exit")
    need(len(rows) == 9, "all9 distinct post-process gate rejection controls")
    return rows


def run(args, output):
    root, scope = args.repository.absolute(), args.scope.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and sys.flags.isolated == 1 and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated unoptimized CPython3.12 Linux x86_64")
    need(root.resolve(strict=True) == root and root.is_dir()
         and Path.cwd().resolve(strict=True) == root, "exact canonical source checkout cwd")
    need(scope.resolve(strict=True) == scope and scope.is_dir() and not scope.is_symlink()
         and root != scope and root not in scope.parents, "complete stopped output outside checkout")
    need(args.input.absolute() == root / INPUT_PATH, "one exact wrapper input path")
    wrapper_raw = whole(args.input)
    need(identity(wrapper_raw)["sha256"] == args.input_sha256, "whole wrapper input SHA256")
    W = decode(wrapper_raw)
    need(W["schema"] == INPUT_SCHEMA and W["source_only"] is True
         and W["native_execution_enabled"] is False and W["fixture"] == FIXED_FIXTURE
         and W["execution_contract"] == FIXED_EXECUTION
         and W["programs"]["source_controls"] == FIXED_SOURCE,
         "one exact SOURCE-only wrapper and immutable execution contract")
    registry = {pin["path"]: pin for pin in W["files"]}
    need(len(registry) == len(W["files"]) == 858 and W["core_input_count"] == 854
         and W["core_Python_count"] == 322 and W["wrapper_added_inputs"] == 4,
         "all858 wrapper inputs with original854 unchanged prefix")
    own = registry[SELF_PATH]
    need(Path(__file__).absolute().resolve(strict=True) == root / SELF_PATH
         and identity(whole(root / SELF_PATH)) == wanted(own)
         and W["programs"]["source_gate"] == own, "complete current SOURCE gate executable")
    source_raw = whole(root / FIXED_SOURCE["path"])
    need(registry[FIXED_SOURCE["path"]] == FIXED_SOURCE
         and identity(source_raw) == wanted(FIXED_SOURCE), "complete fixed source-control program")
    S = types.ModuleType("canonical_held_original_source_control_helpers")
    S.__file__ = str(root / FIXED_SOURCE["path"])
    exec(compile(source_raw, S.__file__, "exec", dont_inherit=True, optimize=0), S.__dict__)
    def read(pin):
        S.checked_pin(pin)
        need(registry.get(pin["path"]) == pin, "exact registered wrapper input request")
        raw, fact = S.physical(root / pin["path"], S.MAXIMUM_SOURCE_BYTES)
        need(identity(raw) == wanted(pin), "whole registered wrapper input three identities")
        return raw, fact
    fixture_raw, fixture_fact = read(FIXED_FIXTURE)
    F = decode(fixture_raw)
    need(F["files"] == W["files"][:854]
         and F["complete_fixed_file_count"] == 854
         and F["complete_fixed_Python_file_count"] == 322,
         "complete core input order and identities preserved")
    execution_raw, execution_fact = read(FIXED_EXECUTION)
    E = decode(execution_raw)
    need(E["fixture"] == FIXED_FIXTURE and E["program"] == FIXED_SOURCE
         and E["verifier"] == F["programs"]["package_verifier"]
         and E["source_child_seconds"] == 600 and E["TERM_then_KILL_grace_seconds"] == 30
         and E["console_maximum_bytes"] == 2097152
         and E["source_gate_cannot_activate_native"] is True
         and E["expected_complete_source_files"] == 854 and E["expected_compiled_Python"] == 322
         and E["expected_guard_and_rejection_controls"] == 34
         and E["expected_original_binary_inputs"] == 23
         and E["expected_original_binary_bytes"] == 131192,
         "whole reviewed SOURCE execution contract and exact bounds")
    run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    need(run_id.isdecimal() and attempt.isdecimal() and int(run_id) > 0 and int(attempt) > 0,
         "actual GitHub run and attempt identifiers")
    need(scope == Path(os.environ["RUNNER_TEMP"]).absolute() /
         ("hia-logical-canonical-held-" + run_id + "-" + attempt),
         "exact execution-contract output directory")
    component = decode(read(F["component"])[0])
    source_exit_raw, source_exit_fact = S.physical(scope / "source-exit.json", 1024 * 1024)
    source_exit = decode(source_exit_raw)
    validate_exit(source_exit)
    source_raw_report, report_fact = S.physical(scope / "source-report.json", S.MAXIMUM_SOURCE_BYTES)
    report = decode(source_raw_report)
    validate = lambda value: validate_report(value, W, F, component, root, fixture_fact)
    validate(report)
    facts, compiled_wrapper = {}, []
    for index, pin in enumerate(W["files"]):
        raw, fact = read(pin)
        facts[pin["path"]] = fact
        if index < 854:
            need(fact == report["complete_inputs_after"][pin["path"]],
                 "all854 original physical input fields remain unchanged after SOURCE stopped")
        elif pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled_wrapper.append(pin)
    need(len(compiled_wrapper) == 2, "both complete wrapper Python bodies compile")
    common = W["common_descriptor_repair"]
    need(common["READY"] == F["common_descriptor_boundary_repair"]["repair_READY"]
         and len(common["operational_sources"]) == 12
         and all(registry[pin["path"]] == pin for pin in common["operational_sources"]),
         "all final12 current common repaired identities bound")
    rejection_controls = gate_controls(report, source_exit, validate)
    logs = {}
    for name in ("source.stdout", "source.stderr"):
        unused, fact = S.physical(scope / name, S.MAXIMUM_SOURCE_BYTES)
        logs[name] = fact
    need(S.physical(scope / "source-report.json", S.MAXIMUM_SOURCE_BYTES) ==
            (source_raw_report, report_fact)
         and S.physical(scope / "source-exit.json", 1024 * 1024) ==
            (source_exit_raw, source_exit_fact)
         and whole(args.input) == wrapper_raw,
         "complete original source report, exit and wrapper input unchanged through gate")
    for pin in (FIXED_FIXTURE, FIXED_EXECUTION, own, FIXED_SOURCE):
        unused, fact = read(pin)
        need(fact == facts[pin["path"]], "all executable and fixture custody unchanged through gate")
    output.update(status="PASS_ACTUAL_COMPLETE_CANONICAL_HELD_SOURCE_WORKFLOW",
        actual_CPython=True, source_only=True, composition_is_HELD=True,
        fixture=FIXED_FIXTURE, execution_contract=FIXED_EXECUTION,
        source_program=FIXED_SOURCE, wrapper_input=dict(path=INPUT_PATH, **identity(wrapper_raw)),
        current_source_gate=own, complete_original_report=report_fact,
        original_source_exit=source_exit_fact, complete_original_stdout_stderr=logs,
        complete_core_input_count=854, complete_core_Python_count=322,
        complete_core_input_bytes=sum(pin["bytes"] for pin in F["files"]),
        complete_wrapper_input_count=858, additional_wrapper_Python_bodies=compiled_wrapper,
        original_source_controls=34, gate_rejection_control_count=len(rejection_controls),
        complete_gate_rejection_controls=rejection_controls,
        original_binary_inputs=23, original_binary_bytes=131192,
        complete_runtime_declarations=216, complete_runtime_qualified_names=215,
        unchanged_runtime_declarations=214,
        preserved_duplicate_accessor_declarations=report["complete_source_relation_proof"][
            "preserved_duplicate_accessor_declarations"],
        complete_original_finite_counts=component["finite_counts"],
        exact_common_repair=common, source_child_seconds=600, kill_after_seconds=30,
        console_limit_bytes=2097152, all854_complete_physical_custody_rechecked=True,
        full_source_report_read_and_retained=True,
        current_common_SOURCE_or_native_gate_granted=False,
        final_canonical_admission_SOURCE_requires_distinct_successor=True,
        source_run=run_id, source_attempt=attempt, source_head=os.environ.get("GITHUB_SHA"),
        repository=str(root), cwd=str(Path.cwd()))
    return output


def write_complete(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                      allow_nan=False) + "\n").encode("utf-8")
    need(decode(raw) == value, "gate report is exact JSON-native values")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete exclusive gate report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path) == raw, "complete gate report EOF and original bytes readback")
    return identity(raw)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--scope", type=Path, required=True)
    args = parser.parse_args()
    report = dict(schema=GATE_SCHEMA, status="FAIL_CANONICAL_HELD_SOURCE_WORKFLOW",
        error=None, actual_CPython=False, actual_native=False, actual_Torch=False,
        actual_HIA_compiler=False, native_admission_granted=False,
        old_qualification_transferred=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        run(args, report)
        exit_code = 0
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    fact = write_complete(args.scope.absolute() / "source-gate.json", report)
    print(json.dumps(dict(schema=GATE_SCHEMA + ".receipt", status=report["status"],
                          complete_gate_report=fact, actual_native=False), sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
