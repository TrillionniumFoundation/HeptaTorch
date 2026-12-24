#!/usr/bin/env python3
"""Execute original retained recovery, exact geometry SOURCE, and two complete fresh cold builds."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/source33_r45_geometry_postcondition_v1/instruction-count-v2/"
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
    source_mode = a.mode == "source"
    require(a.mode in ("source", "native") and os.uname().sysname == "Linux"
            and os.uname().machine == ("aarch64" if source_mode else "x86_64"),
            "actual declared ARM SOURCE or x86-64 native runner")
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
            and context["GITHUB_JOB"] == ("geometry-source" if source_mode else "geometry-native")
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current geometry job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    current_name = ".geometry-source-current" if source_mode else ".geometry-current"
    retained_name = ".geometry-source-retained" if source_mode else ".geometry-retained"
    scope_prefix = "heptatorch-source33-geometry-source-" if source_mode else "heptatorch-source33-geometry-"
    require(root == workspace / current_name and retained == workspace / retained_name
            and scope.parent == temporary and scope.name ==
            scope_prefix + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"],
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
    require(W["schema"] == "heptatorch.source33-r45-geometry.actual-workflow-input.v1", "wrapper input schema")
    ap = W["repair_programs"]["apply"]
    ar = (root / ap["path"]).read_bytes()
    require(identity(ar) == {k: ap[k] for k in ("blob_sha", "bytes", "sha256")},
            "whole fixed repair implementation before import")
    A = module(ar, root / ap["path"], "_geometry_workflow_source")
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
    S = module(files[sp["path"]], root / sp["path"], "_geometry_complete_outer_supervision")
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
    Q = module(custody.read(root / rp["path"], rp), root / rp["path"], "_geometry_complete_cold_readback")
    repair, native = scope / "repair", scope / "native"
    C, candidate, client, expected_source, source_pin = Q.source_state(A, custody, root, I, repair)
    require(expected_source["parent_source"] == str(scope / "recovered" / "source70")
            and expected_source["parent_client14"] == str(scope / "recovered" / "hardsigmoid-client14"),
            "actual same-job recovered source and client roots")
    complete = read_json(A, custody, native / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.source33-r45-geometry.actual-two-cold.v1"
            and report["status"] == "PASS_ACTUAL_GEOMETRY_TWO_COLD_BUILD_ONLY"
            and "error" not in report and "retention_error" not in report,
            "complete two-cold controller without hidden failure")
    require(report["actual_HIA_compilation"] is True
            and report["actual_native_application_executed"] is False
            and report["source33_original_four_regressions_complete"] is False
            and report["source33_original_four_regressions_status"] == "PENDING_EXACT_CURRENT_INPUTS"
            and report["native_numeric_qualification_granted"] is False
            and report["full_pytorch_rewrite_complete"] is False
            and report["historical_qualification_transferred"] is False
            and report["source_only_checks_are_not_runtime_qualification"] is True,
            "cold compilation scope and original four pending authority")
    require(A.same(report["source_report"], source_pin)
            and A.same(report["source_summary"], expected_source["summary"]),
            "same-job complete source application and GuardVM report")
    interpreter = str(Path(sys.executable).resolve(strict=True))
    require(report["actual_interpreter"]["path"] == interpreter
            and A.identity(custody.read(Path(interpreter), report["actual_interpreter"]))
            == {k: report["actual_interpreter"][k] for k in ("blob_sha", "bytes", "sha256")},
            "complete actual cold interpreter identity")
    compiler = scope / "recovered" / "toolchain" / "stack-module-compiler"
    linker = scope / "recovered" / "toolchain" / "stack-linker-session"
    require(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
            "exact two independent cold builds")
    cold = []
    for index, label in enumerate(("cold-a", "cold-b")):
        value = Q.verify_cold(A, custody, C, candidate, native / label / "native", expected_source)
        old = report["cold_builds"][index]
        require(set(old) == set(value) | {"outer_original_supervisor"}
                and all(A.same(old[k], v) for k, v in value.items()),
                "complete original cold build result")
        original = old["outer_original_supervisor"]
        directory = native / label / "supervisor"
        stored = A.decode(custody.read(directory / "runner.json"))
        require(A.same(stored, original["value"]) and stored["timeout_seconds"] == 330,
                "original unchanged builder supervisor receipt")
        argv = [interpreter, "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root",
                str(candidate / A.SOURCE_ROOT), "--compiler", str(compiler),
                "--linker", str(linker), "--output", str(native / label / "native")]
        checked = stopped(A, custody, S, directory, argv, 330, stored, {0})
        require(A.same(checked["receipt"], original["receipt"])
                and A.same(checked["complete_streams"], original["complete_streams"]),
                "all original builder complete stream identities")
        require(custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
                == custody.read(directory / "runner.stdout", limit=64 << 20),
                "complete original builder stdout mirror")
        cold.append(value)
    require(set(cold[0]["products"]) == set(cold[1]["products"]), "same complete56 product roster")
    for name in cold[0]["products"]:
        left, right = cold[0]["products"][name], cold[1]["products"][name]
        require(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
                "all56 complete product bytes equal between independent colds")
    require(A.same(cold[0]["stack"], cold[1]["stack"]), "complete stack analysis equality")
    require(A.same(report["observed_patched_native"], cold[0]["products"]["heptatorch"])
            and report["old_native_image_identity_used_as_acceptance"] is False,
            "new patched native identity is observed without old-image qualification")
    for key in ("two53_processes_executed", "all56_products_identical_between_colds",
                "all_bound_inputs_unchanged", "all14_original_limits_unchanged",
                "all51_unchanged_original_objects_exact_each",
                "all22154_external_relocations_exact_each", "all56_complete_products_read_each",
                "all_bound_bytes_and_nine_fields_unchanged"):
        require(report[key] is True, "complete cold invariant " + key)
    tree = report["complete_output_tree_before_terminal_report"]
    require(set(A.inventory(native)) == set(tree["files"]) | {"REPORT.json"},
            "complete actual output roster plus sole terminal report")
    total = 0
    for name, pin in tree["files"].items():
        require(pin["path"] == str(A.relative(native, name)), "complete build output pin path")
        raw = custody.read(Path(pin["path"]), pin, 64 << 20)
        total += len(raw)
    require(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
            and type(tree["bytes"]) is int and tree["bytes"] == total
            and tree["controller_budget_bytes"] == 1 << 30 and total <= 1 << 30
            and tree["controller_file_budget_bytes"] == 64 << 20,
            "complete original bounded output inventory")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "fixed original custody path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "complete original byte and nine-field custody")
    require(phases["native"]["value"]["exit_code"] == 0,
            "outer cold exit and complete two-cold result agree")
    custody.stable()
    return dict(schema="heptatorch.source33-r45-geometry.complete-stopped-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_GEOMETRY_COLD_READBACK_ONLY",
                original_cold_controller=complete, complete_cold_builds=cold,
                complete_actual_build_output_tree=tree, observed_patched_native=report["observed_patched_native"],
                actual_HIA_compilation=True, actual_native_application_executed=False,
                source33_original_four_regressions_complete=False,
                source33_original_four_regressions_status="PENDING_EXACT_CURRENT_INPUTS",
                native_numeric_qualification_granted=False,
                historical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--mode", choices=("source", "native"), required=True)
    for key in ("repository", "input", "input-sha256", "retained-root", "scope"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    A, custody, S, root, retained, scope, W, R, I, context, exe, compiled = bootstrap(a)
    report = dict(schema="heptatorch.source33-r45-geometry.actual-workflow.v1", status="RUNNING",
                  actual_context=context, execution_mode=a.mode, actual_machine=os.uname().machine,
                  complete_compiled_python=compiled, phases={},
                  actual_HIA_compilation=False, actual_native_application_executed=False,
                  source33_original_four_regressions_complete=False,
                  source33_original_four_regressions_status="PENDING_EXACT_CURRENT_INPUTS",
                  native_numeric_qualification_granted=False,
                  historical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    exit_code = 1
    try:
        recovery = W["recovery_programs"]["recover"]
        argv = [str(exe), "-I", "-S", "-B", str(root / recovery["path"]),
                "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
                "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
                "--output", str(scope / "recovered")]
        report["phases"]["recovery"] = run_phase(A, custody, S, argv, scope / "recovery-process", 2040, root, {0})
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
                "exact whole geometry application with SOURCE-only authority")
        gs = applied["value"]["complete_original_G_geometry_source"]
        require(gs["status"] == "PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY"
                and type(gs["rejection_control_count"]) is int and gs["rejection_control_count"] == 10
                and gs["native_compilation"] is False and gs["tensor_kernels_executed"] is False
                and gs["original_SOURCE33_qualification_transferred"] is False
                and applied["value"]["original_SOURCE33_four_failures_not_claimed_closed"] is True,
                "actual original GuardVM proof and all ten refusal controls without qualification transfer")
        report["complete_source_application"] = applied
        if a.mode == "source":
            rp = I["programs"]["regression"]
            Q = module(custody.read(root / rp["path"], rp), root / rp["path"],
                       "_geometry_complete_source_readback")
            _, candidate, client, expected, source_pin = Q.source_state(
                A, custody, root, I, scope / "repair")
            require(expected["parent_source"] == str(scope / "recovered" / "source70")
                    and expected["parent_client14"] == str(scope / "recovered" / "hardsigmoid-client14")
                    and A.same(source_pin, applied["fact"]),
                    "same-job complete stopped SOURCE and physical input binding")
            complete = dict(schema="heptatorch.source33-r45-geometry.complete-stopped-source-readback.v1",
                            status="PASS_COMPLETE_STOPPED_GEOMETRY_SOURCE_READBACK_ONLY",
                            complete_application=applied, complete_recomputed_source=expected,
                            actual_original_G_source_rechecked=True,
                            actual_HIA_compilation=False, actual_native_application_executed=False,
                            source33_original_four_regressions_complete=False,
                            native_numeric_qualification_granted=False,
                            historical_qualification_transferred=False,
                            full_pytorch_rewrite_complete=False)
            pin = A.put(scope / "complete-stopped-readback.json", A.encode(complete))
            report.update(status="PASS_ACTUAL_GEOMETRY_SOURCE_ONLY",
                          complete_stopped_source_readback=pin,
                          actual_original_G_source_rechecked=True)
        else:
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
            report["complete_stopped_cold_readback"] = pin
            report.update(status="PASS_ACTUAL_GEOMETRY_SOURCE_AND_TWO_COLD_ONLY",
                          actual_HIA_compilation=True, two_fresh_cold_builds_complete=True,
                          observed_patched_native=complete["observed_patched_native"])
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_GEOMETRY_WORKFLOW_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_GEOMETRY_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        rp = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.source33-r45-geometry.actual-workflow-summary.v1",
                       status=report["status"], report=rp, execution_mode=a.mode,
                       actual_HIA_compilation=report["actual_HIA_compilation"],
                       actual_native_application_executed=False,
                       source33_original_four_regressions_complete=False,
                       source33_original_four_regressions_status="PENDING_EXACT_CURRENT_INPUTS",
                       native_numeric_qualification_granted=False,
                       historical_qualification_transferred=False, full_pytorch_rewrite_complete=False,
                       primary=report.get("primary"), retention_error=report.get("retention_error"))
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
