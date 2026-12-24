#!/usr/bin/env python3
"""One original private preparation and one complete24 observation child; no numeric admission."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_semantics_diagnostic_v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")
SCHEMA = "heptatorch.bool-clone-semantics.workflow-input.v1"
REPORT_LIMIT_BYTES = 64 << 20

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def run_phase(A, custody, S, R, W, root, argv, directory, seconds,
              allowed=(0,), *, base_environment=False, empty_stderr=True, shell=False):
    require(not directory.exists() and directory.parent.is_dir(), "fresh complete phase directory")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 SOURCE/native worker600")
        pin = W["programs"]["supervisor"]
        original = module(custody.read(root / pin["path"], pin), root / pin["path"], "_expanded_original_BASE3")
        directory.mkdir(mode=0o700)
        with (directory / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)
        require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "original complete BASE3 stdout mirror")
    elif shell:
        require(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
                "one unchanged complete fixed-wheel preparation")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    else:
        require(seconds in (600, 2040), "bounded source, recovery, cold and reference phases")
        returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    return R.stopped(A, custody, S, directory, argv, seconds, returned, set(allowed), empty_stderr)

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

def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 fixed reference observation job")
    root, scope = Path(args.repository), Path(args.scope)
    for path in (root, scope):
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir()
                and not any(part.is_symlink() for part in (path, *path.parents)), "canonical actual roots")
    require(Path.cwd() == root, "exact current checkout cwd")
    context = {}
    for name in PUBLIC_FIELDS:
        value = os.environ.get(name)
        require(type(value) is str and value and "\0" not in value, "complete actual public job context")
        context[name] = value
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == "bool-clone-semantics-diagnostic"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized independent diagnostic job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".bool-clone-semantics-current"
            and scope.parent == temporary and scope.name
            == "heptatorch-bool-clone-semantics-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh complete diagnostic evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == SCHEMA, "independent diagnostic workflow schema")
    pin = W["programs"]["utilities"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "whole fixed utility before import")
    A = module(body, root / pin["path"], "clone_semantics_original_utilities")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(path, limit=1 << 20)), W), "strict complete workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 64 << 20
                and pin["path"] not in files, "unique typed full dependency pin")
        source = custody.read(A.relative(root, pin["path"]), pin, 64 << 20)
        files[pin["path"]] = source
        if pin["path"].endswith(".py"):
            compile(source, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(len(files) == W["file_count"] and len(compiled) == W["python_count"]
            and sum(len(body) for body in files.values()) == W["full_file_bytes"],
            "entire fixed dependency population")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"]
            and custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "whole controller and exact current detached checkout head")
    require(W["deadlines_seconds"] == dict(source=600, reference_preparation=2040,
                reference_parent=2040, original_private_child=600)
            and W["budgets"] == dict(whole_file_bytes=64 << 20, console_bytes=2 << 20)
            and W["observation_contract"] == dict(cases=24, boolean_cases=19, other_dtype_cases=5,
                actual_calls=24, private_children=1, actual_HIA=False,
                actual_reference_qualification=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False),
            "unchanged original complete24 and applicable original budgets; observation-only qualification")
    loaded = {}
    for role in ("outer", "phase_reader", "reference", "reference_dependencies", "cache_source"):
        pin = W["programs"][role]
        loaded[role] = module(files[pin["path"]], root / pin["path"], "clone_semantics_" + role)
    S = loaded["outer"]
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the original ten public fields and BASE3 parent environment")
    F = loaded["reference"]
    require(A.same(W["reference"]["program"], W["programs"]["reference"])
            and A.same(W["reference"]["input"], W["reference_derivation"]["input_after"])
            and A.same(W["reference"]["selection"], F.SELECTION)
            and A.same(W["reference"]["cases"], F.CASES),
            "one exact complete diagnostic program/input/selection/cases binding")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return A, custody, loaded, root, scope, W, context, executable, compiled


def verify_derivation(A, custody, root, W):
    pins = W["reference_derivation"]
    proof = A.decode(custody.read(root / pins["proof"]["path"], pins["proof"], 1 << 20))
    before = custody.read(root / pins["program_before"]["path"], pins["program_before"], 1 << 20)
    after = custody.read(root / W["reference"]["program"]["path"], W["reference"]["program"], 1 << 20)
    require(A.same(proof["before"], pins["program_before"])
            and A.same(proof["after"], W["reference"]["program"])
            and A.same(proof["input"]["before"], pins["input_before"])
            and A.same(proof["input"]["after"], pins["input_after"])
            and len(proof["edits"]) == 28, "complete original/current diagnostic derivation identities")
    current = before
    for edit in proof["edits"]:
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        require(edit["count"] == 1 and current.count(old) == 1, "unique ordered complete forward literal")
        current = current.replace(old, new, 1)
    require(current == after, "entire diagnostic program derived from complete original")
    for edit in reversed(proof["edits"]):
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        require(current.count(new) == 1, "unique ordered complete inverse literal")
        current = current.replace(new, old, 1)
    require(current == before, "entire inverse restores original qualified reference exactly")
    def function(body, name):
        start = body.index(("def " + name + "(").encode())
        end = body.find(b"\ndef ", start + 4)
        return body[start:end if end >= 0 else len(body)]
    require(function(before, "check_case") == function(after, "check_case")
            and function(before, "case_plan") == function(after, "case_plan"),
            "complete original assertion and complete24 case selection unchanged")
    old_input = A.decode(custody.read(root / pins["input_before"]["path"], pins["input_before"], 1 << 20))
    new_input = A.decode(custody.read(root / pins["input_after"]["path"], pins["input_after"], 1 << 20))
    wanted = A.decode(A.encode(old_input))
    wanted["schema"] = "heptatorch.bool-clone-semantics.diagnostic-input.v1"
    wanted["programs"]["reference"] = W["reference"]["program"]
    require(A.same(new_input, wanted) and A.same(proof["input"]["before_value"], old_input)
            and A.same(proof["input"]["after_value"], new_input),
            "only diagnostic schema/program changes in complete original input")
    require(b'output / "clone-reference.json"' not in after and b"def family_report(" not in after,
            "diagnostic cannot publish the original numeric family")
    return dict(proof=pins["proof"], program_before=pins["program_before"],
                program_after=W["reference"]["program"], input_before=pins["input_before"],
                input_after=pins["input_after"], complete_literal_count=28,
                full_forward_and_reverse=True, original_assertion_full_body_unchanged=True,
                original24_case_plan_full_body_unchanged=True, actual_HIA=False,
                actual_Torch=False, native_numeric_qualification=False)


def read_source(A, custody, loaded, root, scope, W):
    F, D, K = (loaded[name] for name in ("reference", "reference_dependencies", "cache_source"))
    config = W["reference"]
    RA, rc, RI, rr, parent, modules, bodies, selection = F.bootstrap(
        root, root / config["input"]["path"], config["input"]["sha256"])
    expected = dict(schema="heptatorch.bool-clone-semantics.diagnostic-source.v1",
        status="PASS_COMPLETE_CLONE24_DIAGNOSTIC_SOURCE_ONLY",
        declared_case_count=24, actual_reference_attempts=24,
        actual_plan=F.case_plan(RA, parent, modules, selection), fixed_dependencies=RI["dependencies"],
        complete_diagnostic_controls=F.diagnostic_source_controls(RA, modules["clone_cases"]),
        actual_CPython_source_execution=True, actual_Torch=False, actual_HIA=False, qualification=False)
    actual = A.decode(custody.read(scope / "source-process/runner.stdout", limit=64 << 20))
    require(A.same(actual, expected), "all complete actual diagnostic SOURCE stdout and original24 plan")
    controls = actual["complete_diagnostic_controls"]
    require([controls["total"], controls["positive"], controls["negative"]] == [14, 4, 10]
            and controls["actual_Torch"] is controls["actual_HIA"] is False
            and controls["numeric_qualification"] is False,
            "exact14 diagnostic format controls without actual numeric qualification")
    rc.stable()
    base_pin = W["dependency_contract"]
    base = A.decode(custody.read(root / base_pin["path"], base_pin, 1 << 20))
    dependency = D.source_controls(A, custody, root, base)
    require(dependency["status"] == "PASS_COMPLETE_REFERENCE_DEPENDENCY_SOURCE_ONLY"
            and dependency["control_total"] == 2 and dependency["positive"] == 1
            and dependency["negative"] == 1 and dependency["actual_Torch"] is False,
            "unchanged complete dynamic-import SOURCE closure")
    cache = A.decode(A.encode(K.read_source(A, custody, root, scope / "private-cache-source")))
    require(cache["value"]["schema"] == "heptatorch.private-reference.explicit-cache-source.v1"
            and cache["value"]["status"] == "PASS_ACTUAL_PRIVATE_CACHE_DECLARATION_SOURCE_ONLY"
            and [cache["value"][key] for key in ("control_count", "positive_count", "rejection_count")] == [24, 4, 20]
            and cache["actual_Torch"] is cache["actual_HIA"] is cache["native_qualification"] is False,
            "same-job complete original24 shared cache SOURCE; all identity predicates remain strict")
    derivation = verify_derivation(A, custody, root, W)
    return dict(schema="heptatorch.bool-clone-semantics.complete-source-readback.v1",
                status="PASS_COMPLETE_OBSERVATION_DIAGNOSTIC_SOURCE_ONLY",
                diagnostic=actual, original_dependency_closure=dependency, shared_private_cache=cache,
                complete_derivation=derivation, actual_CPython=True,
                actual_Torch=False, actual_HIA=False, numeric_qualification=False,
                full_PyTorch_qualification=False)


def read_diagnostic(A, custody, loaded, root, scope, W):
    F, config = loaded["reference"], W["reference"]
    result = F.read_complete_diagnostic(root, root / config["input"]["path"],
                                       config["input"]["sha256"], scope / "reference")
    frozen = A.decode(A.encode(result))
    require(frozen["schema"] == "heptatorch.bool-clone-semantics.complete-stopped-diagnostic.v1"
            and frozen["status"] == "RECORDED_COMPLETE_STOPPED_CLONE24_UNQUALIFIED"
            and frozen["actual_reference_qualification"] is frozen["native_numeric_qualification"]
                is frozen["full_PyTorch_qualification"] is frozen["actual_HIA"] is False,
            "entire stopped observation has no original numeric-reference admission")
    raw = custody.read(scope / "reference/reference-report.json", limit=64 << 20)
    expected = dict(status=F.PARENT_PASS,
                    report=dict(path=str(scope / "reference/reference-report.json"), **A.identity(raw)))
    require(A.same(A.decode(custody.read(scope / "reference-process/runner.stdout", limit=64 << 20)), expected),
            "complete actual parent stdout binds whole unqualified diagnostic report")
    observed = frozen["complete_observation_file"]["value"]
    require(observed["status"] == "OBSERVED_ALL24_ORIGINAL_ASSERTIONS_WITHOUT_NUMERIC_QUALIFICATION"
            and len(observed["cases"]) == len(observed["original_contract_checks"]) == 24
            and observed["actual_Torch_executed"] is True and observed["actual_native_HIA"] is False
            and observed["actual_reference_qualification"] is observed["native_numeric_qualification"]
                is observed["full_PyTorch_qualification"] is False
            and observed["original_contract_failed_case_ids"]
                == [row["case_id"] for row in observed["original_contract_checks"] if not row["original_contract_pass"]]
            and observed["original_contract_all_pass"] is (not observed["original_contract_failed_case_ids"]),
            "all original24 values and assertion outcomes preserved; no conditional numerical pass")
    return frozen


def retained_execution(A, custody, scope):
    path = scope / "reference/reference-report.json"
    if not path.is_file():
        return dict(report=None, actual_Torch=None, complete_child_execution_evidence=[],
                    reason="no complete actual parent report yet")
    raw = custody.read(path, limit=64 << 20)
    value = A.decode(raw)
    records = value["child_execution_evidence"]
    require(type(records) is list and len(records) <= 1, "at most the original single actual child")
    states = [row["actual_Torch_executed"] for row in records]
    require(all(state is None or type(state) is bool for state in states), "unchanged actual execution tri-state")
    state = True if any(item is True for item in states) else (
        None if not states or any(item is None for item in states) else False)
    return dict(report=dict(path=str(path), **A.identity(raw)), actual_Torch=state,
                complete_child_execution_evidence=records,
                parent_observation_completed=value["actual_Torch_observation"],
                actual_reference_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "scope", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, loaded, root, scope, W, context, exe, compiled = bootstrap(args)
    S, R, F, K = (loaded[name] for name in ("outer", "phase_reader", "reference", "cache_source"))
    report = dict(schema="heptatorch.bool-clone-semantics.workflow-report.v1", status="ENTERED",
        context=context, phases={}, complete_source=None, complete_stopped_diagnostic=None,
        source_complete=False, all24_observed=False, actual_Torch=None, actual_HIA=False,
        original_contract_all_pass=None, original_contract_failure_count=None,
        actual_reference_qualification=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, primary_failure=None, retention_failures=[],
        original_child_seconds=600, original_parent_seconds=2040, cold_images_built=0,
        declared_actual_clone_calls=24, declared_private_children=1,
        complete_compiled_inputs=compiled)
    exit_code = 1
    try:
        verify_derivation(A, custody, root, W)
        config = W["reference"]
        source_argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "source",
                       "--repository", str(root), "--input", str(root / config["input"]["path"]),
                       "--input-sha256", config["input"]["sha256"]]
        report["phases"]["source"] = run_phase(A, custody, S, R, W, root, source_argv,
                                               scope / "source-process", 600, base_environment=True)
        initial_cache = K.run_source(A, custody, root, scope / "private-cache-source")
        frozen_cache = A.decode(A.encode(initial_cache))
        require(A.same(frozen_cache, K.read_source(A, custody, root, scope / "private-cache-source")),
                "entire shared cache SOURCE stopped output identical immediately after run")
        complete_source = A.decode(A.encode(read_source(A, custody, loaded, root, scope, W)))
        require(A.same(complete_source["shared_private_cache"], frozen_cache),
                "same original shared cache SOURCE through complete source reader")
        report["complete_source"] = A.put(scope / "complete-source-readback.json", A.encode(complete_source))
        report["source_complete"] = True
        pin = W["programs"]["prepare_reference"]
        argv = ["/bin/bash", str(root / pin["path"]), str(root), str(scope / "reference-preparation")]
        report["phases"]["reference-preparation"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "reference-preparation-process",
            2040, shell=True, empty_stderr=False)
        argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"],
                "--reference-root", str(scope / "reference-preparation"), "--output", str(scope / "reference")]
        report["phases"]["reference"] = run_phase(A, custody, S, R, W, root, argv,
                                                    scope / "reference-process", 2040, (0, 1), empty_stderr=False)
        require(report["phases"]["reference"]["value"]["exit_code"] == 0,
                "all24 observations and original private finish must complete")
        observed = A.decode(A.encode(read_diagnostic(A, custody, loaded, root, scope, W)))
        report["complete_stopped_diagnostic"] = put_report(A, scope / "complete-diagnostic-readback.json", A.encode(observed))
        whole_observations = observed["complete_observation_file"]["value"]
        report["original_contract_all_pass"] = whole_observations["original_contract_all_pass"]
        report["original_contract_failure_count"] = len(whole_observations["original_contract_failed_case_ids"])
        report["all24_observed"] = True
        require(A.same(complete_source, read_source(A, custody, loaded, root, scope, W)),
                "entire same-job source evidence unchanged after actual Torch child")
        require(A.same(observed, read_diagnostic(A, custody, loaded, root, scope, W)),
                "entire stopped actual24 diagnostic re-read without re-execution")
        for name, phase in report["phases"].items():
            directory = scope / (name + "-process")
            reread = R.stopped(A, custody, S, directory, phase["value"]["argv"],
                phase["value"]["timeout_seconds"], phase["value"], {0},
                empty_stderr=name == "source")
            require(A.same(reread, phase), "all exact process identities, EOFs and complete streams unchanged")
        custody.stable()
        report["status"] = "RECORDED_COMPLETE_CLONE24_DIAGNOSTIC_WITHOUT_NUMERIC_QUALIFICATION"
        exit_code = 0
    except BaseException as error:
        report["status"] = "FAIL_CLONE24_DIAGNOSTIC_CUSTODY_RETAINED"
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                          traceback=traceback.format_exc())
    finally:
        try:
            evidence = retained_execution(A, custody, scope)
            report["actual_Torch"] = evidence["actual_Torch"]
            report["complete_execution_evidence"] = evidence
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                       traceback=traceback.format_exc()))
            report["status"] = "FAIL_CLONE24_DIAGNOSTIC_CUSTODY_RETAINED"
            exit_code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        keys = ("source_complete", "all24_observed", "actual_Torch", "actual_HIA",
                "original_contract_all_pass", "original_contract_failure_count",
                "actual_reference_qualification", "native_numeric_qualification",
                "full_PyTorch_qualification", "cold_images_built",
                "declared_actual_clone_calls", "declared_private_children")
        summary = dict(schema="heptatorch.bool-clone-semantics.workflow-summary.v1", status=report["status"],
                       report=pin, primary_failure=report["primary_failure"],
                       retention_failures=report["retention_failures"],
                       **{key: report[key] for key in keys})
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
