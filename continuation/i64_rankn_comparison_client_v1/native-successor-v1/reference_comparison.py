#!/usr/bin/env python3
"""Actual fixed-wheel six-comparison observations with complete private process custody."""
import argparse
import contextlib
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import sys
import traceback
import types

PREFIX = "continuation/i64_rankn_comparison_client_v1/native-successor-v1/"
PARENT_REFERENCE = {
    "path": "continuation/i64_incremental_native_v1/reference.py",
    "blob_sha": "f38788e16069e69142d6086589b51e72f4d55ae2",
    "bytes": 50386,
    "sha256": "190d9d65ea35ccdbafe2cd479d2af3b58d2706e9259799dacfb25c9173707903"
}
CASE_PROGRAM = {
    "path": "continuation/i64_rankn_comparison_client_v1/native-successor-v1/cases.py",
    "blob_sha": "943a79bbd76340148e421419da50714c1bbc2871",
    "bytes": 8822,
    "sha256": "0ec12c6d689e70ca2cb40357a26f9a054dd6abece66e667bf93d36d2ff6815d0"
}
ORIGINAL_COMPARISON_CASES = {
    "comparison": {
        "path": "tests/rankn_i64_compare/cases.py",
        "blob_sha": "dbac74b6dc9974ae98a36fad5a86ea79ff62b4e6",
        "bytes": 1835,
        "sha256": "ce62a16ebae1922b4720b80d69deb8d6fdf73fe37d1da82b6d6ec1cd9fac161a"
    },
    "default_cases": {
        "path": "tests/rankn_i64_compare/default_cases.py",
        "blob_sha": "17a251cf4482970ef774b31edd77b35bb576b038",
        "bytes": 4741,
        "sha256": "9b819b28d283a6bea7ca878922f4a5ca3ddfbdf1f07849feba51a6f6812a5143"
    },
    "base_cases": {
        "path": "tests/rankn_i64_compare/base_cases.py",
        "blob_sha": "f6f8ece49320d3e7b76316fd336a2f6fc9084813",
        "bytes": 5371,
        "sha256": "4d933ef5319aeacf7882353987542a99892f08cb2a108de8ce2552e72e0c14ca"
    }
}
SELECTION = {
    "id": "comparison-batch",
    "selected_case_count": 84,
    "actual_reference_attempts": 504,
    "complete_reference_children": 1,
    "child_deadline_seconds": 600,
    "actions": [
        1,
        2,
        3,
        4,
        5,
        6
    ],
    "origin_counts": {
        "shift": 27,
        "divrem": 50,
        "Bool_layout": 7
    },
    "complete_legacy_comparison_source_rows": 2566
}
UTILITY = {
    "path": "continuation/source33_r45_geometry_postcondition_v1/apply_repair.py",
    "blob_sha": "3d0f44437b30adc5f003eb1629a8df5137d9e7fd",
    "bytes": 20321,
    "sha256": "6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b"
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORACLE_VERSION = "2.15.0+cpu"
SCHEMA = "heptatorch.i64-rankn-comparison-client.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.i64-rankn-comparison-client.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_COMPARISON504_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_COMPARISON504_CHILD"
PARENT_SCHEMA = "heptatorch.i64-rankn-comparison-client.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_COMPARISON504_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_COMPARISON504_TORCH_REFERENCE"


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("comparison504_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "comparison-reference-input.json",
           "exact independent comparison checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound comparison reference input")
    I = A.decode(raw)
    path = root / PARENT_REFERENCE["path"]
    R = A.load_module(custody.read(path, PARENT_REFERENCE, 1 << 20), path,
                      "comparison504_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], PARENT_REFERENCE)
           and A.same(I["selection"], SELECTION) and A.same(I["dependencies"], R.FIXED)
           and A.same(I["cases"], CASE_PROGRAM)
           and A.same(I["original_comparison_sources"], ORIGINAL_COMPARISON_CASES)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["old_raw2566_qualification_granted"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"},
           "new finite comparison contract retains the complete original process boundary")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete comparison reference entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    for role in ("shift_cases", "divrem_cases", "supervisor"):
        modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"],
                                      "comparison504_original_" + role)
    for role, pin in ORIGINAL_COMPARISON_CASES.items():
        raw = custody.read(root / pin["path"], pin, 1 << 20)
        compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
    pin = ORIGINAL_COMPARISON_CASES["comparison"]
    modules["legacy_comparison"] = A.load_module(
        custody.read(root / pin["path"], pin, 1 << 20), root / pin["path"], "comparison504_legacy_cases")
    path = root / CASE_PROGRAM["path"]
    modules["comparison_cases"] = A.load_module(
        custody.read(path, CASE_PROGRAM, 1 << 20), path, "comparison504_complete_cases")
    modules["comparison_rows"] = modules["comparison_cases"].cases(
        modules["shift_cases"], modules["divrem_cases"], modules["legacy_comparison"])
    case_plan(A, R, modules, SELECTION)
    return A, custody, I, root, R, modules, bodies, SELECTION


def case_plan(A, R, modules, selection):
    C, rows = modules["comparison_cases"], modules["comparison_rows"]
    A.need(A.same(selection, SELECTION) and len(rows) == 84
           and len({row["id"] for row in rows}) == 84
           and sum(len(row["actions"]) for row in rows) == 504
           and A.same(C.COMPARISON_ACTIONS, [1, 2, 3, 4, 5, 6])
           and [C.ACTIONS[n] for n in range(1, 7)] == ["eq", "ne", "lt", "le", "gt", "ge"],
           "all unchanged operand rows and all six exact public comparisons")
    A.need([row["origin"]["family"] for row in rows] == ["shift"] * 27 + ["divrem"] * 50 + ["Bool-layout"] * 7,
           "complete fixed source order with no removed empty input or layout case")
    return [dict(id="comparison-batch", family="comparison", case_digest=C.digest(rows),
                 selections=[dict(case_id=row["id"], actions=[1, 2, 3, 4, 5, 6]) for row in rows])]


def snapshot_bool(A, C, torch, value):
    A.need(value.dtype == torch.bool and value.device.type == "cpu"
           and value.layout == torch.strided and value.requires_grad is False,
           "actual CPU Bool strided no-grad Tensor")
    physical, values = bytes(value.untyped_storage()), value.reshape(-1).tolist()
    A.need(all(type(word) is bool for word in values), "complete actual logical Bool values")
    result = dict(dtype=1, width=1, shape=list(value.shape), strides=list(value.stride()),
                  offset=value.storage_offset(), storage_bytes=value.untyped_storage().nbytes(),
                  numel=value.numel(), logical_hex=bytes(int(word) for word in values).hex(),
                  physical_hex=physical.hex())
    C.bool_metadata(A, result)
    return result


def observe_case(A, R, C, torch, row, actions, output, case_number):
    left, right, relation = R.construct(A, torch, row)
    before_left, before_right = R.snapshot(A, torch, left), R.snapshot(A, torch, right)
    R.check_input(A, before_left, row["left"])
    R.check_input(A, before_right, row["right"])
    result = dict(input=copy.deepcopy(row), left=before_left, right=before_right, results=[])
    A.need(A.same(actions, C.COMPARISON_ACTIONS), "all six actual comparison calls in fixed order")
    for action in actions:
        name = C.ACTIONS[action]
        before_call = dict(schema="heptatorch.i64-reference.before-actual-call.v1",
                           case=copy.deepcopy(row), action=action, name=name,
                           left=R.snapshot(A, torch, left), right=R.snapshot(A, torch, right),
                           actual_process_pid=str(os.getpid()), actual_python=str(Path(sys.executable).resolve()))
        A.put(output / ("before-%03d-action-%d.json" % (case_number, action)), A.encode(before_call))
        try:
            actual = getattr(torch, name)(left, right)
        except Exception as error:
            item = dict(action=action, name=name, status="error",
                        error_type=type(error).__name__, error_message=str(error))
        else:
            item = dict(action=action, name=name, status="success",
                        default=snapshot_bool(A, C, torch, actual))
        result["results"].append(item)
        A.put(output / ("observed-%03d-action-%d.json" % (case_number, action)), A.encode(item))
        A.need(A.same(R.snapshot(A, torch, left), before_left)
               and A.same(R.snapshot(A, torch, right), before_right),
               "complete actual I64 inputs and Storage bytes unchanged after every comparison")
        C.check_result(A, row, item, action)
    return result, relation


def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["comparison_cases"]
    cases = {row["id"]: row for row in modules["comparison_rows"]}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual comparison child evidence")
    output.mkdir(mode=0o700)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED_ONCE", selection=selected,
                  source_selection=SELECTION, cases=[], case_relations=[],
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  actual_Torch_executed=False, native_HIA_executed=False,
                  complete_preparation=R.preparation_binding(prep), primary_failure=None, retention_failures=[],
                  complete_original_private_finish=False, target_source_qualification=False)
    state = primary = None
    try:
        env, private = R.original_boundary(A, custody, root, bodies)
        state = private.begin(env, output, Path(__file__).absolute())
        torch = state["torch"]
        A.need(torch.__version__ == ORACLE_VERSION and torch.version.git_version == ORACLE_COMMIT,
               "actual complete fixed official wheel version and commit")
        report["actual_Torch_executed"] = True
        report["torch_identity"] = dict(version=torch.__version__, git_version=torch.version.git_version,
            dtype=str(torch.int64), cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), python=str(Path(sys.executable).resolve()),
            original_eleven_predicates=state["provenance"])
        for number, chosen in enumerate(selected["selections"]):
            A.need(A.same(chosen["actions"], [1, 2, 3, 4, 5, 6]), "only all six comparisons may execute")
            case, relation = observe_case(A, R, module, torch, cases[chosen["case_id"]],
                                             chosen["actions"], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 84 and sum(len(row["results"]) for row in report["cases"]) == 504,
               "all504 actual comparison observations completed in the original private child")
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        if state is not None:
            try:
                private.finish(state)
                report["complete_original_private_finish"] = True
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        try:
            custody.stable()
            report["complete_fixed_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = CHILD_PASS if primary is None else CHILD_FAIL
        pin = A.put(output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report



def run_one(A, custody, root, R, I, modules, bodies, prep, input_path, input_sha256, selection, output):
    area = output / selection["id"]
    area.mkdir(mode=0o700)
    process = area / "process"
    process.mkdir(mode=0o700)
    child_output = area / "output"
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(input_path),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", selection["id"], "--output", str(child_output)]
    A.put(process / "intent.json", A.encode(dict(argv=argv, cwd=str(root),
                                               timeout_seconds=600, environment=BASE_ENV)))
    result = dict(selection=selection, argv=argv, process_directory=str(process),
                  child_output=str(child_output), original_terminal=None, complete_private_readback=None,
                  child_report=None, child_report_fact=None, error=None, signal=None)
    returned = None
    try:
        with (process / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = modules["supervisor"].execute(argv, process, 600, cwd=root, mirror_stderr=False)
        result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
        if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
            result["signal"] = -returned["exit_code"]
        A.need(returned.get("exit_code") == 0 and returned.get("forced_cleanup") is False
               and not returned.get("timed_out") and returned.get("terminated_process_groups") == [],
               "normal reference child; a retained signal grants no qualification")
        env, P = R.original_boundary(A, custody, root, bodies)
        result["complete_private_readback"] = P.read(env, child_output, process, returned, argv, 600)
        report_raw = custody.read(child_output / "report.json", limit=32 << 20)
        report = A.decode(report_raw)
        A.need(report["status"] == CHILD_PASS
               and A.same(report["selection"], selection)
               and report["primary_failure"] is None and report["retention_failures"] == []
               and report["complete_original_private_finish"] is True
               and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
               and report["source_semantics_commit"] == SOURCE_COMMIT
               and report["actual_oracle_build_commit"] == ORACLE_COMMIT
               and A.same(report["complete_preparation"], R.preparation_binding(prep)),
               "complete actual child report and original finished custody")
        result["child_report"] = report
        result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        result["actual_observation_readback"] = verify_observation_files(
            A, custody, R, modules, selection, child_output, report)
        summary = A.decode(custody.read(process / "runner.stdout"))
        A.need(summary["status"] == report["status"]
               and A.same(summary["report"], dict(path=str(child_output / "report.json"), **A.identity(report_raw))),
               "whole original stdout binds the entire saved report")
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if result["original_terminal"] is None and (process / "runner.json").is_file():
            try:
                returned = A.decode(custody.read(process / "runner.json"))
                result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
                if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
                    result["signal"] = -returned["exit_code"]
            except BaseException as error:
                result["terminal_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                          traceback=traceback.format_exc())
    if result["child_report"] is None and (child_output / "report.json").is_file():
        try:
            raw = custody.read(child_output / "report.json", limit=32 << 20)
            value = A.decode(raw)
            A.need(value["schema"] == CHILD_SCHEMA
                   and value["status"] in (CHILD_PASS, CHILD_FAIL)
                   and A.same(value["selection"], selection)
                   and type(value["actual_Torch_executed"]) is bool
                   and value["native_HIA_executed"] is False
                   and value["source_semantics_commit"] == SOURCE_COMMIT
                   and value["actual_oracle_build_commit"] == ORACLE_COMMIT,
                   "whole original failed child execution evidence, without qualification")
            result["child_report"] = value
            result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        except BaseException as error:
            result["child_report_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc())
    A.put(area / "observation.json", A.encode(result))
    return result



def verify_observation_files(A, custody, R, modules, selected, output, report):
    C = modules["comparison_cases"]
    originals = {row["id"]: row for row in modules["comparison_rows"]}
    A.need(type(report["cases"]) is list and len(report["cases"]) == 84
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 84,
           "exact84 actual observation rows and relationships")
    facts = []
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"])):
        original = originals[chosen["case_id"]]
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], original) and A.same(chosen["actions"], C.COMPARISON_ACTIONS)
               and type(observed["results"]) is list and len(observed["results"]) == 6,
               "complete original source operand row and six actual outcomes")
        for side in ("left", "right"):
            R.check_input(A, observed[side], original[side])
        A.need(relation["relation"] == original["relation"]
               and relation["same_Tensor"] is (original["relation"] == "same-handle")
               and relation["same_Storage"] is (original["relation"] != "independent"),
               "actual original same-handle/Storage relationships")
        for action, value in zip(C.COMPARISON_ACTIONS, observed["results"]):
            C.check_result(A, original, value, action)
            path = output / ("before-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            before = A.decode(raw)
            A.need(set(before) == {"schema", "case", "action", "name", "left", "right",
                                  "actual_process_pid", "actual_python"}
                   and before["schema"] == "heptatorch.i64-reference.before-actual-call.v1"
                   and A.same(before["case"], original) and type(before["action"]) is int
                   and before["action"] == action and before["name"] == C.ACTIONS[action]
                   and A.same(before["left"], observed["left"]) and A.same(before["right"], observed["right"])
                   and type(before["actual_process_pid"]) is str and str(int(before["actual_process_pid"]))
                       == before["actual_process_pid"] and int(before["actual_process_pid"]) > 0
                   and before["actual_python"] == report["torch_identity"]["python"],
                   "whole original before-actual-call file and exact unmodified operands")
            facts.append(dict(path=str(path), **A.identity(raw)))
            path = output / ("observed-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            A.need(A.same(A.decode(raw), value), "whole independently retained actual comparison outcome")
            facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 1008, "all504 complete before-call and504 actual result files")
    return dict(actual_before_and_after_files=facts, observations=504, cases=84,
                all_complete_original_results_rebuilt=True)


def family_report(A, R, I, modules, observations, input_identity):
    A.need(len(observations) == 1, "one independently observed comparison child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "comparison-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "one normal complete original-custody actual comparison child")
    C, originals = modules["comparison_cases"], modules["comparison_rows"]
    report, ordered = observation["child_report"], observation["child_report"]["cases"]
    A.need(len(ordered) == 84 and [row["input"]["id"] for row in ordered] == [row["id"] for row in originals],
           "all84 full source input rows in exact fixed order")
    successes = refusals = 0
    for original, row in zip(originals, ordered):
        A.need(set(row) == {"input", "left", "right", "results"} and A.same(row["input"], original)
               and len(row["results"]) == 6, "entire original row and six actual outcomes")
        for side in ("left", "right"):
            R.check_input(A, row[side], original[side])
        for action, result in zip(C.COMPARISON_ACTIONS, row["results"]):
            C.check_result(A, original, result, action)
            successes += result["status"] == "success"
            refusals += result["status"] == "error"
    A.need(successes + refusals == 504, "all504 actual successes and retained exceptions")
    provenance = [dict(selection=observation["selection"], child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.i64-rankn-comparison.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_I64_COMPARISON504_REFERENCE",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=CASE_PROGRAM, original_comparison_sources=ORIGINAL_COMPARISON_CASES,
                original_shift_cases=R.FIXED["shift_cases"], original_divrem_cases=R.FIXED["divrem_cases"],
                source_selection=SELECTION, case_digest=C.digest(originals),
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                selected_cases=84, observed_actions=504, successful_results=successes,
                actual_RuntimeError_results=refusals, selected_actions=C.COMPARISON_ACTIONS,
                Torch_executed=True, native_HIA_executed=False,
                cases=ordered, complete_actual_child_evidence=provenance,
                word_payload_encoding="complete-little-endian-I64-input-hex-and-one-byte-Bool-output-hex",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                target_source_version_equivalence_independently_reproved=False,
                old_raw2566_qualification_granted=False,
                target_source_qualification=False, full_PyTorch_qualification=False)


def complete_tree(A, custody, output, *, omit=()):
    files = []
    for name in A.inventory(output):
        if name in omit:
            continue
        path = A.relative(output, name)
        raw = custody.read(path, limit=64 << 20)
        files.append(dict(path=name, **A.identity(raw)))
    return files



def source_controls(A, modules):
    C, rows = modules["comparison_cases"], modules["comparison_rows"]
    results = []
    def positive(name, call):
        call()
        results.append(dict(name=name, expected_rejection=False, status="PASS"))
    def negative(name, call):
        try:
            call()
        except (ValueError, KeyError, TypeError):
            results.append(dict(name=name, expected_rejection=True, status="PASS"))
        else:
            raise ValueError("comparison source mutation accepted: " + name)
    positive("complete84-and504", lambda: A.need(
        len(rows) == 84 and sum(len(row["actions"]) for row in rows) == 504, "all finite rows/actions"))
    positive("eleven-original-empty-offsets-unmodified", lambda: A.need(
        sum(any(math.prod(row[side]["shape"]) == 0 and row[side]["offset"] == 5
                and row[side]["storage_elements"] == 2 for side in ("left", "right"))
            for row in rows) == 11, "eleven original empty backing descriptors"))
    scalar = dict(dtype=1, width=1, shape=[], strides=[], offset=0, storage_bytes=1,
                  numel=1, logical_hex="01", physical_hex="01")
    vector = dict(dtype=1, width=1, shape=[2, 2], strides=[1, 2], offset=0, storage_bytes=4,
                  numel=4, logical_hex="01000001", physical_hex="01000001")
    empty = dict(dtype=1, width=1, shape=[0, 262144, 262144, 262144, 512], strides=[-1, 8, 4, 2, 1],
                 offset=0, storage_bytes=0, numel=0, logical_hex="", physical_hex="")
    for name, value in (("scalar-Bool", scalar), ("permuted-Bool", vector), ("empty-observation-only", empty)):
        positive(name, lambda value=value: C.bool_metadata(A, value))
    negative_rows = [
        ("dtype", dict(scalar, dtype=2)), ("dtype-float", dict(scalar, dtype=1.0)),
        ("width", dict(scalar, width=8)), ("width-float", dict(scalar, width=1.0)),
        ("shape-float", dict(vector, shape=[2.0, 2])),
        ("shape-negative", dict(vector, shape=[-2, -2])),
        ("shape-limit", dict(empty, shape=[0, 262145, 262144, 262144, 512])),
        ("strides-float", dict(vector, strides=[1.0, 2])),
        ("stride-bound", dict(empty, strides=[1 << 63, 8, 4, 2, 1])),
        ("numel-float", dict(scalar, numel=1.0)), ("numel-mismatch", dict(scalar, numel=0)),
        ("offset-float", dict(scalar, offset=0.0)), ("address-outside", dict(scalar, offset=1)),
        ("storage-float", dict(scalar, storage_bytes=1.0)),
        ("physical-truncation", dict(scalar, physical_hex="")),
        ("logical-truncation", dict(scalar, logical_hex="")),
        ("noncanonical-hex", dict(scalar, physical_hex="0A", logical_hex="0a")),
        ("non-Bool-word", dict(scalar, physical_hex="02", logical_hex="02")),
        ("unknown-field", dict(scalar, summary_only=True)),
        ("missing-field", {key: value for key, value in scalar.items() if key != "strides"}),
    ]
    for name, value in negative_rows:
        negative(name, lambda value=value: C.bool_metadata(A, value))
    row = rows[0]
    expected = C.expected_success(row, 1)
    default = dict(scalar, logical_hex=expected["logical_hex"], physical_hex=expected["logical_hex"])
    success = dict(action=1, name="eq", status="success", default=default)
    positive("exact-signed-I64-result", lambda: C.check_result(A, row, success, 1))
    negative("wrong-action", lambda: C.check_result(A, row, dict(success, action=2), 1))
    negative("wrong-comparison-name", lambda: C.check_result(A, row, dict(success, name="ne"), 1))
    negative("unearned-error", lambda: C.check_result(
        A, row, dict(action=1, name="eq", status="error", error_type="RuntimeError", error_message="bad"), 1))
    shape_row = next(item for item in rows if item["expected_error"] == "shape")
    negative("shape-false-success", lambda: C.check_result(A, shape_row, success, 1))
    A.need(len(results) == 30 and sum(row["expected_rejection"] for row in results) == 24,
           "all six positive and24 rejection controls executed")
    return dict(schema="heptatorch.i64-rankn-comparison-client.reference-source-controls.v1",
                status="PASS_COMPLETE_COMPARISON504_REFERENCE_SOURCE_ONLY",
                controls=results, total=30, positive=6, negative=24, complete_cases=84,
                actual_reference_plan=504, actual_CPython_source_execution=True,
                actual_Torch=False, actual_HIA=False, native_numeric_qualification=False,
                old_raw2566_qualification_granted=False, full_PyTorch_qualification=False)


def run(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(args.repository, args.input, args.input_sha256)
    A.need(platform.machine() == "x86_64", "fixed official x86-64 CPU wheel")
    prep = R.preparation(A, custody, root, args.reference_root)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external independent reference output")
    output.mkdir(mode=0o700)
    report = dict(schema=PARENT_SCHEMA, status="ENTERED_ONCE",
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  plan=case_plan(A, R, modules, selection), complete_preparation=prep,
                  complete_source_controls=source_controls(A, modules),
                  observations=[], family=None, primary_failure=None, retention_failures=[],
                  actual_Torch_reference=False, actual_HIA=False,
                  target_source_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        selected = report["plan"][0]
        observation = run_one(A, custody, root, R, I, modules, bodies, prep,
                               Path(args.input).absolute(), args.input_sha256, selected, output)
        report["observations"].append(observation)
        A.need(observation["error"] is None and observation["signal"] is None,
               "independent comparison child completed all original private-custody checks")
        input_identity = dict(path=PREFIX + "comparison-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules, report["observations"], input_identity)
        report["family"] = A.put(output / "comparison-reference.json", A.encode(family))
        report["actual_Torch_reference"] = True
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        report["child_execution_evidence"] = [
            dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                 actual_Torch_executed=None if row["child_report"] is None
                     else row["child_report"]["actual_Torch_executed"],
                 signal=row["signal"], observation_error=row["error"])
            for row in report["observations"]]
        observed = [row["actual_Torch_executed"] for row in report["child_execution_evidence"]]
        report["actual_Torch_reference"] = (True if any(value is True for value in observed)
                                             else None if any(value is None for value in observed) else False)
        try:
            report["complete_original_artifacts"] = complete_tree(A, custody, output)
            custody.stable()
            report["complete_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = PARENT_PASS if primary is None else PARENT_FAIL
        pin = A.put(output / "reference-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report



def read_complete_reference(repository, input_path, input_sha256, output):
    """Full pure stopped private-child reference replay; does not import Torch or spawn a process."""
    A, custody, I, root, R, modules, bodies, selection = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    report_raw = custody.read(output / "reference-report.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == PARENT_SCHEMA and report["status"] == PARENT_PASS
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["plan"], case_plan(A, R, modules, selection))
           and len(report["observations"]) == 1 and report["actual_Torch_reference"] is True
           and report["actual_HIA"] is False and report["target_source_qualification"] is False
           and report["full_PyTorch_qualification"] is False
           and report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["child_execution_evidence"], [
               dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                    actual_Torch_executed=row["child_report"]["actual_Torch_executed"],
                    signal=row["signal"], observation_error=row["error"])
               for row in report["observations"]])
           and report["child_execution_evidence"][0]["actual_Torch_executed"] is True,
           "complete comparison504 reference success and proven actual private child")
    A.need(A.same(report["complete_source_controls"], source_controls(A, modules)),
           "complete actual comparison SOURCE controls replay identically")
    pins = report["complete_original_artifacts"]
    A.need(type(pins) is list and len({row["path"] for row in pins}) == len(pins)
           and A.inventory(output) == sorted(["reference-report.json"] + [row["path"] for row in pins]),
           "complete exact original comparison reference artifact inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    prep = R.preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "entire original private preparation unchanged")
    observation, chosen = report["observations"][0], report["plan"][0]
    area = output / chosen["id"]
    saved = A.decode(custody.read(area / "observation.json", limit=32 << 20))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual comparison child")
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", chosen["id"], "--output", str(area / "output")]
    terminal = R.full_terminal(A, custody, area / "process", saved["original_terminal"]["receipt"], argv, 600)
    A.need(A.same(terminal, saved["original_terminal"]), "all original process receipts and both complete streams")
    env, private = R.original_boundary(A, custody, root, bodies)
    whole = private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
    A.need(A.same(whole, saved["complete_private_readback"]), "all unchanged original private predicates replayed")
    raw = custody.read(area / "output/report.json", saved["child_report_fact"]["identity"], 32 << 20)
    child_report = A.decode(raw)
    A.need(A.same(child_report, saved["child_report"]) and child_report["schema"] == CHILD_SCHEMA
           and child_report["status"] == CHILD_PASS and A.same(child_report["selection"], chosen)
           and A.same(child_report["source_selection"], SELECTION)
           and child_report["primary_failure"] is None and child_report["retention_failures"] == []
           and child_report["actual_Torch_executed"] is True and child_report["native_HIA_executed"] is False
           and child_report["complete_original_private_finish"] is True
           and A.same(child_report["complete_preparation"], R.preparation_binding(prep))
           and child_report["torch_identity"]["version"] == ORACLE_VERSION
           and child_report["torch_identity"]["git_version"] == ORACLE_COMMIT,
           "entire successful actual private child and exact frozen Torch identity")
    original_observations = verify_observation_files(
        A, custody, R, modules, chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all1008 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "comparison-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules, report["observations"], input_identity)
    path, pin = output / "comparison-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, 32 << 20)
    A.need(raw == A.encode(wanted), "entire comparison family rebuilt from the comparison504 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-rankn-comparison-client.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_COMPARISON504_TORCH_REFERENCE_ONLY",
                report=dict(fact=custody.files[str(output / "reference-report.json")], value=report),
                complete_family_file=family, complete_original_artifacts=pins,
                complete_input_custody=custody.files,
                actual_Torch_rerun=False, actual_HIA=False, target_source_qualification=False,
                full_PyTorch_qualification=False)



def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "child", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-root")
    parser.add_argument("--selection")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.mode == "source":
        A, custody, I, root, R, modules, bodies, selection = bootstrap(
            args.repository, args.input, args.input_sha256)
        plan = case_plan(A, R, modules, selection)
        controls = source_controls(A, modules)
        custody.stable()
        print(json.dumps(dict(schema="heptatorch.i64-comparison504.reference-source.v1",
                              status=controls["status"], complete_cases=84, actual_plan=plan,
                              complete_controls=controls, fixed_dependencies=I["dependencies"],
                              actual_CPython_source_execution=True, actual_Torch=False,
                              actual_HIA=False, qualification=False), sort_keys=True), flush=True)
        return 0
    if args.output is None or (args.mode in ("run", "child") and args.reference_root is None) \
            or (args.mode == "child" and args.selection is None):
        parser.error("mode requires explicit output/reference-root/child selection")
    if args.mode == "child":
        child(args)
    elif args.mode == "run":
        run(args)
    else:
        result = read_complete_reference(args.repository, args.input, args.input_sha256, args.output)
        print(json.dumps(dict(status=result["status"], reference=result["complete_family_file"]["pin"],
                              actual_Torch_rerun=False, actual_HIA=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
