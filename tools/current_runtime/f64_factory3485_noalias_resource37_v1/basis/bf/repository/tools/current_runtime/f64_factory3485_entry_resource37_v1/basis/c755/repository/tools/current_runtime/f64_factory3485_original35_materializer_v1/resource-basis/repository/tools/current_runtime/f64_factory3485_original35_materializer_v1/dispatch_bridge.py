"""Bind the actual dispatcher before inspecting its separately retained hook.

This module never supplies a retained body in place of the executing root.  It
executes all twelve fixed source-domain proofs, then records the root and the
retained body independently.  Cold, reference, Owner and numerical admission
remain obligations of their original readers.
"""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
RELATIVE = "tools/current_runtime/f64_factory3485_original35_materializer_v1"
SOURCE = "8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
DOMAIN = "2c38203e9a4b382d30731bc6d9dddc1635728ce8a8b10a11986df77c5a8086b3"
BASIS_PINS = "7886f56ba8ec7913184503dbf0bf1942a2aee7ddb2478f0f70f40009f2091e5b"
DOMAIN_RELATIVE = "tools/current_runtime/f64_factory3485_final_command_domain_v1/command_domain.py"
DOMAINS = (
    "retained_whole_body_inverses", "actual_outer_command_prefixes",
    "actual_family_tail", "actual_frame_family_induction", "actual_entry",
    "actual_lookup_original_domain", "actual_command_argument",
    "original_actual_predicate_delegations", "original_actual_to_command_delegations",
    "original_actual_logical_dispatch", "original_actual_owner_offset",
    "original_actual_resource_binary",
)


def need(ok, message):
    if not ok:
        raise ValueError("final3485 materializer dispatch bridge: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "one regular physical source: " + str(path))
    raw = path.read_bytes() if bind is None else bind(path, expected)
    need(type(raw) is bytes and (expected is None or sha(raw) == expected),
         "complete source bytes: " + str(path))
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields)
         and len(raw) == after.st_size, "physical source unchanged while reading")
    return raw


def load(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "entire source unchanged through import")
    return value


def basis(name, bind=None):
    pins = json.loads(read(HERE / "basis-pins.json", BASIS_PINS, bind))
    relative = "basis/" + name
    need(relative in pins, "declared complete original dependency")
    raw = read(HERE / relative, pins[relative]["sha256"], bind)
    need(len(raw) == pins[relative]["bytes"], "complete original dependency length")
    return raw


def domain(bind=None):
    path = HERE.parents[2] / DOMAIN_RELATIVE
    raw = read(path, DOMAIN, bind)
    return load(path, raw, "_original35_final3485_complete_dispatch")


def source_paths():
    pins = json.loads(read(HERE / "basis-pins.json", BASIS_PINS))
    implementation = domain()
    paths = [Path(__file__).resolve(), HERE / "basis-pins.json",
             *[HERE / relative for relative in pins], *implementation.source_paths()]
    need(len(paths) == len(set(paths)) == 34, "all34 distinct complete dispatch/generator sources")
    return paths


def bind_dependencies(bind=None):
    return {str(p): identity(read(p, bind=bind)) for p in source_paths()}


def inspect_retained_hook(source, canonical, proof):
    need(identity(source) == dict(bytes=11582508, sha256=SOURCE)
         and identity(canonical) == dict(bytes=2664217, sha256=CANONICAL),
         "both whole source images, never a supplied function dictionary")
    need(proof["status"] == "PASS_TWELVE_CONDITIONAL_ORIGINAL_COMMAND_SOURCE_DOMAINS"
         and proof["actual_source"] == identity(source)
         and proof["canonical_source"] == identity(canonical)
         and proof["actual_functions"] == 3485 and proof["canonical_functions"] == 800
         and proof["complete_domains"] == 12 and set(proof["domains"]) == set(DOMAINS),
         "all twelve actual-root proofs name these exact complete inputs")
    need(proof["original_opcode_interval"] == [0, 119]
         and proof["original_dtypes"] == [0, 1, 2, 3]
         and proof["original_rank_interval"] == [0, 4]
         and proof["original_frame_families"] == [0, 217, 220]
         and proof["original_live_Owner_memory_and_request_domain_conditions_remain_required"] is True,
         "no weakening or expansion of the proved original command domain")
    need(all(proof[k] is False for k in ("native_executed", "Torch_executed", "compiler_executed",
         "original33_source_gates_passed", "full_original35_qualified",
         "numerical_qualification_transferred", "whole_pytorch_rewrite_complete")),
         "source proofs grant no physical or numerical qualification")
    original = load(HERE / "basis/command_routes.py", basis("command_routes.py"),
                    "_original35_complete_original_route_parser")
    actual, old = original.functions(source), original.functions(canonical)
    retained_name = "softmin_protocol_previous_command"
    need(len(actual) == 3485 and len(old) == 800 and retained_name in actual
         and actual["command"] != actual[retained_name], "real root and retained function are distinct")
    pattern = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    root_hits = re.findall(pattern, actual["command"])
    retained_hits = re.findall(pattern, actual[retained_name])
    need(root_hits == [] and len(retained_hits) == 1,
         "the historical v494 site belongs only to the separately proven retained function")
    target = retained_hits[0].decode()
    need(target == "native_parameterized_elu_unary" and target in actual,
         "one actual five-argument retained unary target")
    return dict(actual_root=dict(name="command", **identity(actual["command"])),
        actual_entry=dict(name="entry", **identity(actual["entry"])),
        retained=dict(name=retained_name, **identity(actual[retained_name])),
        target=dict(name=target, **identity(actual[target])),
        arguments=["v467", "v469", "v470", "v474", "v475"], result="v494",
        actual_root_historical_pattern_matches=0, retained_pattern_matches=1,
        original_opcode_domain=[0, 119], original_nonunary_proof_excludes_opcode=3,
        target_unary_numeric_semantics_qualified=False,
        actual_root_and_retained_subjects_separate=True,
        historical_body_substituted_for_actual_root=False,
        source_only=True, native_executed=False, full_original35_qualified=False)


def prove(source, canonical, bind=None):
    before = bind_dependencies(bind)
    implementation = domain(bind)
    proof = implementation.prove(source, canonical)
    hook = inspect_retained_hook(source, canonical, proof)
    after = bind_dependencies(bind)
    need(before == after, "all34 complete source dependencies unchanged")
    return dict(schema="heptatorch.final3485.materializer-dispatch-source.v1",
        status="PASS_ACTUAL_ROOT_TO_RETAINED_HOOK_SOURCE_ONLY",
        actual_source=identity(source), canonical_source=identity(canonical),
        complete_twelve_domain_proof=proof, hook=hook,
        dependencies_before=before, dependencies_after=after,
        actual_cold_profile_admitted=False, original206_materialized=False,
        original221_inputs_materialized=False, original33_source_gates_passed=False,
        original35_groups=35, original35_cases=16365, f64_cases=1124, f64_sessions=1175,
        native_executed=False, Torch_executed=False, full_original35_qualified=False)


def prove_routes(source, canonical, group):
    need(group in ("asstrided16", "resource7"), "complete unchanged original route population")
    complete = prove(source, canonical)
    proof = complete["complete_twelve_domain_proof"]
    d = proof["domains"]
    original = load(HERE / "basis/command_routes.py", basis("command_routes.py"),
                    "_original35_frozen_route_inventory")
    actual, old = original.functions(source), original.functions(canonical)
    unchanged = ("getr", "getw", "dptr", "scalar_peek_resolved", "so_uget",
                 "tensor_dtype", "typed_command", "typed_fill")
    need(all(actual[n] == old[n] for n in unchanged), "all eight unchanged original route helpers")
    return dict(schema="heptatorch.final3485.actual-original-command-route.v1", domain=group,
        source_sha256=SOURCE, functions=3485, canonical_source_sha256=CANONICAL,
        actual_entry_sha256=sha(actual["entry"]), actual_command_sha256=sha(actual["command"]),
        actual_to_command_sha256=sha(actual["to_command"]),
        actual_predicate_command_sha256=sha(actual["predicate_command"]),
        entry_guard=d["actual_entry"], command_guard=d["actual_outer_command_prefixes"],
        predicate_delegations=d["original_actual_predicate_delegations"],
        to_command_delegations=d["original_actual_to_command_delegations"],
        retained_logical_dispatch=d["original_actual_logical_dispatch"],
        unchanged_actual_helper_bodies={n: sha(actual[n]) for n in unchanged},
        actual_changed_lookup_domains=d["actual_lookup_original_domain"],
        actual_command_argument_domain=d["actual_command_argument"],
        complete_actual_dispatch_source_proof=proof, actual_root_to_retained_hook=complete["hook"],
        conditional_source_verified=True, all_declared_guards_and_delegations_verified=False,
        family_trace_required=True, family_trace_status="PENDING_FULL_EXECUTION_TRACE",
        required_observed_family_words=[0, 217, 220],
        universal_family_word_noninterference_proved=False,
        historical_body_substituted_for_actual_body=False,
        original_numeric_resource_and_owner_recipes_must_execute=True,
        native_execution_performed=False, Torch_executed=False,
        runtime_qualification_transferred=False, full_original35_qualified=False)


def binary_route(actual, canonical):
    before = bind_dependencies()
    r = domain().readers()
    result = r["binary"].prove_bodies(actual, canonical, r["basis"], r["guard"])
    need(before == bind_dependencies(), "whole binary/domain reader closure unchanged")
    return result
