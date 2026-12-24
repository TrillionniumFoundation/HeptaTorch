#!/usr/bin/env python3
"""Same-job backward(inputs) SOURCE, two fresh53-module builds and complete stopped readback."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/public_backward_inputs_v1/reachable-blocks-v1/cold-workflow-v1/"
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

def read_python(A, custody, root, retained, scope, W, input_sha256):
    pin = W["programs"]["syntax_preflight"]
    P = module(custody.read(root / pin["path"], pin), root / pin["path"],
               "union_complete_python_preflight")
    complete = P.read_complete(root, retained, root / PREFIX / "workflow-input.json",
                               input_sha256, scope)
    report = complete["value"]
    require(report["schema"] == "heptatorch.backward-inputs.python-preflight.v1"
            and report["status"] == "PASS_COMPLETE_FIXED_RUNTIME_PYTHON_COMPILE_ONLY"
            and report["actual_CPython_compilation"] is True
            and report["project_module_imports"] == 0
            and report["project_code_executed"] is False and report["pycache_written"] is False,
            "actual complete compilation before project imports")
    raw = custody.read(scope / "python-compile-report.json", complete["report"], 64 << 20)
    require(A.same(A.decode(raw), report)
            and custody.read(scope / "python-compile.exit") == b"0\n",
            "whole stopped Python compile report and successful original exit")
    stdout = A.decode(custody.read(scope / "python-compile.stdout", limit=64 << 20))
    require(A.same(stdout, dict(status=report["status"], report=complete["report"],
                actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                numeric_qualification=False))
            and custody.read(scope / "python-compile.stderr", limit=64 << 20) == b"",
            "complete preflight stdout and empty original stderr")
    return complete


def bootstrap(args):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "actual unchanged isolated CPython3.12")
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 operator union compile-only job")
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
            and context["GITHUB_JOB"] == "backward-inputs-cold"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint SOURCE job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".backward-inputs-cold-current" and retained == workspace / ".backward-inputs-cold-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-backward-inputs-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"python-compile.stdout", "python-compile.stderr", "python-compile.exit",
                "python-compile-report.json", "workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.backward-inputs.cold-workflow-input.v1",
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
            and W["compilation_only"] is True and W["native_numeric_qualification"] is False,
            "entire fixed dependency population and explicit compile-only scope")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["deadlines_seconds"] == {"recovery": 2040, "apply": 600, "read": 600, "cold": 2040},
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
    checked_root, checked, core_compile = A.bind_input(
        root, root / W["core_input"]["path"], W["core_input"]["sha256"], custody)
    require(checked_root == root and A.same(I, checked)
            and A.same(I["programs"]["apply"], W["core_program"])
            and I["file_count"] == 149 and I["python_count"] == 78
            and I["complete_file_bytes"] == 7989975
            and A.same(core_compile, dict(path=str(root / W["core_input"]["path"]),
                **{key: W["core_input"][key] for key in ("blob_sha", "bytes", "sha256")})),
            "entire repaired149/78 core closure and exact whole input")
    registry = {pin["path"]: pin for pin in W["files"]}
    require(all(pin["path"] in registry and A.same(registry[pin["path"]], pin) for pin in I["fixed_dependencies"])
            and A.same(registry[W["core_input"]["path"]], W["core_input"]),
            "complete union closure retained without substituting any fixed dependency")
    original = A.decode(files[W["original_source_workflow_input"]["path"]])
    require(original["deadlines_seconds"] == {"recovery": 2040, "apply": 600}
            and original["execution"]["architecture"] == "aarch64"
            and original["execution"]["runner"] == "ubuntu-24.04-arm"
            and W["execution"]["architecture"] == "x86_64"
            and W["execution"]["runner"] == "ubuntu-24.04"
            and A.same({key: W["budgets"][key] for key in original["budgets"]}, original["budgets"])
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in original["files"]),
            "every original integrated SOURCE dependency, architecture and budget retained")
    for key in ("recovery_input", "recovery_program_files", "recovery_programs",
                "retained_commit", "retained_tree", "retained_files", "public_context_fields"):
        require(A.same(W[key], original[key]), "complete unchanged recovery/source contract " + key)
    for key in ("outer", "phase_reader", "supervisor", "original_emitter"):
        require(A.same(W["programs"][key], original["programs"][key]),
                "complete unchanged original supervision/helper " + key)
    pin = W["programs"]["outer"]
    S = module(files[pin["path"]], root / pin["path"], "clone_original_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the exact original ten public fields and BASE3 environment")
    pin = W["programs"]["phase_reader"]
    R = module(files[pin["path"]], root / pin["path"], "clone_original_stopped_phase_reader")
    cold = A.decode(files[W["cold_input"]["path"]])
    require(A.same(cold["source_input"], W["core_input"])
            and A.same(cold["programs"]["apply"], W["core_program"])
            and A.same(cold["programs"]["cold"], W["programs"]["cold"])
            and all(A.same(registry.get(pin["path"]), pin) for pin in cold["files"])
            and cold["cold_count"] == 2 and cold["processes_each"] == 54
            and cold["products_each"] == 57 and cold["external_source_call_sites"] == 22396
            and cold["unchanged_object_count"] == 46
            and A.same(cold["runtime_counts"], I["runtime_counts"]),
            "complete same-job two-cold closure and exact new union source")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    syntax = read_python(A, custody, root, retained, scope, W, args.input_sha256)
    return A, custody, S, R, root, retained, scope, W, I, context, executable, compiled, syntax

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
    pin = W["programs"]["source_phase"]
    source = module(custody.read(root / pin["path"], pin, 1 << 20),
                    root / pin["path"], "backward_inputs_pure_stopped_source")
    require(A.same(source.CORE_INPUT, W["core_input"])
            and A.same(source.CORE_APPLY, W["core_program"]),
            "same complete unchanged original SOURCE producer and input")
    return source.read_source(A, custody, R, root, scope, W, I)


def read_cold(A, custody, S, R, root, scope, W, I):
    pin = W["cold_input"]
    J = A.decode(custody.read(root / pin["path"], pin, 2 << 20))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and J["cold_count"] == 2 and J["processes_each"] == 54
            and J["products_each"] == 57 and J["external_source_call_sites"] == 22396
            and J["unchanged_object_count"] == 46,
            "same complete current union cold input")
    p = W["programs"]["cold"]
    Q = module(custody.read(root / p["path"], p, 1 << 20), root / p["path"], "union_complete_cold_reader")
    value = Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)
    require(value["status"] == "PASS_COMPLETE_STOPPED_BACKWARD_INPUTS_TWO_COLD_ONLY"
            and value["actual_HIA_compilation"] is True
            and value["actual_native_application_executed"] is False and value["actual_Torch"] is False
            and value["numeric_qualification"] is False and value["full_PyTorch_qualification"] is False
            and value["all108_processes_stopped"] is True and value["all114_product_instances_read"] is True
            and value["all46_original_objects_exact_each"] is True and value["physical_relocations_each"] == 22396,
            "entire actual current compilation and whole stopped products")
    saved = value["report"]
    expected = dict(status=saved["value"]["status"],
        report={key: saved[key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_compilation=True, actual_native_application_executed=False,
        actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "cold-process/runner.stdout", limit=64 << 20)), expected),
            "whole original cold stdout names the exact full report")
    custody.stable()
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, root, retained, scope, W, I, context, exe, compiled, syntax = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.backward-inputs.actual-source-and-cold.v1", status="RUNNING",
        actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
        complete_prior_python_preflight=syntax, phases={}, phase_intents={},
        complete_same_job_SOURCE=False, complete_same_job_two_cold=False, actual_CPython_SOURCE=True,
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
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["source_phase"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
                "--input-sha256", W["core_input"]["sha256"],
                "--program-sha256", W["programs"]["source_phase"]["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
        report["phase_intents"]["apply"] = dict(argv=argv, seconds=600,
                                                directory=str(scope / "apply-process"))
        report["phases"]["apply"] = run_phase(A, custody, S, R, W, root, argv,
                                               scope / "apply-process", 600)
        read_argv = list(argv)
        require(read_argv[5] == "run", "one fixed producer mode")
        read_argv[5] = "read"
        report["phase_intents"]["read"] = dict(argv=read_argv, seconds=600,
                                               directory=str(scope / "read-process"))
        report["phases"]["read"] = run_phase(A, custody, S, R, W, root, read_argv,
                                              scope / "read-process", 600)
        complete = read_source(A, custody, R, root, scope, W, I)
        frozen = A.decode(A.encode(complete))
        report["complete_source_readback"] = A.put_report(
            scope / "complete-source-readback.json", A.encode(frozen))
        report["complete_same_job_SOURCE"] = True
        pin = W["programs"]["cold"]
        argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]),
                "--repository", str(root), "--input", str(root / W["cold_input"]["path"]),
                "--input-sha256", W["cold_input"]["sha256"], "--repair", str(scope / "repair"),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(scope / "cold")]
        report["phase_intents"]["cold"] = dict(argv=argv, seconds=2040,
                                               directory=str(scope / "cold-process"))
        report["actual_HIA_compilation"] = None
        report["phases"]["cold"] = run_phase(A, custody, S, R, W, root, argv,
                                              scope / "cold-process", 2040)
        cold = A.decode(A.encode(read_cold(A, custody, S, R, root, scope, W, I)))
        report["complete_cold_readback"] = A.put_report(
            scope / "complete-cold-readback.json", A.encode(cold))
        report["actual_HIA_compilation"] = True
        require(set(report["phases"]) == set(report["phase_intents"]) == {"recovery", "apply", "read", "cold"},
                "only original recovery, independent union run/read and bounded two-cold were launched")
        stopped_phases = {}
        for name in ("recovery", "apply", "read", "cold"):
            phase, intent = report["phases"][name], report["phase_intents"][name]
            stopped = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"], intent["seconds"],
                                phase["value"], {0})
            require(A.same(stopped, phase), "full stopped receipt, exact process identities and both complete streams")
            stopped_phases[name] = stopped
        require(A.same(recovered_source(A, custody, R, scope), report["complete_original_recovery"])
                and A.same(read_source(A, custody, R, root, scope, W, I), frozen)
                and A.same(read_python(A, custody, root, retained, scope, W, args.input_sha256), syntax)
                and A.same(read_cold(A, custody, S, R, root, scope, W, I), cold),
                "whole stopped original86, compile closure and complete union readbacks repeat exactly")
        report["complete_stopped_SOURCE"] = A.put_report(
            scope / "complete-stopped-source-readback.json",
            A.encode(dict(schema="heptatorch.backward-inputs.arm-stopped-source.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_recovery=report["complete_original_recovery"],
                complete_phases={name: stopped_phases[name] for name in ("recovery", "apply", "read")},
                complete_prior_compile_report=syntax["report"],
                whole170_outputs_re_read=True, parent_reexecutes_model_controls=False,
                original_run_limit_seconds=600, independent_read_limit_seconds=600,
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                physical_relocation_verification=False, full_PyTorch_qualification=False)))
        report["complete_stopped_SOURCE_and_cold"] = A.put_report(
            scope / "complete-stopped-backward-inputs-two-cold.json",
            A.encode(dict(schema="heptatorch.backward-inputs.stopped-source-and-cold.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_cold_readback=report["complete_cold_readback"],
                complete_cold_readback_identity=A.identity(A.encode(cold)),
                complete_phases=stopped_phases, exact_context_record=context_pin,
                complete_prior_compile_report=syntax["report"],
                all108_tool_processes_stopped=True, all114_product_instances_read=True,
                physical_relocations_each=22396, all46_original_objects_exact_each=True,
                all14_original_limits_unchanged=True, source_controls_recomputed_only_in_run_and_read=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=True,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)))
        report["complete_source_population"] = dict(
            recovered_source_files=70, recovered_client_modules=14, original_recovery_files=86,
            original_joint_source_files=70, original_joint_client_files=14,
            final_source_files=71, final_public_client_files=14, whole_source_output_files=170,
            complete_core_fixed_dependencies=149, complete_core_python=78,
            all404_core_files_and_nine_fields_stable=True,
            original_joint_complete_SOURCE_families=5, original_joint_readonly_observations=400,
            original_None_source_observations=108, new_inputs_source_observations=64,
            new_inputs_client_mutants=6, complete_typed_HIA_functions=21, typed_HIA_mutants=8,
            complete_new_function_reachability=19, original_unreachable_block_refusals=2,
            preserved_None_cases=28, preserved_None_backward_attempts=46,
            new_inputs_cases=35, new_inputs_backward_attempts=48,
            aggregate_functions=4230, aggregate_blocks=43413, aggregate_instructions=199405,
            source_units=53, external_source_call_sites=22396, unchanged_original_object_sources=46,
            added_source_unit="public_backward_inputs_v1", all_numeric_tests_still_require_new_execution=True)
        report["complete_same_job_SOURCE"] = True
        report["complete_same_job_two_cold"] = True
        report["physical_relocation_verification"] = True
        report["observed_union_images"] = cold["observed_images"]
        report["status"] = "PASS_ACTUAL_BACKWARD_INPUTS_SOURCE_AND_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_BACKWARD_INPUTS_SOURCE_AND_COLD_PRESERVED",
                      complete_same_job_two_cold=False, physical_relocation_verification=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if (scope / "cold/REPORT.json").is_file():
            try:
                partial = R.read_json(A, custody, scope / "cold/REPORT.json")
                report["failed_cold_original_report"] = partial["fact"]
                observed = partial["value"]["actual_HIA_compilation"]
                require(observed is None or type(observed) is bool, "exact cold observation tri-state")
                report["actual_HIA_compilation"] = observed
            except BaseException as retained_error:
                report["failed_cold_read_error"] = dict(type=type(retained_error).__name__,
                    message=str(retained_error), traceback=traceback.format_exc())
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_BACKWARD_INPUTS_SOURCE_AND_COLD_CUSTODY_PRESERVED"
            report["complete_same_job_SOURCE"] = False
            report["complete_same_job_two_cold"] = False
            report["physical_relocation_verification"] = False
            exit_code = 1
        pin = A.put_report(scope / "workflow-report.json", A.encode(report))
        cold_summary = dict(schema="heptatorch.backward-inputs.cold-evidence-summary.v1",
            status=report["status"], complete_workflow_report=pin,
            complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
            complete_same_job_two_cold=report["complete_same_job_two_cold"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_native_application_executed=False, actual_Torch=False,
            native_numeric_qualification=False, full_PyTorch_qualification=False,
            fixed_runtime=I["expected_runtime"], fixed_runtime_counts=I["runtime_counts"],
            observed_union_images=report.get("observed_union_images"),
            verified_tool_processes=108 if report["complete_same_job_two_cold"] else None,
            verified_whole_product_instances=114 if report["complete_same_job_two_cold"] else None,
            physical_relocations_each=22396 if report["complete_same_job_two_cold"] else None,
            unchanged_original_objects_each=46 if report["complete_same_job_two_cold"] else None,
            all14_original_limits_unchanged=True, original_deadlines_unchanged=True,
            source_report=report.get("complete_source_readback"),
            cold_report=report.get("complete_cold_readback"),
            failure=report.get("primary"), retention_error=report.get("retention_error"),
            failed_cold_original_report=report.get("failed_cold_original_report"))
        A.put_report(scope / "cold-qualification-summary.json", A.encode(cold_summary))
        summary = dict(schema="heptatorch.backward-inputs.cold-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       complete_same_job_two_cold=report["complete_same_job_two_cold"],
                       observed_union_images=report.get("observed_union_images"),
                       actual_CPython_SOURCE=True, actual_HIA_compilation=report["actual_HIA_compilation"],
                       actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                       physical_relocation_verification=report["physical_relocation_verification"],
                       full_PyTorch_qualification=False,
                       all14_original_limits_unchanged=True)
        A.put_report(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
