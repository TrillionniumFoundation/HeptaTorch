#!/usr/bin/env python3
"""Same-job original SOURCE and one private clone24 diagnostic; no cold/native execution."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_private_identity_diagnostic_v1/"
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
            and context["GITHUB_JOB"] == "bool-clone-private-identity"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized Bool clone job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".bool-clone-identity-current" and retained == workspace / ".bool-clone-identity-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-bool-clone-private-identity-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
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
    dependency_source = D.source_controls(A, custody, root, diagnostic_contract(A,custody,root,W))
    custody.stable()
    return dict(schema="heptatorch.raw-bool-clone.complete-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_CLONE_SOURCE_ONLY",
                core_report=dict(pin=source_pin, value=source),
                complete_reference_SOURCE=reference_source, complete_native_packet_SOURCE=native_source,
                complete_client14_import_SOURCE=import_source,
                complete_reference_dependency_SOURCE=dependency_source,
                actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)


def read_reference(A, custody, F, root, scope, W):
    config = W["diagnostic_reference"]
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


BASE_WORKFLOW = {
    "path": "continuation/bool_clone_private_identity_diagnostic_v1/retained/reference-closure-input.json",
    "blob_sha": "8ab6b2a310a958e7bdd438d3a41208e72e13ae16",
    "bytes": 72068,
    "sha256": "7c4c69292eab1f159eb44b18ae808e9eadab3b701128e6e83146d882a4458c74"
}
DIAGNOSTIC_REFERENCE = {
    "program": {
        "path": "continuation/bool_clone_private_identity_diagnostic_v1/reference_clone.py",
        "blob_sha": "77593da37fd7a63a3d2b087ebbba1540a8526981",
        "bytes": 44681,
        "sha256": "8a478f25bffe0dfb4fdcd8e9b5ec5afb0966425316650b1c2bd09d9e6e0ba55d"
    },
    "input": {
        "path": "continuation/bool_clone_private_identity_diagnostic_v1/clone-reference-input.json",
        "blob_sha": "c14749a520d235c36c7768ff47e793c03dadaf07",
        "bytes": 6537,
        "sha256": "26c5270d822f76fe4bb58c092a0725061fa22b14e7c6d562d179774bad818265"
    },
    "selection": {
        "path": "continuation/bool_clone_raw_preservation_v1/clone-selection.json",
        "blob_sha": "df532b160c3c66e223d143bdac679c78f5b1457d",
        "bytes": 2691,
        "sha256": "84b17dfa198d031ee18b4f94e9bbf6636a62141f6d0b81e11c4fccefcfb41b0c"
    },
    "cases": {
        "path": "continuation/bool_clone_raw_preservation_v1/cases.py",
        "blob_sha": "faef0b90c4e8ea4200e7d1af35dadb29f02ed330",
        "bytes": 8373,
        "sha256": "8d1fc673e10915bca905af453047c8b6d96163ceeff306b965601c09e55bbd04"
    },
    "actual_calls": 24,
    "private_children": 1
}
DIAGNOSTIC_DERIVATION = {
    "path": "continuation/bool_clone_private_identity_diagnostic_v1/diagnostic-derivation.json",
    "blob_sha": "90479ad34b8af9d627f9a995537886b0612c0574",
    "bytes": 10425,
    "sha256": "eb5d31cea2adebe6ce759f67d33d56621c3f0da6a76836a8f9cac6c17556f882"
}
DIAGNOSTIC_EXECUTION = json.loads("{\"reference_only\":true,\"cold_builds_requested\":false,\"native_workers_requested\":false,\"same_job_original_SOURCE_required\":true,\"original_private_preparation_required\":true,\"original_fixed_24_selection_and_600_second_child_preserved\":true,\"original_process_identity_guard_and_four_environment_updates_unchanged\":true,\"original_failure_retained_and_rethrown\":true}")
DIAGNOSTIC_ROLES = json.loads("[[\"private-process-identity-diagnostic\",\"reference/clone-byte-batch/output/process-identity-diagnostic.json\"],[\"private-complete-reference-inputs\",\"reference/clone-byte-batch/output/private-reference-custody/reference-inputs.json\"],[\"private-diagnostic-SOURCE\",\"complete-diagnostic-source.json\"],[\"private-diagnostic-source-json\",\"diagnostic-source-process/runner.json\"],[\"private-diagnostic-source-stdout\",\"diagnostic-source-process/runner.stdout\"],[\"private-diagnostic-source-stderr\",\"diagnostic-source-process/runner.stderr\"],[\"priority-emitter-SOURCE\",\"priority-emitter-controls/report.json\"]]")


def diagnostic_contract(A,custody,root,W):
    require(A.same(W["base_workflow"],BASE_WORKFLOW)
            and A.same(W["diagnostic_reference"],DIAGNOSTIC_REFERENCE)
            and A.same(W["diagnostic_derivation"],DIAGNOSTIC_DERIVATION)
            and A.same(W["diagnostic_execution"],DIAGNOSTIC_EXECUTION),
            "fixed original reference-only diagnostic contract")
    base=A.decode(custody.read(root/BASE_WORKFLOW["path"],BASE_WORKFLOW))
    changed={"programs","execution","console","files","file_count","python_count","full_file_bytes"}
    require(set(W)==set(base)|{"base_workflow","diagnostic_reference","diagnostic_derivation","diagnostic_execution"}
            and all(A.same(W[key],base[key]) for key in base if key not in changed),
            "all original SOURCE/reference/cold/native limits and input declarations retained")
    require(A.same(W["execution"],json.loads("{\"job\":\"bool-clone-private-identity\",\"runner\":\"ubuntu-24.04\",\"machine\":\"x86_64\",\"current_checkout\":\".bool-clone-identity-current\",\"retained_checkout\":\".bool-clone-identity-retained\",\"scope_basename\":\"heptatorch-bool-clone-private-identity\"}")),
            "independent exact diagnostic job paths")
    require(set(W["programs"])==set(base["programs"])|{"diagnostic_controls"}
            and all(A.same(W["programs"][name],base["programs"][name])
                    for name in base["programs"] if name not in ("runner","emit"))
            and W["programs"]["runner"]["path"]==PREFIX+"run_diagnostic.py"
            and W["programs"]["emit"]["path"]==PREFIX+"emit_outputs.py"
            and W["programs"]["diagnostic_controls"]["path"]==PREFIX+"source_controls.py",
            "only explicit independent controller/emitter/diagnostic SOURCE programs")
    original={pin["path"]:pin for pin in base["files"]}
    files={pin["path"]:pin for pin in W["files"]}
    additions=[BASE_WORKFLOW,DIAGNOSTIC_REFERENCE["program"],DIAGNOSTIC_REFERENCE["input"],
               DIAGNOSTIC_DERIVATION]+[W["programs"][name] for name in
                                       ("runner","emit","diagnostic_controls")]
    expected=dict(original)
    for pin in additions:
        require(pin["path"] not in expected,"unique complete diagnostic source additions")
        expected[pin["path"]]=pin
    require(len(original)==79 and len(files)==len(W["files"])==86
            and A.same(files,expected),"all79 old dependencies plus seven exact new files")
    for pin in expected.values():
        custody.read(root/pin["path"],pin)
    roles=DIAGNOSTIC_ROLES[:2]+base["console"]["roles"][:2]+DIAGNOSTIC_ROLES[2:]+base["console"]["roles"][2:]
    require(A.same(W["console"]["roles"],roles) and len(roles)==144
            and all(A.same(W["console"][key],base["console"][key])
                    for key in base["console"] if key!="roles")
            and W["console"]["one_shared_budget_bytes"]==2*1024*1024,
            "priority complete identity/receipt originals within unchanged one2MiB emitter")
    return base


def read_diagnostic_source(A,custody,root,scope,W):
    config=W["diagnostic_reference"]
    pin=config["program"]
    F=module(custody.read(root/pin["path"],pin),root/pin["path"],
             "clone_traceback_diagnostic_reference")
    RA,rc,RI,rr,parent,modules,bodies,selection=F.bootstrap(
        root,root/config["input"]["path"],config["input"]["sha256"])
    source=dict(schema="heptatorch.raw-bool-clone24.reference-source.v1",
        status="PASS_COMPLETE_RAW_BOOL_CLONE24_REFERENCE_SOURCE_ONLY",
        declared_case_count=24,actual_reference_attempts=24,
        actual_plan=F.case_plan(RA,parent,modules,selection),fixed_dependencies=RI["dependencies"],
        actual_CPython_source_execution=True,actual_Torch=False,actual_HIA=False,qualification=False)
    require(A.same(A.decode(custody.read(scope/"diagnostic-source-process/runner.stdout",limit=64<<20)),source),
            "entire actual diagnostic reference SOURCE preserves original24 and all private dependencies")
    pin=W["programs"]["diagnostic_controls"]
    D=module(custody.read(root/pin["path"],pin),root/pin["path"],
             "clone_traceback_diagnostic_pure_source")
    controls=D.source_controls(A,custody,root)
    require(controls["status"]=="PASS_COMPLETE_PRIVATE_IDENTITY_DIAGNOSTIC_SOURCE_ONLY"
            and controls["total"]==10 and controls["format_controls"]==7
            and controls["process_matrices"]==3,"all exact diagnostic SOURCE format controls")
    rc.stable()
    return dict(schema="heptatorch.bool-clone.private-identity.complete-source-readback.v1",
                status="PASS_COMPLETE_PRIVATE_IDENTITY_DIAGNOSTIC_SOURCE_ONLY",
                complete_reference_source=source,complete_diagnostic_controls=controls,
                actual_CPython=True,actual_Torch=False,actual_HIA=False,qualification=False)


def read_retained_identity(A,custody,F,scope):
    child=scope/"reference/clone-byte-batch/output"
    diagnostic=child/"process-identity-diagnostic.json"
    receipt=child/"private-reference-custody/reference-inputs.json"
    result=dict(schema="heptatorch.bool-clone.retained-private-identity.v1",
                diagnostic=None,reference_inputs=None,original_guard_failure_observed=False,
                original_failure_not_converted_to_success=True,qualification=False)
    if receipt.is_file():
        raw=custody.read(receipt,limit=64<<20)
        result["reference_inputs"]=dict(path=str(receipt),**A.identity(raw))
        complete_receipt=A.decode(raw)
    if diagnostic.is_file():
        raw=custody.read(diagnostic,limit=64<<20)
        value=A.decode(raw)
        result["diagnostic"]=dict(path=str(diagnostic),**A.identity(raw))
        require(value["schema"]=="heptatorch.private-reference.complete-process-identity-diagnostic.v1"
                and value["original_guard_relaxed"] is False and value["qualification"] is False,
                "whole actual diagnostic retains original qualification boundary")
        if value["status"]=="ORIGINAL_COMPLETE_PROCESS_IDENTITY_GUARD_REJECTED":
            require(result["reference_inputs"] is not None
                    and A.same(value["receipt_actual_process"],complete_receipt["actual_process"]),
                    "entire original receipt actual_process matches retained original frame")
            expected=F.process_identity_diagnostic(value["initial_process"],value["receipt_actual_process"],
                                                   value["actual_process"],value["explicit_environment_updates"])
            require(all(A.same(value[key],expected[key]) for key in expected)
                    and not (expected["receipt_matches_actual"] and expected["actual_matches_expected"])
                    and value["original_begin_returned"] is False
                    and value["numerical_reference_started"] is False,
                    "complete field differences independently rebuilt without admitting original failure")
            child_report=A.decode(custody.read(child/"report.json",limit=64<<20))
            require(child_report["status"]==F.CHILD_FAIL
                    and child_report["primary_failure"]["message"]==value["original_error_message"]
                    and A.same(child_report["process_identity_failure_diagnostic"],result["diagnostic"]),
                    "actual child preserves original FAIL and complete diagnostic pin")
            result["original_guard_failure_observed"]=True
        else:
            require(value["status"]=="ORIGINAL_PROCESS_IDENTITY_GUARD_NOT_REACHED",
                    "diagnostic never infers missing original begin state")
        result["complete_diagnostic"]=value
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, exe, compiled = bootstrap(args)
    diagnostic_contract(A,custody,root,W)
    pin=W["diagnostic_reference"]["program"]
    FD=module(custody.read(root/pin["path"],pin),root/pin["path"],"fixed_clone_identity_diagnostic")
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
                  original_limit_values_unchanged=True,
                  diagnostic_reference_only=True,actual_HIA_compilation=False,actual_HIA_execution=False,
                  diagnostic_same_job_SOURCE_complete=False,
                  original_process_identity_guard_unchanged=True,
                  actual_Torch_reference_flag_scope="original child begin returned and numerical work admitted")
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
        config=W["diagnostic_reference"]
        argv=[str(exe),"-I","-S","-B",str(root/config["program"]["path"]),"source",
              "--repository",str(root),"--input",str(root/config["input"]["path"]),
              "--input-sha256",config["input"]["sha256"]]
        report["phases"]["diagnostic-source"]=run_phase(
            A,custody,S,R,W,root,argv,scope/"diagnostic-source-process",600,
            (0,1),base_environment=True,empty_stderr=False)
        require(report["phases"]["diagnostic-source"]["value"]["exit_code"]==0,
                "complete original24 diagnostic reference SOURCE exits normally")
        complete["diagnostic_source"]=read_diagnostic_source(A,custody,root,scope,W)
        report["complete_diagnostic_source"]=A.put(
            scope/"complete-diagnostic-source.json",A.encode(complete["diagnostic_source"]))
        report["diagnostic_same_job_SOURCE_complete"]=True
        report["complete_same_job_SOURCE"] = True
        pin = W["programs"]["prepare_reference"]
        argv = ["/bin/bash", str(root / pin["path"]), str(root), str(scope / "reference-preparation")]
        report["phases"]["reference-preparation"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "reference-preparation-process",
            2040, shell=True, empty_stderr=False)
        config = W["diagnostic_reference"]
        argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"],
                "--reference-root", str(scope / "reference-preparation"), "--output", str(scope / "reference")]
        report["phases"]["reference"] = run_phase(A, custody, S, R, W, root, argv,
                                                    scope / "reference-process", 2040, (0, 1), empty_stderr=False)
        require(report["phases"]["reference"]["value"]["exit_code"] == 0, "one complete actual private reference24")
        complete["reference"] = read_reference(A, custody, FD, root, scope, W)
        report["complete_reference_readback"] = A.put(scope / "complete-reference-readback.json",
                                                       A.encode(complete["reference"]))
        report["complete_actual_reference24"] = True
        require(A.same(read_source(A,custody,R,Q,F,N,root,scope,W,I),complete["source"])
                and A.same(read_diagnostic_source(A,custody,root,scope,W),complete["diagnostic_source"])
                and A.same(read_reference(A,custody,FD,root,scope,W),complete["reference"]),
                "all original and diagnostic SOURCE and complete actual24 reference reread unchanged")
        report.update(status="PASS_COMPLETE_CLONE_PRIVATE_REFERENCE_DIAGNOSTIC_ONLY",
                      actual_HIA_compilation=False,actual_HIA_execution=False)
        pins=dict(source=report["complete_source_readback"],
                  diagnostic_source=report["complete_diagnostic_source"],
                  reference=report["complete_reference_readback"])
        for pin in pins.values():
            custody.read(Path(pin["path"]),pin,64<<20)
        report["complete_stopped_readback"]=A.put(scope/"complete-stopped-readback.json",
            A.encode(dict(schema="heptatorch.raw-bool-clone.complete-readback-index.v1",
                complete_readbacks=pins,all_indexed_original_files_whole_read=True,
                no_original_body_truncated=True,reference_only=True,
                public_clone_qualification=False,full_PyTorch_qualification=False)))
        exit_code=0
    except BaseException as error:
        report.update(status="FAIL_CLONE_PRIVATE_REFERENCE_DIAGNOSTIC_PRESERVED",
                      primary=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        try:
            stages=retained_stage_status(A,custody,scope)
            report["retained_original_stage_status"]=A.put(
                scope/"retained-stage-status.json",A.encode(stages))
            evidence=reference_execution_evidence(A,custody,scope)
            report["reference_execution_evidence"]=evidence
            report["actual_Torch_reference"]=evidence["actual_Torch_reference"]
            report["retained_original_identity"]=read_retained_identity(A,custody,FD,scope)
            custody.stable()
            report["complete_input_custody"]=custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"]=True
        except BaseException as error:
            report["retention_error"]=dict(type=type(error).__name__,message=str(error),
                                             traceback=traceback.format_exc())
            report["status"]="FAIL_CLONE_PRIVATE_REFERENCE_DIAGNOSTIC_CUSTODY_PRESERVED"
            exit_code=1
        pin=A.put(scope/"workflow-report.json",A.encode(report))
        keys=("actual_Torch_reference","all_three_cold_images_complete","all_three_native_runs_complete",
              "complete_same_job_SOURCE","complete_actual_reference24",
              "source_binary_origins_independently_verified","finite_direct185_candidate_byte_match",
              "public_clone_qualification","full_PyTorch_qualification","target_source_wheel_equivalence",
              "original_limit_values_unchanged","native_failures","diagnostic_reference_only",
              "actual_HIA_compilation","actual_HIA_execution","diagnostic_same_job_SOURCE_complete",
              "original_process_identity_guard_unchanged","actual_Torch_reference_flag_scope")
        summary=dict(schema="heptatorch.raw-bool-clone.workflow-summary.v1",status=report["status"],
                     report=pin,primary=report.get("primary"),retention_error=report.get("retention_error"),
                     retained_original_identity=report.get("retained_original_identity"),
                     **{key:report[key] for key in keys})
        A.put(scope/"workflow-summary.json",A.encode(summary))
        print(json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
