#!/usr/bin/env python3
"""Run one bounded profile of the complete original verifier after unchanged same-job SOURCE."""
import argparse
import hashlib
import json
import marshal
import os
from pathlib import Path
import signal
import sys
import traceback
import types

PREFIX = "continuation/joint_verifier_profile_v1/"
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
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0 and os.uname().sysname == "Linux"
            and os.uname().machine == "aarch64", "actual unchanged isolated ARM CPython3.12")
    root, scope = Path(args.repository), Path(args.scope)
    require(root.is_absolute() and root.resolve(strict=True) == root and Path.cwd() == root
            and scope.is_absolute() and scope.resolve(strict=True) == scope, "actual canonical roots")
    public = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    require(all(type(v) is str and v and "\0" not in v for v in public.values())
            and public["GITHUB_ACTIONS"] == "true"
            and public["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and public["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
            and public["GITHUB_JOB"] == "joint-source", "exact same-job public context")
    require(root == Path(public["GITHUB_WORKSPACE"]) / ".joint-repairs-current"
            and scope.parent == Path(public["RUNNER_TEMP"])
            and scope.name == "heptatorch-joint-repairs-source-" + public["GITHUB_RUN_ID"] + "-" + public["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(Path(public["GITHUB_WORKSPACE"])), "unchanged original source scope")
    ip = Path(args.input)
    require(ip == root / PREFIX / "workflow-input.json", "fixed comparison workflow input")
    raw = ip.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "whole input SHA256")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.joint-verifier-profile.workflow-input.v1"
            and W["workflow_name"] == public["GITHUB_WORKFLOW"]
            and W["profile_seconds"] == 2040, "fixed source comparison contract and deadline")
    pin = W["programs"]["original_apply"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}, "fixed original utilities")
    A = module(body, root / pin["path"], "local_cache_source_utilities")
    custody = A.Custody()
    A.no_links(root)
    A.no_links(scope)
    require(A.same(A.decode(custody.read(ip)), W), "strict whole workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(set(pin) == {"path", "blob_sha", "bytes", "sha256"} and pin["path"] not in files,
                "unique complete source pin")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = data
        if pin["path"].endswith(".py"):
            compile(data, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(list(files) == sorted(files) and len(files) == W["file_count"]
            and len(compiled) == W["python_count"] and sum(map(len, files.values())) == W["full_file_bytes"],
            "complete workflow input population")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"], "fixed current runner")
    require(custody.read(root / ".git/HEAD") == (public["GITHUB_SHA"] + "\n").encode(),
            "exact current detached SHA")
    require(custody.read(root / W["workflow_path"]) ==
            W["workflow_template"].replace("@COST_WORKFLOW_SHA256@", args.input_sha256).encode(),
            "complete actual workflow template")
    JW = A.decode(files[W["original_workflow_input"]["path"]])
    CI = A.decode(files[W["profile_input"]["path"]])
    pins = {p["path"]: p for p in W["files"]}
    for original in (JW["files"], CI["files"]):
        require(all(A.same(pins.get(p["path"]), p) for p in original), "both full independent input closures")
    require(CI["file_count"] == 110 and CI["python_count"] == 53
            and A.same(CI["source_input"], JW["core_input"])
            and A.same(CI["programs"]["original_apply"], JW["core_program"])
            and A.same(JW["deadlines_seconds"], {"recovery": 2040, "apply": 600}),
            "unchanged original source and exact comparison programs")
    for pin in W["programs"].values():
        require(A.same(pins.get(pin["path"]), pin), "same complete program identity")
    J = module(files[W["programs"]["original_runner"]["path"]],
               root / W["programs"]["original_runner"]["path"], "unchanged_source_parent")
    R = module(files[W["programs"]["phase_reader"]["path"]],
               root / W["programs"]["phase_reader"]["path"], "unchanged_stopped_reader")
    S = module(files[W["programs"]["outer"]["path"]],
               root / W["programs"]["outer"]["path"], "unchanged_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **public),
            "original BASE3 plus exact ten public fields")
    exe = Path(sys.executable).resolve(strict=True)
    custody.read(exe, limit=32 << 20)
    return A, custody, J, R, S, root, scope, W, JW, CI, public, exe, compiled


def source_admission(A, custody, R, S, root, scope, W, JW, public, exe):
    whole = R.read_json(A, custody, scope / "workflow-report.json")
    saved = whole["value"]
    require(saved["schema"] == "heptatorch.current-core.joint-repairs.actual-arm-source.v1"
            and saved["status"] == "PASS_ACTUAL_ARM_FOUR_REPAIR_SOURCE70_ONLY"
            and saved["complete_same_job_SOURCE"] is True and saved["actual_CPython_SOURCE"] is True
            and not saved.get("primary") and not saved.get("retention_error"),
            "this job's complete original successful SOURCE controller")
    require(all(saved[key] is False for key in ("actual_HIA_compilation", "actual_HIA_execution", "actual_Torch",
                "physical_relocation_verification", "native_numeric_qualification", "full_PyTorch_qualification"))
            and A.same(saved["actual_context"], public)
            and A.same(A.decode(custody.read(scope / "current-job.json", saved["context_record"])), public),
            "actual current context and no native grant")
    retained = Path(public["GITHUB_WORKSPACE"]) / ".joint-repairs-retained"
    require(custody.read(retained / ".git/HEAD") == (JW["retained_commit"] + "\n").encode(),
            "same immutable retained checkout")
    commands = {
        "recovery": [str(exe), "-I", "-S", "-B", str(root / JW["recovery_programs"]["recover"]["path"]),
                     "--repository", str(root), "--input", str(root / JW["recovery_input"]["path"]),
                     "--input-sha256", JW["recovery_input"]["sha256"], "--retained-root", str(retained),
                     "--output", str(scope / "recovered")],
        "apply": [str(exe), "-I", "-S", "-B", str(root / JW["core_program"]["path"]),
                  "--repository", str(root), "--input", str(root / JW["core_input"]["path"]),
                  "--input-sha256", JW["core_input"]["sha256"], "--source", str(scope / "recovered/source70"),
                  "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]}
    require(set(saved["phases"]) == set(saved["phase_intents"]) == set(commands), "both original source phases")
    receipts = {}
    for name, argv in commands.items():
        seconds = JW["deadlines_seconds"][name]
        location = scope / (name + "-process")
        require(A.same(saved["phase_intents"][name], dict(argv=argv, seconds=seconds, directory=str(location))),
                "exact original phase intent")
        stopped = R.stopped(A, custody, S, location, argv, seconds, saved["phases"][name]["value"], {0})
        require(A.same(stopped, saved["phases"][name]), "complete original stopped process and both streams")
        receipts[name] = stopped["receipt"]
    proof = R.read_json(A, custody, scope / "complete-source-readback.json")
    require(A.same(saved["complete_source_readback"], proof["fact"])
            and proof["value"]["status"] == "PASS_COMPLETE_FOUR_REPAIR_SOURCE_STOPPED_READBACK_ONLY",
            "entire original SOURCE readback file")
    source = R.read_json(A, custody, scope / "repair/REPORT.json", limit=4 << 20)
    require(source["value"]["schema"] == A.SOURCE_SCHEMA and source["value"]["status"] == A.SOURCE_STATUS
            and A.same(proof["value"]["original_report"], source),
            "original complete SOURCE report and saved whole reader value")
    stop = R.read_json(A, custody, scope / "complete-stopped-source-readback.json")
    require(A.same(stop["fact"], saved["complete_stopped_SOURCE"])
            and A.same(stop["value"]["complete_source_readback"], proof["fact"]),
            "entire original final stopped-source record")
    return dict(workflow_report=whole["fact"], source_report=source["fact"],
                source_readback=proof["fact"], stopped_source_record=stop["fact"],
                complete_original_phase_receipts=receipts, actual_context=public)



def read_profile(A, custody, R, root, scope, W, CI):
    directory = scope / "verifier-profile/profile"
    original = R.read_json(A, custody, directory / "REPORT.json", limit=4 << 20)
    report = original["value"]
    require(report["schema"] == "heptatorch.joint-verifier-profile.complete-source.v1"
            and report["status"] == "PASS_COMPLETE_ORIGINAL_VERIFIER_PROFILE_SOURCE_ONLY"
            and report["actual_CPython_SOURCE"] is True
            and not report.get("primary") and not report.get("retention_error"),
            "complete successful original verifier profile")
    require(report["complete_original_verifier_calls"] == 1
            and report["complete_original_verifier_returned"] is True
            and report["full_original_SOURCE_report_equal"] is True
            and report["all_original_input_bytes_and_nine_fields_unchanged"] is True
            and report["timing_includes_profiler_and_read_observer_overhead"] is True
            and all(report[key] is False for key in ("actual_HIA", "actual_Torch", "native_compilation",
                "native_qualification", "full_PyTorch_qualification", "physical_reads_omitted",
                "family_controls_omitted", "measured_speedup_claim")),
            "one complete original verification without a reduced gate or numeric grant")
    require(A.same(report["profiled_program"], CI["programs"]["original_apply"]),
            "exact unchanged original executable library")
    source = R.read_json(A, custody, scope / "repair/REPORT.json", limit=4 << 20)
    require(A.same(report["complete_original_SOURCE_report"], source["fact"]),
            "whole actual original SOURCE producer")
    expected = {key: value for key, value in source["value"].items()
                if key not in ("complete_input_custody", "all_input_bytes_and_nine_fields_unchanged")}
    verifier_raw = custody.read(directory / "original-verifier-report.json",
                                report["complete_verifier_report"], 4 << 20)
    require(A.same(A.decode(verifier_raw), expected)
            and A.same(identity(verifier_raw), report["whole_original_verifier_report_identity"])
            and A.same(report["complete_five_family_control_reports"],
                {name: identity(A.encode(value))
                 for name, value in expected["complete_original_SOURCE_controls"].items()})
            and set(expected["complete_original_SOURCE_controls"]) ==
                {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"},
            "every original result and all five complete control reports")
    profiler_pin = CI["programs"]["controls"]
    profiler_raw = custody.read(root / profiler_pin["path"], profiler_pin, 1 << 20)
    P = module(profiler_raw, root / profiler_pin["path"], "fixed_complete_profile_reader")
    binary = custody.read(directory / "profile.pstats", report["complete_binary_profile"], 64 << 20)
    rows = P.statistics_rows(marshal.loads(binary))
    stats_raw = custody.read(directory / "complete-statistics.json", report["complete_statistics"], 64 << 20)
    stats = A.decode(stats_raw)
    require(stats["schema"] == "heptatorch.joint-verifier-profile.complete-statistics.v1"
            and stats["status"] == "RECORDED_COMPLETE_ORIGINAL_VERIFIER_CALL_PROFILE"
            and A.same(stats["complete_functions"], rows)
            and stats["complete_function_count"] == len(rows)
            and stats["complete_caller_edge_count"] == sum(len(row["callers"]) for row in rows)
            and stats["complete_original_verifier_calls"] == 1
            and stats["complete_original_verifier_returned"] is True
            and stats["timing_includes_profiler_and_read_observer_overhead"] is True
            and A.same(stats["profiled_program"], CI["programs"]["original_apply"])
            and all(stats[key] is False for key in ("actual_HIA", "actual_Torch", "native_qualification")),
            "all binary profile functions, counters and caller edges equal the complete JSON profile")
    target = {"filename": str(root / W["programs"]["original_apply"]["path"]),
              "line": A.verify_candidate.__code__.co_firstlineno, "name": "verify_candidate"}
    matching = [row for row in rows if row["function"] == target]
    require(A.same(stats["verifier"], target) and len(matching) == 1
            and matching[0]["primitive_calls"] == matching[0]["total_calls"] == 1,
            "exactly one complete original verification invocation")
    require(stats["total_calls"] == sum(row["total_calls"] for row in rows)
            and stats["primitive_calls"] == sum(row["primitive_calls"] for row in rows)
            and stats["elapsed_profiled_seconds"] == report["elapsed_profiled_seconds"],
            "complete profile population and explicit profiled elapsed time")
    rank = lambda field: sorted(rows, key=lambda row: (
        -row[field], row["function"]["filename"], row["function"]["line"], row["function"]["name"]))
    observed = dict(complete_function_count=len(rows),
        complete_caller_edge_count=stats["complete_caller_edge_count"],
        total_calls=stats["total_calls"], primitive_calls=stats["primitive_calls"],
        total_self_seconds=stats["total_self_seconds"], elapsed_profiled_seconds=stats["elapsed_profiled_seconds"],
        top_self_time=[{key: row[key] for key in
            ("function", "primitive_calls", "total_calls", "self_seconds", "cumulative_seconds")}
            for row in rank("self_seconds")[:30]],
        top_cumulative_time=[{key: row[key] for key in
            ("function", "primitive_calls", "total_calls", "self_seconds", "cumulative_seconds")}
            for row in rank("cumulative_seconds")[:30]],
        cumulative_times_overlap_and_must_not_be_summed=True,
        timing_includes_profiler_and_read_observer_overhead=True)
    require(A.same(observed, report["observed_profile_summary"]), "complete exact ranked profile projection")
    trace = A.decode(custody.read(directory / "complete-read-trace.json",
                                  report["complete_original_read_trace"], 64 << 20))
    require(type(trace) is list and len(trace) == report["complete_I_O_calls"]
            and sum(row["identity"]["bytes"] for row in trace) == report["whole_physical_read_bytes"],
            "entire ordered original verifier read trace")
    facts = report["complete_profiled_input_custody"]
    for row in trace:
        require(set(row) == {"path", "expected", "limit", "identity"}
                and row["path"] in facts and A.same(row["identity"], facts[row["path"]]["identity"])
                and type(row["limit"]) is int and 0 <= row["identity"]["bytes"] <= row["limit"],
                "each complete original physical read and original byte bound")
        wanted = row["expected"]
        if wanted is not None:
            require(type(wanted) is dict and type(wanted.get("bytes")) is int
                    and all(wanted[key] == row["identity"][key] for key in ("bytes", "sha256"))
                    and ("blob_sha" not in wanted or wanted["blob_sha"] == row["identity"]["blob_sha"]),
                    "every original complete expected identity")
    for table in (facts, report["complete_control_input_custody"]):
        for path, fact in table.items():
            require(path == fact["path"], "complete saved custody path")
            custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
            require(A.same(custody.files[path], fact), "whole bytes and nine original physical fields")
    require(A.same(report["complete_compiled_source_population"],
                   [p for p in CI["files"] if p["path"].endswith(".py")]),
            "entire fixed profile input compilation population")
    summary = R.read_json(A, custody, directory / "profile-summary.json", limit=4 << 20)
    require(A.same(summary["value"], dict(
        schema="heptatorch.joint-verifier-profile.summary.v1", status=report["status"],
        report=original["fact"], primary=report.get("primary"), retention_error=report.get("retention_error"),
        complete_original_verifier_calls=1, complete_original_verifier_returned=True,
        full_original_SOURCE_report_equal=True, complete_I_O_calls=report["complete_I_O_calls"],
        whole_physical_read_bytes=report["whole_physical_read_bytes"], observed_profile_summary=observed,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_qualification=False, full_PyTorch_qualification=False, measured_speedup_claim=False)),
        "whole original profile summary")
    names = sorted(["REPORT.json", "profile-summary.json", "original-verifier-report.json",
                    "profile.pstats", "complete-statistics.json", "complete-read-trace.json"])
    require(A.inventory(directory) == names
            and report["complete_outputs_before_terminal_records"] ==
                sorted(set(names) - {"REPORT.json", "profile-summary.json"}),
            "complete six-output profile tree without discarded statistics")
    custody.stable()
    return dict(schema="heptatorch.joint-verifier-profile.complete-stopped-source.v1",
                status="PASS_COMPLETE_ORIGINAL_VERIFIER_PROFILE_READBACK_ONLY",
                original_report=original["fact"], complete_original_SOURCE_report=source["fact"],
                complete_profile_summary=summary["fact"], complete_statistics=report["complete_statistics"],
                complete_binary_profile=report["complete_binary_profile"],
                complete_original_read_trace=report["complete_original_read_trace"],
                complete_original_verifier_report=report["complete_verifier_report"],
                observed_profile_summary=observed, complete_output_names=names,
                complete_read_count=report["complete_I_O_calls"],
                complete_read_bytes=report["whole_physical_read_bytes"],
                all_original_files_and_nine_fields_unchanged=True,
                actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                native_qualification=False, full_PyTorch_qualification=False, measured_speedup_claim=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, J, R, S, root, scope, W, JW, CI, public, exe, compiled = bootstrap(args)
    output = scope / "verifier-profile"
    require(not output.exists() and not output.is_symlink(), "fresh same-job profiling phase")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.joint-verifier-profile.actual-workflow.v1", status="RUNNING",
                  actual_context=public, complete_compiled_python=compiled, actual_CPython_SOURCE=True,
                  actual_HIA=False, actual_Torch=False, native_qualification=False,
                  full_PyTorch_qualification=False, complete_original_source_and_profile=False,
                  measured_speedup_claim=False)
    code = 1
    def interrupted(number, frame):
        raise RuntimeError("complete verifier profile parent received signal " + str(number))
    previous = signal.signal(signal.SIGTERM, interrupted)
    try:
        before = source_admission(A, custody, R, S, root, scope, W, JW, public, exe)
        report["complete_original_source_before"] = before
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["controls"]["path"]),
                "--repository", str(root), "--input", str(root / W["profile_input"]["path"]),
                "--input-sha256", W["profile_input"]["sha256"],
                "--repair", str(scope / "repair"), "--output", str(output / "profile")]
        report["phase_intent"] = dict(argv=argv, seconds=2040, directory=str(output / "process"))
        phase = J.run_phase(A, custody, S, R, W, root, argv, output / "process", 2040)
        report["profile_phase"] = phase
        readback = read_profile(A, custody, R, root, scope, W, CI)
        frozen = A.decode(A.encode(readback))
        report["complete_stopped_profile"] = A.put(output / "complete-stopped-profile.json", A.encode(frozen))
        original = R.read_json(A, custody, output / "profile/REPORT.json", limit=4 << 20)
        stdout = A.decode(custody.read(output / "process/runner.stdout", limit=64 << 20))
        require(A.same(stdout, dict(status=original["value"]["status"], report=original["fact"],
                    actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                    native_qualification=False, full_PyTorch_qualification=False)),
                "entire profiling stdout identifies the complete original report")
        stopped = R.stopped(A, custody, S, output / "process", argv, 2040, phase["value"], {0})
        require(A.same(stopped, phase), "complete original stopped process tree and both streams")
        after = source_admission(A, custody, R, S, root, scope, W, JW, public, exe)
        require(A.same(before, after), "complete original SOURCE and same-job context unchanged")
        report["complete_original_source_after"] = after
        report["observed_profile_summary"] = frozen["observed_profile_summary"]
        report["complete_original_verifier_calls"] = 1
        report.update(status="PASS_ACTUAL_COMPLETE_ORIGINAL_VERIFIER_PROFILE_SOURCE_ONLY",
                      complete_original_source_and_profile=True)
        code = 0
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_ORIGINAL_VERIFIER_PROFILE_WORKFLOW_PRESERVED",
                      complete_original_source_and_profile=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        signal.signal(signal.SIGTERM, previous)
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_COMPLETE_ORIGINAL_VERIFIER_PROFILE_CUSTODY_PRESERVED"
            report["complete_original_source_and_profile"] = False
            code = 1
        pin = A.put(output / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.joint-verifier-profile.workflow-summary.v1",
                       status=report["status"], report=pin, primary=report.get("primary"),
                       retention_error=report.get("retention_error"),
                       complete_original_source_and_profile=report["complete_original_source_and_profile"],
                       complete_original_verifier_calls=report.get("complete_original_verifier_calls"),
                       observed_profile_summary=report.get("observed_profile_summary"),
                       actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
                       native_qualification=False, full_PyTorch_qualification=False, measured_speedup_claim=False)
        A.put(output / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
