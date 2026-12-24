#!/usr/bin/env python3
"""Independent actual fixed-wheel52 I64 heaviside observations.

One unchanged private child executes all original50 operand pairs plus2 signed-boundary pairs.
Existing divrem50/183 is retained as a separate required original gate.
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

PREFIX = "continuation/i64_heaviside_v1/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
SELECTION = {
    "path": "continuation/i64_heaviside_v1/reference-selection.json",
    "blob_sha": "3394666cd27a684f065eed6efb9c87e7add70e84",
    "bytes": 1049,
    "sha256": "0078ab1c75f4c4dbd0cbb2e7f5492c54c87c12ec1eb260b7b10df814230777bc"
}
CASES = {
    "path": "continuation/i64_heaviside_v1/cases.py",
    "blob_sha": "e6ba52468609a9434900649bf573837cb882e7bd",
    "bytes": 4952,
    "sha256": "5e376888e19de6ceeade0fd75ef4fbc2d6b6715c609bc6cf7b9339971386731d"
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
SCHEMA = "heptatorch.i64-heaviside.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.i64-heaviside.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_HEAVISIDE52_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_HEAVISIDE52_CHILD"
PARENT_SCHEMA = "heptatorch.i64-heaviside.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_HEAVISIDE52_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_HEAVISIDE52_TORCH_REFERENCE"


REPORT_LIMIT_BYTES = 64 << 20


def put_report(A, path, raw, mode=0o600):
    A.need(type(raw) is bytes and len(raw) <= REPORT_LIMIT_BYTES,
           "complete report exceeds fixed 64MiB write bound")
    path = Path(path)
    A.no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        A.need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = A.Custody()
    A.need(check.read(path, A.identity(raw), REPORT_LIMIT_BYTES) == raw,
           "whole output write/readback")
    return dict(path=str(path), **A.identity(raw))


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("arithmetic33_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "heaviside-reference-input.json",
           "exact independent reference checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound independent reference input")
    I = A.decode(raw)
    pp = PARENT_REFERENCE
    path = root / pp["path"]
    R = A.load_module(custody.read(path, pp, 1 << 20), path, "arithmetic33_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], pp)
           and A.same(I["selection"], SELECTION) and A.same(I["cases_source"], CASES)
           and A.same(I["dependencies"], R.FIXED)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and A.same([I["original_case_count"], I["original_action_count"], I["selected_case_count"],
                       I["actual_reference_attempts"], I["complete_reference_children"],
                       I["child_deadline_seconds"]], [50, 183, 52, 52, 1, 600])
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"},
           "independent52 heaviside contract preserves all original custody requirements")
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
    for role in ("divrem_cases", "supervisor"):
        modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"],
                                      "arithmetic33_original_" + role)
    modules["heaviside_cases"] = make_cases(A, custody, root, modules["divrem_cases"])
    case_plan(A, R, modules, selection)
    return A, custody, I, root, R, modules, bodies, selection


def make_cases(A, custody, root, original):
    module = A.load_module(custody.read(root / CASES["path"], CASES, 1 << 20),
                          root / CASES["path"], "fixed_heaviside_complete52_recipe_source")
    def scalar(action, left, right):
        A.need(type(action) is int and action == 7, "only exact heaviside scalar cross-check")
        return module.scalar_expected(left, right)
    return types.SimpleNamespace(ACTIONS=module.ACTIONS,
                                 cases=lambda: module.cases(original),
                                 scalar_expected=scalar, original=original, source=module)


def case_plan(A, R, modules, selection):
    original = modules["divrem_cases"]
    originals = original.cases()
    A.need(len(originals) == 50 and sum(len(row["actions"]) for row in originals) == 183
           and len({row["id"] for row in originals}) == 50,
           "entire unchanged original50/183 source population")
    A.need(selection["schema"] == "heptatorch.i64-heaviside.complete-reference-selection.v1"
           and A.same(selection["cases_source"], CASES)
           and A.same(selection["original_cases_source"], R.FIXED["divrem_cases"])
           and A.same([selection["original_case_count"], selection["original_action_count"],
                       selection["selected_case_count"], selection["actual_reference_attempts"],
                       selection["reference_children"]], [50, 183, 52, 52, 1])
           and selection["selection_id"] == "heaviside-batch"
           and selection["actual_actions"] == [7]
           and selection["original_operand_pairs_retained"] == 50
           and selection["new_signed_extrema_pairs"] == 2
           and selection["successes"] == 50 and selection["broadcast_refusals"] == 2
           and selection["original_divrem_actions_executed_by_this_collector"] is False
           and selection["original_divrem_gate_required_separately"] is True
           and selection["qualification"] is False, "entire fixed new reference population")
    rows = modules["heaviside_cases"].cases()
    A.need(len(rows) == 52 and len({row["id"] for row in rows}) == 52
           and all(row["actions"] == [7] and row["expected_error"] in (None, "shape") for row in rows)
           and sum(row["expected_error"] == "shape" for row in rows) == 2,
           "exact52 new recipes and2 inherited shape refusals")
    for index, (old, new) in enumerate(zip(originals, rows)):
        A.need(new["id"] == "heaviside-" + old["id"]
               and all(A.same(new[key], old[key]) for key in ("relation", "left", "right"))
               and A.same(new["origin"], dict(kind="complete-original-divrem-operand-pair", index=index,
                    original_id=old["id"], complete_original_recipe_sha256=original.digest(old))),
               "whole original operand pair retained without normalization")
    A.need([row["id"] for row in rows[50:]] ==
           ["heaviside-zero-preserves-all64-value-bits", "heaviside-signed-input-with-zero-values"],
           "both signed64 extreme cases retained")
    return [dict(id="heaviside-batch", family="heaviside",
                 selections=[dict(case_id=row["id"], actions=[7]) for row in rows])]



def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["heaviside_cases"]
    cases = {row["id"]: row for row in module.cases()}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual arithmetic child evidence")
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
            A.need(A.same(chosen["actions"], [7]), "only exact heaviside may execute")
            case, relation = R.observe_case(A, module, torch, cases[chosen["case_id"]],
                                             chosen["actions"], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 52 and sum(len(row["results"]) for row in report["cases"]) == 52,
               "all52 actual heaviside observations completed in the original private child")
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
        pin = put_report(A, output / "report.json", A.encode(report))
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
               and "timed_out" not in returned and returned.get("terminated_process_groups") == [],
               "normal reference child; a retained signal grants no qualification")
        env, P = R.original_boundary(A, custody, root, bodies)
        result["complete_private_readback"] = P.read(env, child_output, process, returned, argv, 600)
        report_raw = custody.read(child_output / "report.json", limit=REPORT_LIMIT_BYTES)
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
            A, custody, R, modules["heaviside_cases"], selection, child_output, report)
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
            raw = custody.read(child_output / "report.json", limit=REPORT_LIMIT_BYTES)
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
    put_report(A, area / "observation.json", A.encode(result))
    return result


def verify_observation_files(A, custody, R, module, selected, output, report):
    originals = {row["id"]: row for row in module.cases()}
    A.need(type(report["cases"]) is list and len(report["cases"]) == 52
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 52,
           "all52 complete actual heaviside observation rows and relationships")
    facts = []
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"])):
        original = originals[chosen["case_id"]]
        A.need(type(observed) is dict and set(observed) == {"input", "left", "right", "results"}
               and A.same(observed["input"], original) and chosen["actions"] == [7]
               and type(observed["results"]) is list and len(observed["results"]) == 1,
               "complete fixed source row and actual heaviside observation")
        for side in ("left", "right"):
            R.check_input(A, observed[side], original[side])
        A.need(relation["relation"] == original["relation"]
               and relation["same_Tensor"] is (original["relation"] == "same-handle")
               and relation["same_Storage"] is (original["relation"] != "independent"),
               "actual original same-handle/Storage relationships")
        for action, value in zip([7], observed["results"]):
            R.check_result(A, module, original, value, action)
            path = output / ("before-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            before = A.decode(raw)
            A.need(set(before) == {"schema", "case", "action", "name", "left", "right",
                                  "actual_process_pid", "actual_python"}
                   and before["schema"] == "heptatorch.i64-reference.before-actual-call.v1"
                   and A.same(before["case"], original) and type(before["action"]) is int
                   and before["action"] == action and before["name"] == module.ACTIONS[action]
                   and A.same(before["left"], observed["left"]) and A.same(before["right"], observed["right"])
                   and type(before["actual_process_pid"]) is str and str(int(before["actual_process_pid"]))
                       == before["actual_process_pid"] and int(before["actual_process_pid"]) > 0
                   and before["actual_python"] == report["torch_identity"]["python"],
                   "complete original before-actual-call evidence and exact operands")
            facts.append(dict(path=str(path), **A.identity(raw)))
            path = output / ("observed-%03d-action-%d.json" % (number, action))
            raw = custody.read(path, limit=1 << 20)
            A.need(A.same(A.decode(raw), value), "complete independently retained actual operation observation")
            facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 104, "all52 complete before-call and52 actual result files")
    return dict(actual_before_and_after_files=facts, observations=52, cases=52,
                all_complete_original_results_rebuilt=True)


def family_report(A, R, I, module, observations, input_identity):
    A.need(len(observations) == 1, "one independently observed heaviside child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "heaviside-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "one normal complete original-custody actual heaviside child")
    original_rows = module.cases()
    originals = {row["id"]: row for row in original_rows}
    report = observation["child_report"]
    ordered = report["cases"]
    A.need(len(ordered) == 52 and [row["input"]["id"] for row in ordered] ==
           [row["id"] for row in original_rows], "all52 fixed input rows in exact order")
    for row in ordered:
        original = originals[row["input"]["id"]]
        A.need(set(row) == {"input", "left", "right", "results"} and A.same(row["input"], original)
               and len(row["results"]) == 1, "entire fixed row and one real operation outcome")
        for side in ("left", "right"):
            R.check_input(A, row[side], original[side])
        R.check_result(A, module, original, row["results"][0], 7)
    A.need(sum(row["results"][0]["status"] == "success" for row in ordered) == 50
           and sum(row["results"][0]["status"] == "error" for row in ordered) == 2,
           "complete50 defined results and2 actual broadcast errors")
    provenance = [dict(selection=observation["selection"],
                       child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.i64-heaviside.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_I64_HEAVISIDE52_REFERENCE",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=CASES, original_cases_source=R.FIXED["divrem_cases"], source_selection=SELECTION,
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                original_cases=50, original_actions=183, selected_cases=52, observed_actions=52,
                selected_actions=[7], Torch_executed=True, native_HIA_executed=False,
                cases=ordered, complete_actual_child_evidence=provenance,
                word_payload_encoding="complete-little-endian-I64-hex",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                target_source_version_equivalence_independently_reproved=False,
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
               "independent arithmetic child completed all original private-custody checks")
        input_identity = dict(path=PREFIX + "heaviside-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules["heaviside_cases"], report["observations"], input_identity)
        report["family"] = put_report(A, output / "heaviside-reference.json", A.encode(family))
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
        pin = put_report(A, output / "reference-report.json", A.encode(report))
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
           "complete independent33 reference success and proven actual private child")
    pins = report["complete_original_artifacts"]
    A.need(type(pins) is list and len({row["path"] for row in pins}) == len(pins)
           and A.inventory(output) == sorted(["reference-report.json"] + [row["path"] for row in pins]),
           "complete exact original arithmetic reference artifact inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    prep = R.preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "entire original private preparation unchanged")
    observation, chosen = report["observations"][0], report["plan"][0]
    area = output / chosen["id"]
    saved = A.decode(custody.read(area / "observation.json", limit=REPORT_LIMIT_BYTES))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual arithmetic child")
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", chosen["id"], "--output", str(area / "output")]
    terminal = R.full_terminal(A, custody, area / "process", saved["original_terminal"]["receipt"], argv, 600)
    A.need(A.same(terminal, saved["original_terminal"])
           and "timed_out" not in terminal["receipt"],
           "all original process receipts and both complete streams")
    env, private = R.original_boundary(A, custody, root, bodies)
    whole = private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
    A.need(A.same(whole, saved["complete_private_readback"]), "all unchanged original private predicates replayed")
    raw = custody.read(area / "output/report.json", saved["child_report_fact"]["identity"], REPORT_LIMIT_BYTES)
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
        A, custody, R, modules["heaviside_cases"], chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all104 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "heaviside-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules["heaviside_cases"], report["observations"], input_identity)
    path, pin = output / "heaviside-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, REPORT_LIMIT_BYTES)
    A.need(raw == A.encode(wanted), "entire arithmetic family rebuilt from the independent33 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_HEAVISIDE52_TORCH_REFERENCE_ONLY",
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
        print(json.dumps(dict(schema="heptatorch.i64-heaviside52.reference-source.v1",
                              status="PASS_COMPLETE_HEAVISIDE52_REFERENCE_SOURCE_ONLY",
                              complete_original_case_count=50, complete_original_action_count=183,
                              selected_cases=52, actual_planned_actions=52, cases_source=CASES,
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
