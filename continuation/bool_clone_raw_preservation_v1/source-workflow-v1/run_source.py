#!/usr/bin/env python3
"""Actual ARM source-only recovery, core304, packet28, reference plan24 and client14."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_raw_preservation_v1/source-workflow-v1/"
STAGES = ("original", "candidate-a", "candidate-b")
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
            and context["GITHUB_JOB"] == "bool-clone-source"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized Bool clone job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".bool-clone-source-current" and retained == workspace / ".bool-clone-source-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-bool-clone-source-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.raw-bool-clone.source-workflow-input.v1",
            "fixed independent Bool clone workflow schema")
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
            and W["image_order"] == list(STAGES), "entire fixed dependency and image population")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    original_pin = W["frozen_native_workflow"]
    original = A.decode(files[original_pin["path"]])
    require(original["schema"] == "heptatorch.raw-bool-clone.native-workflow-input.v1"
            and W["source_execution_only"] is True
            and all(A.same(W[key], original[key]) for key in (
                "core_input", "core_program", "core_ready", "native_ready", "reference", "native",
                "recovery_input", "recovery_programs", "recovery_program_files", "retained_commit",
                "retained_tree", "retained_files", "public_context_fields", "source_semantics_commit",
                "actual_oracle_build_commit", "image_order", "deadlines_seconds", "budgets",
                "native_successor"))
            and all(A.same(W["programs"][key], pin) for key,pin in original["programs"].items()
                    if key not in ("runner", "emit"))
            and all(pin in W["files"] for pin in original["files"]),
            "complete unchanged native source contracts and all old73 dependencies retained")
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
    pin = W["programs"]["cold"]
    Q = module(files[pin["path"]], root / pin["path"], "clone_three_cold_source")
    pin = W["reference"]["program"]
    F = module(files[pin["path"]], root / pin["path"], "clone_actual_reference_parent")
    pin = W["native"]["program"]
    N = module(files[pin["path"]], root / pin["path"], "clone_actual_native_worker")
    executable = Path(sys.executable).resolve(strict=True)
    custody.read(executable, limit=32 << 20)
    return A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, executable, compiled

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

def read_source(A, custody, R, Q, F, N, root, scope, W, I):
    C, candidate, client, source, source_pin = Q.source_state(A, custody, root, I, scope / "repair")
    require(source["parent_source"] == str(scope / "recovered/source70")
            and source["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and source["candidate"] == str(scope / "repair/candidate")
            and source["client14"] == str(scope / "repair/client14"),
            "exact same-job core source and all original14 client roots")
    actual = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))
    require(A.same(actual, dict(status=A.SOURCE_STATUS, report=source_pin, authority=A.AUTHORITY)),
            "complete actual core SOURCE stdout binds entire report")
    reference = W["reference"]
    RA, rc, RI, rr, parent, modules, bodies, selection = F.bootstrap(
        root, root / reference["input"]["path"], reference["input"]["sha256"])
    reference_source = dict(schema="heptatorch.raw-bool-clone24.reference-source.v1",
        status="PASS_COMPLETE_RAW_BOOL_CLONE24_REFERENCE_SOURCE_ONLY",
        declared_case_count=24, actual_reference_attempts=24,
        actual_plan=F.case_plan(RA, parent, modules, selection), fixed_dependencies=RI["dependencies"],
        actual_CPython_source_execution=True, actual_Torch=False, actual_HIA=False, qualification=False)
    require(A.same(A.decode(custody.read(scope / "reference-source-process/runner.stdout", limit=64 << 20)),
                   reference_source), "entire actual independent reference SOURCE stdout")
    rc.stable()
    native = W["native"]
    NA, nc, NI, nr, nm = N.bootstrap(root, root / native["input"]["path"], native["input"]["sha256"])
    native_source = N.source_controls(NA, nm)
    require(A.same(A.decode(custody.read(scope / "native-source-process/runner.stdout", limit=64 << 20)),
                   native_source), "all28 actual packet SOURCE controls reproduced in full")
    nc.stable()
    raw14 = A.whole_tree(custody, client, source["after_client14"])
    loader = nm["client_import"]
    package_name = "clone185_source_original_client"
    mapping = {package_name if name == "heptatorch/__init__.py"
               else package_name + "." + name[len("heptatorch/"):-3].replace("/", "."): name
               for name in raw14}
    meta_before = tuple(sys.meta_path)
    with loader.import_client(raw14, client, package_name) as package:
        imported = loader.verify_imported_client_modules(mapping, package, package_name)
    require(tuple(sys.meta_path) == meta_before and not any(
            name == package_name or name.startswith(package_name + ".") for name in sys.modules),
            "entire original client14 registry and finder removed after actual import")
    import_source = dict(schema="heptatorch.raw-bool-clone.client14-import-source.v1",
        status="PASS_COMPLETE_ORIGINAL_CLIENT14_AND_EXACT_NN_ALIAS_SOURCE_ONLY",
        complete_loader=NI["fixed"]["client_import"],
        complete_client14={name: A.identity(body) for name, body in raw14.items()},
        complete_module_registry=imported, complete_registry_cleanup=True,
        actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)
    custody.stable()
    return dict(schema="heptatorch.raw-bool-clone.complete-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_CLONE_SOURCE_ONLY",
                core_report=dict(pin=source_pin, value=source),
                complete_reference_SOURCE=reference_source, complete_native_packet_SOURCE=native_source,
                complete_client14_import_SOURCE=import_source,
                actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, exe, compiled = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.raw-bool-clone.actual-arm-source-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  phases={}, complete_same_job_SOURCE=False, actual_CPython_SOURCE=True,
                  actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
                  public_clone_qualification=False, full_PyTorch_qualification=False,
                  target_source_wheel_equivalence=False, original_limit_values_unchanged=True)
    complete, exit_code = {}, 1
    try:
        pin = W["recovery_programs"]["recover"]
        argv = [str(exe), "-I", "-S", "-B", str(root / pin["path"]),
                "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
                "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
                "--output", str(scope / "recovered")]
        report["phases"]["recovery"] = run_phase(A, custody, S, R, W, root, argv,
                                                  scope / "recovery-process", 2040)
        report["complete_original_recovery"] = recovered_source(A, custody, R, scope)
        argv = [str(exe), "-I", "-S", "-B", str(root / W["core_program"]["path"]),
                "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
                "--input-sha256", W["core_input"]["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
        report["phases"]["apply"] = run_phase(A, custody, S, R, W, root, argv, scope / "apply-process", 600)
        for name, config in (("reference", W["reference"]), ("native", W["native"])):
            argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "source",
                    "--repository", str(root), "--input", str(root / config["input"]["path"]),
                    "--input-sha256", config["input"]["sha256"]]
            report["phases"][name + "-source"] = run_phase(
                A, custody, S, R, W, root, argv, scope / (name + "-source-process"), 600,
                (0, 1), base_environment=True, empty_stderr=False)
            require(report["phases"][name + "-source"]["value"]["exit_code"] == 0,
                    "complete actual fixed reference/native SOURCE exits normally")
        complete["source"] = read_source(A, custody, R, Q, F, N, root, scope, W, I)
        report["complete_source_readback"] = A.put(scope / "complete-source-readback.json",
                                                    A.encode(complete["source"]))
        report["complete_same_job_SOURCE"] = True

        frozen = A.decode(A.encode(complete["source"]))
        core = frozen["core_report"]["value"]["finite_SOURCE_controls"]
        reference = frozen["complete_reference_SOURCE"]
        packets = frozen["complete_native_packet_SOURCE"]
        modules = frozen["complete_client14_import_SOURCE"]["complete_module_registry"]
        require(core["observation_total"] == 304 and core["all_five_mutations_rejected"] is True
                and reference["declared_case_count"] == 24 and reference["actual_Torch"] is False
                and packets["total"] == 28 and packets["actual_HIA"] is False
                and modules["canonical_module_count"] == 14 and modules["alias_count"] == 1
                and modules["registry_name_count"] == 15,
                "all exact actual core304 packet28 reference-plan24 and canonical14/alias1 SOURCE gates")
        require(set(report["phases"]) == {"recovery", "apply", "reference-source", "native-source"},
                "only original recovery and three SOURCE processes were launched")
        require(A.same(recovered_source(A, custody, R, scope), report["complete_original_recovery"])
                and A.same(read_source(A, custody, R, Q, F, N, root, scope, W, I), frozen),
                "entire stopped same-job original86 and complete SOURCE repeat exactly")
        report["complete_source_population"] = dict(core_store_observations=304,
            packet_controls=28, declared_reference_cases=24, imported_canonical_modules=14,
            exact_original_aliases=1, total_module_registry_names=15)
        report["complete_stopped_SOURCE"] = A.put(scope / "complete-stopped-source-readback.json",
            A.encode(dict(schema="heptatorch.raw-bool-clone.arm-stopped-source-readback.v1",
                complete_source=frozen, complete_recovery=report["complete_original_recovery"],
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, qualification=False)))
        report["status"] = "PASS_ACTUAL_ARM_RAW_BOOL_CLONE_COMPLETE_SOURCE_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_ARM_CLONE_SOURCE_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_ARM_CLONE_SOURCE_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.raw-bool-clone.arm-source-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                       actual_HIA_execution=False, actual_Torch=False, public_clone_qualification=False,
                       full_PyTorch_qualification=False, original_limit_values_unchanged=True)
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
