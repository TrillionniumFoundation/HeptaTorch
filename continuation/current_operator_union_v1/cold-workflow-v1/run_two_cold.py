#!/usr/bin/env python3
"""Same-job full Union SOURCE, two fresh cold53 builds, and complete stopped readback."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/current_operator_union_v1/cold-workflow-v1/"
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
    require(report["schema"] == "heptatorch.current-operator-union.python-preflight.v1"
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
            and context["GITHUB_JOB"] == "operator-union-cold"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint SOURCE job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".operator-union-cold-current" and retained == workspace / ".operator-union-cold-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-operator-union-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"python-compile.stdout", "python-compile.stderr", "python-compile.exit",
                "python-compile-report.json", "workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.current-operator-union.cold-workflow-input.v1",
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
            and A.same(I["program"], W["core_program"])
            and core_compile["files"] == 243 and core_compile["python"] == 120,
            "entire exact union input and all original243/120 compiled runtime bodies")
    registry = {pin["path"]: pin for pin in W["files"]}
    require(all(pin["path"] in registry and A.same(registry[pin["path"]], pin) for pin in I["files"])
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
            and cold["cold_count"] == 2 and cold["processes_each"] == 53
            and cold["products_each"] == 56 and cold["external_source_call_sites"] == 22179
            and cold["unchanged_object_count"] == 48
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
    repair = scope / "repair"
    complete = R.read_json(A, custody, repair / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == A.SOURCE_SCHEMA and report["status"] == A.SOURCE_STATUS
            and A.same(report["authority"], A.AUTHORITY)
            and report["actual_CPython_source_execution"] is True
            and all(report[key] is False for key in (
                "actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "native_numeric_qualification", "full_PyTorch_qualification")),
            "complete current union SOURCE report without native qualification")
    require(report["parent_source"] == str(scope / "recovered/source70")
            and report["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and report["candidate_source"] == str(repair / "candidate")
            and report["public_client14"] == str(repair / "client14")
            and report["build_client14"] == str(repair / "metadata-stage/client14")
            and A.same(report["fixed_input"], W["core_input"]),
            "same-job original70/original14, exact standalone metadata stage and final union roots")
    expected_compile = dict(files=I["file_count"], python=I["python_count"],
        complete_compiled_modules=[pin["path"] for pin in I["files"] if pin["path"].endswith(".py")],
        complete_file_bytes=I["full_file_bytes"])
    require(A.same(report["compile_preflight"], expected_compile)
            and expected_compile["files"] == 243 and expected_compile["python"] == 120,
            "complete original243 inputs and120 union Python bodies compiled")
    require(set(report["complete_evidence_reports"]) == set(I["report_roles"])
            and len(I["report_roles"]) == 7, "all seven complete union reports")
    evidence, evidence_pins = {}, {}
    for name in I["report_roles"]:
        row = report["complete_evidence_reports"][name]
        path = repair / name
        require(row["pin"]["path"] == str(path) and row["fact"]["path"] == str(path),
                "exact complete report path")
        raw = custody.read(path, row["pin"], 64 << 20)
        require(A.same(custody.files[str(path)], row["fact"]),
                "all complete report bytes and nine original physical fields")
        value = A.decode(raw)
        require(A.encode(value) == raw, "complete canonical report without truncation")
        evidence[name], evidence_pins[name] = value, row["pin"]
    metadata, hia = evidence["metadata-source.json"], evidence["final-hia-source.json"]
    client, four = evidence["client-final-exercises.json"], evidence["client-four-family-source.json"]
    dtype, backward = evidence["client-dtype-source.json"], evidence["client-backward-source.json"]
    require(metadata["status"] == "PASS_COMPLETE_CANONICAL_BOOL_AND_DTYPE_METADATA_OWNER_SOURCE_ONLY"
            and metadata["complete_original_SOURCE_controls"]["readonly_owner"]["classifier_execution_total"] == 1438
            and hia["status"] == "PASS_COMPLETE_OPERATOR_UNION_HIA_SOURCE_ONLY"
            and hia["metadata_gate_projection"]["whole70_equal_strict_metadata_stage"] is True
            and hia["metadata_gate_projection"]["same_full_owner"] is True
            and hia["metadata_gate_projection"]["same_full_builder"] is True,
            "whole strict1438 stage and exact final inverse projection retained")
    require(A.same(report["runtime"], I["final_runtime"])
            and A.same(report["runtime_counts"], I["runtime_counts"])
            and report["external_source_call_sites"] == 22179
            and report["unchanged_original_object_sources"] == 48
            and report["exact_changed_object_sources"] == list(A.CURRENT_UNITS)
            and A.same(hia["runtime"], I["final_runtime"])
            and A.same(hia["runtime_counts"], I["runtime_counts"])
            and hia["external_source_call_sites"] == 22179
            and len(hia["complete52_units"]) == 52
            and sum(row["original_source_unchanged"] for row in hia["complete52_units"].values()) == 48,
            "whole final965 aggregate and complete52 unit graph")
    require(A.same(report["complete_original_metadata_stage_source70"], metadata["after_source70"])
            and A.same(report["complete_final_source70"], hia["complete_source70"])
            and A.same(report["complete_final_client14"], I["final_client14"])
            and A.same(client["complete_final14"], I["final_client14"])
            and A.same(hia["all14_limits"], report["original_all14_limits"])
            and len(hia["all14_limits"]) == 14
            and A.same(hia["complete_source70"][A.OWNER], I["metadata_support"]["owner"])
            and A.same(hia["complete_source70"][A.BUILDER], I["metadata_support"]["builder"]),
            "exact final14 and metadata Owner/builder; all original limits")
    require(client["status"] == "PASS_COMPLETE_FINAL_CLIENT14_SOURCE_ONLY"
            and client["final_four_family_observations"] == 1837
            and A.same(client["final_four_family_population"], dict(
                legacy_binary=396, tensor_pairs=95, scalar=302, unary=361, comparison=469, metadata=214))
            and A.same(client["complete_final_four_family_controls"], four["merged_controls"])
            and A.same(client["complete_final_metadata_controls"], four["metadata_repair"]["candidate"])
            and A.same(client["complete_final_dtype_controls"], dtype["complete_controls"]["complete_dtype_controls"])
            and A.same(client["complete_final_clone_controls"], dtype["complete_controls"]["complete_preserved_clone_controls"])
            and backward["whole_before_observations"] == backward["whole_after_observations"] == 108
            and backward["mutant_total"] == 5,
            "complete final1837/558/277/108 values, not count-only admission")
    groups = (
        ("metadata-stage/prior-composed", metadata["before_source70"], 70),
        ("metadata-stage/candidate", metadata["after_source70"], 70),
        ("metadata-stage/client14", metadata["after_client14"], 14),
        ("candidate", hia["complete_source70"], 70),
        ("client14", I["final_client14"], 14))
    expected_output_paths, expected_files = {}, ["REPORT.json"] + list(I["report_roles"])
    for prefix, values, population in groups:
        require(type(values) is dict and len(values) == population, "whole emitted source/client population")
        for name, pin in values.items():
            path = A.relative(repair / prefix, name)
            require(str(path) not in expected_output_paths, "one exact physical output path")
            expected_output_paths[str(path)] = pin
            expected_files.append(prefix + "/" + name)
    require(set(report["complete_output_file_custody"]) == set(expected_output_paths)
            and len(expected_output_paths) == 238, "all238 physical source/client observations")
    for path, pin in expected_output_paths.items():
        old = report["complete_output_file_custody"][path]
        require(old["path"] == path and A.same(old["identity"], pin), "whole physical output identity")
        custody.read(Path(path), pin, 32 << 20)
        require(A.same(custody.files[path], old), "every emitted byte and all nine physical fields unchanged")
    fixed = {str(root / pin["path"]): pin for pin in I["files"] + [W["core_input"]]}
    require(set(report["complete_fixed_input_custody"]) == set(fixed) and len(fixed) == 244,
            "all243 original runtime inputs and the exact full union input")
    for path, pin in fixed.items():
        old = report["complete_fixed_input_custody"][path]
        require(old["path"] == path
                and A.same(old["identity"], {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
                "whole original fixed input identity")
        custody.read(Path(path), pin, 1 << 20)
        require(A.same(custody.files[path], old), "every original fixed byte and nine fields unchanged")
    expected_stdout = dict(status="PASS_COMPLETE_OPERATOR_UNION_SOURCE_READBACK_ONLY",
        original_report=complete["fact"], complete_final_file_count=246, authority=A.AUTHORITY)
    run_stdout = custody.read(scope / "apply-process/runner.stdout", limit=64 << 20)
    read_stdout = custody.read(scope / "read-process/runner.stdout", limit=64 << 20)
    require(run_stdout == read_stdout and A.same(A.decode(run_stdout), expected_stdout),
            "independent stopped run/read processes name the identical whole report")
    require(A.inventory(repair) == sorted(expected_files) and len(expected_files) == 246,
            "exact246 complete outputs without missing or additional entries")
    require(report["complete_source_projection_and_client_inverse"] is True
            and report["all_native_oracles_and_tests_require_fresh_union_execution"] is True
            and report["existing_independent_pipelines_and_qualifications_unchanged"] is True
            and A.same(report["unresolved_numeric_qualification"], I["unresolved_numeric_qualification"]),
            "complete SOURCE lineage and explicit outstanding numerical qualifications")
    custody.stable()
    return dict(schema="heptatorch.current-operator-union.source.complete-readback.v1",
        status="PASS_COMPLETE_OPERATOR_UNION_STOPPED_SOURCE_READBACK_ONLY",
        original_report=complete, complete_evidence_report_pins=evidence_pins,
        exact246_output_files=sorted(expected_files), whole238_physical_files_verified=True,
        whole244_original_inputs_verified=True, independent_run_and_read_processes_agree=True,
        strict_metadata_classifier_execution_total=1438, final_client_observation_total=2780,
        complete_final_client14=I["final_client14"], runtime=I["final_runtime"],
        all14_original_limits_unchanged=True, actual_CPython_SOURCE=True,
        actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
        physical_relocation_verification=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)


def read_cold(A, custody, S, R, root, scope, W, I):
    pin = W["cold_input"]
    J = A.decode(custody.read(root / pin["path"], pin, 2 << 20))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and J["cold_count"] == 2 and J["processes_each"] == 53
            and J["products_each"] == 56 and J["external_source_call_sites"] == 22179
            and J["unchanged_object_count"] == 48,
            "same complete current union cold input")
    p = W["programs"]["cold"]
    Q = module(custody.read(root / p["path"], p, 1 << 20), root / p["path"], "union_complete_cold_reader")
    value = Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)
    require(value["status"] == "PASS_COMPLETE_STOPPED_CURRENT_OPERATOR_UNION_TWO_COLD_ONLY"
            and value["actual_HIA_compilation"] is True
            and value["actual_native_application_executed"] is False and value["actual_Torch"] is False
            and value["numeric_qualification"] is False and value["full_PyTorch_qualification"] is False
            and value["all106_processes_stopped"] is True and value["all112_product_instances_read"] is True
            and value["all48_original_objects_exact_each"] is True and value["physical_relocations_each"] == 22179,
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


def read_failed_cold(A, custody, S, R, root, scope, W, intent, partial):
    value = partial["value"]
    require(value["schema"] == "heptatorch.current-operator-union.two-cold.v1"
            and value["status"] in ("FAIL_ACTUAL_CURRENT_OPERATOR_UNION_COLD_PRESERVED",
                                    "FAIL_ACTUAL_CURRENT_OPERATOR_UNION_COLD_CUSTODY_PRESERVED")
            and value["repair"] == str(scope / "repair")
            and value["actual_native_application_executed"] is False
            and value["actual_Torch"] is False and value["numeric_qualification"] is False
            and value["full_PyTorch_qualification"] is False,
            "whole original failed cold report and unchanged qualification boundaries")
    observed = value["actual_HIA_compilation"]
    require(observed is None or type(observed) is bool, "exact original cold observation tri-state")
    directory = scope / "cold-process"
    require(intent["directory"] == str(directory) and intent["seconds"] == 2040
            and intent["argv"][4] == str(root / W["programs"]["cold"]["path"]),
            "same fixed original cold child and unchanged deadline")
    saved = A.decode(custody.read(directory / "runner.json", limit=4 << 20))
    terminal = R.stopped(A, custody, S, directory, intent["argv"], 2040, saved, {1}, True)
    stdout = A.decode(custody.read(directory / "runner.stdout",
                                   terminal["complete_streams"]["stdout"], 64 << 20))
    require(A.same(stdout, dict(status=value["status"], report=partial["fact"],
                actual_HIA_compilation=observed, actual_native_application_executed=False,
                actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False)),
            "complete stopped child stdout binds the whole original failure report")
    errors = {}
    for key in ("error", "retention_error"):
        if key in value:
            error = value[key]
            require(type(error) is dict and set(error) == {"type", "message", "traceback"}
                    and all(type(error[field]) is str for field in error),
                    "complete original exception fields without truncation")
            errors[key] = A.decode(A.encode(error))
    require(errors, "at least one original cold error or custody error retained")
    custody.stable()
    return dict(schema="heptatorch.operator-union.complete-cold-failure.v1",
        status="COMPLETE_ORIGINAL_FAILED_COLD_REPORT_BOUND",
        original_report=partial["fact"], original_producer=W["programs"]["cold"],
        complete_stopped_failed_child=terminal, complete_original_errors=errors,
        actual_HIA_compilation=observed,
        whole_original_report_read=True, error_text_is_original_not_outer_replacement=True,
        original_report_remains_in_artifact=True, no_error_fields_truncated=True,
        numeric_qualification=False, full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, root, retained, scope, W, I, context, exe, compiled, syntax = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.current-operator-union.actual-source-and-cold.v1", status="RUNNING",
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
        argv = [str(exe), "-I", "-S", "-B", str(root / W["core_program"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
                "--input-sha256", W["core_input"]["sha256"],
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
        report["complete_source_readback"] = A.put_complete_report(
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
        report["complete_cold_readback"] = A.put_complete_report(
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
        report["complete_stopped_SOURCE"] = A.put_complete_report(
            scope / "complete-stopped-source-readback.json",
            A.encode(dict(schema="heptatorch.current-operator-union.arm-stopped-source.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_recovery=report["complete_original_recovery"],
                complete_phases={name: stopped_phases[name] for name in ("recovery", "apply", "read")},
                complete_prior_compile_report=syntax["report"],
                whole246_outputs_re_read=True, parent_reexecutes_model_controls=False,
                original_run_limit_seconds=600, independent_read_limit_seconds=600,
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                physical_relocation_verification=False, full_PyTorch_qualification=False)))
        report["complete_stopped_SOURCE_and_cold"] = A.put_complete_report(
            scope / "complete-stopped-union-two-cold.json",
            A.encode(dict(schema="heptatorch.current-operator-union.stopped-source-and-cold.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_cold_readback=report["complete_cold_readback"],
                complete_cold_readback_identity=A.identity(A.encode(cold)),
                complete_phases=stopped_phases, exact_context_record=context_pin,
                complete_prior_compile_report=syntax["report"],
                all106_tool_processes_stopped=True, all112_product_instances_read=True,
                physical_relocations_each=22179, all48_original_objects_exact_each=True,
                all14_original_limits_unchanged=True, source_controls_recomputed_only_in_run_and_read=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=True,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)))
        report["complete_source_population"] = dict(
            source_files=70, recovered_client_modules=14, selected_original_recovery_files=86,
            metadata_prior_files=70, metadata_candidate_files=70, metadata_client_modules=14,
            final_union_files=70, final_public_client_modules=14, physical_source_client_files=238,
            complete_evidence_reports=7, complete_union_output_files=246,
            strict_metadata_classifier_observations=1438,
            final_four_family_observations=1837, final_dtype_observations=558,
            final_clone_observations=277, final_backward_observations=108,
            aggregate_functions=4211, aggregate_blocks=43201, aggregate_instructions=198514,
            changed_original_runtime_functions=6, unchanged_original_runtime_functions=4205,
            external_source_call_sites=22179, changed_object_source_units=4,
            unchanged_object_source_units=48, future_native_image_and_physical_relocations_pending=False)
        report["complete_same_job_SOURCE"] = True
        report["complete_same_job_two_cold"] = True
        report["physical_relocation_verification"] = True
        report["observed_union_images"] = cold["observed_images"]
        report["status"] = "PASS_ACTUAL_CURRENT_OPERATOR_UNION_SOURCE_AND_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_CURRENT_OPERATOR_UNION_SOURCE_AND_COLD_PRESERVED",
                      complete_same_job_two_cold=False, physical_relocation_verification=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if (scope / "cold/REPORT.json").is_file():
            try:
                partial = R.read_json(A, custody, scope / "cold/REPORT.json")
                report["failed_cold_original_report"] = partial["fact"]
                observed = partial["value"]["actual_HIA_compilation"]
                require(observed is None or type(observed) is bool, "exact cold observation tri-state")
                report["actual_HIA_compilation"] = observed
                report["complete_original_cold_failure"] = read_failed_cold(
                    A, custody, S, R, root, scope, W, report["phase_intents"]["cold"], partial)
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
            report["status"] = "FAIL_ACTUAL_CURRENT_OPERATOR_UNION_SOURCE_AND_COLD_CUSTODY_PRESERVED"
            report["complete_same_job_SOURCE"] = False
            report["complete_same_job_two_cold"] = False
            report["physical_relocation_verification"] = False
            exit_code = 1
        pin = A.put_complete_report(scope / "workflow-report.json", A.encode(report))
        cold_summary = dict(schema="heptatorch.current-operator-union.cold-evidence-summary.v1",
            status=report["status"], complete_workflow_report=pin,
            complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
            complete_same_job_two_cold=report["complete_same_job_two_cold"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_native_application_executed=False, actual_Torch=False,
            native_numeric_qualification=False, full_PyTorch_qualification=False,
            fixed_runtime=I["final_runtime"], fixed_runtime_counts=I["runtime_counts"],
            observed_union_images=report.get("observed_union_images"),
            verified_tool_processes=106 if report["complete_same_job_two_cold"] else None,
            verified_whole_product_instances=112 if report["complete_same_job_two_cold"] else None,
            physical_relocations_each=22179 if report["complete_same_job_two_cold"] else None,
            unchanged_original_objects_each=48 if report["complete_same_job_two_cold"] else None,
            all14_original_limits_unchanged=True, original_deadlines_unchanged=True,
            source_report=report.get("complete_source_readback"),
            cold_report=report.get("complete_cold_readback"),
            failure=report.get("primary"), retention_error=report.get("retention_error"),
            failed_cold_original_report=report.get("failed_cold_original_report"),
            complete_original_cold_failure=report.get("complete_original_cold_failure"),
            failed_cold_read_error=report.get("failed_cold_read_error"))
        A.put_complete_report(scope / "cold-qualification-summary.json", A.encode(cold_summary))
        summary = dict(schema="heptatorch.current-operator-union.cold-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       complete_same_job_two_cold=report["complete_same_job_two_cold"],
                       observed_union_images=report.get("observed_union_images"),
                       actual_CPython_SOURCE=True, actual_HIA_compilation=report["actual_HIA_compilation"],
                       actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                       physical_relocation_verification=report["physical_relocation_verification"],
                       full_PyTorch_qualification=False,
                       all14_original_limits_unchanged=True,
                       complete_original_cold_failure=report.get("complete_original_cold_failure"),
                       failed_cold_read_error=report.get("failed_cold_read_error"))
        A.put_complete_report(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
