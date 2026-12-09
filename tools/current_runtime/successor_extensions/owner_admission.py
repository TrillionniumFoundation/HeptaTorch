#!/usr/bin/env python3
"""Prove the exact original Half audit repair inside the complete1009 candidate.

The original927/933 contract remains unchanged. This explicitly scoped successor
requires the component's complete1009 aggregate SHA and all original12 dependency
bodies. The supplied predecessor differs in exactly the historical audit body.
The integration caller separately proves the entire1009->933->fixed858 lineage.
"""
import hashlib
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "half_view_owner_audit/geometry_v2/project.py"
ORIGINAL_SHA256 = "e2f1ae3eaecd4df3093b5e0362880325b544f2dccb90256807cf03c649c18724"
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name, digest=None):
    need(path.is_file() and not path.is_symlink(), "regular owner source-admission input")
    raw = path.read_bytes()
    if digest is not None:
        need(sha(raw) == digest, "original owner source verifier changed")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def verify_inputs(repository):
    need(Path(repository).resolve() == ROOT and not sys.flags.optimize, "same repository and enabled source predicates")
    original = load(ORIGINAL, "threshold_original_owner_source", ORIGINAL_SHA256)
    result = original.verify_inputs(ROOT)
    integration = load(HERE / "project.py", "threshold_owner_full_source_inventory")
    for path, digest in integration.input_inventory().items():
        p = Path(path)
        raw = p.read_bytes()
        need(sha(raw) == digest, "actual integration source input changed")
        result[p] = raw
    return result


def verify(parent, candidate):
    need(not sys.flags.optimize, "owner source predicates remain enabled")
    original = load(ORIGINAL, "threshold_original_owner_projection", ORIGINAL_SHA256)
    original.verify_inputs(ROOT)
    integration = load(HERE / "project.py", "threshold_owner_exact_complete_source")
    component = integration.component()
    component.verify_inputs()
    need(sha(candidate) == component.contract()["source_sha256"],
         "exact complete1009 threshold aggregate required, not an arbitrary expanded owner domain")
    old, new = original.bodies(parent), original.bodies(candidate)
    need(len(old) == len(new) == integration.FUNCTIONS == 1009 and list(old) == list(new),
         "complete ordered1009 inventory in both actual source states")
    need(sha(old[original.FUNCTION]) == original.OLD_BODY
         and sha(new[original.FUNCTION]) == original.NEW_BODY,
         "exact old and reviewed repaired audit bodies required")
    for name, digest in original.DEPENDENCIES.items():
        need(sha(old[name]) == sha(new[name]) == digest, "preserved original owner dependency: " + name)
    replacement = original.replacement(old)
    need(replacement == new[original.FUNCTION], "exact original donor derivation on the actual1009 source")
    need({name for name in old if old[name] != new[name]} == {original.FUNCTION},
         "only the original half_dtype_audit body changes")
    need(parent.count(old[original.FUNCTION]) == candidate.count(replacement) == 1,
         "unique actual owner transition body")
    need(parent.replace(old[original.FUNCTION], replacement, 1) == candidate
         and candidate.replace(replacement, old[original.FUNCTION], 1) == parent,
         "complete1009 owner source forward and inverse restore every byte")
    return dict(schema="heptatorch.threshold1009-owner-source-admission.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", predecessor_sha256=sha(parent), source_sha256=sha(candidate),
        functions=1009, unchanged_predecessor_functions=1008, changed_functions=[original.FUNCTION], added_functions=[],
        whole_source_inverse_verified=True, whole_definition_order_unchanged=True,
        original_source_project_sha256=ORIGINAL_SHA256,
        original_source_contract_sha256=sha((ORIGINAL.parent / "source-contract.json").read_bytes()),
        original_source_contract_function_counts_retained=[927, 933], actual_successor_function_count=1009,
        old_body_sha256=original.OLD_BODY, new_body_sha256=original.NEW_BODY,
        donor_f64_body_sha256=original.DONOR_BODY, whole_F64_donor_inverse_verified=True,
        native_dependency_sha256=original.DEPENDENCIES, forbidden_AD_offsets=original.FORBIDDEN_AD_OFFSETS,
        no_AD_only=True, admitted_dtypes=[5, 6], alignment_bytes=2,
        nonempty_span_uses_actual_storage_bytes=True, bounded_multiplication_verified=True,
        legal_empty_storage_offsets_retained=True, original_owner_geometry_root_version_count_checks_preserved=True,
        parent_source_admission_required_from_caller=True,
        whole1009_to_fixed858_lineage_required_from_outer_integration=True,
        native_execution_performed=False, numeric_qualification_transferred=False)
