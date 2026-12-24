#!/usr/bin/env python3
"""Same-job original recovery, core SOURCE, three cold images and actual clone24."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_reference_closure_v1/"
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
    require(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
            "actual x86-64 HIA and fixed reference job")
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
            and context["GITHUB_JOB"] == "bool-clone-reference-closure"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized Bool clone job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".bool-clone-closure-current" and retained == workspace / ".bool-clone-closure-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-bool-clone-reference-closure-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.raw-bool-clone.native-workflow-input.v1",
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
    pin = W["programs"]["reference_dependencies"]
    D = module(custody.read(root / pin["path"], pin), root / pin["path"],
               "clone_complete_reference_dependency_source")
    dependency_source = D.source_controls(A, custody, root, W)
    custody.stable()
    return dict(schema="heptatorch.raw-bool-clone.complete-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_CLONE_SOURCE_ONLY",
                core_report=dict(pin=source_pin, value=source),
                complete_reference_SOURCE=reference_source, complete_native_packet_SOURCE=native_source,
                complete_client14_import_SOURCE=import_source,
                complete_reference_dependency_SOURCE=dependency_source,
                actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)


def read_reference(A, custody, F, root, scope, W):
    config = W["reference"]
    result = F.read_complete_reference(root, root / config["input"]["path"],
                                       config["input"]["sha256"], scope / "reference")
    require(result["status"] == "PASS_COMPLETE_STOPPED_RAW_BOOL_CLONE24_TORCH_REFERENCE_ONLY",
            "entire fixed actual24 private reference completed")
    raw = custody.read(scope / "reference/reference-report.json", limit=64 << 20)
    expected = dict(status=F.PARENT_PASS,
                    report=dict(path=str(scope / "reference/reference-report.json"), **A.identity(raw)))
    require(A.same(A.decode(custody.read(scope / "reference-process/runner.stdout", limit=64 << 20)), expected),
            "complete original actual reference parent stdout")
    return A.decode(A.encode(result))


def read_worker(A, custody, N, root, scope, W, label, invocation):
    config = W["native"]
    NA, nc, NI, nr, modules = N.bootstrap(root, root / config["input"]["path"], config["input"]["sha256"])
    result = N.read_native_clone(NA, nc, NI, nr, modules, invocation, scope / "workers" / label)
    frozen = A.decode(A.encode(result))
    require(frozen["status"] == "PASS_COMPLETE_STOPPED_DIRECT185_CLONE_READBACK",
            "complete actual direct185 native and all Owner records")
    expected = dict(status=frozen["status"],
                    report={key: frozen["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
                    actual_HIA_executed_by_this_mode=True, actual_Torch_rerun=False)
    require(A.same(A.decode(custody.read(scope / "worker-processes" / label / "runner.stdout",
                                      limit=64 << 20)), expected), "entire actual native worker stdout")
    return frozen


def reference_execution_evidence(A, custody, scope):
    path = scope / "reference/reference-report.json"
    if not path.is_file():
        return dict(report=None, actual_Torch_reference=None, reason="no complete parent report retained")
    raw = custody.read(path, limit=64 << 20)
    report = A.decode(raw)
    records = report.get("child_execution_evidence")
    require(type(records) is list, "complete original child execution record list")
    values = []
    for record in records:
        value = record["actual_Torch_executed"]
        require(value is None or type(value) is bool, "original child execution tri-state")
        values.append(value)
    actual = True if any(value is True for value in values) else (
        None if not values or any(value is None for value in values) else False)
    return dict(report=dict(path=str(path), **A.identity(raw)),
                actual_Torch_reference=actual, complete_child_execution_evidence=records,
                original_parent_execution_flag=report.get("actual_Torch_reference"))



def retained_stage_status(A, custody, scope):
    roles = [("core-source", "repair/REPORT.json"), ("cold-images", "native/REPORT.json"),
             ("fixed-reference", "reference/reference-report.json")]
    roles.extend((label, "workers/" + label + "/REPORT.json") for label in STAGES)
    records = []
    fields = ("schema", "status", "primary", "primary_failure", "error", "retention_error",
              "retention_failures", "actual_HIA_execution", "actual_HIA_compilation",
              "actual_Torch_reference", "finite_repaired_byte_match_observed")
    for role, name in roles:
        path = scope / name
        if not path.is_file():
            records.append(dict(role=role, report=None, reason="original report not produced"))
            continue
        raw = custody.read(path, limit=64 << 20)
        value = A.decode(raw)
        records.append(dict(role=role, report=dict(path=str(path), **A.identity(raw)),
                            complete_original_fields={key: value[key] for key in fields if key in value}))
    return dict(schema="heptatorch.raw-bool-clone.retained-stage-status.v1",
                complete_original_reports_whole_read=True, records=records,
                no_qualification_inferred_from_missing_reports=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, exe, compiled = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.raw-bool-clone.actual-native-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  phases={}, native_failures=[], actual_Torch_reference=None,
                  all_three_cold_images_complete=False, all_three_native_runs_complete=False,
                  complete_same_job_SOURCE=False, complete_actual_reference24=False,
                  source_binary_origins_independently_verified=False,
                  finite_direct185_candidate_byte_match=False, public_clone_qualification=False,
                  full_PyTorch_qualification=False, target_source_wheel_equivalence=False,
                  original_limit_values_unchanged=True)
    complete, invocations, exit_code = {}, {}, 1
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
        report["complete_reference_dependency_source"] = A.put(
            scope / "reference-dependency-source.json",
            A.encode(complete["source"]["complete_reference_dependency_SOURCE"]))
        report["complete_same_job_SOURCE"] = True
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["cold"]["path"]),
                "--repository", str(root), "--input", str(root / PREFIX / "workflow-input.json"),
                "--input-sha256", args.input_sha256, "--repair", str(scope / "repair"),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(scope / "native")]
        report["phases"]["cold"] = run_phase(A, custody, S, R, W, root, argv,
                                              scope / "cold-process", 2040, (0, 1))
        require(report["phases"]["cold"]["value"]["exit_code"] == 0, "all three original cold images completed")
        complete["cold"] = Q.read_complete(A, custody, root, W, I, scope / "native", R, S)
        report["complete_cold_readback"] = A.put(scope / "complete-cold-readback.json", A.encode(complete["cold"]))
        report["all_three_cold_images_complete"] = True
        pin = W["programs"]["prepare_reference"]
        argv = ["/bin/bash", str(root / pin["path"]), str(root), str(scope / "reference-preparation")]
        report["phases"]["reference-preparation"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "reference-preparation-process",
            2040, shell=True, empty_stderr=False)
        config = W["reference"]
        argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"],
                "--reference-root", str(scope / "reference-preparation"), "--output", str(scope / "reference")]
        report["phases"]["reference"] = run_phase(A, custody, S, R, W, root, argv,
                                                    scope / "reference-process", 2040, (0, 1), empty_stderr=False)
        require(report["phases"]["reference"]["value"]["exit_code"] == 0, "one complete actual private reference24")
        complete["reference"] = read_reference(A, custody, F, root, scope, W)
        report["complete_reference_readback"] = A.put(scope / "complete-reference-readback.json",
                                                       A.encode(complete["reference"]))
        report["complete_actual_reference24"] = True
        (scope / "invocations").mkdir(mode=0o700)
        (scope / "workers").mkdir(mode=0o700)
        (scope / "worker-processes").mkdir(mode=0o700)
        complete["native"] = {}
        for label in STAGES:
            try:
                binary = complete["cold"]["observed_images"][label]
                invocation = dict(schema="heptatorch.raw-bool-clone.native-invocation.v1",
                    mode="baseline" if label == "original" else "candidate", binary=binary,
                    source_admission=dict(path=str(scope / "repair/REPORT.json"),
                        pin={key: complete["source"]["core_report"]["pin"][key]
                             for key in ("blob_sha", "bytes", "sha256")}),
                    reference_directory=str(scope / "reference"))
                path = scope / "invocations" / (label + ".json")
                pin = A.put(path, A.encode(invocation))
                invocations[label] = invocation
                require(A.same(A.decode(custody.read(path, pin)), invocation), "entire explicit cold-bound invocation")
                config = W["native"]
                argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                        "--repository", str(root), "--input", str(root / config["input"]["path"]),
                        "--input-sha256", config["input"]["sha256"],
                        "--invocation", str(path), "--invocation-sha256", pin["sha256"],
                        "--output", str(scope / "workers" / label)]
                report["phases"]["native-" + label] = run_phase(
                    A, custody, S, R, W, root, argv, scope / "worker-processes" / label, 600,
                    (0, 1), base_environment=True, empty_stderr=False)
                require(report["phases"]["native-" + label]["value"]["exit_code"] == 0,
                        "complete fixed direct185 native run exits normally")
                complete["native"][label] = read_worker(A, custody, N, root, scope, W, label, invocation)
                report["complete_native_" + label] = A.put(
                    scope / ("complete-native-" + label + ".json"), A.encode(complete["native"][label]))
            except BaseException as error:
                report["native_failures"].append(dict(label=label, type=type(error).__name__,
                                                       message=str(error), traceback=traceback.format_exc()))
        require(set(complete["native"]) == set(STAGES) and report["native_failures"] == [],
                "all three independently observed original/candidate native schedules completed")
        require(A.same(read_source(A, custody, R, Q, F, N, root, scope, W, I), complete["source"])
                and A.same(Q.read_complete(A, custody, root, W, I, scope / "native", R, S), complete["cold"])
                and A.same(read_reference(A, custody, F, root, scope, W), complete["reference"]),
                "entire source, all159 tool processes/products and actual reference unchanged after native runs")
        for label in STAGES:
            require(A.same(read_worker(A, custody, N, root, scope, W, label, invocations[label]),
                           complete["native"][label]), "all original native reports/Owners/frames reread identically")
        report.update(status="PASS_ACTUAL_CLONE185_THREE_IMAGES_FIXED_REFERENCE24",
                      all_three_native_runs_complete=True, source_binary_origins_independently_verified=True,
                      finite_direct185_candidate_byte_match=True,
                      observed_images=complete["cold"]["observed_images"])
        pins = dict(source=report["complete_source_readback"], cold=report["complete_cold_readback"],
                    reference=report["complete_reference_readback"],
                    **{label: report["complete_native_" + label] for label in STAGES})
        for pin in pins.values():
            custody.read(Path(pin["path"]), pin, 64 << 20)
        report["complete_stopped_readback"] = A.put(scope / "complete-stopped-readback.json",
            A.encode(dict(schema="heptatorch.raw-bool-clone.complete-readback-index.v1",
                complete_readbacks=pins, all_indexed_original_files_whole_read=True,
                no_original_body_truncated=True, public_clone_qualification=False,
                full_PyTorch_qualification=False)))
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_CLONE185_WORKFLOW_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            stages = retained_stage_status(A, custody, scope)
            report["retained_original_stage_status"] = A.put(
                scope / "retained-stage-status.json", A.encode(stages))
            evidence = reference_execution_evidence(A, custody, scope)
            report["reference_execution_evidence"] = evidence
            report["actual_Torch_reference"] = evidence["actual_Torch_reference"]
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_CLONE185_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put(scope / "workflow-report.json", A.encode(report))
        keys = ("actual_Torch_reference", "all_three_cold_images_complete", "all_three_native_runs_complete",
                "complete_same_job_SOURCE", "complete_actual_reference24",
                "source_binary_origins_independently_verified", "finite_direct185_candidate_byte_match",
                "public_clone_qualification", "full_PyTorch_qualification", "target_source_wheel_equivalence",
                "original_limit_values_unchanged", "native_failures")
        summary = dict(schema="heptatorch.raw-bool-clone.workflow-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       **{key: report[key] for key in keys})
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
