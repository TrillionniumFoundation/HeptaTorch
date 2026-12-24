#!/usr/bin/env python3
"""Require fresh whole canonical SOURCE and the independently authorized common build.

This boundary grants permission to attempt the original finite suite. It never
asserts a Runtime, Owner, numerical or full PyTorch qualification.
"""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/"
INPUT_PATH = PREFIX + "native-execution-input.json"
CONTEXT_SCHEMA = "heptatorch.public-logical.current-native-context.v1"
INPUT_SCHEMA = "heptatorch.public-logical.current-native-execution-input.v1"
HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
FIXED = json.loads(r'''{"common_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/fixture-input.json","blob_sha":"419b907a996a2b43577257c503d9f85068853094","bytes":327841,"sha256":"b64e270faa2b7a8ccef115f4b9588823ed2b16e6bc657ae276e925252925a52e"},"common_build":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/build.py","blob_sha":"f2f170da2b7ab3d700ef95167012029c04063aaa","bytes":23561,"sha256":"eca1bbd5f433c15bfda04646726dbd974c7f2b6406de1d0782632864d3b01058"},"common_gate":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/gate.py","blob_sha":"795ad87ab6636c9b158a3ff0dc85ffdc4c898964","bytes":18520,"sha256":"74417a3d58d69a50137ba93e60e72194cb13fe8e9cd0b1cf03311f483fb36950"},"common_source_guard":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/require_build_source.py","blob_sha":"4931c55bc3546f2ad94303abfbf5fe8a387167c1","bytes":37891,"sha256":"d08eee55a6a3e991df9574c2ddbc5ad52036f47811fa7be9b669d1300621fa46"},"common_admission_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/admission-input.json","blob_sha":"29afbab19b44729a9d302ad9115c9636eb20e9f7","bytes":278427,"sha256":"be7fa8fde5c1099d3f7a276820c9cdc3167838f7e7b6bc57b4fd96a29f3dba79"},"native_custody":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_finite_driver":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/driver.py","blob_sha":"fbf4d4b3625c09ed2d82b8c893d86d1896832ca1","bytes":56418,"sha256":"37f7addc15b2b5c73f4c09fdb92dff2e8b7b6f1a76df1bef605a97a062a27ab1"},"original_finite_binding":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/binding_contract.py","blob_sha":"d95d64ea43e8a04eb3193202f43403d5cafb60e0","bytes":6107,"sha256":"885603fa5317977515d4c2d2370803b67af5c3f60e47c53061ad2f98116da49b"}}''')
SOURCE_REPORT_LIMIT = 16777216
BUILD_REPORT_LIMIT = 67108864
STREAM_LIMIT = 67108864

def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)



def pin_identity(pin):
    return {name: pin[name] for name in ("blob_sha", "bytes", "sha256")}


def checked_pin(pin, path=None):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"] > 0
         and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None
         and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None,
         "one complete nonempty execution input pin")
    relative = Path(pin["path"])
    need(not relative.is_absolute() and relative.as_posix() == pin["path"]
         and all(part not in ("", ".", "..") for part in relative.parts)
         and (path is None or pin["path"] == path), "exact declared execution input path")
    return pin


def load_module(root, pin, name, inputs):
    raw = inputs.read(pin)
    module = types.ModuleType(name)
    module.__file__ = str(root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def require_shape(context):
    if type(context) is not dict or set(context) != {"schema", "execution_input"}:
        raise RuntimeError(HELD_REASON)
    if context["schema"] != CONTEXT_SCHEMA:
        raise RuntimeError(HELD_REASON)
    return checked_pin(context["execution_input"], INPUT_PATH)


def environment_context(reference_only=False):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and type(reference_only) is bool and sys.flags.isolated == 1
         and sys.flags.no_site == (0 if reference_only else 1)
         and sys.dont_write_bytecode and not sys.flags.optimize and __debug__,
         "actual isolated unoptimized CPython3.12 Linux x86_64")
    expected = {"GITHUB_ACTIONS": "true",
                "GITHUB_REPOSITORY": "TrillionniumFoundation/HeptaTorch",
                "GITHUB_REF": "refs/heads/hia/continuation-20261215",
                "GITHUB_WORKFLOW": "Unified4005 F64 MSE scalar view44 native",
                "GITHUB_JOB": "native"}
    need(all(os.environ.get(key) == value for key, value in expected.items()),
         "exact common native job environment")
    for key, pattern in (("GITHUB_SHA", r"[0-9a-f]{40}"),
                         ("GITHUB_RUN_ID", r"[1-9][0-9]*"),
                         ("GITHUB_RUN_ATTEMPT", r"[1-9][0-9]*")):
        need(type(os.environ.get(key)) is str
             and re.fullmatch(pattern, os.environ[key]) is not None, "fixed current job field " + key)
    workspace, temporary = Path(os.environ["GITHUB_WORKSPACE"]), Path(os.environ["RUNNER_TEMP"])
    need(workspace.is_absolute() and temporary.is_absolute()
         and workspace.resolve(strict=True) == workspace and temporary.resolve(strict=True) == temporary
         and workspace.is_dir() and temporary.is_dir(), "canonical actual workspace and runner temp")
    run, attempt, head = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"], os.environ["GITHUB_SHA"]
    roots = {name: workspace / relative for name, relative in (
        ("canonical", ".canonical-source"), ("native", ".native-active"), ("common_source", ".frontend"))}
    heads = {}
    for name, root in roots.items():
        need(root.is_dir() and root.resolve(strict=True) == root and not root.is_symlink()
             and (root / ".git").is_dir() and not (root / ".git").is_symlink(),
             "complete separate actual checkout " + name)
        raw, fact = whole(root / ".git/HEAD", limit=128)
        need(raw == (head + "\n").encode("ascii"), "same exact detached current head " + name)
        heads[name] = fact
    scope = temporary / ("heptatorch-logical-canonical-native-source-" + run + "-" + attempt)
    build_scope = temporary / ("hia-logical-tracked-common-build-" + run + "-" + attempt)
    baseline_scope = roots["native"] / "build/unified4005-scalar-native" / (run + "-" + attempt)
    for path in (scope, build_scope, baseline_scope):
        need(path.resolve(strict=True) == path and path.is_dir() and not path.is_symlink(),
             "exact current execution directory")
    need(os.environ.get("HIA_CANONICAL_NATIVE_SOURCE_DIR") == str(scope)
         and os.environ.get("UNION_SCOPE") == str(build_scope)
         and os.environ.get("MSE4005_SCOPE") == str(baseline_scope),
         "all explicit job SOURCE and build paths agree")
    return dict(repository=expected["GITHUB_REPOSITORY"], ref=expected["GITHUB_REF"],
        workflow=expected["GITHUB_WORKFLOW"], job=expected["GITHUB_JOB"],
        head=head, run_id=run, attempt=attempt, workspace=str(workspace), runner_temp=str(temporary),
        reference_child_only=reference_only,
        roots={key: str(value) for key, value in roots.items()}, complete_detached_heads=heads,
        source_directory=str(scope), build_scope=str(build_scope), baseline_scope=str(baseline_scope))


def execution_input(context, ctx):
    pin = require_shape(context)
    roots = {key: Path(value) for key, value in ctx["roots"].items()}
    raw, fact = whole(roots["canonical"] / pin["path"], pin, 1048576)
    value = decode(raw)
    for root in roots.values():
        other, unused = whole(root / pin["path"], pin, 1048576)
        need(other == raw, "one complete same-commit native execution declaration")
    need(set(value) == {"schema", "status", "prefix", "activation_guard", "canonical_fixture",
                       "canonical_wrapper_input", "canonical_execution_contract", "source_contract",
                       "common_fixture", "common_build", "common_gate", "common_source_guard",
                       "common_admission_input", "composition", "numeric_driver", "numeric_source_input",
                       "numeric_fixtures", "original_limits", "default_native_admission",
                       "same_job_SOURCE_required", "old_image_qualification_transferred",
                       "numerical_qualification", "full_PyTorch_qualification"}
         and value["schema"] == INPUT_SCHEMA and value["prefix"] == PREFIX
         and value["status"] == "PENDING_ACTUAL_FINAL_SOURCE_BUILD_AND_FINITE_SUITE"
         and value["default_native_admission"] is None
         and value["same_job_SOURCE_required"] is True
         and value["old_image_qualification_transferred"] is value["numerical_qualification"] is
             value["full_PyTorch_qualification"] is False,
         "explicit complete current execution contract without preclaimed qualification")
    for key in ("common_fixture", "common_build", "common_gate", "common_source_guard", "common_admission_input"):
        need(value[key] == FIXED[key], "exact reviewed common build dependency " + key)
    for key, suffix in (("activation_guard", "activation_guard.py"), ("canonical_fixture", "fixture-input.json"),
                        ("canonical_execution_contract", "source-execution-contract.json"),
                        ("source_contract", "source-control-contract.json")):
        checked_pin(value[key], PREFIX + suffix)
    need(whole(Path(__file__).absolute(), value["activation_guard"])[0] ==
         whole(roots["canonical"] / value["activation_guard"]["path"], value["activation_guard"])[0],
         "this whole activation guard equals its canonical declared body")
    need(value["original_limits"] == dict(cold_builds=2, objects_per_cold=64, cold_processes=130,
        owner_probe_processes=2, main_relocations=31889, probe_relocations=31896,
        strict_relocation_upper_bound=32768, maximum_stack_path_bytes=8384512,
        required_stack_upper_bound=8388608, reserved_stack_bytes=4096,
        finite_collectors=8, finite_reference_comparisons=1680, finite_cold_comparisons=840,
        finite_native_children=16, finite_reference_children=8, finite_child_seconds=600,
        canonical_SOURCE_seconds=600, kill_after_seconds=30, console_limit_bytes=2097152),
        "all original finite, Owner, relocation, stack and supervision limits")
    return value, raw, fact


def current_composition(I, fixture_pin, binding):
    value = dict(schema="heptatorch.public-logical.complete-finite-composition.v1",
        status="ADMITTED_SOURCE_AND_BUILD_ONLY_PENDING_THIS_FINITE_SUITE",
        profile=I["profile_contract"]["runtime_profile"],
        admission_schema=I["profile_contract"]["admission_schema"],
        source_report_schema="heptatorch.public-logical.canonical-admission-source.v1",
        source_report_status="PASS_ACTUAL_COMPLETE_LOGICAL_CANONICAL_SOURCE_ONLY",
        canonical_fixture=fixture_pin, runtime=I["programs"]["runtime_candidate"],
        initializer=I["programs"]["initializer"], functional=I["programs"]["logical_reductions"],
        component=I["runtime_loading_component"], common_build_fixture=I["common_build_fixture"],
        owner_source=I["owner_source"], owner_component=I["owner_component"],
        complete_core_unit_inputs=I["complete_core_unit_inputs"],
        logical_frontend_component=I["logical_frontend_component"],
        floating_owner_ancestor=I["floating_owner_ancestor"],
        tracked_metadata_source=I["tracked_metadata_source"],
        tracked_refusal_whole_call_scope=I["whole_public_refusal_owner_scope"],
        source_control_contract=I["source_control_contract"],
        staging_contract=dict(original_roles=26, additional_roles=4,
                              logical_module_filename="logical_reductions.py"),
        numerical_qualification_transferred=False)
    return binding.require_composition(value)


def canonical_source(config, ctx, inputs):
    root, scope = Path(ctx["roots"]["canonical"]), Path(ctx["source_directory"])
    fixture_raw = inputs.read(config["canonical_fixture"])
    I = decode(fixture_raw)
    need(I["current_native_activation"] == config["activation_guard"]
         and I["common_build_fixture"] == config["common_fixture"]
         and I["native_build_programs"]["build"] == config["common_build"]
         and I["native_build_programs"]["gate"] == config["common_gate"],
         "exact current canonical/source/build program composition")
    registry = {pin["path"]: pin for pin in I["files"]}
    need(len(registry) == len(I["files"]), "one complete canonical source pin per path")
    def read(pin):
        need(registry.get(pin["path"]) == pin, "exact current canonical declared input")
        return inputs.read(pin)
    for pin in I["files"]:
        read(pin)
    S = load_module(root, I["programs"]["source_controls"], "actual_final_canonical_source_validator", inputs)
    W = decode(inputs.read(config["canonical_wrapper_input"]))
    need(W["fixture"] == config["canonical_fixture"]
         and W["execution_contract"] == config["canonical_execution_contract"]
         and W["programs"]["source_controls"] == I["programs"]["source_controls"],
         "whole executable SOURCE wrapper binds this exact final Runtime fixture")
    G = load_module(root, W["programs"]["source_gate"], "actual_final_canonical_stopped_gate", inputs)
    component = decode(read(I["runtime_loading_component"]))
    source_raw, source_fact = whole(scope / "source-report.json", limit=SOURCE_REPORT_LIMIT)
    report = decode(source_raw)
    fixture_fact = whole(root / config["canonical_fixture"]["path"], config["canonical_fixture"])[1]
    def wrapper_read(pin):
        raw = inputs.read(pin)
        return raw, whole(root / pin["path"], pin)[1]
    S.validate_complete_report(report, I, read, scope)
    G.validate_report(report, W, I, component, root, fixture_fact, S, wrapper_read, scope)
    protocol_raw, protocol_fact = whole(scope / "source-consumer-protocol-report.json", limit=SOURCE_REPORT_LIMIT)
    protocol = decode(protocol_raw)
    G.validate_protocol(protocol, W, I, report, source_fact, S, wrapper_read)
    exit_raw, exit_fact = whole(scope / "source-exit.json", limit=1048576)
    G.validate_exit(decode(exit_raw))
    gate_exit_raw, gate_exit_fact = whole(scope / "gate-exit.json", limit=1048576)
    gate_exit = decode(gate_exit_raw)
    need(gate_exit["schema"] == "heptatorch.public-logical.canonical-admission-source-gate-exit.v1"
         and type(gate_exit["exit_code"]) is int and gate_exit["exit_code"] == 0
         and type(gate_exit["pin_exit_code"]) is int and gate_exit["pin_exit_code"] == 0
         and gate_exit["source_only"] is True and gate_exit["actual_native"] is gate_exit["actual_Torch"] is False
         and gate_exit["child_seconds"] == 120 and gate_exit["kill_after_seconds"] == 30,
         "actual complete stopped postgate exit")
    post_raw, post_fact = whole(scope / "source-gate.json", limit=SOURCE_REPORT_LIMIT)
    post = decode(post_raw)
    need(post["status"] == "PASS_ACTUAL_COMPLETE_CANONICAL_ADMISSION_SOURCE_WORKFLOW"
         and post["fixture"] == config["canonical_fixture"]
         and post["source_program"] == I["programs"]["source_controls"]
         and post["current_source_gate"] == W["programs"]["source_gate"]
         and post["complete_original_report"] == source_fact
         and post["complete_original_consumer_protocol"] == protocol_fact
         and post["original_source_exit"] == exit_fact
         and post["source_head"] == ctx["head"] and post["source_run"] == ctx["run_id"]
         and post["source_attempt"] == ctx["attempt"] and post["repository"] == str(root)
         and post["actual_CPython"] is post["source_only"] is True
         and post["error"] is None
         and post["gate_rejection_control_count"] == len(post["complete_gate_rejection_controls"]) == 13
         and all(row["status"] == "PASS" for row in post["complete_gate_rejection_controls"]),
         "complete same-job final postgate and all13 actual rejection controls")
    for name in ("actual_native", "actual_Torch", "actual_HIA_compiler", "native_admission_granted",
                 "old_qualification_transferred", "full_PyTorch_qualification"):
        need(post[name] is False, "postgate cannot transfer qualification " + name)
    for path, row in report["complete_inputs_after"].items():
        pin = row["pin"]
        need(path == str(root / pin["path"]) and S.whole(Path(path), pin)[1] == row["fact"],
             "complete same-job final source physical fact")
    streams = {}
    for name in ("source.stdout", "source.stderr"):
        unused, fact = whole(scope / name, limit=STREAM_LIMIT)
        need(fact == post["complete_original_stdout_stderr"][name], "whole actual SOURCE stream unchanged")
        streams[name] = fact
    for name, original in (("source-report.json", source_fact),
                           ("source-consumer-protocol-report.json", protocol_fact),
                           ("source-exit.json", exit_fact), ("gate-exit.json", gate_exit_fact),
                           ("source-gate.json", post_fact)):
        need(whole(scope / name, limit=SOURCE_REPORT_LIMIT)[1] == original,
             "all whole SOURCE reports and exits unchanged through complete validation")
    return I, dict(fixture=config["canonical_fixture"], complete_original_report=source_fact,
        complete_original_consumer_protocol=protocol_fact, complete_original_postgate=post_fact,
        original_source_exit=exit_fact, original_gate_exit=gate_exit_fact, complete_streams=streams,
        complete_source_inputs=len(I["files"]), complete_Python=I["complete_fixed_Python_file_count"],
        actual_methods=322, complete_package_file_counts=[26, 27, 30], source_only=True,
        exact_final_source=True, source_qualification_transferred=False)


def actual_common_build(config, ctx, canonical_inputs):
    root = Path(ctx["roots"]["native"])
    build_scope, baseline_scope = Path(ctx["build_scope"]), Path(ctx["baseline_scope"])
    native_inputs = Inputs(root)
    common_raw = native_inputs.read(FIXED["native_custody"])
    C = types.ModuleType("canonical_native_original_custody")
    C.__file__ = str(root / FIXED["native_custody"]["path"])
    exec(compile(common_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
    inputs = C.Inputs()
    fixture_raw = native_inputs.read(FIXED["common_fixture"])
    I = decode(fixture_raw)
    builder = load_module(root, FIXED["common_build"], "current_common_native_builder", native_inputs)
    authorization = builder.bind_current_build_authorization(I, fixture_raw, inputs)
    gate = load_module(root, FIXED["common_gate"], "current_complete_common_build_gate", native_inputs)
    report_path = build_scope / "native/build-gate/report.json"
    outer_raw, outer_fact = whole(report_path, limit=BUILD_REPORT_LIMIT)
    outer = decode(outer_raw)
    need(outer["schema"] == "heptatorch.public-logical-reductions.tracked-common.complete-supervised-build.v1"
         and outer["status"] == "PASS_LOGICAL_TRACKED_COMMON_OWNER_SUPERVISED_BUILD"
         and outer["phase"] == "build" and outer["fixture_sha256"] == FIXED["common_fixture"]["sha256"]
         and outer["own_pin"] == FIXED["common_gate"] and outer["primary_present"] is False
         and outer["complete_retention_errors"] == []
         and outer["complete_source_inputs_after"] == outer["source_inputs"]
         and outer["actual_native_build_tools"] is True
         and outer["actual_native"] is outer["actual_Torch"] is outer["numeric_qualification"] is
             outer["full_PyTorch_qualification"] is outer["candidate_application_executed"] is
             outer["native_fixture_qualification_granted"] is False
         and outer["current_build_source_authorization"] == authorization,
         "actual whole independently supervised current two-cold common build")
    native_contract = I["base_native"]
    active_raw, active_fact = whole(root / native_contract["path"])
    original_raw, original_fact = whole(build_scope / "original-native-contract.json", native_contract)
    need(identity(original_raw) == pin_identity(native_contract), "complete original inactive native contract")
    active_sha = identity(active_raw)["sha256"]
    expected_argv = [str(Path(sys._base_executable).resolve(strict=True)), "-I", "-S", "-B",
                     str(root / FIXED["common_build"]["path"]),
                     "--fixture-sha256", FIXED["common_fixture"]["sha256"],
                     "--active-native-sha256", active_sha,
                     "--base-source", str(baseline_scope / "prepared-source"),
                     "--source", str(build_scope / "candidate-source"),
                     "--compiler", str(baseline_scope / "toolchain/bootstrap/hepta-stack-budget/native/stack-module-compiler"),
                     "--session-linker", str(baseline_scope / "toolchain/session/generator-session-linker-image16"),
                     "--runtime-linker", str(baseline_scope / "toolchain/runtime/stack-linker-runtime-image16"),
                     "--runtime-tool-report", str(baseline_scope / "toolchain/runtime/build.json"),
                     "--output", str(build_scope / "native/build")]
    need(outer["argv"] == expected_argv, "every actual supervised common build argument")
    terminal = {}
    actual = gate.bind_terminal(build_scope / "native/build-gate/process", None, expected_argv, terminal)
    need(actual == outer["complete_supervised_terminal"], "whole original supervisor and streams unchanged")
    gate.require_success(actual["complete_original_receipt"], expected_argv, 1800)
    result = gate.validate_build_directory(build_scope / "native/build", pin_identity(FIXED["common_fixture"]), outer)
    need(result["current_build_source_authorization"] == authorization
         and outer["complete_child_report"] == dict(fact=outer["complete_build_input"]["fact"], value=result),
         "whole child result, both cold readbacks and current SOURCE authorization")
    for row in outer["source_inputs"]:
        need(gate.physical(Path(row["path"]))[1] == row, "whole original common gate input physical identity")
    need(builder.bind_current_build_authorization(I, fixture_raw, inputs) == authorization
         and whole(report_path, limit=BUILD_REPORT_LIMIT) == (outer_raw, outer_fact),
         "actual common authorization and complete build gate unchanged after independent readback")
    native_inputs.recheck()
    inputs.recheck()
    return dict(authorization=authorization, complete_outer_gate=outer_fact,
        complete_child_result=outer["complete_build_input"]["fact"],
        complete_original_supervised_terminal=actual,
        cold_builds=2, objects_per_cold=64, compiler_linker_processes=130, owner_probe_processes=2,
        build_root=str(build_scope / "native"), source=str(build_scope / "candidate-source"),
        base_source=str(baseline_scope / "prepared-source"), native_repository=str(root),
        original_native_contract=original_fact, active_native_contract=active_fact,
        active_native_sha256=active_sha, actual_native_application=False,
        numerical_qualification=False, full_PyTorch_qualification=False,
        complete_native_binding_inputs=native_inputs.recheck(),
        complete_native_authorization_inputs=inputs.recheck())


def require_current_native_context(context=None, *, reference_only=False):
    require_shape(context)
    ctx = environment_context(reference_only)
    config, input_raw, input_fact = execution_input(context, ctx)
    root = Path(ctx["roots"]["canonical"])
    inputs = Inputs(root)
    need(inputs.read(context["execution_input"]) == input_raw, "one unchanged execution input")
    I, source = canonical_source(config, ctx, inputs)
    binding = load_module(root, FIXED["original_finite_binding"], "original_complete_finite_binding", inputs)
    composition = current_composition(I, config["canonical_fixture"], binding)
    need(composition == config["composition"] and binding.ADMITTED_COMPOSITION is None,
         "explicit current composition with the original static default still unadmitted")
    build = actual_common_build(config, ctx, inputs)
    complete = inputs.recheck()
    need(environment_context(reference_only) == ctx and execution_input(context, ctx)[1:] == (input_raw, input_fact),
         "all current context, input, source and physical facts remain unchanged")
    return dict(schema="heptatorch.public-logical.current-native-prerequisite.v1",
        status="PASS_CURRENT_CANONICAL_SOURCE_AND_COMMON_BUILD_PENDING_FINITE_SUITE",
        context=ctx, execution_input=input_fact, canonical_source=source, current_common_build=build,
        composition=composition, complete_current_inputs=complete,
        canonical_fixture=config["canonical_fixture"], current_final_programs=I["programs"],
        runtime_permission_requires_original_full_native_admission=True,
        reference_child_only=reference_only,
        actual_Runtime_constructed=False, actual_native_Owner_constructed=False,
        actual_native_application=False, actual_Torch=False, numerical_qualification=False,
        old_image_qualification_transferred=False, full_PyTorch_qualification=False)


def source_shape_controls():
    """Execute the real closed-context refusals without admitting a SOURCE fixture."""
    rows = []
    def reject(name, function, expected):
        try:
            function()
        except expected as error:
            rows.append(dict(name=name, status="PASS",
                             error=dict(type=type(error).__name__, message=str(error)),
                             actual_file_IO=False, actual_native=False))
        else:
            raise ValueError("current native context rejection did not execute: " + name)
    for name, value in (("missing", None), ("boolean", True), ("list", []),
                        ("empty", {}), ("extra", {"schema": CONTEXT_SCHEMA, "execution_input": {}, "accepted": True}),
                        ("wrong-schema", {"schema": "historical", "execution_input": {}})):
        reject("native-context-" + name, lambda value=value: require_shape(value), RuntimeError)
    good = dict(path=INPUT_PATH, blob_sha="a" * 40, bytes=1, sha256="b" * 64)
    changes = (("wrong-path", {"path": PREFIX + "unrelated.json"}),
               ("absolute-path", {"path": "/" + INPUT_PATH}),
               ("zero-bytes", {"bytes": 0}), ("boolean-bytes", {"bytes": True}),
               ("short-git-identity", {"blob_sha": "a" * 39}),
               ("short-sha256", {"sha256": "b" * 63}))
    for name, change in changes:
        pin = dict(good)
        pin.update(change)
        reject("native-context-" + name,
               lambda pin=pin: require_shape(dict(schema=CONTEXT_SCHEMA, execution_input=pin)), ValueError)
    need(len(rows) == 12, "all twelve actual current context-shape rejections")
    return rows
