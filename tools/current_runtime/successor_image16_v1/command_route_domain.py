"""Join actual2831 dispatch and resource source proofs without granting execution credit.

The original command reader remains a frozen complete input. Every historical
obligation is retained under its original subject, and the actual wrappers are
checked by their complete symbolic proofs. The family-word premise is explicitly
open here; only a separately replayed complete execution trace may discharge it.
"""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FUSION = "4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41"
PINS = {
    "command_dispatch.py": "e5445dfd09559e2a451020e4032e52b3d0a8cbbdfa79fe79544d8edfa2604cd1",
    "command_routes_basis.py": "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
    "bounded_guard.py": "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6",
    "resource_audit_domain.py": "75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643",
    "resource-audit-pins.json.gz": "bf8389ac33cf84e4e1ba6ff8212c7d21bf0d6b50d9891be4179813620dfb97d6",
    "fe_partition.py": "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b",
    "resource_owner_domain.py": "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4",
    "resource_lookup_domain.py": "a716dbe1fbd4d3cdf1233c1b8b547e168601bf4182e149bb6c0fad41c45c0365",
}


def need(value, message):
    if not value:
        raise ValueError("actual2831 joined original command domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_paths():
    return [Path(__file__).resolve(), *[HERE / name for name in PINS]]


def frozen(name, bind=None):
    path = HERE / name
    raw = path.read_bytes() if bind is None else bind(path)
    need(name in PINS and sha(raw) == PINS[name], "whole frozen source dependency: " + name)
    module = types.ModuleType("actual2831_joined_" + name.replace(".", "_"))
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete dependency unchanged during import")
    return module


def dependencies(bind):
    result = {}
    for path in source_paths():
        raw = bind(path)
        if path.name in PINS:
            need(sha(raw) == PINS[path.name], "whole dependency binding: " + path.name)
        result[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    return result


def prove_routes(source, canonical, group):
    need(group in ("asstrided16", "resource7"), "complete original explicit request population")
    need(type(source) is bytes and type(canonical) is bytes
         and sha(source) == SOURCE and sha(canonical) == CANONICAL,
         "whole actual2831 and historical800 source subjects")
    dispatch = frozen("command_dispatch.py")
    proof = dispatch.prove(source, canonical)
    actual, historical = dispatch.functions(source), dispatch.functions(canonical)
    unchanged = ("getr", "getw", "dptr", "scalar_peek_resolved", "so_uget",
                 "tensor_dtype", "typed_command", "typed_fill")
    need(all(actual[name] == historical[name] for name in unchanged),
         "all eight unchanged original lookup and typed-command helpers")
    need(proof["status"] == "PASS_ACTUAL_ORIGINAL_DISPATCH_CONDITIONAL_SOURCE_DOMAIN_ONLY"
         and proof["source_sha256"] == SOURCE and proof["canonical_source_sha256"] == CANONICAL
         and proof["actual_functions"] == 2831,
         "complete explicit actual dispatcher source result")
    return dict(schema="heptatorch.successor-image16.actual-original-command-route.v1",
        domain=group, source_sha256=SOURCE, functions=2831,
        canonical_source_sha256=CANONICAL, actual_entry_sha256=sha(actual["entry"]),
        actual_command_sha256=sha(actual["command"]), actual_to_command_sha256=sha(actual["to_command"]),
        actual_predicate_command_sha256=sha(actual["predicate_command"]),
        entry_guard=proof["actual_entry"], command_guard=proof["actual_outer_command_prefixes"],
        predicate_delegations=proof["original_actual_predicate_delegations"],
        to_command_delegations=proof["original_actual_to_command_delegations"],
        retained_logical_dispatch=proof["original_actual_logical_dispatch"],
        unchanged_actual_helper_bodies={name: sha(actual[name]) for name in unchanged},
        actual_changed_lookup_domains=proof["actual_lookup_original_domain"],
        actual_command_argument_domain=proof["actual_command_argument"],
        complete_actual_dispatch_source_proof=proof,
        conditional_source_verified=True, all_declared_guards_and_delegations_verified=False,
        family_trace_required=True, family_trace_status="PENDING_FULL_EXECUTION_TRACE",
        required_observed_family_words=[0, 217, 220],
        universal_family_word_noninterference_proved=False,
        historical_body_substituted_for_actual_body=False,
        original_numeric_resource_and_owner_recipes_must_execute=True,
        native_execution_performed=False, Torch_executed=False,
        runtime_qualification_transferred=False, full_original35_qualified=False)


def resource_half_audit_path(actual, canonical, rt, bind):
    dependencies(bind)
    audit = frozen("resource_audit_domain.py", bind)
    result = audit.resource_half_audit_path(actual, canonical, rt, bind)
    need(result["audit_source_proof_complete"] is True
         and result["full_resource7_qualification_complete"] is False
         and result["actual_family_state_proof_separately_required"] is True,
         "complete audit source proof retains every actual execution premise")
    return result


def prove_resource_sources(source, canonical, rt, bind, inverse):
    """Source-only join; the runtime caller supplies its independently read inverse."""
    need(type(inverse) is dict and inverse["source_sha256"] == SOURCE
         and inverse["canonical_source_sha256"] == CANONICAL
         and inverse["whole_round_trip_exact"] is True
         and inverse["all_definitions_and_order_accounted_for"] is True,
         "the complete actual source inverse remains a mandatory independent premise")
    before = dependencies(bind)
    dispatch = frozen("command_dispatch.py", bind)
    actual, historical = dispatch.functions(source), dispatch.functions(canonical)
    route = prove_routes(source, canonical, "resource7")
    path = HERE.parent / "fusion_resource_transition.py"
    raw = rt.read(path, bind=bind)
    need(sha(raw) == FUSION, "whole unchanged original canonical800 resource transition")
    helper = types.ModuleType("actual2831_separate_historical800_resource")
    helper.__file__ = str(path)
    sys.modules[helper.__name__] = helper
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
    historical_proof = helper.prove(canonical, bind)
    audit = resource_half_audit_path(actual, historical, rt, bind)
    changed = ("command_argument", "dtype_audit", "to_command", "typed_command", "typed_fill")
    need(tuple(historical_proof["changed_R4_obligations"]) == changed,
         "all five complete original R4 source obligations")
    obligations = {}
    for name in changed:
        old = historical_proof["obligations"][name]
        if name == "command_argument":
            relation = dict(kind="complete actual command-argument symbolic proof",
                            proof=route["actual_command_argument_domain"])
        elif name == "to_command":
            relation = dict(kind="complete actual outer routes and original six-argument delegation",
                            actual_entry_sha256=route["actual_entry_sha256"],
                            proof=route["to_command_delegations"], family_trace_required=True)
        else:
            need(actual[name] == historical[name], "whole unchanged actual original R4 wrapper: " + name)
            relation = dict(kind="complete actual body equals separately admitted canonical800 body")
        obligations[name] = dict(name=name, original_sha256=old["original_sha256"],
            actual_sha256=sha(actual[name]), actual_bytes=len(actual[name]),
            conditional_dtype_domain=[0, 1, 2, 3], canonical800_historical_obligation=old,
            canonical800_body_sha256=sha(historical[name]), relation=relation,
            historical_body_substituted_for_actual_body=False)
    after = dependencies(bind)
    need(before == after, "all whole source-domain inputs unchanged through the full join")
    proof = route["complete_actual_dispatch_source_proof"]
    return dict(schema="heptatorch.successor-image16.actual-resource7-source-paths.v1",
        source_sha256=SOURCE, functions=2831, actual_current_source_inverse=inverse,
        canonical800_source_paths=historical_proof, actual_original_command_route=route,
        actual_owner_offset_route=proof["original_actual_owner_offset"],
        actual_binary_original_domain_route=proof["original_actual_resource_binary"],
        actual_dtype_audit_original_domain=audit, changed_R4_obligations=list(changed),
        obligations=obligations, original_dtype_domain=[0, 1, 2, 3],
        original_resource_requests_must_exclude_unary_opcode=3,
        every_complete_actual_owner_requires_independent_domain_readback=True,
        original_numeric_or_resource_assertions_modified=False,
        historical_bodies_substituted_for_actual_bodies=False,
        conditional_source_verified=True, family_trace_required=True,
        family_trace_status="PENDING_FULL_EXECUTION_TRACE",
        universal_family_word_noninterference_proved=False,
        source_inputs_before=before, source_inputs_after=after,
        native_executed=False, Torch_executed=False, runtime_qualification_transferred=False,
        full_resource7_qualification_complete=False, full_original35_qualified=False)


def resource_original_domain(rt, bind):
    source = rt.actual_source(bind)
    canonical, inverse = rt.restore_canonical(source, bind)
    return prove_resource_sources(source, canonical, rt, bind, inverse)
