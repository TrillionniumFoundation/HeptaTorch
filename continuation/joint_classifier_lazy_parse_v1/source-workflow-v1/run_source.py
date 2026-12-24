#!/usr/bin/env python3
"""Run the fixed whole classifier comparison once, then a separate stopped reader."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import traceback
import types

PREFIX = "continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/"
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")
NO_QUALIFICATION = dict(actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
                        native_qualification=False, full_PyTorch_qualification=False,
                        measured_performance_improvement=False)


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
            and os.uname().machine == "aarch64", "actual isolated unoptimized ARM CPython3.12")
    public = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    require(all(type(v) is str and v and "\0" not in v for v in public.values())
            and public["GITHUB_ACTIONS"] == "true"
            and public["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and public["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
            and public["GITHUB_JOB"] == "classifier-lazy-source"
            and public["GITHUB_WORKFLOW"] == "Classifier lazy parsing complete SOURCE",
            "exact actual public job and branch")
    root, scope, ip = Path(args.repository), Path(args.scope), Path(args.input)
    require(root.is_absolute() and root.resolve(strict=True) == root and Path.cwd() == root
            and root == Path(public["GITHUB_WORKSPACE"]), "actual canonical repository and cwd")
    require(scope.is_absolute() and scope.resolve(strict=True) == scope and scope.is_dir()
            and scope.parent == Path(public["RUNNER_TEMP"])
            and scope.name == "heptatorch-joint-classifier-lazy-source-" + public["GITHUB_RUN_ID"]
                             + "-" + public["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(root), "actual fresh external evidence scope")
    require(ip == root / PREFIX / "workflow-input.json", "fixed whole workflow input path")
    raw = ip.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound entire workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.joint-classifier.lazy-parse-workflow-input.v1"
            and W["deadlines_seconds"] == {"run": 2040, "read": 600}
            and W["complete_original_controls"] == 400 and W["synthetic_parser_boundaries"] == 14
            and W["actual_scope"] == NO_QUALIFICATION, "fixed diagnostic scope and original limits")
    pin = W["programs"]["utility"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "whole original unchanged utility")
    A = module(body, root / pin["path"], "_classifier_workflow_original_utility")
    custody = A.Custody()
    A.no_links(root)
    A.no_links(scope)
    require(A.same(A.decode(custody.read(ip, limit=1 << 20)), W), "strict complete workflow JSON")
    require({p.name for p in scope.iterdir()} ==
            {"parent.stdout", "parent.stderr", "workflow-pins.stdout", "workflow-pins.stderr", "workflow-pins.exit"},
            "only the five files created by this job's preceding pin check and shell redirection")
    require(custody.read(scope / "workflow-pins.exit", limit=1 << 20) == b"0\n"
            and custody.read(scope / "workflow-pins.stderr", limit=1 << 20) == b"",
            "the preceding complete workflow/program pin check succeeded")
    custody.read(scope / "workflow-pins.stdout", limit=1 << 20)
    files, compiled = {}, []
    for pin in W["files"]:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 1 << 20
                and pin["path"] not in files, "unique complete bounded source pin")
        body = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = body
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(list(files) == sorted(files) and len(files) == W["file_count"] == 22
            and len(compiled) == W["python_count"] == 11
            and sum(map(len, files.values())) == W["full_file_bytes"], "entire22 source and11 Python input census")
    declared = {pin["path"]: pin for pin in W["files"]}
    for pin in [*W["programs"].values(), W["comparison_input"], W["core_ready"], *W["core_payloads"]]:
        require(A.same(declared.get(pin["path"]), pin), "every executable and publication role fully declared")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "this complete fixed workflow runner")
    require(custody.read(root / ".git/HEAD", limit=1 << 20) == (public["GITHUB_SHA"] + "\n").encode(),
            "actual current detached source commit")
    require(W["workflow_path"] == ".github/workflows/hia-classifier-lazy-parse-source.yml"
            and os.environ["GITHUB_WORKFLOW_SHA"] == public["GITHUB_SHA"]
            and os.environ["GITHUB_WORKFLOW_REF"] == public["GITHUB_REPOSITORY"] + "/"
                + W["workflow_path"] + "@" + public["GITHUB_REF"], "actual exact workflow identity")
    workflow = custody.read(root / W["workflow_path"], limit=1 << 20)
    require(W["workflow_template"].count("@WORKFLOW_INPUT_SHA256@") == 3
            and workflow == W["workflow_template"].replace("@WORKFLOW_INPUT_SHA256@", args.input_sha256).encode(),
            "whole current workflow equals the complete fixed template")
    core = A.decode(files[W["core_ready"]["path"]])
    I = A.decode(files[W["comparison_input"]["path"]])
    require(core["schema"] == "heptatorch.joint-classifier.lazy-parse.ready.v1"
            and core["status"] == "CANDIDATE_LIBRARY_AND_EXECUTABLE_EQUIVALENCE_ENTRY_READY_NOT_RUN"
            and A.same(core["files"], W["core_payloads"])
            and A.same(core["comparison_program"], W["programs"]["compare"])
            and A.same(core["comparison_input"], W["comparison_input"])
            and A.same(core["whole_runtime_inputs"], I["files"])
            and len(I["files"]) == 11 and I["python_count"] == 6,
            "complete unchanged candidate publication and comparison contract")
    require(all(A.same(declared.get(pin["path"]), pin) for pin in I["files"])
            and A.same(I["programs"]["utility"], W["programs"]["utility"])
            and A.same(I["programs"]["compare"], W["programs"]["compare"])
            and A.same(I["expected_domain"], dict(original=138, current=254,
                original_mutant_refusals=8, complete_original_controls=400,
                synthetic_positive=4, synthetic_refusals=10, synthetic_total=14)),
            "complete original138/current254/eight refusals and fourteen parser boundaries")
    S = module(files[W["programs"]["outer"]["path"]],
               root / W["programs"]["outer"]["path"], "_classifier_original_outer")
    R = module(files[W["programs"]["phase_reader"]["path"]],
               root / W["programs"]["phase_reader"]["path"], "_classifier_original_stopped_reader")
    B = module(files[W["programs"]["compare"]["path"]],
               root / W["programs"]["compare"]["path"], "_classifier_whole_comparison_reader")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.PRODUCTION_TIMEOUT_SECONDS == (600, 2040)
            and S.source_parent_environment() ==
                dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **public),
            "unchanged exact outer deadline interface and BASE3 plus actual ten public fields")
    exe = Path(sys.executable).resolve(strict=True)
    custody.read(exe, limit=32 << 20)
    custody.stable()
    return A, custody, R, S, B, root, scope, W, I, public, exe, compiled


def run_phase(A, custody, R, S, root, argv, directory, seconds):
    require(seconds in (600, 2040), "only original bounded SOURCE supervision interfaces")
    returned = S.supervise_parent(argv, directory, seconds, cwd=str(root))
    frozen = A.decode(A.encode(returned))
    return R.stopped(A, custody, S, directory, argv, seconds, frozen, {0})


def read_complete_result(A, custody, B, root, scope, W, I):
    localA, local, actual_root, actual_input, files, compiled = B.bootstrap(
        str(root), str(root / W["comparison_input"]["path"]), W["comparison_input"]["sha256"])
    require(actual_root == root and A.same(actual_input, I), "unchanged complete reader bootstrap")
    value = B.read_complete(localA, local, root, I, files, scope / "comparison")
    frozen = A.decode(A.encode(value))
    require(frozen["status"] == "PASS_COMPLETE_STOPPED_CLASSIFIER_SOURCE_COMPARISON_ONLY"
            and frozen["actual_interpreter_rerun"] is False
            and frozen["actual_HIA"] is False and frozen["actual_Torch"] is False
            and frozen["native_qualification"] is False
            and frozen["measured_performance_improvement"] is False,
            "full original stopped reader with no interpreter re-execution or speed claim")
    for path, fact in local.files.items():
        require(path == fact["path"], "complete local reader fact path")
        custody.read(Path(path), fact["identity"], 32 << 20)
        require(A.same(custody.files[path], fact), "all complete reader input/output bytes and nine fields")
    local.stable()
    custody.stable()
    return frozen


def failure_file(scope, error):
    """Retain a bootstrap failure even before the fixed original utility was loaded."""
    require(scope.is_absolute() and scope.resolve(strict=True) == scope and scope.is_dir()
            and not any(p.is_symlink() for p in (scope, *scope.parents)),
            "canonical allocated failure evidence directory")
    path = scope / "bootstrap-failure.json"
    value = dict(schema="heptatorch.joint-classifier.lazy-parse-bootstrap-failure.v1",
                 status="FAIL_FIXED_CLASSIFIER_WORKFLOW_BOOTSTRAP",
                 error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
                 **NO_QUALIFICATION)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "entire bootstrap failure write")
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == raw, "complete bootstrap failure readback")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        A, custody, R, S, B, root, scope, W, I, public, exe, compiled = bootstrap(args)
    except BaseException as error:
        failure_file(Path(args.scope).absolute(), error)
        raise
    report = dict(schema="heptatorch.joint-classifier.lazy-parse-actual-workflow.v1", status="RUNNING",
                  actual_context=public, actual_CPython_SOURCE=True, complete_phases={},
                  complete_phase_intents={}, complete400_and14=False,
                  independent_stopped_readback_complete=False, complete_original_limits_unchanged=True,
                  original_production_600_second_gate_modified=False, **NO_QUALIFICATION)
    code = 1
    def interrupted(number, frame):
        raise RuntimeError("complete classifier parent received signal " + str(number))
    previous = signal.signal(signal.SIGTERM, interrupted)
    try:
        report["context_record"] = A.put(scope / "current-job.json", A.encode(public))
        preflight = dict(schema="heptatorch.joint-classifier.lazy-parse-preflight.v1",
            status="PASS_COMPLETE_CLASSIFIER_COMPARISON_INPUTS_ONLY",
            complete_source_files=A.decode(A.encode(custody.files)), complete_python_compiles=compiled,
            original_complete_core_ready=W["core_ready"], comparison_input=W["comparison_input"],
            original_controls=400, synthetic_boundaries=14, actual_context=public,
            classifier_interpreter_executed=False, actual_CPython_SOURCE=True, **NO_QUALIFICATION)
        report["complete_preflight"] = A.put(scope / "preflight.json", A.encode(preflight))
        commands = {}
        for mode in ("run", "read"):
            argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["compare"]["path"]), mode,
                    "--repository", str(root), "--input", str(root / W["comparison_input"]["path"]),
                    "--input-sha256", W["comparison_input"]["sha256"],
                    "--output", str(scope / "comparison")]
            seconds = W["deadlines_seconds"][mode]
            directory = scope / (mode + "-process")
            intent = dict(argv=argv, seconds=seconds, directory=str(directory))
            report["complete_phase_intents"][mode] = intent
            A.put(scope / (mode + "-intent.json"), A.encode(intent))
            phase = run_phase(A, custody, R, S, root, argv, directory, seconds)
            report["complete_phases"][mode] = phase
            commands[mode] = argv
        readback = read_complete_result(A, custody, B, root, scope, W, I)
        report["complete_stopped_readback"] = A.put(scope / "complete-stopped-readback.json", A.encode(readback))
        original = R.read_json(A, custody, scope / "comparison/REPORT.json", limit=32 << 20)
        require(A.same(original["value"], readback["complete_report"])
                and A.same(original["fact"], readback["original_report"]),
                "whole stopped original comparison report")
        for mode in ("run", "read"):
            stdout = A.decode(custody.read(scope / (mode + "-process/runner.stdout"), limit=64 << 20))
            status = B.STATUS if mode == "run" else readback["status"]
            require(A.same(stdout, dict(status=status, report=original["fact"],
                        actual_HIA=False, actual_Torch=False, native_qualification=False)),
                    "entire original run/read stdout and report identity")
            stopped = R.stopped(A, custody, S, scope / (mode + "-process"), commands[mode],
                                W["deadlines_seconds"][mode], report["complete_phases"][mode]["value"], {0})
            require(A.same(stopped, report["complete_phases"][mode]),
                    "each complete stopped receipt, both streams and exact PID incarnations")
        require(A.same(A.decode(custody.read(scope / "complete-stopped-readback.json",
                        report["complete_stopped_readback"])), readback), "whole saved independent readback")
        report.update(status="PASS_ACTUAL_COMPLETE_CLASSIFIER400_AND14_SOURCE_ONLY",
                      complete400_and14=True, independent_stopped_readback_complete=True,
                      original_comparison_report=original["fact"],
                      complete_comparison_outputs=readback["complete_outputs"],
                      combined_run_process_seconds=report["complete_phases"]["run"]["value"]["elapsed_seconds"],
                      independent_read_process_seconds=report["complete_phases"]["read"]["value"]["elapsed_seconds"])
        code = 0
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_CLASSIFIER_COMPARISON_WORKFLOW_PRESERVED",
                      complete400_and14=False, independent_stopped_readback_complete=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        signal.signal(signal.SIGTERM, previous)
        try:
            trees = {}
            for name in ("comparison", "run-process", "read-process"):
                directory = scope / name
                if directory.is_dir():
                    A.no_links(directory)
                    trees[name] = R.complete_tree(A, custody, directory)
            report["complete_stopped_output_trees"] = trees
            custody.stable()
            report["complete_input_and_output_custody"] = A.decode(A.encode(custody.files))
            report["all_bytes_and_nine_physical_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_COMPLETE_CLASSIFIER_COMPARISON_RETENTION"
            report["complete400_and14"] = report["independent_stopped_readback_complete"] = False
            code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.joint-classifier.lazy-parse-workflow-summary.v1",
            status=report["status"], report=pin, primary=report.get("primary"),
            retention_error=report.get("retention_error"), complete400_and14=report["complete400_and14"],
            independent_stopped_readback_complete=report["independent_stopped_readback_complete"],
            original_controls=400, synthetic_boundaries=14,
            complete_original_limits_unchanged=True,
            original_production_600_second_gate_modified=False,
            combined_run_process_seconds=report.get("combined_run_process_seconds"),
            independent_read_process_seconds=report.get("independent_read_process_seconds"),
            actual_CPython_SOURCE=True, **NO_QUALIFICATION)
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
