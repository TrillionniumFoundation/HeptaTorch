"""Explicit source and synthetic-domain controls; no native resource case runs."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    spec = importlib.util.spec_from_file_location("r4_lookup_control_subject", ROOT / "resource_r4_lookup_domain.py")
    subject = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(subject)
    source_path = Path("/tmp/root-runtime-recovery-c10d-v3/base-originals/cold-a-v1/aggregate.hepta")
    canonical_path = Path("/tmp/heptatorch-resource7-source-v6/repository/tools/current_runtime/source/runtime.hepta")
    source, canonical = source_path.read_bytes(), canonical_path.read_bytes()
    subject.need(sha(source) == subject.SOURCE and sha(canonical) == subject.CANONICAL,
                 "entire fixed control inputs")
    actual, old = subject.functions(source), subject.functions(canonical)
    partition = subject.load(ROOT / "fe_partition.py", subject.PARTITION, "_r4_lookup_control_partition")
    guard = partition.load_guard(ROOT / "bounded_guard.py")
    aliases = subject.complete_aliases(actual, old, guard)
    good = subject.wrapper_partitions(actual, aliases, guard, partition)
    rows = []

    def reject(label, thunk, mutation=None, semantic=True):
        try:
            thunk()
        except ValueError as exc:
            rows.append(dict(label=label, rejected=True, exception=type(exc).__name__, message=str(exc),
                             bypassed_outer_full_source_pin=semantic, mutation=mutation))
        else:
            raise AssertionError("control unexpectedly accepted: " + label)

    def mutated(name, before, after):
        out = dict(actual)
        subject.need(actual[name].count(before) == 1 and after not in actual[name], "one complete control mutation")
        out[name] = actual[name].replace(before, after, 1)
        subject.need(out[name].replace(after, before, 1) == actual[name], "whole control inverse")
        return out, dict(function=name, original=subject.identity(actual[name]),
                        mutation=subject.identity(out[name]), old=before.decode(), new=after.decode(), complete_inverse=True)

    probes = [
        ("Saved new target illegally selects graph3", "binary_saved_get",
         b'  v9:u64 = const() {"value":20}\n', b'  v9:u64 = const() {"value":3}\n'),
        ("Saved reads a different descriptor field", "binary_saved_get",
         b'  v4:u64 = const() {"value":40}\n', b'  v4:u64 = const() {"value":48}\n'),
        ("Saved legacy argument permutation", "binary_saved_get",
         b'call(v18,v19,v20) {"function":"softmin_output_previous_saved_get"}',
         b'call(v18,v20,v19) {"function":"softmin_output_previous_saved_get"}'),
        ("Saved return bits erased", "binary_saved_get", b'  ret(v21)\n',
         b'  mutation_zero:u64 = const() {"value":0}\n  ret(mutation_zero)\n'),
        ("public rank4 illegally refused", "public_node",
         b'  v6:u64 = const() {"value":4}\n', b'  v6:u64 = const() {"value":3}\n'),
        ("scalar rank4 illegally refused", "scalar_peek_public",
         b'  v6:u64 = const() {"value":4}\n', b'  v6:u64 = const() {"value":3}\n'),
        ("public original argument changed", "public_node",
         b'call(s,x) {"function":"rankn_previous_public_node"}',
         b'call(s,s) {"function":"rankn_previous_public_node"}'),
        ("scalar original nonzero result erased", "scalar_peek_public", b'  ret(r_done)\n',
         b'  mutation_zero:u64 = const() {"value":0}\n  ret(mutation_zero)\n'),
    ]
    for label, name, before, after in probes:
        mutant, evidence = mutated(name, before, after)
        reject(label, lambda mutant=mutant: subject.wrapper_partitions(mutant, aliases, guard, partition), evidence)
    mutant, evidence = mutated("native_softmin_protocol_public_count",
        b'  v1:u64 = const() {"value":1}\n', b'  v1:u64 = const() {"value":0}\n')
    reject("public visibility selector changes original public1", lambda: subject.complete_aliases(mutant, old, guard), evidence)
    mutant, evidence = mutated("softmin_output_previous_saved_get",
        b'  v14:u64 = const() {"value":7}\n', b'  v14:u64 = const() {"value":8}\n')
    reject("entire old Saved error predicate changed", lambda: subject.complete_aliases(mutant, old, guard), evidence)

    # These are explicitly synthetic certificate inputs. They are not native
    # Owners, and the original full raw Owner verifier is not executed on them.
    empty = dict(schema="heptatorch.successor2831.resource-audit-owner-domain.v1",
        status="PASS_COMPLETE_OBSERVED_ORIGINAL_RESOURCE_AUDIT_DOMAIN",
        original_complete_owner_verification_separately_required=True,
        original_owner_assertions_modified=False, source_sha256=subject.SOURCE,
        original_owner_full_sha256=sha(b""), original_owner_bytes=0,
        descriptors_examined=0, live_descriptors=[], empty=True)
    live = dict(empty, empty=False, original_owner_full_sha256=sha(b"explicit-synthetic-certificate-input"),
        original_owner_bytes=672, descriptors_examined=1,
        live_descriptors=[dict(node=1, rank=4, dtype=0, public=1, graph_operation=3, owned=1, elements=4)])
    positive = [subject.certify_observed_owner_certificate(row) for row in (empty, live)]
    for operation in (20, 84):
        bad = copy.deepcopy(live)
        bad["live_descriptors"][0]["graph_operation"] = operation
        reject("complete observed domain rejects graph" + str(operation),
               lambda bad=bad: subject.certify_observed_owner_certificate(bad), semantic=False)
    bad = copy.deepcopy(live)
    bad["live_descriptors"].append(dict(bad["live_descriptors"][0]))
    reject("duplicate live descriptor cannot hide a census change",
           lambda: subject.certify_observed_owner_certificate(bad), semantic=False)
    bad = dict(live, source_sha256="0" * 64)
    reject("different actual source cannot donate an Owner certificate",
           lambda: subject.certify_observed_owner_certificate(bad), semantic=False)
    subject.need(source_path.read_bytes() == source and canonical_path.read_bytes() == canonical,
                 "both complete source inputs unchanged")
    subject.need(len(rows) == 14 and all(row["rejected"] for row in rows), "all intended negative controls completed")
    result = dict(schema="heptatorch.successor2831.resource-r4-lookup-source-controls.v1",
        status="PASS_ALL14_SOURCE_OR_SYNTHETIC_DOMAIN_REJECTIONS_AND_COMPLETE_POSITIVE_PARTITIONS",
        negative_controls=rows, negative_count=len(rows), bypassed_outer_full_source_pin_count=10,
        actual_wrapper_positive_partitions=good,
        synthetic_certificate_positive_controls=positive,
        synthetic_certificate_inputs=[empty, live],
        synthetic_controls_are_actual_native_Owners=False,
        original_full_raw_Owner_verifier_executed_on_synthetic_controls=False,
        actual_source=subject.identity(source), canonical_source=subject.identity(canonical),
        entire_sources_unchanged=True, native_executed=False, Torch_executed=False,
        actual7_qualified=False, actual35_qualified=False)
    (ROOT / "controls-report.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], negatives=len(rows), native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
