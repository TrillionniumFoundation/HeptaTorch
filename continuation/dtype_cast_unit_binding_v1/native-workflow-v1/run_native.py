#!/usr/bin/env python3
"""Independent dtype168 gate with canonical Bool and bounded metadata Owner support on both cold candidates."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/dtype_cast_unit_binding_v1/native-workflow-v1/"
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
            and context["GITHUB_JOB"] == "dtype-cast-unit-binding-native"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized Bool clone job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".dtype-cast-unit-binding-native-current" and retained == workspace / ".dtype-cast-unit-binding-native-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-dtype-cast-unit-binding-native-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {
            "workflow.stdout", "workflow.stderr", "python-compile-report.json",
            "python-compile.stdout", "python-compile.stderr", "python-compile.exit"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.dtype-cast-unit-binding.native-workflow-input.v1",
            "fixed independent Bool clone workflow schema")
    preflight_pin = W["programs"]["syntax_preflight"]
    preflight_body = (root / preflight_pin["path"]).read_bytes()
    require(identity(preflight_body) == {key: preflight_pin[key]
            for key in ("blob_sha", "bytes", "sha256")},
            "whole independent preflight reader before any core/support module import")
    preflight_module = module(preflight_body, root / preflight_pin["path"],
                              "dtype_metadata_owner_stopped_python_preflight")
    preflight = preflight_module.read_complete(root, retained, path, args.input_sha256, scope)
    require((scope / "python-compile.exit").read_bytes() == b"0\n",
            "all runtime Python bodies compiled before loading this controller")
    pin = W["core_program"]
    body = (root / pin["path"]).read_bytes()
    require(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "whole fixed core utility before import")
    A = module(body, root / pin["path"], "clone_complete_core_source")
    custody = A.Custody()
    custody.read(scope / "python-compile-report.json", preflight["report"], 64 << 20)
    custody.read(scope / "python-compile.exit")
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
    return A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, executable, compiled, preflight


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
            and source["external_source_call_sites"] == 22179
            and source["full_canonical91b7_runtime_preserved"] is True
            and source["metadata_owner_scope_expanded_only_as_declared"] is True
            and source["original_source_clone_defect_not_claimed"] is True,
            "exact same-job core source and all original14 client roots")
    actual = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))
    require(A.same(actual, dict(status=A.SOURCE_STATUS, report=source_pin, authority=A.AUTHORITY)),
            "complete actual core SOURCE stdout binds entire report")
    reference = W["reference"]
    RA, rc, RI, rr, parent, modules, bodies, selection = F.bootstrap(
        root, root / reference["input"]["path"], reference["input"]["sha256"])
    reference_source = dict(schema="heptatorch.dtype-to168.reference-source.v1",
        status="PASS_COMPLETE_DTYPE168_REFERENCE_SOURCE_ONLY",
        declared_case_count=168, actual_reference_attempts=168,
        actual_plan=F.case_plan(RA, parent, modules, selection), fixed_dependencies=RI["dependencies"],
        layout_source_controls=modules["layout_source_controls"],
        actual_CPython_source_execution=True, actual_Torch=False, actual_HIA=False, qualification=False)
    require(A.same(A.decode(custody.read(scope / "reference-source-process/runner.stdout", limit=64 << 20)),
                   reference_source), "entire actual independent reference SOURCE stdout")
    rc.stable()
    native = W["native"]
    NA, nc, NI, nr, nm = N.bootstrap(root, root / native["input"]["path"], native["input"]["sha256"])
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
    return dict(schema="heptatorch.dtype-metadata-owner.complete-source-readback.v1",
                status="PASS_COMPLETE_SAME_JOB_DTYPE_CORE_REFERENCE_SOURCE_ONLY",
                core_report=dict(pin=source_pin, value=source),
                complete_reference_SOURCE=reference_source,
                complete_client14_import_SOURCE=import_source,
                complete_reference_dependency_SOURCE=dependency_source,
                actual_CPython=True, actual_HIA=False, actual_Torch=False, qualification=False)


def read_reference(A, custody, F, root, scope, W):
    config = W["reference"]
    result = F.read_complete_reference(root, root / config["input"]["path"],
                                       config["input"]["sha256"], scope / "reference")
    require(result["status"] == "PASS_COMPLETE_STOPPED_DTYPE168_TORCH_REFERENCE_ONLY",
            "entire fixed actual168 private reference completed")
    raw = custody.read(scope / "reference/reference-report.json", limit=64 << 20)
    expected = dict(status=F.PARENT_PASS,
                    report=dict(path=str(scope / "reference/reference-report.json"), **A.identity(raw)))
    require(A.same(A.decode(custody.read(scope / "reference-process/runner.stdout", limit=64 << 20)), expected),
            "complete original actual reference parent stdout")
    return A.decode(A.encode(result))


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
    roles.append(("public-client-SOURCE", "public-client/REPORT.json"))
    roles.extend(("public-" + label, "public-workers/" + label + "/REPORT.json")
                 for label in ("candidate-a", "candidate-b"))
    records = []
    fields = ("schema", "status", "primary", "primary_failure", "error", "retention_error",
              "retention_failures", "actual_HIA_execution", "actual_HIA_compilation",
              "actual_Torch_reference", "finite_defined_dtype_numeric_qualification",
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
    return dict(schema="heptatorch.dtype-to.retained-stage-status.v1",
                complete_original_reports_whole_read=True, records=records,
                no_qualification_inferred_from_missing_reports=True)


DTYPE_EXTENSION = json.loads("{\"schema\":\"heptatorch.dtype-to.actual-workflow-extension.v1\",\"original_workflow\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/native-workflow-v1/workflow-input.json\",\"blob_sha\":\"96f4b3490a047a4f6f17acdae3fff0118fc8c72f\",\"bytes\":139319,\"sha256\":\"d8005115e490d948559c2dfdbe9d1ce83b0e5d185c4e418afdc5a6343c90842d\"},\"original_runner\":{\"path\":\"continuation/bool_clone_canonical_successor_v1/native-workflow-v1/run_native.py\",\"blob_sha\":\"d34133b2bbbfd93dbbfd7745e5716a119f738729\",\"bytes\":71705,\"sha256\":\"fc6ae6dbb24c3c4de4de5b939c38aa979a90cf5c1fa84f271128a1307c4abea3\"},\"entry_ready\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/READY-reference-native.json\",\"blob_sha\":\"d8247ad5bef59aba657de62641b178d0e9f703e9\",\"bytes\":81743,\"sha256\":\"e419526db539247cab8285952a338d74ca669abc8dbc262d38c9a1b85ff7af5f\"},\"entry_derivation\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/complete-entry-derivation.json\",\"blob_sha\":\"e7083b0a472d42c6844765333d93cf57a09be364\",\"bytes\":390690,\"sha256\":\"048459e0d92cc179616b6c4ee684f6055aa88abd469b454abff137e529216988\"},\"public\":{\"schema\":\"heptatorch.dtype-to.public-extension.v1\",\"source\":{\"program\":{\"path\":\"continuation/dtype_to_public_v1/apply_client.py\",\"blob_sha\":\"5994536900966940949919f9e7c28a839263f01d\",\"bytes\":12859,\"sha256\":\"ec36a92a98da53432ae58aad322cdd4cb5daecafeeaa3ada9b2140fbc8dbe73f\"},\"input\":{\"path\":\"continuation/dtype_to_public_v1/input.json\",\"blob_sha\":\"ecc28f0147587633488a77ee1c8528f6b059850c\",\"bytes\":4079,\"sha256\":\"d958dd78c5e0449b1642f1b7113cb0246b4d5983768bb461d302d9d6d4436057\"},\"ready\":{\"path\":\"continuation/dtype_to_public_v1/READY-source.json\",\"blob_sha\":\"17b05bc0f953b317ae8ebe34cced74dcfe31cbea\",\"bytes\":28646,\"sha256\":\"ede05ad9881acb68a951656985ff4a3034ee4a164cd093cecf66a0f0fe6d8441\"}},\"native\":{\"program\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/native_public_to.py\",\"blob_sha\":\"14735c4c414a88867e1202e2544c5dcbe80bb6d5\",\"bytes\":71928,\"sha256\":\"202babc141018312977576c1f195c95e7f29d9969a4523d8846d706a36fdd14d\"},\"input\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/native-input.json\",\"blob_sha\":\"47208889b257f07c83838a8e466b76a44124a803\",\"bytes\":13507,\"sha256\":\"75161aa359bc209b9bd3b0e8a9320050a5058e832fbfbe0be8798ef97252a9d2\"},\"ready\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/READY-reference-native.json\",\"blob_sha\":\"d8247ad5bef59aba657de62641b178d0e9f703e9\",\"bytes\":81743,\"sha256\":\"e419526db539247cab8285952a338d74ca669abc8dbc262d38c9a1b85ff7af5f\"}},\"labels\":[\"candidate-a\",\"candidate-b\"],\"counts_per_image\":{\"cases\":168,\"identity_calls\":42,\"cross_dtype_calls\":126,\"portable_numeric_domain_calls\":166,\"unqualified_float_to_i64_calls\":2,\"declared_calls\":925,\"actual_frames\":926,\"owner_observations\":1851},\"source_deadline_seconds\":600,\"each_native_deadline_seconds\":600},\"reference\":{\"program\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/reference_to.py\",\"blob_sha\":\"a25fe665588b501a3798f1d371acf701a86fcd97\",\"bytes\":55699,\"sha256\":\"ee748414e69e3211c0820b6a8b849b9b6b2a72c2d10ef827dbc337592107ebd0\"},\"input\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/dtype-reference-input.json\",\"blob_sha\":\"5aea1ee755f31dbe1d6f463cb929c7a0bef5cf5c\",\"bytes\":7770,\"sha256\":\"f79de658d632a2fb85ed075648d94df6acaa6beb3f23ce0a267bbf757a6b3aa1\"},\"selection\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/dtype-selection.json\",\"blob_sha\":\"5892951352e6e95dbe4408c08e23592396464175\",\"bytes\":22660,\"sha256\":\"d440b05ba2793ded4e6d894c36cf3b0c371fd8fd94ce1e05cee01321168f34c3\"},\"cases\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/cases.py\",\"blob_sha\":\"4734b5433dec958f758723f313f7c616b43a1829\",\"bytes\":12676,\"sha256\":\"087a995fa464fef2e22f7cb845163756ab7cd8adb67974497692a9ec53d74b53\"},\"actual_calls\":168,\"private_children\":1},\"cold_program\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/workflow-v1/cold_images.py\",\"blob_sha\":\"34cdba068196ae81223fa07da4b344b8f0367229\",\"bytes\":28420,\"sha256\":\"542b8a8ab8e2cea8eafa0cef747df127b258981bacda2967fdf2eb4d2b6d4c47\"},\"old_Bool_workflow_population_not_modified\":true,\"old_Bool_numeric_qualification_transferred\":false,\"existing_HIA_cast_functions_changed\":false}")
DTYPE_ROLES = json.loads("[[\"private-process-identity-diagnostic\",\"reference/dtype-byte-batch/output/process-identity-diagnostic.json\"],[\"private-complete-reference-inputs\",\"reference/dtype-byte-batch/output/private-reference-custody/reference-inputs.json\"],[\"workflow-summary\",\"workflow-summary.json\"],[\"reference-dependency-SOURCE\",\"reference-dependency-source.json\"],[\"original-stage-status\",\"retained-stage-status.json\"],[\"workflow-stderr\",\"workflow.stderr\"],[\"workflow-exit\",\"workflow.exit\"],[\"current-job\",\"current-job.json\"],[\"workflow-report\",\"workflow-report.json\"],[\"workflow-stdout\",\"workflow.stdout\"],[\"complete-stopped-readback\",\"complete-stopped-readback.json\"],[\"emitter-source-controls\",\"emitter-source-controls/report.json\"],[\"recovery-json\",\"recovery-process/runner.json\"],[\"recovery-stdout\",\"recovery-process/runner.stdout\"],[\"recovery-stderr\",\"recovery-process/runner.stderr\"],[\"core-source-json\",\"apply-process/runner.json\"],[\"core-source-stdout\",\"apply-process/runner.stdout\"],[\"core-source-stderr\",\"apply-process/runner.stderr\"],[\"reference-source-json\",\"reference-source-process/runner.json\"],[\"reference-source-stdout\",\"reference-source-process/runner.stdout\"],[\"reference-source-stderr\",\"reference-source-process/runner.stderr\"],[\"three-cold-json\",\"cold-process/runner.json\"],[\"three-cold-stdout\",\"cold-process/runner.stdout\"],[\"three-cold-stderr\",\"cold-process/runner.stderr\"],[\"reference-preparation-json\",\"reference-preparation-process/runner.json\"],[\"reference-preparation-stdout\",\"reference-preparation-process/runner.stdout\"],[\"reference-preparation-stderr\",\"reference-preparation-process/runner.stderr\"],[\"reference-parent-json\",\"reference-process/runner.json\"],[\"reference-parent-stdout\",\"reference-process/runner.stdout\"],[\"reference-parent-stderr\",\"reference-process/runner.stderr\"],[\"core-source-report\",\"repair/REPORT.json\"],[\"complete-source-readback\",\"complete-source-readback.json\"],[\"complete-three-cold-report\",\"native/REPORT.json\"],[\"complete-cold-readback\",\"complete-cold-readback.json\"],[\"reference-report\",\"reference/reference-report.json\"],[\"reference-family\",\"reference/dtype-reference.json\"],[\"complete-reference-readback\",\"complete-reference-readback.json\"],[\"recovered-source-report\",\"recovered/report.json\"],[\"recovered-source-summary\",\"recovered/summary.json\"],[\"recovered-source-invocation\",\"recovered/invocation.json\"],[\"original-restore-report\",\"recovered/original-restore/REPORT.json\"],[\"fixed-Torch-install\",\"reference-preparation/evidence/pytorch-install.json\"],[\"original-reference-role-copies\",\"reference-preparation/evidence/original-role-copies.json\"],[\"private-reference-preparation\",\"reference-preparation/evidence/private-preparation.json\"],[\"independent-private-preparation\",\"reference-preparation/independent-preparation/report.json\"],[\"reference-preparation-source-controls\",\"reference-preparation/source-controls.json\"],[\"prior-raw-build\",\"native/prior-raw/native/build.json\"],[\"prior-raw-builder-json\",\"native/prior-raw/supervisor/runner.json\"],[\"prior-raw-builder-stdout\",\"native/prior-raw/supervisor/runner.stdout\"],[\"prior-raw-builder-stderr\",\"native/prior-raw/supervisor/runner.stderr\"],[\"candidate-a-build\",\"native/candidate-a/native/build.json\"],[\"candidate-a-builder-json\",\"native/candidate-a/supervisor/runner.json\"],[\"candidate-a-builder-stdout\",\"native/candidate-a/supervisor/runner.stdout\"],[\"candidate-a-builder-stderr\",\"native/candidate-a/supervisor/runner.stderr\"],[\"candidate-b-build\",\"native/candidate-b/native/build.json\"],[\"candidate-b-builder-json\",\"native/candidate-b/supervisor/runner.json\"],[\"candidate-b-builder-stdout\",\"native/candidate-b/supervisor/runner.stdout\"],[\"candidate-b-builder-stderr\",\"native/candidate-b/supervisor/runner.stderr\"],[\"restore-process-json\",\"recovered/restore-process/runner.json\"],[\"restore-process-stdout\",\"recovered/restore-process/runner.stdout\"],[\"restore-process-stderr\",\"recovered/restore-process/runner.stderr\"],[\"reference-private-process-json\",\"reference/dtype-byte-batch/process/runner.json\"],[\"reference-private-process-stdout\",\"reference/dtype-byte-batch/process/runner.stdout\"],[\"reference-private-process-stderr\",\"reference/dtype-byte-batch/process/runner.stderr\"],[\"reference-child-report\",\"reference/dtype-byte-batch/output/report.json\"],[\"reference-child-observation\",\"reference/dtype-byte-batch/observation.json\"],[\"reference-private-custody\",\"reference/dtype-byte-batch/output/private-reference-custody/binding.json\"],[\"public-client-source-json\",\"public-client-source-process/runner.json\"],[\"public-client-source-stdout\",\"public-client-source-process/runner.stdout\"],[\"public-client-source-stderr\",\"public-client-source-process/runner.stderr\"],[\"public-native-source-json\",\"public-native-source-process/runner.json\"],[\"public-native-source-stdout\",\"public-native-source-process/runner.stdout\"],[\"public-native-source-stderr\",\"public-native-source-process/runner.stderr\"],[\"public-client-report\",\"public-client/REPORT.json\"],[\"complete-public-source\",\"complete-public-source.json\"],[\"public-candidate-a-process-json\",\"public-worker-processes/candidate-a/runner.json\"],[\"public-candidate-a-process-stdout\",\"public-worker-processes/candidate-a/runner.stdout\"],[\"public-candidate-a-process-stderr\",\"public-worker-processes/candidate-a/runner.stderr\"],[\"public-candidate-a-invocation\",\"public-invocations/candidate-a.json\"],[\"public-candidate-a-native-report\",\"public-workers/candidate-a/REPORT.json\"],[\"public-candidate-a-observations\",\"public-workers/candidate-a/observations.json\"],[\"public-candidate-a-complete-readback\",\"complete-public-native-candidate-a.json\"],[\"public-candidate-b-process-json\",\"public-worker-processes/candidate-b/runner.json\"],[\"public-candidate-b-process-stdout\",\"public-worker-processes/candidate-b/runner.stdout\"],[\"public-candidate-b-process-stderr\",\"public-worker-processes/candidate-b/runner.stderr\"],[\"public-candidate-b-invocation\",\"public-invocations/candidate-b.json\"],[\"public-candidate-b-native-report\",\"public-workers/candidate-b/REPORT.json\"],[\"public-candidate-b-observations\",\"public-workers/candidate-b/observations.json\"],[\"public-candidate-b-complete-readback\",\"complete-public-native-candidate-b.json\"],[\"public-mutual-comparison\",\"complete-public-candidate-comparison.json\"],[\"priority-emitter-SOURCE\",\"priority-emitter-controls/report.json\"],[\"explicit-private-cache-SOURCE\",\"private-cache-source/report.json\"],[\"complete-explicit-private-cache-SOURCE\",\"complete-private-cache-source.json\"],[\"complete-bool-private-cache-successor\",\"complete-private-cache-successor.json\"],[\"private-cache-declaration\",\"reference/dtype-byte-batch/output/private-reference-custody/cache-declaration.json\"],[\"reference-before-000\",\"reference/dtype-byte-batch/output/before-000-to.json\"],[\"reference-observed-000\",\"reference/dtype-byte-batch/output/observed-000-to.json\"],[\"reference-before-001\",\"reference/dtype-byte-batch/output/before-001-to.json\"],[\"reference-observed-001\",\"reference/dtype-byte-batch/output/observed-001-to.json\"],[\"reference-before-002\",\"reference/dtype-byte-batch/output/before-002-to.json\"],[\"reference-observed-002\",\"reference/dtype-byte-batch/output/observed-002-to.json\"],[\"reference-before-003\",\"reference/dtype-byte-batch/output/before-003-to.json\"],[\"reference-observed-003\",\"reference/dtype-byte-batch/output/observed-003-to.json\"],[\"reference-before-004\",\"reference/dtype-byte-batch/output/before-004-to.json\"],[\"reference-observed-004\",\"reference/dtype-byte-batch/output/observed-004-to.json\"],[\"reference-before-005\",\"reference/dtype-byte-batch/output/before-005-to.json\"],[\"reference-observed-005\",\"reference/dtype-byte-batch/output/observed-005-to.json\"],[\"reference-before-006\",\"reference/dtype-byte-batch/output/before-006-to.json\"],[\"reference-observed-006\",\"reference/dtype-byte-batch/output/observed-006-to.json\"],[\"reference-before-007\",\"reference/dtype-byte-batch/output/before-007-to.json\"],[\"reference-observed-007\",\"reference/dtype-byte-batch/output/observed-007-to.json\"],[\"reference-before-008\",\"reference/dtype-byte-batch/output/before-008-to.json\"],[\"reference-observed-008\",\"reference/dtype-byte-batch/output/observed-008-to.json\"],[\"reference-before-009\",\"reference/dtype-byte-batch/output/before-009-to.json\"],[\"reference-observed-009\",\"reference/dtype-byte-batch/output/observed-009-to.json\"],[\"reference-before-010\",\"reference/dtype-byte-batch/output/before-010-to.json\"],[\"reference-observed-010\",\"reference/dtype-byte-batch/output/observed-010-to.json\"],[\"reference-before-011\",\"reference/dtype-byte-batch/output/before-011-to.json\"],[\"reference-observed-011\",\"reference/dtype-byte-batch/output/observed-011-to.json\"],[\"reference-before-012\",\"reference/dtype-byte-batch/output/before-012-to.json\"],[\"reference-observed-012\",\"reference/dtype-byte-batch/output/observed-012-to.json\"],[\"reference-before-013\",\"reference/dtype-byte-batch/output/before-013-to.json\"],[\"reference-observed-013\",\"reference/dtype-byte-batch/output/observed-013-to.json\"],[\"reference-before-014\",\"reference/dtype-byte-batch/output/before-014-to.json\"],[\"reference-observed-014\",\"reference/dtype-byte-batch/output/observed-014-to.json\"],[\"reference-before-015\",\"reference/dtype-byte-batch/output/before-015-to.json\"],[\"reference-observed-015\",\"reference/dtype-byte-batch/output/observed-015-to.json\"],[\"reference-before-016\",\"reference/dtype-byte-batch/output/before-016-to.json\"],[\"reference-observed-016\",\"reference/dtype-byte-batch/output/observed-016-to.json\"],[\"reference-before-017\",\"reference/dtype-byte-batch/output/before-017-to.json\"],[\"reference-observed-017\",\"reference/dtype-byte-batch/output/observed-017-to.json\"],[\"reference-before-018\",\"reference/dtype-byte-batch/output/before-018-to.json\"],[\"reference-observed-018\",\"reference/dtype-byte-batch/output/observed-018-to.json\"],[\"reference-before-019\",\"reference/dtype-byte-batch/output/before-019-to.json\"],[\"reference-observed-019\",\"reference/dtype-byte-batch/output/observed-019-to.json\"],[\"reference-before-020\",\"reference/dtype-byte-batch/output/before-020-to.json\"],[\"reference-observed-020\",\"reference/dtype-byte-batch/output/observed-020-to.json\"],[\"reference-before-021\",\"reference/dtype-byte-batch/output/before-021-to.json\"],[\"reference-observed-021\",\"reference/dtype-byte-batch/output/observed-021-to.json\"],[\"reference-before-022\",\"reference/dtype-byte-batch/output/before-022-to.json\"],[\"reference-observed-022\",\"reference/dtype-byte-batch/output/observed-022-to.json\"],[\"reference-before-023\",\"reference/dtype-byte-batch/output/before-023-to.json\"],[\"reference-observed-023\",\"reference/dtype-byte-batch/output/observed-023-to.json\"],[\"reference-before-024\",\"reference/dtype-byte-batch/output/before-024-to.json\"],[\"reference-observed-024\",\"reference/dtype-byte-batch/output/observed-024-to.json\"],[\"reference-before-025\",\"reference/dtype-byte-batch/output/before-025-to.json\"],[\"reference-observed-025\",\"reference/dtype-byte-batch/output/observed-025-to.json\"],[\"reference-before-026\",\"reference/dtype-byte-batch/output/before-026-to.json\"],[\"reference-observed-026\",\"reference/dtype-byte-batch/output/observed-026-to.json\"],[\"reference-before-027\",\"reference/dtype-byte-batch/output/before-027-to.json\"],[\"reference-observed-027\",\"reference/dtype-byte-batch/output/observed-027-to.json\"],[\"reference-before-028\",\"reference/dtype-byte-batch/output/before-028-to.json\"],[\"reference-observed-028\",\"reference/dtype-byte-batch/output/observed-028-to.json\"],[\"reference-before-029\",\"reference/dtype-byte-batch/output/before-029-to.json\"],[\"reference-observed-029\",\"reference/dtype-byte-batch/output/observed-029-to.json\"],[\"reference-before-030\",\"reference/dtype-byte-batch/output/before-030-to.json\"],[\"reference-observed-030\",\"reference/dtype-byte-batch/output/observed-030-to.json\"],[\"reference-before-031\",\"reference/dtype-byte-batch/output/before-031-to.json\"],[\"reference-observed-031\",\"reference/dtype-byte-batch/output/observed-031-to.json\"],[\"reference-before-032\",\"reference/dtype-byte-batch/output/before-032-to.json\"],[\"reference-observed-032\",\"reference/dtype-byte-batch/output/observed-032-to.json\"],[\"reference-before-033\",\"reference/dtype-byte-batch/output/before-033-to.json\"],[\"reference-observed-033\",\"reference/dtype-byte-batch/output/observed-033-to.json\"],[\"reference-before-034\",\"reference/dtype-byte-batch/output/before-034-to.json\"],[\"reference-observed-034\",\"reference/dtype-byte-batch/output/observed-034-to.json\"],[\"reference-before-035\",\"reference/dtype-byte-batch/output/before-035-to.json\"],[\"reference-observed-035\",\"reference/dtype-byte-batch/output/observed-035-to.json\"],[\"reference-before-036\",\"reference/dtype-byte-batch/output/before-036-to.json\"],[\"reference-observed-036\",\"reference/dtype-byte-batch/output/observed-036-to.json\"],[\"reference-before-037\",\"reference/dtype-byte-batch/output/before-037-to.json\"],[\"reference-observed-037\",\"reference/dtype-byte-batch/output/observed-037-to.json\"],[\"reference-before-038\",\"reference/dtype-byte-batch/output/before-038-to.json\"],[\"reference-observed-038\",\"reference/dtype-byte-batch/output/observed-038-to.json\"],[\"reference-before-039\",\"reference/dtype-byte-batch/output/before-039-to.json\"],[\"reference-observed-039\",\"reference/dtype-byte-batch/output/observed-039-to.json\"],[\"reference-before-040\",\"reference/dtype-byte-batch/output/before-040-to.json\"],[\"reference-observed-040\",\"reference/dtype-byte-batch/output/observed-040-to.json\"],[\"reference-before-041\",\"reference/dtype-byte-batch/output/before-041-to.json\"],[\"reference-observed-041\",\"reference/dtype-byte-batch/output/observed-041-to.json\"],[\"reference-before-042\",\"reference/dtype-byte-batch/output/before-042-to.json\"],[\"reference-observed-042\",\"reference/dtype-byte-batch/output/observed-042-to.json\"],[\"reference-before-043\",\"reference/dtype-byte-batch/output/before-043-to.json\"],[\"reference-observed-043\",\"reference/dtype-byte-batch/output/observed-043-to.json\"],[\"reference-before-044\",\"reference/dtype-byte-batch/output/before-044-to.json\"],[\"reference-observed-044\",\"reference/dtype-byte-batch/output/observed-044-to.json\"],[\"reference-before-045\",\"reference/dtype-byte-batch/output/before-045-to.json\"],[\"reference-observed-045\",\"reference/dtype-byte-batch/output/observed-045-to.json\"],[\"reference-before-046\",\"reference/dtype-byte-batch/output/before-046-to.json\"],[\"reference-observed-046\",\"reference/dtype-byte-batch/output/observed-046-to.json\"],[\"reference-before-047\",\"reference/dtype-byte-batch/output/before-047-to.json\"],[\"reference-observed-047\",\"reference/dtype-byte-batch/output/observed-047-to.json\"],[\"reference-before-048\",\"reference/dtype-byte-batch/output/before-048-to.json\"],[\"reference-observed-048\",\"reference/dtype-byte-batch/output/observed-048-to.json\"],[\"reference-before-049\",\"reference/dtype-byte-batch/output/before-049-to.json\"],[\"reference-observed-049\",\"reference/dtype-byte-batch/output/observed-049-to.json\"],[\"reference-before-050\",\"reference/dtype-byte-batch/output/before-050-to.json\"],[\"reference-observed-050\",\"reference/dtype-byte-batch/output/observed-050-to.json\"],[\"reference-before-051\",\"reference/dtype-byte-batch/output/before-051-to.json\"],[\"reference-observed-051\",\"reference/dtype-byte-batch/output/observed-051-to.json\"],[\"reference-before-052\",\"reference/dtype-byte-batch/output/before-052-to.json\"],[\"reference-observed-052\",\"reference/dtype-byte-batch/output/observed-052-to.json\"],[\"reference-before-053\",\"reference/dtype-byte-batch/output/before-053-to.json\"],[\"reference-observed-053\",\"reference/dtype-byte-batch/output/observed-053-to.json\"],[\"reference-before-054\",\"reference/dtype-byte-batch/output/before-054-to.json\"],[\"reference-observed-054\",\"reference/dtype-byte-batch/output/observed-054-to.json\"],[\"reference-before-055\",\"reference/dtype-byte-batch/output/before-055-to.json\"],[\"reference-observed-055\",\"reference/dtype-byte-batch/output/observed-055-to.json\"],[\"reference-before-056\",\"reference/dtype-byte-batch/output/before-056-to.json\"],[\"reference-observed-056\",\"reference/dtype-byte-batch/output/observed-056-to.json\"],[\"reference-before-057\",\"reference/dtype-byte-batch/output/before-057-to.json\"],[\"reference-observed-057\",\"reference/dtype-byte-batch/output/observed-057-to.json\"],[\"reference-before-058\",\"reference/dtype-byte-batch/output/before-058-to.json\"],[\"reference-observed-058\",\"reference/dtype-byte-batch/output/observed-058-to.json\"],[\"reference-before-059\",\"reference/dtype-byte-batch/output/before-059-to.json\"],[\"reference-observed-059\",\"reference/dtype-byte-batch/output/observed-059-to.json\"],[\"reference-before-060\",\"reference/dtype-byte-batch/output/before-060-to.json\"],[\"reference-observed-060\",\"reference/dtype-byte-batch/output/observed-060-to.json\"],[\"reference-before-061\",\"reference/dtype-byte-batch/output/before-061-to.json\"],[\"reference-observed-061\",\"reference/dtype-byte-batch/output/observed-061-to.json\"],[\"reference-before-062\",\"reference/dtype-byte-batch/output/before-062-to.json\"],[\"reference-observed-062\",\"reference/dtype-byte-batch/output/observed-062-to.json\"],[\"reference-before-063\",\"reference/dtype-byte-batch/output/before-063-to.json\"],[\"reference-observed-063\",\"reference/dtype-byte-batch/output/observed-063-to.json\"],[\"reference-before-064\",\"reference/dtype-byte-batch/output/before-064-to.json\"],[\"reference-observed-064\",\"reference/dtype-byte-batch/output/observed-064-to.json\"],[\"reference-before-065\",\"reference/dtype-byte-batch/output/before-065-to.json\"],[\"reference-observed-065\",\"reference/dtype-byte-batch/output/observed-065-to.json\"],[\"reference-before-066\",\"reference/dtype-byte-batch/output/before-066-to.json\"],[\"reference-observed-066\",\"reference/dtype-byte-batch/output/observed-066-to.json\"],[\"reference-before-067\",\"reference/dtype-byte-batch/output/before-067-to.json\"],[\"reference-observed-067\",\"reference/dtype-byte-batch/output/observed-067-to.json\"],[\"reference-before-068\",\"reference/dtype-byte-batch/output/before-068-to.json\"],[\"reference-observed-068\",\"reference/dtype-byte-batch/output/observed-068-to.json\"],[\"reference-before-069\",\"reference/dtype-byte-batch/output/before-069-to.json\"],[\"reference-observed-069\",\"reference/dtype-byte-batch/output/observed-069-to.json\"],[\"reference-before-070\",\"reference/dtype-byte-batch/output/before-070-to.json\"],[\"reference-observed-070\",\"reference/dtype-byte-batch/output/observed-070-to.json\"],[\"reference-before-071\",\"reference/dtype-byte-batch/output/before-071-to.json\"],[\"reference-observed-071\",\"reference/dtype-byte-batch/output/observed-071-to.json\"],[\"reference-before-072\",\"reference/dtype-byte-batch/output/before-072-to.json\"],[\"reference-observed-072\",\"reference/dtype-byte-batch/output/observed-072-to.json\"],[\"reference-before-073\",\"reference/dtype-byte-batch/output/before-073-to.json\"],[\"reference-observed-073\",\"reference/dtype-byte-batch/output/observed-073-to.json\"],[\"reference-before-074\",\"reference/dtype-byte-batch/output/before-074-to.json\"],[\"reference-observed-074\",\"reference/dtype-byte-batch/output/observed-074-to.json\"],[\"reference-before-075\",\"reference/dtype-byte-batch/output/before-075-to.json\"],[\"reference-observed-075\",\"reference/dtype-byte-batch/output/observed-075-to.json\"],[\"reference-before-076\",\"reference/dtype-byte-batch/output/before-076-to.json\"],[\"reference-observed-076\",\"reference/dtype-byte-batch/output/observed-076-to.json\"],[\"reference-before-077\",\"reference/dtype-byte-batch/output/before-077-to.json\"],[\"reference-observed-077\",\"reference/dtype-byte-batch/output/observed-077-to.json\"],[\"reference-before-078\",\"reference/dtype-byte-batch/output/before-078-to.json\"],[\"reference-observed-078\",\"reference/dtype-byte-batch/output/observed-078-to.json\"],[\"reference-before-079\",\"reference/dtype-byte-batch/output/before-079-to.json\"],[\"reference-observed-079\",\"reference/dtype-byte-batch/output/observed-079-to.json\"],[\"reference-before-080\",\"reference/dtype-byte-batch/output/before-080-to.json\"],[\"reference-observed-080\",\"reference/dtype-byte-batch/output/observed-080-to.json\"],[\"reference-before-081\",\"reference/dtype-byte-batch/output/before-081-to.json\"],[\"reference-observed-081\",\"reference/dtype-byte-batch/output/observed-081-to.json\"],[\"reference-before-082\",\"reference/dtype-byte-batch/output/before-082-to.json\"],[\"reference-observed-082\",\"reference/dtype-byte-batch/output/observed-082-to.json\"],[\"reference-before-083\",\"reference/dtype-byte-batch/output/before-083-to.json\"],[\"reference-observed-083\",\"reference/dtype-byte-batch/output/observed-083-to.json\"],[\"reference-before-084\",\"reference/dtype-byte-batch/output/before-084-to.json\"],[\"reference-observed-084\",\"reference/dtype-byte-batch/output/observed-084-to.json\"],[\"reference-before-085\",\"reference/dtype-byte-batch/output/before-085-to.json\"],[\"reference-observed-085\",\"reference/dtype-byte-batch/output/observed-085-to.json\"],[\"reference-before-086\",\"reference/dtype-byte-batch/output/before-086-to.json\"],[\"reference-observed-086\",\"reference/dtype-byte-batch/output/observed-086-to.json\"],[\"reference-before-087\",\"reference/dtype-byte-batch/output/before-087-to.json\"],[\"reference-observed-087\",\"reference/dtype-byte-batch/output/observed-087-to.json\"],[\"reference-before-088\",\"reference/dtype-byte-batch/output/before-088-to.json\"],[\"reference-observed-088\",\"reference/dtype-byte-batch/output/observed-088-to.json\"],[\"reference-before-089\",\"reference/dtype-byte-batch/output/before-089-to.json\"],[\"reference-observed-089\",\"reference/dtype-byte-batch/output/observed-089-to.json\"],[\"reference-before-090\",\"reference/dtype-byte-batch/output/before-090-to.json\"],[\"reference-observed-090\",\"reference/dtype-byte-batch/output/observed-090-to.json\"],[\"reference-before-091\",\"reference/dtype-byte-batch/output/before-091-to.json\"],[\"reference-observed-091\",\"reference/dtype-byte-batch/output/observed-091-to.json\"],[\"reference-before-092\",\"reference/dtype-byte-batch/output/before-092-to.json\"],[\"reference-observed-092\",\"reference/dtype-byte-batch/output/observed-092-to.json\"],[\"reference-before-093\",\"reference/dtype-byte-batch/output/before-093-to.json\"],[\"reference-observed-093\",\"reference/dtype-byte-batch/output/observed-093-to.json\"],[\"reference-before-094\",\"reference/dtype-byte-batch/output/before-094-to.json\"],[\"reference-observed-094\",\"reference/dtype-byte-batch/output/observed-094-to.json\"],[\"reference-before-095\",\"reference/dtype-byte-batch/output/before-095-to.json\"],[\"reference-observed-095\",\"reference/dtype-byte-batch/output/observed-095-to.json\"],[\"reference-before-096\",\"reference/dtype-byte-batch/output/before-096-to.json\"],[\"reference-observed-096\",\"reference/dtype-byte-batch/output/observed-096-to.json\"],[\"reference-before-097\",\"reference/dtype-byte-batch/output/before-097-to.json\"],[\"reference-observed-097\",\"reference/dtype-byte-batch/output/observed-097-to.json\"],[\"reference-before-098\",\"reference/dtype-byte-batch/output/before-098-to.json\"],[\"reference-observed-098\",\"reference/dtype-byte-batch/output/observed-098-to.json\"],[\"reference-before-099\",\"reference/dtype-byte-batch/output/before-099-to.json\"],[\"reference-observed-099\",\"reference/dtype-byte-batch/output/observed-099-to.json\"],[\"reference-before-100\",\"reference/dtype-byte-batch/output/before-100-to.json\"],[\"reference-observed-100\",\"reference/dtype-byte-batch/output/observed-100-to.json\"],[\"reference-before-101\",\"reference/dtype-byte-batch/output/before-101-to.json\"],[\"reference-observed-101\",\"reference/dtype-byte-batch/output/observed-101-to.json\"],[\"reference-before-102\",\"reference/dtype-byte-batch/output/before-102-to.json\"],[\"reference-observed-102\",\"reference/dtype-byte-batch/output/observed-102-to.json\"],[\"reference-before-103\",\"reference/dtype-byte-batch/output/before-103-to.json\"],[\"reference-observed-103\",\"reference/dtype-byte-batch/output/observed-103-to.json\"],[\"reference-before-104\",\"reference/dtype-byte-batch/output/before-104-to.json\"],[\"reference-observed-104\",\"reference/dtype-byte-batch/output/observed-104-to.json\"],[\"reference-before-105\",\"reference/dtype-byte-batch/output/before-105-to.json\"],[\"reference-observed-105\",\"reference/dtype-byte-batch/output/observed-105-to.json\"],[\"reference-before-106\",\"reference/dtype-byte-batch/output/before-106-to.json\"],[\"reference-observed-106\",\"reference/dtype-byte-batch/output/observed-106-to.json\"],[\"reference-before-107\",\"reference/dtype-byte-batch/output/before-107-to.json\"],[\"reference-observed-107\",\"reference/dtype-byte-batch/output/observed-107-to.json\"],[\"reference-before-108\",\"reference/dtype-byte-batch/output/before-108-to.json\"],[\"reference-observed-108\",\"reference/dtype-byte-batch/output/observed-108-to.json\"],[\"reference-before-109\",\"reference/dtype-byte-batch/output/before-109-to.json\"],[\"reference-observed-109\",\"reference/dtype-byte-batch/output/observed-109-to.json\"],[\"reference-before-110\",\"reference/dtype-byte-batch/output/before-110-to.json\"],[\"reference-observed-110\",\"reference/dtype-byte-batch/output/observed-110-to.json\"],[\"reference-before-111\",\"reference/dtype-byte-batch/output/before-111-to.json\"],[\"reference-observed-111\",\"reference/dtype-byte-batch/output/observed-111-to.json\"],[\"reference-before-112\",\"reference/dtype-byte-batch/output/before-112-to.json\"],[\"reference-observed-112\",\"reference/dtype-byte-batch/output/observed-112-to.json\"],[\"reference-before-113\",\"reference/dtype-byte-batch/output/before-113-to.json\"],[\"reference-observed-113\",\"reference/dtype-byte-batch/output/observed-113-to.json\"],[\"reference-before-114\",\"reference/dtype-byte-batch/output/before-114-to.json\"],[\"reference-observed-114\",\"reference/dtype-byte-batch/output/observed-114-to.json\"],[\"reference-before-115\",\"reference/dtype-byte-batch/output/before-115-to.json\"],[\"reference-observed-115\",\"reference/dtype-byte-batch/output/observed-115-to.json\"],[\"reference-before-116\",\"reference/dtype-byte-batch/output/before-116-to.json\"],[\"reference-observed-116\",\"reference/dtype-byte-batch/output/observed-116-to.json\"],[\"reference-before-117\",\"reference/dtype-byte-batch/output/before-117-to.json\"],[\"reference-observed-117\",\"reference/dtype-byte-batch/output/observed-117-to.json\"],[\"reference-before-118\",\"reference/dtype-byte-batch/output/before-118-to.json\"],[\"reference-observed-118\",\"reference/dtype-byte-batch/output/observed-118-to.json\"],[\"reference-before-119\",\"reference/dtype-byte-batch/output/before-119-to.json\"],[\"reference-observed-119\",\"reference/dtype-byte-batch/output/observed-119-to.json\"],[\"reference-before-120\",\"reference/dtype-byte-batch/output/before-120-to.json\"],[\"reference-observed-120\",\"reference/dtype-byte-batch/output/observed-120-to.json\"],[\"reference-before-121\",\"reference/dtype-byte-batch/output/before-121-to.json\"],[\"reference-observed-121\",\"reference/dtype-byte-batch/output/observed-121-to.json\"],[\"reference-before-122\",\"reference/dtype-byte-batch/output/before-122-to.json\"],[\"reference-observed-122\",\"reference/dtype-byte-batch/output/observed-122-to.json\"],[\"reference-before-123\",\"reference/dtype-byte-batch/output/before-123-to.json\"],[\"reference-observed-123\",\"reference/dtype-byte-batch/output/observed-123-to.json\"],[\"reference-before-124\",\"reference/dtype-byte-batch/output/before-124-to.json\"],[\"reference-observed-124\",\"reference/dtype-byte-batch/output/observed-124-to.json\"],[\"reference-before-125\",\"reference/dtype-byte-batch/output/before-125-to.json\"],[\"reference-observed-125\",\"reference/dtype-byte-batch/output/observed-125-to.json\"],[\"reference-before-126\",\"reference/dtype-byte-batch/output/before-126-to.json\"],[\"reference-observed-126\",\"reference/dtype-byte-batch/output/observed-126-to.json\"],[\"reference-before-127\",\"reference/dtype-byte-batch/output/before-127-to.json\"],[\"reference-observed-127\",\"reference/dtype-byte-batch/output/observed-127-to.json\"],[\"reference-before-128\",\"reference/dtype-byte-batch/output/before-128-to.json\"],[\"reference-observed-128\",\"reference/dtype-byte-batch/output/observed-128-to.json\"],[\"reference-before-129\",\"reference/dtype-byte-batch/output/before-129-to.json\"],[\"reference-observed-129\",\"reference/dtype-byte-batch/output/observed-129-to.json\"],[\"reference-before-130\",\"reference/dtype-byte-batch/output/before-130-to.json\"],[\"reference-observed-130\",\"reference/dtype-byte-batch/output/observed-130-to.json\"],[\"reference-before-131\",\"reference/dtype-byte-batch/output/before-131-to.json\"],[\"reference-observed-131\",\"reference/dtype-byte-batch/output/observed-131-to.json\"],[\"reference-before-132\",\"reference/dtype-byte-batch/output/before-132-to.json\"],[\"reference-observed-132\",\"reference/dtype-byte-batch/output/observed-132-to.json\"],[\"reference-before-133\",\"reference/dtype-byte-batch/output/before-133-to.json\"],[\"reference-observed-133\",\"reference/dtype-byte-batch/output/observed-133-to.json\"],[\"reference-before-134\",\"reference/dtype-byte-batch/output/before-134-to.json\"],[\"reference-observed-134\",\"reference/dtype-byte-batch/output/observed-134-to.json\"],[\"reference-before-135\",\"reference/dtype-byte-batch/output/before-135-to.json\"],[\"reference-observed-135\",\"reference/dtype-byte-batch/output/observed-135-to.json\"],[\"reference-before-136\",\"reference/dtype-byte-batch/output/before-136-to.json\"],[\"reference-observed-136\",\"reference/dtype-byte-batch/output/observed-136-to.json\"],[\"reference-before-137\",\"reference/dtype-byte-batch/output/before-137-to.json\"],[\"reference-observed-137\",\"reference/dtype-byte-batch/output/observed-137-to.json\"],[\"reference-before-138\",\"reference/dtype-byte-batch/output/before-138-to.json\"],[\"reference-observed-138\",\"reference/dtype-byte-batch/output/observed-138-to.json\"],[\"reference-before-139\",\"reference/dtype-byte-batch/output/before-139-to.json\"],[\"reference-observed-139\",\"reference/dtype-byte-batch/output/observed-139-to.json\"],[\"reference-before-140\",\"reference/dtype-byte-batch/output/before-140-to.json\"],[\"reference-observed-140\",\"reference/dtype-byte-batch/output/observed-140-to.json\"],[\"reference-before-141\",\"reference/dtype-byte-batch/output/before-141-to.json\"],[\"reference-observed-141\",\"reference/dtype-byte-batch/output/observed-141-to.json\"],[\"reference-before-142\",\"reference/dtype-byte-batch/output/before-142-to.json\"],[\"reference-observed-142\",\"reference/dtype-byte-batch/output/observed-142-to.json\"],[\"reference-before-143\",\"reference/dtype-byte-batch/output/before-143-to.json\"],[\"reference-observed-143\",\"reference/dtype-byte-batch/output/observed-143-to.json\"],[\"reference-before-144\",\"reference/dtype-byte-batch/output/before-144-to.json\"],[\"reference-observed-144\",\"reference/dtype-byte-batch/output/observed-144-to.json\"],[\"reference-before-145\",\"reference/dtype-byte-batch/output/before-145-to.json\"],[\"reference-observed-145\",\"reference/dtype-byte-batch/output/observed-145-to.json\"],[\"reference-before-146\",\"reference/dtype-byte-batch/output/before-146-to.json\"],[\"reference-observed-146\",\"reference/dtype-byte-batch/output/observed-146-to.json\"],[\"reference-before-147\",\"reference/dtype-byte-batch/output/before-147-to.json\"],[\"reference-observed-147\",\"reference/dtype-byte-batch/output/observed-147-to.json\"],[\"reference-before-148\",\"reference/dtype-byte-batch/output/before-148-to.json\"],[\"reference-observed-148\",\"reference/dtype-byte-batch/output/observed-148-to.json\"],[\"reference-before-149\",\"reference/dtype-byte-batch/output/before-149-to.json\"],[\"reference-observed-149\",\"reference/dtype-byte-batch/output/observed-149-to.json\"],[\"reference-before-150\",\"reference/dtype-byte-batch/output/before-150-to.json\"],[\"reference-observed-150\",\"reference/dtype-byte-batch/output/observed-150-to.json\"],[\"reference-before-151\",\"reference/dtype-byte-batch/output/before-151-to.json\"],[\"reference-observed-151\",\"reference/dtype-byte-batch/output/observed-151-to.json\"],[\"reference-before-152\",\"reference/dtype-byte-batch/output/before-152-to.json\"],[\"reference-observed-152\",\"reference/dtype-byte-batch/output/observed-152-to.json\"],[\"reference-before-153\",\"reference/dtype-byte-batch/output/before-153-to.json\"],[\"reference-observed-153\",\"reference/dtype-byte-batch/output/observed-153-to.json\"],[\"reference-before-154\",\"reference/dtype-byte-batch/output/before-154-to.json\"],[\"reference-observed-154\",\"reference/dtype-byte-batch/output/observed-154-to.json\"],[\"reference-before-155\",\"reference/dtype-byte-batch/output/before-155-to.json\"],[\"reference-observed-155\",\"reference/dtype-byte-batch/output/observed-155-to.json\"],[\"reference-before-156\",\"reference/dtype-byte-batch/output/before-156-to.json\"],[\"reference-observed-156\",\"reference/dtype-byte-batch/output/observed-156-to.json\"],[\"reference-before-157\",\"reference/dtype-byte-batch/output/before-157-to.json\"],[\"reference-observed-157\",\"reference/dtype-byte-batch/output/observed-157-to.json\"],[\"reference-before-158\",\"reference/dtype-byte-batch/output/before-158-to.json\"],[\"reference-observed-158\",\"reference/dtype-byte-batch/output/observed-158-to.json\"],[\"reference-before-159\",\"reference/dtype-byte-batch/output/before-159-to.json\"],[\"reference-observed-159\",\"reference/dtype-byte-batch/output/observed-159-to.json\"],[\"reference-before-160\",\"reference/dtype-byte-batch/output/before-160-to.json\"],[\"reference-observed-160\",\"reference/dtype-byte-batch/output/observed-160-to.json\"],[\"reference-before-161\",\"reference/dtype-byte-batch/output/before-161-to.json\"],[\"reference-observed-161\",\"reference/dtype-byte-batch/output/observed-161-to.json\"],[\"reference-before-162\",\"reference/dtype-byte-batch/output/before-162-to.json\"],[\"reference-observed-162\",\"reference/dtype-byte-batch/output/observed-162-to.json\"],[\"reference-before-163\",\"reference/dtype-byte-batch/output/before-163-to.json\"],[\"reference-observed-163\",\"reference/dtype-byte-batch/output/observed-163-to.json\"],[\"reference-before-164\",\"reference/dtype-byte-batch/output/before-164-to.json\"],[\"reference-observed-164\",\"reference/dtype-byte-batch/output/observed-164-to.json\"],[\"reference-before-165\",\"reference/dtype-byte-batch/output/before-165-to.json\"],[\"reference-observed-165\",\"reference/dtype-byte-batch/output/observed-165-to.json\"],[\"reference-before-166\",\"reference/dtype-byte-batch/output/before-166-to.json\"],[\"reference-observed-166\",\"reference/dtype-byte-batch/output/observed-166-to.json\"],[\"reference-before-167\",\"reference/dtype-byte-batch/output/before-167-to.json\"],[\"reference-observed-167\",\"reference/dtype-byte-batch/output/observed-167-to.json\"]]")
DTYPE_EXECUTION = dict(job="dtype-to-native", runner="ubuntu-24.04", machine="x86_64",
    current_checkout=".dtype-to-native-current", retained_checkout=".dtype-to-native-retained",
    scope_basename="heptatorch-dtype-to-native")


METADATA_OWNER_EXTENSION = json.loads("{\"schema\":\"heptatorch.dtype-metadata-owner.execution-extension.v1\",\"original_workflow\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/workflow-v1/workflow-input.json\",\"blob_sha\":\"e043d3f98ec4803eb35ed89228fc6821be149955\",\"bytes\":182537,\"sha256\":\"cb421f78453605339ef32b5d0106384eec8b8a6be9e86650f88ecf460bdd3c6f\"},\"original_runner\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/workflow-v1/run_native.py\",\"blob_sha\":\"82e9d07f139475f1d56e47909922ade3f1512349\",\"bytes\":90815,\"sha256\":\"f0f4008ab7ce54e8dd0117f1c91e0810b9de3ba453153c2fd2ae858850061547\"},\"entry_ready\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/READY-core-native.json\",\"blob_sha\":\"e9be57966beb27f289efc6f553c312aae9460ba3\",\"bytes\":94260,\"sha256\":\"9e33db7b0e8cf2062e931889fb99935bf5693feaf2b8e1ef9e2e49fdffff2287\"},\"entry_derivation\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/entry-derivation.json\",\"blob_sha\":\"d263f68942e7deed842b1beb93a0e550d8e5ab06\",\"bytes\":536913,\"sha256\":\"80c0f6329817d3a3b7493073c62c94015de7d5fe9470e143c155e2448ac791a8\"},\"owner_derivation\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/complete-derivation.json\",\"blob_sha\":\"e04d05c8517105d54a030d4cda9cc73b915b9fd6\",\"bytes\":798704,\"sha256\":\"b3bab05705fb509430d8ad9c33a97b64612d195008c0febf0b85000b0acd99e9\"},\"core_program\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/apply_repair.py\",\"blob_sha\":\"76045fb963d3a133a2174e4708dc5fe2e53624f8\",\"bytes\":39144,\"sha256\":\"eb48cb372fdd15328de6d7eb66c46a49feb90e13d7e6b9f6981ac43bd47627f7\"},\"core_input\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/input.json\",\"blob_sha\":\"459524f14b1990f97de1dcc1428c41c322a345f5\",\"bytes\":50250,\"sha256\":\"62ee605117d35361338b75d1820f5f593c7dd7a36af0114e2338c0bccaccc53d\"},\"owner_source\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/after/owners.hepta\",\"blob_sha\":\"4d470df15d2276783455ff8dea48e2d51d3073fd\",\"bytes\":49807,\"sha256\":\"292ffed9d814c28608c994e2be456cc9b883014fc21b18f2055f23c35dfd6c81\"},\"canonical_runtime\":{\"blob_sha\":\"91b7f6b1e1ea7b0954983ea5cb8d7efcd5fddc7a\",\"bytes\":14593404,\"sha256\":\"c93649b184f5df750aabaedd8f1c8f0d5430fa1ae63ad9d965f701ab5e8c3c73\"},\"direct_program\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/direct/native_clone.py\",\"blob_sha\":\"20cc53e35a409385c7a35c523a454b323e72f13a\",\"bytes\":50416,\"sha256\":\"de9cdf64bf2cf4be278aa8e157216acbbe88b62eba638033150e6106f27b34d7\"},\"direct_input\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/direct/native-input.json\",\"blob_sha\":\"a70e95093303c6e3e9808663fbdae699ecffa35c\",\"bytes\":4380,\"sha256\":\"be086fdec2fc53d6c749ddcdf6dec200703d66ef6337c18cc5deb9adb9e3b96f\"},\"native_program\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-v1/native_public_to.py\",\"blob_sha\":\"7ce72c71480fc5a152bc8162e1e2d64abc6c4414\",\"bytes\":71938,\"sha256\":\"f8ead325840adefd29b50aa6ec8cfa9503f034e15fd71723724b250018aa4d83\"},\"native_input\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-v1/native-input.json\",\"blob_sha\":\"fbb9883267b12186624a51510cf8b15b862504ab\",\"bytes\":13517,\"sha256\":\"17ef10ff70f9aa336de9b4450d58d3c7fb7880b13e55b0e8c1f77b7ef14e1ceb\"},\"cold_program\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-workflow-v1/cold_images.py\",\"blob_sha\":\"39de4d9a85cbc4f9c6efe6b0b760605953232aa8\",\"bytes\":28908,\"sha256\":\"62c161351005d02245378f8a5497229b937832c2dc0a0cc06f173d46203dd042\"},\"syntax_preflight\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-workflow-v1/verify_python.py\",\"blob_sha\":\"2815471f36e72ad2016d575b308c4c752737d998\",\"bytes\":14061,\"sha256\":\"9e4b2793f97c56057e413ca6122b1d1b5ad320ea846ffac303ca4452aac691e7\"},\"original_reference_program\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/reference_to.py\",\"blob_sha\":\"a25fe665588b501a3798f1d371acf701a86fcd97\",\"bytes\":55699,\"sha256\":\"ee748414e69e3211c0820b6a8b849b9b6b2a72c2d10ef827dbc337592107ebd0\"},\"original_reference_input\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/dtype-reference-input.json\",\"blob_sha\":\"5aea1ee755f31dbe1d6f463cb929c7a0bef5cf5c\",\"bytes\":7770,\"sha256\":\"f79de658d632a2fb85ed075648d94df6acaa6beb3f23ce0a267bbf757a6b3aa1\"},\"original_public_source\":{\"program\":{\"path\":\"continuation/dtype_to_public_v1/apply_client.py\",\"blob_sha\":\"5994536900966940949919f9e7c28a839263f01d\",\"bytes\":12859,\"sha256\":\"ec36a92a98da53432ae58aad322cdd4cb5daecafeeaa3ada9b2140fbc8dbe73f\"},\"input\":{\"path\":\"continuation/dtype_to_public_v1/input.json\",\"blob_sha\":\"ecc28f0147587633488a77ee1c8528f6b059850c\",\"bytes\":4079,\"sha256\":\"d958dd78c5e0449b1642f1b7113cb0246b4d5983768bb461d302d9d6d4436057\"},\"ready\":{\"path\":\"continuation/dtype_to_public_v1/READY-source.json\",\"blob_sha\":\"17b05bc0f953b317ae8ebe34cced74dcfe31cbea\",\"bytes\":28646,\"sha256\":\"ede05ad9881acb68a951656985ff4a3034ee4a164cd093cecf66a0f0fe6d8441\"}},\"original_population\":{\"cases\":168,\"identity_calls\":42,\"cross_dtype_calls\":126,\"portable_numeric_domain_calls\":166,\"unqualified_float_to_i64_calls\":2,\"declared_calls\":925,\"actual_frames\":926,\"owner_observations\":1851},\"before_support\":{\"path\":\"continuation/i64_heaviside_v1/native-workflow-v1/owner147/owners.hepta\",\"blob_sha\":\"d25fde68d8d5c01fb1019b4b9042060949205eb0\",\"bytes\":46466,\"sha256\":\"0b28eabfd3b52b4c7f02ef443168cabaadf10fa69c6605ccbc634f17dfad0f02\"},\"candidate_external_source_calls\":22179,\"source_classifier_calls\":1438,\"prior_current_other_objects_equal\":51,\"candidate_current_other_objects_equal\":50,\"all_original_deadlines_and_limits_unchanged\":true,\"all_original_native_function_bodies_unchanged\":true,\"all_original_reference_function_bodies_unchanged\":true,\"historical_original400_and_owner147153_11_retained\":true,\"source_only_false_qualification_not_transferred\":true}")
METADATA_OWNER_ROLES = json.loads("[[\"private-process-identity-diagnostic\",\"reference/dtype-byte-batch/output/process-identity-diagnostic.json\"],[\"private-complete-reference-inputs\",\"reference/dtype-byte-batch/output/private-reference-custody/reference-inputs.json\"],[\"python-compile-report\",\"python-compile-report.json\"],[\"python-compile-stdout\",\"python-compile.stdout\"],[\"python-compile-stderr\",\"python-compile.stderr\"],[\"python-compile-exit\",\"python-compile.exit\"],[\"workflow-summary\",\"workflow-summary.json\"],[\"reference-dependency-SOURCE\",\"reference-dependency-source.json\"],[\"original-stage-status\",\"retained-stage-status.json\"],[\"workflow-stderr\",\"workflow.stderr\"],[\"workflow-exit\",\"workflow.exit\"],[\"current-job\",\"current-job.json\"],[\"workflow-report\",\"workflow-report.json\"],[\"workflow-stdout\",\"workflow.stdout\"],[\"complete-stopped-readback\",\"complete-stopped-readback.json\"],[\"emitter-source-controls\",\"emitter-source-controls/report.json\"],[\"recovery-json\",\"recovery-process/runner.json\"],[\"recovery-stdout\",\"recovery-process/runner.stdout\"],[\"recovery-stderr\",\"recovery-process/runner.stderr\"],[\"core-source-json\",\"apply-process/runner.json\"],[\"core-source-stdout\",\"apply-process/runner.stdout\"],[\"core-source-stderr\",\"apply-process/runner.stderr\"],[\"reference-source-json\",\"reference-source-process/runner.json\"],[\"reference-source-stdout\",\"reference-source-process/runner.stdout\"],[\"reference-source-stderr\",\"reference-source-process/runner.stderr\"],[\"three-cold-json\",\"cold-process/runner.json\"],[\"three-cold-stdout\",\"cold-process/runner.stdout\"],[\"three-cold-stderr\",\"cold-process/runner.stderr\"],[\"reference-preparation-json\",\"reference-preparation-process/runner.json\"],[\"reference-preparation-stdout\",\"reference-preparation-process/runner.stdout\"],[\"reference-preparation-stderr\",\"reference-preparation-process/runner.stderr\"],[\"reference-parent-json\",\"reference-process/runner.json\"],[\"reference-parent-stdout\",\"reference-process/runner.stdout\"],[\"reference-parent-stderr\",\"reference-process/runner.stderr\"],[\"core-source-report\",\"repair/REPORT.json\"],[\"complete-source-readback\",\"complete-source-readback.json\"],[\"complete-three-cold-report\",\"native/REPORT.json\"],[\"complete-cold-readback\",\"complete-cold-readback.json\"],[\"reference-report\",\"reference/reference-report.json\"],[\"reference-family\",\"reference/dtype-reference.json\"],[\"complete-reference-readback\",\"complete-reference-readback.json\"],[\"recovered-source-report\",\"recovered/report.json\"],[\"recovered-source-summary\",\"recovered/summary.json\"],[\"recovered-source-invocation\",\"recovered/invocation.json\"],[\"original-restore-report\",\"recovered/original-restore/REPORT.json\"],[\"fixed-Torch-install\",\"reference-preparation/evidence/pytorch-install.json\"],[\"original-reference-role-copies\",\"reference-preparation/evidence/original-role-copies.json\"],[\"private-reference-preparation\",\"reference-preparation/evidence/private-preparation.json\"],[\"independent-private-preparation\",\"reference-preparation/independent-preparation/report.json\"],[\"reference-preparation-source-controls\",\"reference-preparation/source-controls.json\"],[\"prior-raw-build\",\"native/prior-raw/native/build.json\"],[\"prior-raw-builder-json\",\"native/prior-raw/supervisor/runner.json\"],[\"prior-raw-builder-stdout\",\"native/prior-raw/supervisor/runner.stdout\"],[\"prior-raw-builder-stderr\",\"native/prior-raw/supervisor/runner.stderr\"],[\"candidate-a-build\",\"native/candidate-a/native/build.json\"],[\"candidate-a-builder-json\",\"native/candidate-a/supervisor/runner.json\"],[\"candidate-a-builder-stdout\",\"native/candidate-a/supervisor/runner.stdout\"],[\"candidate-a-builder-stderr\",\"native/candidate-a/supervisor/runner.stderr\"],[\"candidate-b-build\",\"native/candidate-b/native/build.json\"],[\"candidate-b-builder-json\",\"native/candidate-b/supervisor/runner.json\"],[\"candidate-b-builder-stdout\",\"native/candidate-b/supervisor/runner.stdout\"],[\"candidate-b-builder-stderr\",\"native/candidate-b/supervisor/runner.stderr\"],[\"restore-process-json\",\"recovered/restore-process/runner.json\"],[\"restore-process-stdout\",\"recovered/restore-process/runner.stdout\"],[\"restore-process-stderr\",\"recovered/restore-process/runner.stderr\"],[\"reference-private-process-json\",\"reference/dtype-byte-batch/process/runner.json\"],[\"reference-private-process-stdout\",\"reference/dtype-byte-batch/process/runner.stdout\"],[\"reference-private-process-stderr\",\"reference/dtype-byte-batch/process/runner.stderr\"],[\"reference-child-report\",\"reference/dtype-byte-batch/output/report.json\"],[\"reference-child-observation\",\"reference/dtype-byte-batch/observation.json\"],[\"reference-private-custody\",\"reference/dtype-byte-batch/output/private-reference-custody/binding.json\"],[\"public-client-source-json\",\"public-client-source-process/runner.json\"],[\"public-client-source-stdout\",\"public-client-source-process/runner.stdout\"],[\"public-client-source-stderr\",\"public-client-source-process/runner.stderr\"],[\"public-native-source-json\",\"public-native-source-process/runner.json\"],[\"public-native-source-stdout\",\"public-native-source-process/runner.stdout\"],[\"public-native-source-stderr\",\"public-native-source-process/runner.stderr\"],[\"public-client-report\",\"public-client/REPORT.json\"],[\"complete-public-source\",\"complete-public-source.json\"],[\"public-candidate-a-process-json\",\"public-worker-processes/candidate-a/runner.json\"],[\"public-candidate-a-process-stdout\",\"public-worker-processes/candidate-a/runner.stdout\"],[\"public-candidate-a-process-stderr\",\"public-worker-processes/candidate-a/runner.stderr\"],[\"public-candidate-a-invocation\",\"public-invocations/candidate-a.json\"],[\"public-candidate-a-native-report\",\"public-workers/candidate-a/REPORT.json\"],[\"public-candidate-a-observations\",\"public-workers/candidate-a/observations.json\"],[\"public-candidate-a-complete-readback\",\"complete-public-native-candidate-a.json\"],[\"public-candidate-b-process-json\",\"public-worker-processes/candidate-b/runner.json\"],[\"public-candidate-b-process-stdout\",\"public-worker-processes/candidate-b/runner.stdout\"],[\"public-candidate-b-process-stderr\",\"public-worker-processes/candidate-b/runner.stderr\"],[\"public-candidate-b-invocation\",\"public-invocations/candidate-b.json\"],[\"public-candidate-b-native-report\",\"public-workers/candidate-b/REPORT.json\"],[\"public-candidate-b-observations\",\"public-workers/candidate-b/observations.json\"],[\"public-candidate-b-complete-readback\",\"complete-public-native-candidate-b.json\"],[\"public-mutual-comparison\",\"complete-public-candidate-comparison.json\"],[\"priority-emitter-SOURCE\",\"priority-emitter-controls/report.json\"],[\"explicit-private-cache-SOURCE\",\"private-cache-source/report.json\"],[\"complete-explicit-private-cache-SOURCE\",\"complete-private-cache-source.json\"],[\"complete-bool-private-cache-successor\",\"complete-private-cache-successor.json\"],[\"private-cache-declaration\",\"reference/dtype-byte-batch/output/private-reference-custody/cache-declaration.json\"],[\"reference-before-000\",\"reference/dtype-byte-batch/output/before-000-to.json\"],[\"reference-observed-000\",\"reference/dtype-byte-batch/output/observed-000-to.json\"],[\"reference-before-001\",\"reference/dtype-byte-batch/output/before-001-to.json\"],[\"reference-observed-001\",\"reference/dtype-byte-batch/output/observed-001-to.json\"],[\"reference-before-002\",\"reference/dtype-byte-batch/output/before-002-to.json\"],[\"reference-observed-002\",\"reference/dtype-byte-batch/output/observed-002-to.json\"],[\"reference-before-003\",\"reference/dtype-byte-batch/output/before-003-to.json\"],[\"reference-observed-003\",\"reference/dtype-byte-batch/output/observed-003-to.json\"],[\"reference-before-004\",\"reference/dtype-byte-batch/output/before-004-to.json\"],[\"reference-observed-004\",\"reference/dtype-byte-batch/output/observed-004-to.json\"],[\"reference-before-005\",\"reference/dtype-byte-batch/output/before-005-to.json\"],[\"reference-observed-005\",\"reference/dtype-byte-batch/output/observed-005-to.json\"],[\"reference-before-006\",\"reference/dtype-byte-batch/output/before-006-to.json\"],[\"reference-observed-006\",\"reference/dtype-byte-batch/output/observed-006-to.json\"],[\"reference-before-007\",\"reference/dtype-byte-batch/output/before-007-to.json\"],[\"reference-observed-007\",\"reference/dtype-byte-batch/output/observed-007-to.json\"],[\"reference-before-008\",\"reference/dtype-byte-batch/output/before-008-to.json\"],[\"reference-observed-008\",\"reference/dtype-byte-batch/output/observed-008-to.json\"],[\"reference-before-009\",\"reference/dtype-byte-batch/output/before-009-to.json\"],[\"reference-observed-009\",\"reference/dtype-byte-batch/output/observed-009-to.json\"],[\"reference-before-010\",\"reference/dtype-byte-batch/output/before-010-to.json\"],[\"reference-observed-010\",\"reference/dtype-byte-batch/output/observed-010-to.json\"],[\"reference-before-011\",\"reference/dtype-byte-batch/output/before-011-to.json\"],[\"reference-observed-011\",\"reference/dtype-byte-batch/output/observed-011-to.json\"],[\"reference-before-012\",\"reference/dtype-byte-batch/output/before-012-to.json\"],[\"reference-observed-012\",\"reference/dtype-byte-batch/output/observed-012-to.json\"],[\"reference-before-013\",\"reference/dtype-byte-batch/output/before-013-to.json\"],[\"reference-observed-013\",\"reference/dtype-byte-batch/output/observed-013-to.json\"],[\"reference-before-014\",\"reference/dtype-byte-batch/output/before-014-to.json\"],[\"reference-observed-014\",\"reference/dtype-byte-batch/output/observed-014-to.json\"],[\"reference-before-015\",\"reference/dtype-byte-batch/output/before-015-to.json\"],[\"reference-observed-015\",\"reference/dtype-byte-batch/output/observed-015-to.json\"],[\"reference-before-016\",\"reference/dtype-byte-batch/output/before-016-to.json\"],[\"reference-observed-016\",\"reference/dtype-byte-batch/output/observed-016-to.json\"],[\"reference-before-017\",\"reference/dtype-byte-batch/output/before-017-to.json\"],[\"reference-observed-017\",\"reference/dtype-byte-batch/output/observed-017-to.json\"],[\"reference-before-018\",\"reference/dtype-byte-batch/output/before-018-to.json\"],[\"reference-observed-018\",\"reference/dtype-byte-batch/output/observed-018-to.json\"],[\"reference-before-019\",\"reference/dtype-byte-batch/output/before-019-to.json\"],[\"reference-observed-019\",\"reference/dtype-byte-batch/output/observed-019-to.json\"],[\"reference-before-020\",\"reference/dtype-byte-batch/output/before-020-to.json\"],[\"reference-observed-020\",\"reference/dtype-byte-batch/output/observed-020-to.json\"],[\"reference-before-021\",\"reference/dtype-byte-batch/output/before-021-to.json\"],[\"reference-observed-021\",\"reference/dtype-byte-batch/output/observed-021-to.json\"],[\"reference-before-022\",\"reference/dtype-byte-batch/output/before-022-to.json\"],[\"reference-observed-022\",\"reference/dtype-byte-batch/output/observed-022-to.json\"],[\"reference-before-023\",\"reference/dtype-byte-batch/output/before-023-to.json\"],[\"reference-observed-023\",\"reference/dtype-byte-batch/output/observed-023-to.json\"],[\"reference-before-024\",\"reference/dtype-byte-batch/output/before-024-to.json\"],[\"reference-observed-024\",\"reference/dtype-byte-batch/output/observed-024-to.json\"],[\"reference-before-025\",\"reference/dtype-byte-batch/output/before-025-to.json\"],[\"reference-observed-025\",\"reference/dtype-byte-batch/output/observed-025-to.json\"],[\"reference-before-026\",\"reference/dtype-byte-batch/output/before-026-to.json\"],[\"reference-observed-026\",\"reference/dtype-byte-batch/output/observed-026-to.json\"],[\"reference-before-027\",\"reference/dtype-byte-batch/output/before-027-to.json\"],[\"reference-observed-027\",\"reference/dtype-byte-batch/output/observed-027-to.json\"],[\"reference-before-028\",\"reference/dtype-byte-batch/output/before-028-to.json\"],[\"reference-observed-028\",\"reference/dtype-byte-batch/output/observed-028-to.json\"],[\"reference-before-029\",\"reference/dtype-byte-batch/output/before-029-to.json\"],[\"reference-observed-029\",\"reference/dtype-byte-batch/output/observed-029-to.json\"],[\"reference-before-030\",\"reference/dtype-byte-batch/output/before-030-to.json\"],[\"reference-observed-030\",\"reference/dtype-byte-batch/output/observed-030-to.json\"],[\"reference-before-031\",\"reference/dtype-byte-batch/output/before-031-to.json\"],[\"reference-observed-031\",\"reference/dtype-byte-batch/output/observed-031-to.json\"],[\"reference-before-032\",\"reference/dtype-byte-batch/output/before-032-to.json\"],[\"reference-observed-032\",\"reference/dtype-byte-batch/output/observed-032-to.json\"],[\"reference-before-033\",\"reference/dtype-byte-batch/output/before-033-to.json\"],[\"reference-observed-033\",\"reference/dtype-byte-batch/output/observed-033-to.json\"],[\"reference-before-034\",\"reference/dtype-byte-batch/output/before-034-to.json\"],[\"reference-observed-034\",\"reference/dtype-byte-batch/output/observed-034-to.json\"],[\"reference-before-035\",\"reference/dtype-byte-batch/output/before-035-to.json\"],[\"reference-observed-035\",\"reference/dtype-byte-batch/output/observed-035-to.json\"],[\"reference-before-036\",\"reference/dtype-byte-batch/output/before-036-to.json\"],[\"reference-observed-036\",\"reference/dtype-byte-batch/output/observed-036-to.json\"],[\"reference-before-037\",\"reference/dtype-byte-batch/output/before-037-to.json\"],[\"reference-observed-037\",\"reference/dtype-byte-batch/output/observed-037-to.json\"],[\"reference-before-038\",\"reference/dtype-byte-batch/output/before-038-to.json\"],[\"reference-observed-038\",\"reference/dtype-byte-batch/output/observed-038-to.json\"],[\"reference-before-039\",\"reference/dtype-byte-batch/output/before-039-to.json\"],[\"reference-observed-039\",\"reference/dtype-byte-batch/output/observed-039-to.json\"],[\"reference-before-040\",\"reference/dtype-byte-batch/output/before-040-to.json\"],[\"reference-observed-040\",\"reference/dtype-byte-batch/output/observed-040-to.json\"],[\"reference-before-041\",\"reference/dtype-byte-batch/output/before-041-to.json\"],[\"reference-observed-041\",\"reference/dtype-byte-batch/output/observed-041-to.json\"],[\"reference-before-042\",\"reference/dtype-byte-batch/output/before-042-to.json\"],[\"reference-observed-042\",\"reference/dtype-byte-batch/output/observed-042-to.json\"],[\"reference-before-043\",\"reference/dtype-byte-batch/output/before-043-to.json\"],[\"reference-observed-043\",\"reference/dtype-byte-batch/output/observed-043-to.json\"],[\"reference-before-044\",\"reference/dtype-byte-batch/output/before-044-to.json\"],[\"reference-observed-044\",\"reference/dtype-byte-batch/output/observed-044-to.json\"],[\"reference-before-045\",\"reference/dtype-byte-batch/output/before-045-to.json\"],[\"reference-observed-045\",\"reference/dtype-byte-batch/output/observed-045-to.json\"],[\"reference-before-046\",\"reference/dtype-byte-batch/output/before-046-to.json\"],[\"reference-observed-046\",\"reference/dtype-byte-batch/output/observed-046-to.json\"],[\"reference-before-047\",\"reference/dtype-byte-batch/output/before-047-to.json\"],[\"reference-observed-047\",\"reference/dtype-byte-batch/output/observed-047-to.json\"],[\"reference-before-048\",\"reference/dtype-byte-batch/output/before-048-to.json\"],[\"reference-observed-048\",\"reference/dtype-byte-batch/output/observed-048-to.json\"],[\"reference-before-049\",\"reference/dtype-byte-batch/output/before-049-to.json\"],[\"reference-observed-049\",\"reference/dtype-byte-batch/output/observed-049-to.json\"],[\"reference-before-050\",\"reference/dtype-byte-batch/output/before-050-to.json\"],[\"reference-observed-050\",\"reference/dtype-byte-batch/output/observed-050-to.json\"],[\"reference-before-051\",\"reference/dtype-byte-batch/output/before-051-to.json\"],[\"reference-observed-051\",\"reference/dtype-byte-batch/output/observed-051-to.json\"],[\"reference-before-052\",\"reference/dtype-byte-batch/output/before-052-to.json\"],[\"reference-observed-052\",\"reference/dtype-byte-batch/output/observed-052-to.json\"],[\"reference-before-053\",\"reference/dtype-byte-batch/output/before-053-to.json\"],[\"reference-observed-053\",\"reference/dtype-byte-batch/output/observed-053-to.json\"],[\"reference-before-054\",\"reference/dtype-byte-batch/output/before-054-to.json\"],[\"reference-observed-054\",\"reference/dtype-byte-batch/output/observed-054-to.json\"],[\"reference-before-055\",\"reference/dtype-byte-batch/output/before-055-to.json\"],[\"reference-observed-055\",\"reference/dtype-byte-batch/output/observed-055-to.json\"],[\"reference-before-056\",\"reference/dtype-byte-batch/output/before-056-to.json\"],[\"reference-observed-056\",\"reference/dtype-byte-batch/output/observed-056-to.json\"],[\"reference-before-057\",\"reference/dtype-byte-batch/output/before-057-to.json\"],[\"reference-observed-057\",\"reference/dtype-byte-batch/output/observed-057-to.json\"],[\"reference-before-058\",\"reference/dtype-byte-batch/output/before-058-to.json\"],[\"reference-observed-058\",\"reference/dtype-byte-batch/output/observed-058-to.json\"],[\"reference-before-059\",\"reference/dtype-byte-batch/output/before-059-to.json\"],[\"reference-observed-059\",\"reference/dtype-byte-batch/output/observed-059-to.json\"],[\"reference-before-060\",\"reference/dtype-byte-batch/output/before-060-to.json\"],[\"reference-observed-060\",\"reference/dtype-byte-batch/output/observed-060-to.json\"],[\"reference-before-061\",\"reference/dtype-byte-batch/output/before-061-to.json\"],[\"reference-observed-061\",\"reference/dtype-byte-batch/output/observed-061-to.json\"],[\"reference-before-062\",\"reference/dtype-byte-batch/output/before-062-to.json\"],[\"reference-observed-062\",\"reference/dtype-byte-batch/output/observed-062-to.json\"],[\"reference-before-063\",\"reference/dtype-byte-batch/output/before-063-to.json\"],[\"reference-observed-063\",\"reference/dtype-byte-batch/output/observed-063-to.json\"],[\"reference-before-064\",\"reference/dtype-byte-batch/output/before-064-to.json\"],[\"reference-observed-064\",\"reference/dtype-byte-batch/output/observed-064-to.json\"],[\"reference-before-065\",\"reference/dtype-byte-batch/output/before-065-to.json\"],[\"reference-observed-065\",\"reference/dtype-byte-batch/output/observed-065-to.json\"],[\"reference-before-066\",\"reference/dtype-byte-batch/output/before-066-to.json\"],[\"reference-observed-066\",\"reference/dtype-byte-batch/output/observed-066-to.json\"],[\"reference-before-067\",\"reference/dtype-byte-batch/output/before-067-to.json\"],[\"reference-observed-067\",\"reference/dtype-byte-batch/output/observed-067-to.json\"],[\"reference-before-068\",\"reference/dtype-byte-batch/output/before-068-to.json\"],[\"reference-observed-068\",\"reference/dtype-byte-batch/output/observed-068-to.json\"],[\"reference-before-069\",\"reference/dtype-byte-batch/output/before-069-to.json\"],[\"reference-observed-069\",\"reference/dtype-byte-batch/output/observed-069-to.json\"],[\"reference-before-070\",\"reference/dtype-byte-batch/output/before-070-to.json\"],[\"reference-observed-070\",\"reference/dtype-byte-batch/output/observed-070-to.json\"],[\"reference-before-071\",\"reference/dtype-byte-batch/output/before-071-to.json\"],[\"reference-observed-071\",\"reference/dtype-byte-batch/output/observed-071-to.json\"],[\"reference-before-072\",\"reference/dtype-byte-batch/output/before-072-to.json\"],[\"reference-observed-072\",\"reference/dtype-byte-batch/output/observed-072-to.json\"],[\"reference-before-073\",\"reference/dtype-byte-batch/output/before-073-to.json\"],[\"reference-observed-073\",\"reference/dtype-byte-batch/output/observed-073-to.json\"],[\"reference-before-074\",\"reference/dtype-byte-batch/output/before-074-to.json\"],[\"reference-observed-074\",\"reference/dtype-byte-batch/output/observed-074-to.json\"],[\"reference-before-075\",\"reference/dtype-byte-batch/output/before-075-to.json\"],[\"reference-observed-075\",\"reference/dtype-byte-batch/output/observed-075-to.json\"],[\"reference-before-076\",\"reference/dtype-byte-batch/output/before-076-to.json\"],[\"reference-observed-076\",\"reference/dtype-byte-batch/output/observed-076-to.json\"],[\"reference-before-077\",\"reference/dtype-byte-batch/output/before-077-to.json\"],[\"reference-observed-077\",\"reference/dtype-byte-batch/output/observed-077-to.json\"],[\"reference-before-078\",\"reference/dtype-byte-batch/output/before-078-to.json\"],[\"reference-observed-078\",\"reference/dtype-byte-batch/output/observed-078-to.json\"],[\"reference-before-079\",\"reference/dtype-byte-batch/output/before-079-to.json\"],[\"reference-observed-079\",\"reference/dtype-byte-batch/output/observed-079-to.json\"],[\"reference-before-080\",\"reference/dtype-byte-batch/output/before-080-to.json\"],[\"reference-observed-080\",\"reference/dtype-byte-batch/output/observed-080-to.json\"],[\"reference-before-081\",\"reference/dtype-byte-batch/output/before-081-to.json\"],[\"reference-observed-081\",\"reference/dtype-byte-batch/output/observed-081-to.json\"],[\"reference-before-082\",\"reference/dtype-byte-batch/output/before-082-to.json\"],[\"reference-observed-082\",\"reference/dtype-byte-batch/output/observed-082-to.json\"],[\"reference-before-083\",\"reference/dtype-byte-batch/output/before-083-to.json\"],[\"reference-observed-083\",\"reference/dtype-byte-batch/output/observed-083-to.json\"],[\"reference-before-084\",\"reference/dtype-byte-batch/output/before-084-to.json\"],[\"reference-observed-084\",\"reference/dtype-byte-batch/output/observed-084-to.json\"],[\"reference-before-085\",\"reference/dtype-byte-batch/output/before-085-to.json\"],[\"reference-observed-085\",\"reference/dtype-byte-batch/output/observed-085-to.json\"],[\"reference-before-086\",\"reference/dtype-byte-batch/output/before-086-to.json\"],[\"reference-observed-086\",\"reference/dtype-byte-batch/output/observed-086-to.json\"],[\"reference-before-087\",\"reference/dtype-byte-batch/output/before-087-to.json\"],[\"reference-observed-087\",\"reference/dtype-byte-batch/output/observed-087-to.json\"],[\"reference-before-088\",\"reference/dtype-byte-batch/output/before-088-to.json\"],[\"reference-observed-088\",\"reference/dtype-byte-batch/output/observed-088-to.json\"],[\"reference-before-089\",\"reference/dtype-byte-batch/output/before-089-to.json\"],[\"reference-observed-089\",\"reference/dtype-byte-batch/output/observed-089-to.json\"],[\"reference-before-090\",\"reference/dtype-byte-batch/output/before-090-to.json\"],[\"reference-observed-090\",\"reference/dtype-byte-batch/output/observed-090-to.json\"],[\"reference-before-091\",\"reference/dtype-byte-batch/output/before-091-to.json\"],[\"reference-observed-091\",\"reference/dtype-byte-batch/output/observed-091-to.json\"],[\"reference-before-092\",\"reference/dtype-byte-batch/output/before-092-to.json\"],[\"reference-observed-092\",\"reference/dtype-byte-batch/output/observed-092-to.json\"],[\"reference-before-093\",\"reference/dtype-byte-batch/output/before-093-to.json\"],[\"reference-observed-093\",\"reference/dtype-byte-batch/output/observed-093-to.json\"],[\"reference-before-094\",\"reference/dtype-byte-batch/output/before-094-to.json\"],[\"reference-observed-094\",\"reference/dtype-byte-batch/output/observed-094-to.json\"],[\"reference-before-095\",\"reference/dtype-byte-batch/output/before-095-to.json\"],[\"reference-observed-095\",\"reference/dtype-byte-batch/output/observed-095-to.json\"],[\"reference-before-096\",\"reference/dtype-byte-batch/output/before-096-to.json\"],[\"reference-observed-096\",\"reference/dtype-byte-batch/output/observed-096-to.json\"],[\"reference-before-097\",\"reference/dtype-byte-batch/output/before-097-to.json\"],[\"reference-observed-097\",\"reference/dtype-byte-batch/output/observed-097-to.json\"],[\"reference-before-098\",\"reference/dtype-byte-batch/output/before-098-to.json\"],[\"reference-observed-098\",\"reference/dtype-byte-batch/output/observed-098-to.json\"],[\"reference-before-099\",\"reference/dtype-byte-batch/output/before-099-to.json\"],[\"reference-observed-099\",\"reference/dtype-byte-batch/output/observed-099-to.json\"],[\"reference-before-100\",\"reference/dtype-byte-batch/output/before-100-to.json\"],[\"reference-observed-100\",\"reference/dtype-byte-batch/output/observed-100-to.json\"],[\"reference-before-101\",\"reference/dtype-byte-batch/output/before-101-to.json\"],[\"reference-observed-101\",\"reference/dtype-byte-batch/output/observed-101-to.json\"],[\"reference-before-102\",\"reference/dtype-byte-batch/output/before-102-to.json\"],[\"reference-observed-102\",\"reference/dtype-byte-batch/output/observed-102-to.json\"],[\"reference-before-103\",\"reference/dtype-byte-batch/output/before-103-to.json\"],[\"reference-observed-103\",\"reference/dtype-byte-batch/output/observed-103-to.json\"],[\"reference-before-104\",\"reference/dtype-byte-batch/output/before-104-to.json\"],[\"reference-observed-104\",\"reference/dtype-byte-batch/output/observed-104-to.json\"],[\"reference-before-105\",\"reference/dtype-byte-batch/output/before-105-to.json\"],[\"reference-observed-105\",\"reference/dtype-byte-batch/output/observed-105-to.json\"],[\"reference-before-106\",\"reference/dtype-byte-batch/output/before-106-to.json\"],[\"reference-observed-106\",\"reference/dtype-byte-batch/output/observed-106-to.json\"],[\"reference-before-107\",\"reference/dtype-byte-batch/output/before-107-to.json\"],[\"reference-observed-107\",\"reference/dtype-byte-batch/output/observed-107-to.json\"],[\"reference-before-108\",\"reference/dtype-byte-batch/output/before-108-to.json\"],[\"reference-observed-108\",\"reference/dtype-byte-batch/output/observed-108-to.json\"],[\"reference-before-109\",\"reference/dtype-byte-batch/output/before-109-to.json\"],[\"reference-observed-109\",\"reference/dtype-byte-batch/output/observed-109-to.json\"],[\"reference-before-110\",\"reference/dtype-byte-batch/output/before-110-to.json\"],[\"reference-observed-110\",\"reference/dtype-byte-batch/output/observed-110-to.json\"],[\"reference-before-111\",\"reference/dtype-byte-batch/output/before-111-to.json\"],[\"reference-observed-111\",\"reference/dtype-byte-batch/output/observed-111-to.json\"],[\"reference-before-112\",\"reference/dtype-byte-batch/output/before-112-to.json\"],[\"reference-observed-112\",\"reference/dtype-byte-batch/output/observed-112-to.json\"],[\"reference-before-113\",\"reference/dtype-byte-batch/output/before-113-to.json\"],[\"reference-observed-113\",\"reference/dtype-byte-batch/output/observed-113-to.json\"],[\"reference-before-114\",\"reference/dtype-byte-batch/output/before-114-to.json\"],[\"reference-observed-114\",\"reference/dtype-byte-batch/output/observed-114-to.json\"],[\"reference-before-115\",\"reference/dtype-byte-batch/output/before-115-to.json\"],[\"reference-observed-115\",\"reference/dtype-byte-batch/output/observed-115-to.json\"],[\"reference-before-116\",\"reference/dtype-byte-batch/output/before-116-to.json\"],[\"reference-observed-116\",\"reference/dtype-byte-batch/output/observed-116-to.json\"],[\"reference-before-117\",\"reference/dtype-byte-batch/output/before-117-to.json\"],[\"reference-observed-117\",\"reference/dtype-byte-batch/output/observed-117-to.json\"],[\"reference-before-118\",\"reference/dtype-byte-batch/output/before-118-to.json\"],[\"reference-observed-118\",\"reference/dtype-byte-batch/output/observed-118-to.json\"],[\"reference-before-119\",\"reference/dtype-byte-batch/output/before-119-to.json\"],[\"reference-observed-119\",\"reference/dtype-byte-batch/output/observed-119-to.json\"],[\"reference-before-120\",\"reference/dtype-byte-batch/output/before-120-to.json\"],[\"reference-observed-120\",\"reference/dtype-byte-batch/output/observed-120-to.json\"],[\"reference-before-121\",\"reference/dtype-byte-batch/output/before-121-to.json\"],[\"reference-observed-121\",\"reference/dtype-byte-batch/output/observed-121-to.json\"],[\"reference-before-122\",\"reference/dtype-byte-batch/output/before-122-to.json\"],[\"reference-observed-122\",\"reference/dtype-byte-batch/output/observed-122-to.json\"],[\"reference-before-123\",\"reference/dtype-byte-batch/output/before-123-to.json\"],[\"reference-observed-123\",\"reference/dtype-byte-batch/output/observed-123-to.json\"],[\"reference-before-124\",\"reference/dtype-byte-batch/output/before-124-to.json\"],[\"reference-observed-124\",\"reference/dtype-byte-batch/output/observed-124-to.json\"],[\"reference-before-125\",\"reference/dtype-byte-batch/output/before-125-to.json\"],[\"reference-observed-125\",\"reference/dtype-byte-batch/output/observed-125-to.json\"],[\"reference-before-126\",\"reference/dtype-byte-batch/output/before-126-to.json\"],[\"reference-observed-126\",\"reference/dtype-byte-batch/output/observed-126-to.json\"],[\"reference-before-127\",\"reference/dtype-byte-batch/output/before-127-to.json\"],[\"reference-observed-127\",\"reference/dtype-byte-batch/output/observed-127-to.json\"],[\"reference-before-128\",\"reference/dtype-byte-batch/output/before-128-to.json\"],[\"reference-observed-128\",\"reference/dtype-byte-batch/output/observed-128-to.json\"],[\"reference-before-129\",\"reference/dtype-byte-batch/output/before-129-to.json\"],[\"reference-observed-129\",\"reference/dtype-byte-batch/output/observed-129-to.json\"],[\"reference-before-130\",\"reference/dtype-byte-batch/output/before-130-to.json\"],[\"reference-observed-130\",\"reference/dtype-byte-batch/output/observed-130-to.json\"],[\"reference-before-131\",\"reference/dtype-byte-batch/output/before-131-to.json\"],[\"reference-observed-131\",\"reference/dtype-byte-batch/output/observed-131-to.json\"],[\"reference-before-132\",\"reference/dtype-byte-batch/output/before-132-to.json\"],[\"reference-observed-132\",\"reference/dtype-byte-batch/output/observed-132-to.json\"],[\"reference-before-133\",\"reference/dtype-byte-batch/output/before-133-to.json\"],[\"reference-observed-133\",\"reference/dtype-byte-batch/output/observed-133-to.json\"],[\"reference-before-134\",\"reference/dtype-byte-batch/output/before-134-to.json\"],[\"reference-observed-134\",\"reference/dtype-byte-batch/output/observed-134-to.json\"],[\"reference-before-135\",\"reference/dtype-byte-batch/output/before-135-to.json\"],[\"reference-observed-135\",\"reference/dtype-byte-batch/output/observed-135-to.json\"],[\"reference-before-136\",\"reference/dtype-byte-batch/output/before-136-to.json\"],[\"reference-observed-136\",\"reference/dtype-byte-batch/output/observed-136-to.json\"],[\"reference-before-137\",\"reference/dtype-byte-batch/output/before-137-to.json\"],[\"reference-observed-137\",\"reference/dtype-byte-batch/output/observed-137-to.json\"],[\"reference-before-138\",\"reference/dtype-byte-batch/output/before-138-to.json\"],[\"reference-observed-138\",\"reference/dtype-byte-batch/output/observed-138-to.json\"],[\"reference-before-139\",\"reference/dtype-byte-batch/output/before-139-to.json\"],[\"reference-observed-139\",\"reference/dtype-byte-batch/output/observed-139-to.json\"],[\"reference-before-140\",\"reference/dtype-byte-batch/output/before-140-to.json\"],[\"reference-observed-140\",\"reference/dtype-byte-batch/output/observed-140-to.json\"],[\"reference-before-141\",\"reference/dtype-byte-batch/output/before-141-to.json\"],[\"reference-observed-141\",\"reference/dtype-byte-batch/output/observed-141-to.json\"],[\"reference-before-142\",\"reference/dtype-byte-batch/output/before-142-to.json\"],[\"reference-observed-142\",\"reference/dtype-byte-batch/output/observed-142-to.json\"],[\"reference-before-143\",\"reference/dtype-byte-batch/output/before-143-to.json\"],[\"reference-observed-143\",\"reference/dtype-byte-batch/output/observed-143-to.json\"],[\"reference-before-144\",\"reference/dtype-byte-batch/output/before-144-to.json\"],[\"reference-observed-144\",\"reference/dtype-byte-batch/output/observed-144-to.json\"],[\"reference-before-145\",\"reference/dtype-byte-batch/output/before-145-to.json\"],[\"reference-observed-145\",\"reference/dtype-byte-batch/output/observed-145-to.json\"],[\"reference-before-146\",\"reference/dtype-byte-batch/output/before-146-to.json\"],[\"reference-observed-146\",\"reference/dtype-byte-batch/output/observed-146-to.json\"],[\"reference-before-147\",\"reference/dtype-byte-batch/output/before-147-to.json\"],[\"reference-observed-147\",\"reference/dtype-byte-batch/output/observed-147-to.json\"],[\"reference-before-148\",\"reference/dtype-byte-batch/output/before-148-to.json\"],[\"reference-observed-148\",\"reference/dtype-byte-batch/output/observed-148-to.json\"],[\"reference-before-149\",\"reference/dtype-byte-batch/output/before-149-to.json\"],[\"reference-observed-149\",\"reference/dtype-byte-batch/output/observed-149-to.json\"],[\"reference-before-150\",\"reference/dtype-byte-batch/output/before-150-to.json\"],[\"reference-observed-150\",\"reference/dtype-byte-batch/output/observed-150-to.json\"],[\"reference-before-151\",\"reference/dtype-byte-batch/output/before-151-to.json\"],[\"reference-observed-151\",\"reference/dtype-byte-batch/output/observed-151-to.json\"],[\"reference-before-152\",\"reference/dtype-byte-batch/output/before-152-to.json\"],[\"reference-observed-152\",\"reference/dtype-byte-batch/output/observed-152-to.json\"],[\"reference-before-153\",\"reference/dtype-byte-batch/output/before-153-to.json\"],[\"reference-observed-153\",\"reference/dtype-byte-batch/output/observed-153-to.json\"],[\"reference-before-154\",\"reference/dtype-byte-batch/output/before-154-to.json\"],[\"reference-observed-154\",\"reference/dtype-byte-batch/output/observed-154-to.json\"],[\"reference-before-155\",\"reference/dtype-byte-batch/output/before-155-to.json\"],[\"reference-observed-155\",\"reference/dtype-byte-batch/output/observed-155-to.json\"],[\"reference-before-156\",\"reference/dtype-byte-batch/output/before-156-to.json\"],[\"reference-observed-156\",\"reference/dtype-byte-batch/output/observed-156-to.json\"],[\"reference-before-157\",\"reference/dtype-byte-batch/output/before-157-to.json\"],[\"reference-observed-157\",\"reference/dtype-byte-batch/output/observed-157-to.json\"],[\"reference-before-158\",\"reference/dtype-byte-batch/output/before-158-to.json\"],[\"reference-observed-158\",\"reference/dtype-byte-batch/output/observed-158-to.json\"],[\"reference-before-159\",\"reference/dtype-byte-batch/output/before-159-to.json\"],[\"reference-observed-159\",\"reference/dtype-byte-batch/output/observed-159-to.json\"],[\"reference-before-160\",\"reference/dtype-byte-batch/output/before-160-to.json\"],[\"reference-observed-160\",\"reference/dtype-byte-batch/output/observed-160-to.json\"],[\"reference-before-161\",\"reference/dtype-byte-batch/output/before-161-to.json\"],[\"reference-observed-161\",\"reference/dtype-byte-batch/output/observed-161-to.json\"],[\"reference-before-162\",\"reference/dtype-byte-batch/output/before-162-to.json\"],[\"reference-observed-162\",\"reference/dtype-byte-batch/output/observed-162-to.json\"],[\"reference-before-163\",\"reference/dtype-byte-batch/output/before-163-to.json\"],[\"reference-observed-163\",\"reference/dtype-byte-batch/output/observed-163-to.json\"],[\"reference-before-164\",\"reference/dtype-byte-batch/output/before-164-to.json\"],[\"reference-observed-164\",\"reference/dtype-byte-batch/output/observed-164-to.json\"],[\"reference-before-165\",\"reference/dtype-byte-batch/output/before-165-to.json\"],[\"reference-observed-165\",\"reference/dtype-byte-batch/output/observed-165-to.json\"],[\"reference-before-166\",\"reference/dtype-byte-batch/output/before-166-to.json\"],[\"reference-observed-166\",\"reference/dtype-byte-batch/output/observed-166-to.json\"],[\"reference-before-167\",\"reference/dtype-byte-batch/output/before-167-to.json\"],[\"reference-observed-167\",\"reference/dtype-byte-batch/output/observed-167-to.json\"]]")
METADATA_OWNER_EXECUTION = json.loads("{\"job\":\"dtype-metadata-owner-native\",\"runner\":\"ubuntu-24.04\",\"machine\":\"x86_64\",\"current_checkout\":\".dtype-metadata-owner-native-current\",\"retained_checkout\":\".dtype-metadata-owner-native-retained\",\"scope_basename\":\"heptatorch-dtype-metadata-owner-native\"}")


PRESERVE_LAYOUT_EXTENSION = json.loads("{\"schema\":\"heptatorch.dtype-preserve-layout.execution-extension.v1\",\"original_workflow\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-workflow-v1/workflow-input.json\",\"blob_sha\":\"2ef8834669f5a6879db14d7cbecdb1a2dd1b3178\",\"bytes\":200020,\"sha256\":\"6eb0baf388717807e32e2bc2f1bbb7ed859872541bb9c9e0b9f0b377e3d78b25\"},\"original_runner\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/native-workflow-v1/run_native.py\",\"blob_sha\":\"0ea3f609018169dc6adfb7b980b79ac474008db4\",\"bytes\":137131,\"sha256\":\"26ef6eedde5bd19b7acfedfb467390474233be02208cffed90c854a82cbc6690\"},\"complete_entry_derivation\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/complete-entry-derivation.json\",\"blob_sha\":\"cf8c146ed474219892be206134e84bba9d953537\",\"bytes\":133359,\"sha256\":\"c8f746b445fe8c9ceacb585648f97ae0b92bb6d02e1ac9f18f15ae98e1d957f0\"},\"case_delta\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/case-model-delta.json\",\"blob_sha\":\"335801bd4fc8aa43b70f957ee216b01eb4cff9c3\",\"bytes\":4079,\"sha256\":\"a6cdcc7d81c886a672c899fea14b1065c6ba95b010068d7763430b71acb29873\"},\"layout_controls\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/source_controls.py\",\"blob_sha\":\"c5c5f20d8b392b32837934ed68dc29c197c8ceb6\",\"bytes\":14892,\"sha256\":\"d4e0a5df86a2a0a3cf2c06e5c6a48afbb9f3db3e0f99b9f136d07cc15380629d\"},\"hia_evidence\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/current-hia-layout-evidence.json\",\"blob_sha\":\"fcd1ccde350e11f5050c901ebf80bd36b76b89df\",\"bytes\":36483,\"sha256\":\"66907a1b88579781496661f7c6f15d05c4671b66a8a3f0c012a4539a507c37e1\"},\"reference\":{\"program\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/reference_to.py\",\"blob_sha\":\"1d783d44b8c572e6e0b16aa17b6865fe0f60324d\",\"bytes\":58657,\"sha256\":\"c9cae032891cfdd9539edbaafd7ddb96f6a2fe4ef48916cdc8ae08971ae4249e\"},\"input\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/dtype-reference-input.json\",\"blob_sha\":\"528a8cc6ed6d1351897ddca9d466043fad95ac7b\",\"bytes\":10227,\"sha256\":\"65a608109e4974e82e201d011ebb2051d897ea54d06fe784c2b069107bcfbb89\"},\"selection\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/dtype-selection.json\",\"blob_sha\":\"ac1dcdebcca8ed33131d5a85d852df1b6345f2b4\",\"bytes\":22666,\"sha256\":\"313c1fb48bfd5b84729e1558af75e633c38c959cbf4872be934018354bdd207d\"},\"cases\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/cases.py\",\"blob_sha\":\"09d67c01a92240bb0e10ab4a80c26a7c7dcd6242\",\"bytes\":14291,\"sha256\":\"fc4bc8e73fccda63074ecaae607c3c31086a05c279f4e2df93345606833b4d68\"},\"actual_calls\":168,\"private_children\":1},\"native\":{\"program\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-v1/native_public_to.py\",\"blob_sha\":\"6db97345b20b96da4e3a25495beb04ed589909eb\",\"bytes\":71959,\"sha256\":\"d3e5e126310157b2e6ba44ff39b3fc592e236bbed63c2b793b01b3edfb11902e\"},\"input\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-v1/native-input.json\",\"blob_sha\":\"465c0cc2d669d8bf69b764981439bfda05a79b7b\",\"bytes\":13538,\"sha256\":\"8f704665342b755db764b054c94274d086dd5c42aba35e5553df20b9f50fd14d\"},\"counts\":{\"cases\":168,\"identity_calls\":42,\"cross_dtype_calls\":126,\"portable_numeric_domain_calls\":166,\"unqualified_float_to_i64_calls\":2,\"declared_calls\":925,\"actual_frames\":926,\"owner_observations\":1851}},\"semantic_sources\":{\"kernel_contract\":{\"path\":\"continuation/dtype_to_public_v1/original-hia-contract.json\",\"blob_sha\":\"7f8fc2093d9d7cde5d5816f5f75ee4b24a3c7ebe\",\"bytes\":63856,\"sha256\":\"f4490ef910750f160c2336efca922cba8654c37a1b2224e147b991068991277c\"},\"tensor_conversions\":{\"path\":\"continuation/dtype_cast_boundary_review_v1/upstream/TensorConversions.cpp\",\"blob_sha\":\"7f667086682bc2bda9373259426d4cee9312e59d\",\"bytes\":87920,\"sha256\":\"81b7019d5e7a31ba1f72d8d50a635f1dd637b827f75000fa85dfaf34bb5b9c3f\"},\"copy_kernel\":{\"path\":\"continuation/dtype_cast_boundary_review_v1/upstream/CopyKernel.cpp\",\"blob_sha\":\"8bf42c4cdff33f6dd3ebdaa4ad8f083e946779e5\",\"bytes\":13670,\"sha256\":\"6a947ee45cbf2e72164060ff54ab72b33042edfc2773e8759481c1a4b79b0b4c\"},\"license\":{\"path\":\"continuation/public_tensor_truth_value_v1/primary/PYTORCH-LICENSE\",\"blob_sha\":\"c23172f7aff0254e4f0f163fb2e6e355cbaec5f4\",\"bytes\":3464,\"sha256\":\"bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43\"},\"layout_controls\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/source_controls.py\",\"blob_sha\":\"c5c5f20d8b392b32837934ed68dc29c197c8ceb6\",\"bytes\":14892,\"sha256\":\"d4e0a5df86a2a0a3cf2c06e5c6a48afbb9f3db3e0f99b9f136d07cc15380629d\"},\"layout_case_delta\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/case-model-delta.json\",\"blob_sha\":\"335801bd4fc8aa43b70f957ee216b01eb4cff9c3\",\"bytes\":4079,\"sha256\":\"a6cdcc7d81c886a672c899fea14b1065c6ba95b010068d7763430b71acb29873\"},\"layout_hia_evidence\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/current-hia-layout-evidence.json\",\"blob_sha\":\"fcd1ccde350e11f5050c901ebf80bd36b76b89df\",\"bytes\":36483,\"sha256\":\"66907a1b88579781496661f7c6f15d05c4671b66a8a3f0c012a4539a507c37e1\"},\"layout_original_cases\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/cases.py\",\"blob_sha\":\"4734b5433dec958f758723f313f7c616b43a1829\",\"bytes\":12676,\"sha256\":\"087a995fa464fef2e22f7cb845163756ab7cd8adb67974497692a9ec53d74b53\"},\"layout_original_reference\":{\"path\":\"continuation/dtype_to_public_v1/native-v1/reference_to.py\",\"blob_sha\":\"a25fe665588b501a3798f1d371acf701a86fcd97\",\"bytes\":55699,\"sha256\":\"ee748414e69e3211c0820b6a8b849b9b6b2a72c2d10ef827dbc337592107ebd0\"},\"layout_original_child\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-child-report.json\",\"blob_sha\":\"9c0cf4a5f3c97ecc5e12b74e5f85044b30c93f7a\",\"bytes\":122407,\"sha256\":\"58c78829b6f8e05a28ebf55e7886e94bad64de9fd17f0d7b95f6ad5c53327407\"},\"layout_original_before\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-before-021.json\",\"blob_sha\":\"2cc8f8151c8849704d6ba836a20420bb3606d937\",\"bytes\":1046,\"sha256\":\"e0a6bc8a10601864666cb1584f35306b7a1772b9fdeac1d2af45474b4470c418\"},\"layout_original_observed\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-observed-021.json\",\"blob_sha\":\"4be91cfa05a84eecba57c689bc245650df74a506\",\"bytes\":846,\"sha256\":\"ff28a11d82b1a1a63f088ca49b42d8b6423fedca72f5689a4d1dc45f0bbc4e36\"}},\"cold_program\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/cold_images.py\",\"blob_sha\":\"f990ea503dbbbdf345896fedff9454701b138e89\",\"bytes\":28911,\"sha256\":\"7f64bf343d59eaa8b080bce7061bef6171d6c8faaab4136a291f935723e1bfb4\"},\"syntax_preflight\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/verify_python.py\",\"blob_sha\":\"7582b5e00784760e7d845505c703b44bd39e6da1\",\"bytes\":14068,\"sha256\":\"cfd1ce6e9920e721a6ed927b1c31d35899e1fe623597aff850837cc81bc5e657\"},\"emitter_program\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/emit_outputs.py\",\"blob_sha\":\"85c809e04a8ccb7ea0350e39966b91e08ce93665\",\"bytes\":7362,\"sha256\":\"e29bd86bbc807e28e5d38e6fd2825c5a2a2253b1a884cd5c97fa2ba4c1713b61\"},\"execution\":{\"job\":\"dtype-preserve-layout-native\",\"runner\":\"ubuntu-24.04\",\"machine\":\"x86_64\",\"current_checkout\":\".dtype-preserve-layout-native-current\",\"retained_checkout\":\".dtype-preserve-layout-native-retained\",\"scope_basename\":\"heptatorch-dtype-preserve-layout-native\"},\"unchanged_metadata_owner_core\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/input.json\",\"blob_sha\":\"459524f14b1990f97de1dcc1428c41c322a345f5\",\"bytes\":50250,\"sha256\":\"62ee605117d35361338b75d1820f5f593c7dd7a36af0114e2338c0bccaccc53d\"},\"unchanged_canonical_runtime\":{\"blob_sha\":\"91b7f6b1e1ea7b0954983ea5cb8d7efcd5fddc7a\",\"bytes\":14593404,\"sha256\":\"c93649b184f5df750aabaedd8f1c8f0d5430fa1ae63ad9d965f701ab5e8c3c73\"},\"unchanged_owner\":{\"path\":\"continuation/dtype_metadata_readonly_owner_v1/after/owners.hepta\",\"blob_sha\":\"4d470df15d2276783455ff8dea48e2d51d3073fd\",\"bytes\":49807,\"sha256\":\"292ffed9d814c28608c994e2be456cc9b883014fc21b18f2055f23c35dfd6c81\"},\"fixture_population\":42,\"actual_calls_per_reference_and_candidate\":168,\"changed_reference_geometry_rows\":12,\"reference_check_case_complete_body_unchanged\":true,\"all_native_function_bodies_unchanged\":true,\"all_original_deadlines_caps_and_public_counts_unchanged\":true,\"no_HIA_body_changes\":true,\"original_failed_reference_report_preserved\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-child-report.json\",\"blob_sha\":\"9c0cf4a5f3c97ecc5e12b74e5f85044b30c93f7a\",\"bytes\":122407,\"sha256\":\"58c78829b6f8e05a28ebf55e7886e94bad64de9fd17f0d7b95f6ad5c53327407\"},\"upstream_full_infer_dense_strides_source_equivalence_claimed\":false,\"native_qualification\":false}")


CAST_UNIT_BINDING_EXTENSION = json.loads("{\"schema\":\"heptatorch.dtype-cast-unit-binding.execution-extension.v1\",\"original_workflow\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/workflow-input.json\",\"blob_sha\":\"10e422155aed0eae6b7113b44c024d40a4816704\",\"bytes\":215644,\"sha256\":\"b5319eff8a25ca3654d1ca34bed42b2c1b8b4bda80c47507a47b98ab661b6ee9\"},\"original_runner\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/run_native.py\",\"blob_sha\":\"fc18c64c24776a66de4957ba572eaef99558cca4\",\"bytes\":146023,\"sha256\":\"1fafc4a524f74b0cf95ce21f6a3a1a89c362a7e8197036017086cd87bdf533a5\"},\"original_ready\":{\"path\":\"continuation/dtype_preserve_layout_reference_v1/native-workflow-v1/READY-actual-preserve-layout-workflow.json\",\"blob_sha\":\"0ab68cf90825d3fb06159b98831c9a54a229586b\",\"bytes\":133700,\"sha256\":\"2aec0c760a78104fab37da592323adb5f6738a73102cf6e2c87155de455ec33a\"},\"complete_entry_derivation\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/complete-entry-derivation.json\",\"blob_sha\":\"a7c2cd98f88a8a93da614005fee1fb246aaa187b\",\"bytes\":30932,\"sha256\":\"f140c5d3f606ea4e1e61927af36984d9185e244ab325f78df0076e82e462e334\"},\"retained_actual_failure\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/actual-results-v404/159612423192/public-candidate-a-process-stderr.txt\",\"blob_sha\":\"be1185d5eb54049c57cee0adc93d29640c50e10d\",\"bytes\":1688,\"sha256\":\"cda80030590e9574b729aafbce026f99b61abf03a992431a61d7e473a2cd7fcc\"},\"native\":{\"program\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/native-v1/native_public_to.py\",\"blob_sha\":\"3c2d7b047f66d7e5db3dbc0d56fa489562d42606\",\"bytes\":84016,\"sha256\":\"4a2e80fac1b3aaa3d41401d2e5cc42aeaaa75ffa0af1cdbca0322510ff56271c\"},\"input\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/native-v1/native-input.json\",\"blob_sha\":\"b93d210bb0519dd43de093d5b803bb6cf12456dd\",\"bytes\":13530,\"sha256\":\"4352104fc913240cfcf4f19c135df766d53f812ad63c27903dc3f3fb05cac2a1\"},\"counts\":{\"cases\":168,\"identity_calls\":42,\"cross_dtype_calls\":126,\"portable_numeric_domain_calls\":166,\"unqualified_float_to_i64_calls\":2,\"declared_calls\":925,\"actual_frames\":926,\"owner_observations\":1851}},\"cold_program\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/native-workflow-v1/cold_images.py\",\"blob_sha\":\"bd3aee3d8091e8dbcf7c5a6584d81cc14947093a\",\"bytes\":28905,\"sha256\":\"e7132238486081966c989b7528e22fc3cc5ac8efeea22c4a57aae4941a1d4d1e\"},\"syntax_preflight\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/native-workflow-v1/verify_python.py\",\"blob_sha\":\"eb78b8edc56048942638107eb4c2846d2ef447ef\",\"bytes\":14070,\"sha256\":\"f952cf7604a0a5dec6f0a38cb97e5f616e37d38a55f2c9c6d7905e6d3068c200\"},\"emitter_program\":{\"path\":\"continuation/dtype_cast_unit_binding_v1/native-workflow-v1/emit_outputs.py\",\"blob_sha\":\"81cfbe8ee2a92fe92241c16fe6e6e118bd62c60e\",\"bytes\":7358,\"sha256\":\"e357761409df5ea007c4a361e640606f74f41e4c4db801a8987687c7a6470aeb\"},\"execution\":{\"job\":\"dtype-cast-unit-binding-native\",\"runner\":\"ubuntu-24.04\",\"machine\":\"x86_64\",\"current_checkout\":\".dtype-cast-unit-binding-native-current\",\"retained_checkout\":\".dtype-cast-unit-binding-native-retained\",\"scope_basename\":\"heptatorch-dtype-cast-unit-binding-native\"},\"original_kernel_contract\":{\"path\":\"continuation/dtype_to_public_v1/original-hia-contract.json\",\"blob_sha\":\"7f8fc2093d9d7cde5d5816f5f75ee4b24a3c7ebe\",\"bytes\":63856,\"sha256\":\"f4490ef910750f160c2336efca922cba8654c37a1b2224e147b991068991277c\"},\"original_ownership\":{\"path\":\"continuation/f64_normalization_saved24_output_alias_v1/original/SOURCE_PROOF.current4211.json\",\"blob_sha\":\"02dc8f20a82f34f248270298a7090c14f2583256\",\"bytes\":308262,\"sha256\":\"a1ba576beebfd977ac743924f5bf742011ab8544c044e22287197edecc4e8c88\"},\"new_SOURCE_controls\":{\"total\":10,\"positive\":1,\"negative\":9,\"complete_functions\":20,\"complete_owner_units\":6},\"original168_reference_and_all_cases_unchanged\":true,\"all_original_HIA_function_bodies_unchanged\":true,\"all_original_stage_deadlines_and_limits_unchanged\":true,\"all_original_native_values_Owner_transport_cases_unchanged\":true,\"qualification\":false}")


def public_contract(A, custody, root, W):
    extension = W["cast_unit_binding_extension"]
    require(A.same(extension, CAST_UNIT_BINDING_EXTENSION),
            "whole exact source-to-unit provenance successor")
    pin = extension["original_workflow"]
    original = A.decode(custody.read(root / pin["path"], pin, 1 << 20))
    pin = extension["original_runner"]
    inherited = module(custody.read(root / pin["path"], pin, 1 << 20),
                       root / pin["path"], "cast_binding_original_preserve_layout_controller")
    base = inherited.public_contract(A, custody, root, original)
    changed = {"schema", "programs", "native", "public", "execution",
               "files", "file_count", "python_count", "full_file_bytes"}
    require(set(W) == set(original) | {"cast_unit_binding_extension"}
            and all(A.same(W[key], original[key]) for key in original if key not in changed),
            "all original reference168, HIA, metadata Owner, recovery, cache, roles and budgets preserved")
    require(W["schema"] == "heptatorch.dtype-cast-unit-binding.native-workflow-input.v1"
            and A.same(W["native"], extension["native"])
            and A.same(W["execution"], extension["execution"])
            and A.same(W["reference"], original["reference"])
            and A.same(W["native"]["counts"], original["native"]["counts"]),
            "only current native provenance binding and exact independent execution paths change")
    expected_public = dict(original["public"])
    expected_public["native"] = dict(original["public"]["native"],
        program=extension["native"]["program"], input=extension["native"]["input"])
    require(A.same(W["public"], expected_public)
            and W["reference"]["actual_calls"] == 168 and W["reference"]["private_children"] == 1
            and W["public"]["counts_per_image"]["cases"] == 168,
            "same complete public1337 SOURCE and168 actual calls on each cold candidate")
    require(set(W["programs"]) == set(original["programs"])
            and all(A.same(W["programs"][key], original["programs"][key])
                    for key in original["programs"] if key not in {"runner", "cold", "emit", "syntax_preflight"})
            and A.same(W["programs"]["cold"], extension["cold_program"])
            and A.same(W["programs"]["syntax_preflight"], extension["syntax_preflight"])
            and A.same(W["programs"]["emit"], extension["emitter_program"])
            and W["programs"]["runner"]["path"] == PREFIX + "run_native.py",
            "original supervisors and exact namespace-bound controller programs")
    old_native = A.decode(custody.read(root / original["native"]["input"]["path"],
                                      original["native"]["input"], 1 << 20))
    native = A.decode(custody.read(root / W["native"]["input"]["path"], W["native"]["input"], 1 << 20))
    require(set(native) == set(old_native)
            and all(A.same(native[key], old_native[key]) for key in old_native if key != "programs")
            and A.same(native["programs"], {"worker": W["native"]["program"]}),
            "every old fixed input, full finite case and Owner/transport count retained")
    require(A.same(native["fixed"]["kernel_contract"], extension["original_kernel_contract"]),
            "the complete original20-function cast contract is unchanged")
    required = [extension[key] for key in (
        "original_workflow", "original_runner", "original_ready", "complete_entry_derivation",
        "retained_actual_failure", "cold_program", "syntax_preflight", "emitter_program",
        "original_kernel_contract", "original_ownership")]
    required += [W["native"][key] for key in ("program", "input")]
    files = {pin["path"]: pin for pin in W["files"]}
    for pin in list(original["files"]) + required:
        require(pin["path"] in files and A.same(files[pin["path"]], pin),
                "all complete immutable original inputs and successor dependencies retained")
        custody.read(root / pin["path"], pin, 64 << 20)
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
        original_clone_observations=502, original_clone_mutations=7,
        preserved_clone_observations=277, dtype_observations=558,
        whole_observation_total=1337, targeted_mutations=10,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "public-client-source-process/runner.stdout",
                                        limit=64 << 20)), expected),
            "entire actual original public SOURCE producer stdout")
    controls = U.source_controls(PA, pc, pm, pr)
    require(A.same(A.decode(custody.read(scope / "public-native-source-process/runner.stdout",
                                        limit=64 << 20)), controls)
            and controls["total"] == 24 and controls["positive"] == 10 and controls["negative"] == 14
            and controls["complete_owner_carrier_roster_SOURCE"]["total"] == 3
            and controls["complete_cast_unit_binding_SOURCE"]["status"]
                == "PASS_COMPLETE_CAST_UNIT_BINDING_SOURCE_ONLY"
            and controls["complete_cast_unit_binding_SOURCE"]["total"] == 10
            and controls["complete_cast_unit_binding_SOURCE"]["positive"] == 1
            and controls["complete_cast_unit_binding_SOURCE"]["negative"] == 9
            and controls["complete_cast_unit_binding_SOURCE"]["complete_original_functions"] == 20
            and controls["complete_cast_unit_binding_SOURCE"]["complete_owner_units"] == 6,
            "all actual complete public-native entry SOURCE controls before cold")
    pc.stable()
    return A.decode(A.encode(dict(schema="heptatorch.dtype-to.complete-public-source.v1",
        status="PASS_COMPLETE_SAME_JOB_PUBLIC_DTYPE_SOURCE_ONLY",
        client=client, complete_final14={name: PA.identity(body) for name, body in final14.items()},
        complete_native_entry_SOURCE=controls, actual_CPython_SOURCE=True,
        actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)))


def read_public_worker(A, custody, root, scope, W, label, invocation):
    require(label in W["public"]["labels"], "only the two candidate public runs")
    U, PA, pc, PI, pr, pm = public_worker_module(A, custody, root, W)
    returned = U.read_public_dtype(PA, pc, PI, pr, pm, invocation, scope / "public-workers" / label)
    frozen = A.decode(A.encode(returned))
    require(frozen["status"] == "PASS_COMPLETE_STOPPED_DTYPE168_PUBLIC_READBACK"
            and frozen["finite_defined_dtype_numeric_qualification"] is True
            and frozen["full_reference_case_count"] == 168
            and frozen["public_input_creation_qualified"] is False
            and frozen["cold_binary_derivation_proved_here"] is False,
            "complete exact public readback outer object and actual original168 reference")
    expected = dict(status=frozen["status"],
        report={key: frozen["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=True, actual_Torch_rerun=False,
        finite_defined_dtype_numeric_qualification=True,
        public_input_creation_qualified=False, full_PyTorch_qualification=False)
    require(A.same(A.decode(custody.read(scope / "public-worker-processes" / label / "runner.stdout",
                                        limit=64 << 20)), expected),
            "entire actual public worker stdout identifies original REPORT inside complete readback")
    return frozen


def public_result_values(A, result):
    execution = result["complete_execution"]
    require(len(execution["cases"]) == 168 and execution["actual_public_dtype_calls"] == 168
            and execution["actual_reference_source_case_count"] == 168
            and execution["same_dtype_python_identities"] == 42
            and execution["finite_domain_matches"] == 166
            and execution["unqualified_float_to_i64_observations"] == 2
            and execution["all_same_dtype_complete_Owners_preserved"] is True
            and execution["same_dtype_Owner_differences"] == []
            and execution["original147_fixture_creation_is_not_public_qualification"] is True,
            "all168 values/42 identities and their independently validated whole Owners")
    fields = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
              "numel", "logical_hex", "physical_hex"}
    cases = []
    stable_fields = ("same_dtype_python_identity", "same_dtype_complete_Owner_preserved",
        "portable_numeric_domain", "actual_result_equal_reference", "numeric_status",
        "out_of_domain_numeric_qualification", "record_first", "record_public_first",
        "record_public_end", "record_end", "full_input_owned_regions_unchanged",
        "converted_result_released", "source_released", "all_tensor_and_geometry_owners_released",
        "original147_fixture_creation_is_not_public_qualification", "conversion_kernel_dispatched",
        "observer_reads_issue_application_commands")
    for case in execution["cases"]:
        require(set(case["actual_input"]["metadata"]) == set(case["actual_result"]["metadata"])
                == set(case["complete_reference"]) == fields
                and case["full_input_owned_regions_unchanged"] is True
                and case["source_released"] is True
                and case["all_tensor_and_geometry_owners_released"] is True
                and case["out_of_domain_numeric_qualification"] is False,
                "all actual nine-field input/result/reference bytes and lifetime results")
        if case["portable_numeric_domain"]:
            require(case["actual_result_equal_reference"] is True,
                    "every portable-domain result matched its actual fixed reference")
        cases.append(dict(input=case["input"], actual_input=case["actual_input"]["metadata"],
            actual_result=case["actual_result"]["metadata"], complete_reference=case["complete_reference"],
            reference_actual_result=case["reference_actual_result"],
            complete_dispatch_kinds=[row["command_kind"] for row in case["complete_public_dispatch"]],
            **{key: case[key] for key in stable_fields}))
    return dict(schema="heptatorch.dtype-to.complete-public-result-values.v1",
        selected_ids=execution["selected_ids"], routes=execution["routes"], counts=execution["counts"],
        cases=cases, actual_public_dtype_calls=168, full_reference_case_count=168,
        finite_domain_matches=166, unqualified_float_to_i64_observations=2,
        per_process_opaque_handles_pointers_and_all_raw_Owners_separately_verified_and_retained=True)


def compare_public_candidates(A, public, W):
    require(set(public) == set(W["public"]["labels"]), "both complete actual candidate public readbacks")
    left = public_result_values(A, public["candidate-a"])
    right = public_result_values(A, public["candidate-b"])
    require(A.same(left, right), "both actual candidate processes match every complete public result byte and layout")
    return dict(schema="heptatorch.dtype-to.public-candidate-comparison.v1",
        status="PASS_BOTH_CANDIDATES_ALL168_PUBLIC_DTYPE_RESULTS_EQUAL",
        complete_values={"candidate-a": left, "candidate-b": right},
        complete_native_reports={label: {key: value["report"][key]
            for key in ("path", "blob_sha", "bytes", "sha256")} for label, value in public.items()},
        complete_results_equal=True, actual_public_calls_total=336, public_input_creation_qualified=False,
        finite166_defined_dtype_results_on_both_candidates=True, same42_identity_Owners_on_both_candidates=True, full_PyTorch_qualification=False)


def read_python_preflight(A, custody, root, retained, W, scope, input_sha256):
    pin = W["programs"]["syntax_preflight"]
    program = module(custody.read(root / pin["path"], pin, 1 << 20), root / pin["path"],
                     "metadata_owner_complete_python_compile_reader")
    readback = program.read_complete(root, retained, root / PREFIX / "workflow-input.json",
                                     input_sha256, scope)
    custody.read(scope / "python-compile-report.json", readback["report"], 64 << 20)
    require(custody.read(scope / "python-compile.exit") == b"0\n",
            "original complete actual compiler-only phase exited normally")
    return readback


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, Q, F, N, root, retained, scope, W, I, context, exe, compiled, preflight = bootstrap(args)
    public_contract(A, custody, root, W)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.dtype-metadata-owner.actual-native-workflow.v1", status="RUNNING",
                  actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
                  complete_runtime_python_preflight=preflight,
                  phases={}, actual_Torch_reference=None,
                  all_three_cold_images_complete=False,
                  complete_same_job_SOURCE=False, complete_actual_reference168=False,
                  source_binary_origins_independently_verified=False,
                  finite_defined_dtype_numeric_qualification=False,
                  full_PyTorch_qualification=False, target_source_wheel_equivalence=False,
                  original_limit_values_unchanged=True, public_failures=[],
                  complete_public_same_job_SOURCE=False, all_two_public_runs_complete=False,
                  finite166_on_both_candidates=False, same42_Owners_on_both_candidates=False,
                  mutual_public_results_equal=False,
                  public_input_creation_qualified=False, complete_private_cache_SOURCE=False)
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
        for name, config in (("reference", W["reference"]),):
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
                "whole same-job1337 public SOURCE observations and original7 plus dtype10 mutations")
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
        require(report["phases"]["reference"]["value"]["exit_code"] == 0, "one complete actual private reference168")
        complete["reference"] = read_reference(A, custody, F, root, scope, W)
        report["complete_reference_readback"] = A.put_complete_report(scope / "complete-reference-readback.json",
                                                       A.encode(complete["reference"]))
        report["complete_actual_reference168"] = True
        report.update(source_binary_origins_independently_verified=True,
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
                invocation = dict(schema="heptatorch.dtype-to.public.native-invocation.v1",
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
                        "all168 actual public dtype calls and full identity Owner gate on this candidate")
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
        require(A.same(read_python_preflight(A, custody, root, retained, W, scope, args.input_sha256), preflight)
                and A.same(read_source(A, custody, R, Q, F, N, root, scope, W, I), complete["source"])
                and A.same(read_public_source(A, custody, root, scope, W), complete["public_source"])
                and A.same(Q.read_complete(A, custody, root, W, I, scope / "native", R, S), complete["cold"])
                and A.same(read_reference(A, custody, F, root, scope, W), complete["reference"])
                and A.same(read_private_cache_source(A,custody,root,scope,W),complete["private_cache"]),
                "all source/client14/cache declaration/three cold products and actual168 reference unchanged after public runs")
        for label in W["public"]["labels"]:
            require(A.same(read_public_worker(A, custody, root, scope, W, label, public_invocations[label]),
                           complete["public"][label]), "all complete public stopped bytes and Owner evidence identical")
        require(A.same(compare_public_candidates(A, complete["public"], W), comparison),
                "all actual public result values completely equal on final independent reread")
        report.update(status="PASS_THREE_COLD_IMAGES_AND_BOTH_CANDIDATES_PUBLIC_DTYPE168",
                      all_two_public_runs_complete=True, finite166_on_both_candidates=True,
                      same42_Owners_on_both_candidates=True, finite_defined_dtype_numeric_qualification=True,
                      mutual_public_results_equal=True, public_input_creation_qualified=False)
        pins = dict(python_compile=preflight["report"],
                    source=report["complete_source_readback"], cold=report["complete_cold_readback"],
                    reference=report["complete_reference_readback"],
                    public_source=report["complete_public_source"],
                    public_comparison=report["complete_public_candidate_comparison"],
                    private_cache=report["complete_private_cache_source"],
                    private_cache_successor=report["complete_private_cache_successor"],
                    **{"public-" + label: report["complete_public_native_" + label]
                       for label in W["public"]["labels"]})
        for pin in pins.values():
            custody.read(Path(pin["path"]), pin, 64 << 20)
        report["complete_stopped_readback"] = A.put_complete_report(scope / "complete-stopped-readback.json",
            A.encode(dict(schema="heptatorch.dtype-metadata-owner.complete-readback-index.v1",
                complete_readbacks=pins, all_indexed_original_files_whole_read=True,
                no_original_body_truncated=True, public_input_creation_qualified=False,
                full_PyTorch_qualification=False)))
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_DTYPE168_PUBLIC_WORKFLOW_PRESERVED",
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
            report["status"] = "FAIL_DTYPE168_PUBLIC_WORKFLOW_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put_complete_report(scope / "workflow-report.json", A.encode(report))
        keys = ("actual_Torch_reference", "all_three_cold_images_complete",
                "complete_same_job_SOURCE", "complete_actual_reference168",
                "source_binary_origins_independently_verified", "finite_defined_dtype_numeric_qualification",
                "full_PyTorch_qualification", "target_source_wheel_equivalence",
                "original_limit_values_unchanged", "public_failures",
                "complete_public_same_job_SOURCE", "all_two_public_runs_complete",
                "finite166_on_both_candidates", "same42_Owners_on_both_candidates",
                "mutual_public_results_equal", "public_input_creation_qualified", "complete_private_cache_SOURCE")
        summary = dict(schema="heptatorch.dtype-metadata-owner.workflow-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       **{key: report[key] for key in keys})
        A.put(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
