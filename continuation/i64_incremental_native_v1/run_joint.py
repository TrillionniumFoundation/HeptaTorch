#!/usr/bin/env python3
"""Execute same-job I64 SOURCE, two colds, fixed Torch and three independently stopped native families."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_incremental_native_v1/"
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
            and context["GITHUB_JOB"] == ("i64-source" if source_mode else "i64-native")
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current I64 job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    current_name = ".i64-source-current" if source_mode else ".i64-current"
    retained_name = ".i64-source-retained" if source_mode else ".i64-retained"
    scope_prefix = "heptatorch-i64-source-" if source_mode else "heptatorch-i64-native-"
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
    require(W["schema"] == "heptatorch.i64-incremental.actual-workflow-input.v1", "wrapper input schema")
    ap = W["repair_programs"]["apply"]
    ar = (root / ap["path"]).read_bytes()
    require(identity(ar) == {k: ap[k] for k in ("blob_sha", "bytes", "sha256")},
            "whole fixed repair implementation before import")
    A = module(ar, root / ap["path"], "_i64_complete_composed_source")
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
    S = module(files[sp["path"]], root / sp["path"], "_i64_complete_outer_supervision")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS), "exact original ten public fields")
    require(S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8",
                LC_ALL="C.UTF-8", **context), "actual public context and BASE3 only")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable)
    return A, custody, S, root, retained, scope, W, R, I, context, executable, compiled



def run_phase(A, custody, S, R, W, root, argv, directory, seconds,
              allowed=(0,), *, base_environment=False, empty_stderr=True, shell=False):
    require(not directory.exists() and directory.parent.is_dir(), "fresh original phase supervisor path")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 worker600")
        pin = W["repair_programs"]["supervisor"]
        original = module(custody.read(root / pin["path"], pin), root / pin["path"], "_i64_original_BASE3_supervisor")
        directory.mkdir(mode=0o700)
        with (directory / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = original.execute(argv, directory, seconds, cwd=root, mirror_stderr=False)
        require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20) ==
                custody.read(directory / "runner.stdout", limit=64 << 20),
                "original complete BASE3 stdout mirror")
    elif shell:
        require(seconds == 2040 and argv[0] == "/bin/bash" and len(argv) == 4,
                "one fixed complete reference preparation shell")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    elif seconds == 6900:
        require(argv[5] == "run" and argv[4] == str(root / W["reference_programs"]["reference"]["path"]),
                "eleven original600 reference children plus300 parent verification bound")
        directory.mkdir(mode=0o700)
        returned = S.execute(argv, directory, seconds, cwd=str(root),
                             mirror_stderr=False, mirror_stdout=False)
    else:
        require(seconds in (600, 2040), "original bounded SOURCE and current cold phases")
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


def load_reader(A, custody, root, W):
    pin = W["programs"]["read_outputs"]
    return module(custody.read(root / pin["path"], pin), root / pin["path"], "_i64_full_stopped_evidence_reader")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("source", "native"), required=True)
    for key in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    A, custody, S, root, retained, scope, W, recovery, I, context, exe, compiled = bootstrap(args)
    R = load_reader(A, custody, root, W)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "actual ten public fields retained without extra environment")
    report = dict(schema="heptatorch.i64-incremental.actual-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin,
                  execution_mode=args.mode, actual_machine=os.uname().machine,
                  complete_compiled_python=compiled, phases={}, native_family_failures=[],
                  both_actual_HIA_cold_builds_complete=False,
                  all_required_Torch_observations_complete=False,
                  all_required_native_families_complete=False,
                  raw_protocol_numerical_qualification=False, public_frontend_finite_qualification=False,
                  source_semantics_commit=W["source_semantics_commit"],
                  actual_oracle_build_commit=W["actual_oracle_build_commit"],
                  target_source_version_equivalence_qualified=False,
                  scalar_mixed_dtype_autograd_inplace_out_qualified=False,
                  exact_Torch_error_text_qualified=False, full_pytorch_rewrite_complete=False,
                  historical_qualification_transferred=False)
    complete, exit_code = {}, 1
    try:
        pin = W["recovery_programs"]["recover"]
        argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]),
                "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
                "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
                "--output", str(scope / "recovered")]
        report["phases"]["recovery"] = run_phase(A, custody, S, R, W, root, argv,
                                                scope / "recovery-process", 2040)
        report["complete_source_recovery"] = recovered_source(A, custody, R, scope)
        argv = [str(exe), "-I", "-S", "-B", str(root / I["programs"]["apply"]["path"]),
                "--repository", str(root), "--input", str(root / W["repair_input"]["path"]),
                "--input-sha256", W["repair_input"]["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"),
                "--output", str(scope / "repair")]
        report["phases"]["apply"] = run_phase(A, custody, S, R, W, root, argv,
                                             scope / "apply-process", 600)
        pin = W["reference_programs"]["reference_source_controls"]
        argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]),
                "--repository", str(root), "--input", str(root / W["reference_input"]["path"]),
                "--input-sha256", W["reference_input"]["sha256"],
                "--output", str(scope / "reference-source")]
        report["phases"]["reference-source"] = run_phase(A, custody, S, R, W, root, argv,
                scope / "reference-source-process", 600, base_environment=True)
        complete["source"] = R.read_source(A, custody, root, scope, W, I)
        report["complete_same_job_SOURCE"] = A.put(scope / "complete-source-readback.json",
                                                  A.encode(complete["source"]))
        if args.mode == "source":
            report["status"] = "PASS_ACTUAL_I64_COMPOSITION_AND_REFERENCE_INTERFACE_SOURCE_ONLY"
        else:
            argv = [str(exe), "-I", "-S", "-B", str(root / I["programs"]["regression"]["path"]), "run",
                    "--repository", str(root), "--input", str(root / W["repair_input"]["path"]),
                    "--input-sha256", W["repair_input"]["sha256"], "--repair", str(scope / "repair"),
                    "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                    "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                    "--output", str(scope / "native")]
            report["phases"]["cold"] = run_phase(A, custody, S, R, W, root, argv,
                                                 scope / "cold-process", 2040, (0, 1))
            complete["cold"] = R.read_cold(A, custody, S, root, scope, W, I, report["phases"])
            report["complete_two_cold_readback"] = A.put(scope / "complete-cold-readback.json",
                                                        A.encode(complete["cold"]))
            report["both_actual_HIA_cold_builds_complete"] = True
            pin = W["programs"]["prepare_reference"]
            argv = ["/bin/bash", str(root / pin["path"]), str(root), str(scope / "reference-preparation")]
            report["phases"]["reference-preparation"] = run_phase(
                A, custody, S, R, W, root, argv, scope / "reference-preparation-process",
                2040, shell=True, empty_stderr=False)
            pin = W["reference_programs"]["reference"]
            argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]), "run",
                    "--repository", str(root), "--input", str(root / W["reference_input"]["path"]),
                    "--input-sha256", W["reference_input"]["sha256"],
                    "--reference-root", str(scope / "reference-preparation"),
                    "--output", str(scope / "reference")]
            report["phases"]["reference"] = run_phase(A, custody, S, R, W, root, argv,
                scope / "reference-process", 6900, (0, 1), empty_stderr=False)
            require(report["phases"]["reference"]["value"]["exit_code"] == 0,
                    "all original actual-reference children must complete normally")
            complete["reference"] = R.read_reference(A, custody, root, scope, W)
            report["complete_reference_readback"] = A.put(scope / "complete-reference-readback.json",
                                                          A.encode(complete["reference"]))
            report["all_required_Torch_observations_complete"] = True
            binary = complete["cold"]["observed_patched_native"]
            references = {family: dict(path=row["pin"]["path"], pin=row["pin"])
                          for family, row in complete["reference"]["complete_family_files"].items()}
            (scope / "workers").mkdir(mode=0o700)
            (scope / "worker-processes").mkdir(mode=0o700)
            complete["native"] = {}
            for family in ("shift", "divrem", "public"):
                try:
                    argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["native_bridge"]["path"]),
                            "--family", family, "--repository", str(root),
                            "--input", str(root / PREFIX / "workflow-input.json"),
                            "--input-sha256", args.input_sha256, "--scope", str(scope)]
                    report["phases"][family] = run_phase(A, custody, S, R, W, root, argv,
                        scope / "worker-processes" / family, 600, (0, 1),
                        base_environment=True, empty_stderr=False)
                    require(report["phases"][family]["value"]["exit_code"] == 0,
                            "original supervised native family exits successfully")
                    complete["native"][family] = R.read_bridge(
                        A, custody, root, scope, W, I, family, binary, references)
                except BaseException as error:
                    report["native_family_failures"].append(dict(family=family, type=type(error).__name__,
                        message=str(error), traceback=traceback.format_exc()))
            require(set(complete["native"]) == {"shift", "divrem", "public"}
                    and report["native_family_failures"] == [],
                    "all three complete native families; no partial qualification")
            require(A.same(R.read_source(A, custody, root, scope, W, I), complete["source"])
                    and A.same(R.read_cold(A, custody, S, root, scope, W, I), complete["cold"])
                    and A.same(R.read_reference(A, custody, root, scope, W), complete["reference"]),
                    "complete same-job source, two colds and original reference after all native work")
            report.update(status="PASS_ACTUAL_I64_COMPOSED_SOURCE_TWO_COLD_REFERENCE_AND_FINITE_PUBLIC",
                          all_required_native_families_complete=True,
                          raw_protocol_numerical_qualification=True, public_frontend_finite_qualification=True,
                          observed_composed_native=binary, limited_to_fixed_I64_tensor_tensor_no_gradient=True)
        report["complete_stopped_readback"] = A.put(scope / "complete-stopped-readback.json", A.encode(complete))
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_I64_WORKFLOW_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error),
                                   traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_I64_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.i64-incremental.actual-workflow-summary.v1",
                       status=report["status"], report=pin, execution_mode=args.mode,
                       both_actual_HIA_cold_builds_complete=report["both_actual_HIA_cold_builds_complete"],
                       all_required_Torch_observations_complete=report["all_required_Torch_observations_complete"],
                       all_required_native_families_complete=report["all_required_native_families_complete"],
                       raw_protocol_numerical_qualification=report["raw_protocol_numerical_qualification"],
                       public_frontend_finite_qualification=report["public_frontend_finite_qualification"],
                       source_semantics_commit=W["source_semantics_commit"],
                       actual_oracle_build_commit=W["actual_oracle_build_commit"],
                       target_source_version_equivalence_qualified=False,
                       scalar_mixed_dtype_autograd_inplace_out_qualified=False,
                       exact_Torch_error_text_qualified=False, full_pytorch_rewrite_complete=False,
                       historical_qualification_transferred=False, primary=report.get("primary"),
                       retention_error=report.get("retention_error"),
                       native_family_failures=report["native_family_failures"])
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
