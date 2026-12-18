"""Three complete original lookup relations on the actual final3485 source."""
import importlib.util
import json
from pathlib import Path
import re
import sys

_spec = importlib.util.spec_from_file_location("_resource37_lookup_common",
    Path(__file__).resolve().with_name("common.py"))
c = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = c
_spec.loader.exec_module(c)
SOURCE, CANONICAL = c.SOURCE, c.CANONICAL
FIXTURE = "9925244a326107793255fe8ea2681797e8f7bf00adf6d1b03022a94c6f3a3e72"
OBLIGATIONS = "4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb"
U64_MAX = (1 << 64) - 1
need, sha = c.need, c.sha


def source_paths():
    return c.source_paths(include_audit=False)


def prove(source, canonical, obligations_raw, fixture_raw):
    actual, old = c.subjects(source, canonical)
    need(type(obligations_raw) is bytes and sha(obligations_raw) == OBLIGATIONS
         and type(fixture_raw) is bytes and sha(fixture_raw) == FIXTURE,
         "all37 original obligations and entire unchanged R4 recipe")
    original = c.basis(c.LEGACY + "resource_r4_lookup_domain.py")
    before = c.dependencies(include_audit=False)
    partition = c.basis(c.LEGACY + "fe_partition.py")
    guard = partition.load_guard(c.BASIS_REPOSITORY / c.LEGACY / "bounded_guard.py")
    obligations = json.loads(obligations_raw)
    need(len(obligations["functions"]) == 37, "complete original obligation population")
    for name in original.NAMES:
        need(sha(old[name]) == obligations["functions"][name],
             "entire original lookup matches original obligation")
    aliases = original.complete_aliases(actual, old, guard)
    readonly = original.complete_readonly_closure(actual, old, guard)
    wrappers = original.wrapper_partitions(actual, aliases, guard, partition)
    fixture = original.fixture_saved_calls(fixture_raw, actual, old, guard)
    rows = {name: dict(name=name, original_sha256=sha(old[name]),
        actual_sha256=sha(actual[name]), actual_bytes=len(actual[name]),
        conditional_dtype_domain=[0, 1, 2, 3],
        relation="unchanged original proof executed against complete actual final3485 bodies",
        complete_alias=aliases[name], actual_wrapper=wrappers[name],
        required_original_rank_interval=[0, 4], required_original_public_counts=[0, 1],
        required_absent_graph_operations=[20, 84],
        complete_observed_owner_certificate_required=True,
        historical_body_substituted_for_actual=False) for name in original.NAMES}
    after = c.dependencies(include_audit=False)
    need(before == after, "all complete lookup source dependencies physically unchanged")
    return dict(schema="heptatorch.final3485.original-r4-lookup-source.v1",
        status="PASS_ACTUAL_R4_LOOKUPS_CONDITIONAL_SOURCE_DOMAIN_ONLY",
        actual_source=c.identity(source), canonical_source=c.identity(canonical),
        original_obligations=c.identity(obligations_raw), obligations=rows,
        complete_readonly_primitive_closure=readonly, original_saved_fixture=fixture,
        source_inputs_before=before, source_inputs_after=after,
        unchanged_original_proof_functions=["complete_aliases", "complete_readonly_closure",
            "wrapper_partitions", "fixture_saved_calls"],
        required_live_descriptor_graph_exclusions=[20, 84],
        original_domain_callee_proofs_separately_required=["resource_lookup_domain",
            "resource_audit_domain", "complete_actual_command_domain", "constructor_domain",
            "original full resource Owner verifier"],
        original_numeric_assertions_changed=False, native_executed=False, Torch_executed=False,
        actual7_qualified=False, actual35_qualified=False, runtime_qualification_transferred=False)


def certify_observed_owner_certificate(certificate):
    function, provenance = c.execute_original_definition(
        c.LEGACY + "resource_r4_lookup_domain.py", "certify_observed_owner_certificate",
        dict(SOURCE=SOURCE, U64_MAX=U64_MAX, need=need, sha=sha, re=re, json=json))
    result = function(certificate)
    need(result["source_sha256"] == SOURCE
         and result["original_certificate_preserved_without_changes"] is True
         and result["original_raw_decode_and_verifier_still_required"] is True,
         "unchanged whole certificate predicate on the explicitly current source")
    return result
