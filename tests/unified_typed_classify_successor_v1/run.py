#!/usr/bin/env python3
"""Run every frozen classification predicate on the repaired common2699 image."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_typed_classify_v1/run.py"
ORIGINAL_SHA256 = "a33c3d5a8de5809e46083db3153a0802b439433e5ccf79d93bfaf254fdbf3005"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
for relative, expected in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"],
         "complete frozen successor gate producer: " + relative)
need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA256, "whole original actual2678 native runner")
spec = importlib.util.spec_from_file_location("typed2699_entire_original2678_runner", ORIGINAL)
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
complete = baseline.derived
edits = (
    ('for name in ("binary", "build-report", "parent-source", "reference", "output", "donor-parent-source", "base-build-report", "temporary-root"):',
     'for name in ("binary", "build-report", "parent-source", "reference", "output", "donor-parent-source", "base-build-report", "temporary-root", "common-build-report"):', 1),
    ('binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source, args.donor_parent_source, args.base_build_report)',
     'binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source, args.donor_parent_source, args.base_build_report, args.common_build_report)', 2),
)
derived = complete
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "binding-only complete successor substitution")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "complete successor gate inverse site")
    inverse = inverse.replace(after, before)
need(inverse == complete, "every original2678 classification case/control/resource predicate restores")
DERIVATION = dict(schema="heptatorch.common2699.classification-native-whole-inverse.v1",
    original_wrapper_sha256=ORIGINAL_SHA256, original_effective_sha256=sha(complete.encode()),
    derived_effective_sha256=sha(derived.encode()), complete_original_gate_inverse=True,
    complete_original_reference_predicates_unchanged=True,
    original_731_cases_2193_calls_21_allocation_failures_and_all_predicates_unchanged=True,
    all_original_memory_workspace_and_resource_profiles_unchanged=True,
    complete_original_owner_decoder_bodies_unchanged=True,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits], inherited=baseline.DERIVATION)
scope = dict(__name__="classification2699_complete_native", __file__=str(baseline.ORIGINAL),
    ADAPTER=HERE, configure_workspace=baseline.configure_workspace,
    resource_snapshot=baseline.resource_scope["resource_snapshot"], DERIVATION=DERIVATION)
exec(compile(derived, str(HERE / "derived-complete2193.py"), "exec"), scope)
read_reference, main = scope["read_reference"], scope["main"]


if __name__ == "__main__":
    main()
