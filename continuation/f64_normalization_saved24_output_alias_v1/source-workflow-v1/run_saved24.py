#!/usr/bin/env python3
"""Execute retained source recovery, exact Saved24 repair, and fresh native regression."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/f64_normalization_saved24_output_alias_v1/source-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")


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


def bootstrap(a):
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode, "actual isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 Linux native runner")
    root, retained, scope = (Path(getattr(a, key)) for key in ("repository", "retained_root", "scope"))
    for p in (root, retained, scope):
        require(p.is_absolute() and p.resolve(strict=True) == p and p.is_dir()
                and not any(x.is_symlink() for x in (p, *p.parents)), "canonical actual roots")
    require(root != retained and Path.cwd() == root, "separate current and fixed retained checkouts")
    context = {}
    for name in PUBLIC_FIELDS:
        v = os.environ.get(name)
        require(type(v) is str and v and "\0" not in v, "complete actual public job context")
        context[name] = v
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == "saved24-native"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current Saved24 job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".saved24-current" and retained == workspace / ".saved24-retained"
            and scope.parent == temporary and scope.name ==
            "heptatorch-saved24-alias-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"],
            "exact actual job paths")
    require(scope.is_relative_to(temporary) and not scope.is_relative_to(workspace),
            "fresh evidence outside checkouts")
    require(set(p.name for p in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh evidence scope before the controller")
    ip = Path(a.input)
    require(ip == root / PREFIX / "workflow-input.json", "fixed wrapper input path")
    ir = ip.read_bytes()
    require(hashlib.sha256(ir).hexdigest() == a.input_sha256, "caller-bound complete wrapper input")
    W = json.loads(ir)
    require(W["schema"] == "heptatorch.saved24-alias.actual-workflow-input.v1", "wrapper input schema")
    ap = W["repair_programs"]["apply"]
    ar = (root / ap["path"]).read_bytes()
    require(identity(ar) == {k: ap[k] for k in ("blob_sha", "bytes", "sha256")},
            "whole fixed repair implementation before import")
    A = module(ar, root / ap["path"], "_saved24_workflow_source")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(ip)), W), "strict whole wrapper input")
    files, compiled = {}, []
    for pin in W["files"]:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] >= 0, "typed exact dependency pin")
        path = A.relative(root, pin["path"])
        require(pin["path"] not in files, "unique complete dependency path")
        raw = custody.read(path, pin)
        files[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(len(files) == W["file_count"]
            and len(compiled) == W["python_count"], "complete declared checkout population")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed controller path")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "actual current detached checkout head")
    require(custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "fixed retained detached checkout head")
    R = A.decode(files[W["recovery_input"]["path"]])
    I = A.decode(files[W["repair_input"]["path"]])
    require(A.same(R["files"], W["recovery_program_files"])
            and A.same(I["programs"], W["repair_programs"])
            and A.same(I["fixed_dependencies"], W["repair_fixed_dependencies"]),
            "complete original recovery and repair dependency contracts")
    require(R["retained_commit"] == W["retained_commit"]
            and len(R["retained_files"]) == 68, "fixed versioned Git source carrier")
    for pin in R["retained_files"]:
        custody.read(A.relative(retained, pin["path"]), pin)
    sp = W["programs"]["outer"]
    S = module(files[sp["path"]], root / sp["path"], "_saved24_complete_outer_supervision")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS), "exact original ten public fields")
    require(S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8",
                LC_ALL="C.UTF-8", **context), "actual public context and BASE3 only")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable)
    return A, custody, S, root, retained, scope, W, R, I, context, executable, compiled


def stopped(A, custody, S, directory, argv, seconds, returned, allowed, empty_stderr=True):
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    require(A.same(value, returned) and value["argv"] == argv
            and type(value["timeout_seconds"]) is int and value["timeout_seconds"] == seconds,
            "complete original outer receipt and exact command")
    require(value["started"] is True and type(value["pid"]) is int and value["pid"] > 0
            and type(value["exit_code"]) is int and value["exit_code"] in allowed,
            "original outer start and permitted exit")
    require(value["stdout_EOF"] is True and value["stderr_EOF"] is True
            and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
            and not value.get("timed_out") and not value.get("execution_error")
            and value["cleanup_errors"] == [] and value["terminated_process_groups"] == []
            and value["running_descendants_after_cleanup"] == []
            and value["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
            "whole stopped tree, both EOFs, no cleanup defect")
    tracked = value["tracked_processes"]
    require(type(tracked) is list and len({r["pid"] for r in tracked}) == len(tracked)
            and any(r["pid"] == value["pid"] and type(r["start_ticks"]) is int
                    for r in tracked), "exact outer parent incarnation")
    table = S.process_table()
    for row in tracked:
        now = table.get(row["pid"])
        require(now is None or now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X"),
                "all owned exact PID/starttime descendants stopped")
    streams = {}
    for name in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + name),
                            dict(bytes=value[name + "_bytes"], sha256=value[name + "_sha256"]),
                            64 << 20)
        streams[name] = dict(path=str(directory / ("runner." + name)), **A.identity(data))
    if empty_stderr:
        require(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams, all_exact_incarnations_stopped=True)


def run_phase(A, custody, S, argv, directory, seconds, root, allowed):
    require(not directory.exists() and directory.parent.is_dir(), "fresh phase supervisor path")
    if seconds in (600, 2040):
        returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    else:
        require(seconds == 900, "original source recovery parent deadline")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    return stopped(A, custody, S, directory, argv, seconds, returned, allowed)


def read_json(A, custody, path, limit=64 << 20):
    raw = custody.read(path, limit=limit)
    return dict(fact=dict(path=str(path), **A.identity(raw)), value=A.decode(raw))


def readback(A, custody, S, root, scope, W, I, phases):
    rp = W["repair_programs"]["regression"]
    Q = module(custody.read(root / rp["path"], rp), root / rp["path"], "_saved24_complete_native_readback")
    repair = scope / "repair"
    native = scope / "native"
    C, candidate, client, expected_source, source_pin = Q.source_state(A, custody, root, I, repair)
    require(expected_source["parent_source"] == str(scope / "recovered" / "source70")
            and expected_source["parent_client14"] == str(scope / "recovered" / "hardsigmoid-client14"),
            "actual same-job recovered source and client roots")
    complete = read_json(A, custody, native / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.f64-normalization.saved24-output-alias.actual-regression.v1"
            and report["status"] in ("PASS_ORIGINAL24_COMPLETE_OWNER_AND_REPLAY",
                                    "FAIL_ORIGINAL24_COMPARISON_PRESERVED"),
            "complete original regression finished without hidden primary")
    passed = report["status"] == "PASS_ORIGINAL24_COMPLETE_OWNER_AND_REPLAY"
    require(report["original_saved24_passed"] is passed and report["full_pytorch_rewrite_complete"] is False
            and report["historical_qualification_transferred"] is False
            and report["original_failed_result_preserved"] is True,
            "actual regression scope and preserved failure authority")
    require(A.same(report["source_report"], source_pin)
            and A.same(report["source_summary"], expected_source["summary"]),
            "same-job complete source report")
    interpreter = str(Path(sys.executable).resolve(strict=True))
    compiler = scope / "recovered" / "toolchain" / "stack-module-compiler"
    linker = scope / "recovered" / "toolchain" / "stack-linker-session"
    _, expected_plan, _ = Q.controls(A, custody, root, I, native)
    plan_raw = custody.read(native / "PLAN.json", limit=1 << 20)
    require(plan_raw == A.encode(expected_plan), "whole original plan with only owner path rebound")
    plan_pin = dict(path=str(native / "PLAN.json"), **A.identity(plan_raw))
    require(A.same(plan_pin, report["plan"]), "original complete plan receipt")
    cold = []
    for index, label in enumerate(("cold-a", "cold-b")):
        value = Q.verify_cold(A, custody, C, candidate, native / label / "native", expected_source)
        old = report["cold_builds"][index]
        require(set(old) == set(value) | {"outer_original_supervisor"}
                and all(A.same(old[k], v) for k, v in value.items()),
                "complete original cold build result")
        original = old["outer_original_supervisor"]
        d = native / label / "supervisor"
        stored = A.decode(custody.read(d / "runner.json"))
        require(A.same(stored, original["value"]) and stored["timeout_seconds"] == 330,
                "original unchanged builder supervisor receipt")
        expected_argv = [interpreter, "-I", "-B", "-S", str(candidate / A.BUILDER),
                         "--manifest", str(candidate / A.MANIFEST), "--source-root",
                         str(candidate / A.SOURCE_ROOT), "--compiler", str(compiler),
                         "--linker", str(linker), "--output", str(native / label / "native")]
        inner = stopped(A, custody, S, d, expected_argv, 330, stored, {0})
        require(A.same(inner["receipt"], original["receipt"])
                and A.same(inner["complete_streams"], original["complete_streams"]),
                "all original builder stream identities")
        mirror = custody.read(d / "supervisor-mirror.stdout", limit=64 << 20)
        require(mirror == custody.read(d / "runner.stdout", limit=64 << 20),
                "complete original builder stdout mirror")
        cold.append(value)
    require(len(report["cold_builds"]) == 2 and report["two53_processes_executed"] is True
            and report["all56_products_identical_between_colds"] is True, "two complete cold builds")
    for name in cold[0]["products"]:
        left, right = cold[0]["products"][name], cold[1]["products"][name]
        require(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
                "all56 complete products equal between independent colds")
    actual = read_json(A, custody, native / "actual" / "REPORT.json", 16 << 20)
    comparison = read_json(A, custody, native / "COMPARISON.json", 16 << 20)
    ar, cr = actual["value"], comparison["value"]
    require(A.same(actual["fact"], report["actual"]) and A.same(comparison["fact"], report["comparison"]),
            "whole original native and comparison report identities")
    require(ar["backend"] == "native" and ar["observed"] == ar["native_sessions"]
            == len(ar["cases"]) == 24 and ar["native_imported_oracle_modules"] == [],
            "original24 observations without imported oracle modules")
    require([row["id"] for row in ar["cases"]] == I["original_case_ids"]
            and [row["id"] for row in cr["rows"]] == I["original_case_ids"],
            "entire original24 case order")
    require(cr["cases"] == len(cr["rows"]) == 24 and type(cr["passed"]) is int
            and all(type(r["passed"]) is bool for r in cr["rows"])
            and cr["passed"] == sum(r["passed"] for r in cr["rows"])
            and cr["passed"] == report["passed"] and passed is (cr["passed"] == 24),
            "original strict comparison results without tolerance changes")
    for row in ar["cases"]:
        require(row["status"] == "PASS_OBSERVATION" and row["audit"] is True
                and row["ownership"]["only_descriptor_pages_remain"] is True
                and row["replay"]["all_wire_bytes_equal"] is True,
                "all original Owner lifetime and complete fresh replay checks")
    require(A.same(cr["policy"], expected_plan["comparison_policy"]), "original complete comparison policy")
    commands = {
        "worker": [interpreter, "-I", "-B", "-S", str(root / rp["path"]), "launch-worker",
                   "--repository", str(root), "--input", str(root / W["repair_input"]["path"]),
                   "--input-sha256", W["repair_input"]["sha256"], "--repair", str(repair),
                   "--native", str(native / "cold-a" / "native" / "heptatorch"),
                   "--plan", plan_pin["path"], "--plan-sha256", plan_pin["sha256"],
                   "--worker-output", str(native / "actual")],
        "comparison": [interpreter, "-I", "-B", "-S", str(root / I["original_controls"]["compare"]["path"]),
                       "--reference", str(root / I["original_controls"]["reference"]["path"]),
                       "--native", str(native / "actual" / "REPORT.json"), "--plan", plan_pin["path"],
                       "--output", str(native / "COMPARISON.json")]
    }
    for role, seconds, exits in (("worker", 600, {0}), ("comparison", 60, {0 if passed else 1})):
        original = report["original_" + role + "_process"]
        directory = native / (role + "-supervisor")
        saved = A.decode(custody.read(directory / "runner.json"))
        checked = stopped(A, custody, S, directory, commands[role], seconds, saved, exits,
                          empty_stderr=(role == "comparison"))
        require(A.same(checked["receipt"], original["receipt"])
                and A.same(checked["value"], original["value"])
                and A.same(checked["complete_streams"], original["complete_streams"]),
                "original stopped worker/comparison complete process facts")
        require(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "original worker/comparison complete stdout mirror")
    require(phases["native"]["value"]["exit_code"] == (0 if passed else 1),
            "outer native exit and complete original comparison agree")
    require(A.same(Q.all_output_files(A, custody, native / "actual"), report["complete_actual_tree"]),
            "entire original actual output tree and all complete identities")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "fixed original custody path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "complete original byte and nine-field custody")
    require(report["all_bound_bytes_and_nine_fields_unchanged"] is True
            and report["all_bound_inputs_unchanged"] is True
            and report["all24_original_Owner_and_fresh_replay"] is True
            and report["original_worker_and_comparator_byte_unchanged"] is True
            and report["original_CPU_and_nan_policy_unchanged"] is True
            and report["reference_reexecuted"] is False, "all original retained regression guarantees")
    custody.stable()
    return dict(schema="heptatorch.saved24-alias.complete-stopped-native-readback.v1",
                status="PASS_COMPLETE_STOPPED_NATIVE_READBACK" if passed else "FAIL_ORIGINAL_COMPARISON_PRESERVED",
                original_regression_report=complete, original_native_report=actual,
                original_comparison_report=comparison, complete_cold_builds=cold,
                original_saved24_passed=passed, cases=24, passed=cr["passed"],
                fresh_native_processes=True, historical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "retained-root", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    A, custody, S, root, retained, scope, W, R, I, context, exe, compiled = bootstrap(a)
    report = dict(schema="heptatorch.saved24-alias.actual-workflow.v1", status="RUNNING",
                  actual_context=context, complete_compiled_python=compiled, phases={},
                  original_saved24_passed=False, historical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False)
    exit_code = 1
    try:
        recovery = W["recovery_programs"]["recover"]
        argv = [str(exe), "-I", "-S", "-B", str(root / recovery["path"]),
                "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
                "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
                "--output", str(scope / "recovered")]
        report["phases"]["recovery"] = run_phase(A, custody, S, argv, scope / "recovery-process", 900, root, {0})
        recovered = read_json(A, custody, scope / "recovered" / "report.json")
        rr = recovered["value"]
        require(rr["schema"] == "heptatorch.retained-r46.source-recovery.v1"
                and rr["status"] == "PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
                and rr["source70_count"] == 70 and rr["hardsigmoid_client14_count"] == 14
                and rr["retained_toolchain_count"] == 2 and rr["selected_file_count"] == 86
                and rr["actual_original_restore_executed"] is True
                and rr["actual_HIA_compilation"] is False and rr["actual_HIA_execution"] is False
                and rr["historical_numerical_qualification_transferred"] is False,
                "complete actual original source recovery only")
        for row in rr["selected_rows"]:
            fact = row["current_source_fact"]
            require(Path(fact["path"]).is_relative_to(scope / "recovered"), "actual recovery destination")
            custody.read(Path(fact["path"]), fact["identity"])
            require(A.same(custody.files[fact["path"]]["stat"], fact["physical"]),
                    "original recovery nine physical fields")
        require(len(rr["selected_rows"]) == 86, "all86 complete recovered files")
        report["complete_source_recovery"] = recovered
        argv = [str(exe), "-I", "-S", "-B", str(root / I["programs"]["apply"]["path"]),
                "--repository", str(root), "--input", str(root / W["repair_input"]["path"]),
                "--input-sha256", W["repair_input"]["sha256"],
                "--source", str(scope / "recovered" / "source70"),
                "--client", str(scope / "recovered" / "hardsigmoid-client14"),
                "--output", str(scope / "repair")]
        report["phases"]["apply"] = run_phase(A, custody, S, argv, scope / "apply-process", 600, root, {0})
        applied = read_json(A, custody, scope / "repair" / "REPORT.json", 4 << 20)
        require(applied["value"]["schema"] == A.SOURCE_SCHEMA
                and applied["value"]["status"] == A.SOURCE_STATUS
                and A.same(applied["value"]["authority"], A.AUTHORITY),
                "exact whole two-function repair with SOURCE-only authority")
        report["complete_source_application"] = applied
        argv = [str(exe), "-I", "-S", "-B", str(root / I["programs"]["regression"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["repair_input"]["path"]),
                "--input-sha256", W["repair_input"]["sha256"],
                "--repair", str(scope / "repair"),
                "--compiler", str(scope / "recovered" / "toolchain" / "stack-module-compiler"),
                "--linker", str(scope / "recovered" / "toolchain" / "stack-linker-session"),
                "--output", str(scope / "native")]
        report["phases"]["native"] = run_phase(A, custody, S, argv, scope / "native-process", 2040, root, {0, 1})
        complete = readback(A, custody, S, root, scope, W, I, report["phases"])
        pin = A.put(scope / "complete-stopped-readback.json", A.encode(complete))
        report["complete_stopped_native_readback"] = pin
        passed = complete["original_saved24_passed"]
        report.update(status="PASS_ACTUAL_SAVED24_REPAIR" if passed else "FAIL_ACTUAL_SAVED24_COMPARISON_PRESERVED",
                      original_saved24_passed=passed, cases=24, passed=complete["passed"],
                      two_fresh_cold_builds_complete=True, all24_original_Owner_and_fresh_replay=True)
        exit_code = 0 if passed else 1
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_SAVED24_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_SAVED24_CUSTODY_PRESERVED"
            report["original_saved24_passed"] = False
            exit_code = 1
        rp = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.saved24-alias.actual-workflow-summary.v1",
                       status=report["status"], report=rp, cases=report.get("cases"), passed=report.get("passed"),
                       original_saved24_passed=report["original_saved24_passed"],
                       historical_qualification_transferred=False, full_pytorch_rewrite_complete=False,
                       primary=report.get("primary"), retention_error=report.get("retention_error"))
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
