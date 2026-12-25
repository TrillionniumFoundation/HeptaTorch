"""Actual fixed28 F64 leaf-version regression on a separately identified profile.

The original775ed profile, fixed Torch reference and original value/Owner gates
remain frozen. A normal native failure is retained before attempting the second
independently built image; successful qualification requires both complete runs.
"""
import argparse
import base64
import contextlib
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

PREFIX = "continuation/integrated_root_seed_profile_v1/actual-f64-v1/"
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
JOB = "f64-leaf-version"
CURRENT = ".f64-leaf-version-current"
RETAINED = ".f64-leaf-version-retained"
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS", "RUNNER_TEMP")
PHASES = ("client-source", "reference-source", "runtime-controls", "build", "read", "reference-prepare", "actual-reference", "native-a", "native-b")
CAPS = (600, 600, 600, 4200, 600, 2040, 2040, 600, 600)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load_program(raw, path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def setup(repository, input_path, input_sha256, scope):
    import hashlib
    repository = Path(repository).resolve(strict=True)
    input_path = Path(input_path).resolve(strict=True)
    scope = Path(scope).resolve(strict=True)
    need(input_path == repository / PREFIX / "workflow-input.json", "exact optional workflow input")
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "whole optional workflow input SHA256")
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.integrated-f64-native-workflow.input.v1"
         and W["profile"] == PROFILE and W["job"] == JOB, "explicit workflow contract")
    pin = W["programs"]["build"]
    program_path = repository / pin["path"]
    source = program_path.read_bytes()
    actual = dict(bytes=len(source), sha256=hashlib.sha256(source).hexdigest(),
                  blob_sha=hashlib.sha1(b"blob " + str(len(source)).encode() + b"\0" + source).hexdigest())
    need(actual == {key: pin[key] for key in actual}, "complete bootstrap builder identity")
    A = load_program(source, program_path, "operator_profile_workflow_api")
    custody = A.Custody()
    custody.read(input_path, A.identity(raw), 1 << 20)
    rows = W["files"]
    need([p["path"] for p in rows] == sorted({p["path"] for p in rows})
         and len(rows) == W["file_count"]
         and sum(p["bytes"] for p in rows) == W["full_file_bytes"]
         and sum(p["path"].endswith(".py") for p in rows) == W["python_count"],
         "complete fixed workflow census")
    bodies = {pin["path"]: A.read_fixed(repository, custody, pin) for pin in rows}
    for pin in list(W["programs"].values()) + list(W["inputs"].values()):
        need(pin["path"] in bodies and A.identity(bodies[pin["path"]]) == {
            key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "every execution role is in the complete fixed closure")
    context = {key: os.environ[key] for key in FIELDS}
    need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == JOB
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["RUNNER_OS"] == "Linux"
         and Path.cwd() == repository
         and repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT
         and scope == Path(context["RUNNER_TEMP"]) /
             ("heptatorch-f64-leaf-version-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
         "real optional-profile job, checkout root and run-attempt output")
    need(A.decode(custody.read(scope / "current-job.json", limit=1 << 20)) == context,
         "same actual current job context from preflight")
    need(custody.read(repository / ".git/HEAD", limit=1 << 20)
         == (context["GITHUB_SHA"] + "\n").encode(), "actual detached current workflow commit")
    need(W["phase_seconds"] == dict(zip(PHASES, CAPS))
         and W["workflow_seconds"] == 13080 and W["workflow_step_minutes"] == 220
         and W["job_minutes"] == 270
         and W["original_population"] == dict(cases=28, backward_attempts_each=46,
             original_None_refusals_each=2, cold_images=2)
         and W["historical_numeric_qualification_transferred"] is False,
         "complete explicit phase envelope, fixed workload and no qualification transfer")
    self_pin = W["programs"]["workflow"]
    need(Path(__file__).resolve(strict=True) == repository / self_pin["path"],
         "actual fixed workflow controller")
    sp = W["programs"]["supervisor"]
    S = load_program(bodies[sp["path"]], repository / sp["path"], "operator_profile_workflow_supervisor")
    custody.stable()
    return repository, scope, W, A, S, custody, bodies, context


def native_arguments(A, scope, previous, label):
    image = previous["read"]["profile"]["full_report"]["value"]["observed_images"]["cold-" + label]
    client = previous["client-source"]["readback"]["report"]
    profile = previous["read"]["profile"]["full_report"]
    admission = dict(original_client_source=dict(path=client["path"],
        pin={key: client[key] for key in ("blob_sha", "bytes", "sha256")}),
        profile_root=str(scope / "profile"), profile_report=dict(path=profile["path"],
        pin={key: profile[key] for key in ("blob_sha", "bytes", "sha256")}))
    return image, admission, previous["actual-reference"]["family_pin"]


def phase_command(repository, scope, W, label, interpreter, previous, A, workflow_input_sha256):
    def entry(role):
        return [interpreter, "-I", "-S", "-B", str(repository / W["programs"][role]["path"])]
    def fixed(role, mode=None):
        pin = W["inputs"][role]
        return ([] if mode is None else [mode]) + [
            "--repository", str(repository), "--input", str(repository / pin["path"]),
            "--input-sha256", pin["sha256"]]
    if label == "client-source":
        return entry("client_source") + fixed("client") + ["--output", str(scope / "client-source")]
    if label == "reference-source":
        return entry("reference") + fixed("reference", "source") + [
            "--output", str(scope / "reference-source")]
    if label == "runtime-controls":
        return entry("runtime_controls") + ["run", "--repository", str(repository),
            "--input", str(repository / PREFIX / "workflow-input.json"),
            "--input-sha256", workflow_input_sha256, "--output", str(scope / "runtime-controls")]
    if label in ("build", "read"):
        result = entry("build") + ["--mode", label, "--profile", PROFILE] + fixed("build") + [
            "--output", str(scope / "profile")]
        if label == "build":
            result += ["--retained-root", str(repository.parent / RETAINED)]
        return result
    if label == "reference-prepare":
        return ["/bin/bash", str(repository / W["programs"]["prepare_reference"]["path"]),
                str(repository), str(scope / "private-reference")]
    if label == "actual-reference":
        return entry("reference") + fixed("reference", "run") + [
            "--reference-root", str(scope / "private-reference"), "--output", str(scope / "reference")]
    need(label in ("native-a", "native-b"), "one of the original two complete native image runs")
    image, admission, family_pin = native_arguments(A, scope, previous, label[-1])
    return entry("native") + fixed("native", "run") + [
        "--binary", image["path"], "--binary-pin", json.dumps(
            {key: image[key] for key in ("blob_sha", "bytes", "sha256")}, sort_keys=True),
        "--reference", str(scope / "reference/reference.json"),
        "--reference-pin", json.dumps(family_pin, sort_keys=True),
        "--client-admission", json.dumps(admission, sort_keys=True),
        "--output", str(scope / label)]


def run_phase(A, custody, S, outer, argv, directory, seconds, repository, label):
    need(not directory.exists() and directory.parent.is_dir(), "fresh original supervised phase")
    native = label in ("native-a", "native-b")
    selected = S
    if label == "reference-prepare":
        need(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
             "one original complete fixed-wheel preparation")
        selected = outer
        directory.mkdir(mode=0o700)
        returned = outer.execute(argv, directory, seconds, cwd=str(repository),
                                 mirror_stderr=False, mirror_stdout=False)
    elif label == "actual-reference":
        need(seconds == 2040, "original reference-parent deadline")
        selected = outer
        returned = outer.supervise_parent(argv, directory, seconds, cwd=str(repository))
    else:
        directory.mkdir(mode=0o700)
        with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = S.execute(argv, directory, seconds, cwd=repository, mirror_stderr=False)
    frozen = A.decode(A.encode(returned))
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    need(A.same(value, frozen), "entire original supervisor receipt saved unchanged")
    need("timed_out" not in value and "execution_error" not in value,
         "successful original stop receipt omits timeout and execution error keys")
    complete = A.stopped(A.api(), custody, selected, directory, argv, seconds, frozen,
                         {0, 1} if native else {0}, False if native else True)
    if selected is S:
        need(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
             == custody.read(directory / "runner.stdout", limit=64 << 20),
             "whole original BASE3 stdout mirror")
    if value["exit_code"] == 0:
        need(value["stderr_bytes"] == 0, "original successful process has empty stderr")
    return complete


def complete_json(A, custody, path):
    raw = custody.read(path, limit=64 << 20)
    return dict(path=str(path), **A.identity(raw), value=A.decode(raw))


def load_workflow_modules(repository, W, bodies):
    result = {}
    for role in ("native_utility", "client_source", "reference", "reference_parent",
                 "runtime_controls", "private_cache_source", "native", "outer_supervisor"):
        pin = W["programs"][role]
        result[role] = load_program(bodies[pin["path"]], repository / pin["path"],
                                    "f64_leaf_workflow_" + role)
    return result


def read_reference(repository, scope, W, modules):
    pin = W["inputs"]["reference"]
    return modules["reference"].read_complete_reference(
        repository, repository / pin["path"], pin["sha256"], scope / "private-reference", scope / "reference")


def check_phase(A, custody, repository, scope, W, modules, label, stdout, previous):
    U = modules["native_utility"]
    if label == "client-source":
        pin = W["inputs"]["client"]
        raw = custody.read(repository / pin["path"], pin, 1 << 20)
        C = modules["client_source"]
        result = C.read_source_report(U, U.Custody(), repository, A.decode(raw),
            dict(path=str(repository / pin["path"]), **A.identity(raw)), scope / "client-source")
        expected = dict(schema=C.REPORT_SCHEMA, status=C.STATUS, report=result["report"],
            original_observations=108, current_observations=108, preserved_observations=96,
            changed_observations=12, rejected_mutants=5, complete_client_files=14,
            complete_output_files=15, actual_CPython=True, actual_HIA=False,
            actual_Torch=False, native_numeric_qualification=False, full_PyTorch_qualification=False)
        need(A.same(stdout, expected), "whole original108 SOURCE stdout and independent full client reread")
        return dict(readback=result)
    if label == "reference-source":
        result = complete_json(A, custody, scope / "reference-source/report.json")
        value = result["value"]
        need(value["status"] == "PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY"
             and value["case_count"] == 28 and value["backward_attempts"] == 46
             and value["successes"] == 34 and value["released_graph_errors"] == 8
             and value["saved_version_errors"] == 4 and value["actual_Torch_executed"] is False
             and value["terminal_contract"]["status"] == "PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY"
             and value["terminal_contract"]["control_count"] == 16
             and value["terminal_contract"]["rejected_mutations"] == 14
             and A.same(stdout, dict(status=value["status"], case_count=28, backward_attempts=46,
                 report={key: result[key] for key in ("path", "blob_sha", "bytes", "sha256")})),
             "entire original28/46 plan and original16 terminal SOURCE controls")
        return dict(readback=result)
    if label == "runtime-controls":
        selected = dict(cache=modules["private_cache_source"], native=modules["native"])
        result = modules["runtime_controls"].read_source(
            U, U.Custody(), repository, selected, scope / "runtime-controls")
        need(A.same(stdout, dict(status=result["value"]["status"], report=result["report"],
                                original_control_count=34)),
             "complete original cache24 and diagnostic10 SOURCE run/read")
        return dict(readback=result)
    if label in ("build", "read"):
        pin = W["inputs"]["build"]
        profile = A.read_profile(repository, repository / pin["path"], pin["sha256"],
                                 scope / "profile", profile=PROFILE)
        expected = dict(profile=PROFILE, status=profile["status"], binary=profile["binary"],
            client_root=profile["client_root"],
            report={key: profile["full_report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
            qualification=A.QUALIFICATION)
        need(A.same(stdout, expected), "complete repaired profile build/read stdout")
        if label == "read":
            need(A.same(profile, previous["build"]["profile"]), "independent full repaired profile reread")
        return dict(profile=profile)
    if label == "reference-prepare":
        R = modules["reference_parent"]
        prepared = R.preparation(U, U.Custody(), repository, scope / "private-reference")
        return dict(complete_original_preparation=R.preparation_binding(prepared))
    if label == "actual-reference":
        result = read_reference(repository, scope, W, modules)
        need(result["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY"
             and result["actual_Torch_executed"] is True and result["actual_native_HIA"] is False
             and result["full_PyTorch_qualification"] is False
             and A.same(stdout, dict(status="PASS_COMPLETE_ACTUAL_BACKWARD_REFERENCE_ONLY",
                                     report=result["report"])),
             "entire unchanged original fixed-wheel28/46 reference and stopped child")
        return dict(readback=result, family_pin=A.identity(
            custody.read(scope / "reference/reference.json", limit=64 << 20)))
    need(label in ("native-a", "native-b"), "one finite complete native gate")
    image, admission, family_pin = native_arguments(A, scope, previous, label[-1])
    pin = W["inputs"]["native"]
    I = A.decode(custody.read(repository / pin["path"], pin, 1 << 20))
    result = modules["native"].read_native(U, U.Custody(), I, repository,
        Path(image["path"]), {key: image[key] for key in ("blob_sha", "bytes", "sha256")},
        scope / "reference/reference.json", family_pin, scope / label, admission)
    need(result["status"] == "PASS_COMPLETE_STOPPED_PUBLIC_BACKWARD28_46"
         and result["actual_native_HIA"] is True and result["native_numeric_qualification"] is True
         and result["full_PyTorch_qualification"] is False
         and A.same(stdout, dict(status=result["status"], report=result["report"])),
         "all original public values, lifecycle errors, Owner and whole stopped replay gates")
    return dict(readback=result)


def read_failed_native_files(A, custody, scope, label, modules, successful_child=False):
    area = scope / label
    observed = dict(status="FAILURE_RETAINED_NO_QUALIFICATION", original_report=None,
        complete_output_files={}, actual_native_HIA=None, native_numeric_qualification=False,
        child_exit_was_zero=successful_child)
    if area.is_dir():
        U = modules["native_utility"]
        observed["complete_output_files"] = modules["native"].output_files(U, U.Custody(), area)
        path = area / "report.json"
        if path.is_file():
            original = complete_json(A, custody, path)
            value = original["value"]
            expected_status = modules["native"].PASS if successful_child else "FAIL_ACTUAL_PUBLIC_BACKWARD"
            need(value["status"] == expected_status
                 and value["native_numeric_qualification"] is successful_child
                 and type(value["actual_native_HIA"]) is bool,
                 "original child status and its qualification claim retained without promotion")
            observed["original_report"] = original
            observed["actual_native_HIA"] = value["actual_native_HIA"]
    return observed


def repeat_after_native(A, custody, repository, scope, W, modules, previous, label):
    pin = W["inputs"]["build"]
    profile = A.read_profile(repository, repository / pin["path"], pin["sha256"],
                             scope / "profile", profile=PROFILE)
    need(A.same(profile, previous["read"]["profile"]),
         "entire repaired source/client/two-cold profile unchanged after each native child")
    reference = read_reference(repository, scope, W, modules)
    need(A.same(reference, previous["actual-reference"]["readback"]),
         "entire same-job original private reference unchanged after each native child")
    rows = {}
    for role, value in (("profile", profile), ("reference", reference)):
        path = scope / "readbacks" / (label + "-post-" + role + ".json")
        A.put_report(path, value)
        rows[role] = dict(path=str(path), **A.identity(custody.read(path, limit=64 << 20)))
    return rows


def failure_originals(A, custody, scope, label):
    found, errors = {}, []
    paths = [scope / "profile/PROFILE.json", scope / "profile/CLI-FAILURE.json",
             scope / "reference/report.json", scope / "reference/FAILURE.json",
             scope / "client-source/FAILURE.json", scope / "reference-source/report.json"]
    for name in ("native-a", "native-b"):
        paths += [scope / name / suffix for suffix in
                  ("report.json", "FAILURE.json", "after/FAILURE.json",
                   "after/comparison-at-failure.json", "after/comparison-27.json",
                   "before/report.json", "after/report.json")]
    if label is not None:
        paths += [scope / "stages" / label / name for name in
                  ("runner.json", "runner.stderr", "runner.stdout", "supervisor-mirror.stdout")]
    for path in paths:
        if not path.exists():
            continue
        try:
            raw = custody.read(path, limit=64 << 20)
            row = dict(path=str(path), **A.identity(raw))
            if path.name.endswith(".json"):
                value = A.decode(raw)
                row["original_fields"] = {key: value[key] for key in
                    ("status", "error", "retention_error", "primary_failure", "exit_code", "execution_error",
                     "timed_out", "started", "stdout_EOF", "stderr_EOF", "cleanup_errors",
                     "actual_native_HIA", "actual_Torch_executed", "native_numeric_qualification")
                    if key in value}
            elif path.name == "runner.stderr":
                row["complete_original_text"] = raw.decode("utf-8", errors="replace")
            found[str(path.relative_to(scope))] = row
        except BaseException as error:
            errors.append(dict(path=str(path), type=type(error).__name__, message=str(error)))
    return dict(originals=found, retention_errors=errors,
                original_files_retained_without_reconstructing_missing_evidence=True)


def run_workflow(repository, scope, W, A, S, custody, bodies, context):
    preflight = complete_json(A, custody, scope / "preflight-report.json")
    need(preflight["value"]["status"] == "PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"
         and preflight["value"]["files"] == W["file_count"]
         and preflight["value"]["compiled_python"] == W["python_count"]
         and preflight["value"]["full_file_bytes"] == W["full_file_bytes"],
         "actual complete Python preflight passed before project entry")
    input_path = repository / PREFIX / "workflow-input.json"
    report = dict(schema="heptatorch.f64-private-leaf.actual-workflow.v1",
        status="RUNNING", profile=PROFILE, current_job=context,
        input=dict(path=str(input_path), **A.identity(custody.read(input_path))),
        preflight={key: preflight[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        phases=[], actual_HIA_compilation=False, actual_Torch=False,
        native_image_observations={"native-a": None, "native-b": None},
        native_image_qualified={"native-a": False, "native-b": False},
        native_failures=[], retention_failures=[], native_numeric_qualification=False,
        full_PyTorch_qualification=False, historical_qualification_transferred=False,
        default_main800_changed=False, original775_profile_changed=False)
    previous, active = {}, None
    try:
        modules = load_workflow_modules(repository, W, bodies)
        outer = modules["outer_supervisor"]
        need(W["phase_seconds"] == dict(zip(PHASES, CAPS)), "fixed independent stage budgets")
        (scope / "stages").mkdir(mode=0o700)
        (scope / "readbacks").mkdir(mode=0o700)
        interpreter = str(Path(sys.executable).resolve(strict=True))
        report["interpreter"] = dict(path=interpreter,
            **A.identity(custody.read(Path(interpreter), limit=32 << 20)))
        for label, seconds in zip(PHASES, CAPS):
            active = label
            native = label in ("native-a", "native-b")
            if label == "build":
                report["actual_HIA_compilation"] = None
            if label == "actual-reference":
                report["actual_Torch"] = None
            argv = phase_command(repository, scope, W, label, interpreter, previous, A,
                                 report["input"]["sha256"])
            row = dict(label=label, argv=argv, seconds=seconds, status="RUNNING")
            report["phases"].append(row)
            directory = scope / "stages" / label
            row["terminal"] = run_phase(A, custody, S, outer, argv, directory, seconds, repository, label)
            exit_code = row["terminal"]["value"]["exit_code"]
            if native and exit_code != 0:
                row["status"] = "FAIL"
                row["error"] = dict(type="OriginalNativeChildFailure",
                    message="The original native child exited with status 1; all original failure files are retained.")
                evidence = read_failed_native_files(A, custody, scope, label, modules)
                original = evidence["original_report"]
                if original is not None and original["value"]["primary_failure"] is not None:
                    row["error"] = copy.deepcopy(original["value"]["primary_failure"])
            else:
                stdout_raw = custody.read(directory / "runner.stdout", limit=64 << 20)
                stdout = None if label == "reference-prepare" else A.decode(stdout_raw)
                row["stdout"] = stdout
                try:
                    evidence = check_phase(A, custody, repository, scope, W, modules, label, stdout, previous)
                    row["status"] = "PASS"
                except BaseException as error:
                    if not native:
                        raise
                    row["status"] = "FAIL"
                    row["error"] = dict(type=type(error).__name__, message=str(error),
                                       traceback=traceback.format_exc())
                    evidence = read_failed_native_files(A, custody, scope, label, modules, successful_child=True)
            evidence_path = scope / "readbacks" / (label + ".json")
            A.put_report(evidence_path, evidence)
            row["evidence"] = dict(path=str(evidence_path),
                **A.identity(custody.read(evidence_path, limit=64 << 20)))
            if row["status"] == "PASS":
                previous[label] = evidence
                if label == "build":
                    report["actual_HIA_compilation"] = True
                if label == "actual-reference":
                    report["actual_Torch"] = True
                if native:
                    report["native_image_observations"][label] = True
                    report["native_image_qualified"][label] = True
            elif native:
                report["native_image_observations"][label] = evidence["actual_native_HIA"]
                report["native_failures"].append(dict(label=label, error=row["error"],
                                                       evidence=row["evidence"]))
            if native:
                row["post_child_complete_profile_and_reference"] = repeat_after_native(
                    A, custody, repository, scope, W, modules, previous, label)
        need([row["label"] for row in report["phases"]] == list(PHASES),
             "all original source/build/reference and both native image stages attempted")
        complete_rechecks = []
        for row in report["phases"]:
            label = row["label"]
            selected = outer if label in ("reference-prepare", "actual-reference") else S
            terminal = A.stopped(A.api(), A.Custody(), selected, scope / "stages" / label,
                row["argv"], row["seconds"], row["terminal"]["value"],
                {0, 1} if label in ("native-a", "native-b") else {0},
                False if label in ("native-a", "native-b") else True)
            need(A.same(terminal, row["terminal"]), "complete final supervisor receipt and all original streams")
            if row["status"] == "PASS":
                evidence = check_phase(A, A.Custody(), repository, scope, W, modules,
                                      label, row.get("stdout"), previous)
            else:
                evidence = read_failed_native_files(A, A.Custody(), scope, label, modules,
                    successful_child=row["terminal"]["value"]["exit_code"] == 0)
            saved = custody.read(Path(row["evidence"]["path"]), row["evidence"], 64 << 20)
            need(saved == A.encode(evidence), "complete saved phase evidence equals full stopped reread")
            complete_rechecks.append(dict(label=label, terminal=terminal,
                                           complete_evidence=row["evidence"]))
        A.put_report(scope / "final-phase-readbacks.json", complete_rechecks)
        report["complete_final_phase_readbacks"] = dict(path=str(scope / "final-phase-readbacks.json"),
            **A.identity(custody.read(scope / "final-phase-readbacks.json", limit=64 << 20)))
        if report["native_failures"]:
            report.update(status="FAIL_ACTUAL_F64_PRIVATE_LEAF_PRESERVED",
                failed_phase=report["native_failures"][0]["label"],
                error=copy.deepcopy(report["native_failures"][0]["error"]))
        else:
            left, right = [previous[label]["readback"]["phases"]["after"]["complete_cases"]
                           for label in ("native-a", "native-b")]
            need(len(left) == len(right) == 28
                 and A.same([row["case_result"] for row in left],
                            [row["case_result"] for row in right]),
                 "all28 complete case results identical across independent repaired cold images")
            need(all(row["status"] == "PASS" for row in report["phases"])
                 and all(report["native_image_qualified"].values()),
                 "both complete original numeric and Owner cleanup gates passed")
            custody.stable()
            report.update(status="PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD",
                native_numeric_qualification=True, finite_case_count_each=28,
                backward_attempts_each=46, original_before_None_refusals_each=2)
    except BaseException as error:
        current_error = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if report["native_failures"]:
            report["retention_failures"].append(dict(phase=active, error=current_error))
            first = report["native_failures"][0]
            report.update(failed_phase=first["label"], error=copy.deepcopy(first["error"]))
        else:
            report.update(failed_phase=active, error=current_error)
        report.update(status="FAIL_ACTUAL_F64_PRIVATE_LEAF_PRESERVED",
                      native_numeric_qualification=False)
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    if report["status"] != "PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD":
        originals = failure_originals(A, A.Custody(), scope, active)
        A.put_report(scope / "failure-originals.json", originals)
        report["failure_originals"] = dict(path=str(scope / "failure-originals.json"),
            **A.identity(A.Custody().read(scope / "failure-originals.json", limit=64 << 20)))
    A.put_report(scope / "workflow-report.json", report)
    summary = dict(status=report["status"], profile=PROFILE,
        phases=[dict(label=row["label"], status=row["status"]) for row in report["phases"]],
        error=report.get("error"), actual_HIA_compilation=report["actual_HIA_compilation"],
        actual_Torch=report["actual_Torch"],
        native_image_observations=report["native_image_observations"],
        native_image_qualified=report["native_image_qualified"],
        native_numeric_qualification=report["native_numeric_qualification"],
        full_PyTorch_qualification=False, historical_qualification_transferred=False)
    A.put_report(scope / "workflow-summary.json", summary)
    return summary


def emit_priority(E,directory,roles,output,priorities):
    need(type(priorities) is list and len(set(priorities)) == len(priorities)
         and set(priorities) <= {role for role,name in roles}, "fixed priority roles")
    entries=[]
    for role,name in roles:
        path=directory/name
        if not path.exists() and not path.is_symlink():
            line=E.packet("MISSING",dict(role=role,path=str(path),complete_file_retained=False))
            entries.append(dict(role=role,mode="missing",fact=None,index=line,complete=None,selected=line))
            continue
        raw,fact=E.read_complete(path)
        index=E.packet("INDEX_ONLY",dict(role=role,fact=fact,
            complete_local_file_retained=True,complete_file_read=True,partial_payload_emitted=False,
            reason="complete file retained; full console payload exceeds the available bounded budget",
            console_bytes_limit=E.LIMIT))
        complete=None
        if raw is not None:
            parts=[raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
            lines=[E.packet("COMPLETE",dict(role=role,identity=fact["identity"],parts=len(parts)))]
            for ordinal,part in enumerate(parts):
                lines.append(E.packet("PART",dict(role=role,index=ordinal,bytes=len(part),
                    sha256=hashlib.sha256(part).hexdigest(),base64=base64.b64encode(part).decode("ascii"))))
            complete=b"".join(lines)
        entries.append(dict(role=role,mode="index-only",fact=fact,index=index,
                            complete=complete,selected=index))
    used=sum(len(row["index"]) for row in entries)
    assert used<=E.LIMIT
    # Reserve every index first; explicit failure roles precede the original size ordering.
    priority_rank = {role: index for index, role in enumerate(priorities)}
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(priority_rank.get(row["role"], len(priorities)),
                                      len(row["complete"])-len(row["index"]),row["role"]))
    for row in candidates:
        extra=len(row["complete"])-len(row["index"])
        if used+extra<=E.LIMIT:
            used+=extra
            row["mode"]="complete"
            row["selected"]=row["complete"]
    actual=0
    for row in entries:
        actual+=len(row["selected"])
        assert actual<=E.LIMIT
        assert output.write(row["selected"])==len(row["selected"])
    output.flush()
    assert actual==used
    return dict(schema="heptatorch.public4019-reductions.bounded-full-file-console-index.v1",
        status="COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE",console_bytes_limit=E.LIMIT,
        actual_console_bytes=actual,partial_JSON_payload_emitted=False,
        entries=[dict(role=row["role"],mode=row["mode"],complete_file_fact=row["fact"])
                 for row in entries])



def emit_workflow(repository, scope, W, A, custody, bodies):
    pin = W["programs"]["emitter_original"]
    E = load_program(bodies[pin["path"]], repository / pin["path"],
                     "operator_profile_original_complete_emitter")
    rows = W["emission_roles"]
    need(type(rows) is list and len(rows) == W["emission_role_count"]
         and len({row["role"] for row in rows}) == len(rows), "exact complete emission role roster")
    roles = []
    for row in rows:
        path = Path(row["path"])
        need(not path.is_absolute() and ".." not in path.parts,
             "emission paths stay inside this actual workflow output")
        roles.append((row["role"], row["path"]))
    need(E.LIMIT == 2 << 20, "one shared original2MiB console budget")
    index = emit_priority(E, scope, roles, sys.stdout.buffer, W["priority_roles"])
    A.put_report(scope / "emission-index.json", index)
    return index


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "emit"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,
         "actual CPython3.12 -I -S -B workflow driver")
    repository, scope, W, A, S, custody, bodies, context = setup(
        args.repository, args.input, args.input_sha256, args.scope)
    if args.mode == "emit":
        emit_workflow(repository, scope, W, A, custody, bodies)
        return 0
    result = run_workflow(repository, scope, W, A, S, custody, bodies, context)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return 0 if result["status"] == "PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD" else 1


if __name__ == "__main__":
    raise SystemExit(main())
