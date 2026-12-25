"""Build one explicit775ed profile, install the variant, and run the fixed52 public gate.

The base workflow, build/read implementations, private preparation shell and
finite functional parent are immutable dependencies. Only this job's explicit
composition, complete result retention and one bounded console emission are new.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_heaviside_i64_v1/functional-workflow-v1/"
PROFILE = "operator-inputs-gc-775ed"
VARIANT = "i64-heaviside-v1"
JOB = "public-heaviside-profile"
CURRENT = ".operator-profile-current"
RETAINED = ".operator-profile-retained"
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS")
PHASES = ("python-source", "build", "read", "install", "functional",
          "variant-source", "variant-install", "prepare", "heaviside", "heaviside-read")
CAPS = (300, 4200, 600, 600, 600, 600, 600, 2040, 4200, 600)
STATUS = "PASS_ACTUAL_ONE_PROFILE_AND_PUBLIC_HEAVISIDE52"
SCHEMA = "heptatorch.public-heaviside-profile.actual-workflow.v1"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load_program(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def setup(repository, input_path, input_sha256, scope):
    repository, input_path, scope = (Path(value).resolve(strict=True)
                                    for value in (repository, input_path, scope))
    need(input_path == repository / PREFIX / "workflow-input.json",
         "exact public Heaviside workflow input")
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "whole workflow input SHA256")
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.public-heaviside-profile.workflow-input.v1"
         and W["profile"] == PROFILE and W["client_variant"] == VARIANT and W["job"] == JOB,
         "explicit complete profile and client variant")
    bp = W["programs"]["build"]
    body = (repository / bp["path"]).read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    need(actual == {key: bp[key] for key in actual}, "whole fixed base builder bootstrap")
    B = load_program(body, repository / bp["path"], "_public_heaviside_profile_build")
    custody = B.Custody()
    custody.read(input_path, B.identity(raw), 1 << 20)
    rows = W["files"]
    need(type(rows) is list and [p["path"] for p in rows] == sorted({p["path"] for p in rows})
         and len(rows) == W["file_count"]
         and sum(p["bytes"] for p in rows) == W["full_file_bytes"]
         and sum(p["path"].endswith(".py") for p in rows) == W["python_count"],
         "complete deduplicated fixed runtime census")
    bodies = {pin["path"]: B.read_fixed(repository, custody, pin) for pin in rows}
    for pin in list(W["programs"].values()) + list(W["inputs"].values()):
        need(pin["path"] in bodies and B.identity(bodies[pin["path"]]) == {
            key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "every complete fixed role belongs to this exact closure")
    context = {key: os.environ[key] for key in FIELDS}
    need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == JOB
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["RUNNER_OS"] == "Linux" and Path.cwd() == repository
         and repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT
         and scope == Path(context["GITHUB_WORKSPACE"]) /
             ("public-heaviside-profile-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
         "real current Heaviside job, checkout and run-attempt output")
    need(B.decode(custody.read(scope / "current-job.json", limit=1 << 20)) == context,
         "same real preflight job context")
    own = W["programs"]["workflow"]
    need(Path(__file__).resolve(strict=True) == repository / own["path"]
         and own["path"] == PREFIX + "workflow.py", "actual new fixed controller")
    modules = {}
    for role in ("base_workflow", "supervisor", "reference_parent", "functional"):
        pin = W["programs"][role]
        modules[role] = load_program(bodies[pin["path"]], repository / pin["path"],
                                    "_public_heaviside_fixed_" + role)
    base = B.decode(bodies[W["inputs"]["base_workflow"]["path"]])
    functional = B.decode(bodies[W["inputs"]["functional"]["path"]])
    indexed = {pin["path"]: pin for pin in rows}
    for group in (base["files"], functional["files"]):
        for pin in group:
            need(pin["path"] in indexed and B.same(indexed[pin["path"]], pin),
                 "unchanged complete base and finite functional dependency closures")
    BW = modules["base_workflow"]
    need(base["phase_seconds"] == dict(zip(BW.PHASES, BW.CAPS)),
         "unchanged base phase declaration")
    need(BW.PHASES == PHASES[:5] and BW.CAPS == CAPS[:5]
         and BW.PROFILE == PROFILE and BW.CURRENT == CURRENT and BW.RETAINED == RETAINED,
         "reuse original base phase helpers with their real filesystem layout")
    need(W["phase_seconds"] == dict(zip(PHASES, CAPS))
         and W["serial_phase_seconds"] == sum(CAPS) == 14340
         and functional["phase_seconds"] == {"source": 600, "source-read": 600,
                                               "reference": 2040, "native": 600}
         and functional["serial_phase_seconds"] == 3840
         and functional["cases"] == 52 and functional["primary_calls"] == 104
         and functional["continuations"] == 4,
         "exact existing child deadlines and fixed finite populations")
    need(B.same(base["retained_files"], W["retained_files"])
         and base["retained_commit"] == W["retained_commit"]
         and base["retained_tree"] == W["retained_tree"],
         "same sole retained checkout")
    for role in ("build", "supervisor", "emitter_original"):
        need(B.same(base["programs"][role], W["programs"][role]),
             "same original build, supervision and bounded emitter")
    need(B.same(functional["programs"]["runner"], W["programs"]["functional"])
         and B.same(functional["programs"]["native"], W["programs"]["native"])
         and B.same(functional["programs"]["variant_installer"], W["programs"]["variant_installer"])
         and B.same(functional["programs"]["variant_source"], W["programs"]["variant_source"]),
         "exact final functional and installed variant providers")
    custody.stable()
    return repository, scope, W, B, custody, bodies, context, modules, base


def phase_command(root, scope, W, base, BW, label, interpreter):
    if label in BW.PHASES:
        return BW.phase_command(root, scope, base, label, interpreter)
    def entry(role):
        return [interpreter, "-I", "-S", "-B", str(root / W["programs"][role]["path"])]
    if label == "variant-source":
        return entry("variant_source") + ["--repository", str(root),
                                          "--output", str(scope / "variant-source")]
    if label == "variant-install":
        return entry("variant_installer") + ["--base-installation", str(scope / "installation"),
            "--repository", str(root), "--output", str(scope / "variant"),
            "--source-profile", PROFILE, "--client-variant", VARIANT]
    if label == "prepare":
        return ["/bin/bash", str(root / W["programs"]["prepare"]["path"]),
                str(root), str(scope / "reference-preparation")]
    need(label in ("heaviside", "heaviside-read"), "only the fixed functional run/read stages")
    pin = W["inputs"]["functional"]
    return entry("functional") + ["run" if label == "heaviside" else "read",
        "--repository", str(root), "--input", str(root / pin["path"]),
        "--input-sha256", pin["sha256"], "--installation", str(scope / "variant"),
        "--reference-root", str(scope / "reference-preparation"),
        "--output", str(scope / "heaviside")]


def report_pin(whole):
    return {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}


def check_phase(root, B, custody, scope, label, stdout, previous, modules):
    BW = modules["base_workflow"]
    if label in BW.PHASES:
        return BW.check_phase(B, custody, scope, label, stdout, previous)
    if label == "variant-source":
        whole = BW.complete_json(B, custody, scope / "variant-source/report.json")
        value = whole["value"]
        need(B.same(stdout, value) and value["schema"] ==
             "heptatorch.explicit-heaviside-client-variant.source.v1"
             and value["status"] == "PASS_COMPLETE_HEAVISIDE_VARIANT_SOURCE_ONLY"
             and value["source_profile"] == PROFILE and value["client_variant"] == VARIANT
             and value["original_controls"] == 19
             and value["complete_original19"]["total"] == 19
             and len(value["complete_original19"]["controls"]) == 19
             and value["original_base_loader_constants_unchanged"] is True
             and value["actual_CPython"] is True and value["actual_HIA_executed"] is False
             and value["actual_Torch_executed"] is False
             and value["full_PyTorch_qualification"] is False,
             "entire original19 variant SOURCE result and complete stdout")
        return report_pin(whole)
    if label == "variant-install":
        need(stdout["schema"] == "heptatorch.explicit-heaviside-client-variant.install-result.v1"
             and stdout["status"] == "PASS_COMPLETE_HEAVISIDE_VARIANT_INSTALLATION_ONLY"
             and stdout["installation_root"] == str(scope / "variant")
             and stdout["source_profile"] == PROFILE and stdout["client_variant"] == VARIANT
             and stdout["client_files"] == 14 and stdout["complete_client_bytes"] == 286432
             and len(stdout["complete_literal_routes"]) == 3
             and stdout["native_process_started_by_installer"] is False
             and stdout["qualification"]["native_numeric_qualification"] is False
             and stdout["qualification"]["full_PyTorch_qualification"] is False
             and B.same(stdout["binary"], previous["read"]["stdout"]["binary"]),
             "same original build binary and exact installed variant without inherited numeric status")
        marker = BW.complete_json(B, custody, scope / "variant/VARIANT.json")
        readback = BW.complete_json(B, custody, scope / "variant/base-profile-readback.json")
        need(marker["value"]["base_installation_root"] == str(scope / "installation")
             and marker["value"]["variant_repository"] == str(root)
             and marker["value"]["complete_base_readback"] == dict(
                 path="base-profile-readback.json",
                 **{key: readback[key] for key in ("blob_sha", "bytes", "sha256")})
             and B.same(readback["value"]["binary"], previous["read"]["stdout"]["binary"]),
             "whole original base profile readback retained by the variant")
        return dict(marker=report_pin(marker), base_readback=report_pin(readback))
    if label == "prepare":
        # This uses the original seven-report reader. It does not prepare again
        # or treat the old wheel as the independently frozen source commit.
        prepared = modules["reference_parent"].preparation(
            B, custody, root, scope / "reference-preparation")
        B.put_report(scope / "preparation-readback.json", prepared)
        return dict(complete_original_preparation=report_pin(
            BW.complete_json(B, custody, scope / "preparation-readback.json")),
            native_HIA_executed=False, fixed_private_Torch52_not_yet_attempted=True)
    need(label in ("heaviside", "heaviside-read"), "fixed functional stdout consumer")
    whole = BW.complete_json(B, custody, scope / "heaviside/REPORT.json")
    value = whole["value"]
    wanted = dict(status="PASS_COMPLETE_STOPPED_HEAVISIDE52_FUNCTIONAL_WORKFLOW",
        report=report_pin(whole), source19=True, reference_cases=52, native_cases=52,
        primary_calls=104, continuations=4, full_PyTorch_qualification=False)
    need(B.same(stdout, wanted)
         and value["status"] == "PASS_ACTUAL_INSTALLED_PUBLIC_HEAVISIDE52_FUNCTIONAL"
         and value["primary_failure"] is None and value["retention_errors"] == []
         and value["actual_SOURCE19"] is True and value["actual_Torch52"] is True
         and value["actual_native_public52"] is True
         and value["full_PyTorch_qualification"] is False
         and value["historical_qualification_transferred"] is False
         and value["installation"] == str(scope / "variant")
         and value["reference_root"] == str(scope / "reference-preparation")
         and value["repository"] == str(root),
         "complete same-job four-phase functional result and original52 reader")
    need([row["label"] for row in value["phases"]] ==
         ["source", "source-read", "reference", "native"]
         and [row["seconds"] for row in value["phases"]] == [600, 600, 2040, 600]
         and all(row["status"] == "PASS" for row in value["phases"]),
         "all four original finite functional phases retained")
    for pin in value["readbacks"]:
        need(pin["path"] in ("source-readback.json", "reference-readback.json", "native-readback.json"),
             "only original complete readback artifacts")
        custody.read(scope / "heaviside" / pin["path"], pin, 64 << 20)
    need([pin["path"] for pin in value["readbacks"]] ==
         ["source-readback.json", "reference-readback.json", "native-readback.json"],
         "all three whole original stopped readbacks")
    if label == "heaviside-read":
        need(B.same(stdout, previous["heaviside"]["stdout"]),
             "independent functional run/read stdout identifies the same complete result")
    native = BW.complete_json(B, custody, scope / "heaviside/native/REPORT.json")
    need(native["value"]["status"] == "PASS_INSTALLED_PUBLIC_HEAVISIDE52_METHOD_AND_FUNCTION"
         and native["value"]["complete"] is True and len(native["value"]["cases"]) == 52
         and len(native["value"]["records"]) == 108
         and B.same(native["value"]["binary"], previous["read"]["stdout"]["binary"]),
         "all original public cases and calls used the same actual profile binary")
    return dict(original_parent=report_pin(whole), original_native=report_pin(native),
                complete_original_readbacks=value["readbacks"])


def write_once_or_equal(B, path, value):
    raw = B.encode(value)
    if path.exists():
        need(B.Custody().read(path, B.identity(raw), 64 << 20) == raw,
             "previous complete retained selection is unchanged")
    else:
        B.put_report(path, value)
    return dict(path=str(path), **B.identity(raw))


def preserve_case_results(B, scope, case_ids):
    """Retain whole original cases and every original operation in their intervals."""
    custody = B.Custody()
    path = scope / "heaviside/native/REPORT.json"
    if not path.exists():
        return dict(original_native_report_absent=True, completed_cases=[])
    raw = custody.read(path, limit=64 << 20)
    report = B.decode(raw)
    original_pin = dict(path=str(path), **B.identity(raw))
    need(report["schema"] == "heptatorch.public-heaviside-i64.native-functional.v1"
         and report["source_profile"] == PROFILE and report["client_variant"] == VARIANT,
         "only complete original native report supplies retained selections")
    cases, records = report["cases"], report["records"]
    need(type(cases) is list and type(records) is list
         and len(cases) <= 52 and len(records) <= 108, "bounded original completed observations")
    directory = scope / "case-results"
    if not directory.exists():
        directory.mkdir(mode=0o700)
    result = []
    previous_end = 0
    for ordinal, pin in enumerate(cases):
        case_id = case_ids[ordinal]
        need(pin["path"] == "cases/heaviside-" + case_id + ".json",
             "entire actual ordered case belongs to the fixed original52")
        case_path = scope / "heaviside/native" / pin["path"]
        case_raw = custody.read(case_path, pin, 64 << 20)
        case = B.decode(case_raw)
        first, end = case["record_first"], case["record_end"]
        need(type(first) is int and type(end) is int and previous_end == first < end <= len(records)
             and case["input"]["id"] == case_id and case["family"] == "heaviside"
             and all(row["route"]["case_id"] == case_id for row in records[first:end]),
             "exact original per-case record interval and full operation association")
        saved = dict(schema="heptatorch.public-heaviside-profile.complete-case-observations.v1",
            original_report=original_pin, original_report_status=report["status"],
            original_case=dict(path=str(case_path), **B.identity(case_raw)),
            complete_original_case=case, complete_original_operations=records[first:end],
            new_execution=False, new_numeric_qualification=False,
            original_values_copied_without_reconstruction=True)
        target = directory / (case_id + ".json")
        result.append(dict(case_id=case_id, **write_once_or_equal(B, target, saved)))
        previous_end = end
    index = dict(schema="heptatorch.public-heaviside-profile.complete-case-index.v1",
        original_report=original_pin, original_status=report["status"],
        completed_cases=result, original_complete_record_count=len(records),
        new_execution=False, full_PyTorch_qualification=False,
        original_current_failure=report.get("complete_current_operation_failure"))
    write_once_or_equal(B, scope / "case-results-index.json", index)
    custody.stable()
    return index


def failure_originals(B, scope, active):
    custody = B.Custody()
    paths = [
        "profile/PROFILE.json", "profile/CLI-FAILURE.json",
        "functional/functional-report.json", "variant-source/report.json",
        "heaviside/REPORT.json", "heaviside/source/FAILURE.json",
        "heaviside/reference/reference-report.json", "heaviside/native/REPORT.json",
        "heaviside/native/current-operation-failure.json",
        "reference-preparation/independent-preparation/report.json",
        "reference-preparation/evidence/private-preparation.process.json",
        "reference-preparation/evidence/private-preparation.json"]
    if active is not None:
        paths.extend("stages/" + active + "/" + name for name in
                     ("runner.json", "runner.stdout", "runner.stderr"))
    for label in ("source", "source-read", "reference", "native"):
        paths.extend("heaviside/stages/" + label + "/" + name for name in
                     ("runner.json", "runner.stdout", "runner.stderr"))
    originals, failures = [], []
    for relative in paths:
        path = scope / relative
        if not path.exists():
            continue
        try:
            raw = custody.read(path, limit=64 << 20)
            row = dict(relative_path=relative, path=str(path), **B.identity(raw))
            if relative.endswith(".json"):
                value = B.decode(raw)
                if relative.endswith("current-operation-failure.json"):
                    row["complete_original_value"] = value
                else:
                    row["original_fields"] = {key: value[key] for key in (
                        "schema", "status", "error", "primary_failure", "primary_error",
                        "retention_error", "retention_errors", "retention_failures",
                        "complete_primary_failure", "complete_secondary_failures",
                        "complete_current_operation_failure", "actual_Torch52",
                        "actual_native_public52", "actual_HIA_execution", "actual_Torch_reference",
                        "exit_code", "execution_error", "timed_out", "started",
                        "stdout_EOF", "stderr_EOF", "cleanup_errors") if key in value}
            elif relative.endswith("runner.stderr"):
                row["complete_original_text"] = raw.decode("utf-8", errors="replace")
            originals.append(row)
        except BaseException as error:
            failures.append(dict(path=str(path), type=type(error).__name__, message=str(error)))
    return dict(schema="heptatorch.public-heaviside-profile.failure-originals.v1",
        originals=originals, retention_errors=failures, new_execution=False,
        original_complete_files_retained=True, missing_contents_reconstructed=False)


def verify_stopped_phases(B, custody, modules, scope, rows):
    BW, S = modules["base_workflow"], modules["supervisor"]
    complete = []
    for row in rows:
        need(row["status"] == "PASS", "only successful phase tree receives completion qualification")
        directory = scope / "stages" / row["label"]
        raw = custody.read(directory / "runner.json", limit=4 << 20)
        receipt = B.decode(raw)
        need("timed_out" not in receipt and "execution_error" not in receipt,
             "successful original receipt has no timeout or execution-error field")
        stopped = B.stopped(B.api(), custody, S, directory, row["argv"], row["seconds"],
                            receipt, {0}, False)
        need(B.same(stopped, row["terminal"])
             and custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
                 == custody.read(directory / "runner.stdout", limit=64 << 20),
             "all original stopped process receipts and complete streams unchanged")
        complete.append(dict(label=row["label"], complete_terminal=stopped))
    return complete


def run_workflow(root, scope, W, B, custody, bodies, context, modules, base):
    BW, S = modules["base_workflow"], modules["supervisor"]
    preflight = BW.complete_json(B, custody, scope / "preflight-report.json")
    need(preflight["value"]["status"] == "PASS_ACTUAL_COMPLETE_PUBLIC_HEAVISIDE_PROFILE_PREFLIGHT"
         and preflight["value"]["files"] == W["file_count"]
         and preflight["value"]["compiled_python"] == W["python_count"]
         and preflight["value"]["full_file_bytes"] == W["full_file_bytes"],
         "actual whole-input Python compilation before all project stages")
    report = dict(schema=SCHEMA, status="RUNNING", profile=PROFILE, client_variant=VARIANT,
        current_job=context, repository=str(root), scope=str(scope),
        input=dict(path=str(root / PREFIX / "workflow-input.json"),
                   **B.identity(custody.read(root / PREFIX / "workflow-input.json"))),
        preflight=report_pin(preflight), phases=[], primary_failure=None, retention_errors=[],
        actual_HIA_compilation=False, base_public_examples_complete=False,
        original_private_preparation_complete=False,
        actual_fixed_Torch52=False, actual_public_Heaviside52=False,
        source_version_equivalence_qualified=False, full_PyTorch_qualification=False,
        historical_numeric_qualification_transferred=False,
        default_main800_changed=False, second_profile_build_created=False)
    previous, active = {}, None
    try:
        (scope / "stages").mkdir(mode=0o700)
        interpreter = str(Path(sys.executable).resolve(strict=True))
        report["interpreter"] = dict(path=interpreter,
            **B.identity(custody.read(Path(interpreter), limit=32 << 20)))
        for label, seconds in zip(PHASES, CAPS):
            active = label
            if label == "build":
                report["actual_HIA_compilation"] = None
            if label == "heaviside":
                report["actual_fixed_Torch52"] = None
                report["actual_public_Heaviside52"] = None
            argv = phase_command(root, scope, W, base, BW, label, interpreter)
            row = dict(label=label, seconds=seconds, argv=argv, status="RUNNING")
            report["phases"].append(row)
            directory = scope / "stages" / label
            row["terminal"] = BW.run_phase(B, custody, S, argv, directory, seconds, root)
            stdout_raw = custody.read(directory / "runner.stdout", limit=64 << 20)
            stdout = None if label == "prepare" else B.decode(stdout_raw)
            evidence = check_phase(root, B, custody, scope, label, stdout, previous, modules)
            row.update(status="PASS", stdout=stdout, evidence=evidence)
            previous[label] = row
            if label == "build":
                report["actual_HIA_compilation"] = True
            elif label == "functional":
                report["base_public_examples_complete"] = True
            elif label == "prepare":
                report["original_private_preparation_complete"] = True
            elif label == "heaviside":
                report["actual_fixed_Torch52"] = True
                report["actual_public_Heaviside52"] = True
        need([row["label"] for row in report["phases"]] == list(PHASES)
             and all(row["status"] == "PASS" for row in report["phases"]),
             "the one fixed build and all finite public phases completed in order")
        report["complete_final_process_readback"] = verify_stopped_phases(
            B, custody, modules, scope, report["phases"])
        report["case_results"] = preserve_case_results(B, scope, W["case_ids"])
        need(len(report["case_results"]["completed_cases"]) == 52,
             "all52 complete actual case and operation records retained")
        custody.stable()
        report["status"] = STATUS
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_PUBLIC_HEAVISIDE_PROFILE_PRESERVED",
            failed_phase=active,
            primary_failure=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    finally:
        try:
            if report["status"] != STATUS:
                originals = failure_originals(B, scope, active)
                write_once_or_equal(B, scope / "failure-originals.json", originals)
                report["failure_originals"] = report_pin(
                    BW.complete_json(B, B.Custody(), scope / "failure-originals.json"))
                report["case_results"] = preserve_case_results(B, scope, W["case_ids"])
                parent_path = scope / "heaviside/REPORT.json"
                if parent_path.exists():
                    parent = B.decode(B.Custody().read(parent_path, limit=64 << 20))
                    need(parent["schema"] == "heptatorch.public-heaviside-i64.actual-functional-workflow.v1"
                         and parent["repository"] == str(root)
                         and parent["installation"] == str(scope / "variant")
                         and parent["reference_root"] == str(scope / "reference-preparation"),
                         "complete same-job original functional parent for execution flags")
                    for outer, inner in (("actual_fixed_Torch52", "actual_Torch52"),
                                         ("actual_public_Heaviside52", "actual_native_public52")):
                        value = parent.get(inner)
                        need(value is None or type(value) is bool, "preserve actual parent execution three-state")
                        report[outer] = value
        except BaseException as error:
            report["retention_errors"].append(dict(type=type(error).__name__, message=str(error),
                                                   traceback=traceback.format_exc()))
            report["status"] = "FAIL_ACTUAL_PUBLIC_HEAVISIDE_PROFILE_PRESERVED"
            if report["primary_failure"] is None:
                report["primary_failure"] = report["retention_errors"][-1]
        B.put_report(scope / "workflow-report.json", report)
        summary = dict(schema="heptatorch.public-heaviside-profile.workflow-summary.v1",
            status=report["status"], profile=PROFILE, client_variant=VARIANT,
            phases=[dict(label=row["label"], status=row["status"]) for row in report["phases"]],
            primary_failure=report["primary_failure"], retention_errors=report["retention_errors"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_fixed_Torch52=report["actual_fixed_Torch52"],
            actual_public_Heaviside52=report["actual_public_Heaviside52"],
            completed_original_cases=len(report.get("case_results", {}).get("completed_cases", [])),
            source_version_equivalence_qualified=False, full_PyTorch_qualification=False,
            historical_numeric_qualification_transferred=False, second_profile_build_created=False)
        B.put_report(scope / "workflow-summary.json", summary)
    return summary


def emit(root, scope, W, B, custody, bodies, modules):
    rows = W["emission_roles"]
    need(type(rows) is list and len(rows) == W["emission_role_count"]
         and len({row["role"] for row in rows}) == len(rows)
         and len({row["path"] for row in rows}) == len(rows), "whole unique evidence role roster")
    roles = []
    for row in rows:
        path = Path(row["path"])
        need(not path.is_absolute() and ".." not in path.parts, "fixed evidence inside this scope")
        roles.append((row["role"], row["path"]))
    pin = W["programs"]["emitter_original"]
    E = load_program(bodies[pin["path"]], root / pin["path"], "_heaviside_original_emitter")
    need(E.LIMIT == W["console_bytes"] == 2 << 20, "one complete original shared2MiB console budget")
    result = modules["base_workflow"].emit_priority(E, scope, roles, sys.stdout.buffer,
                                                   W["priority_roles"])
    B.put_report(scope / "emission-index.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "emit"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,
         "actual CPython3.12 -I -S -B workflow entry")
    values = setup(args.repository, args.input, args.input_sha256, args.scope)
    root, scope, W, B, custody, bodies, context, modules, base = values
    if args.mode == "emit":
        emit(root, scope, W, B, custody, bodies, modules)
        return 0
    result = run_workflow(*values)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return 0 if result["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
