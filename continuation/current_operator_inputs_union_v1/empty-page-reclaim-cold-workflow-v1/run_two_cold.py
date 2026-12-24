#!/usr/bin/env python3
"""Same-job original506 SOURCE, explicit experimental86 SOURCE, and two new53-module cold builds."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/"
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
    require(report["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.python-preflight.v1"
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
            "actual x86 same-job SOURCE and cold compilation")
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
            and context["GITHUB_JOB"] == "operator-inputs-union-cold"
            and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
            "current authorized joint SOURCE job and branch")
    workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    require(root == workspace / ".operator-inputs-union-cold-current" and retained == workspace / ".operator-inputs-union-cold-retained"
            and scope.parent == temporary and scope.name
            == "heptatorch-operator-inputs-union-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
            and not scope.is_relative_to(workspace), "exact current same-job paths")
    require(set(path.name for path in scope.iterdir()) <= {"python-compile.stdout", "python-compile.stderr", "python-compile.exit",
                "python-compile-report.json", "workflow.stdout", "workflow.stderr"},
            "fresh original evidence scope")
    path = Path(args.input)
    require(path == root / PREFIX / "workflow-input.json", "fixed whole workflow contract")
    raw = path.read_bytes()
    require(identity(raw)["sha256"] == args.input_sha256, "caller-bound complete workflow input")
    W = json.loads(raw)
    require(W["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.cold-workflow-input.v1",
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
            and W["source_execution_only"] is False and W["source_and_cold_only"] is True,
            "entire fixed dependency population and exact SOURCE plus compilation-only scope")
    require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
            "fixed complete workflow controller")
    require(A.same(W["public_context_fields"], list(PUBLIC_FIELDS))
            and W["deadlines_seconds"] == {"recovery": 2040, "apply": 2040, "read": 2040, "cold": 2040}
            and W["stage_deadlines_seconds"] == {"operator-baseline": 600, "inputs-baseline": 600,
                                                 "final-composition": 600},
            "new combined2040 envelopes with unchanged600 per-stage acceptance and original recovery2040")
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
            and core_compile["files"] == 281 and core_compile["python"] == 135,
            "entire exact repaired input and all281/135 compiled runtime bodies")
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
            "every original integrated SOURCE dependency and budget retained; new same-job x86 SOURCE is required")
    for key in ("recovery_input", "recovery_program_files", "recovery_programs",
                "retained_commit", "retained_tree", "retained_files", "public_context_fields"):
        require(A.same(W[key], original[key]), "complete unchanged recovery/source contract " + key)
    for key in ("outer", "phase_reader", "supervisor", "original_emitter"):
        require(A.same(W["programs"][key], original["programs"][key]),
                "complete unchanged original supervision/helper " + key)
    previous = A.decode(files[W["original_operator_workflow_input"]["path"]])
    require(previous["deadlines_seconds"] == {"recovery": 2040, "apply": 600, "read": 600}
            and previous["file_count"] == 261 and previous["python_count"] == 135
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in previous["files"])
            and A.same(previous["budgets"], W["budgets"]),
            "all261 whole original Operator SOURCE dependencies and unchanged data budgets")
    fixture_previous = A.decode(files[W["fixture_predecessor_workflow_input"]["path"]])
    require(fixture_previous["file_count"] == 289 and fixture_previous["python_count"] == 149
            and fixture_previous["full_file_bytes"] == 17141921
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in fixture_previous["files"])
            and all(A.same(W[key], fixture_previous[key]) for key in (
                "budgets", "stage_deadlines_seconds", "stage_supervision", "standalone_read_contract"))
            and A.same({key: W["deadlines_seconds"][key] for key in fixture_previous["deadlines_seconds"]},
                       fixture_previous["deadlines_seconds"])
            and A.same({key: W["console"][key] for key in fixture_previous["console"]
                        if key not in ("roles", "complete_payload_priority_roles")},
                       {key: fixture_previous["console"][key] for key in fixture_previous["console"]
                        if key not in ("roles", "complete_payload_priority_roles")})
            and W["console"]["roles"][:len(fixture_previous["console"]["roles"])]
                == fixture_previous["console"]["roles"]
            and all(role in W["console"]["complete_payload_priority_roles"]
                    for role in fixture_previous["console"]["complete_payload_priority_roles"]),
            "all289 frozen predecessor originals, SOURCE deadlines/data, original roles and shared budget retained")
    source_workflow = A.decode(files[W["source_workflow_input"]["path"]])
    require(source_workflow["file_count"] == 322 and source_workflow["python_count"] == 167
            and source_workflow["full_file_bytes"] == 19116867
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in source_workflow["files"])
            and all(A.same(W[key], source_workflow[key]) for key in (
                "core_input", "core_program", "budgets", "stage_deadlines_seconds",
                "stage_supervision", "standalone_read_contract"))
            and A.same({key: W["deadlines_seconds"][key] for key in source_workflow["deadlines_seconds"]},
                       source_workflow["deadlines_seconds"])
            and W["console"]["roles"][:len(source_workflow["console"]["roles"])]
                == source_workflow["console"]["roles"],
            "entire repaired322 SOURCE closure and original506-output producer retained")
    J = A.decode(files[W["cold_input"]["path"]])
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["source_workflow_input"], W["source_workflow_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and J["units_each"] == 53 and J["cold_count"] == 2
            and J["processes_each"] == 54 and J["products_each"] == 57
            and J["unchanged_object_count"] == 45 and J["external_source_call_sites"] == 22463
            and J["builder_seconds"] == 330 and J["tool_seconds"] == 120
            and J["complete_report_bytes"] == 64 << 20
            and J["process_receipt_bytes"] == 4 << 20
            and J["output_tree_bytes"] == 1 << 30
            and J["known_GC_release_blocker_pending"] is True
            and J["numeric_qualification"] is False
            and A.same(J["production_input"], W["production_input"])
            and A.same(J["programs"]["production"], W["programs"]["production"])
            and J["production_run_seconds"] == J["production_read_seconds"] == 600
            and J["cold_outer_seconds"] == 2040 and J["maximum_nested_child_seconds"] == 1860
            and J["experimental_GC_candidate"] is True
            and J["new_protocol_or_memory_tests_added"] is False
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin) for pin in J["files"]),
            "entire new experimental cold input with fixed old506 SOURCE and unchanged builder/tool/data limits")
    require(W["cold_supervision"] == dict(cold_outer_seconds=2040, builder_seconds=330,
                tool_seconds=120, cold_count=2, independent_builder_processes=2,
                processes_each=54, products_each=57, all_source_phase_seconds=6120,
                total_supervised_envelope_seconds=8160, workflow_step_minutes=150,
                workflow_job_minutes=165, retries=0, production_run_seconds=600,
                production_read_seconds=600, maximum_nested_child_seconds=1860)
            and W["known_GC_release_blocker_pending"] is True,
            "new four-phase total envelope is explicit; no original individual deadline is enlarged")
    cold_previous = A.decode(files[W["reachability_predecessor_cold_workflow_input"]["path"]])
    require(cold_previous["file_count"] == 308 and cold_previous["python_count"] == 162
            and cold_previous["full_file_bytes"] == 18091011
            and all(pin["path"] in registry and A.same(registry[pin["path"]], pin)
                    for pin in cold_previous["files"])
            and all(A.same(W[key], cold_previous[key]) for key in (
                "budgets", "deadlines_seconds", "stage_deadlines_seconds", "stage_supervision",
                "standalone_read_contract", "scope", "execution"))
            and W["console"]["roles"][:len(cold_previous["console"]["roles"])] == cold_previous["console"]["roles"]
            and A.same({key: W["cold_supervision"][key] for key in cold_previous["cold_supervision"]},
                       cold_previous["cold_supervision"]),
            "all308 whole original cold dependencies and every existing phase/output budget preserved")
    frozen_cold = A.decode(files[W["production_predecessor_workflow_input"]["path"]])
    require(frozen_cold["file_count"] == 334 and frozen_cold["python_count"] == 175
            and frozen_cold["full_file_bytes"] == 19821793
            and all(A.same(registry.get(pin["path"]), pin) for pin in frozen_cold["files"])
            and all(A.same(W[key], frozen_cold[key]) for key in (
                "core_input", "core_program", "source_workflow_input", "source_gate",
                "budgets", "deadlines_seconds", "stage_deadlines_seconds",
                "stage_supervision", "standalone_read_contract", "execution", "scope"))
            and W["console"]["roles"][:len(frozen_cold["console"]["roles"])] == frozen_cold["console"]["roles"]
            and A.same({key: W["cold_supervision"][key] for key in frozen_cold["cold_supervision"]},
                       frozen_cold["cold_supervision"]),
            "all334 original cold inputs,506 output controls and original top-level budgets remain exact")
    production_input = A.decode(files[W["production_input"]["path"]])
    require(production_input["file_count"] == 334 and production_input["python_count"] == 169
            and production_input["full_file_bytes"] == 20739198
            and A.same(production_input["programs"]["apply"], W["programs"]["production"])
            and A.same(production_input["fixed"]["parent_input"], W["core_input"])
            and A.same(production_input["fixed"]["parent_program"], W["core_program"])
            and A.same(production_input["after_runtime"], J["candidate_runtime"])
            and A.same(production_input["after_counts"], J["runtime_counts"])
            and A.same(production_input["candidate_client14"], I["final_client14"])
            and all(A.same(registry.get(pin["path"]), pin) for pin in production_input["files"])
            and A.same(W["experimental_behavior_changes"], production_input["experimental_behavior_changes"])
            and W["experimental_GC_candidate"] is True
            and W["compatibility_qualification"] is False
            and W["new_protocol_or_memory_tests_added"] is False,
            "new71-file producer is separately bound; oldP/Q and all original controls remain frozen")
    stage_pin = W["programs"]["stage"]
    stage = module(files[stage_pin["path"]], root / stage_pin["path"], "complete_source_stage_driver")
    require(A.same(stage.CORE_INPUT, W["core_input"])
            and A.same(stage.CORE_PROGRAM, W["core_program"])
            and stage.STAGE_SECONDS == 600 and stage.STAGES ==
                ("operator-baseline", "inputs-baseline", "final-composition"),
            "exact separately pinned three-stage internal timer contract")
    pin = W["programs"]["outer"]
    S = module(files[pin["path"]], root / pin["path"], "clone_original_outer_supervisor")
    require(S.PUBLIC_CONTEXT_FIELDS == list(PUBLIC_FIELDS)
            and S.source_parent_environment() == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8", **context),
            "only the exact original ten public fields and BASE3 environment")
    pin = W["programs"]["phase_reader"]
    R = module(files[pin["path"]], root / pin["path"], "clone_original_stopped_phase_reader")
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

def read_operator_source(A, custody, R, root, scope, W, I, original_readback):
    repair = scope / "repair" / "operator-baseline"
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
    require(original_readback["schema"] == "heptatorch.current-operator-union.complete-readback.v1"
            and original_readback["status"] == "PASS_COMPLETE_OPERATOR_UNION_SOURCE_READBACK_ONLY"
            and A.same(original_readback["original_report"], complete["fact"])
            and A.same(original_readback["report"], report)
            and original_readback["complete_final_file_count"] == 246
            and all(original_readback[key] is False for key in (
                "actual_HIA", "actual_Torch", "native_numeric_qualification")),
            "whole retained original Union readback binds its exact246 files and original report")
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
        whole244_original_inputs_verified=True, complete_original_run_read_value_retained=True,
        strict_metadata_classifier_execution_total=1438, final_client_observation_total=2780,
        complete_final_client14=I["final_client14"], runtime=I["final_runtime"],
        all14_original_limits_unchanged=True, actual_CPython_SOURCE=True,
        actual_HIA_compilation=False, actual_HIA_execution=False, actual_Torch=False,
        physical_relocation_verification=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)


def read_stage(A, custody, root, scope, W, mode, phase):
    pin = W["programs"]["stage"]
    driver = module(custody.read(root / pin["path"], pin), root / pin["path"], "stopped_complete_source_stage_driver")
    path = scope / ("source-phase-" + mode + ".json")
    raw = custody.read(path, limit=64 << 20)
    value, receipt = A.decode(raw), phase["value"]
    require(value["schema"] == "heptatorch.operator-inputs-union.supervised-source-stages.v1"
            and value["status"] == "PASS_COMPLETE_THREE_SOURCE_STAGES_ONLY"
            and value["mode"] == mode and type(value["exit_code"]) is int and value["exit_code"] == 0
            and type(value["ppid"]) is int and type(value["pid"]) is int and value["pid"] == receipt["pid"]
            and value["argv"] == receipt["argv"][4:]
            and any(row["pid"] == value["pid"] and row["ppid"] == value["ppid"]
                    for row in receipt["tracked_processes"]),
            "complete original stage child identity and exact invocation")
    require(value["source"] == str(scope / "recovered/source70")
            and value["client"] == str(scope / "recovered/hardsigmoid-client14")
            and value["output"] == str(scope / "repair")
            and A.same(value["core_input"], W["core_input"])
            and A.same(value["core_program"], W["core_program"])
            and A.same({key: value[key] for key in ("parent_envelope_seconds", "each_stage_seconds",
                                                  "declared_stage_sum_seconds")},
                       dict(parent_envelope_seconds=2040, each_stage_seconds=600,
                            declared_stage_sum_seconds=1800)),
            "same-job whole roots and explicit new three-stage timing mechanism")
    require(A.same(value["complete_stage_clock_SOURCE"], driver.run_controls())
            and value["complete_stage_clock_SOURCE"]["total"] == 12
            and value["complete_original_timer_and_handler_restored"] is True
            and value["original_function_bodies_changed"] is False
            and value["subprocesses_created_by_driver"] == 0
            and value["permanent_deadline_failure"] is False
            and value["timeout_observed"] is False and value["all_stages_complete"] is True,
            "same production deadline/failure controls, permanent flag and complete restoration")
    rows = value["complete_stage_intervals"]
    require(type(rows) is list and [row["name"] for row in rows] == list(driver.STAGES)
            and all(set(row) == {"name", "started_monotonic_ns", "ended_monotonic_ns",
                                "elapsed_ns", "deadline_seconds", "timeout_observed", "status"}
                    for row in rows), "three exact complete monotonic intervals")
    previous_end = None
    for row in rows:
        require(all(type(row[key]) is int for key in (
                    "started_monotonic_ns", "ended_monotonic_ns", "elapsed_ns", "deadline_seconds"))
                and row["deadline_seconds"] == 600
                and 0 <= row["elapsed_ns"] == row["ended_monotonic_ns"] - row["started_monotonic_ns"]
                    <= 600_000_000_000
                and row["status"] == "PASS" and row["timeout_observed"] is False
                and (previous_end is None or row["started_monotonic_ns"] >= previous_end),
                "each600s stage measured and admitted separately")
        previous_end = row["ended_monotonic_ns"]
    require(A.same(value["complete_call_counters"],
                   dict(inputs_module_instances=1, inputs_calculate_calls=2, final_compose_calls=1))
            and value["actual_CPython_SOURCE"] is True
            and all(value[key] is False for key in ("actual_HIA", "actual_Torch", "numeric_qualification")),
            "entire original producer sequence without native qualification")
    return dict(report=dict(path=str(path), **A.identity(raw)), value=value)


def read_source(A, custody, R, root, scope, W, I):
    repair = scope / "repair"
    complete = R.read_json(A, custody, repair / "REPORT.json")
    report = complete["value"]
    require(report["schema"] == A.SOURCE_SCHEMA and report["status"] == A.SOURCE_STATUS
            and A.same(report["authority"], A.AUTHORITY) and report["actual_CPython_SOURCE"] is True
            and all(report[key] is False for key in (
                "actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "native_numeric_qualification", "full_PyTorch_qualification")),
            "whole combined SOURCE report with no transferred native qualification")
    require(report["parent_source"] == str(scope / "recovered/source70")
            and report["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and report["candidate"] == str(repair / "candidate")
            and report["client14"] == str(repair / "client14")
            and report["build_client14"] == str(repair / "operator-baseline/metadata-stage/client14")
            and report["original_operator_projection"] == str(repair / "operator-baseline")
            and report["original_inputs_projection"] == str(repair / "inputs-baseline")
            and A.same(report["fixed_input"], W["core_input"]),
            "distinct original, metadata-stage, frozen-inputs and final-ordered roots")
    require(A.same(report["compile_preflight"], dict(files=281, python=135,
                complete_compiled_modules=[pin["path"] for pin in I["files"] if pin["path"].endswith(".py")],
                complete_file_bytes=I["full_file_bytes"]))
            and set(report["complete_evidence_reports"]) == set(I["report_roles"])
            and len(I["report_roles"]) == 5,
            "all281 exact inputs/135 compiled bodies and five complete new reports")
    evidence, pins = {}, {}
    for name in I["report_roles"]:
        row, path = report["complete_evidence_reports"][name], repair / name
        require(row["pin"]["path"] == str(path) and row["fact"]["path"] == str(path),
                "one exact whole report path")
        raw = custody.read(path, row["pin"], 64 << 20)
        value = A.decode(raw)
        require(A.encode(value) == raw and A.same(custody.files[str(path)], row["fact"]),
                "entire canonical evidence report and all nine original fields")
        evidence[name], pins[name] = value, row["pin"]
    frozen_U, frozen_B = evidence["operator-complete-readback.json"], evidence["inputs-complete-source.json"]
    composition = evidence["whole-composition.json"]
    hia, client = evidence["final-hia-source.json"], evidence["final-client-source.json"]
    UI = A.read_json(custody, root, I["parents"]["operator"]["input"])
    BI = A.read_json(custody, root, I["parents"]["inputs"]["input"])
    OI = A.read_json(custody, root, I["parents"]["ordered_client"]["input"])
    U = module(custody.read(root / I["parents"]["operator"]["program"]["path"],
                            I["parents"]["operator"]["program"]),
               root / I["parents"]["operator"]["program"]["path"], "stopped_original_Union")
    old_W = A.read_json(custody, root, W["original_operator_workflow_input"])
    original = read_operator_source(U, custody, R, root, scope, old_W, UI, frozen_U)
    require(A.same(frozen_B["producer"], I["parents"]["inputs"]["program"])
            and frozen_B["status"] == "PASS_COMPLETE_BACKWARD_INPUTS_SOURCE_ONLY"
            and frozen_B["parent_source"] == str(scope / "recovered/source70")
            and frozen_B["parent_client14"] == str(scope / "recovered/hardsigmoid-client14")
            and frozen_B["original_joint_source70"] == str(repair / "inputs-baseline/joint-source70")
            and frozen_B["original_joint_client14"] == str(repair / "inputs-baseline/joint-client14")
            and frozen_B["candidate"] == str(repair / "inputs-baseline/candidate")
            and frozen_B["client14"] == str(repair / "inputs-baseline/client14")
            and frozen_B["external_source_call_sites"] == 22396
            and frozen_B["actual_CPython_source_execution"] is True
            and all(frozen_B[key] is False for key in (
                "actual_HIA_compilation", "actual_HIA_execution", "actual_Torch_execution",
                "native_numeric_qualification", "full_PyTorch_qualification")),
            "whole original b7d/e810 source projection remains SOURCE only")
    joint = frozen_B["complete_original_joint_SOURCE"]
    require(set(joint["complete_original_SOURCE_controls"]) ==
                {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"}
            and joint["complete_original_SOURCE_controls"]["readonly_owner"]["source_control_total"] == 400
            and A.same(joint["after_source70"], composition["shared_source70"]),
            "all five original strict families on their entire original joint70")
    metadata = A.decode(custody.read(repair / "operator-baseline/metadata-source.json",
        frozen_U["report"]["complete_evidence_reports"]["metadata-source.json"]["pin"], 64 << 20))
    require(A.same(joint["after_client14"], metadata["after_client14"]),
            "metadata build14 is derived joint eight-operation client, separately from original recovered14")
    require(composition["status"] == "PASS_COMPLETE_THREE_WAY_SOURCE_COMPOSITION_ONLY"
            and A.same(composition["operator_source70"], composition["complete_operator_inverse70"])
            and A.same(composition["inputs_source71"], composition["complete_inputs_inverse71"])
            and A.same(composition["final_source71"], report["complete_final_source71"])
            and A.same(composition["final_source71"], hia["complete_source71"])
            and A.same(composition["inputs_source71"], frozen_B["whole_source71"])
            and A.same(composition["operator_source70"], frozen_U["report"]["complete_final_source70"])
            and A.same(composition["final_client14"], I["final_client14"])
            and A.same(composition["complete_frozen_intermediate14"], BI["expected_client14"])
            and composition["ordered_target_actual_native_validation_pending"] is True,
            "all complete53 source inverses and explicit ordered-client successor")
    require(hia["status"] == "PASS_COMPLETE_FINAL53_HIA_SOURCE_ONLY"
            and A.same(hia["runtime"], I["final_runtime"])
            and A.same(hia["runtime_counts"], I["runtime_counts"])
            and A.same(report["final_runtime"], I["final_runtime"])
            and A.same(report["runtime_counts"], I["runtime_counts"])
            and hia["external_source_call_sites"] == report["external_source_call_sites"] == 22398
            and len(hia["complete53_units"]) == 53
            and len(hia["complete4230_function_ownership"]) == 4230
            and len(hia["complete_original4211_owner_map"]) == 4211
            and len(hia["complete53_module_layers"]) == 34
            and hia["complete_global_structure"]["failure_count"] == 0
            and A.same(hia["complete_global_structure"]["complete_counts"], I["structural_counts"])
            and A.same(hia["unchanged_original46_objects"], I["future_original46_objects"])
            and A.same(hia["all14_limits"], report["all14_limits"]) and len(hia["all14_limits"]) == 14,
            "entire final070/53/4230/22398 structure and every original limit")
    cfg = frozen_B["complete_final_HIA_SOURCE"]["complete_reachability_controls"]
    require(len(cfg["complete19_current_graphs"]) == 19
            and all(not row["unreachable"] for row in cfg["complete19_current_graphs"])
            and len(cfg["complete_two_original_rejections"]) == 2
            and A.same(cfg, hia["complete21_typed_and_eight_mutants"]["complete_reachability_controls"])
            and frozen_B["complete_reachability_projection"]["whole_packet_module_aggregate_and_manifest_inverses"] is True
            and A.same(composition["complete_original070_reachability_projection"]["candidate_runtime"], I["final_runtime"])
            and composition["complete_original070_reachability_projection"]["exact_whole_070_module_manifest_and_derivation_inverses"] is True,
            "all19 actual final graphs/two original refusals and full old070/source inverse provenance")
    require(client["status"] == "PASS_COMPLETE_OPERATOR_INPUTS_FINAL_CLIENT14_SOURCE_ONLY"
            and A.same(client["complete_final14"], I["final_client14"])
            and A.same(report["complete_final_client14"], I["final_client14"])
            and A.same(client["whole_observation_populations"],
                dict(four_family_and_metadata=1837, dtype=558, clone=277,
                     retained_None=108, inputs=64, ordered_targets=12)),
            "all applicable public controls executed on the final ordered14")
    current, previous = client["complete_None_and_inputs_controls"], frozen_B["complete_final_client_SOURCE"]
    require(A.same(current["complete_original108"], previous["complete_original108"])
            and A.same(current["complete_predecessor64"], previous["complete_new64"])
            and current["original64_semantic_projection_exact"] is True
            and current["total_current_client_observations"] == 184
            and current["mutant_total"] == len(current["actual_six_mutations_rejected"]) == 6
            and current["ordering_mutant_total"] == len(current["actual_three_ordering_mutations_rejected"]) == 3
            and current["ordered_target_population"] == 12,
            "whole original108/64 projection and all12 ordering observations/nine live mutations")
    Uclient = A.decode(custody.read(repair / "operator-baseline/client-final-exercises.json",
        frozen_U["report"]["complete_evidence_reports"]["client-final-exercises.json"]["pin"], 64 << 20))
    for key, original_key in (("complete_four_family_controls", "complete_final_four_family_controls"),
                              ("complete_metadata_controls", "complete_final_metadata_controls"),
                              ("complete_dtype_controls", "complete_final_dtype_controls"),
                              ("complete_clone_controls", "complete_final_clone_controls")):
        require(A.same(client[key], Uclient[original_key]), "entire retained final public observations " + key)
    groups = [
        ("inputs-baseline/joint-source70", joint["after_source70"], 70),
        ("inputs-baseline/joint-client14", joint["after_client14"], 14),
        ("inputs-baseline/candidate", frozen_B["whole_source71"], 71),
        ("inputs-baseline/client14", BI["expected_client14"], 14),
        ("candidate", hia["complete_source71"], 71),
        ("client14", I["final_client14"], 14)]
    expected_paths = {}
    for prefix, values, population in groups:
        require(type(values) is dict and len(values) == population, "whole physical source/client population")
        for name, pin in values.items():
            path = str(A.relative(repair / prefix, name))
            require(path not in expected_paths, "one complete output source path")
            expected_paths[path] = (pin, 32 << 20)
    for name in original["exact246_output_files"]:
        path = str(repair / "operator-baseline" / name)
        require(path not in expected_paths, "one complete original operator output")
        fact = report["complete_output_file_custody"][path]
        limit = (64 << 20) if name in ["REPORT.json"] + UI["report_roles"] else (32 << 20)
        expected_paths[path] = (fact["identity"], limit)
    for name in I["report_roles"]:
        expected_paths[str(repair / name)] = (pins[name], 64 << 20)
    require(len(expected_paths) == 505 and set(expected_paths) == set(report["complete_output_file_custody"]),
            "all505 complete original output observations before final REPORT")
    for path, (pin, limit) in expected_paths.items():
        fact = report["complete_output_file_custody"][path]
        require(fact["path"] == path
                and A.same(fact["identity"], {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}),
                "whole exact physical output identity")
        custody.read(Path(path), pin, limit)
        require(A.same(custody.files[path], fact), "all output bytes and nine fields independently reread")
    fixed = {str(root / pin["path"]): pin for pin in I["files"] + [W["core_input"]]}
    require(len(fixed) == 282 and set(fixed) == set(report["complete_fixed_input_custody"]),
            "all281 fixed SOURCE inputs plus complete input")
    for path, pin in fixed.items():
        custody.read(Path(path), pin, 1 << 20)
        require(A.same(custody.files[path], report["complete_fixed_input_custody"][path]),
                "whole fixed input bytes and all physical fields")
    expected_names = sorted([str(Path(path).relative_to(repair)) for path in expected_paths] + ["REPORT.json"])
    require(A.inventory(repair) == expected_names and len(expected_names) == 506,
            "whole506 output closure without extra or missing files")
    stdout = custody.read(scope / "apply-process/runner.stdout", limit=64 << 20)
    require(stdout == custody.read(scope / "read-process/runner.stdout", limit=64 << 20)
            and A.same(A.decode(stdout), dict(status="PASS_COMPLETE_OPERATOR_INPUTS_UNION_SOURCE_READBACK_ONLY",
                original_report=complete["fact"], complete_final_file_count=506, authority=A.AUTHORITY)),
            "independent new run/read processes bind the same entire original report")
    for field in ("original_metadata1438_and_five_family_guards_executed",
                  "entire_source71_and_Tensor_three_way_inverses",
                  "all_applicable_public_client_checks_executed_on_final14",
                  "original_independent_cold_and_numeric_workflows_unchanged",
                  "no_prior_numeric_qualification_transferred"):
        require(report[field] is True, "complete bounded qualification statement " + field)
    require(A.same(report["known_unresolved_semantics"], I["known_unresolved_semantics"]),
            "known original ordered behavior and pending new native validation remain explicit")
    custody.stable()
    return dict(schema="heptatorch.current-operator-inputs-union.source.complete-readback.v1",
        status="PASS_COMPLETE_OPERATOR_INPUTS_UNION_STOPPED_SOURCE_READBACK_ONLY",
        original_report=complete, complete_evidence_report_pins=pins,
        complete_original_operator_readback=original,
        exact506_output_files=expected_names, whole282_original_inputs_verified=True,
        complete_final_source71=hia["complete_source71"], complete_final_client14=I["final_client14"],
        complete_build_client14=joint["after_client14"], external_source_call_sites=22398,
        whole_source_inverses_verified=True, independent_run_and_read_processes_agree=True,
        strict_metadata_classifier_execution_total=1438, all14_original_limits_unchanged=True,
        actual_CPython_SOURCE=True, actual_HIA_compilation=False,
        actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
        physical_relocation_verification=False, full_PyTorch_qualification=False)


def read_cold(A, custody, S, R, root, scope, W, I):
    pin = W["cold_input"]
    J = A.decode(custody.read(root / pin["path"], pin, 2 << 20))
    require(A.same(J["source_input"], W["core_input"])
            and A.same(J["programs"]["apply"], W["core_program"])
            and A.same(J["programs"]["cold"], W["programs"]["cold"])
            and J["cold_count"] == 2 and J["processes_each"] == 54
            and J["products_each"] == 57 and J["external_source_call_sites"] == 22463
            and J["unchanged_object_count"] == 45
            and A.same(J["production_input"], W["production_input"])
            and A.same(J["programs"]["production"], W["programs"]["production"]),
            "same complete current union cold input")
    p = W["programs"]["cold"]
    Q = module(custody.read(root / p["path"], p, 1 << 20), root / p["path"], "union_complete_cold_reader")
    value = Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)
    require(value["status"] == "PASS_COMPLETE_STOPPED_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_TWO_COLD_ONLY"
            and value["actual_HIA_compilation"] is True
            and value["actual_native_application_executed"] is False and value["actual_Torch"] is False
            and value["numeric_qualification"] is False and value["full_PyTorch_qualification"] is False
            and value["all108_processes_stopped"] is True and value["all114_product_instances_read"] is True
            and value["all45_original_objects_exact_each"] is True and value["physical_relocations_each"] == 22463
            and value["known_GC_release_blocker_pending"] is True
            and value["experimental_GC_candidate"] is True
            and value["compatibility_qualification"] is False
            and value["complete86_source_outputs_whole_read"] is True
            and value["complete506_parent_outputs_whole_read"] is True
            and value["new_protocol_or_memory_tests_added"] is False,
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


def retain_production_originals(A, custody, root, scope, W):
    output = scope.parent / (scope.name + "-empty-page-source")
    result = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.source-retention.v1",
        source_output=str(output), original506_output=str(scope / "repair"),
        exact_new_source_input=W["production_input"], originals={},
        actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
        compatibility_qualification=False)
    for name, copied_name in (("REPORT.json", "experimental-source-REPORT.json"),
                               ("FAILURE.json", "experimental-source-FAILURE.json")):
        path = output / name
        if not path.exists():
            continue
        raw = custody.read(path, limit=64 << 20)
        value = A.decode(raw)
        require(A.encode(value) == raw, "entire original canonical experimental SOURCE JSON")
        original = dict(path=str(path), **A.identity(raw))
        target = scope / copied_name
        copied = A.put_complete_report(target, raw)
        require(custody.read(target, copied, 64 << 20) == raw
                and custody.read(path, original, 64 << 20) == raw,
                "whole SOURCE original retained without modifying its closed86 output")
        result["originals"][name] = dict(original=original, retained_copy=copied,
            complete_bytes_equal=True, original_status=value.get("status"))
        if name == "FAILURE.json":
            result["original_source_failure"] = dict(error_type=value.get("error_type"),
                error=value.get("error"), traceback=value.get("traceback"))
    result["originals_present"] = sorted(result["originals"])
    pin = A.put_complete_report(scope / "experimental-source-summary.json", A.encode(result))
    require(A.same(A.decode(custody.read(Path(pin["path"]), pin, 64 << 20)), result),
            "whole precise experimental SOURCE retention summary")
    return dict(report=pin, value=result)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, S, R, root, retained, scope, W, I, context, exe, compiled, syntax = bootstrap(args)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    require(A.same(A.decode(custody.read(scope / "current-job.json", context_pin)), context),
            "all and only actual ten public context fields retained")
    report = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.actual-source-and-cold.v1", status="RUNNING",
        actual_context=context, context_record=context_pin, complete_compiled_python=compiled,
        complete_prior_python_preflight=syntax, phases={}, phase_intents={},
        complete_same_job_SOURCE=False, complete_same_job_experimental_SOURCE=False,
        complete_same_job_two_cold=False, actual_CPython_SOURCE=True,
        experimental_GC_candidate=True, compatibility_qualification=False,
        experimental_behavior_changes=W["experimental_behavior_changes"],
        new_protocol_or_memory_tests_added=False,
        known_GC_release_blocker_pending=True, application_numeric_qualification_pending=True,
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
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["stage"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
                "--input-sha256", W["core_input"]["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
        report["phase_intents"]["apply"] = dict(argv=argv, seconds=2040,
                                                directory=str(scope / "apply-process"))
        report["phases"]["apply"] = run_phase(A, custody, S, R, W, root, argv,
                                               scope / "apply-process", 2040)
        report["complete_apply_stages"] = read_stage(A, custody, root, scope, W, "run", report["phases"]["apply"])
        read_argv = list(argv)
        require(read_argv[5] == "run", "one fixed producer mode")
        read_argv[5] = "read"
        report["phase_intents"]["read"] = dict(argv=read_argv, seconds=2040,
                                               directory=str(scope / "read-process"))
        report["phases"]["read"] = run_phase(A, custody, S, R, W, root, read_argv,
                                              scope / "read-process", 2040)
        report["complete_read_stages"] = read_stage(A, custody, root, scope, W, "read", report["phases"]["read"])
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
        report["complete_same_job_experimental_SOURCE"] = True
        require(set(report["phases"]) == set(report["phase_intents"]) == {"recovery", "apply", "read", "cold"},
                "only original recovery, staged SOURCE run/read and one bounded two-cold child were launched")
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
                and A.same(read_stage(A, custody, root, scope, W, "run", report["phases"]["apply"]),
                           report["complete_apply_stages"])
                and A.same(read_stage(A, custody, root, scope, W, "read", report["phases"]["read"]),
                           report["complete_read_stages"])
                and A.same(read_cold(A, custody, S, R, root, scope, W, I), cold),
                "whole stopped original86, compile closure, SOURCE and both complete cold readbacks repeat exactly")
        report["complete_stopped_SOURCE"] = A.put_complete_report(
            scope / "complete-stopped-source-readback.json",
            A.encode(dict(schema="heptatorch.current-operator-inputs-union.stopped-source.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_recovery=report["complete_original_recovery"],
                complete_phases={name: stopped_phases[name] for name in ("recovery", "apply", "read")},
                complete_prior_compile_report=syntax["report"],
                whole506_outputs_re_read=True, parent_reexecutes_HIA_model_controls=False,
                new_internal_stage_clock_mechanism=True, separate_original600_processes_claimed=False,
                each_stage_acceptance_limit_seconds=600, run_outer_limit_seconds=2040,
                read_outer_limit_seconds=2040, complete_apply_stages=report["complete_apply_stages"],
                complete_read_stages=report["complete_read_stages"],
                actual_CPython_SOURCE=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                physical_relocation_verification=False, full_PyTorch_qualification=False)))
        report["complete_stopped_SOURCE_and_cold"] = A.put_complete_report(
            scope / "complete-stopped-operator-inputs-two-cold.json",
            A.encode(dict(schema="heptatorch.operator-inputs-empty-page-reclaim.stopped-source-and-cold.v1",
                complete_source_readback=report["complete_source_readback"],
                complete_source_readback_identity=A.identity(A.encode(frozen)),
                complete_cold_readback=report["complete_cold_readback"],
                complete_cold_readback_identity=A.identity(A.encode(cold)),
                complete_phases=stopped_phases, exact_context_record=context_pin,
                complete_prior_compile_report=syntax["report"],
                complete_apply_stages=report["complete_apply_stages"],
                complete_read_stages=report["complete_read_stages"],
                all108_tool_processes_stopped=True, all114_product_instances_read=True,
                physical_relocations_each=22463, all45_original_objects_exact_each=True,
                all14_original_limits_unchanged=True, source_controls_recomputed_only_in_run_and_read=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=True,
                actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False, known_GC_release_blocker_pending=True,
                experimental_GC_candidate=True, compatibility_qualification=False,
                complete86_source_outputs_whole_read=True, complete506_parent_outputs_whole_read=True,
                experimental_behavior_changes=W["experimental_behavior_changes"],
                new_protocol_or_memory_tests_added=False)))
        report["complete_source_population"] = dict(
            recovered_source_files=70, recovered_client_modules=14, selected_original_recovery_files=86,
            preserved_operator_output_files=246, preserved_frozen_inputs_physical_files=169,
            final_source_files=71, final_public_client_modules=14,
            whole_physical_source_client_files=492, complete_output_files=506,
            new_complete_evidence_reports=5, preserved_operator_evidence_reports=7,
            strict_metadata_classifier_observations=1438, original_owner_controls=400,
            final_four_family_observations=1837, final_dtype_observations=558,
            final_clone_observations=277, final_backward_None_observations=108,
            final_inputs_observations=64, final_ordered_observations=12,
            original_inputs_mutations=6, additional_ordering_mutations=3,
            aggregate_functions=4230, aggregate_blocks=43415, aggregate_instructions=199420,
            external_source_call_sites=22398, unchanged_original_object_expectations=46,
            final_HIA_modules=53, application_numeric_qualification_pending=True)
        report["complete_experimental_source_population"] = dict(
            parent_complete_outputs=506, new_complete_outputs=86, source_files=71, client_modules=14,
            changed_functions=1, unchanged_functions=4229, changed_source_files=3,
            unchanged_source_files=68, modules=53, unchanged_source_units=52,
            aggregate_functions=4230, aggregate_blocks=43453, aggregate_instructions=199759,
            external_source_call_sites=22463, unchanged_original_object_expectations=45,
            production_run_seconds=600, production_read_seconds=600,
            original_cold_outer_seconds=2040, maximum_nested_child_seconds=1860,
            actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
            compatibility_qualification=False)
        report["complete_same_job_SOURCE"] = True
        report["complete_same_job_two_cold"] = True
        report["physical_relocation_verification"] = True
        report["observed_union_images"] = cold["observed_images"]
        report["status"] = "PASS_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_AND_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_AND_COLD_PRESERVED",
                      complete_same_job_two_cold=False, physical_relocation_verification=False,
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if (scope / "cold/REPORT.json").is_file():
            try:
                partial = R.read_json(A, custody, scope / "cold/REPORT.json", 64 << 20)
                require(partial["value"]["schema"] ==
                            "heptatorch.operator-inputs-empty-page-reclaim.two-cold.v1",
                        "whole cold failure is from the exact new cold producer")
                report["failed_cold_original_report"] = partial["fact"]
                report["failed_cold_original_error"] = partial["value"].get("error")
                report["failed_cold_original_production_failure"] = partial["value"].get("original_production_failure")
                report["failed_cold_original_retention_error"] = partial["value"].get("retention_error")
                observed = partial["value"]["actual_HIA_compilation"]
                require(observed is None or type(observed) is bool, "exact cold observation tri-state")
                report["actual_HIA_compilation"] = observed
            except BaseException as retained_error:
                report["failed_cold_read_error"] = dict(type=type(retained_error).__name__,
                    message=str(retained_error), traceback=traceback.format_exc())
    finally:
        try:
            report["complete_experimental_source_originals"] = retain_production_originals(
                A, custody, root, scope, W)
        except BaseException as error:
            report["experimental_source_retention_error"] = dict(
                type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            report["status"] = "FAIL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_RETENTION"
            report["complete_same_job_two_cold"] = False
            report["physical_relocation_verification"] = False
            exit_code = 1
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_SOURCE_AND_COLD_CUSTODY_PRESERVED"
            report["complete_same_job_SOURCE"] = False
            report["complete_same_job_two_cold"] = False
            report["physical_relocation_verification"] = False
            exit_code = 1
        pin = A.put_complete_report(scope / "workflow-report.json", A.encode(report))
        cold_summary = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.cold-evidence-summary.v1",
            status=report["status"], complete_workflow_report=pin,
            complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
            complete_same_job_two_cold=report["complete_same_job_two_cold"],
            actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_native_application_executed=False, actual_Torch=False,
            native_numeric_qualification=False, full_PyTorch_qualification=False,
            fixed_runtime=W["production_gate"]["runtime"],
            fixed_runtime_counts=W["production_gate"]["runtime_counts"],
            original_parent_runtime=I["final_runtime"], original_parent_runtime_counts=I["runtime_counts"],
            observed_union_images=report.get("observed_union_images"),
            verified_tool_processes=108 if report["complete_same_job_two_cold"] else None,
            verified_whole_product_instances=114 if report["complete_same_job_two_cold"] else None,
            physical_relocations_each=22463 if report["complete_same_job_two_cold"] else None,
            unchanged_original_objects_each=45 if report["complete_same_job_two_cold"] else None,
            all14_original_limits_unchanged=True, original_single_phase_deadlines_unchanged=True,
            complete_supervised_envelope_seconds=8160, known_GC_release_blocker_pending=True,
            source_report=report.get("complete_source_readback"),
            cold_report=report.get("complete_cold_readback"),
            failure=report.get("primary"), retention_error=report.get("retention_error"),
            failed_cold_original_report=report.get("failed_cold_original_report"),
            failed_cold_original_error=report.get("failed_cold_original_error"),
            failed_cold_original_production_failure=report.get("failed_cold_original_production_failure"),
            complete_experimental_source_originals=report.get("complete_experimental_source_originals"),
            experimental_source_retention_error=report.get("experimental_source_retention_error"),
            experimental_GC_candidate=True, compatibility_qualification=False,
            new_protocol_or_memory_tests_added=False,
            experimental_behavior_changes=W["experimental_behavior_changes"])
        A.put_complete_report(scope / "cold-qualification-summary.json", A.encode(cold_summary))
        summary = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.cold-summary.v1", status=report["status"],
                       report=pin, primary=report.get("primary"), retention_error=report.get("retention_error"),
                       complete_source_population=report.get("complete_source_population"),
                       complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
                       complete_same_job_two_cold=report["complete_same_job_two_cold"],
                       observed_union_images=report.get("observed_union_images"),
                       actual_CPython_SOURCE=True, actual_HIA_compilation=report["actual_HIA_compilation"],
                       actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False,
                       physical_relocation_verification=report["physical_relocation_verification"],
                       full_PyTorch_qualification=False, known_GC_release_blocker_pending=True,
                       all14_original_limits_unchanged=True,
                       complete_experimental_source_population=report.get("complete_experimental_source_population"),
                       complete_same_job_experimental_SOURCE=report["complete_same_job_experimental_SOURCE"],
                       experimental_GC_candidate=True, compatibility_qualification=False,
                       experimental_source_retention_error=report.get("experimental_source_retention_error"),
                       new_protocol_or_memory_tests_added=False)
        A.put_complete_report(scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
