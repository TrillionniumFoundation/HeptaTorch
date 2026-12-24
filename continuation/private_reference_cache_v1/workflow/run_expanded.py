#!/usr/bin/env python3
"""Same-job SOURCE, final client1837, two colds and four independent public gates."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/private_reference_cache_v1/workflow/"
FAMILIES = ("arithmetic", "unary", "scalar", "comparison")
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
            and context["GITHUB_JOB"] == ("expanded-i64-source" if source_mode else "expanded-i64-native")
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current I64 job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    current_name = ".expanded-i64-source-current" if source_mode else ".expanded-i64-current"
    retained_name = ".expanded-i64-source-retained" if source_mode else ".expanded-i64-retained"
    scope_prefix = "heptatorch-expanded-i64-source-" if source_mode else "heptatorch-expanded-i64-native-"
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
    require(W["schema"] == "heptatorch.i64-expanded-native.workflow-input.v1", "wrapper input schema")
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
            and len(compiled) == W["python_count"]
            and sum(len(body) for body in files.values()) == W["full_file_bytes"]
            and W["family_order"] == list(FAMILIES) and set(W["families"]) == set(FAMILIES),
            "complete source bytes, Python bodies and four families")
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
    require(not directory.exists() and directory.parent.is_dir(), "fresh complete phase directory")
    if base_environment:
        require(seconds == 600 and not shell, "unchanged original BASE3 SOURCE/native worker600")
        pin = W["repair_programs"]["supervisor"]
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



def load_reader(A, custody, root, W):
    pin = W["programs"]["read_outputs"]
    return module(custody.read(root / pin["path"], pin), root / pin["path"], "_i64_full_stopped_evidence_reader")


def failure(error, family):
    return dict(family=family, type=type(error).__name__, message=str(error),
                traceback=traceback.format_exc())


def reference_execution_evidence(A, custody, scope, family):
    path = scope / "references" / family / "reference-report.json"
    if not path.exists():
        return dict(family=family, report=None, actual_Torch_reference=None,
                    reason="no complete parent report retained")
    raw = custody.read(path, limit=64 << 20)
    value = A.decode(raw)
    parent_flag = value.get("actual_Torch_reference")
    require(parent_flag is None or type(parent_flag) is bool,
            "original reference parent execution flag retained without promotion")
    children = value.get("child_execution_evidence")
    require(type(children) is list, "complete original child execution evidence population")
    observed = []
    for child in children:
        require(type(child) is dict and type(child.get("selection")) is str
                and (child.get("actual_Torch_executed") is None
                     or type(child["actual_Torch_executed"]) is bool),
                "original per-child execution tri-state")
        observed.append(child["actual_Torch_executed"])
    actual = (True if any(flag is True for flag in observed)
              else None if not observed or any(flag is None for flag in observed) else False)
    return dict(family=family, report=dict(path=str(path), **A.identity(raw)),
                actual_Torch_reference=actual, original_parent_execution_flag=parent_flag,
                complete_child_execution_evidence=children,
                derived_only_from_retained_original_child_reports=True)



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
            "whole actual ten public fields retained without other environment")
    report = dict(schema="heptatorch.i64-expanded-native.actual-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin,
                  execution_mode=args.mode, actual_machine=os.uname().machine,
                  complete_compiled_python=compiled, phases={}, source_family_failures=[],
                  reference_family_failures=[], native_family_failures=[],
                  reference_execution_evidence=[], actual_Torch_reference=False,
                  both_actual_HIA_cold_builds_complete=False,
                  complete_final_client_SOURCE=False, all_required_Torch_observations_complete=False,
                  all_required_native_families_complete=False, finite_public_frontend_qualification=False,
                  source_semantics_commit=W["source_semantics_commit"],
                  actual_oracle_build_commit=W["actual_oracle_build_commit"],
                  target_source_version_equivalence_qualified=False,
                  previous_eight_operation_qualification_transferred=False,
                  autograd_mixed_dtype_inplace_out_qualified=False, exact_Torch_error_text_qualified=False,
                  full_PyTorch_qualification=False, historical_qualification_transferred=False)
    complete, exit_code = {}, 1
    try:
        report["complete_report_bound_SOURCE"] = R.run_report_bound_source(A, custody, scope)
        cache_source = R.load_fixed(A, custody, root, W["programs"]["private_cache_source"],
                                    "_expanded_explicit_private_cache_source")
        require(A.same(cache_source.PRIVATE, W["reference_fixed_dependencies"]["private_boundary"]),
                "same explicit private cache module in SOURCE and every reference")
        cache_readback = cache_source.run_source(A, custody, root, scope / "private-cache-source")
        report["complete_private_cache_source"] = R.put_report(A, 
            scope / "complete-private-cache-source.json", A.encode(cache_readback))
        import_source = W["canonical_import_source"]
        argv = [str(exe), "-I", "-S", "-B", str(root / import_source["program"]["path"]),
                "--repository", str(root), "--input", str(root / import_source["input"]["path"]),
                "--input-sha256", import_source["input"]["sha256"],
                "--output", str(scope / "canonical-import-source")]
        report["phases"]["canonical-import-source"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "canonical-import-process", 600)
        R.read_import_source(A, custody, S, root, scope, W)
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
        client = W["client_source"]
        argv = [str(exe), "-I", "-S", "-B", str(root / client["program"]["path"]),
                "--repository", str(root), "--input", str(root / client["input"]["path"]),
                "--input-sha256", client["input"]["sha256"], "--output", str(scope / "expanded-client")]
        report["phases"]["client-source"] = run_phase(A, custody, S, R, W, root, argv,
                                                      scope / "client-source-process", 600)
        (scope / "reference-source-processes").mkdir(mode=0o700)
        for family in FAMILIES:
            try:
                config = W["families"][family]["reference"]
                argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "source",
                        "--repository", str(root), "--input", str(root / config["input"]["path"]),
                        "--input-sha256", config["input"]["sha256"]]
                report["phases"]["reference-source-" + family] = run_phase(
                    A, custody, S, R, W, root, argv, scope / "reference-source-processes" / family,
                    600, (0, 1), base_environment=True, empty_stderr=False)
                require(report["phases"]["reference-source-" + family]["value"]["exit_code"] == 0,
                        "independent complete reference SOURCE exits normally")
            except BaseException as error:
                report["source_family_failures"].append(failure(error, family))
        require(report["source_family_failures"] == [], "all four complete reference SOURCE entries")
        complete["source"] = R.read_source(A, custody, S, root, scope, W, I)
        report["complete_same_job_SOURCE"] = R.put_report(A, scope / "complete-source-readback.json", A.encode(complete["source"]))
        report["complete_final_client_SOURCE"] = True
        if args.mode == "source":
            report["status"] = "PASS_ACTUAL_EXPANDED_I64_CLIENT_AND_REFERENCE_SOURCE_ONLY"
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
            report["complete_two_cold_readback"] = R.put_report(A, scope / "complete-cold-readback.json",
                                                         A.encode(complete["cold"]))
            report["both_actual_HIA_cold_builds_complete"] = True
            pin = W["programs"]["prepare_reference"]
            argv = ["/bin/bash", str(root / pin["path"]), str(root), str(scope / "reference-preparation")]
            report["phases"]["reference-preparation"] = run_phase(
                A, custody, S, R, W, root, argv, scope / "reference-preparation-process",
                2040, shell=True, empty_stderr=False)
            (scope / "references").mkdir(mode=0o700)
            (scope / "reference-processes").mkdir(mode=0o700)
            complete["references"] = {}
            for family in FAMILIES:
                try:
                    config = W["families"][family]["reference"]
                    argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                            "--repository", str(root), "--input", str(root / config["input"]["path"]),
                            "--input-sha256", config["input"]["sha256"],
                            "--reference-root", str(scope / "reference-preparation"),
                            "--output", str(scope / "references" / family)]
                    report["phases"]["reference-" + family] = run_phase(
                        A, custody, S, R, W, root, argv, scope / "reference-processes" / family,
                        2040, (0, 1), empty_stderr=False)
                    require(report["phases"]["reference-" + family]["value"]["exit_code"] == 0,
                            "original private reference producer exits normally")
                    complete["references"][family] = R.read_reference(A, custody, root, scope, W, family)
                    report["complete_reference_" + family] = R.put_report(A, 
                        scope / ("complete-reference-" + family + ".json"),
                        A.encode(complete["references"][family]))
                except BaseException as error:
                    report["reference_family_failures"].append(failure(error, family))
                finally:
                    try:
                        report["reference_execution_evidence"].append(reference_execution_evidence(
                            A, custody, scope, family))
                    except BaseException as error:
                        report["reference_execution_evidence"].append(dict(family=family,
                            actual_Torch_reference=None, error_type=type(error).__name__,
                            error_message=str(error)))
            execution = [row["actual_Torch_reference"] for row in report["reference_execution_evidence"]]
            report["actual_Torch_reference"] = (True if any(value is True for value in execution)
                else None if any(value is None for value in execution) else False)
            report["all_required_Torch_observations_complete"] = (
                set(complete["references"]) == set(FAMILIES) and report["reference_family_failures"] == [])
            binary = complete["cold"]["observed_patched_native"]
            final_client = complete["source"]["complete_final_client_source"]
            (scope / "workers").mkdir(mode=0o700)
            (scope / "worker-processes").mkdir(mode=0o700)
            complete["native"] = {}
            for family in FAMILIES:
                if family not in complete["references"]:
                    report["native_family_failures"].append(dict(family=family,
                        type="ReferenceNotAdmitted", message="complete current original reference absent"))
                    continue
                try:
                    argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["native_bridge"]["path"]),
                            "--family", family, "--repository", str(root),
                            "--input", str(root / PREFIX / "workflow-input.json"),
                            "--input-sha256", args.input_sha256, "--scope", str(scope)]
                    report["phases"]["native-" + family] = run_phase(A, custody, S, R, W, root, argv,
                        scope / "worker-processes" / family, 600, (0, 1),
                        base_environment=True, empty_stderr=False)
                    require(report["phases"]["native-" + family]["value"]["exit_code"] == 0,
                            "original supervised public native worker exits normally")
                    complete["native"][family] = R.read_bridge(A, custody, root, scope, W, family,
                        binary, final_client, complete["references"][family])
                    report["complete_native_" + family] = R.put_report(A, 
                        scope / ("complete-native-" + family + ".json"), A.encode(complete["native"][family]))
                except BaseException as error:
                    report["native_family_failures"].append(failure(error, family))
            require(report["all_required_Torch_observations_complete"]
                    and set(complete["native"]) == set(FAMILIES)
                    and report["native_family_failures"] == [],
                    "four complete actual references and four complete native gates")
            require(A.same(R.read_source(A, custody, S, root, scope, W, I), complete["source"])
                    and A.same(R.read_cold(A, custody, S, root, scope, W, I), complete["cold"]),
                    "entire same-job source, final client and both cold builds unchanged")
            for family in FAMILIES:
                require(A.same(R.read_reference(A, custody, root, scope, W, family),
                               complete["references"][family]),
                        "entire original private reference unchanged after native work")
            report.update(status="PASS_ACTUAL_EXPANDED_I64_SOURCE_TWO_COLD_FOUR_PUBLIC_GATES",
                          all_required_native_families_complete=True, finite_public_frontend_qualification=True,
                          observed_composed_native=binary, complete_final_client14=final_client["complete_client14"],
                          scope_limited_to_fixed_cases_no_gradient=True)
        readback_pins = dict(source=report["complete_same_job_SOURCE"])
        if args.mode == "native":
            readback_pins["cold"] = report["complete_two_cold_readback"]
            for family in FAMILIES:
                readback_pins["reference-" + family] = report["complete_reference_" + family]
                readback_pins["native-" + family] = report["complete_native_" + family]
        for pin in readback_pins.values():
            custody.read(Path(pin["path"]), pin, 64 << 20)
        report["complete_stopped_readback"] = R.put_report(A, scope / "complete-stopped-readback.json",
            A.encode(dict(schema="heptatorch.i64-expanded-native.complete-readback-index.v1",
                execution_mode=args.mode, complete_readbacks=readback_pins,
                all_indexed_files_whole_read=True, full_original_readbacks_retained_separately=True,
                no_original_body_truncated=True)))
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_EXPANDED_I64_WORKFLOW_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_EXPANDED_I64_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        pin = R.put_report(A, scope / "workflow-report.json", A.encode(report))
        keys = ("execution_mode", "actual_Torch_reference", "both_actual_HIA_cold_builds_complete",
                "complete_final_client_SOURCE", "all_required_Torch_observations_complete",
                "all_required_native_families_complete", "finite_public_frontend_qualification",
                "source_semantics_commit", "actual_oracle_build_commit",
                "target_source_version_equivalence_qualified", "previous_eight_operation_qualification_transferred",
                "autograd_mixed_dtype_inplace_out_qualified", "exact_Torch_error_text_qualified",
                "full_PyTorch_qualification", "historical_qualification_transferred",
                "source_family_failures", "reference_family_failures", "native_family_failures")
        summary = dict(schema="heptatorch.i64-expanded-native.workflow-summary.v1",
                       status=report["status"], report=pin, primary=report.get("primary"),
                       retention_error=report.get("retention_error"),
                       **{key: report[key] for key in keys})
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
