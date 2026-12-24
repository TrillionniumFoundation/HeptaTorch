#!/usr/bin/env python3
"""Independent actual fixed-wheel76 unary observations on nineteen whole I64 inputs.

One unchanged original private child observes neg/abs/sign/bitwise_not.
Input and output words remain complete little-endian hex; no model supplies values.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

PREFIX = "continuation/private_reference_cache_v1/unary/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
SELECTION = {
    "path": "continuation/i64_unary_public_v1/native-v1/selection.json",
    "blob_sha": "4295b28fca6a3e8ea1ac2c920114d31b363997d5",
    "bytes": 2974,
    "sha256": "b7433091a11cf9331f3d37c35ee713038f6e5575f3ecf487aa16b9271a444add"
}
CASES = {
    "path": "continuation/i64_unary_public_v1/native-v1/cases.py",
    "blob_sha": "bef56a2034c75b78a13869e9e8505e715a005af0",
    "bytes": 5572,
    "sha256": "491b741c057c497393cdb1841c9541806864d336d285c15ef0de3ffd6276e387"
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
SCHEMA = "heptatorch.i64-unary-public.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.i64-unary-public.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_UNARY76_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_UNARY76_CHILD"
PARENT_SCHEMA = "heptatorch.i64-unary-public.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_UNARY76_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_UNARY76_TORCH_REFERENCE"
EXPECTED_IDS = [
    "rank-00-dense",
    "rank-01-dense",
    "rank-02-dense",
    "rank-04-dense",
    "rank-05-dense",
    "rank-16-dense",
    "rank-32-dense",
    "rank-64-dense",
    "rank-02-permuted",
    "rank-05-permuted",
    "rank-02-gapped",
    "rank-05-zero",
    "rank-05-overlap",
    "rank-01-max-stride",
    "rank-05-max-stride",
    "rank-64-max-stride",
    "rank-01-empty-at-extent",
    "rank-05-empty-at-extent",
    "rank-64-empty-at-extent"
]


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("unary76_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "unary-reference-input.json",
           "exact independent reference checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound independent reference input")
    I = A.decode(raw)
    pp = PARENT_REFERENCE
    path = root / pp["path"]
    R = A.load_module(custody.read(path, pp, 1 << 20), path, "unary76_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], pp)
           and A.same(I["selection"], SELECTION) and A.same(I["cases_source"], CASES)
           and A.same(I["dependencies"], R.FIXED)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and A.same([I["original_case_count"], I["original_action_count"], I["selected_case_count"],
                       I["actual_reference_attempts"], I["complete_reference_children"],
                       I["child_deadline_seconds"]], [19, 76, 19, 76, 1, 600])
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"},
           "new independent76 contract preserves all original custody requirements")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete independent reference entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    selection = A.decode(custody.read(root / SELECTION["path"], SELECTION, 1 << 20))
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    for role in ("supervisor",):
        modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"],
                                      "unary76_original_" + role)
    modules["unary_cases"] = A.load_module(custody.read(root / CASES["path"], CASES, 1 << 20),
        root / CASES["path"], "unary76_complete_cases")
    case_plan(A, R, modules, selection)
    return A, custody, I, root, R, modules, bodies, selection


def case_plan(A, R, modules, selection):
    module = modules["unary_cases"]
    rows = module.cases()
    A.need(len(rows) == 19 and sum(len(row["actions"]) for row in rows) == 76
           and [row["id"] for row in rows] == list(EXPECTED_IDS),
           "entire fixed nineteen unary inputs and seventy-six operations")
    A.need(selection["schema"] == "heptatorch.i64-unary-public.complete-reference-selection.v1"
           and A.same(selection["cases_source"], CASES)
           and A.same([selection["selected_case_count"], selection["actual_reference_attempts"],
                       selection["reference_children"]], [19, 76, 1])
           and selection["selection_id"] == "unary-batch"
           and A.same(selection["actions"], [1, 2, 3, 4])
           and selection["unmodified_I64_HIA_kernel"] is True
           and selection["public_empty_offset_at_extent_only"] is True
           and selection["actual_Torch_executed"] is False
           and selection["actual_HIA_executed"] is False and selection["qualification"] is False,
           "whole exact independent unary reference selection")
    chosen = selection["selections"]
    A.need(type(chosen) is list and [row["case_id"] for row in chosen] == list(EXPECTED_IDS)
           and all(type(row) is dict and set(row) == {"case_id", "actions"}
                   and A.same(row["actions"], [1, 2, 3, 4]) for row in chosen),
           "only the exact four unary operations for every fixed input")
    A.need(A.same(module.ACTIONS, {1: "neg", 2: "abs", 3: "sign", 4: "bitwise_not"})
           and len(module.plan()) == 19, "original unary opcode157 operation meanings")
    return [dict(id="unary-batch", family="unary",
                 selections=[dict(case_id=row["case_id"], actions=[1, 2, 3, 4]) for row in chosen])]


def check_result(A, R, module, original, value, action, original_input):
    A.need(type(value) is dict
           and set(value) == {"action", "name", "status", "default", "input_after"}
           and type(value["action"]) is int and value["action"] == action
           and value["name"] == module.ACTIONS[action] and value["status"] == "success",
           "one complete actual successful fixed unary observation")
    R.check_metadata(A, value["default"])
    R.check_input(A, value["input_after"], original["left"])
    A.need(A.same(value["input_after"], original_input)
           and A.same(value["default"]["shape"], original["left"]["shape"]),
           "entire observed input unchanged and output shape retained")
    return value


def observe_case(A, R, module, torch, row, output, number):
    left, right, relation = R.construct(A, torch, row)
    A.need(left is right and relation["same_Tensor"] is True and relation["same_Storage"] is True,
           "the unary corpus has one real Tensor operand per case")
    initial = R.snapshot(A, torch, left)
    R.check_input(A, initial, row["left"])
    observed = dict(input=row, left=initial, right=initial, results=[])
    functions = {1: torch.neg, 2: torch.abs, 3: torch.sign, 4: torch.bitwise_not}
    for action in (1, 2, 3, 4):
        name = module.ACTIONS[action]
        before = dict(schema="heptatorch.i64-unary-reference.before-actual-call.v1",
                      case=row, action=action, name=name, left=initial, right=initial,
                      actual_process_pid=str(os.getpid()),
                      actual_python=str(Path(sys.executable).resolve()))
        A.put(output / ("before-%03d-action-%d.json" % (number, action)), A.encode(before))
        try:
            result = functions[action](left)
            A.need(result is not left
                   and result.untyped_storage()._cdata != left.untyped_storage()._cdata,
                   "actual Torch unary result has an independent Tensor and Storage")
            value = dict(action=action, name=name, status="success",
                         default=R.snapshot(A, torch, result), input_after=R.snapshot(A, torch, left))
            check_result(A, R, module, row, value, action, initial)
        except Exception as error:
            value = dict(action=action, name=name, status="exception",
                         error_type=type(error).__name__, error_message=str(error),
                         input_after=R.snapshot(A, torch, left))
        A.put(output / ("observed-%03d-action-%d.json" % (number, action)), A.encode(value))
        observed["results"].append(value)
    return observed, relation


def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["unary_cases"]
    cases = {row["id"]: row for row in module.cases()}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual unary child evidence")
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
            A.need(A.same(chosen["actions"], [1, 2, 3, 4]), "only fixed unary operations may execute")
            case, relation = observe_case(A, R, module, torch, cases[chosen["case_id"]], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 19 and sum(len(row["results"]) for row in report["cases"]) == 76
               and all(value["status"] == "success" for row in report["cases"] for value in row["results"]),
               "all76 actual unary observations succeeded in the original private child")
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
            A, custody, R, modules["unary_cases"], selection, child_output, report)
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


def verify_observation_files(A, custody, R, module, selected, output, report):
    originals = {row["id"]: row for row in module.cases()}
    A.need(type(report["cases"]) is list and len(report["cases"]) == 19
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 19,
           "all nineteen actual unary observations and single-Tensor relations")
    facts = []
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"])):
        original = originals[chosen["case_id"]]
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], original) and A.same(chosen["actions"], [1, 2, 3, 4])
               and type(observed["results"]) is list and len(observed["results"]) == 4,
               "whole fixed source input and four actual unary results")
        for side in ("left", "right"):
            R.check_input(A, observed[side], original[side])
        A.need(A.same(observed["left"], observed["right"])
               and relation["relation"] == "same-handle"
               and relation["same_Tensor"] is True and relation["same_Storage"] is True
               and relation["left_Storage"] == relation["right_Storage"],
               "one complete actual unary input with exact retained Storage relation")
        for action, value in zip((1, 2, 3, 4), observed["results"]):
            check_result(A, R, module, original, value, action, observed["left"])
            path = output / ("before-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            before = A.decode(raw)
            A.need(set(before) == {"schema", "case", "action", "name", "left", "right",
                                  "actual_process_pid", "actual_python"}
                   and before["schema"] == "heptatorch.i64-unary-reference.before-actual-call.v1"
                   and A.same(before["case"], original) and type(before["action"]) is int
                   and before["action"] == action and before["name"] == module.ACTIONS[action]
                   and A.same(before["left"], observed["left"]) and A.same(before["right"], observed["right"])
                   and type(before["actual_process_pid"]) is str
                   and str(int(before["actual_process_pid"])) == before["actual_process_pid"]
                   and int(before["actual_process_pid"]) > 0
                   and before["actual_python"] == report["torch_identity"]["python"],
                   "whole before-call physical input and actual process identity")
            facts.append(dict(path=str(path), **A.identity(raw)))
            path = output / ("observed-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            A.need(A.same(A.decode(raw), value), "entire independently retained actual unary result")
            facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 152, "all76 complete before-call and76 actual-result files")
    return dict(actual_before_and_after_files=facts, observations=76, cases=19,
                all_complete_original_results_rebuilt=True)


def family_report(A, R, I, module, observations, input_identity):
    A.need(len(observations) == 1, "one independently observed original private unary child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "unary-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "normal complete original-custody actual unary child")
    originals = {row["id"]: row for row in module.cases()}
    report = observation["child_report"]
    ordered = report["cases"]
    A.need(len(ordered) == 19 and [row["input"]["id"] for row in ordered] == list(EXPECTED_IDS),
           "all nineteen current original inputs in fixed order")
    for row in ordered:
        original = originals[row["input"]["id"]]
        A.need(set(row) == {"input", "left", "right", "results"} and A.same(row["input"], original)
               and len(row["results"]) == 4 and A.same(row["left"], row["right"]),
               "whole unary input and exactly four complete results")
        for side in ("left", "right"):
            R.check_input(A, row[side], original[side])
        for action, value in zip((1, 2, 3, 4), row["results"]):
            check_result(A, R, module, original, value, action, row["left"])
    provenance = [dict(selection=observation["selection"],
                       child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.i64-unary-public.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_I64_UNARY76_REFERENCE",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=CASES, source_selection=SELECTION,
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                selected_cases=19, observed_actions=76, selected_actions=[1, 2, 3, 4],
                Torch_executed=True, native_HIA_executed=False, cases=ordered,
                complete_actual_child_evidence=provenance,
                word_payload_encoding="complete-little-endian-I64-hex",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                target_source_version_equivalence_independently_reproved=False,
                target_source_qualification=False, full_PyTorch_qualification=False)


def bind_family(A, R, module, value, reference_program, reference_input):
    """Validate the whole family; the caller separately replays original private stopped custody."""
    A.need(type(value) is dict
           and value["schema"] == "heptatorch.i64-unary-public.actual-torch-reference.v1"
           and value["status"] == "PASS_FIXED_TORCH_I64_UNARY76_REFERENCE"
           and value["source_semantics_commit"] == SOURCE_COMMIT
           and value["upstream_commit"] == SOURCE_COMMIT
           and value["actual_oracle_build_commit"] == ORACLE_COMMIT
           and value["oracle_version"] == ORACLE_VERSION
           and A.same(value["cases_source"], CASES) and A.same(value["source_selection"], SELECTION)
           and A.same(value["reference_program"], reference_program)
           and A.same(value["reference_input"], reference_input)
           and A.same([value["selected_cases"], value["observed_actions"]], [19, 76])
           and A.same(value["selected_actions"], [1, 2, 3, 4])
           and value["Torch_executed"] is True and value["native_HIA_executed"] is False
           and value["target_source_version_equivalence_independently_reproved"] is False
           and value["target_source_qualification"] is False
           and value["full_PyTorch_qualification"] is False,
           "complete fixed independent76 reference identity and limited actual-wheel scope")
    source = module.cases()
    A.need(type(value["cases"]) is list and len(value["cases"]) == len(source) == 19
           and type(value["complete_actual_child_evidence"]) is list
           and len(value["complete_actual_child_evidence"]) == 1,
           "all ordered input cases and one original private child evidence packet")
    result = {}
    for expected, observed in zip(source, value["cases"]):
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], expected)
               and A.same(observed["left"], observed["right"])
               and type(observed["results"]) is list and len(observed["results"]) == 4,
               "whole exact unary input and result population")
        for side in ("left", "right"):
            R.check_input(A, observed[side], expected[side])
        for action, actual in zip((1, 2, 3, 4), observed["results"]):
            check_result(A, R, module, expected, actual, action, observed["left"])
        result[expected["id"]] = observed
    return result


def complete_tree(A, custody, output, *, omit=()):
    files = []
    for name in A.inventory(output):
        if name in omit:
            continue
        path = A.relative(output, name)
        raw = custody.read(path, limit=64 << 20)
        files.append(dict(path=name, **A.identity(raw)))
    return files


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
               "independent unary child completed all original private-custody checks")
        input_identity = dict(path=PREFIX + "unary-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules["unary_cases"], report["observations"], input_identity)
        report["family"] = A.put(output / "unary-reference.json", A.encode(family))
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
        observed_execution = [row["actual_Torch_executed"] for row in report["child_execution_evidence"]]
        report["actual_Torch_reference"] = (True if any(value is True for value in observed_execution)
            else None if any(value is None for value in observed_execution) else False)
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
           "complete independent76 reference success and proven actual private child")
    pins = report["complete_original_artifacts"]
    A.need(type(pins) is list and len({row["path"] for row in pins}) == len(pins)
           and A.inventory(output) == sorted(["reference-report.json"] + [row["path"] for row in pins]),
           "complete exact original unary reference artifact inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    prep = R.preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "entire original private preparation unchanged")
    observation, chosen = report["observations"][0], report["plan"][0]
    area = output / chosen["id"]
    saved = A.decode(custody.read(area / "observation.json", limit=32 << 20))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual unary child")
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
        A, custody, R, modules["unary_cases"], chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all152 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "unary-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules["unary_cases"], report["observations"], input_identity)
    path, pin = output / "unary-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, 32 << 20)
    A.need(raw == A.encode(wanted), "entire unary family rebuilt from the independent76 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-unary-public.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_UNARY76_TORCH_REFERENCE_ONLY",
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
        custody.stable()
        print(json.dumps(dict(schema="heptatorch.i64-unary76.reference-source.v1",
                              status="PASS_COMPLETE_UNARY76_REFERENCE_SOURCE_ONLY",
                              complete_original_case_count=19, complete_original_action_count=76,
                              actual_plan=plan, fixed_dependencies=I["dependencies"],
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
