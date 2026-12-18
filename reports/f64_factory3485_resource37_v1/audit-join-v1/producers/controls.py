"""Semantic refusal controls for the actual final3485 resource37 adapters."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import sys

ROOT = Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1")
PACKAGE = ROOT / "repository/tools/current_runtime/f64_factory3485_resource37_v1"
spec = importlib.util.spec_from_file_location("resource37_semantic_controls", PACKAGE / "resource37.py")
join = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = join
spec.loader.exec_module(join)
c = join.c
source = c.read(ROOT / "source-inputs/actual3485.hepta", c.SOURCE)
canonical = c.read(ROOT / "source-inputs/canonical800.hepta", c.CANONICAL)
actual, old = c.subjects(source, canonical)
lookup, record = c.local("lookup_domain.py"), c.local("record_domain.py")
original_lookup = c.basis(c.LEGACY + "resource_r4_lookup_domain.py")
original_record = c.basis(c.LEGACY + "resource_record_domain.py")
partition = c.basis(c.LEGACY + "fe_partition.py")
guard = partition.load_guard(c.BASIS_REPOSITORY / c.LEGACY / "bounded_guard.py")
aliases = original_lookup.complete_aliases(actual, old, guard)
before = c.dependencies(include_audit=True)
rows = []

def reject(name, action, mutation=None):
    try:
        action()
    except ValueError as error:
        rows.append(dict(name=name, rejected=True, exception=type(error).__name__,
                         message=str(error), mutation=mutation))
    else:
        raise AssertionError("semantic mutant was not rejected: " + name)

def change(name, before, after):
    assert before != after and actual[name].count(before) == 1
    body = actual[name].replace(before, after, 1)
    assert body.count(after) == 1 and body.replace(after, before, 1) == actual[name]
    return dict(actual, **{name: body}), dict(function=name, before=before.decode(),
        after=after.decode(), original=c.identity(actual[name]), mutant=c.identity(body),
        complete_production_file_not_modified=True)

lookup_edits = [
 ("public-rank4-must-not-refuse", "public_node",
  b'  v6:u64 = const() {"value":4}\n', b'  v6:u64 = const() {"value":3}\n'),
 ("public-original-argument-order", "public_node",
  b'call(s,x) {"function":"rankn_previous_public_node"}',
  b'call(x,s) {"function":"rankn_previous_public_node"}'),
 ("scalar-rank4-must-not-disappear", "scalar_peek_public",
  b'  v6:u64 = const() {"value":4}\n', b'  v6:u64 = const() {"value":3}\n'),
 ("scalar-return-original-result", "scalar_peek_public",
  b'branch v7 refuse(s_inspect) done(r_inspect)', b'branch v7 refuse(s_inspect) done(x_inspect)'),
 ("saved-exact-operation-word", "binary_saved_get",
  b'  v4:u64 = const() {"value":40}\n', b'  v4:u64 = const() {"value":48}\n'),
 ("saved-original-slot-order", "binary_saved_get",
  b'call(v18,v19,v20) {"function":"softmin_output_previous_saved_get"}',
  b'call(v18,v20,v19) {"function":"softmin_output_previous_saved_get"}'),
 ("saved-original-graph83-delegates", "binary_saved_get",
  b'  v11:u64 = const() {"value":84}\n', b'  v11:u64 = const() {"value":83}\n'),
]
for label, name, a, b in lookup_edits:
    bodies, mutation = change(name, a, b)
    reject(label, lambda bodies=bodies: original_lookup.wrapper_partitions(
        bodies, aliases, guard, partition), mutation)

typed_edits = [
 ("typed-original-dtype1-excluded-from-new-half", b'  v1:u64 = const() {"value":5}\n',
  b'  v1:u64 = const() {"value":1}\n'),
 ("typed-all-six-original-arguments", 
  b'call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype)',
  b'call(legacy_s,legacy_rank,legacy_own,legacy_requires,legacy_shape,legacy_dtype)'),
 ("typed-original-return-bits", b'  ret(v20)\n', b'  ret(legacy_shape)\n'),
]
for label, a, b in typed_edits:
    bodies, mutation = change("typed_descriptor", a, b)
    reject(label, lambda bodies=bodies: record.typed_paths(bodies, old, original_record, guard), mutation)

record_edits = [
 ("record-original-tag3-remains-admitted",
  b'  rnoh_max:u64 = const() {"value":3}\n', b'  rnoh_max:u64 = const() {"value":2}\n'),
 ("record-whole-original-hold-word",
  b'  v552:u64 = const() {"value":32}\n', b'  v552:u64 = const() {"value":40}\n'),
]
for label, a, b in record_edits:
    bodies, mutation = change("so_audit_records", a, b)
    reject(label, lambda bodies=bodies: original_record.record_paths(bodies, old, guard), mutation)

reject("whole-actual-source-byte", lambda: c.subjects(source + b"\n", canonical))
reject("whole-canonical-source-byte", lambda: c.subjects(source, canonical + b"\n"))

original = c.BASIS_REPOSITORY / "tests/wrapped_scalar_resource_review/portable07b"
document = c.read(original / "source-obligations.json", lookup.OBLIGATIONS)
fixture = c.read(original / "test_wrapped_scalar_resources.py", lookup.FIXTURE)
reject("whole-original37-document", lambda: lookup.prove(source, canonical, document+b"\n", fixture))
reject("whole-original-seven-recipe-member", lambda: lookup.prove(source, canonical, document, fixture+b"\n"))

empty_certificate = dict(schema="heptatorch.successor2831.resource-audit-owner-domain.v1",
 status="PASS_COMPLETE_OBSERVED_ORIGINAL_RESOURCE_AUDIT_DOMAIN",
 original_complete_owner_verification_separately_required=True,
 original_owner_assertions_modified=False, source_sha256=c.SOURCE,
 original_owner_full_sha256=c.sha(b""), original_owner_bytes=0,
 descriptors_examined=0, live_descriptors=[], empty=True)
certificate_positive = lookup.certify_observed_owner_certificate(empty_certificate)
old_profile = dict(empty_certificate, source_sha256="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963")
reject("certificate-cannot-transfer-original2831-source", lambda: lookup.certify_observed_owner_certificate(old_profile))
graph20 = dict(empty_certificate, original_owner_full_sha256=c.sha(b"synthetic-domain-control"),
 original_owner_bytes=24, descriptors_examined=1, empty=False,
 live_descriptors=[dict(node=1, rank=0, dtype=0, public=1, graph_operation=20, owned=1, elements=1)])
reject("certificate-preserves-full-graph20-exclusion", lambda: lookup.certify_observed_owner_certificate(graph20))
empty_snapshot = dict(source_sha256=c.SOURCE, length=0, full_sha256=c.sha(b""), pointer=0,
 header=dict(next=1, slots=0), tables={}, nodes={})
hold_positive = record.certify_snapshot(empty_snapshot)
bad_hold = dict(source_sha256=c.SOURCE, length=64, full_sha256=c.sha(b"synthetic-hold-domain-control"),
 pointer=1, header=dict(next=1, slots=1), nodes={}, tables={"6": [[1, 1, 0, 0, 4, 0, 0, 0]]})
reject("hold-preserves-original-tag4-exclusion", lambda: record.certify_snapshot(bad_hold))
def missing_audit_dependency():
    original_configuration = c.configuration
    missing = original_configuration()
    missing["audit_dependency"] = None
    missing["audit_source_proof_complete"] = False
    c.configuration = lambda: missing
    try:
        return join.resource_half_audit_path(
            actual, old, None, lambda p, expected=None: c.read(p, expected))
    finally:
        c.configuration = original_configuration
reject("whole-audit-gate-remains-required", missing_audit_dependency)
assert len(rows) == 20 and all(row["rejected"] for row in rows)
assert before == c.dependencies(include_audit=True)
report = dict(schema="heptatorch.final3485.resource37-semantic-controls.v1",
 status="PASS_TWENTY_SEMANTIC_OR_INPUT_REFUSALS_SOURCE_ONLY",
 actual_source=c.identity(source), canonical_source=c.identity(canonical),
 rejected_controls=rows, reject_count=len(rows),
 original_component_positive_report=dict(path=str(ROOT/"lowlevel-v1/report.json"),
  **c.identity(c.read(ROOT/"lowlevel-v1/report.json",
   "19cc278fc97d0d72101a3ee1450511a61e7021bc37b2255bb02bccb68c206e9f"))),
 empty_domain_helper_examples=dict(lookup=certificate_positive, Hold=hold_positive),
 empty_helpers_are_source_controls_not_physical_Owner_replay=True,
 source_inputs_before=before, source_inputs_after=c.dependencies(include_audit=True),
 whole_audit_gate_executed=False, whole_resource37_not_qualified=True,
 original_numeric_or_Owner_assertions_changed=False,
 native_executed=False, Torch_executed=False)
out = Path(sys.argv[1])
assert not out.exists()
raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
out.write_bytes(raw)
print(json.dumps(dict(status=report["status"], rejected=20, source_only=True,
 report=c.identity(raw)),sort_keys=True))
