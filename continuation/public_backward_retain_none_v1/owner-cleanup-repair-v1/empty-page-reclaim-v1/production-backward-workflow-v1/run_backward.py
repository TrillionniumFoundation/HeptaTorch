#!/usr/bin/env python3
"""Bind the experimental single-entry producer and two cold builds to the original public backward28/46 lifecycle."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/"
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
            and context["GITHUB_JOB"] == "empty-page-backward"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint cold job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".empty-page-backward-current" and retained == workspace / ".empty-page-backward-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-empty-page-backward-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr",
            "preflight-report.json", "preflight.stdout", "preflight.stderr", "preflight.exit"},
            "fresh evidence scope with only the exact completed stdlib preflight outputs")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.empty-page-reclaim.backward-workflow-input.v1",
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
            and W["source_execution_only"] is False and W["compilation_only"] is False, "entire fixed dependency population and compilation-only scope")
    preflight_raw = custody.read(scope / "preflight-report.json", limit=2 << 20)
    preflight = A.decode(preflight_raw)
    require(preflight["schema"] == "heptatorch.public-backward-retain-none.runtime-preflight.v1"
            and preflight["status"] == "PASS_ACTUAL_COMPLETE_RUNTIME_CPYTHON_COMPILE_ONLY"
            and preflight["actual_CPython"] is True and preflight["primary"] is None
            and preflight["failures"] == []
            and all(preflight[key] is False for key in ("actual_SOURCE_controls", "actual_HIA",
                "actual_Torch", "native_numeric_qualification", "full_PyTorch_qualification"))
            and A.same(preflight["actual_context"], context)
            and A.same(preflight["input_fact"], custody.files[str(path)])
            and A.same(preflight["complete_compiled_python"], compiled)
            and A.same([row["pin"] for row in preflight["files"]], W["files"])
            and preflight["complete_runtime_file_count"] == W["file_count"]
            and preflight["compiled_python_count"] == W["python_count"]
            and preflight["complete_file_bytes"] == W["full_file_bytes"],
            "full actual stdlib-only runtime compilation precedes every project import")
    for row in preflight["files"]:
        require(row["complete_read"] is True and row["error"] is None
                and row["python"] is row["pin"]["path"].endswith(".py")
                and row["compiled"] is row["python"]
                and A.same(row["fact"], custody.files[str(root / row["pin"]["path"])]),
                "each complete preflight file retains all nine fields and its actual compile outcome")
    require(custody.read(scope / "preflight.stderr", limit=2 << 20) == b""
            and custody.read(scope / "preflight.exit", limit=32) == b"0\n"
            and A.same(A.decode(custody.read(scope / "preflight.stdout", limit=2 << 20)),
                dict(status=preflight["status"], report=A.identity(preflight_raw),
                     files=W["file_count"], compiled=W["python_count"], failures=0,
                     actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False)),
            "complete successful preflight stdout/stderr/original exit are independently read")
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
    P = module(files[pin["path"]], root / pin["path"], "empty_page_backward_source_producer")
    _, PI, production_input_pin = P.bind_input(root, root / W["production_input"]["path"],
        W["production_input"]["sha256"], custody, root / pin["path"])
    require(A.same(PI, A.decode(files[W["production_input"]["path"]]))
            and A.same(PI["programs"]["apply"], W["production_program"]),
            "separate complete experimental SOURCE producer input")
    J = A.decode(files[W["cold_input"]["path"]])
    require(A.same(J["source_input"], W["production_input"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and A.same(J["programs"]["apply"], W["production_program"])
            and A.same(J["programs"]["supervisor"], W["programs"]["supervisor"]),
            "whole joint cold input binds the same source, program and original supervisor")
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
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return (A, custody, S, R, root, retained, scope, W, I, context, executable, compiled,
            P, PI, production_input_pin)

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


def client_source(A, custody, root, scope, W):
    cp, ip = W["client_program"], W["client_input"]
    C = module(custody.read(root / cp["path"], cp, 1 << 20), root / cp["path"], "backward_actual_source_reader")
    raw = custody.read(root / ip["path"], ip, 1 << 20)
    CI = A.decode(raw)
    value = C.read_source_report(A, custody, root, CI,
        dict(path=str(root / ip["path"]), **A.identity(raw)), scope / "backward-client")
    require(value["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_RETAIN_NONE_SOURCE_ONLY"
            and value["value"]["HIA_modified"] is False
            and value["value"]["complete_source_controls"]["whole_after_observations"] == 108,
            "complete same-job client108+108/5 SOURCE before any public native invocation")
    return value


def current_reference(A, custody, root, scope, W):
    pin, ip = W["reference_program"], W["reference_input"]
    F = module(custody.read(root / pin["path"], pin, 1 << 20), root / pin["path"], "backward_actual_reference")
    value = F.read_complete_reference(str(root), str(root / ip["path"]), ip["sha256"],
                                      str(scope / "private-reference"), scope / "reference")
    require(value["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_REFERENCE_ONLY"
            and value["family"]["case_count"] == 28 and value["family"]["backward_attempts"] == 46,
            "all original28/46 actual fixed-wheel outcomes independently read")
    return value


def current_native(A, custody, root, scope, W, label, image, admission, reference_family_pin):
    pin, ip = W["native_program"], W["native_input"]
    N = module(custody.read(root / pin["path"], pin, 1 << 20), root / pin["path"], "backward_actual_native_reader")
    I = A.decode(custody.read(root / ip["path"], ip, 1 << 20))
    binary_pin = {k:image[k] for k in ("blob_sha","bytes","sha256")}
    value = N.read_native(A, custody, I, root, Path(image["path"]), binary_pin,
        scope / "reference/reference.json", reference_family_pin, scope / ("native-" + label), admission)
    require(value["status"] == "PASS_COMPLETE_STOPPED_PUBLIC_BACKWARD28_46"
            and value["actual_native_HIA"] is True and value["native_numeric_qualification"] is True
            and value["full_PyTorch_qualification"] is False, "complete original public native stopped gate")
    return value


def read_owner_cleanup_source(A, custody, root, scope, W):
    pin = W["native_program"]
    N = module(custody.read(root / pin["path"],pin,1 << 20),
               root / pin["path"],"backward_owner_cleanup_source_readback")
    path = scope / "owner-cleanup-source.json"
    raw = custody.read(path,limit=2 << 20)
    value = A.decode(raw)
    require(value["schema"] == "heptatorch.public-backward-retain-none.owner-cleanup-source.v1"
            and value["status"] == "PASS_OWNER_CLEANUP_DIAGNOSTIC_SOURCE_ONLY"
            and value["control_count"] == 10 and value["positive"] == 1
            and value["rejected_nonempty_tables"] == 8 and value["rejected_geometry_holds"] == 1
            and len(value["complete_controls"]) == 10
            and value["synthetic_serialization_only"] is True
            and all(value[key] is False for key in
                ("actual_HIA","actual_Torch","native_numeric_qualification"))
            and A.same(value,N.owner_cleanup_source_controls(A)),
            "complete diagnostic serialization controls and strict original zero gate replay")
    return dict(report=dict(path=str(path),**A.identity(raw)),complete_source_controls=value)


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
    for name in ("repository","input","input-sha256","retained-root","scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    (A, custody, S, R, root, retained, scope, W, I, context, exe, compiled,
     P, PI, production_input_pin) = bootstrap(args)
    fp = W["reference_program"]
    F = module(custody.read(root / fp["path"], fp, 1 << 20), root / fp["path"], "backward_bound_report_writer")
    put = lambda path,value: F.put_report(A,path,A.encode(value))
    require(W["phase_deadlines_seconds"] == {
        "client_source":600,"reference_source":600,"reference_prepare":2040,
        "actual_reference":2040,"native_each":600}
        and W["case_count"] == 28 and W["backward_attempts_each_image"] == 46
        and W["original_None_refusals_each_image"] == 2 and W["native_images"] == 2,
        "fixed complete actual comparison census and original supervisor budgets")
    context_pin = put(scope / "current-job.json",context)
    report = dict(schema="heptatorch.empty-page-reclaim.actual-backward-workflow.v1",
        status="ENTERED_ONCE", context=context, context_record=context_pin,
        complete_compiled_python=compiled,
        complete_preflight=A.decode(custody.read(scope / "preflight-report.json", limit=2 << 20)),
        phases={}, phase_intents={}, readbacks={},
        primary_failure=None, retention_failures=[], actual_CPython=True,
        actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
        HIA_modified_by_backward_repair=False, experimental_HIA_source_changed=True,
        experimental_source_identity=P.AFTER_RUNTIME,
        explicit_behavior_changes=A.decode(A.encode(P.EXPECTED_BEHAVIOR_CHANGES)),
        native_numeric_qualification=False, ordinary_backward_qualification=False,
        compatibility_qualification=False, full_PyTorch_qualification=False)
    primary, images, admission, reference_family_pin = None, None, None, None
    def phase(name, argv, directory, seconds, *, base=False, shell=False):
        report["phase_intents"][name] = dict(argv=argv,directory=str(directory),seconds=seconds)
        report["phases"][name] = run_phase(A,custody,S,R,W,root,argv,directory,seconds,
                                           base_environment=base,shell=shell)
    def keep(name, value):
        frozen = A.decode(A.encode(value))
        report["readbacks"][name] = put(scope / ("readback-" + name + ".json"), frozen)
        return frozen
    try:
        rp, ri = W["recovery_programs"]["recover"], W["recovery_input"]
        phase("recovery",[str(exe),"-I","-S","-B",str(root / rp["path"]),
            "--repository",str(root),"--input",str(root / ri["path"]),"--input-sha256",ri["sha256"],
            "--retained-root",str(retained),"--output",str(scope / "recovered")],
            scope / "recovery-process",2040)
        original_recovery = keep("recovery",recovered_source(A,custody,R,scope))
        cp, ci = W["core_program"], W["core_input"]
        phase("joint-source",[str(exe),"-I","-S","-B",str(root / cp["path"]),
            "--repository",str(root),"--input",str(root / ci["path"]),"--input-sha256",ci["sha256"],
            "--source",str(scope / "recovered/source70"),"--client",str(scope / "recovered/hardsigmoid-client14"),
            "--output",str(scope / "repair")],scope / "apply-process",600)
        source = keep("joint-source",read_source(A,custody,R,root,scope,W,I))
        for name,mode,directory in (("production","run","production-process"),
                                     ("production_read","read","production-read-process")):
            pp,pi = W["production_program"],W["production_input"]
            phase(name,[str(exe),"-I","-S","-B",str(root / pp["path"]),mode,
                "--repository",str(root),"--input",str(root / pi["path"]),"--input-sha256",pi["sha256"],
                "--source",str(scope / "repair/candidate"),"--output",str(scope / "reclaim")],
                scope / directory,600)
        production = keep("production",read_production(P,custody,root,scope,W,PI,production_input_pin))
        cp, ci = W["client_program"], W["client_input"]
        phase("client-source",[str(exe),"-I","-S","-B",str(root / cp["path"]),
            "--repository",str(root),"--input",str(root / ci["path"]),"--input-sha256",ci["sha256"],
            "--output",str(scope / "backward-client")],scope / "client-source-process",600,base=True)
        client = keep("client-source",client_source(A,custody,root,scope,W))
        admission = dict(path=client["report"]["path"],pin={k:client["report"][k] for k in ("blob_sha","bytes","sha256")})
        fp, fi = W["reference_program"], W["reference_input"]
        phase("reference-source",[str(exe),"-I","-S","-B",str(root / fp["path"]),"source",
            "--repository",str(root),"--input",str(root / fi["path"]),"--input-sha256",fi["sha256"],
            "--output",str(scope / "reference-source")],scope / "reference-source-process",600,base=True)
        refsource = R.read_json(A,custody,scope / "reference-source/report.json")
        require(refsource["value"]["status"] == "PASS_COMPLETE_REFERENCE_PLAN_SOURCE_ONLY"
                and refsource["value"]["case_count"] == 28 and refsource["value"]["backward_attempts"] == 46
                and refsource["value"]["actual_Torch_executed"] is False
                and refsource["value"]["terminal_contract"]["status"] ==
                    "PASS_COMPLETE_TERMINAL_CONTRACT_SOURCE_ONLY"
                and refsource["value"]["terminal_contract"]["control_count"] == 16
                and refsource["value"]["terminal_contract"]["rejected_mutations"] == 14,
                "complete original reference plan SOURCE before preparation")
        report["reference_source"] = refsource
        pin = W["programs"]["private_cache_source"]
        cache = module(custody.read(root / pin["path"],pin),root / pin["path"],"backward_original_private_cache_source")
        cache_value = A.decode(A.encode(cache.run_source(A,custody,root,scope / "private-cache-source")))
        require(A.same(cache_value,cache.read_source(A,custody,root,scope / "private-cache-source")),
                "complete original private-cache SOURCE and stopped reader")
        keep("private-cache-source",cache_value)
        np = W["native_program"]
        native_source = module(custody.read(root / np["path"],np,1 << 20),
                               root / np["path"],"backward_owner_cleanup_source")
        diagnostic_controls = A.decode(A.encode(native_source.owner_cleanup_source_controls(A)))
        put(scope / "owner-cleanup-source.json",diagnostic_controls)
        owner_cleanup_source = keep("owner-cleanup-source",
            read_owner_cleanup_source(A,custody,root,scope,W))
        cp, ci = W["programs"]["cold"], W["cold_input"]
        report["actual_HIA_compilation"] = None
        phase("cold",[str(exe),"-I","-S","-B",str(root / cp["path"]),"run",
            "--repository",str(root),"--input",str(root / ci["path"]),"--input-sha256",ci["sha256"],
            "--repair",str(scope / "reclaim"),"--compiler",str(scope / "recovered/toolchain/stack-module-compiler"),
            "--linker",str(scope / "recovered/toolchain/stack-linker-session"),"--output",str(scope / "two-cold")],
            scope / "cold-process",2040)
        cold = keep("cold",read_cold(P,custody,R,root,scope,W,PI,exe))
        report["actual_HIA_compilation"] = True
        images = [value["products"]["heptatorch"] for value in cold["complete_cold_builds"]]
        require(len(images) == 2 and all(images[0][k] == images[1][k] for k in ("blob_sha","bytes","sha256")),
                "both independently compiled actual current images have the same complete identity")
        pp = W["programs"]["prepare_reference"]
        phase("reference-prepare",["/bin/bash",str(root / pp["path"]),str(root),str(scope / "private-reference")],
            scope / "reference-prepare-process",2040,shell=True)
        report["actual_Torch"] = None
        phase("actual-reference",[str(exe),"-I","-S","-B",str(root / fp["path"]),"run",
            "--repository",str(root),"--input",str(root / fi["path"]),"--input-sha256",fi["sha256"],
            "--reference-root",str(scope / "private-reference"),"--output",str(scope / "reference")],
            scope / "reference-process",2040)
        reference = keep("reference",current_reference(A,custody,root,scope,W))
        report["actual_Torch"] = True
        reference_family_pin = A.identity(custody.read(scope / "reference/reference.json",limit=64<<20))
        native_results = {}
        for label,image in zip(("a","b"),images):
            np,ni = W["native_program"],W["native_input"]
            phase("native-" + label,[str(exe),"-I","-S","-B",str(root / np["path"]),"run",
                "--repository",str(root),"--input",str(root / ni["path"]),"--input-sha256",ni["sha256"],
                "--binary",image["path"],"--binary-pin",json.dumps({k:image[k] for k in ("blob_sha","bytes","sha256")},sort_keys=True),
                "--reference",str(scope / "reference/reference.json"),"--reference-pin",json.dumps(reference_family_pin,sort_keys=True),
                "--client-admission",json.dumps(admission,sort_keys=True),"--output",str(scope / ("native-" + label))],
                scope / ("native-" + label + "-process"),600,base=True)
            native_results[label] = keep("native-" + label,current_native(
                A,custody,root,scope,W,label,image,admission,reference_family_pin))
            report["actual_HIA_execution"] = True
        def numerical(value):
            return [row["case_result"] for row in value["phases"]["after"]["complete_cases"]]
        require(A.same(numerical(native_results["a"]),numerical(native_results["b"])),
                "all28 actual public numerical/lifecycle/error observations equal across independent images")
        report["complete_numerical_comparison"] = put(scope / "comparison28.json",
            dict(schema="heptatorch.public-backward-retain-none.two-image-comparison.v1",
                case_count=28,backward_attempts_each=46,original_None_refusals_each=2,
                original_reference=reference["family"],native_a=numerical(native_results["a"]),
                native_b=numerical(native_results["b"]),all_comparable_values_equal=True,
                exact_error_text_between_Torch_and_native_qualified=False,
                actual_HIA=True,actual_Torch=True,full_PyTorch_qualification=False))
        require(A.same(recovered_source(A,custody,R,scope),original_recovery)
                and A.same(read_source(A,custody,R,root,scope,W,I),source)
                and A.same(read_production(P,custody,root,scope,W,PI,production_input_pin),production)
                and A.same(read_cold(P,custody,R,root,scope,W,PI,exe),cold)
                and A.same(client_source(A,custody,root,scope,W),client)
                and A.same(current_reference(A,custody,root,scope,W),reference)
                and A.same(cache.read_source(A,custody,root,scope / "private-cache-source"),cache_value)
                and A.same(read_owner_cleanup_source(A,custody,root,scope,W),owner_cleanup_source),
                "all original source, client, cache, cold and private-reference readbacks unchanged")
        for label,image in zip(("a","b"),images):
            require(A.same(current_native(A,custody,root,scope,W,label,image,admission,reference_family_pin),
                           native_results[label]), "all original native evidence repeats exactly after both processes stopped")
        for name,intent in report["phase_intents"].items():
            stopped=R.stopped(A,custody,S,Path(intent["directory"]),intent["argv"],intent["seconds"],
                              report["phases"][name]["value"],{0})
            require(A.same(stopped,report["phases"][name]),"every original phase receipt/streams and exact incarnation stopped")
        report["native_numeric_qualification"] = True
        report["ordinary_backward_qualification"] = True
        report["status"] = "PASS_ACTUAL_EXPERIMENTAL_EMPTY_PAGE_BACKWARD_TWO_COLD_FIXED_TORCH28_46"
    except BaseException as error:
        primary=error
        report["primary_failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        put(scope / "FAILURE.json",report["primary_failure"])
        if "cold" in report["phase_intents"]:
            try:
                observed = cold_failure_original(P,custody,R,scope)
                report["complete_original_cold_observation"] = observed
                report["actual_HIA_compilation"] = observed["actual_HIA_compilation"]
            except BaseException as evidence_error:
                report["retention_failures"].append(dict(type=type(evidence_error).__name__,
                    message=str(evidence_error),traceback=traceback.format_exc()))
    finally:
        for role,path in (("actual_Torch",scope / "reference/report.json"),
                          ("actual_HIA_execution",scope / "native-a/report.json"),
                          ("actual_HIA_execution",scope / "native-b/report.json")):
            if path.is_file():
                try:
                    value=A.decode(custody.read(path,limit=64<<20))
                    field="actual_Torch_executed" if role == "actual_Torch" else "actual_native_HIA"
                    require(type(value[field]) is bool or (role == "actual_Torch" and value[field] is None),
                            "complete saved actual execution state; missing child evidence remains unknown")
                    report[role] = value[field] if role == "actual_Torch" else report[role] or value[field]
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary=error
        try:
            custody.stable()
            report["all_input_bytes_and_nine_fields_unchanged"]=True
            report["complete_input_custody"]=custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary=error
        if primary is not None:
            report["native_numeric_qualification"]=False
            report["ordinary_backward_qualification"]=False
            report["status"]="FAIL_ACTUAL_EXPERIMENTAL_EMPTY_PAGE_BACKWARD_WORKFLOW_PRESERVED"
        pin=put(scope / "workflow-report.json",report)
        summary=dict(schema="heptatorch.empty-page-reclaim.backward-workflow-summary.v1",
            status=report["status"],report=pin,primary_failure=report["primary_failure"],
            retention_failures=report["retention_failures"],case_count=28,backward_attempts_each_image=46,
            before_None_refusals_each_image=2,native_images=2,
            actual_CPython=True,actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_HIA_execution=report["actual_HIA_execution"],actual_Torch=report["actual_Torch"],
            native_numeric_qualification=report["native_numeric_qualification"],
            ordinary_backward_qualification=report["ordinary_backward_qualification"],
            original_cold_observation=report.get("complete_original_cold_observation"),
            HIA_modified_by_backward_repair=False,experimental_HIA_source_changed=True,
            experimental_source_identity=P.AFTER_RUNTIME,
            explicit_behavior_changes=report["explicit_behavior_changes"],
            compatibility_qualification=False,full_PyTorch_qualification=False)
        put(scope / "workflow-summary.json",summary)
        print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return 0 if primary is None else 1


if __name__ == "__main__":
    raise SystemExit(main())
