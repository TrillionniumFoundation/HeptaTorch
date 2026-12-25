"""Build one profile, export its wheel, install offline, and run three public examples.

Original build/read, base installation, export and public numerical programs are
fixed dependencies. Relocated package execution is recorded independently.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "tools/current_operator_wheel_v1/"
PROFILE = "operator-inputs-gc-775ed"
JOB = "operator-wheel"
CURRENT = ".operator-profile-current"
RETAINED = ".operator-profile-retained"
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS")
PHASES = ("python-source", "build", "read", "install", "functional",
          "export", "venv", "offline-pip", "inspect", "wheel-functional", "wheel-read")
CAPS = (300, 4200, 600, 600, 600, 1200, 300, 600, 600, 600, 600)
STATUS = "PASS_ACTUAL_OFFLINE_WHEEL_AND_THREE_PUBLIC_EXAMPLES"
SCHEMA = "heptatorch.operator775.offline-wheel.actual-workflow.v1"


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
    need(input_path == repository / PREFIX / "workflow-input.json", "exact wheel workflow input")
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "whole wheel workflow input SHA256")
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.operator775.offline-wheel.workflow-input.v1"
         and W["profile"] == PROFILE and W["job"] == JOB, "explicit installed-wheel workflow")
    bp = W["programs"]["build"]
    body = (repository / bp["path"]).read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    need(actual == {key: bp[key] for key in actual}, "whole original builder bootstrap")
    B = load_program(body, repository / bp["path"], "_operator_wheel_profile_build")
    custody = B.Custody()
    custody.read(input_path, B.identity(raw), 1 << 20)
    rows = W["files"]
    need(type(rows) is list and [p["path"] for p in rows] == sorted({p["path"] for p in rows})
         and len(rows) == W["file_count"]
         and sum(p["bytes"] for p in rows) == W["full_file_bytes"]
         and sum(p["path"].endswith(".py") for p in rows) == W["python_count"],
         "complete unique fixed wheel runtime census")
    bodies = {pin["path"]: B.read_fixed(repository, custody, pin) for pin in rows}
    for pin in list(W["programs"].values()) + list(W["inputs"].values()):
        need(pin["path"] in bodies and B.identity(bodies[pin["path"]]) == {
            key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "every fixed role in the complete runtime closure")
    context = {key: os.environ[key] for key in FIELDS}
    need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == JOB
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["RUNNER_OS"] == "Linux" and Path.cwd() == repository
         and repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT
         and scope == Path(context["GITHUB_WORKSPACE"]) /
             ("operator-wheel-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
         "real current wheel job checkout and run-attempt output")
    need(B.decode(custody.read(scope / "current-job.json", limit=1 << 20)) == context,
         "same real preflight job context")
    own = W["programs"]["workflow"]
    need(Path(__file__).resolve(strict=True) == repository / own["path"]
         and own["path"] == PREFIX + "workflow.py", "actual new fixed wheel controller")
    modules = {}
    for role in ("base_workflow", "supervisor"):
        pin = W["programs"][role]
        modules[role] = load_program(bodies[pin["path"]], repository / pin["path"],
                                    "_operator_wheel_fixed_" + role)
    base = B.decode(bodies[W["inputs"]["base_workflow"]["path"]])
    indexed = {pin["path"]: pin for pin in rows}
    for pin in base["files"]:
        need(pin["path"] in indexed and B.same(indexed[pin["path"]], pin),
             "every original base runtime file preserved unchanged")
    BW = modules["base_workflow"]
    need(base["phase_seconds"] == dict(zip(BW.PHASES, BW.CAPS))
         and BW.PHASES == PHASES[:5] and BW.CAPS == CAPS[:5]
         and BW.PROFILE == PROFILE and BW.CURRENT == CURRENT and BW.RETAINED == RETAINED,
         "original five base phases and their real filesystem layout")
    need(W["phase_seconds"] == dict(zip(PHASES, CAPS))
         and W["serial_phase_seconds"] == sum(CAPS) == 10200,
         "fixed original and additional wheel phase budgets")
    need(B.same(base["retained_files"], W["retained_files"])
         and base["retained_commit"] == W["retained_commit"]
         and base["retained_tree"] == W["retained_tree"], "one original retained checkout")
    for role in ("build", "supervisor", "emitter_original", "installer", "python_source", "functional"):
        need(B.same(base["programs"][role], W["programs"][role]),
             "unchanged original source build install supervision and finite base examples")
    custody.stable()
    return repository, scope, W, B, custody, bodies, context, modules, base


def report_pin(whole):
    return {key: whole[key] for key in ("path", "blob_sha", "bytes", "sha256")}


def venv_interpreter(scope):
    path = scope / "wheel-venv/bin/python3.12"
    need(path.resolve(strict=True) == path and path.is_file(), "actual copied venv interpreter")
    return str(path)


def phase_command(root, scope, W, base, BW, label, interpreter, previous):
    if label in BW.PHASES:
        return BW.phase_command(root, scope, base, label, interpreter)
    if label == "export":
        return [interpreter, "-I", "-S", "-B",
            str(root / W["programs"]["wheel_exporter"]["path"]),
            "--base-installation", str(scope / "installation"),
            "--repository", str(root), "--output", str(scope / "wheel-export")]
    if label == "venv":
        need(not (scope / "wheel-venv").exists() and not (scope / "wheel-venv").is_symlink(),
             "fresh independent virtual environment")
        return [interpreter, "-I", "-B", "-m", "venv", "--copies", str(scope / "wheel-venv")]
    python = venv_interpreter(scope)
    if label == "offline-pip":
        wheel = previous["export"]["evidence"]["export"]["value"]["wheel"]
        return [python, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check",
                "--no-cache-dir", "install", "--no-index", "--no-deps", "--no-compile",
                "--report", str(scope / "pip-install.json"), wheel["path"]]
    if label in ("inspect", "wheel-read"):
        exported = previous["export"]["evidence"]["export"]
        pip = previous["offline-pip"]["evidence"]["pip_report"]
        return [python, "-I", "-B", str(root / W["programs"]["wheel_inspector"]["path"]),
                "--venv", str(scope / "wheel-venv"),
                "--export-report", exported["path"], "--export-sha256", exported["sha256"],
                "--pip-report", pip["path"], "--pip-sha256", pip["sha256"],
                "--output", str(scope / ("wheel-inspection" if label == "inspect" else "wheel-readback"))]
    need(label == "wheel-functional", "only the supplied installed-wheel three-case program")
    site = previous["inspect"]["stdout"]["installation"]
    return [python, "-I", "-B", str(root / W["programs"]["wheel_functional"]["path"]),
            "--installation", site, "--output", str(scope / "wheel-functional")]


def check_phase(root, B, custody, scope, label, stdout, previous, modules):
    BW = modules["base_workflow"]
    if label in BW.PHASES:
        return BW.check_phase(B, custody, scope, label, stdout, previous)
    if label == "export":
        whole = BW.complete_json(B, custody, scope / "wheel-export/EXPORT.json")
        value = whole["value"]
        need(B.same(stdout, dict(status="PASS_COMPLETE_OPERATOR775_WHEEL_EXPORT_ONLY",
                  wheel=value["wheel"], report=report_pin(whole),
                  actual_wheel_installation=False, full_PyTorch_qualification=False))
             and value["schema"] == "heptatorch.operator775.portable-wheel-export.v1"
             and value["status"] == stdout["status"] and value["source_profile"] == PROFILE
             and value["tag"] == "cp312-none-linux_x86_64" and len(value["members"]) == 25
             and value["original_complete_reader_called_before_and_after"] is True
             and value["actual_wheel_installation"] is False
             and value["actual_relocated_native_execution"] is False,
             "whole original export result and before/after full profile reader contract")
        original = previous["read"]["stdout"]["binary"]
        need(B.same(value["binary"], {key: original[key] for key in ("blob_sha", "bytes", "sha256")})
             and value["source_runtime"] == B.EXPECTED_RUNTIME
             and value["qualification"]["native_numeric_qualification"] is False
             and value["qualification"]["full_PyTorch_qualification"] is False
             and B.same(value["qualification"]["original_profile_qualification"], B.QUALIFICATION),
             "original verified build bytes without numerical qualification transfer")
        readback = BW.complete_json(B, custody, scope / "installation/install-readback.json")
        need(value["origin_readback"] ==
             {key: readback[key] for key in ("blob_sha", "bytes", "sha256")},
             "complete packaged origin is the original full install readback")
        wheel = Path(value["wheel"]["path"])
        version = "0.1.0+gc775ed." + original["sha256"][:16]
        need(wheel == scope / "wheel-export" /
             ("heptatorch_operator775-" + version + "-cp312-none-linux_x86_64.whl"),
             "exact single local wheel destination")
        custody.read(wheel, value["wheel"], 128 << 20)
        return dict(export=whole, source_install_readback=report_pin(readback))
    if label == "venv":
        python = Path(venv_interpreter(scope))
        config = custody.read(scope / "wheel-venv/pyvenv.cfg", limit=1 << 20)
        need(b"include-system-site-packages = false" in config,
             "new venv excludes system packages")
        return dict(interpreter=dict(path=str(python),
                       **B.identity(custody.read(python, limit=32 << 20))),
                    configuration=dict(path=str(scope / "wheel-venv/pyvenv.cfg"),
                                       **B.identity(config)))
    if label == "offline-pip":
        whole = BW.complete_json(B, custody, scope / "pip-install.json")
        value = whole["value"]
        expected = previous["export"]["evidence"]["export"]["value"]
        need(value["version"] == "1" and len(value["install"]) == 1,
             "actual offline pip report records one distribution")
        row = value["install"][0]
        need(row["requested"] is True and row["is_direct"] is True
             and row["download_info"]["url"] == Path(expected["wheel"]["path"]).as_uri()
             and row["download_info"]["archive_info"]["hashes"]["sha256"] ==
                 expected["wheel"]["sha256"]
             and row["metadata"]["name"].lower().replace("_", "-") == "heptatorch-operator775",
             "the original local exported wheel was the only requested installation")
        return dict(pip_report=whole)
    if label in ("inspect", "wheel-read"):
        directory = "wheel-inspection" if label == "inspect" else "wheel-readback"
        whole = BW.complete_json(B, custody, scope / directory / "INSPECTION.json")
        value = whole["value"]
        need(B.same(stdout, dict(status="PASS_COMPLETE_OFFLINE_INSTALLED_OPERATOR775_WHEEL",
                 installation=value["installation"], binary=value["public_bundle_readback"]["binary"],
                 report=report_pin(whole)))
             and value["schema"] == "heptatorch.operator775.offline-wheel-installation-readback.v1"
             and value["status"] == stdout["status"] and value["profile"] == PROFILE
             and value["venv"] == str(scope / "wheel-venv")
             and value["imported_from_fresh_venv"] is True
             and value["actual_wheel_installation"] is True
             and value["actual_native_processes_started"] == 0
             and value["actual_Torch_execution"] is False
             and value["full_PyTorch_qualification"] is False
             and value["native_numeric_qualification"] is False
             and value["historical_qualification_transferred"] is False,
             "whole installed public content reader under the actual new interpreter")
        original = previous["read"]["stdout"]["binary"]
        binary = value["public_bundle_readback"]["binary"]
        site = Path(value["installation"])
        need(site.is_relative_to(scope / "wheel-venv")
             and Path(binary["path"]) == site / "heptatorch_bundled/bin/heptatorch"
             and B.same({key: binary[key] for key in ("blob_sha", "bytes", "sha256")},
                        {key: original[key] for key in ("blob_sha", "bytes", "sha256")}),
             "relocated executable bytes are the same actual built image")
        need(value["export_report"] == report_pin(previous["export"]["evidence"]["export"])
             and B.same(value["pip_report"], previous["offline-pip"]["evidence"]["pip_report"]),
             "installed readback binds complete original export and actual offline pip receipt")
        if label == "wheel-read":
            earlier = previous["inspect"]["evidence"]
            need(B.same(value, earlier["value"])
                 and {key: whole[key] for key in ("blob_sha", "bytes", "sha256")} ==
                     {key: earlier[key] for key in ("blob_sha", "bytes", "sha256")},
                 "fresh stopped reader reproduces all installed bytes and metadata after functional execution")
        return whole
    need(label == "wheel-functional", "only the original adapted three-case result")
    whole = BW.complete_json(B, custody, scope / "wheel-functional/functional-report.json")
    value = whole["value"]
    expected_binary = previous["inspect"]["stdout"]["binary"]
    need(stdout == dict(status="PASS_BUNDLED_PROFILE_FUNCTIONAL_SMOKE", cases=3,
                        report={key: whole[key] for key in ("bytes", "sha256")})
         and value["schema"] == "heptatorch.bundled-operator-profile.functional-smoke.v1"
         and value["status"] == stdout["status"] and value["passed_cases"] == 3
         and value["native_processes_observed"] == 3 and len(value["cases"]) == 3
         and value["installation"] == previous["inspect"]["stdout"]["installation"]
         and value["complete_trace_readback"] is True
         and value["profile_context_closed_normally"] is True
         and value["original_profile_qualification_unchanged"] is True
         and value["actual_Torch_execution"] is False
         and value["full_PyTorch_qualification"] is False
         and value["new_protocol_test_cases"] is False
         and value["new_memory_stress_cases"] is False
         and B.same(value["profile_binary"], expected_binary),
         "all three unchanged public examples execute the actual installed wheel")
    prior_cases = previous["functional"]["evidence"]["value"]["cases"]
    need(len(prior_cases) == 3
         and value["expected_case_names"] == [case["name"] for case in prior_cases],
         "same original finite examples before and after packaging")
    for ordinal, case in enumerate(value["cases"]):
        need(case["status"] == "PASS" and case["error"] is None
             and case["retention_errors"] == []
             and all(result is True for result in case["checks"].values())
             and all(result is True for result in case["transport"]["checks"].values())
             and B.same(case["expected"], prior_cases[ordinal]["expected"])
             and B.same(case["observed"], prior_cases[ordinal]["observed"]),
             "each complete packaged example preserves the original exact values and transport checks")
        path = scope / "wheel-functional" / case["name"] / "case.json"
        raw = custody.read(path, limit=64 << 20)
        saved = B.decode(raw)
        need(B.same(case["complete_case_report"], dict(path=str(path),
                bytes=len(raw), sha256=B.identity(raw)["sha256"]))
             and B.same(saved, {key: item for key, item in case.items() if key != "complete_case_report"}),
             "whole original per-case result unchanged after its report was written")
        transport = saved["transport"]
        trace = path.parent / "native"
        original_transport = custody.read(trace / "transport.json", limit=64 << 20)
        need(B.same(transport["original_report"], B.decode(original_transport)),
             "full original stopped transport report")
        for name, pin in transport["complete_trace_files"].items():
            body = custody.read(trace / name, limit=64 << 20)
            need(pin == dict(bytes=len(body), sha256=B.identity(body)["sha256"]),
                 "whole original stopped trace and stream bytes")
    return whole


def failure_originals(B, scope, active):
    custody = B.Custody()
    paths = ["profile/PROFILE.json", "profile/CLI-FAILURE.json",
        "functional/functional-report.json", "wheel-export/EXPORT.json", "wheel-export/FAILURE.json",
        "pip-install.json", "wheel-inspection/INSPECTION.json", "wheel-inspection/FAILURE.json",
        "wheel-functional/functional-report.json", "wheel-readback/INSPECTION.json",
        "wheel-readback/FAILURE.json"]
    if active is not None:
        paths.extend("stages/" + active + "/" + name for name in
                     ("runner.json", "runner.stdout", "runner.stderr", "supervisor-mirror.stdout"))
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
                row["original_fields"] = {key: value[key] for key in
                    ("schema", "status", "error", "primary_failure", "primary_error",
                     "retention_error", "retention_errors", "exit_code", "execution_error",
                     "timed_out", "started", "stdout_EOF", "stderr_EOF", "cleanup_errors",
                     "passed_cases", "native_processes_observed", "complete_trace_readback")
                    if key in value}
            elif relative.endswith("runner.stderr"):
                row["complete_original_text"] = raw.decode("utf-8", errors="replace")
            originals.append(row)
        except BaseException as error:
            failures.append(dict(path=str(path), type=type(error).__name__, message=str(error)))
    return dict(schema="heptatorch.operator775.offline-wheel.failure-originals.v1",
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
    need(preflight["value"]["status"] == "PASS_ACTUAL_COMPLETE_OPERATOR_WHEEL_PREFLIGHT"
         and preflight["value"]["files"] == W["file_count"]
         and preflight["value"]["compiled_python"] == W["python_count"]
         and preflight["value"]["full_file_bytes"] == W["full_file_bytes"],
         "actual whole-input Python compilation precedes all project stages")
    report = dict(schema=SCHEMA, status="RUNNING", profile=PROFILE,
        current_job=context, repository=str(root), scope=str(scope),
        input=dict(path=str(root / PREFIX / "workflow-input.json"),
                   **B.identity(custody.read(root / PREFIX / "workflow-input.json"))),
        preflight=report_pin(preflight), phases=[], primary_failure=None, retention_errors=[],
        actual_HIA_compilation=False, base_public_examples_complete=False,
        actual_wheel_export=False, actual_wheel_installation=False,
        actual_relocated_native_processes=0, relocated_three_examples_complete=False,
        actual_Torch=False, full_PyTorch_qualification=False,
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
            elif label == "export":
                report["actual_wheel_export"] = None
            elif label == "offline-pip":
                report["actual_wheel_installation"] = None
            elif label == "wheel-functional":
                report["actual_relocated_native_processes"] = None
            argv = phase_command(root, scope, W, base, BW, label, interpreter, previous)
            row = dict(label=label, seconds=seconds, argv=argv, status="RUNNING")
            report["phases"].append(row)
            directory = scope / "stages" / label
            row["terminal"] = BW.run_phase(B, custody, S, argv, directory, seconds, root)
            stdout_raw = custody.read(directory / "runner.stdout", limit=64 << 20)
            stdout = None if label in ("venv", "offline-pip") else B.decode(stdout_raw)
            evidence = check_phase(root, B, custody, scope, label, stdout, previous, modules)
            row.update(status="PASS", stdout=stdout, evidence=evidence)
            previous[label] = row
            if label == "build":
                report["actual_HIA_compilation"] = True
            elif label == "functional":
                report["base_public_examples_complete"] = True
            elif label == "export":
                report["actual_wheel_export"] = True
            elif label == "inspect":
                report["actual_wheel_installation"] = True
            elif label == "wheel-functional":
                report["actual_relocated_native_processes"] = 3
                report["relocated_three_examples_complete"] = True
        need([row["label"] for row in report["phases"]] == list(PHASES)
             and all(row["status"] == "PASS" for row in report["phases"]),
             "one source build and the complete fixed offline wheel workflow")
        report["complete_final_process_readback"] = verify_stopped_phases(
            B, custody, modules, scope, report["phases"])
        custody.stable()
        report["status"] = STATUS
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_OFFLINE_WHEEL_PRESERVED", failed_phase=active,
            primary_failure=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
        if report["phases"] and report["phases"][-1]["status"] == "RUNNING":
            report["phases"][-1]["status"] = "FAIL"
    finally:
        try:
            if report["status"] != STATUS:
                originals = failure_originals(B, scope, active)
                B.put_report(scope / "failure-originals.json", originals)
                report["failure_originals"] = report_pin(
                    BW.complete_json(B, B.Custody(), scope / "failure-originals.json"))
                path = scope / "wheel-functional/functional-report.json"
                if path.exists():
                    saved = B.decode(B.Custody().read(path, limit=64 << 20))
                    need(saved["schema"] == "heptatorch.bundled-operator-profile.functional-smoke.v1"
                         and saved["profile"] == PROFILE
                         and type(saved["native_processes_observed"]) is int
                         and 0 <= saved["native_processes_observed"] <= 3,
                         "whole original finite worker for actual process observations")
                    report["actual_relocated_native_processes"] = saved["native_processes_observed"]
        except BaseException as error:
            report["retention_errors"].append(dict(type=type(error).__name__, message=str(error),
                                                   traceback=traceback.format_exc()))
            report["status"] = "FAIL_ACTUAL_OFFLINE_WHEEL_PRESERVED"
            if report["primary_failure"] is None:
                report["primary_failure"] = report["retention_errors"][-1]
        B.put_report(scope / "workflow-report.json", report)
        summary = dict(schema="heptatorch.operator775.offline-wheel.workflow-summary.v1",
            status=report["status"], profile=PROFILE,
            phases=[dict(label=row["label"], status=row["status"]) for row in report["phases"]],
            primary_failure=report["primary_failure"], retention_errors=report["retention_errors"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_wheel_export=report["actual_wheel_export"],
            actual_wheel_installation=report["actual_wheel_installation"],
            actual_relocated_native_processes=report["actual_relocated_native_processes"],
            relocated_three_examples_complete=report["relocated_three_examples_complete"],
            actual_Torch=False, full_PyTorch_qualification=False,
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
    E = load_program(bodies[pin["path"]], root / pin["path"], "_wheel_original_emitter")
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
