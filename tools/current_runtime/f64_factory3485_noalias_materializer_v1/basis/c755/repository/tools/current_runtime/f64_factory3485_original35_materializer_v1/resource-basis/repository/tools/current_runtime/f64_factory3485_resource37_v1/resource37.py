"""Original37 complete-body join with explicit current command and audit bridges.

The component entry is source-only and cannot discharge the separate audit.
The full entry calls the actual complete audit and the caller's whole-source
inverse. No historical dispatcher or audit is substituted for an actual root.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

_spec = importlib.util.spec_from_file_location("_resource37_join_common",
    Path(__file__).resolve().with_name("common.py"))
c = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = c
_spec.loader.exec_module(c)
HERE = Path(__file__).resolve().parent
BASIS_REPOSITORY = c.BASIS_REPOSITORY
SOURCE, CANONICAL = c.SOURCE, c.CANONICAL
FUSION = "4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41"
need, sha = c.need, c.sha
ORIGINAL_JOIN = c.LEGACY + "command_route_domain.py"
CHANGED_FIVE = ("command_argument", "dtype_audit", "to_command", "typed_command", "typed_fill")


def source_paths():
    return c.source_paths(include_audit=True)


def component_source_paths():
    return c.source_paths(include_audit=False)


def dependencies(bind):
    return c.dependencies(bind, include_audit=True)


def frozen(name, bind=None):
    if name == "resource_r4_lookup_domain.py":
        return c.local("lookup_domain.py")
    if name == "resource_record_domain.py":
        return c.local("record_domain.py")
    if name == "resource_audit_domain.py":
        return c.audit(bind)
    need(name in ("command_dispatch.py", "command_routes_basis.py", "bounded_guard.py",
                  "fe_partition.py", "resource_lookup_domain.py", "resource_owner_domain.py"),
         "explicit complete original module or current bridge")
    return c.basis(c.LEGACY + name, bind)


def prove_routes(source, canonical, group):
    return c.current(c.BRIDGE).prove_routes(source, canonical, group)


def resource_half_audit_path(actual, canonical, rt, bind):
    module = c.audit(bind)
    result = module.resource_half_audit_path(actual, canonical, rt, bind)
    need(result["audit_source_proof_complete"] is True
         and result["actual_source_sha256"] == SOURCE
         and result["canonical_source_sha256"] == CANONICAL
         and result["actual_functions"] == 3485
         and result["full_resource7_qualification_complete"] is False
         and result["actual_family_state_proof_separately_required"] is True,
         "entire actual audit proof, with all original execution and Owner premises")
    return result


def original_join_definition(name, replacements):
    original = c.basis(ORIGINAL_JOIN)
    raw = c.read(original.__file__)
    before = c.definition(raw, name)
    derived = before
    rows = []
    for old, new in replacements:
        need(type(old) is bytes and type(new) is bytes and old != new
             and derived.count(old) == 1, "one complete declared adapter region")
        derived = derived.replace(old, new, 1)
        rows.append(dict(before_hex=old.hex(), after_hex=new.hex(), count=1))
    inverse = derived
    for row in reversed(rows):
        old, new = bytes.fromhex(row["before_hex"]), bytes.fromhex(row["after_hex"])
        need(inverse.count(new) == 1, "one full reverse adapter region")
        inverse = inverse.replace(new, old, 1)
    need(inverse == before, "whole unchanged original definition after explicit adapters")
    space = dict(globals())
    exec(compile(derived, str(HERE / "resource37.py") + ":whole-original-" + name,
                 "exec", dont_inherit=True, optimize=0), space)
    return space[name], dict(original_module=c.identity(raw), original_definition=c.identity(before),
        derived_definition=c.identity(derived), edits=rows, whole_original_inverse_exact=True,
        numerical_or_Owner_predicates_removed=False)


def complete_r4_obligations(source, canonical, obligations, bind):
    function, inverse = original_join_definition("complete_r4_obligations", (
        (b"    root = HERE.parents[2]\n", b"    root = BASIS_REPOSITORY\n"),))
    combined, result = function(source, canonical, obligations, bind)
    result["whole_original_complete_r4_obligations_inverse"] = inverse
    result["explicit_source_module_adapters"] = {
        "resource_r4_lookup_domain.py": "f64_factory3485_resource37_v1/lookup_domain.py",
        "resource_record_domain.py": "f64_factory3485_resource37_v1/record_domain.py",
        "command_dispatch.py": "entire unchanged original parser only",
    }
    return combined, result


def five_obligations(actual, historical, route, historical_proof):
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
    return obligations


def prove_components(source, canonical, bind=None):
    """Run every non-audit source component; no whole-resource qualification."""
    actual, historical = c.subjects(source, canonical)
    if bind is None:
        def bind(path, expected=None):
            return c.read(path, expected)
    before = c.dependencies(bind, include_audit=False)
    route = prove_routes(source, canonical, "resource7")
    helper = c.basis("tools/current_runtime/fusion_resource_transition.py", bind)
    need(sha(c.read(helper.__file__)) == FUSION, "entire unchanged original fusion proof")
    historical_proof = helper.prove(canonical, bind)
    obligations = five_obligations(actual, historical, route, historical_proof)
    obligations, census = complete_r4_obligations(source, canonical, obligations, bind)
    after = c.dependencies(bind, include_audit=False)
    need(before == after, "all complete source inputs unchanged across component execution")
    return dict(schema="heptatorch.final3485.original37-components.v1",
        status="PASS_ORIGINAL37_BODY_CENSUS_AND_NONAUDIT_SOURCE_COMPONENTS_ONLY",
        actual_source=c.identity(source), canonical_source=c.identity(canonical),
        actual_functions=3485, canonical_functions=800,
        complete_actual_twelve_command_domains=route["complete_actual_dispatch_source_proof"],
        actual_original_command_route=route, canonical800_source_paths=historical_proof,
        obligations=obligations, complete_actual_original37_obligations=census,
        original_five_fusion_relations=list(CHANGED_FIVE),
        original37_entire_body_census_complete=True,
        current_audit_transitive_semantics_complete=False,
        current_audit_proof_still_mandatory=True,
        required_current_audit="f64_factory3485_resource_audit_v1/resource_audit.py",
        actual_owner_domain_certificates_still_mandatory=True,
        source_inputs_before=before, source_inputs_after=after,
        original_numeric_or_resource_assertions_modified=False,
        historical_bodies_substituted_for_actual_bodies=False,
        family_trace_required=True, family_trace_status="PENDING_FULL_EXECUTION_TRACE",
        all37_transitive_semantics_complete=False,
        native_executed=False, Torch_executed=False,
        original7_qualified=False, full_original35_qualified=False,
        numerical_qualification_transferred=False)


def prove_resource_sources(source, canonical, rt, bind, inverse):
    """Full original join; refuse until the real audit and whole inverse exist."""
    c.subjects(source, canonical)
    c.audit(bind)
    function, derivation = original_join_definition("prove_resource_sources", (
        (b'    path = HERE.parent / "fusion_resource_transition.py"\n',
         b'    path = BASIS_REPOSITORY / "tools/current_runtime/fusion_resource_transition.py"\n'),
        (b'    proof = route["complete_actual_dispatch_source_proof"]\n',
         b'    proof = route["complete_actual_dispatch_source_proof"]["domains"]\n'),
        (b'        source_sha256=SOURCE, functions=2831, actual_current_source_inverse=inverse,\n',
         b'        source_sha256=SOURCE, functions=3485, actual_current_source_inverse=inverse,\n'),
        (b'    return dict(schema="heptatorch.successor-image16.actual-resource7-source-paths.v1",\n',
         b'    return dict(schema="heptatorch.final3485.actual-resource7-source-paths.v1",\n'),
    ))
    result = function(source, canonical, rt, bind, inverse)
    result["whole_original_prove_resource_sources_inverse"] = derivation
    result["status"] = "PASS_COMPLETE_CURRENT37_RESOURCE_SOURCE_JOIN_ONLY"
    result["all_original37_source_obligations_preserved"] = True
    need(result["full_resource7_qualification_complete"] is False
         and result["full_original35_qualified"] is False,
         "every original recipe and physical Owner gate remains required")
    return result


def resource_original_domain(rt, bind):
    source = rt.actual_source(bind)
    canonical, inverse = rt.restore_canonical(source, bind)
    return prove_resource_sources(source, canonical, rt, bind, inverse)


def write_report(path, value):
    path = Path(path)
    need(not path.exists(), "fresh complete report")
    digest, size = hashlib.sha256(), 0
    with gzip.open(path, "xb", compresslevel=6) as stream:
        for piece in json.JSONEncoder(sort_keys=True, indent=2, allow_nan=False).iterencode(value):
            raw = piece.encode()
            stream.write(raw)
            digest.update(raw)
            size += len(raw)
        stream.write(b"\n")
        digest.update(b"\n")
        size += 1
    observed, count = hashlib.sha256(), 0
    with gzip.open(path, "rb") as stream:
        while raw := stream.read(1 << 20):
            observed.update(raw)
            count += len(raw)
    need(count == size and observed.hexdigest() == digest.hexdigest(),
         "entire report bytes, gzip CRC and physical EOF")
    compressed = path.read_bytes()
    return dict(path=str(path), compressed=c.identity(compressed),
        complete_json=dict(bytes=size, sha256=digest.hexdigest()), full_crc_and_eof=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source", "canonical", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--components-only", action="store_true", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated asserted source execution")
    source, canonical = c.read(args.source), c.read(args.canonical)
    result = prove_components(source, canonical)
    record = write_report(args.output, result)
    print(json.dumps(dict(status=result["status"], obligations=37, unchanged=27,
        changed=10, complete_command_domains=12, current_audit_proof_still_mandatory=True,
        source_only=True, report=record), sort_keys=True))


if __name__ == "__main__":
    main()
