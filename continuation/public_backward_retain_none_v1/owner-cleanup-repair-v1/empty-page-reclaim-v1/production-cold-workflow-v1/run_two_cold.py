#!/usr/bin/env python3
"""Preserve original joint SOURCE, derive the experimental entry, and verify two new cold builds."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-cold-workflow-v1/"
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

def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 SOURCE and two-cold job")
    root, retained, scope = (Path(getattr(args, name)) for name in ("repository", "retained_root", "scope"))
    for path in (root, retained, scope):
        require(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir()
                and not any(part.is_symlink() for part in (path, *path.parents)), "canonical actual roots")
    require(root != retained and Path.cwd() == root, "separate exact current and retained checkouts")
    context = {}
    for name in PUBLIC_FIELDS:
        value = os.environ.get(name)
        require(type(value) is str and value and "\0" not in value, "complete actual public job context")
        context[name] = value
    require(context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == "empty-page-cold"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint cold job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".empty-page-cold-current" and retained == workspace / ".empty-page-cold-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-empty-page-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {
                "workflow.stdout", "workflow.stderr", "python-compile.stdout", "python-compile.stderr",
                "python-compile.exit", "python-compile-report.json"},
            "fresh evidence scope with only the completed independent syntax preflight")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.empty-page-reclaim.cold-workflow-input.v1",
            "fixed four-repair SOURCE workflow schema")
    pin = W["core_program"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "whole fixed core utility before import")
    A = module(body, root / pin["path"], "clone_complete_core_source")
    custody = A.Custody()
    require(A.same(A.decode(custody.read(path)), W), "strict original whole workflow JSON")
    files, compiled = {}, []
    for pin in W["files"]:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int and pin["bytes"] >= 0 and pin["path"] not in files,
                "unique typed full dependency pin")
        source = custody.read(A.relative(root, pin["path"]), pin)
        files[pin["path"]] = source
        if pin["path"].endswith(".py"):
            compile(source, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    require(len(files) == W["file_count"] and len(compiled) == W["python_count"]
            and sum(len(body) for body in files.values()) == W["full_file_bytes"]
            and W["source_execution_only"] is False and W["compilation_only"] is True, "entire fixed dependency population and compilation-only scope")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["deadlines_seconds"] == {"recovery": 2040, "apply": 600, "production": 600,
                                         "production_read": 600, "cold": 2040},
            "all ten public fields and the unchanged bounded recovery/SOURCE deadlines")
    require(custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
            and custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "exact current and immutable retained detached checkout heads")
    recovery = A.decode(files[W["recovery_input"]["path"]])
    require(A.same(recovery["files"], W["recovery_program_files"])
            and A.same(recovery["programs"], W["recovery_programs"])
            and A.same(recovery["retained_files"], W["retained_files"])
            and recovery["retained_commit"] == W["retained_commit"]
            and len(recovery["retained_files"]) == 68, "unchanged original source carrier contract")
    for pin in recovery["retained_files"]:
        custody.read(A.relative(retained, pin["path"]), pin)
    I = A.decode(files[W["core_input"]["path"]])
    _, checked = A.bind_input(root, root / W["core_input"]["path"], W["core_input"]["sha256"],
                              "apply", custody, root / W["core_program"]["path"])
    require(A.same(I, checked), "entire original core SOURCE input")
    pin = W["production_program"]
    P = module(files[pin["path"]], root / pin["path"], "experimental_empty_page_production")
    _, PI, production_input_pin = P.bind_input(root, root / W["production_input"]["path"],
        W["production_input"]["sha256"], custody, root / pin["path"])
    require(A.same(PI, A.decode(files[W["production_input"]["path"]]))
            and A.same(PI["programs"]["apply"], W["production_program"]),
            "separate complete experimental production input and program")
    J = A.decode(files[W["cold_input"]["path"]])
    require(A.same(J["source_input"], W["production_input"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and A.same(J["programs"]["apply"], W["production_program"])
            and A.same(J["programs"]["supervisor"], W["programs"]["supervisor"]),
            "new cold input binds only the new experimental source and original supervisor")
    declared = {pin["path"]: pin for pin in W["files"]}
    for pin in J["files"]:
        require(A.same(declared.get(pin["path"]), pin), "every original cold dependency is fixed in this job")
    pin = W["programs"]["outer"]
    S = module(files[pin["path"]], root / pin["path"], "clone_original_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the exact original ten public fields and BASE3 environment")
    pin = W["programs"]["phase_reader"]
    R = module(files[pin["path"]], root / pin["path"], "clone_original_stopped_phase_reader")
    pin = W["programs"]["syntax_preflight"]
    V = module(files[pin["path"]], root / pin["path"], "empty_page_complete_python_preflight")
    preflight = V.read_complete(root, retained, path, args.input_sha256, scope)
    require(preflight["value"]["status"] == V.STATUS
            and custody.read(scope / "python-compile.exit") == b"0\n"
            and custody.read(scope / "python-compile.stderr", limit=64 << 20) == b"",
            "completed whole-Python preflight precedes every project phase")
    preflight_stdout = A.decode(custody.read(scope / "python-compile.stdout", limit=64 << 20))
    require(A.same(preflight_stdout, dict(status=V.STATUS, report=preflight["report"],
        actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
        numeric_qualification=False)), "complete original syntax preflight stdout")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return (A, custody, S, R, root, retained, scope, W, I, context, executable, compiled,
            P, PI, production_input_pin, preflight)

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

def recovered_source(A, custody, R, scope):
    complete = R.read_json(A, custody, scope / "recovered/report.json")
    value = complete["value"]
    require(value["schema"] == "heptatorch.retained-r46.source-recovery.v1"
            and value["status"] == "PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
            and A.same({key: value[key] for key in ("source70_count", "hardsigmoid_client14_count",
                        "retained_toolchain_count", "selected_file_count")},
                       dict(source70_count=70, hardsigmoid_client14_count=14,
                            retained_toolchain_count=2, selected_file_count=86))
            and value["actual_original_restore_executed"] is True
            and value["actual_HIA_compilation"] is False and value["actual_HIA_execution"] is False
            and value["historical_numerical_qualification_transferred"] is False,
            "complete original recovery86 without qualification transfer")
    require(len(value["selected_rows"]) == 86, "complete selected recovery population")
    for row in value["selected_rows"]:
        fact = row["current_source_fact"]
        require(Path(fact["path"]).is_relative_to(scope / "recovered"), "actual current recovery destination")
        custody.read(Path(fact["path"]), fact["identity"])
        require(A.same(custody.files[fact["path"]]["stat"], fact["physical"]),
                "complete original recovery bytes and nine physical fields")
    custody.stable()
    return complete

def read_source(A, custody, R, root, scope, W, I):
    repair = scope / "repair"
    complete = R.read_json(A, custody, repair / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == A.SOURCE_SCHEMA and report["status"] == A.SOURCE_STATUS
            and A.same(report["authority"], A.AUTHORITY)
            and report["actual_CPython_source_execution"] is True
            and all(report[key] is False for key in (
                "actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "physical_relocation_verification", "native_numeric_qualification",
                "public_frontend_qualification", "full_PyTorch_qualification")),
            "complete current SOURCE report and no runtime qualification transfer")
    candidate, client = repair / "candidate", repair / "client14"
    require(report["parent_source"] == str(scope / "recovered/source70")
            and report["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and report["candidate"] == str(candidate) and report["client14"] == str(client),
            "exact same-job original70/original14/candidate70/derived14 roots")
    expected = A.verify_candidate(root, I, scope / "recovered/source70",
        scope / "recovered/hardsigmoid-client14", candidate, client, custody)
    require(set(report) == set(expected) | {
                "complete_input_custody", "all_input_bytes_and_nine_fields_unchanged"}
            and all(A.same(report[key], value) for key, value in expected.items())
            and report["all_input_bytes_and_nine_fields_unchanged"] is True,
            "entire original report equals independently repeated final-source controls and all source bytes")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "exact saved input fact path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "every original input byte and all nine physical fields")
    summary = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))
    require(A.same(summary, dict(status=A.SOURCE_STATUS, report=complete["fact"], authority=A.AUTHORITY)),
            "complete actual apply stdout names the whole saved report")
    expected_names = sorted(["REPORT.json"] + ["candidate/" + name for name in report["after_source70"]]
                            + ["client14/" + name for name in report["after_client14"]])
    require(A.inventory(repair) == expected_names and len(expected_names) == 85,
            "all70 source files, all14 client modules and the sole complete report")
    require(report["composed_runtime_counts"] == {"functions": 4211, "blocks": 43199, "instructions": 198499}
            and report["external_source_call_sites"] == 22177
            and report["changed_aggregate_functions"] == 7
            and report["unchanged_aggregate_functions"] == 4204
            and report["changed_support_functions"] == ["step_impl"]
            and report["unchanged_source_files"] == 63
            and report["unchanged_object_source_units"] == 48,
            "whole actual composed source counts and explicitly separate support function")
    custody.stable()
    return dict(schema="heptatorch.current-core.joint-source.complete-readback.v1",
                status="PASS_COMPLETE_FOUR_REPAIR_SOURCE_STOPPED_READBACK_ONLY",
                original_report=complete,
                complete_reconstructed_report_identity=A.identity(A.encode(expected)),
                complete_original_input_custody_verified=True,
                exact85_output_files=expected_names,
                original52_unit_graph_and_all14_limits_unchanged=True,
                all_original_SOURCE_controls_reexecuted_on_actual_final_source=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False,
                physical_relocation_verification=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)



def read_cold(A, custody, R, root, scope, W, I, executable):
    directory = scope / "two-cold"
    complete = R.read_json(A, custody, directory / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == "heptatorch.empty-page-reclaim.actual-two-cold.v1"
            and report["status"] == "PASS_ACTUAL_EMPTY_PAGE_RECLAIM_TWO_COLD_BUILD_ONLY"
            and report["actual_HIA_compilation"] is True
            and report["complete_same_job_two_cold"] is True
            and report["physical_relocations_verified"] is True
            and all(report[key] is False for key in (
                "actual_native_application_executed", "native_numeric_qualification_granted",
                "full_pytorch_rewrite_complete", "historical_qualification_transferred",
                "ordinary_public_functional_gates_complete", "original_none_backward_complete",
                "original_selected_inputs_complete", "compatibility_qualification")),
            "complete actual two-cold report grants no numeric or historical qualification")
    require(report.get("retention_error") is None and report.get("error") is None,
            "no cold primary or custody failure")
    pin = W["programs"]["cold"]
    Q = module(custody.read(root / pin["path"], pin), root / pin["path"], "joint_complete_cold_reader")
    C, candidate, client, source, source_pin = Q.source_state(A, custody, root, I, scope / "reclaim")
    require(A.same(report["source_report"], source_pin)
            and A.same(report["source_summary"], source["summary"]),
            "whole current source report and same-job source summary")
    interpreter = report["actual_interpreter"]
    require(interpreter["path"] == str(executable), "original cold controller executable")
    custody.read(executable, interpreter, 32 << 20)
    J = A.decode(custody.read(root / W["cold_input"]["path"], W["cold_input"]))
    require(A.same(J["source_input"], W["production_input"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and A.same(J["programs"]["supervisor"], W["programs"]["supervisor"]),
            "same complete cold/source input and original supervisor")
    pin = W["programs"]["supervisor"]
    T = module(custody.read(root / pin["path"], pin), root / pin["path"], "joint_original_build_supervisor")
    require(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
            "exact two independent original cold reports")
    builds, stopped_processes = [], {}
    for index, label in enumerate(("cold-a", "cold-b")):
        location = directory / label
        saved = report["cold_builds"][index]
        argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(location / "native")]
        previous = saved["outer_original_supervisor"]
        require(set(previous) == {"receipt", "value", "complete_streams"},
                "whole original geometry supervisor result schema")
        stopped = R.stopped(A, custody, T, location / "supervisor", argv, 330,
                            previous["value"], {0})
        require(A.same(previous, {key: stopped[key] for key in previous}),
                "whole original builder receipt and both streams after exact incarnations stopped")
        mirror = custody.read(location / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
        require(mirror == custody.read(location / "supervisor/runner.stdout", limit=64 << 20),
                "complete original builder stdout mirror")
        observed = Q.verify_cold(A, custody, C, candidate, location / "native", source)
        observed["outer_original_supervisor"] = previous
        require(A.same(observed, saved), "all original53 tools,56 complete products,47 objects and22242 RELA re-read")
        builds.append(observed)
        stopped_processes[label] = stopped
    require(set(builds[0]["products"]) == set(builds[1]["products"]) and len(builds[0]["products"]) == 56,
            "same complete56 product names")
    for name in builds[0]["products"]:
        left = builds[0]["products"][name]
        right = builds[1]["products"][name]
        require(custody.read(Path(left["path"]), left) == custody.read(Path(right["path"]), right),
                "every complete product byte identical across the two independent cold builds")
    require(A.same(builds[0]["stack"], builds[1]["stack"])
            and A.same(report["observed_patched_native"], builds[0]["products"]["heptatorch"])
            and report["old_native_image_identity_used_as_acceptance"] is False,
            "same complete stack analyses and actual new image identity")
    require(all(report[key] is True for key in (
                "two53_processes_executed", "all56_products_identical_between_colds",
                "all_bound_inputs_unchanged", "all14_original_limits_unchanged",
                "all47_unchanged_original_objects_exact_each", "all22242_external_relocations_exact_each",
                "all56_complete_products_read_each", "all_bound_bytes_and_nine_fields_unchanged")),
            "all original cold verification predicates completed")
    before = report["complete_output_tree_before_terminal_report"]
    require(set(before) == {"files", "file_count", "bytes", "controller_budget_bytes",
                           "controller_file_budget_bytes", "original_worker_limits_unchanged"}
            and before["controller_budget_bytes"] == 1 << 30
            and before["controller_file_budget_bytes"] == 64 << 20
            and before["original_worker_limits_unchanged"] is True
            and before["file_count"] == len(before["files"]),
            "unchanged full retained-output limits and exact prior tree")
    require(A.inventory(directory) == sorted([*before["files"], "REPORT.json"]),
            "every original cold output retained with only the terminal report added")
    total = 0
    for name, pin in before["files"].items():
        require(pin["path"] == str(directory / name), "exact original output path")
        total += len(custody.read(directory / name, pin, 64 << 20))
    require(total == before["bytes"] and total <= 1 << 30, "all original cold output bytes completely re-read")
    for name, fact in report["complete_input_custody"].items():
        require(name == fact["path"], "exact original cold input path")
        custody.read(Path(name), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        require(A.same(custody.files[name], fact), "all original cold input bytes and nine fields unchanged")
    summary = A.decode(custody.read(scope / "cold-process/runner.stdout", limit=64 << 20))
    require(A.same(summary, dict(status=report["status"], report=complete["fact"],
                actual_HIA_compilation=True, complete_same_job_two_cold=True,
                physical_relocations_verified=True, actual_native_application_executed=False,
                original_none_backward_complete=False, original_selected_inputs_complete=False,
                compatibility_qualification=False,
                native_numeric_qualification_granted=False, full_pytorch_rewrite_complete=False)),
            "complete one-record original cold stdout")
    custody.stable()
    return dict(schema="heptatorch.empty-page-reclaim.complete-cold-readback.v1",
                status="PASS_COMPLETE_EMPTY_PAGE_RECLAIM_TWO_COLD_STOPPED_READBACK_ONLY",
                original_report=complete["fact"], complete_source_report=source_pin,
                complete_cold_builds=builds, complete_original_builder_processes=stopped_processes,
                original_output_tree_identity=A.identity(A.encode(before)),
                original_output_file_count=before["file_count"], original_output_bytes=total,
                original_input_custody_identity=A.identity(A.encode(report["complete_input_custody"])),
                all_original_input_bytes_and_nine_fields_unchanged=True,
                all106_tool_processes_and_all112_products_verified=True,
                unchanged_original_objects_each=47, actual_physical_relocations_each=22242,
                actual_HIA_compilation=True, actual_HIA_execution=False, actual_Torch=False,
                native_numeric_qualification=False, compatibility_qualification=False,
                full_PyTorch_qualification=False)


def read_production(P, custody, root, scope, W, PI, input_pin):
    output = scope / "reclaim"
    complete = P.read_source_report(root, PI, input_pin, scope / "repair" / "candidate",
                                    output, custody)
    require(complete["status"] == P.READ_STATUS and complete["all71_output_files_whole_read"] is True
            and P.same(complete["authority"], P.AUTHORITY),
            "complete independently rederived experimental SOURCE report")
    expected = dict(schema=complete["schema"], status=complete["status"],
                    report=complete["report"], source_files=70,
                    summary=complete["value"]["summary"], authority=P.AUTHORITY)
    streams = {}
    for name in ("production", "production-read"):
        raw = custody.read(scope / (name + "-process") / "runner.stdout", limit=64 << 20)
        require(P.same(P.decode(raw), expected), "complete experimental run/read stdout")
        streams[name] = raw
    require(streams["production"] == streams["production-read"],
            "fresh producer and reader complete stdout bytes equal")
    require(complete["value"]["after_source70"][P.RUNTIME] == P.AFTER_RUNTIME
            and complete["value"]["summary"]["functions"] == 4211
            and complete["value"]["summary"]["blocks"] == 43237
            and complete["value"]["summary"]["instructions"] == 198838,
            "exact whole experimental aggregate and full new counts")
    custody.stable()
    return dict(schema="heptatorch.empty-page-reclaim.production-complete-readback.v1",
                status="PASS_COMPLETE_EXPERIMENTAL_SOURCE_STOPPED_READBACK_ONLY",
                original_report=complete["report"],
                complete_original_report_value_identity=P.identity(P.encode(complete["value"])),
                complete_reader_result_identity=P.identity(P.encode(complete)),
                complete_original_report_retained_at=complete["report"]["path"],
                complete_source70=complete["complete_source70"],
                all71_output_files_whole_read=True,
                complete_run_read_stdout_identity=P.identity(streams["production"]),
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False,
                native_numeric_qualification=False, compatibility_qualification=False,
                full_PyTorch_qualification=False)


def cold_failure_original(A, custody, R, scope):
    path = scope / "two-cold" / "REPORT.json"
    if not path.exists() and not path.is_symlink():
        return dict(complete_original_available=False, actual_HIA_compilation=None)
    complete = R.read_json(A, custody, path)
    value = complete["value"]
    require(value["schema"] == "heptatorch.empty-page-reclaim.actual-two-cold.v1"
            and value["status"] in ("PASS_ACTUAL_EMPTY_PAGE_RECLAIM_TWO_COLD_BUILD_ONLY",
                                   "FAIL_ACTUAL_EMPTY_PAGE_RECLAIM_COLD_PRESERVED",
                                   "FAIL_ACTUAL_EMPTY_PAGE_RECLAIM_COLD_CUSTODY_PRESERVED")
            and (type(value["actual_HIA_compilation"]) is bool or value["actual_HIA_compilation"] is None),
            "whole original experimental cold report before extracting failure fields")
    error = value.get("error")
    if error is not None:
        require(type(error) is dict and set(error) == {"type", "message", "traceback"}
                and all(type(item) is str for item in error.values()),
                "exact original error object retained without substituting the outer error")
    return dict(complete_original_available=True, original_report=complete["fact"],
                original_status=value["status"], original_error=error,
                original_retention_error=value.get("retention_error"),
                actual_HIA_compilation=value["actual_HIA_compilation"],
                no_qualification_granted=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    (A, custody, S, R, root, retained, scope, W, I, context, exe, compiled,
     P, PI, production_input_pin, preflight) = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.empty-page-reclaim.actual-source-two-cold.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  complete_python_preflight=preflight["report"],
                  complete_python_preflight_value_identity=A.identity(A.encode(preflight["value"])),
                  phases={}, phase_intents={}, complete_same_job_SOURCE=False,
                  complete_original_joint_SOURCE=False, complete_experimental_SOURCE=False,
                  complete_same_job_two_cold=False, actual_CPython_SOURCE=True,
                  actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
                  physical_relocation_verification=False, native_numeric_qualification=False,
                  compatibility_qualification=False, ordinary_public_functional_gates_complete=False,
                  original_none_backward_complete=False, original_selected_inputs_complete=False,
                  full_PyTorch_qualification=False, all14_original_limits_unchanged=True)
    exit_code = 1
    try:
        pin = W["recovery_programs"]["recover"]
        argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]),
                "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
                "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
                "--output", str(scope / "recovered")]
        report["phase_intents"]["recovery"] = dict(argv=argv, seconds=2040,
                                                   directory=str(scope / "recovery-process"))
        report["phases"]["recovery"] = run_phase(A, custody, S, R, W, root, argv,
                                                  scope / "recovery-process", 2040)
        report["complete_original_recovery"] = recovered_source(A, custody, R, scope)
        argv = [str(exe), "-I", "-S", "-B", str(root / W["core_program"]["path"]),
                "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
                "--input-sha256", W["core_input"]["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
        report["phase_intents"]["apply"] = dict(argv=argv, seconds=600,
                                                directory=str(scope / "apply-process"))
        report["phases"]["apply"] = run_phase(A, custody, S, R, W, root, argv,
                                               scope / "apply-process", 600)
        complete = read_source(A, custody, R, root, scope, W, I)
        frozen = A.decode(A.encode(complete))
        report["complete_source_readback"] = A.put(scope / "complete-source-readback.json", A.encode(frozen))
        report["complete_original_joint_SOURCE"] = True
        for phase, mode, directory in (("production", "run", "production-process"),
                                       ("production_read", "read", "production-read-process")):
            argv = [str(exe), "-I", "-S", "-B", str(root / W["production_program"]["path"]), mode,
                    "--repository", str(root), "--input", str(root / W["production_input"]["path"]),
                    "--input-sha256", W["production_input"]["sha256"],
                    "--source", str(scope / "repair/candidate"), "--output", str(scope / "reclaim")]
            report["phase_intents"][phase] = dict(argv=argv, seconds=600, directory=str(scope / directory))
            report["phases"][phase] = run_phase(A, custody, S, R, W, root, argv, scope / directory, 600)
        production = read_production(P, custody, root, scope, W, PI, production_input_pin)
        frozen_production = A.decode(A.encode(production))
        report["complete_production_readback"] = P.put_report(scope / "complete-production-readback.json",
                                                             frozen_production)
        report["complete_experimental_SOURCE"] = True
        report["explicit_behavior_changes"] = A.decode(A.encode(P.EXPECTED_BEHAVIOR_CHANGES))
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["cold"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["cold_input"]["path"]),
                "--input-sha256", W["cold_input"]["sha256"], "--repair", str(scope / "reclaim"),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(scope / "two-cold")]
        report["phase_intents"]["cold"] = dict(argv=argv, seconds=2040, directory=str(scope / "cold-process"))
        report["actual_HIA_compilation"] = None
        report["phases"]["cold"] = run_phase(A, custody, S, R, W, root, argv, scope / "cold-process", 2040)
        cold = read_cold(P, custody, R, root, scope, W, PI, exe)
        frozen_cold = A.decode(A.encode(cold))
        report["complete_cold_readback"] = P.put_report(scope / "complete-cold-readback.json", frozen_cold)
        report["actual_HIA_compilation"] = True
        require(set(report["phases"]) == set(report["phase_intents"])
                == {"recovery", "apply", "production", "production_read", "cold"},
                "only original recovery/joint SOURCE, new complete production run/read, and two cold builds")
        stopped_phases = {}
        for name in ("recovery", "apply", "production", "production_read", "cold"):
            phase, intent = report["phases"][name], report["phase_intents"][name]
            stopped = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"], intent["seconds"],
                                phase["value"], {0})
            require(A.same(stopped, phase), "full stopped receipt, exact process identities and both complete streams")
            stopped_phases[name] = stopped
        require(A.same(recovered_source(A, custody, R, scope), report["complete_original_recovery"])
                and A.same(read_source(A, custody, R, root, scope, W, I), frozen)
                and A.same(read_production(P, custody, root, scope, W, PI, production_input_pin),
                           frozen_production)
                and A.same(read_cold(P, custody, R, root, scope, W, PI, exe), frozen_cold),
                "entire stopped original86, original joint SOURCE, experimental SOURCE and cold builds repeat")
        for name, value in (("complete_source_readback", frozen),
                            ("complete_production_readback", frozen_production),
                            ("complete_cold_readback", frozen_cold)):
            pin = report[name]
            raw = custody.read(Path(pin["path"]), pin, limit=64 << 20)
            require(raw == A.encode(value), "complete saved stopped readback bytes equal original result")
        report["complete_stopped_SOURCE_and_cold"] = P.put_report(scope / "complete-stopped-source-and-cold.json",
            dict(schema="heptatorch.empty-page-reclaim.stopped-source-two-cold.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_production_readback=report["complete_production_readback"],
                complete_production_readback_identity=A.identity(A.encode(frozen_production)),
                complete_cold_readback=report["complete_cold_readback"],
                complete_cold_readback_identity=A.identity(A.encode(frozen_cold)),
                complete_recovery=report["complete_original_recovery"], complete_phases=stopped_phases,
                actual_CPython_SOURCE=True, actual_HIA_compilation=True,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                compatibility_qualification=False, ordinary_public_functional_gates_complete=False,
                physical_relocation_verification=True, full_PyTorch_qualification=False))
        report["complete_source_population"] = dict(source_files=70, recovered_client_modules=14,
            original_joint_client_modules=14, selected_original_recovery_files=86,
            original_joint_aggregate=P.BEFORE_RUNTIME, experimental_aggregate=P.AFTER_RUNTIME,
            aggregate_functions=4211, aggregate_blocks=43237, aggregate_instructions=198838,
            experimental_changed_aggregate_functions=1, unchanged_joint_aggregate_functions=4210,
            support_functions=10, experimental_changed_support_functions=0,
            external_source_call_sites=22242, changed_source_units_relative_to_joint=1,
            unchanged_joint_source_units=51, unchanged_original_objects=47,
            compiled_units_each=52, tool_processes_each=53, whole_products_each=56,
            ordinary_public_functional_gates_pending=True, compatibility_qualification_pending=True)
        report["complete_same_job_SOURCE"] = True
        report["complete_same_job_two_cold"] = True
        report["physical_relocation_verification"] = True
        report["status"] = "PASS_ACTUAL_EXPERIMENTAL_EMPTY_PAGE_SOURCE_AND_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_EXPERIMENTAL_EMPTY_PAGE_COLD_WORKFLOW_PRESERVED",
                      complete_same_job_SOURCE=False, complete_same_job_two_cold=False,
                      physical_relocation_verification=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if "cold" in report["phase_intents"]:
            try:
                observed = cold_failure_original(P, custody, R, scope)
                report["complete_original_cold_failure"] = observed
                report["actual_HIA_compilation"] = observed["actual_HIA_compilation"]
            except BaseException as evidence_error:
                report["cold_failure_retention_error"] = dict(type=type(evidence_error).__name__,
                    message=str(evidence_error), traceback=traceback.format_exc())
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = A.decode(A.encode(custody.files))
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_EXPERIMENTAL_EMPTY_PAGE_COLD_WORKFLOW_CUSTODY_PRESERVED"
            report["complete_same_job_SOURCE"] = False
            report["complete_same_job_two_cold"] = False
            report["physical_relocation_verification"] = False
            exit_code = 1
        pin = P.put_report(scope / "workflow-report.json", report)
        summary = dict(schema="heptatorch.empty-page-reclaim.cold-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       original_cold_failure=report.get("complete_original_cold_failure"),
                       cold_failure_retention_error=report.get("cold_failure_retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       explicit_behavior_changes=report.get("explicit_behavior_changes"),
                       complete_original_joint_SOURCE=report["complete_original_joint_SOURCE"],
                       complete_experimental_SOURCE=report["complete_experimental_SOURCE"],
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       complete_same_job_two_cold=report["complete_same_job_two_cold"],
                       actual_CPython_SOURCE=True, actual_HIA_compilation=report["actual_HIA_compilation"],
                       actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                       compatibility_qualification=False, ordinary_public_functional_gates_complete=False,
                       original_none_backward_complete=False, original_selected_inputs_complete=False,
                       physical_relocation_verification=report["physical_relocation_verification"],
                       full_PyTorch_qualification=False, all14_original_limits_unchanged=True)
        P.put_report(scope / "workflow-summary.json", summary)
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
