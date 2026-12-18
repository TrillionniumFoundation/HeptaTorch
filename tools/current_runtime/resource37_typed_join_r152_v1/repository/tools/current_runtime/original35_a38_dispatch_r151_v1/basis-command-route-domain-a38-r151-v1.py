"""Join actual3397 dispatch and resource source proofs without granting execution credit.

The original command reader remains a frozen complete input. Every historical
obligation is retained under its original subject, and the actual wrappers are
checked by their complete symbolic proofs. The family-word premise is explicitly
open here; only a separately replayed complete execution trace may discharge it.
"""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FUSION = "4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41"
PINS = {
    "command_dispatch.py": "7aee2c88bc67cf59ad608519541c5d87789fd28243707a15184ce67af4285584",
    "command_routes_basis.py": "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
    "bounded_guard.py": "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6",
    "resource_audit_domain.py": "7a55ecdd1d48473b4ff3028ff5c67b83f6e9288092b53f6d11bafc5df3510522",
    "resource-audit-pins.json.gz": "79bca748e3d9f51b59bea23331d64bda6ae5c30d16efc8d37d66332672b3b990",
    "fe_partition.py": "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b",
    "resource_owner_domain.py": "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4",
    "resource_lookup_domain.py": "a716dbe1fbd4d3cdf1233c1b8b547e168601bf4182e149bb6c0fad41c45c0365",
    "resource_r4_lookup_domain.py": "1b288d510b247baff23cb04c26085a42e736c2e506861c1f723e9236547aa22d",
    "resource_record_domain.py": "33f239359175cc0d501fe4c7dd7c7ac4060dc466ebec67efb51a696adb6e9594",
}


def need(value, message):
    if not value:
        raise ValueError("actual3397 joined original command domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_paths():
    return [Path(__file__).resolve(), *[HERE / name for name in PINS]]


def frozen(name, bind=None):
    path = HERE / name
    raw = path.read_bytes() if bind is None else bind(path)
    need(name in PINS and sha(raw) == PINS[name], "whole frozen source dependency: " + name)
    module = types.ModuleType("actual3397_joined_" + name.replace(".", "_"))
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
         "whole actual3397 and historical800 source subjects")
    dispatch = frozen("command_dispatch.py")
    proof = dispatch.prove(source, canonical)
    actual, historical = dispatch.functions(source), dispatch.functions(canonical)
    unchanged = ("getr", "getw", "dptr", "scalar_peek_resolved", "so_uget",
                 "tensor_dtype", "typed_command", "typed_fill")
    need(all(actual[name] == historical[name] for name in unchanged),
         "all eight unchanged original lookup and typed-command helpers")
    need(proof["status"] == "PASS_ACTUAL_ORIGINAL_DISPATCH_CONDITIONAL_SOURCE_DOMAIN_ONLY"
         and proof["source_sha256"] == SOURCE and proof["canonical_source_sha256"] == CANONICAL
         and proof["actual_functions"] == 3397,
         "complete explicit actual dispatcher source result")
    return dict(schema="heptatorch.successor-image16.actual-original-command-route.v1",
        domain=group, source_sha256=SOURCE, functions=3397,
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


def complete_r4_obligations(source, canonical, obligations, bind):
    """Join every original body or its explicit complete conditional proof."""
    root = HERE.parents[2]
    original = root / "tests/wrapped_scalar_resource_review/portable07b"
    document = bind(original / "source-obligations.json",
                    "4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb")
    pins = json.loads(document)["functions"]
    need(len(pins) == 37 and len(obligations) == 5,
         "all original37 obligations and all original five explicit source relations")
    lookup = frozen("resource_r4_lookup_domain.py", bind)
    record = frozen("resource_record_domain.py", bind)
    fixture = bind(original / "test_wrapped_scalar_resources.py", lookup.FIXTURE)
    lookup_proof = lookup.prove(source, canonical, document, fixture)
    readers = {"r4": bind(original / "owner_view05.py", record.OWNER_PINS["r4"]),
               "r3": bind(root / "tests/differentiable_view_preserve_resource_review/owner_view05.py",
                          record.OWNER_PINS["r3"])}
    record_proof = record.prove(source, canonical, document, readers)
    expected_new = ({"binary_saved_get", "public_node", "scalar_peek_public"},
                    {"so_audit_records", "typed_descriptor"})
    combined = dict(obligations)
    for proof, names in zip((lookup_proof, record_proof), expected_new):
        need(set(proof["obligations"]) == names and not set(combined) & names,
             "each of the five actual additional relations occurs once")
        combined.update(proof["obligations"])
    actual = frozen("command_dispatch.py", bind).functions(source)
    rows, changed = {}, []
    for name, expected in pins.items():
        path = original / "source-functions" / (name + ".hepta")
        old = bind(path, expected)
        body = actual[name]
        same = body == old
        if name in combined:
            proof = combined[name]
            need(proof["name"] == name and proof["original_sha256"] == expected
                 and proof["actual_sha256"] == sha(body)
                 and proof["conditional_dtype_domain"] == [0, 1, 2, 3]
                 and not same, "every explicitly changed obligation names the entire original and actual body")
            changed.append(name)
        else:
            need(same, "every other complete original obligation remains byte-identical: " + name)
        rows[name] = dict(original_bytes=len(old), original_sha256=sha(old),
                          actual_bytes=len(body), actual_sha256=sha(body),
                          whole_original_body_identical=same,
                          explicit_conditional_relation_required=not same)
    need(len(combined) == len(changed) == 10 and set(changed) == set(combined)
         and sum(row["whole_original_body_identical"] for row in rows.values()) == 27,
         "the complete37 census is exactly ten explicit relations plus27 entire original bodies")
    return combined, dict(original_obligation_document_sha256=sha(document),
        original_obligations=37, explicitly_admitted_changed_bodies=10, unchanged_complete_original_bodies=27,
        every_original_obligation=rows, actual_r4_lookup_domains=lookup_proof,
        actual_record_and_constructor_domains=record_proof,
        complete_observed_lookup_and_Hold_certificates_required=True,
        intermediate_unobserved_Hold_tag4_absence_claimed=False,
        original7_numeric_allocation_and_all_owner_assertions_still_required=True,
        actual7_qualified=False, actual35_qualified=False)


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
    helper = types.ModuleType("actual3397_separate_historical800_resource")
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
    obligations, complete37 = complete_r4_obligations(source, canonical, obligations, bind)
    after = dependencies(bind)
    need(before == after, "all whole source-domain inputs unchanged through the full join")
    proof = route["complete_actual_dispatch_source_proof"]
    return dict(schema="heptatorch.successor-image16.actual-resource7-source-paths.v1",
        source_sha256=SOURCE, functions=3397, actual_current_source_inverse=inverse,
        canonical800_source_paths=historical_proof, actual_original_command_route=route,
        actual_owner_offset_route=proof["original_actual_owner_offset"],
        actual_binary_original_domain_route=proof["original_actual_resource_binary"],
        actual_dtype_audit_original_domain=audit, changed_R4_obligations=sorted(obligations),
        historical_canonical800_changed_R4_obligations=list(changed),
        complete_actual_original37_obligations=complete37,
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
