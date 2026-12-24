#!/usr/bin/env python3
"""Same-job three direct185 images plus eight real public clones on each candidate."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/bool_clone_canonical_successor_v1/native-workflow-v1/"
STAGES = ("prior-raw", "candidate-a", "candidate-b")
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
            and context["GITHUB_JOB"] == "bool-clone-canonical-native"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized Bool clone job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".bool-clone-canonical-current" and retained == workspace / ".bool-clone-canonical-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-bool-clone-canonical-native-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.canonical-bool-clone.native-workflow-input.v1",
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
            and source["client14"] == str(scope / "repair/client14")
            and source["baseline_source"] == str(scope / "repair/prior-composed")
            and source["external_source_call_sites"] == 22177
            and source["original_source_clone_defect_not_claimed"] is True,
            "exact same-job core source and all original14 client roots")
    actual = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))
    require(A.same(actual, dict(status=A.SOURCE_STATUS, report=source_pin, authority=A.AUTHORITY)),
            "complete actual core SOURCE stdout binds entire report")
    reference = W["reference"]
    RA, rc, RI, rr, parent, modules, bodies, selection = F.bootstrap(
        root, root / reference["input"]["path"], reference["input"]["sha256"])
    reference_source = dict(schema="heptatorch.canonical-bool-clone24.reference-source.v1",
        status="PASS_COMPLETE_CANONICAL_BOOL_CLONE24_REFERENCE_SOURCE_ONLY",
        declared_case_count=24, actual_reference_attempts=24,
        actual_plan=F.case_plan(RA, parent, modules, selection), fixed_dependencies=RI["dependencies"],
        retained_contract_review=modules["contract_review"],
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
    import_source = dict(schema="heptatorch.canonical-bool-clone.client14-import-source.v1",
        status="PASS_COMPLETE_ORIGINAL_CLIENT14_AND_EXACT_NN_ALIAS_SOURCE_ONLY",
        complete_loader=NI["fixed"]["client_import"],
        complete_client14={name: A.identity(body) for name, body in raw14.items()},
        complete_module_registry=imported, complete_registry_cleanup=True,
        actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)
    pin = W["programs"]["reference_dependencies"]
    D = module(custody.read(root / pin["path"], pin), root / pin["path"],
               "clone_complete_reference_dependency_source")
    dependency_source = D.source_controls(A, custody, root, public_contract(A, custody, root, W))
    custody.stable()
    return dict(schema="heptatorch.canonical-bool-clone.complete-source-readback.v1",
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
    require(result["status"] == "PASS_COMPLETE_STOPPED_CANONICAL_BOOL_CLONE24_TORCH_REFERENCE_ONLY",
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
    roles.append(("public-client-SOURCE", "public-client/REPORT.json"))
    roles.extend(("public-" + label, "public-workers/" + label + "/REPORT.json")
                 for label in ("candidate-a", "candidate-b"))
    records = []
    fields = ("schema", "status", "primary", "primary_failure", "error", "retention_error",
              "retention_failures", "actual_HIA_execution", "actual_HIA_compilation",
              "actual_Torch_reference", "finite_repaired_byte_match_observed",
              "finite_eight_public_clone_numeric_qualification",
              "public_input_creation_qualified", "stopped_readback_completed")
    for role, name in roles:
        path = scope / name
        if not path.is_file():
            records.append(dict(role=role, report=None, reason="original report not produced"))
            continue
        raw = custody.read(path, limit=64 << 20)
        value = A.decode(raw)
        records.append(dict(role=role, report=dict(path=str(path), **A.identity(raw)),
                            complete_original_fields={key: value[key] for key in fields if key in value}))
    return dict(schema="heptatorch.canonical-bool-clone.retained-stage-status.v1",
                complete_original_reports_whole_read=True, records=records,
                no_qualification_inferred_from_missing_reports=True)


BASE_WORKFLOW = {
    "path": "continuation/bool_clone_public_native_v1/retained/reference-closure-input.json",
    "blob_sha": "8ab6b2a310a958e7bdd438d3a41208e72e13ae16",
    "bytes": 72068,
    "sha256": "7c4c69292eab1f159eb44b18ae808e9eadab3b701128e6e83146d882a4458c74"
}
PUBLIC_EXTENSION = json.loads("{\"schema\":\"heptatorch.canonical-bool-clone.public-extension.v1\",\"source\":{\"program\":{\"path\":\"continuation/bool_clone_rankn_public_v1/apply_client.py\",\"blob_sha\":\"4d27731682976fe472d8b5783d17c5dabfab3134\",\"bytes\":9541,\"sha256\":\"1f2ff2498200f7e698840586e1273b4c9a92375cee80db34822c994d7395575a\"},\"input\":{\"path\":\"continuation/bool_clone_rankn_public_v1/input.json\",\"blob_sha\":\"238ddd2e0457d8c270bdd85664ff458ccad58e24\",\"bytes\":7133,\"sha256\":\"b070e2fd3a3342c480430ee1d570c8468d7e14af3b414bef708e5f4e16763928\"},\"ready\":{\"path\":\"continuation/bool_clone_rankn_public_v1/READY-source.json\",\"blob_sha\":\"64d8868fd90587d963c9f3812a830e9e63270f62\",\"bytes\":18094,\"sha256\":\"df8de1bc1584c407473d917959b7d308d0177f60deb8a09211cea2dfebbd16f3\"}},\"native\":{\"program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/public/native_public_clone.py\",\"blob_sha\":\"9c05536abfdb20cc6c628fd60457e9f2d5bad0b7\",\"bytes\":55468,\"sha256\":\"11a9607ce57c544058145ba23d408ba294489aae26cac2a1cdde715543161dcc\"},\"input\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/public/native-input.json\",\"blob_sha\":\"48ff64f9a84aca5cdae4ce0856e02e01dce88b3b\",\"bytes\":5179,\"sha256\":\"7b7c03ae9585444eda569feb20103f02f85648e08d962e3515d0efa454ae85f1\"},\"ready\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/READY-core-reference-native.json\",\"blob_sha\":\"ce0cae1e7b95f4dcaa8c8c68a8dea47b9f5333fa\",\"bytes\":78461,\"sha256\":\"3c4b0da663384a45053f9530d9eba8978d70cb6a344d103cef42f602227ec955\"}},\"labels\":[\"candidate-a\",\"candidate-b\"],\"counts_per_image\":{\"cases\":4,\"public_clones\":8,\"declared_calls\":41,\"actual_frames\":42,\"owner_observations\":83},\"source_deadline_seconds\":600,\"each_native_deadline_seconds\":600}")
PUBLIC_ROLES = json.loads("[[\"public-client-source-json\",\"public-client-source-process/runner.json\"],[\"public-client-source-stdout\",\"public-client-source-process/runner.stdout\"],[\"public-client-source-stderr\",\"public-client-source-process/runner.stderr\"],[\"public-native-source-json\",\"public-native-source-process/runner.json\"],[\"public-native-source-stdout\",\"public-native-source-process/runner.stdout\"],[\"public-native-source-stderr\",\"public-native-source-process/runner.stderr\"],[\"public-client-report\",\"public-client/REPORT.json\"],[\"complete-public-source\",\"complete-public-source.json\"],[\"public-candidate-a-process-json\",\"public-worker-processes/candidate-a/runner.json\"],[\"public-candidate-a-process-stdout\",\"public-worker-processes/candidate-a/runner.stdout\"],[\"public-candidate-a-process-stderr\",\"public-worker-processes/candidate-a/runner.stderr\"],[\"public-candidate-a-invocation\",\"public-invocations/candidate-a.json\"],[\"public-candidate-a-native-report\",\"public-workers/candidate-a/REPORT.json\"],[\"public-candidate-a-observations\",\"public-workers/candidate-a/observations.json\"],[\"public-candidate-a-complete-readback\",\"complete-public-native-candidate-a.json\"],[\"public-candidate-b-process-json\",\"public-worker-processes/candidate-b/runner.json\"],[\"public-candidate-b-process-stdout\",\"public-worker-processes/candidate-b/runner.stdout\"],[\"public-candidate-b-process-stderr\",\"public-worker-processes/candidate-b/runner.stderr\"],[\"public-candidate-b-invocation\",\"public-invocations/candidate-b.json\"],[\"public-candidate-b-native-report\",\"public-workers/candidate-b/REPORT.json\"],[\"public-candidate-b-observations\",\"public-workers/candidate-b/observations.json\"],[\"public-candidate-b-complete-readback\",\"complete-public-native-candidate-b.json\"],[\"public-mutual-comparison\",\"complete-public-candidate-comparison.json\"]]")
PRIORITY_ROLES = json.loads("[[\"private-process-identity-diagnostic\",\"reference/clone-byte-batch/output/process-identity-diagnostic.json\"],[\"private-complete-reference-inputs\",\"reference/clone-byte-batch/output/private-reference-custody/reference-inputs.json\"],[\"priority-emitter-SOURCE\",\"priority-emitter-controls/report.json\"]]")
PRIVATE_CACHE = json.loads("{\"schema\":\"heptatorch.raw-bool-clone.explicit-private-cache-extension.v1\",\"program\":{\"path\":\"continuation/bool_clone_private_cache_v1/verify_successor.py\",\"blob_sha\":\"cb71d86acdbc7d6d031f11e6b6679bb9063f1c72\",\"bytes\":6133,\"sha256\":\"a805948d929dab751a5bdaef0cb887cadd19dbb42aa6f74469ecaeb42a010192\"},\"derivation\":{\"path\":\"continuation/bool_clone_private_cache_v1/complete-successor-derivation.json\",\"blob_sha\":\"8211e3cc23a423f998f24df533e276831aabe722\",\"bytes\":46395,\"sha256\":\"fc89c42031c000445ddd0068eb8071a693d42b2872796b2bd8bccdb0c8b5d0b5\"},\"shared_source\":{\"path\":\"continuation/private_reference_cache_v1/source_controls.py\",\"blob_sha\":\"0d627cfb88a7768bb913af4c4ce4aeb905edf311\",\"bytes\":14648,\"sha256\":\"9a34cf2eadffd441ebcd151f348bf533c3c0226a1720a10c1a4ea12c2f29ea3c\"},\"shared_private\":{\"path\":\"continuation/private_reference_cache_v1/private_reference.py\",\"blob_sha\":\"ad322ccd68ea9a246f8b9c735e0cea3648f50fe8\",\"bytes\":11370,\"sha256\":\"8f8bc97122579c0ae52155c775e8873d818ab040df1bbf16a4841321fc333e7f\"},\"shared_parent\":{\"path\":\"continuation/private_reference_cache_v1/reference.py\",\"blob_sha\":\"7f2f6810236c63e16cf3a86b78c6b8b17e78e951\",\"bytes\":50378,\"sha256\":\"4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc\"},\"reference\":{\"program\":{\"path\":\"continuation/bool_clone_private_cache_v1/reference_clone.py\",\"blob_sha\":\"db2f85b303595d449e301f41fd15f360befb8ddc\",\"bytes\":44949,\"sha256\":\"28cf3980df0648054755a30f1010abf41deeb132844ec9f6991b8ac89e3ce09f\"},\"input\":{\"path\":\"continuation/bool_clone_private_cache_v1/clone-reference-input.json\",\"blob_sha\":\"20460fdf2ffa28ff217f88278ed69e7b937e33ea\",\"bytes\":6516,\"sha256\":\"37a2034539a4c92728b551ebcb73b58bdc47913501b3a47ed700344d19dfd3f6\"}},\"direct\":{\"program\":{\"path\":\"continuation/bool_clone_private_cache_v1/direct/native_clone.py\",\"blob_sha\":\"c0e25a5f3e6f9ad35786ba4aad07ed3e28a17012\",\"bytes\":47844,\"sha256\":\"0f929fc1ac55f9168588a9593b5acbf93a93c40c9ae390fdfa84711e7066bb30\"},\"input\":{\"path\":\"continuation/bool_clone_private_cache_v1/direct/native-input.json\",\"blob_sha\":\"d189857eea132951f651cacf923d7ab68e48018c\",\"bytes\":4279,\"sha256\":\"ea299e4588e2f6acbeea358c97330018fd9c56763f71f73b2fcee8c7c37c04f1\"}},\"public\":{\"program\":{\"path\":\"continuation/bool_clone_private_cache_v1/public/native_public_clone.py\",\"blob_sha\":\"4b036b6fa7da8878e19c815660c9d6cd920cf20f\",\"bytes\":55312,\"sha256\":\"b8983bd4cf70acd546d965651454e76452ed82798269ff69d344b8556d434b73\"},\"input\":{\"path\":\"continuation/bool_clone_private_cache_v1/public/native-input.json\",\"blob_sha\":\"d4a1e7e579a1285ce4d03421382c0c259e633a26\",\"bytes\":5129,\"sha256\":\"e5cc81bb1547ff6ef45884437dfd685747863ee24655c08780af8bff42cf7044\"}},\"additional_files\":[{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v367/private-identity/private-complete-reference-inputs.json\",\"blob_sha\":\"15dd7e8cb2141d059e32265b126562a3c9fdceef\",\"bytes\":16792,\"sha256\":\"cc6d8de61b590173d5220d03e31e132f49aa9cf9b5fbf6f742478216492d0d4f\"},{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v367/private-identity/private-process-identity-diagnostic.json\",\"blob_sha\":\"545316e619962c83e5032fa2c222f55395224071\",\"bytes\":19134,\"sha256\":\"956beab959f5735c9bc5649c1eb690c085944c7d016ea79bf2f71f08ad834bff\"},{\"path\":\"continuation/bool_clone_private_cache_v1/clone-reference-input.json\",\"blob_sha\":\"20460fdf2ffa28ff217f88278ed69e7b937e33ea\",\"bytes\":6516,\"sha256\":\"37a2034539a4c92728b551ebcb73b58bdc47913501b3a47ed700344d19dfd3f6\"},{\"path\":\"continuation/bool_clone_private_cache_v1/complete-successor-derivation.json\",\"blob_sha\":\"8211e3cc23a423f998f24df533e276831aabe722\",\"bytes\":46395,\"sha256\":\"fc89c42031c000445ddd0068eb8071a693d42b2872796b2bd8bccdb0c8b5d0b5\"},{\"path\":\"continuation/bool_clone_private_cache_v1/direct/native_clone.py\",\"blob_sha\":\"c0e25a5f3e6f9ad35786ba4aad07ed3e28a17012\",\"bytes\":47844,\"sha256\":\"0f929fc1ac55f9168588a9593b5acbf93a93c40c9ae390fdfa84711e7066bb30\"},{\"path\":\"continuation/bool_clone_private_cache_v1/direct/native-input.json\",\"blob_sha\":\"d189857eea132951f651cacf923d7ab68e48018c\",\"bytes\":4279,\"sha256\":\"ea299e4588e2f6acbeea358c97330018fd9c56763f71f73b2fcee8c7c37c04f1\"},{\"path\":\"continuation/bool_clone_private_cache_v1/public/native_public_clone.py\",\"blob_sha\":\"4b036b6fa7da8878e19c815660c9d6cd920cf20f\",\"bytes\":55312,\"sha256\":\"b8983bd4cf70acd546d965651454e76452ed82798269ff69d344b8556d434b73\"},{\"path\":\"continuation/bool_clone_private_cache_v1/public/native-input.json\",\"blob_sha\":\"d4a1e7e579a1285ce4d03421382c0c259e633a26\",\"bytes\":5129,\"sha256\":\"e5cc81bb1547ff6ef45884437dfd685747863ee24655c08780af8bff42cf7044\"},{\"path\":\"continuation/bool_clone_private_cache_v1/reference_clone.py\",\"blob_sha\":\"db2f85b303595d449e301f41fd15f360befb8ddc\",\"bytes\":44949,\"sha256\":\"28cf3980df0648054755a30f1010abf41deeb132844ec9f6991b8ac89e3ce09f\"},{\"path\":\"continuation/bool_clone_private_cache_v1/verify_successor.py\",\"blob_sha\":\"cb71d86acdbc7d6d031f11e6b6679bb9063f1c72\",\"bytes\":6133,\"sha256\":\"a805948d929dab751a5bdaef0cb887cadd19dbb42aa6f74469ecaeb42a010192\"},{\"path\":\"continuation/bool_clone_private_identity_diagnostic_v1/clone-reference-input.json\",\"blob_sha\":\"c14749a520d235c36c7768ff47e793c03dadaf07\",\"bytes\":6537,\"sha256\":\"26c5270d822f76fe4bb58c092a0725061fa22b14e7c6d562d179774bad818265\"},{\"path\":\"continuation/bool_clone_private_identity_diagnostic_v1/diagnostic-derivation.json\",\"blob_sha\":\"90479ad34b8af9d627f9a995537886b0612c0574\",\"bytes\":10425,\"sha256\":\"eb5d31cea2adebe6ce759f67d33d56621c3f0da6a76836a8f9cac6c17556f882\"},{\"path\":\"continuation/bool_clone_private_identity_diagnostic_v1/reference_clone.py\",\"blob_sha\":\"77593da37fd7a63a3d2b087ebbba1540a8526981\",\"bytes\":44681,\"sha256\":\"8a478f25bffe0dfb4fdcd8e9b5ec5afb0966425316650b1c2bd09d9e6e0ba55d\"},{\"path\":\"continuation/private_reference_cache_v1/private_reference.py\",\"blob_sha\":\"ad322ccd68ea9a246f8b9c735e0cea3648f50fe8\",\"bytes\":11370,\"sha256\":\"8f8bc97122579c0ae52155c775e8873d818ab040df1bbf16a4841321fc333e7f\"},{\"path\":\"continuation/private_reference_cache_v1/reference.py\",\"blob_sha\":\"7f2f6810236c63e16cf3a86b78c6b8b17e78e951\",\"bytes\":50378,\"sha256\":\"4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc\"},{\"path\":\"continuation/private_reference_cache_v1/source_controls.py\",\"blob_sha\":\"0d627cfb88a7768bb913af4c4ce4aeb905edf311\",\"bytes\":14648,\"sha256\":\"9a34cf2eadffd441ebcd151f348bf533c3c0226a1720a10c1a4ea12c2f29ea3c\"}],\"source_counts\":{\"control_count\":24,\"positive_count\":4,\"rejection_count\":20},\"initial_BASE3_unchanged\":true,\"original_four_updates_unchanged\":true,\"explicit_cache_basename\":\"private-torchinductor-cache\",\"environment_fields_excluded\":[],\"original_all_identity_fields_required\":true}")
CACHE_ROLES = json.loads("[[\"explicit-private-cache-SOURCE\",\"private-cache-source/report.json\"],[\"complete-explicit-private-cache-SOURCE\",\"complete-private-cache-source.json\"],[\"complete-bool-private-cache-successor\",\"complete-private-cache-successor.json\"],[\"private-cache-declaration\",\"reference/clone-byte-batch/output/private-reference-custody/cache-declaration.json\"]]")

CORRECTION = json.loads("{\"schema\":\"heptatorch.canonical-bool-clone.correction-extension.v1\",\"ready\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/READY-core-reference-native.json\",\"blob_sha\":\"ce0cae1e7b95f4dcaa8c8c68a8dea47b9f5333fa\",\"bytes\":78461,\"sha256\":\"3c4b0da663384a45053f9530d9eba8978d70cb6a344d103cef42f602227ec955\"},\"prior_workflow\":{\"path\":\"continuation/bool_clone_public_native_v1/workflow-input.json\",\"blob_sha\":\"d7f1417d5a1a3d88a77194c655cc67663fa6293e\",\"bytes\":99166,\"sha256\":\"ab8047b3c98a1212bcf2485a67ac6b78d6f918d4465f341cf4fe10582ee2496e\"},\"prior_runner\":{\"path\":\"continuation/bool_clone_public_native_v1/run_native.py\",\"blob_sha\":\"b98f64f1c0fcad9751e9813d1f2b4daeb9a7f7d5\",\"bytes\":65865,\"sha256\":\"0b417f8aeafaed403edebfc73b68725548126a76a787366284c3c19eab87dd8e\"},\"core\":{\"program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/apply_repair.py\",\"blob_sha\":\"bfc6717fbf8d7d5d58fae2ad991390df8a4948b3\",\"bytes\":31466,\"sha256\":\"7cf717c9400f8be03dd5449cc52039cf709cf12722c82b84cb4bf406f04c44cf\"},\"input\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/input.json\",\"blob_sha\":\"b27ff749873004521132d5ed77da5faffb752e23\",\"bytes\":39180,\"sha256\":\"9153da2fa125f9ed11d69509e7be24a485ed25650267048f0c18940b66bf13e7\"},\"derivation\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/core-derivation.json\",\"blob_sha\":\"39f348ccdb7d4cffe6e98b2b28b73113d93d3ad3\",\"bytes\":113399,\"sha256\":\"29cbed799bbdddf8d0fce7b2e55a755ca3042ce4875d3704f3a5b2e00fcbb6bf\"}},\"reference\":{\"program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/reference_clone.py\",\"blob_sha\":\"868c8c0c027327f93abbbcdfaace8eb106e1d883\",\"bytes\":51711,\"sha256\":\"835eefd4f8ca502d15eb8e8a1609bce91b4b1fabe4c025ae984d8c0f59f0ef76\"},\"input\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/clone-reference-input.json\",\"blob_sha\":\"4b7e93dddb2522981ef6a3aa5ab4afc8cebdc410\",\"bytes\":7484,\"sha256\":\"a01e3d193491f66f2cd0e686ad716fbc9ed8d51a48c6814b29d98657d9a747c2\"},\"derivation\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/reference-derivation.json\",\"blob_sha\":\"0c3b3ed04663c4dcac45371f6f10b608b8e5e0ca\",\"bytes\":35176,\"sha256\":\"f2da7a9fb34a2356fe9b1a69a0fc2d881ff67156a5fa4acfcb2ac2df70800673\"}},\"direct\":{\"program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/direct/native_clone.py\",\"blob_sha\":\"a2bc8369892711967e907604de8cfbd836d0f020\",\"bytes\":50415,\"sha256\":\"43409a6de075b60883c9201cd9ecedbcd0ed28c6407e2e392982e15943ccc469\"},\"input\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/direct/native-input.json\",\"blob_sha\":\"f8dde11f9e09d59e1b2b96e414575ee79baf6661\",\"bytes\":4383,\"sha256\":\"ac5adf5f04725bc3a34fa0355a0340277b4cebf3f494bcc3f62a64251e2fe840\"}},\"public\":{\"program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/public/native_public_clone.py\",\"blob_sha\":\"9c05536abfdb20cc6c628fd60457e9f2d5bad0b7\",\"bytes\":55468,\"sha256\":\"11a9607ce57c544058145ba23d408ba294489aae26cac2a1cdde715543161dcc\"},\"input\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/public/native-input.json\",\"blob_sha\":\"48ff64f9a84aca5cdae4ce0856e02e01dce88b3b\",\"bytes\":5179,\"sha256\":\"7b7c03ae9585444eda569feb20103f02f85648e08d962e3515d0efa454ae85f1\"}},\"cold_program\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/native-workflow-v1/cold_images.py\",\"blob_sha\":\"5df0377aaa33cd2f92489530432c7fd72b1a2a42\",\"bytes\":28444,\"sha256\":\"7d462e4cb88ae34b693a395f0af5e5d1c4666593ec1ffaba4fa632aefe9a827a\"},\"historical_diagnostic_qualification_transferred\":false}")


def public_contract(A,custody,root,W):
    require(A.same(W["canonical_correction"],CORRECTION)
            and A.same(W["public"],PUBLIC_EXTENSION) and A.same(W["private_cache"],PRIVATE_CACHE),
            "fixed current canonical correction, unchanged public client and exact existing private cache")
    pin=CORRECTION["prior_workflow"]
    prior=A.decode(custody.read(root/pin["path"],pin))
    pin=CORRECTION["prior_runner"]
    inherited=module(custody.read(root/pin["path"],pin),root/pin["path"],"canonical_prior_complete_contract")
    base=inherited.public_contract(A,custody,root,prior)
    changed={"schema","programs","core_input","core_program","core_ready","native_ready","reference","native",
             "image_order","execution","console","scope","files","file_count","python_count","full_file_bytes","public"}
    require(set(W)==set(prior)|{"canonical_correction"}
            and all(A.same(W[key],prior[key]) for key in prior if key not in changed)
            and A.same(W["budgets"],prior["budgets"])
            and A.same(W["deadlines_seconds"],prior["deadlines_seconds"]),
            "all original output, process, recovery, preparation and numeric populations/limits retained")
    pin=CORRECTION["ready"]
    ready=A.decode(custody.read(root/pin["path"],pin))
    require(ready["schema"]=="heptatorch.canonical-bool-clone.ready-core-reference-native.v1"
            and ready["payload_count"]==len(ready["payload_files"])==18
            and ready["dependency_count"]==len(ready["complete_runtime_dependencies"])==252
            and ready["actual_CPython"] is ready["actual_HIA"] is ready["actual_Torch_rerun"] is False
            and ready["old_diagnostic_numeric_qualification"] is False
            and ready["full_PyTorch_qualification"] is False,
            "entire immutable executable correction without transferred numeric qualification")
    for key in ("core","reference","direct","public"):
        require(A.same(ready[key],CORRECTION[key]),"all exact correction endpoints match the full READY")
    require(A.same(W["core_program"],ready["core"]["program"])
            and A.same(W["core_input"],ready["core"]["input"])
            and A.same(W["core_ready"],CORRECTION["ready"])
            and A.same(W["native_ready"],CORRECTION["ready"])
            and A.same(W["programs"]["cold"],CORRECTION["cold_program"]),
            "only the explicit complete current-composition correction is active")
    for name,key in (("reference","reference"),("native","direct")):
        require(A.same(W[name],dict(prior[name],program=ready[key]["program"],input=ready[key]["input"])),
                "whole original24 and native counts retained with only fixed successor program/input")
    require(A.same(W["public"]["source"],prior["public"]["source"])
            and all(A.same(W["public"][key],prior["public"][key])
                    for key in ("labels","counts_per_image","source_deadline_seconds","each_native_deadline_seconds")),
            "same public502/7 client, two candidate labels, eight calls each and600-second limits")
    require(W["execution"]==dict(job="bool-clone-canonical-native",runner="ubuntu-24.04",machine="x86_64",
                current_checkout=".bool-clone-canonical-current",retained_checkout=".bool-clone-canonical-retained",
                scope_basename="heptatorch-bool-clone-canonical-native"),
            "separate exact current canonical native job")
    require(set(W["programs"])==set(prior["programs"])
            and all(A.same(W["programs"][name],prior["programs"][name])
                    for name in prior["programs"] if name not in ("runner","cold","emit"))
            and all(W["programs"][role]["path"]==PREFIX+name
                    for role,name in (("runner","run_native.py"),("cold","cold_images.py"),("emit","emit_outputs.py"))),
            "unchanged recovery, supervision, complete-reader and preparation programs")
    expected_scope=dict(prior["scope"],original_unchanged_objects=48,candidate_unchanged_objects=48,
        current_other_objects_equal=51,baseline_definition="current_joint_wrong_raw_candidate",
        original_source_clone_was_canonical=True,current_external_source_calls=22177)
    require(A.same(W["scope"],expected_scope) and W["image_order"]==list(STAGES),
            "full current joint source on all3 images; only the clone object changes between current/corrected")
    expected={}
    for pin in ready["complete_runtime_dependencies"]+[CORRECTION["ready"]]+[
            W["programs"][name] for name in ("runner","cold","emit")]:
        require(pin["path"] not in expected or A.same(expected[pin["path"]],pin),"one full pin per runtime path")
        expected[pin["path"]]=pin
    files={pin["path"]:pin for pin in W["files"]}
    require(len(files)==len(W["files"])==256 and A.same(files,expected)
            and all(A.same(files.get(pin["path"]),pin) for pin in prior["files"]),
            "all128 previous runtime files plus complete correction and current joint dependencies")
    for pin in expected.values():
        custody.read(root/pin["path"],pin)
    roles=[]
    for role,path in prior["console"]["roles"]:
        changed_path=path
        for before,after in (("native/original/","native/prior-raw/"),
                             ("worker-processes/original/","worker-processes/prior-raw/"),
                             ("workers/original/","workers/prior-raw/"),
                             ("invocations/original.json","invocations/prior-raw.json"),
                             ("complete-native-original.json","complete-native-prior-raw.json")):
            if changed_path.startswith(before):
                changed_path=after+changed_path[len(before):]
        roles.append([role.replace("original","prior-raw") if changed_path!=path else role,changed_path])
    require(A.same(W["console"]["roles"],roles) and len(roles)==167
            and all(A.same(W["console"][key],prior["console"][key])
                    for key in prior["console"] if key!="roles")
            and W["console"]["one_shared_budget_bytes"]==2*1024*1024,
            "all167 complete/index roles retained with exact raw-baseline paths and one original2MiB budget")
    return base


def private_cache_modules(A,custody,root,W):
    result=[]
    for role in ("program","shared_source"):
        pin=W["private_cache"][role]
        result.append(module(custody.read(root/pin["path"],pin),root/pin["path"],
                             "_clone_cache_"+role))
    return result


def read_private_cache_source(A,custody,root,scope,W):
    V,K=private_cache_modules(A,custody,root,W)
    successor=V.verify(A,custody,root)
    observed=K.read_source(A,custody,root,scope/"private-cache-source")
    frozen=A.decode(A.encode(observed))
    require(frozen["value"]["schema"]=="heptatorch.private-reference.explicit-cache-source.v1"
            and frozen["value"]["status"]=="PASS_ACTUAL_PRIVATE_CACHE_DECLARATION_SOURCE_ONLY"
            and all(frozen["value"][key]==value for key,value in W["private_cache"]["source_counts"].items())
            and frozen["actual_Torch"] is frozen["actual_HIA"] is frozen["native_qualification"] is False,
            "complete actual24 physical/synthetic cache SOURCE observations without numeric qualification")
    return dict(schema="heptatorch.canonical-bool-clone.private-cache-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_PRIVATE_CACHE_SOURCE_ONLY",
                complete_successor=successor,complete_shared_cache_SOURCE=frozen,
                actual_CPython=True,actual_Torch=False,actual_HIA=False,qualification=False)



def public_worker_module(A, custody, root, W):
    config = W["public"]["native"]
    pin = config["program"]
    U = module(custody.read(root / pin["path"], pin), root / pin["path"], "clone_public_native_entry")
    PA, pc, PI, pr, pm = U.bootstrap(root, root / config["input"]["path"], config["input"]["sha256"])
    require(A.same(PI["programs"]["worker"], pin)
            and A.same(PI["counts"], W["public"]["counts_per_image"]), "exact complete public native worker input")
    return U, PA, pc, PI, pr, pm


def read_public_source(A, custody, root, scope, W):
    U, PA, pc, PI, pr, pm = public_worker_module(A, custody, root, W)
    path = scope / "public-client/REPORT.json"
    raw = custody.read(path, limit=64 << 20)
    admission = dict(path=str(path), pin=A.identity(raw))
    client, final14 = U.read_client(PA, pc, pm, pr, admission)
    require(client["client_root"] == str(scope / "public-client/client14"), "same-job emitted public candidate14")
    expected = dict(status=client["report"]["value"]["status"],
        report=dict(path=str(path), **A.identity(raw)),
        complete_client14=client["report"]["value"]["complete_client14"],
        source_before=225, source_candidate=277, source_observations=502, targeted_mutations=7,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, public_clone_numeric_qualification=False,
        full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "public-client-source-process/runner.stdout",
                                        limit=64 << 20)), expected),
            "entire actual original public SOURCE producer stdout")
    controls = U.source_controls(PA, pc, pm, pr)
    require(A.same(A.decode(custody.read(scope / "public-native-source-process/runner.stdout",
                                        limit=64 << 20)), controls)
            and controls["total"] == 24 and controls["positive"] == 10 and controls["negative"] == 14
            and controls["complete_owner_carrier_roster_SOURCE"]["total"] == 3,
            "all actual complete public-native entry SOURCE controls before cold")
    pc.stable()
    return A.decode(A.encode(dict(schema="heptatorch.canonical-bool-clone.complete-public-source.v1",
        status="PASS_COMPLETE_SAME_JOB_PUBLIC_CLONE_SOURCE_ONLY",
        client=client, complete_final14={name: PA.identity(body) for name, body in final14.items()},
        complete_native_entry_SOURCE=controls, actual_CPython_SOURCE=True,
        actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)))


def read_public_worker(A, custody, root, scope, W, label, invocation):
    require(label in W["public"]["labels"], "only the two candidate public runs")
    U, PA, pc, PI, pr, pm = public_worker_module(A, custody, root, W)
    returned = U.read_public_clone(PA, pc, PI, pr, pm, invocation, scope / "public-workers" / label)
    frozen = A.decode(A.encode(returned))
    require(frozen["status"] == "PASS_COMPLETE_STOPPED_EIGHT_CANONICAL_PUBLIC_BOOL_CLONES"
            and frozen["finite_eight_public_clone_numeric_qualification"] is True
            and frozen["full_original_reference_case_count"] == 24
            and frozen["public_input_creation_qualified"] is False
            and frozen["cold_binary_derivation_proved_here"] is False,
            "complete exact public readback outer object and actual original24 reference")
    expected = dict(status=frozen["status"],
        report={key: frozen["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=True, actual_Torch_rerun=False,
        finite_eight_public_clone_numeric_qualification=True,
        public_input_creation_qualified=False, full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "public-worker-processes" / label / "runner.stdout",
                                        limit=64 << 20)), expected),
            "entire actual public worker stdout identifies original REPORT inside complete readback")
    return frozen


def public_result_values(A, result):
    execution = result["complete_execution"]
    require(len(execution["cases"]) == 4 and execution["actual_public_clone_calls"] == 8
            and execution["actual_reference_source_case_count"] == 24
            and execution["original147_fixture_creation_is_not_public_qualification"] is True,
            "complete four-input/eight-result public execution")
    fields = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
              "numel", "logical_hex", "physical_hex"}
    cases = []
    for case in execution["cases"]:
        require(set(case["actual_input"]["metadata"]) == fields
                and set(case["expected_reference"]) == fields and len(case["calls"]) == 2
                and case["all_tensor_and_geometry_owners_released"] is True,
                "all complete actual input and reference fields")
        calls = []
        for call in case["calls"]:
            require(set(call["actual_copy"]["metadata"]) == fields
                    and set(call["complete_reference"]) == fields
                    and call["full_input_owned_regions_unchanged"] is True
                    and call["independent_tensor_storage_version"] is True
                    and call["public_result_released"] is True,
                    "all complete actual output fields and independently checked ownership relations")
            calls.append(dict(route=call["route"],
                actual_result=call["actual_copy"]["metadata"], complete_reference=call["complete_reference"],
                record_first=call["record_first"], record_clone_end=call["record_clone_end"],
                record_end=call["record_end"], full_input_owned_regions_unchanged=True,
                independent_tensor_storage_version=True, public_result_released=True))
        cases.append(dict(input=case["input"], actual_input=case["actual_input"]["metadata"],
            expected_reference=case["expected_reference"], calls=calls,
            record_first=case["record_first"], record_end=case["record_end"],
            all_tensor_and_geometry_owners_released=True))
    return dict(schema="heptatorch.canonical-bool-clone.complete-public-result-values.v1",
        selected_ids=execution["selected_ids"], routes=execution["routes"], counts=execution["counts"],
        cases=cases, actual_public_clone_calls=8, full_original_reference_case_count=24,
        per_process_opaque_handles_pointers_and_all_raw_Owners_separately_verified_and_retained=True)


def compare_public_candidates(A, public, W):
    require(set(public) == set(W["public"]["labels"]), "both complete actual candidate public readbacks")
    left = public_result_values(A, public["candidate-a"])
    right = public_result_values(A, public["candidate-b"])
    require(A.same(left, right), "both actual candidate processes match every complete public result byte and layout")
    return dict(schema="heptatorch.canonical-bool-clone.public-candidate-comparison.v1",
        status="PASS_BOTH_CANDIDATES_ALL_EIGHT_PUBLIC_RESULTS_EQUAL",
        complete_values={"candidate-a": left, "candidate-b": right},
        complete_native_reports={label: {key: value["report"][key]
            for key in ("path", "blob_sha", "bytes", "sha256")} for label, value in public.items()},
        complete_results_equal=True, actual_public_calls_total=16, public_input_creation_qualified=False,
        finite_eight_public_clones_on_both_candidates=True, full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, exe, compiled = bootstrap(args)
    public_contract(A, custody, root, W)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.canonical-bool-clone.actual-native-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  phases={}, native_failures=[], actual_Torch_reference=None,
                  all_three_cold_images_complete=False, all_three_native_runs_complete=False,
                  complete_same_job_SOURCE=False, complete_actual_reference24=False,
                  source_binary_origins_independently_verified=False,
                  finite_direct185_candidate_byte_match=False, public_clone_qualification=False,
                  full_PyTorch_qualification=False, target_source_wheel_equivalence=False,
                  original_limit_values_unchanged=True, public_failures=[],
                  complete_public_same_job_SOURCE=False, all_two_public_runs_complete=False,
                  finite_public8_on_both_candidates=False, mutual_public_results_equal=False,
                  public_input_creation_qualified=False, complete_private_cache_SOURCE=False)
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
        report["complete_source_readback"] = A.put_complete_report(scope / "complete-source-readback.json",
                                                    A.encode(complete["source"]))
        report["complete_reference_dependency_source"] = A.put_complete_report(
            scope / "reference-dependency-source.json",
            A.encode(complete["source"]["complete_reference_dependency_SOURCE"]))
        config = W["public"]["source"]
        argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]),
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"], "--output", str(scope / "public-client")]
        report["phases"]["public-client-source"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "public-client-source-process", 600,
            (0, 1), base_environment=True, empty_stderr=False)
        require(report["phases"]["public-client-source"]["value"]["exit_code"] == 0,
                "whole same-job502 public SOURCE observations and seven mutations")
        config = W["public"]["native"]
        argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "source",
                "--repository", str(root), "--input", str(root / config["input"]["path"]),
                "--input-sha256", config["input"]["sha256"]]
        report["phases"]["public-native-source"] = run_phase(
            A, custody, S, R, W, root, argv, scope / "public-native-source-process", 600,
            (0, 1), base_environment=True, empty_stderr=False)
        require(report["phases"]["public-native-source"]["value"]["exit_code"] == 0,
                "whole public native protocol and Owner carrier SOURCE controls")
        complete["public_source"] = read_public_source(A, custody, root, scope, W)
        report["complete_public_source"] = A.put_complete_report(
            scope / "complete-public-source.json", A.encode(complete["public_source"]))
        report["complete_public_same_job_SOURCE"] = True
        V,K=private_cache_modules(A,custody,root,W)
        successor=V.verify(A,custody,root)
        report["complete_private_cache_successor"]=A.put_complete_report(
            scope/"complete-private-cache-successor.json",A.encode(successor))
        observed=K.run_source(A,custody,root,scope/"private-cache-source")
        frozen=A.decode(A.encode(observed))
        require(A.same(K.read_source(A,custody,root,scope/"private-cache-source"),frozen),
                "immediate complete cache SOURCE stop/read equality")
        complete["private_cache"]=read_private_cache_source(A,custody,root,scope,W)
        require(A.same(complete["private_cache"]["complete_successor"],successor)
                and A.same(complete["private_cache"]["complete_shared_cache_SOURCE"],frozen),
                "actual cache SOURCE and entire original successor derivation read back together")
        report["complete_private_cache_source"]=A.put_complete_report(
            scope/"complete-private-cache-source.json",A.encode(complete["private_cache"]))
        report["complete_private_cache_SOURCE"]=True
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
        report["complete_cold_readback"] = A.put_complete_report(scope / "complete-cold-readback.json", A.encode(complete["cold"]))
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
        report["complete_reference_readback"] = A.put_complete_report(scope / "complete-reference-readback.json",
                                                       A.encode(complete["reference"]))
        report["complete_actual_reference24"] = True
        (scope / "invocations").mkdir(mode=0o700)
        (scope / "workers").mkdir(mode=0o700)
        (scope / "worker-processes").mkdir(mode=0o700)
        complete["native"] = {}
        for label in STAGES:
            try:
                binary = complete["cold"]["observed_images"][label]
                invocation = dict(schema="heptatorch.canonical-bool-clone.native-invocation.v1",
                    mode="baseline" if label == "prior-raw" else "candidate", binary=binary,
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
                report["complete_native_" + label] = A.put_complete_report(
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
        (scope / "public-invocations").mkdir(mode=0o700)
        (scope / "public-workers").mkdir(mode=0o700)
        (scope / "public-worker-processes").mkdir(mode=0o700)
        complete["public"] = {}
        public_invocations = {}
        for label in W["public"]["labels"]:
            try:
                binary = complete["cold"]["observed_images"][label]
                source_pin = complete["source"]["core_report"]["pin"]
                client_report = scope / "public-client/REPORT.json"
                client_raw = custody.read(client_report, limit=64 << 20)
                invocation = dict(schema="heptatorch.rankn-canonical-bool-public-clone.native-invocation.v1",
                    binary=binary,
                    source_admission=dict(path=str(scope / "repair/REPORT.json"),
                        pin={key: source_pin[key] for key in ("blob_sha", "bytes", "sha256")}),
                    client_admission=dict(path=str(client_report), pin=A.identity(client_raw)),
                    reference_directory=str(scope / "reference"))
                path = scope / "public-invocations" / (label + ".json")
                pin = A.put(path, A.encode(invocation))
                public_invocations[label] = invocation
                require(A.same(A.decode(custody.read(path, pin)), invocation),
                        "entire public invocation bound to actual cold/source/client/reference")
                config = W["public"]["native"]
                argv = [str(exe), "-I", "-S", "-B", str(root / config["program"]["path"]), "run",
                        "--repository", str(root), "--input", str(root / config["input"]["path"]),
                        "--input-sha256", config["input"]["sha256"],
                        "--invocation", str(path), "--invocation-sha256", pin["sha256"],
                        "--output", str(scope / "public-workers" / label)]
                report["phases"]["public-native-" + label] = run_phase(
                    A, custody, S, R, W, root, argv, scope / "public-worker-processes" / label,
                    600, (0, 1), base_environment=True, empty_stderr=False)
                require(report["phases"]["public-native-" + label]["value"]["exit_code"] == 0,
                        "complete actual eight public clones on this independent candidate")
                complete["public"][label] = read_public_worker(A, custody, root, scope, W, label, invocation)
                report["complete_public_native_" + label] = A.put_complete_report(
                    scope / ("complete-public-native-" + label + ".json"), A.encode(complete["public"][label]))
            except BaseException as error:
                report["public_failures"].append(dict(label=label, type=type(error).__name__,
                    message=str(error), traceback=traceback.format_exc()))
        require(set(complete["public"]) == set(W["public"]["labels"]) and report["public_failures"] == [],
                "both independent candidate public executions completed")
        comparison = compare_public_candidates(A, complete["public"], W)
        report["complete_public_candidate_comparison"] = A.put_complete_report(
            scope / "complete-public-candidate-comparison.json", A.encode(comparison))
        require(A.same(read_source(A, custody, R, Q, F, N, root, scope, W, I), complete["source"])
                and A.same(read_public_source(A, custody, root, scope, W), complete["public_source"])
                and A.same(Q.read_complete(A, custody, root, W, I, scope / "native", R, S), complete["cold"])
                and A.same(read_reference(A, custody, F, root, scope, W), complete["reference"])
                and A.same(read_private_cache_source(A,custody,root,scope,W),complete["private_cache"]),
                "all source/client14/cache declaration/three cold products and original24 reference unchanged after public runs")
        for label in STAGES:
            require(A.same(read_worker(A, custody, N, root, scope, W, label, invocations[label]),
                           complete["native"][label]), "all original three direct185 stopped readbacks retained")
        for label in W["public"]["labels"]:
            require(A.same(read_public_worker(A, custody, root, scope, W, label, public_invocations[label]),
                           complete["public"][label]), "all complete public stopped bytes and Owner evidence identical")
        require(A.same(compare_public_candidates(A, complete["public"], W), comparison),
                "all actual public result values completely equal on final independent reread")
        report.update(status="PASS_THREE_DIRECT_IMAGES_AND_BOTH_CANDIDATES_EIGHT_PUBLIC_CLONES",
                      all_two_public_runs_complete=True, finite_public8_on_both_candidates=True,
                      mutual_public_results_equal=True, public_input_creation_qualified=False)
        pins = dict(source=report["complete_source_readback"], cold=report["complete_cold_readback"],
                    reference=report["complete_reference_readback"],
                    **{label: report["complete_native_" + label] for label in STAGES},
                    public_source=report["complete_public_source"],
                    public_comparison=report["complete_public_candidate_comparison"],
                    private_cache=report["complete_private_cache_source"],
                    private_cache_successor=report["complete_private_cache_successor"],
                    **{"public-" + label: report["complete_public_native_" + label]
                       for label in W["public"]["labels"]})
        for pin in pins.values():
            custody.read(Path(pin["path"]), pin, 64 << 20)
        report["complete_stopped_readback"] = A.put_complete_report(scope / "complete-stopped-readback.json",
            A.encode(dict(schema="heptatorch.canonical-bool-clone.complete-readback-index.v1",
                complete_readbacks=pins, all_indexed_original_files_whole_read=True,
                no_original_body_truncated=True, public_clone_qualification=False,
                full_PyTorch_qualification=False)))
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_CLONE_THREE_DIRECT_AND_PUBLIC_WORKFLOW_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            stages = retained_stage_status(A, custody, scope)
            report["retained_original_stage_status"] = A.put_complete_report(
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
            report["status"] = "FAIL_CLONE_THREE_DIRECT_AND_PUBLIC_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put_complete_report(scope / "workflow-report.json", A.encode(report))
        keys = ("actual_Torch_reference", "all_three_cold_images_complete", "all_three_native_runs_complete",
                "complete_same_job_SOURCE", "complete_actual_reference24",
                "source_binary_origins_independently_verified", "finite_direct185_candidate_byte_match",
                "public_clone_qualification", "full_PyTorch_qualification", "target_source_wheel_equivalence",
                "original_limit_values_unchanged", "native_failures", "public_failures",
                "complete_public_same_job_SOURCE", "all_two_public_runs_complete",
                "finite_public8_on_both_candidates", "mutual_public_results_equal",
                "public_input_creation_qualified", "complete_private_cache_SOURCE")
        summary = dict(schema="heptatorch.canonical-bool-clone.workflow-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       **{key: report[key] for key in keys})
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
