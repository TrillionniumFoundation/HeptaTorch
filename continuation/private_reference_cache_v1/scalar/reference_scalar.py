#!/usr/bin/env python3
"""Independent actual fixed-wheel462 scalar observations from the full original50-row source.

This producer executes one original private child and only signed-I64 scalar add/sub/mul.
The existing shift/divrem producer and all its boundary requirements remain unchanged.
"""
import argparse
import contextlib
import hashlib
import json
import os
import operator
import struct
from pathlib import Path
import platform
import sys
import traceback
import types

PREFIX = "continuation/private_reference_cache_v1/scalar/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
NATIVE_CASES = {
    "path": "continuation/i64_rankn_scalar_client_v1/native_cases.py",
    "blob_sha": "f1c88590dbfcdc0233e44fa4458e4ca8be68a5cc",
    "bytes": 4895,
    "sha256": "aac455d8052f789e91ee6ffb2fa731c10fc497b714b797d1a1995aa2212ca226"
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
SCHEMA = "heptatorch.i64-rankn-scalar-client.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.i64-rankn-scalar-client.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_SCALAR462_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_SCALAR462_CHILD"
PARENT_SCHEMA = "heptatorch.i64-rankn-scalar-client.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_SCALAR462_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_SCALAR462_TORCH_REFERENCE"


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("scalar462_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "scalar-reference-input.json",
           "exact independent reference checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound independent reference input")
    I = A.decode(raw)
    pp = PARENT_REFERENCE
    path = root / pp["path"]
    R = A.load_module(custody.read(path, pp, 1 << 20), path, "scalar462_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], pp)
           and A.same(I["scalar_cases"], NATIVE_CASES) and A.same(I["dependencies"], R.FIXED)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and A.same([I["original_case_count"], I["original_action_count"], I["selected_case_count"],
                       I["actual_reference_attempts"], I["complete_reference_children"],
                       I["child_deadline_seconds"]], [50, 183, 77, 462, 1, 600])
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"},
           "new independent scalar462 contract preserves all original custody requirements")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete independent reference entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    case_path = root / NATIVE_CASES["path"]
    selection = A.load_module(custody.read(case_path, NATIVE_CASES, 1 << 20), case_path,
                              "fixed_scalar462_actual_case_source")
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    for role in ("divrem_cases", "supervisor"):
        modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"],
                                      "scalar462_original_" + role)
    modules["scalar_cases"] = selection
    case_plan(A, R, modules, selection)
    return A, custody, I, root, R, modules, bodies, selection


def case_plan(A, R, modules, selection):
    A.need(A.same(selection.ORIGINAL_CASES, R.FIXED["divrem_cases"]),
           "scalar input generator binds the complete original fifty-row source")
    rows = selection.cases(modules["divrem_cases"])
    A.need(len(rows) == 77 and len({row["id"] for row in rows}) == 77
           and all(row["actions"] == [1, 2, 3]
                   and row["directions"] == ["tensor-scalar", "scalar-tensor"] for row in rows),
           "exact fixed77 input rows and462 arithmetic observations")
    return [dict(id="scalar-batch", family="scalar",
                 selections=[dict(case_id=row["id"], actions=[1, 2, 3],
                                  directions=list(selection.DIRECTIONS)) for row in rows])]


def check_scalar_result(A, R, D, row, result, action, direction):
    A.need(type(result) is dict and set(result) == {"action", "name", "direction", "status", "default"}
           and type(result["action"]) is int and result["action"] == action
           and result["name"] == D.ACTIONS[action] and result["direction"] == direction
           and result["status"] == "success", "complete actual scalar arithmetic success")
    R.check_metadata(A, result["default"])
    value = int.from_bytes(bytes.fromhex(row["scalar_hex"]), "little", signed=True)
    words = R.logical_values(A, row["tensor"], row["tensor"]["shape"])
    computed = [D.scalar_expected(action, value, word) if direction == "scalar-tensor"
                else D.scalar_expected(action, word, value) for word in words]
    expected_hex = b"".join(struct.pack("<q", word) for word in computed).hex()
    A.need(A.same(result["default"]["shape"], row["tensor"]["shape"])
           and result["default"]["logical_hex"] == expected_hex and result["default"]["offset"] == 0,
           "complete actual scalar result and independent exact signed integer cross-check")


def observe_scalar_case(A, R, D, torch, row, output, number):
    desc = row["tensor"]
    raw = bytes.fromhex(desc["physical_hex"])
    words = list(struct.unpack("<" + "q" * desc["storage_elements"], raw))
    base = torch.tensor(words, dtype=torch.int64, device="cpu", requires_grad=False)
    A.need(bytes(base.untyped_storage()) == raw, "complete actual scalar-reference backing Storage")
    tensor = torch.as_strided(base, tuple(desc["shape"]), tuple(desc["strides"]), desc["offset"])
    before_tensor = R.snapshot(A, torch, tensor)
    R.check_input(A, before_tensor, desc)
    value = int.from_bytes(bytes.fromhex(row["scalar_hex"]), "little", signed=True)
    A.need(type(value) is int and -(1 << 63) <= value < (1 << 63), "actual Python signed I64 scalar operand")
    result = dict(input=row, tensor=before_tensor, scalar_hex=row["scalar_hex"], results=[])
    for action in (1, 2, 3):
        name = D.ACTIONS[action]
        for direction in ("tensor-scalar", "scalar-tensor"):
            before = dict(schema="heptatorch.i64-scalar-reference.before-actual-call.v1",
                          case=row, action=action, name=name, direction=direction,
                          tensor=R.snapshot(A, torch, tensor), scalar_hex=row["scalar_hex"],
                          actual_process_pid=str(os.getpid()), actual_python=str(Path(sys.executable).resolve()))
            suffix = "%03d-action-%d-%s.json" % (number, action, direction)
            A.put(output / ("before-" + suffix), A.encode(before))
            error = None
            try:
                actual = (getattr(torch, name)(tensor, value) if direction == "tensor-scalar"
                          else {"add": operator.add, "sub": operator.sub, "mul": operator.mul}[name](value, tensor))
            except Exception as caught:
                error = caught
                item = dict(action=action, name=name, direction=direction, status="error",
                            error_type=type(caught).__name__, error_message=str(caught))
            else:
                item = dict(action=action, name=name, direction=direction, status="success",
                            default=R.snapshot(A, torch, actual))
                A.need(actual.untyped_storage()._cdata != tensor.untyped_storage()._cdata,
                       "actual Torch scalar result owns independent Storage")
            result["results"].append(item)
            A.put(output / ("observed-" + suffix), A.encode(item))
            A.need(A.same(R.snapshot(A, torch, tensor), before_tensor),
                   "all complete original tensor and Storage bytes unchanged after scalar arithmetic")
            A.need(error is None, "unexpected actual Torch scalar arithmetic error retained")
            check_scalar_result(A, R, D, row, item, action, direction)
    relation = dict(scalar_kind="python-int", scalar_hex=row["scalar_hex"],
                    scalar_signed_decimal=str(value), tensor_Storage=str(tensor.untyped_storage()._cdata))
    return result, relation


def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["divrem_cases"]
    cases = {row["id"]: row for row in selection.cases(module)}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual arithmetic child evidence")
    output.mkdir(mode=0o700)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED_ONCE", selection=selected,
                  source_selection=NATIVE_CASES, cases=[], case_relations=[],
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
            A.need(A.same(chosen["actions"], [1, 2, 3]), "only add/sub/mul may execute")
            A.need(chosen["directions"] == ["tensor-scalar", "scalar-tensor"],
                   "both explicit scalar operand orientations")
            case, relation = observe_scalar_case(A, R, module, torch, cases[chosen["case_id"]], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 77 and sum(len(row["results"]) for row in report["cases"]) == 462,
               "all462 actual scalar observations completed in the original private child")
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
            A, custody, R, modules["divrem_cases"], modules["scalar_cases"], selection, child_output, report)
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


def verify_observation_files(A, custody, R, D, C, selected, output, report):
    originals = C.cases(D)
    A.need(type(report["cases"]) is list and len(report["cases"]) == 77
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 77,
           "exact77 actual scalar reference rows and scalar provenance")
    facts = []
    for number, (chosen, observed, relation, original) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"], originals)):
        A.need(type(observed) is dict and set(observed) == {"input", "tensor", "scalar_hex", "results"}
               and A.same(observed["input"], original) and observed["scalar_hex"] == original["scalar_hex"]
               and chosen["case_id"] == original["id"] and chosen["actions"] == [1, 2, 3]
               and chosen["directions"] == list(C.DIRECTIONS)
               and type(observed["results"]) is list and len(observed["results"]) == 6,
               "complete selected scalar input and all six actual outcomes")
        R.check_input(A, observed["tensor"], original["tensor"])
        A.need(relation["scalar_kind"] == "python-int" and relation["scalar_hex"] == original["scalar_hex"]
               and relation["scalar_signed_decimal"] == str(C.scalar(original["scalar_hex"]))
               and type(relation["tensor_Storage"]) is str and int(relation["tensor_Storage"]) > 0,
               "actual Python scalar value and original Tensor Storage identity")
        for result, (action, direction) in zip(observed["results"],
                [(action, direction) for action in (1, 2, 3) for direction in C.DIRECTIONS]):
            check_scalar_result(A, R, D, original, result, action, direction)
            suffix = "%03d-action-%d-%s.json" % (number, action, direction)
            path = output / ("before-" + suffix)
            raw = custody.read(path, limit=1 << 20)
            before = A.decode(raw)
            A.need(set(before) == {"schema", "case", "action", "name", "direction", "tensor", "scalar_hex",
                                  "actual_process_pid", "actual_python"}
                   and before["schema"] == "heptatorch.i64-scalar-reference.before-actual-call.v1"
                   and A.same(before["case"], original) and type(before["action"]) is int
                   and before["action"] == action and before["name"] == D.ACTIONS[action]
                   and before["direction"] == direction and before["scalar_hex"] == original["scalar_hex"]
                   and A.same(before["tensor"], observed["tensor"])
                   and type(before["actual_process_pid"]) is str
                   and str(int(before["actual_process_pid"])) == before["actual_process_pid"]
                   and int(before["actual_process_pid"]) > 0
                   and before["actual_python"] == report["torch_identity"]["python"],
                   "complete original before-call scalar/operand/process evidence")
            facts.append(dict(path=str(path), **A.identity(raw)))
            path = output / ("observed-" + suffix)
            raw = custody.read(path, limit=1 << 20)
            A.need(A.same(A.decode(raw), result), "complete separately retained actual scalar result")
            facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 924, "all462 complete before-call and462 actual result files")
    return dict(actual_before_and_after_files=facts, observations=462, cases=77,
                all_complete_original_results_rebuilt=True)


def family_report(A, R, I, D, C, observations, input_identity):
    A.need(len(observations) == 1, "one independent actual scalar reference child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "scalar-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "one normal complete private-custody scalar child")
    originals = C.cases(D)
    report = observation["child_report"]
    ordered = report["cases"]
    A.need(len(ordered) == 77 and len(ordered) == len(originals), "all77 fixed actual scalar reference rows")
    for original, row in zip(originals, ordered):
        A.need(set(row) == {"input", "tensor", "scalar_hex", "results"}
               and A.same(row["input"], original) and row["scalar_hex"] == original["scalar_hex"]
               and len(row["results"]) == 6, "entire unmodified source and explicit signed scalar")
        R.check_input(A, row["tensor"], original["tensor"])
        for result, (action, direction) in zip(row["results"],
                [(action, direction) for action in (1, 2, 3) for direction in C.DIRECTIONS]):
            check_scalar_result(A, R, D, original, result, action, direction)
    provenance = [dict(selection=observation["selection"], child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.i64-rankn-scalar.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_I64_SCALAR462_REFERENCE",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                original_cases_source=R.FIXED["divrem_cases"], scalar_cases_source=NATIVE_CASES,
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                original_cases=50, original_actions=183, selected_layouts=11, scalar_values=7,
                selected_cases=77, observed_actions=462, selected_actions=[1, 2, 3],
                directions=list(C.DIRECTIONS), Torch_executed=True, native_HIA_executed=False,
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
        input_identity = dict(path=PREFIX + "scalar-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules["divrem_cases"], modules["scalar_cases"], report["observations"], input_identity)
        report["family"] = A.put(output / "scalar-reference.json", A.encode(family))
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
           "complete independent scalar462 reference success and proven actual private child")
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
    saved = A.decode(custody.read(area / "observation.json", limit=32 << 20))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual arithmetic child")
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
           and A.same(child_report["source_selection"], NATIVE_CASES)
           and child_report["primary_failure"] is None and child_report["retention_failures"] == []
           and child_report["actual_Torch_executed"] is True and child_report["native_HIA_executed"] is False
           and child_report["complete_original_private_finish"] is True
           and A.same(child_report["complete_preparation"], R.preparation_binding(prep))
           and child_report["torch_identity"]["version"] == ORACLE_VERSION
           and child_report["torch_identity"]["git_version"] == ORACLE_COMMIT,
           "entire successful actual private child and exact frozen Torch identity")
    original_observations = verify_observation_files(
        A, custody, R, modules["divrem_cases"], modules["scalar_cases"], chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all924 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "scalar-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules["divrem_cases"], modules["scalar_cases"], report["observations"], input_identity)
    path, pin = output / "scalar-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, 32 << 20)
    A.need(raw == A.encode(wanted), "entire arithmetic family rebuilt from the independent scalar462 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-rankn-scalar-client.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_SCALAR462_TORCH_REFERENCE_ONLY",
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
        print(json.dumps(dict(schema="heptatorch.i64-scalar462.reference-source.v1",
                              status="PASS_COMPLETE_SCALAR462_REFERENCE_SOURCE_ONLY",
                              complete_original_case_count=50, complete_original_action_count=183, selected_cases=77, actual_planned_actions=462,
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
