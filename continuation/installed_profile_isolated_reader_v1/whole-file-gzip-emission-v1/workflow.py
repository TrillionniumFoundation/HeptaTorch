"""Run the explicit profile build, installation and three ordinary public examples.

This optional workflow never changes the default runtime or grants full PyTorch
qualification. Every child uses the original process supervisor.
"""
import argparse
import base64
import contextlib
import copy
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

PREFIX = "continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/"
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
JOB = "installed-profile-isolated"
CURRENT = ".installed-profile-isolated-current"
RETAINED = ".installed-profile-isolated-retained"
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS")
PHASES = ("python-source", "build", "read", "install", "functional")
CAPS = (300, 4200, 600, 600, 600)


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
    need(W["schema"] == "heptatorch.installed-profile-isolated.workflow-input.v1"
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
         and scope == Path(context["GITHUB_WORKSPACE"]) /
             ("installed-profile-isolated-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
         "real optional-profile job, checkout root and run-attempt output")
    need(A.decode(custody.read(scope / "current-job.json", limit=1 << 20)) == context,
         "same actual current job context from preflight")
    self_pin = W["programs"]["workflow"]
    need(Path(__file__).resolve(strict=True) == repository / self_pin["path"],
         "actual fixed workflow controller")
    sp = W["programs"]["supervisor"]
    S = load_program(bodies[sp["path"]], repository / sp["path"], "operator_profile_workflow_supervisor")
    custody.stable()
    return repository, scope, W, A, S, custody, bodies, context


def phase_command(repository, scope, W, label, interpreter):
    def entry(role, site=False):
        flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]
        return [interpreter, *flags, str(repository / W["programs"][role]["path"])]
    if label == "python-source":
        return entry("python_source") + ["--repository", str(repository),
                                         "--output", str(scope / "python-source")]
    if label in ("build", "read"):
        pin = W["inputs"]["build"]
        result = entry("build") + [
            "--mode", label, "--profile", PROFILE, "--repository", str(repository),
            "--input", str(repository / pin["path"]), "--input-sha256", pin["sha256"],
            "--output", str(scope / "profile")]
        if label == "build":
            result += ["--retained-root", str(repository.parent / RETAINED)]
        return result
    if label == "install":
        return entry("installer") + ["--repository", str(repository),
            "--profile-root", str(scope / "profile"), "--output", str(scope / "installation"),
            "--profile", PROFILE]
    need(label == "functional", "fixed ordinary functional stage")
    return [interpreter, str(repository / W["programs"]["ordinary_entry"]["path"]),
            "--repository", str(repository), "--installation", str(scope / "installation"),
            "--output", str(scope / "functional"),
            "--entry-report", str(scope / "ordinary-entry-report.json")]


def run_phase(A, custody, S, argv, directory, seconds, repository):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = S.execute(argv, directory, seconds, cwd=repository, mirror_stderr=False)
    frozen = A.decode(A.encode(returned))
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    need(A.same(value, frozen), "entire original supervisor receipt saved unchanged")
    need("timed_out" not in value and "execution_error" not in value,
         "successful original receipt omits timeout and execution error keys")
    complete = A.stopped(A.api(), custody, S, directory, argv, seconds, frozen, {0}, False)
    need(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
         == custody.read(directory / "runner.stdout", limit=64 << 20),
         "whole original stdout mirror")
    return complete


def complete_json(A, custody, path):
    raw = custody.read(path, limit=64 << 20)
    return dict(path=str(path), **A.identity(raw), value=A.decode(raw))


def check_phase(A, custody, scope, label, stdout, previous):
    if label == "python-source":
        whole = complete_json(A, custody, scope / "python-source/report.json")
        value = whole["value"]
        need(A.same(stdout, value) and value["status"] ==
             "PASS_COMPLETE_PROFILE_PYTHON_LOADER_SOURCE_ONLY" and value["total"] == 21
             and len(value["controls"]) == 21 and value["actual_CPython"] is True
             and value["actual_HIA_execution"] is False
             and value["full_PyTorch_qualification"] is False,
             "all21 original Python loader SOURCE controls and complete stdout")
        return whole
    if label in ("build", "read"):
        need(stdout["profile"] == PROFILE and stdout["status"] ==
             "PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"
             and stdout["qualification"] == A.QUALIFICATION,
             "complete public build/read result and limited qualification")
        whole = complete_json(A, custody, scope / "profile/PROFILE.json")
        need(stdout["report"] == {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")},
             "entire current build report is the one read by the actual child")
        if label == "read":
            need(A.same(stdout, previous["build"]["stdout"]), "independent build/read summaries match")
        return {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}
    if label == "install":
        need(stdout["schema"] == "heptatorch.integrated-operator-profile.python-install-result.v1"
             and stdout["status"] == "PASS_COMPLETE_EXPLICIT_PROFILE_PYTHON_INSTALLATION"
             and stdout["profile"] == PROFILE and stdout["imported_exact_client14"] is True
             and stdout["native_process_started_by_installer"] is False
             and stdout["default_heptatorch_package_modified"] is False
             and stdout["default_main800_profile_modified"] is False
             and stdout["binary"] == previous["read"]["stdout"]["binary"]
             and stdout["qualification"] == A.QUALIFICATION,
             "actual installation reopens the entire fixed profile without native qualification")
        installation = complete_json(A, custody, scope / "installation/INSTALLATION.json")
        reader_evidence = complete_json(A, custody, scope / "installation/isolated-reader-evidence.json")
        need(A.same(stdout["complete_isolated_reader_evidence"],
             {key: reader_evidence[key] for key in ("path", "blob_sha", "bytes", "sha256")}),
             "whole installer sidecar is the exact three-read evidence reported by stdout")
        readback = complete_json(A, custody, scope / "installation/install-readback.json")
        need(stdout["complete_install_readback"] == dict(path="install-readback.json",
             **{key: readback[key] for key in ("blob_sha", "bytes", "sha256")})
             and readback["value"]["binary"] == previous["read"]["stdout"]["binary"],
             "entire install readback identity and selected binary")
        return dict(installation=installation, full_readback={
            key: readback[key] for key in ("path", "blob_sha", "bytes", "sha256")})
    need(label == "functional", "only the supplied ordinary three-case script")
    whole = complete_json(A, custody, scope / "functional/functional-report.json")
    value = whole["value"]
    need(stdout == dict(status="PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE", cases=3,
                        report={key: whole[key] for key in ("bytes", "sha256")})
         and value["status"] == stdout["status"] and value["passed_cases"] == 3
         and value["native_processes_observed"] == 3 and len(value["cases"]) == 3
         and value["complete_trace_readback"] is True
         and value["profile_context_closed_normally"] is True
         and value["original_profile_qualification_unchanged"] is True
         and value["actual_Torch_execution"] is False
         and value["full_PyTorch_qualification"] is False
         and value["profile_binary"] == previous["read"]["stdout"]["binary"],
         "all three supplied public functional cases and original complete transport readback")
    for case in value["cases"]:
        need(case["status"] == "PASS" and case["error"] is None
             and case["retention_errors"] == []
             and all(result is True for result in case["checks"].values())
             and all(result is True for result in case["transport"]["checks"].values()),
             "each ordinary case passes its exact original checks")
    return whole


def failure_originals(A, custody, scope, label):
    found, errors = {}, []
    paths = [scope / "profile/PROFILE.json", scope / "profile/CLI-FAILURE.json",
             scope / "functional/functional-report.json"]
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
                    ("status", "error", "retention_error", "exit_code", "execution_error",
                     "timed_out", "started", "stdout_EOF", "stderr_EOF", "cleanup_errors")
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
    report = dict(schema="heptatorch.installed-profile-isolated.actual-workflow.v1",
        status="RUNNING", profile=PROFILE, current_job=context,
        input=dict(path=str(repository / PREFIX / "workflow-input.json"),
                   **A.identity(custody.read(repository / PREFIX / "workflow-input.json"))),
        preflight={key: preflight[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        phases=[], actual_HIA_compilation=False, actual_native_processes=0, actual_Torch=False, full_PyTorch_qualification=False,
        historical_qualification_transferred=False,
        default_main800_changed=False, complete_old_workload_qualification=False)
    previous, active = {}, None
    retention_pin = W["programs"]["reader_retention"]
    R = load_program(bodies[retention_pin["path"]], repository / retention_pin["path"],
                     "complete_isolated_reader_retention")
    try:
        need(W["phase_seconds"] == dict(zip(PHASES, CAPS)), "fixed new aggregate phase budgets")
        (scope / "stages").mkdir(mode=0o700)
        interpreter = str(Path(sys.executable).resolve(strict=True))
        report["interpreter"] = dict(path=interpreter,
            **A.identity(custody.read(Path(interpreter), limit=32 << 20)))
        for label, seconds in zip(PHASES, CAPS):
            active = label
            if label == "build":
                report["actual_HIA_compilation"] = None
            if label == "functional":
                report["actual_native_processes"] = None
            argv = phase_command(repository, scope, W, label, interpreter)
            row = dict(label=label, argv=argv, seconds=seconds, status="RUNNING")
            report["phases"].append(row)
            directory = scope / "stages" / label
            before_readers = R.begin(A, scope, label) if label in R.EXPECTED else None
            primary = None
            try:
                row["terminal"] = run_phase(A, custody, S, argv, directory, seconds, repository)
            except BaseException as error:
                primary = error
                raise
            finally:
                if before_readers is not None:
                    try:
                        row["isolated_readers"] = R.retain(
                            A, S, repository, scope, W, label, before_readers)
                        need(row["isolated_readers"]["value"]["status"] ==
                             "PASS_COMPLETE_STOPPED_READER_RETENTION",
                             "all complete original isolated readers and stopped proofs")
                    except BaseException as retention:
                        if primary is None:
                            raise
                        row["reader_retention_error"] = dict(
                            type=type(retention).__name__, message=str(retention),
                            traceback=traceback.format_exc())
                        primary.add_note("complete isolated-reader retention: " + repr(retention))
            stdout = A.decode(custody.read(directory / "runner.stdout", limit=64 << 20))
            evidence = check_phase(A, custody, scope, label, stdout, previous)
            if label == "functional":
                row["ordinary_site_entry"] = check_ordinary_entry(
                    A, custody, repository, scope, W, row)
            row.update(status="PASS", stdout=stdout, evidence=evidence)
            previous[label] = row
            if label == "build":
                report["actual_HIA_compilation"] = True
            if label == "functional":
                report["actual_native_processes"] = evidence["value"]["native_processes_observed"]
        need([row["label"] for row in report["phases"]] == list(PHASES)
             and all(row["status"] == "PASS" for row in report["phases"]),
             "complete fixed build, install and ordinary public workflow")
        need([len(previous[name]["isolated_readers"]["value"]["readers"])
              for name in ("install", "functional")] == [3, 2],
             "all five actual full isolated reads retain complete original evidence")
        report["complete_common_readback"] = R.seal_common_readback(A, scope, previous)
        custody.stable()
        report.update(status="PASS_ACTUAL_OPTIONAL_PROFILE_AND_THREE_PUBLIC_EXAMPLES",
            actual_HIA_compilation=True, actual_native_processes=3,
            finite_public_example_count=3, profile_qualification_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_OPTIONAL_PROFILE_PRESERVED",
            failed_phase=active,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc(),
                       notes=list(getattr(error, "__notes__", ()))))
        originals = failure_originals(A, A.Custody(), scope, active)
        A.put_report(scope / "failure-originals.json", originals)
        report["failure_originals"] = dict(path=str(scope / "failure-originals.json"),
            **A.identity(A.Custody().read(scope / "failure-originals.json", limit=64 << 20)))
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    A.put_report(scope / "workflow-report.json", report)
    summary = dict(status=report["status"], profile=PROFILE,
        phases=[dict(label=row["label"], status=row["status"]) for row in report["phases"]],
        error=report.get("error"), actual_Torch=False, full_PyTorch_qualification=False)
    A.put_report(scope / "workflow-summary.json", summary)
    return summary


def check_ordinary_entry(A, custody, repository, scope, W, row):
    whole = complete_json(A, custody, scope / "ordinary-entry-report.json")
    value = whole["value"]
    need(value["schema"] == "heptatorch.installed-profile.ordinary-site-entry.v1"
         and value["status"] == "PASS_ORDINARY_SITE_ENABLED_THREE_EXAMPLES"
         and value["pid"] == row["terminal"]["value"]["pid"] and value["ppid"] == os.getpid()
         and value["argv"] == row["argv"][1:] and value["executable"] == row["argv"][0]
         and value["cwd"] == str(repository)
         and A.same(value["environment"], {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
         and A.same(value["flags"], dict(isolated=0, no_site=0, dont_write_bytecode=0, optimize=0))
         and A.same(value["functional"], W["programs"]["functional"])
         and value["installation"] == str(scope / "installation")
         and value["output"] == str(scope / "functional")
         and value["original_argv"] == [
             str(repository / W["programs"]["functional"]["path"]),
             "--installation", str(scope / "installation"), "--output", str(scope / "functional")]
         and value["original_exit_code"] == 0 and value["original_examples_modified"] is False
         and value["additional_numerical_cases"] == 0
         and value["retention_errors"] == [] and "error" not in value
         and len(value["complete_reader_evidence"]) == 2,
         "actual ordinary site-enabled process runs unchanged original three examples and two full reads")
    return whole


def stopped_outer_retention(A, S, repository, scope, W, bodies):
    path = scope / "parent-supervisor/runner.json"
    if not path.exists():
        return []
    value = A.decode(A.Custody().read(path, limit=4 << 20))
    table = S.process_table()
    for row in value.get("tracked_processes", []):
        now = table.get(row["pid"])
        need(now is None or now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X"),
             "all original outer exact incarnations stopped before late evidence retention")
    pin = W["programs"]["reader_retention"]
    R = load_program(bodies[pin["path"]], repository / pin["path"],
                     "stopped_original_reader_retention")
    return R.recover_after_outer_stop(A, S, repository, scope, W)


def supervise_workflow(repository, scope, W, A, S, custody, bodies, context):
    need(W["workflow_seconds"] == 6600 and W["workflow_step_minutes"] == 112
         and W["job_minutes"] == 150 and W["phase_seconds"] == dict(zip(PHASES, CAPS)),
         "unchanged original five phase, total controller, step and job limits")
    pin = W["programs"]["parent_supervisor"]
    O = load_program(bodies[pin["path"]], repository / pin["path"],
                     "complete_parent_process_tree_supervisor")
    need(set(O.PUBLIC_CONTEXT_FIELDS) == set(FIELDS) | {"RUNNER_TEMP"},
         "all actual original ten job fields plus original runner temporary directory")
    interpreter = str(Path(sys.executable).resolve(strict=True))
    argv = [interpreter, "-I", "-S", "-B", str(repository / W["programs"]["workflow"]["path"]),
            "--mode", "run", "--repository", str(repository),
            "--input", str(repository / PREFIX / "workflow-input.json"),
            "--input-sha256", A.identity(custody.read(repository / PREFIX / "workflow-input.json"))["sha256"],
            "--scope", str(scope)]
    directory = scope / "parent-supervisor"
    directory.mkdir(mode=0o700)
    report = dict(schema="heptatorch.installed-profile-isolated.outer-stop.v1",
                  status="FAIL", current_job=context, argv=argv, seconds=6600,
                  phases=list(PHASES), phase_seconds=list(CAPS), complete_stop=None,
                  late_reader_retention=[], qualification_transferred=False,
                  actual_Torch=False, full_PyTorch_qualification=False)
    try:
        returned = O.execute(argv, directory, 6600, cwd=str(repository),
                             mirror_stderr=False, mirror_stdout=False)
        report["complete_stop"] = A.stopped(
            A.api(), custody, O, directory, argv, 6600, returned, {0, 1}, False)
        summary = complete_json(A, custody, scope / "workflow-summary.json")
        whole = complete_json(A, custody, scope / "workflow-report.json")
        stdout = A.decode(custody.read(directory / "runner.stdout", limit=64 << 20))
        need(A.same(stdout, summary["value"]), "whole child summary equals original saved summary")
        report["complete_workflow_summary"] = summary
        report["complete_workflow_report"] = whole
        need(returned["exit_code"] == 0
             and summary["value"]["status"] == whole["value"]["status"] ==
                 "PASS_ACTUAL_OPTIONAL_PROFILE_AND_THREE_PUBLIC_EXAMPLES"
             and [row["label"] for row in whole["value"]["phases"]] == list(PHASES)
             and all(row["status"] == "PASS" for row in whole["value"]["phases"]),
             "all original five phases and unchanged original numerical gates pass")
        custody.stable()
        report["status"] = "PASS_COMPLETE_STOPPED_ORDINARY_SITE_PROFILE_WORKFLOW"
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc(),
                               notes=list(getattr(error, "__notes__", ())))
    finally:
        try:
            report["late_reader_retention"] = stopped_outer_retention(
                A, S, repository, scope, W, bodies)
            if report["late_reader_retention"]:
                report["status"] = "FAIL"
        except BaseException as retention:
            report["status"] = "FAIL"
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention),
                                              traceback=traceback.format_exc())
        path = directory / "runner.json"
        if path.exists():
            original = complete_json(A, A.Custody(), path)
            report["complete_original_outer_receipt"] = original
        A.put_report(scope / "parent-supervision-report.json", report)
    summary = dict(status=report["status"], profile=PROFILE,
                   error=report.get("error"), retention_error=report.get("retention_error"),
                   actual_Torch=False, full_PyTorch_qualification=False)
    A.put_report(scope / "parent-supervision-summary.json", summary)
    return summary


def whole_file_packets(E, role, raw, identity):
    need(type(raw) is bytes and len(raw) <= E.LIMIT,
         "complete original payload within original buffering bound")
    observed = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    need(observed == identity, "complete original bytes and original three identities")

    def frame(payload, compressed_identity=None):
        parts = [payload[i:i + 24576] for i in range(0, len(payload), 24576)] or [b""]
        header = dict(role=role, identity=identity, parts=len(parts))
        if compressed_identity is not None:
            header.update(encoding="gzip", encoded_identity=compressed_identity,
                          compression_level=9, gzip_mtime=0)
        lines = [E.packet("COMPLETE", header)]
        for ordinal, part in enumerate(parts):
            lines.append(E.packet("PART", dict(role=role, index=ordinal, bytes=len(part),
                sha256=hashlib.sha256(part).hexdigest(),
                base64=base64.b64encode(part).decode("ascii"))))
        return b"".join(lines)

    original = frame(raw)
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == raw,
         "whole gzip encoding reverses to every complete original byte")
    compressed_identity = dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(compressed)).encode() + b"\0" + compressed).hexdigest(),
        bytes=len(compressed), sha256=hashlib.sha256(compressed).hexdigest())
    if len(compressed) <= E.LIMIT:
        candidate = frame(compressed, compressed_identity)
        if len(candidate) < len(original):
            return candidate
    return original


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
            complete=whole_file_packets(E,role,raw,fact["identity"])
        entries.append(dict(role=role,mode="index-only",fact=fact,index=index,
                            complete=complete,selected=index))
    used=sum(len(row["index"]) for row in entries)
    assert used<=E.LIMIT
    # Reserve every complete index first; smaller complete reports get payload priority.
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(0 if row["role"] == "common-profile-readback-gzip" else
                                      1 if row["role"] in priorities else 2,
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
    summary_path = scope / "workflow-summary.json"
    successful = summary_path.exists() and A.decode(custody.read(summary_path, limit=4 << 20))["status"] == (
        "PASS_ACTUAL_OPTIONAL_PROFILE_AND_THREE_PUBLIC_EXAMPLES")
    required = W["required_complete_reader_roles"] if successful else []
    modes = {row["role"]: row["mode"] for row in index["entries"]}
    missing = [role for role in required if modes.get(role) != "complete"]
    index["required_complete_reader_roles"] = required
    index["missing_required_complete_reader_roles"] = missing
    index["index_only_never_satisfies_complete_reader_evidence"] = True
    A.put_report(scope / "emission-index.json", index)
    need(missing == [], "successful workflow must emit every required whole reader proof and common body")
    return index


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "supervise", "emit"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,
         "actual CPython3.12 -I -S -B workflow driver")
    repository, scope, W, A, S, custody, bodies, context = setup(
        args.repository, args.input, args.input_sha256, args.scope)
    if args.mode == "emit":
        late = stopped_outer_retention(A, S, repository, scope, W, bodies)
        if late:
            A.put_report(scope / "late-reader-retention.json", dict(records=late))
        emit_workflow(repository, scope, W, A, custody, bodies)
        return 0
    if args.mode == "supervise":
        result = supervise_workflow(repository, scope, W, A, S, custody, bodies, context)
        print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
        return 0 if result["status"] == "PASS_COMPLETE_STOPPED_ORDINARY_SITE_PROFILE_WORKFLOW" else 1
    result = run_workflow(repository, scope, W, A, S, custody, bodies, context)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return 0 if result["status"] == "PASS_ACTUAL_OPTIONAL_PROFILE_AND_THREE_PUBLIC_EXAMPLES" else 1


if __name__ == "__main__":
    raise SystemExit(main())
