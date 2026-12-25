"""Run complete original recovery and actual pow SOURCE producer/readback.

This entry has no HIA compilation, numerical native process or Torch phase.
Every child keeps the original process supervisor and SOURCE deadlines.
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

PREFIX = "continuation/i64_tensor_power_v1/source-identity-v1/"
PROFILE = "operator-inputs-gc-i64-tensor-power-v1"
JOB = "i64-power-source"
CURRENT = ".i64-power-source-current"
RETAINED = ".i64-power-source-retained"
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS")
PHASES = ("recovery", "source", "source-read")
CAPS = (2040, 600, 600)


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
    need(W["schema"] == "heptatorch.i64-power-source.workflow-input.v1"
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
             ("i64-power-source-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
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
    def entry(role):
        return [interpreter, "-I", "-S", "-B", str(repository / W["programs"][role]["path"])]
    base = scope / "materialized"
    if label == "recovery":
        pin = W["inputs"]["recovery"]
        return entry("recovery") + ["--repository", str(repository),
            "--input", str(repository / pin["path"]), "--input-sha256", pin["sha256"],
            "--retained-root", str(repository.parent / RETAINED),
            "--scope", str(base / "recovery")]
    pin = W["inputs"]["build"]
    if label == "source":
        return entry("build") + ["--mode", "source", "--profile", PROFILE,
            "--repository", str(repository), "--input", str(repository / pin["path"]),
            "--input-sha256", pin["sha256"], "--recovery-scope", str(base / "recovery"),
            "--output", str(base / "source")]
    need(label == "source-read", "fixed independent complete SOURCE readback")
    return entry("source_reader") + ["--repository", str(repository),
        "--input", str(repository / pin["path"]), "--input-sha256", pin["sha256"],
        "--recovery", str(base / "recovery"), "--source", str(base / "source"),
        "--output", str(scope / "source-read.json")]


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
    if label == "recovery":
        whole = complete_json(A, custody, scope / "materialized/recovery/driver-readback.json")
        value = whole["value"]
        need(value["status"] == "PASS_ACTUAL_SUPERVISED_SOURCE_RECOVERY_ONLY"
             and value["actual_HIA_execution"] is False,
             "original complete supervised source recovery")
        return {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}
    source = complete_json(A, custody, scope / "materialized/source/SOURCE.json")
    expected = A.source_command_summary(source)
    need(source["value"]["status"] == A.SOURCE_STATUS
         and source["value"]["complete_source_files"] == 71
         and source["value"]["complete_client_files"] == 14
         and source["value"]["summary"]["source_sha256"] == A.EXPECTED_RUNTIME["sha256"]
         and source["value"]["qualification"] == A.QUALIFICATION,
         "complete original71+14 SOURCE result and unchanged qualification")
    if label == "source":
        need(A.same(stdout, expected), "whole actual source CLI stdout")
        return {key: source[key] for key in ("path", "blob_sha", "bytes", "sha256")}
    need(label == "source-read", "only independent full SOURCE regression reader")
    whole = complete_json(A, custody, scope / "source-read.json")
    value = whole["value"]
    need(stdout["status"] == value["status"] ==
             "PASS_ACTUAL_COMPLETE_POWER_SOURCE_IDENTITY_REPAIR"
         and stdout["profile"] == value["profile"] == PROFILE
         and A.same(stdout["complete_source_summary"], previous["source"]["stdout"])
         and A.same(value["complete_source_report"], source)
         and stdout["report"] == {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}
         and value["actual_revised_apply_power_completed"] is True
         and value["both_full_source_comparisons_reached"] is True
         and value["complete_materialized_outputs_equal"] is True
         and value["actual_CPython"] is True and value["actual_HIA_compilation"] is False
         and value["actual_native_execution"] is False and value["actual_Torch"] is False
         and value["numerical_qualification"] is False,
         "independent actual Python full source readback and both repaired comparisons")
    need(value["actual_original_rejection"]["type"] == "ValueError"
         and value["actual_original_rejection"]["message"] ==
             "complete frozen775ed source71 and ordered9bf client14 before power"
         and len(value["complete_client_inverse_controls"]) == 3
         and all(row["fixed_complete_inverse_equal"] is True
                 and row["actual_original_rejection"] == dict(type="ValueError",
                    message="one complete replacement preimage: power client inverse")
                 for row in value["complete_client_inverse_controls"])
         and value["complete437_scalar_controls"] is True
         and value["complete9_public_routes"] is True
         and value["all14_builder_limits_unchanged"] is True,
         "all exact old SOURCE failures and complete unchanged new controls")
    for label in ("parent_source71", "source71"):
        shape = value["fixed_field_shapes"][label]
        need(len(shape["two_field_paths"]) == 60 and len(shape["three_field_paths"]) == 11
             and value["original_three_key_comparison_mismatches"][label] == shape["two_field_paths"],
             "all original mixed identity fields preserved")
    summary = dict(status=value["status"], actual_CPython=True,
        original_identity_rejection=value["actual_original_rejection"],
        complete_client_inverse_controls=value["complete_client_inverse_controls"],
        whole_readback={key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        original60_two_field_and11_three_field_entries_each=True,
        complete437_scalar_controls=True, complete9_public_routes=True,
        all14_builder_limits_unchanged=True, actual_HIA_compilation=False,
        actual_native_execution=False, actual_Torch=False, numerical_qualification=False)
    A.put_report(scope / "identity-regression-summary.json", summary)
    return {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}


def failure_originals(A, custody, scope, label):
    found, errors = {}, []
    paths = [scope / "materialized/source/FAILURE.json",
             scope / "materialized/source/CLI-FAILURE.json", scope / "source-read.json",
             scope / "materialized/recovery/recovered/report.json"]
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
    need(preflight["value"]["status"] == "PASS_ACTUAL_COMPLETE_POWER_SOURCE_PREFLIGHT"
         and preflight["value"]["files"] == W["file_count"]
         and preflight["value"]["compiled_python"] == W["python_count"]
         and preflight["value"]["full_file_bytes"] == W["full_file_bytes"],
         "all complete fixed Python inputs compile before project execution")
    report = dict(schema="heptatorch.i64-power-source.actual-workflow.v1",
        status="RUNNING", profile=PROFILE, current_job=context,
        input=dict(path=str(repository / PREFIX / "workflow-input.json"),
                   **A.identity(custody.read(repository / PREFIX / "workflow-input.json"))),
        preflight={key: preflight[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        phases=[], actual_HIA_compilation=False, actual_native_execution=False,
        actual_Torch=False, numerical_qualification=False, full_PyTorch_qualification=False,
        historical_qualification_transferred=False, default_main800_changed=False)
    previous, active = {}, None
    try:
        need(W["phase_seconds"] == dict(zip(PHASES, CAPS)), "unchanged recovery and SOURCE limits")
        retained = repository.parent / RETAINED
        need(custody.read(retained / ".git/HEAD", limit=1 << 20)
             == (W["retained_commit"] + "\n").encode(), "original detached retained checkout")
        for pin in W["retained_files"]:
            A.read_fixed(retained, custody, pin)
        (scope / "stages").mkdir(mode=0o700)
        (scope / "materialized").mkdir(mode=0o700)
        (scope / "materialized/recovery").mkdir(mode=0o700)
        interpreter = str(Path(sys.executable).resolve(strict=True))
        report["interpreter"] = dict(path=interpreter,
            **A.identity(custody.read(Path(interpreter), limit=32 << 20)))
        I = A.decode(bodies[W["inputs"]["build"]["path"]])
        for label, seconds in zip(PHASES, CAPS):
            active = label
            argv = phase_command(repository, scope, W, label, interpreter)
            row = dict(label=label, argv=argv, seconds=seconds, status="RUNNING")
            report["phases"].append(row)
            directory = scope / "stages" / label
            row["terminal"] = run_phase(A, custody, S, argv, directory, seconds, repository)
            raw_stdout = custody.read(directory / "runner.stdout", limit=64 << 20)
            stdout = (dict(path=str(directory / "runner.stdout"), **A.identity(raw_stdout))
                      if label == "recovery" else A.decode(raw_stdout))
            evidence = check_phase(A, custody, scope, label, stdout, previous)
            if label == "recovery":
                row["complete_nested_recovery_terminals"] = A.recovery_terminals(
                    repository, I, custody, scope / "materialized", interpreter, retained, bodies, S)
            row.update(status="PASS", stdout=stdout, evidence=evidence)
            previous[label] = row
        need([row["label"] for row in report["phases"]] == list(PHASES)
             and all(row["status"] == "PASS" for row in report["phases"]),
             "complete original recovery, actual source producer and independent reader")
        custody.stable()
        report.update(status="PASS_ACTUAL_COMPLETE_POWER_SOURCE_REPAIR",
            actual_CPython_SOURCE=True, complete71_source_and14_client_files=True,
            complete437_scalar_controls=True, complete9_public_routes=True,
            exact_client_inverse_controls=3, all14_builder_limits_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_COMPLETE_POWER_SOURCE_REPAIR",
            failed_phase=active,
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        originals = failure_originals(A, A.Custody(), scope, active)
        A.put_report(scope / "failure-originals.json", originals)
        report["failure_originals"] = dict(path=str(scope / "failure-originals.json"),
            **A.identity(A.Custody().read(scope / "failure-originals.json", limit=64 << 20)))
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    A.put_report(scope / "workflow-report.json", report)
    summary = dict(status=report["status"], profile=PROFILE,
        phases=[dict(label=row["label"], status=row["status"]) for row in report["phases"]],
        error=report.get("error"), actual_HIA_compilation=False, actual_native_execution=False,
        actual_Torch=False, numerical_qualification=False, full_PyTorch_qualification=False)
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
    # Reserve every complete index first; smaller complete reports get payload priority.
    candidates=sorted((row for row in entries if row["complete"] is not None),
                      key=lambda row:(0 if row["role"] in priorities else 1,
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
    return 0 if result["status"] == "PASS_ACTUAL_COMPLETE_POWER_SOURCE_REPAIR" else 1


if __name__ == "__main__":
    raise SystemExit(main())
