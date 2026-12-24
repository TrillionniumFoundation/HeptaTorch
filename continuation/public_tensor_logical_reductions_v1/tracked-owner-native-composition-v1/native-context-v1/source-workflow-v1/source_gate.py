#!/usr/bin/env python3
"""Validate the complete distinct canonical SOURCE, original consumer and stopped custody."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import os
import stat
import sys
import traceback
import types

FIXED_SOURCE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source_controls.py","blob_sha":"a8da9f3ac0239cf6a4089006dca80ddb73f02645","bytes":96503,"sha256":"6edef86e0d37548f60348f952e6b8834919860e0853ea5aefbc9672dd77ab517"}''')
FIXED_FIXTURE = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/fixture-input.json","blob_sha":"7ce12e4cf259bc23a61ef57810f9630eaf7e7239","bytes":528705,"sha256":"a4439f98ce6d52d2ecb2344bcf496b6530c2f6cc16861132ee15ce2815313eb8"}''')
FIXED_EXECUTION = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-execution-contract.json","blob_sha":"b78c2d69338a971f3bd1baec0d462a3fe631e179","bytes":6975,"sha256":"49bdc0e0677982cc5a91a12c49db122b369ba8b4a2a6be85dbcff50db8518c92"}''')
EXPECTED_ACCESSORS = json.loads(r'''[{"name":"Tensor.grad","occurrence":0,"decorators":["property"],"identity":{"blob_sha":"c86c077f7be387a55a17b874cc5d75ed6122a5c6","bytes":158,"sha256":"638a1d11a5c272ed9e9f03916f9fa9e4891523253a9ce7eceb19b3d7198fa674"}},{"name":"Tensor.grad","occurrence":1,"decorators":["grad.setter"],"identity":{"blob_sha":"6925efa8498f6cdc84c478ee43b9aed1758356ae","bytes":200,"sha256":"4e49ffa9dc4c993373cc8970110d74691e3d967236b7ffca194b637afce65f2c"}}]''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/source_gate.py"
INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/workflow-input.json"
INPUT_SCHEMA = "heptatorch.public-logical.canonical-admission-source-workflow-input.v1"
GATE_SCHEMA = "heptatorch.public-logical.canonical-admission-source-workflow-gate.v1"
EXPECTED_ADDITIONAL_WRAPPER_PYTHON_PATHS = tuple(json.loads(r'''["continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/finite/driver.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/finite/source_controls.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/driver.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/source_controls.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/original_source_boundary.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/context_flow.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/source_gate.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/emit_source_outputs.py","continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/finite_source_gate.py"]'''))
MAXIMUM_SOURCE_BYTES = 64 * 1024 * 1024
LOCAL_REPORT_LIMIT = 16 * 1024 * 1024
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
        raise ValueError("canonical admission SOURCE gate: " + message)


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
    need(value["schema"] == "heptatorch.public-logical.canonical-admission-source-exit.v1"
         and type(value["exit_code"]) is int and value["exit_code"] == 0
         and type(value["pin_exit_code"]) is int and value["pin_exit_code"] == 0
         and value["source_invoked"] is True and value["source_only"] is True
         and value["composition_is_HELD"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["child_seconds"] == 600 and value["kill_after_seconds"] == 30,
         "original source process exited exactly zero within fixed contract")


def validate_report(report, W, F, component, root, fixture_fact, S, read, scope):
    need(report["schema"] == W["expected_report"]["schema"]
         and report["status"] == W["expected_report"]["status"]
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
         "report schema/status and no primary or retention error")
    need(report["fixture"] == FIXED_FIXTURE
         and report["complete_input_identity"] == fixture_fact["identity"]
         and report["actual_staging_source_path_read"] == dict(source=FIXED_FIXTURE, status="PASS")
         and report["packages"][-1]["actual_staging_source_fixture"] == fixture_fact,
         "exact current fixture, complete original physical custody and real staging read")
    need(report["actual_CPython"] is True and report["actual_file_IO"] is True
         and report["source_only"] is True
         and report["current_constructor_and_qualifier_are_HELD"] is True,
         "actual complete canonical SOURCE execution remains HELD")
    for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                "Runtime_constructed", "Tensor_constructed", "Owner_constructed",
                "numerical_qualification_claimed", "old_image_qualification_transferred",
                "full_PyTorch_qualification", "native_qualification_granted",
                "actual_Runtime_instance_constructed", "actual_Tensor_constructor_called",
                "actual_native_Owner_constructed", "manual_package_exports_assigned"):
        need(report[key] is False, "all native qualification flags remain false: " + key)
    registry = {str(root / pin["path"]): pin for pin in F["files"]}
    before, after = report["complete_inputs_before"], report["complete_inputs_after"]
    need(type(before) is dict and type(after) is dict and len(registry) == 998
         and set(before) == set(after) == set(registry) and before == after
         and report["complete_file_count"] == 998
         and report["all_complete_inputs_unchanged"] is True,
         "complete967 input identities and physical custody unchanged")
    for path, pin in registry.items():
        row = before[path]
        need(set(row) == {"pin", "fact"} and row["pin"] == pin,
             "one exact original source reader row")
        fact = row["fact"]
        need(fact["path"] == path and fact["identity"] == wanted(pin)
             and type(fact["physical"]) is dict and set(fact["physical"]) == set(FIELDS)
             and all(type(value) is int for value in fact["physical"].values())
             and fact["physical"]["st_nlink"] == 1 and stat.S_ISREG(fact["physical"]["st_mode"])
             and fact["physical"]["st_size"] == pin["bytes"],
             "every complete input has its original physical custody and whole identity")
    python = [pin for pin in F["files"] if pin["path"].endswith(".py")]
    need(len(python) == 384 and report["compiled"] == python
         and report["complete_python_count"] == 384
         and report["all_declared_Python_fully_compiled"] is True,
         "all362 exact complete Python bodies compiled")
    methods = report["method_controls"]
    need(len(methods) == report["method_control_count"] == 322
         and [row["name"] for row in methods] == F["method_source_control_names"]
         and all(row["status"] == "PASS" for row in methods)
         and report["exact_final_method_source_executed"] is True
         and report["method_report_tuple_field_count"] == 684,
         "all322 actual final methods and original tuple producer fields")
    need(report["canonical_held_guard_control_count"] == len(report["canonical_held_guard_controls"]) == 34
         and all(row["status"] == "PASS" for row in report["canonical_held_guard_controls"]),
         "all34 original HELD rejection and boundary controls")
    need(report["current_native_context_rejection_count"] == len(report["current_native_context_controls"]) == 12
         and all(row["status"] == "PASS" and row["actual_native"] is False
                 and row["actual_file_IO"] is False for row in report["current_native_context_controls"])
         and report["current_native_context_provenance_required"] is True,
         "all12 final default native-context guards without actual admission")
    staged = report["packages"][-1]
    need(len(report["packages"]) == 3
         and [len(row["complete_copy_facts"]) for row in report["packages"]] == [26, 27, 30]
         and staged["original_roles"] == len(staged["complete_original_staging_rows"]) == 26
         and staged["changed_original_roles"] == 2
         and sum(row["changed"] for row in staged["complete_original_staging_rows"]) == 2
         and staged["additional_roles"] == len(staged["complete_additional_staging_rows"]) == 4
         and staged["complete_file_count"] == 30
         and staged["native_stage_candidate_entry_called"] is False
         and staged["actual_Runtime_instance_constructed"] is False
         and staged["actual_native_Owner_constructed"] is False
         and all(row["complete_namespace_cleanup"] and row["sys_path_restored"] for row in report["packages"]),
         "complete26 plus4 actual staging and three original import boundaries")
    need(report["whole_parent_routes"] == F["source_control_contract"]["whole_parent_routes"]
         and len(report["whole_parent_routes"]) == 16
         and report["complete_source_ancestry_routes"] == F["complete_source_ancestry_routes"]
         and len(report["complete_source_ancestry_routes"]) == 18,
         "both distinct complete16 native and18 SOURCE route tables")
    binary = [pin for pin in F["files"] if pin["path"].startswith(W["original_binary_prefix"])]
    need(len(binary) == 23 and sum(pin["bytes"] for pin in binary) == 131192
         and [pin for pin in binary if pin["bytes"] == 0] == [W["original_empty_binary"]]
         and all(after[str(root / pin["path"])]["fact"]["identity"] == wanted(pin) for pin in binary),
         "all23 complete binary originals including one exact zero-byte exception")
    proof = report["complete_current_source_relations"]
    need(proof["source_verifier_status"] == "PASS_COMPLETE_HELD_NATIVE_COMPOSITION_SOURCE"
         and all(key in proof and proof[key] == value for key, value in component.items()),
         "complete current component and all four source derivations retained")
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
         and proof["finite_counts"] == component["finite_counts"]
         and proof["native_counts"] == component["native_counts"]
         and proof["whole_public_refusal_owner_scope"] == component["whole_public_refusal_owner_scope"],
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
    need(F["admitted_composition"] is None and F["native_execution_enabled"] is False
         and F["native_constructor_enabled"] is False
         and report["complete_runtime_component"] == F["runtime_loading_component"],
         "unproven native admission remains absent")
    S.validate_complete_report(report, F, lambda pin: read(pin)[0], scope)
    for index, directory in ((0, "SOURCE-only-package-whole-current-parent"), (2, "SOURCE-only-package-candidate")):
        package = report["packages"][index]
        expected = package["complete_copy_facts"]
        base = scope / directory
        need(base.resolve(strict=True) == base and not base.is_symlink()
             and {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()} == set(expected)
             and all(not p.is_symlink() for p in base.rglob("*")),
             "complete stopped staged namespace has no unlisted file or symlink")
        for relative, fact in expected.items():
            need(S.whole(base / relative, fact["identity"], MAXIMUM_SOURCE_BYTES)[1] == fact,
                 "every complete staged source file remains unchanged after child stop")
    for row in staged["complete_original_staging_rows"]:
        need(read(row["source_pin"])[1] == row["complete_before"]
             and S.whole(scope / "SOURCE-only-package-candidate" / row["relative"],
                         row["candidate_identity"], MAXIMUM_SOURCE_BYTES)[1] == row["complete_after"],
             "every original staging source and final copy has full retained custody")
    for row in staged["complete_additional_staging_rows"]:
        need(read(row["source_pin"])[1]["identity"] == row["complete_after"]["identity"]
             and S.whole(scope / "SOURCE-only-package-candidate" / row["relative"],
                         row["source_pin"], MAXIMUM_SOURCE_BYTES)[1] == row["complete_after"],
             "every added qualifier/verifier/profile/logical file retains complete source custody")


def validate_protocol(protocol, W, F, source_report, report_fact, S, read):
    need(protocol["schema"] == "heptatorch.public-logical.exact-original-source-consumer-protocol.v1"
         and protocol["status"] ==
             "PASS_ACTUAL_COMPLETE_SOURCE_CONSUMER_PREDICATES_WITH_EXPLICIT_SOURCE_CONTRACT"
         and protocol["actual_CPython"] is True and protocol["source_only"] is True,
         "complete actual original consumer SOURCE protocol")
    for field in ("actual_native", "actual_Torch", "native_composition_admitted",
                  "full_PyTorch_qualification"):
        need(protocol[field] is False, "protocol cannot admit native composition: " + field)
    driver = read(S.FIXED["finite_driver"])[0]
    tree, lines = ast.parse(driver), driver.splitlines(keepends=True)
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name == "verify_admission_source"]
    need(len(nodes) == 1 and not nodes[0].decorator_list, "one complete original consumer AST")
    node = nodes[0]
    complete = b"".join(lines[node.lineno - 1:node.end_lineno])
    explicit = dict(source_report_schema=W["expected_report"]["schema"],
                    source_report_status=W["expected_report"]["status"],
                    source_control_contract=F["source_control_contract"])
    need(protocol["original_driver"] == S.FIXED["finite_driver"]
         and protocol["complete_original_function"] == identity(complete)
         and protocol["complete_original_function_source"] == complete.decode("utf-8", "strict")
         and protocol["unchanged_whole_function_AST_executed"] is True
         and protocol["explicit_SOURCE_only_contract"] == explicit
         and protocol["controlled_dependency_names"] == ["admitted", "SOURCE", "need", "decode", "Path"]
         and protocol["admission_callback_is_only_a_SOURCE_contract_fixture"] is True
         and protocol["original_native_admission_function_or_default_not_changed"] is True,
         "entire original consumer function and explicit SOURCE-only contract")
    need(protocol["original_binding"] == S.FIXED["finite_binding"]
         and protocol["original_finite_boundary_rejection"]["type"] == "ValueError"
         and "no canonical/profile/native composition is admitted" in
             protocol["original_finite_boundary_rejection"]["message"]
         and protocol["actual_complete_reader_import"] ==
             dict(pin=FIXED_SOURCE, complete_source=wanted(FIXED_SOURCE))
         and protocol["complete_input_read_count"] == 998
         and protocol["complete_original_report"] == report_fact,
         "whole original finite refusal and every current original reader call")
    expected = dict(fact=report_fact, status=source_report["status"], fixture=FIXED_FIXTURE,
        complete_report_recomputed=True, complete_inputs=998, complete_Python=384,
        source_only=True, actual_native=False, actual_Torch=False,
        whole_parent_routes=source_report["whole_parent_routes"])
    need(protocol["original_consumer_result"] == expected,
         "every exact original consumer return field and complete main-report fact")


def gate_controls(report, source_exit, protocol, validate, validate_original_protocol):
    rows = []
    mutations = [
        ("wrong-report-schema", lambda value: value.update(schema="wrong"), "report schema/status"),
        ("wrong-current-fixture", lambda value: value["fixture"].update(blob_sha="0" * 40),
         "exact current fixture"),
        ("native-qualification-inflation", lambda value: value.update(actual_native=True),
         "all native qualification flags remain false"),
        ("missing-final-method", lambda value: value["method_controls"].pop(), "all322"),
        ("missing-HELD-control", lambda value: value.update(canonical_held_guard_control_count=33), "all34"),
        ("collapsed-declaration-count", lambda value: value["complete_current_source_relations"].update(
            complete_runtime_declarations=215), "all216"),
        ("missing-grad-setter", lambda value: value["complete_current_source_relations"][
            "preserved_duplicate_accessor_declarations"].pop(), "both complete original getter/setter"),
        ("missing-input-custody", lambda value: value["complete_inputs_before"].pop(
            next(iter(value["complete_inputs_before"]))), "complete967"),
        ("omitted-compiled-body", lambda value: value["compiled"].pop(), "all362"),
        ("omitted-staging-addition", lambda value: value["packages"][-1][
            "complete_additional_staging_rows"].pop(), "complete26 plus4"),
        ("omitted-native-route", lambda value: value["whole_parent_routes"].pop(), "complete16 native")]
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
    value = copy.deepcopy(protocol)
    value["native_composition_admitted"] = True
    try:
        validate_original_protocol(value)
    except ValueError as error:
        need("protocol cannot admit native composition" in str(error), "intended protocol rejection")
        rows.append(dict(name="forged-protocol-native-admission", status="PASS", complete_error=str(error)))
    else:
        raise ValueError("gate accepted a native admission protocol claim")
    value = copy.deepcopy(source_exit)
    value["exit_code"] = 1
    try:
        validate_exit(value)
    except ValueError as error:
        need("source process exited exactly zero" in str(error), "intended nonzero-exit rejection")
        rows.append(dict(name="nonzero-source-exit", status="PASS", complete_error=str(error)))
    else:
        raise ValueError("gate accepted nonzero source exit")
    need(len(rows) == 13, "all13 distinct post-process gate rejection controls")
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
    need(len(registry) == len(W["files"]) == 1064 and W["core_input_count"] == 998
         and W["core_Python_count"] == 384 and W["wrapper_added_inputs"] == 66,
         "all1064 wrapper inputs with current998 complete core and original967 retained prefix")
    own = registry[SELF_PATH]
    need(Path(__file__).absolute().resolve(strict=True) == root / SELF_PATH
         and identity(whole(root / SELF_PATH)) == wanted(own)
         and W["programs"]["source_gate"] == own, "complete current SOURCE gate executable")
    source_raw = whole(root / FIXED_SOURCE["path"])
    need(registry[FIXED_SOURCE["path"]] == FIXED_SOURCE
         and identity(source_raw) == wanted(FIXED_SOURCE), "complete fixed source-control program")
    S = types.ModuleType("canonical_admission_original_source_control_helpers")
    S.__file__ = str(root / FIXED_SOURCE["path"])
    exec(compile(source_raw, S.__file__, "exec", dont_inherit=True, optimize=0), S.__dict__)
    def read(pin):
        S.checked_pin(pin)
        need(registry.get(pin["path"]) == pin, "exact registered wrapper input request")
        raw, fact = S.whole(root / pin["path"], pin, MAXIMUM_SOURCE_BYTES)
        need(identity(raw) == wanted(pin), "whole registered wrapper input three identities")
        return raw, fact
    fixture_raw, fixture_fact = read(FIXED_FIXTURE)
    F = decode(fixture_raw)
    need(F["files"] == W["files"][:998]
         and F["complete_fixed_file_count"] == 998
         and F["complete_fixed_Python_file_count"] == 384,
         "complete core input order and identities preserved")
    declared_wrapper_programs = W["complete_additional_wrapper_Python_programs"]
    need(type(declared_wrapper_programs) is list and len(declared_wrapper_programs) == 9,
         "exact ordered nine complete additional wrapper Python declarations")
    for pin in declared_wrapper_programs:
        S.checked_pin(pin)
    expected_wrapper_programs = [pin for pin in W["files"][998:] if pin["path"].endswith(".py")]
    need(tuple(pin["path"] for pin in declared_wrapper_programs) ==
             EXPECTED_ADDITIONAL_WRAPPER_PYTHON_PATHS
         and declared_wrapper_programs == expected_wrapper_programs
         and all(registry.get(pin["path"]) == pin for pin in declared_wrapper_programs),
         "all nine whole additional programs equal the exact ordered current registry suffix")
    need(type(W["complete_wrapper_Python_count"]) is int
         and type(W["core_Python_count"]) is int
         and W["complete_wrapper_Python_count"] == 393
         and W["complete_wrapper_Python_count"] - W["core_Python_count"] ==
             len(declared_wrapper_programs)
         and sum(pin["path"].endswith(".py") for pin in W["files"]) == 393,
         "all393 complete Python bodies consist of original384 and exact additional nine")
    execution_raw, execution_fact = read(FIXED_EXECUTION)
    E = decode(execution_raw)
    need(E["schema"] == "heptatorch.public-logical.canonical-admission-source-execution-contract.v1"
         and E["fixture"] == FIXED_FIXTURE and E["source_program"] == FIXED_SOURCE
         and E["complete_runtime_component"] == F["component"]
         and E["source_contract"] == F["current_source_contract"]
         and E["source_profile"] == F["current_source_profile"]
         and E["execution"]["child_timeout_seconds"] == 600
         and E["execution"]["termination_grace_seconds"] == 30
         and E["execution"]["flags"] == ["-I", "-B", "-S"]
         and E["execution"]["main_report_local_maximum_bytes"] == LOCAL_REPORT_LIMIT
         and E["complete_read_contract"]["unique_files"] == 998
         and E["complete_read_contract"]["Python_files_fully_compiled"] == 384
         and E["complete_read_contract"]["binary_bytes"] == 131192
         and E["native_boundary"]["native_constructor_released"] is False,
         "whole reviewed distinct SOURCE execution contract and exact bounds")
    run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    need(run_id.isdecimal() and attempt.isdecimal() and int(run_id) > 0 and int(attempt) > 0,
         "actual GitHub run and attempt identifiers")
    need(scope == Path(os.environ["RUNNER_TEMP"]).absolute() /
         ("heptatorch-logical-canonical-native-source-" + run_id + "-" + attempt),
         "exact execution-contract output directory")
    component = decode(read(F["component"])[0])
    source_exit_raw, source_exit_fact = S.whole(scope / "source-exit.json", limit=1024 * 1024)
    source_exit = decode(source_exit_raw)
    validate_exit(source_exit)
    source_raw_report, report_fact = S.whole(scope / "source-report.json", limit=LOCAL_REPORT_LIMIT)
    report = decode(source_raw_report)
    validate = lambda value: validate_report(value, W, F, component, root, fixture_fact, S, read, scope)
    validate(report)
    protocol_raw, protocol_fact = S.whole(scope / "source-consumer-protocol-report.json",
                                         limit=LOCAL_REPORT_LIMIT)
    protocol = decode(protocol_raw)
    validate_original_protocol = lambda value: validate_protocol(value, W, F, report, report_fact, S, read)
    validate_original_protocol(protocol)
    original_gate_raw, original_gate_fact = S.whole(scope / "gate-summary.json", limit=1024 * 1024)
    original_gate = decode(original_gate_raw)
    need(original_gate["schema"] == "heptatorch.public-logical.canonical-admission-source-gate.v1"
         and original_gate["status"] == W["expected_report"]["status"]
         and original_gate["complete_report"] == report_fact
         and original_gate["complete_original_consumer_protocol"] == protocol_fact
         and original_gate["original_finite_ADMITTED_COMPOSITION_unchanged"] is None
         and original_gate["original_native_admission_or_constructor_released"] is False
         and original_gate["primary_present"] is False
         and original_gate["complete_fixed_inputs"] == 998
         and original_gate["compiled_Python"] == 384
         and original_gate["method_controls"] == 322
         and original_gate["composition_controls"] == 18
         and original_gate["report_json_boundary_controls"] == 7
         and original_gate["method_report_tuple_field_count"] == 684
         and original_gate["whole_same_job_main_and_tracked_reports_read"] is True
         and original_gate["source_only"] is original_gate["actual_CPython"] is True
         and all(original_gate[key] is False for key in ("actual_native", "actual_Torch",
             "actual_HIA_compiler", "native_qualification_granted", "full_PyTorch_qualification")),
         "complete actual original SOURCE gate binds exact full main/protocol/tracked evidence")
    facts, compiled_wrapper = {}, []
    for index, pin in enumerate(W["files"]):
        raw, fact = read(pin)
        facts[pin["path"]] = fact
        if index < 998:
            need(report["complete_inputs_after"][str(root / pin["path"])] == dict(pin=pin, fact=fact),
                 "all967 original physical input rows remain unchanged after SOURCE stopped")
        elif pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled_wrapper.append(pin)
    need(compiled_wrapper == declared_wrapper_programs
         and tuple(pin["path"] for pin in compiled_wrapper) == EXPECTED_ADDITIONAL_WRAPPER_PYTHON_PATHS,
         "all nine exact complete additional wrapper Python bodies actually compiled in order")
    common = W["common_descriptor_repair"]
    need(common["READY"] == F["common_descriptor_boundary_repair"]["repair_READY"]
         and len(common["operational_sources"]) == 12
         and all(registry[pin["path"]] == pin for pin in common["operational_sources"]),
         "all final12 current common repaired identities bound")
    rejection_controls = gate_controls(report, source_exit, protocol, validate, validate_original_protocol)
    logs = {}
    for name in ("source.stdout", "source.stderr"):
        unused, fact = S.whole(scope / name, limit=MAXIMUM_SOURCE_BYTES)
        logs[name] = fact
    need(S.whole(scope / "source-report.json", limit=LOCAL_REPORT_LIMIT) ==
            (source_raw_report, report_fact)
         and S.whole(scope / "source-consumer-protocol-report.json", limit=LOCAL_REPORT_LIMIT) ==
            (protocol_raw, protocol_fact)
         and S.whole(scope / "gate-summary.json", limit=1024 * 1024) ==
            (original_gate_raw, original_gate_fact)
         and S.whole(scope / "source-exit.json", limit=1024 * 1024) ==
            (source_exit_raw, source_exit_fact)
         and whole(args.input) == wrapper_raw,
         "all complete original reports, exit and wrapper input unchanged through gate")
    for pin in (FIXED_FIXTURE, FIXED_EXECUTION, own, FIXED_SOURCE):
        unused, fact = read(pin)
        need(fact == facts[pin["path"]], "all executable and fixture custody unchanged through gate")
    output.update(status="PASS_ACTUAL_COMPLETE_CANONICAL_ADMISSION_SOURCE_WORKFLOW",
        actual_CPython=True, source_only=True, composition_is_HELD=True,
        fixture=FIXED_FIXTURE, execution_contract=FIXED_EXECUTION,
        source_program=FIXED_SOURCE, wrapper_input=dict(path=INPUT_PATH, **identity(wrapper_raw)),
        current_source_gate=own, complete_original_report=report_fact,
        complete_original_consumer_protocol=protocol_fact, complete_original_SOURCE_gate=original_gate_fact,
        complete_original_tracked_report=report["fresh_tracked_owner_source"]["complete_report"],
        original_source_exit=source_exit_fact, complete_original_stdout_stderr=logs,
        complete_core_input_count=998, complete_core_Python_count=384,
        complete_core_input_bytes=sum(pin["bytes"] for pin in F["files"]),
        complete_wrapper_input_count=1064, additional_wrapper_Python_bodies=compiled_wrapper,
        actual_final_method_controls=322, composition_controls=18, report_boundary_controls=7,
        method_tuple_fields=684, current_HELD_guard_controls=34, current_native_context_guards=12, native_route_source_controls=3,
        actual_package_import_file_counts=[26,27,30],
        gate_rejection_control_count=len(rejection_controls),
        complete_gate_rejection_controls=rejection_controls,
        original_binary_inputs=23, original_binary_bytes=131192,
        complete_runtime_declarations=216, complete_runtime_qualified_names=215,
        unchanged_runtime_declarations=214,
        preserved_duplicate_accessor_declarations=report["complete_current_source_relations"][
            "preserved_duplicate_accessor_declarations"],
        complete_original_finite_counts=component["finite_counts"],
        exact_common_repair=common, source_child_seconds=600, kill_after_seconds=30,
        console_limit_bytes=2097152, all967_complete_physical_custody_rechecked=True,
        full_source_report_read_and_retained=True, exact_original_f58_SOURCE_consumer_contract_checked=True,
        current_common_SOURCE_or_native_gate_granted=False,
        distinct_final_canonical_admission_SOURCE_report=True,
        original_finite_ADMITTED_COMPOSITION_unchanged=None,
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
    report = dict(schema=GATE_SCHEMA, status="FAIL_CANONICAL_ADMISSION_SOURCE_WORKFLOW",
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
