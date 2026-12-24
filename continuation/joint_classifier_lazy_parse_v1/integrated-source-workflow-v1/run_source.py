#!/usr/bin/env python3
"""Recover original86 and execute complete four-repair SOURCE composition on ARM."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/joint_classifier_lazy_parse_v1/integrated-source-workflow-v1/"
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
    require(os.uname().sysname == "Linux" and os.uname().machine == "aarch64",
            "actual ARM SOURCE-only job")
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
            and context["GITHUB_JOB"] == "joint-source"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint SOURCE job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".joint-repairs-current" and retained == workspace / ".joint-repairs-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-joint-repairs-source-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.current-core.joint-source-workflow-input.v1",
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
            and W["source_execution_only"] is True, "entire fixed dependency population and SOURCE-only scope")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["deadlines_seconds"] == {"recovery": 2040, "apply": 600},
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
    pin = W["programs"]["outer"]
    S = module(files[pin["path"]], root / pin["path"], "clone_original_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the exact original ten public fields and BASE3 environment")
    pin = W["programs"]["phase_reader"]
    R = module(files[pin["path"]], root / pin["path"], "clone_original_stopped_phase_reader")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return A, custody, S, R, root, retained, scope, W, I, context, executable, compiled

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



def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, root, retained, scope, W, I, context, exe, compiled = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.current-core.joint-repairs.actual-arm-source.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  phases={}, phase_intents={}, complete_same_job_SOURCE=False, actual_CPython_SOURCE=True,
                  actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
                  physical_relocation_verification=False, native_numeric_qualification=False,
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
        require(set(report["phases"]) == set(report["phase_intents"]) == {"recovery", "apply"},
                "only complete original recovery and the current SOURCE composition were launched")
        stopped_phases = {}
        for name in ("recovery", "apply"):
            phase, intent = report["phases"][name], report["phase_intents"][name]
            stopped = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"], intent["seconds"],
                                phase["value"], {0})
            require(A.same(stopped, phase), "full stopped receipt, exact process identities and both complete streams")
            stopped_phases[name] = stopped
        require(A.same(recovered_source(A, custody, R, scope), report["complete_original_recovery"])
                and A.same(read_source(A, custody, R, root, scope, W, I), frozen),
                "entire stopped original86 and final joint SOURCE repeat exactly")
        report["complete_stopped_SOURCE"] = A.put(scope / "complete-stopped-source-readback.json",
            A.encode(dict(schema="heptatorch.current-core.joint-repairs.arm-stopped-source.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_recovery=report["complete_original_recovery"], complete_phases=stopped_phases,
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                physical_relocation_verification=False, full_PyTorch_qualification=False)))
        report["complete_source_population"] = dict(source_files=70, recovered_client_modules=14,
            derived_eight_operation_client_modules=14, selected_original_recovery_files=86,
            aggregate_functions=4211, aggregate_blocks=43199, aggregate_instructions=198499,
            changed_aggregate_functions=7, support_functions=10, changed_support_functions=1,
            external_source_call_sites=22177, changed_object_source_units=4,
            unchanged_object_source_units=48, future_native_image_and_physical_relocations_pending=True)
        report["complete_same_job_SOURCE"] = True
        report["status"] = "PASS_ACTUAL_ARM_FOUR_REPAIR_SOURCE70_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_ARM_FOUR_REPAIR_SOURCE_PRESERVED",
                      complete_same_job_SOURCE=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_ARM_FOUR_REPAIR_SOURCE_CUSTODY_PRESERVED"
            report["complete_same_job_SOURCE"] = False
            exit_code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.current-core.joint-repairs.arm-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                       actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                       physical_relocation_verification=False, full_PyTorch_qualification=False,
                       all14_original_limits_unchanged=True)
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
