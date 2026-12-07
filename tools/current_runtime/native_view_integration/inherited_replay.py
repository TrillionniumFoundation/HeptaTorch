#!/usr/bin/env python3
"""Replay inherited observers with full shared-source admission and exact object metadata.

The existing nineteen-suite adapters remain a separately identified first
stage. A second reversible stage changes only the required number of native
objects from sixteen to seventeen. No numerical corpus, expected value,
ownership check, resource control, old refusal or frame count changes here.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inherited_view_projection", HERE / "project.py")
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)

REGULAR = {
    "unary": "opt_in_unary_strided/qualify.py",
    "mixed": "opt_in_sign_frac_autograd/mixed.py",
    "retain": "opt_in_sign_frac_autograd/retain.py",
    "seed_layouts": "opt_in_sign_frac_autograd/seed_layouts.py",
    "square": "opt_in_square_strided/qualify.py",
    "square-seed-layouts": "opt_in_square_strided/seed_layouts.py",
    "reciprocal-autograd": "opt_in_reciprocal_autograd/qualify.py",
    "reciprocal-strided": "opt_in_reciprocal_autograd/strided.py",
    "reciprocal-seed-layouts": "opt_in_reciprocal_autograd/seed_layouts.py",
}
SOURCE = ("half-sign", "half-square", "half-reciprocal", "half-sqrt", "empty-f32-view")
SUITES = tuple(REGULAR) + ("qualify", "half-scalar", "half-transpose") + SOURCE
EXPECTED_METADATA_SITES = {
    **{name: 0 for name in SUITES},
    "half-scalar": 1, "half-transpose": 1,
    "half-sign": 2, "half-square": 2, "half-reciprocal": 2, "half-sqrt": 2,
}


def replace_exact(original, replacements, name):
    adapted = original
    for old, new in replacements:
        projection.need(adapted.count(old) == 1, "exact inherited observer site differs: " + name)
        adapted = adapted.replace(old, new, 1)
    inverse = adapted
    for old, new in reversed(replacements):
        projection.need(inverse.count(new) == 1, "ambiguous inherited observer inverse: " + name)
        inverse = inverse.replace(new, old, 1)
    projection.need(inverse == original, "complete inherited observer inverse differs: " + name)
    return adapted


class SharedAdmission:
    """Bind every accepted source to a fresh complete fixed858-to-898 reconstruction."""
    def __init__(self, parent=None):
        if parent is not None:
            projection.need(projection.sha(parent) == projection.PARENT, "exact fixed858 parent required")
        self.parent = parent
        self.calls = []

    def __getattr__(self, name):
        return getattr(projection, name)

    def verify(self, parent, candidate):
        projection.need(self.parent is not None and parent == self.parent,
                        "observer supplied another fixed parent")
        result = projection.verify(parent, candidate)
        projection.need(result["functions"] == 898 and result["whole_source_inverse_verified"],
                        "complete shared native source admission required")
        self.calls.append({"parent_sha256": result["parent_sha256"],
                           "source_sha256": result["source_sha256"], "functions": 898,
                           "whole_source_inverse_verified": True})
        return result

    def from_sign_frac(self, source):
        candidate = projection.from_sign_frac(source)
        self.verify(self.parent, candidate)
        return candidate

    def from_half_rank2(self, source):
        candidate = projection.from_half_rank2(source)
        self.verify(self.parent, candidate)
        return candidate


def inherited_module(relative, admission):
    module = projection.load("native_integration/" + relative)
    module.integration = admission
    return module


def plan(name, admission=None):
    """Construct both stages without importing Torch or executing an observer."""
    projection.need(name in SUITES, "unknown inherited observer: " + name)
    admission = admission if admission is not None else SharedAdmission()
    context = {}
    if name in REGULAR:
        relative = REGULAR[name]
        inherited = projection.pinned(relative)
        report = {"schema": "heptatorch.inherited-unchanged-observer.v1", "suite": name,
                  "original_observer": relative, "original_sha256": projection.sha(inherited),
                  "adapted_sha256": projection.sha(inherited), "replacement_sites": 0,
                  "whole_observer_inverse_verified": True, "observer_source_unchanged": True,
                  "only_bound_source_loader_changed": True}
    elif name == "qualify":
        module = inherited_module("sign_frac_replay.py", admission)
        relative, inherited, report = module.adapt()
        context["integration_source_admission"] = admission
    elif name == "half-scalar":
        module = inherited_module("half_replay.py", admission)
        relative, inherited, report = module.adapt(name)
        context["integration"] = admission
    elif name == "half-transpose":
        relative = "opt_in_half_abs_transpose/qualify.py"
        original = projection.pinned(relative)
        inherited = replace_exact(original, [
            (b"source=projection.project(a.parent_source.read_bytes())\n",
             b"source=integration_half_projection(a.parent_source.read_bytes())\n"),
        ], name)
        report = {"schema": "heptatorch.inherited-transpose-admission.v1", "suite": name,
                  "original_observer": relative, "original_sha256": projection.sha(original),
                  "adapted_sha256": projection.sha(inherited), "replacement_sites": 1,
                  "whole_observer_inverse_verified": True,
                  "only_source_admission_callback_added": True}
        context["integration_half_projection"] = admission.from_half_rank2
    else:
        module = inherited_module("source_replay.py", admission)
        relative, inherited, report = module.adapt(name)
        context["integration_source_admission"] = admission.verify

    # These are complete build-metadata assertions, never an unrestricted
    # replacement of the numeral 16. In particular, the reciprocal seed
    # observer's sixteen numerical cases remain completely unchanged.
    replacements = []
    if name == "half-scalar":
        replacements = [
            (b"    assert len(first) == 16 and first == second\n",
             b"    assert len(first) == 17 and first == second\n"),
        ]
    elif name == "half-transpose":
        replacements = [
            (b"assert len(objects[0])==16 and objects[0]==objects[1]\n",
             b"assert len(objects[0])==17 and objects[0]==objects[1]\n"),
        ]
    elif name in SOURCE and name != "empty-f32-view":
        replacements = [
            (b"    assert len(objects[0]) == 16 and objects[0] == objects[1]\n",
             b"    assert len(objects[0]) == 17 and objects[0] == objects[1]\n"),
            (b'        assert receipt["link_exit"] == 0 and len(receipt["units"]) == 16\n',
             b'        assert receipt["link_exit"] == 0 and len(receipt["units"]) == 17\n'),
        ]
    projection.need(len(replacements) == EXPECTED_METADATA_SITES[name],
                    "inherited metadata replacement inventory differs")
    final = replace_exact(inherited, replacements, name)
    compile(final, str(projection.RUNTIME / relative), "exec")
    report = {**report, "suite": name,
              "adapter_stage": "inherited_source_and_existing_successors",
              "following_metadata_adapter": "shared-artifact-adapter.json"}
    metadata = {
        "schema": "heptatorch.inherited-shared-artifact-adapter.v1", "suite": name,
        "original_observer": relative, "original_observer_sha256": report["original_sha256"],
        "inherited_adapter_sha256": projection.sha(inherited),
        "executed_observer_sha256": projection.sha(final),
        "metadata_replacement_sites": len(replacements),
        "metadata_replacements": [{"old": old.decode(), "new": new.decode()} for old, new in replacements],
        "original_units": 16, "required_units": 17,
        "whole_metadata_inverse_verified": True, "whole_observer_inverse_verified": True,
        "numerical_ownership_resource_and_refusal_checks_unchanged": True,
        "all_object_identities_and_cold_build_receipts_still_required": True,
        "inherited_frame_census_unchanged": True,
        "fixed_parent_reconstruction_required": True,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }
    return relative, inherited, final, report, metadata, context


def source_controls():
    projection.need(len(SUITES) == len(set(SUITES)) == 17,
                    "all seventeen non-semantic-successor observers are required")
    rows = []
    for name in SUITES:
        relative, inherited, final, report, metadata, _ = plan(name)
        projection.need(report["whole_observer_inverse_verified"], "inherited inverse required")
        for edit in metadata["metadata_replacements"]:
            try:
                replace_exact(inherited.replace(edit["old"].encode(), b"", 1),
                              [(edit["old"].encode(), edit["new"].encode())], name)
            except ValueError:
                pass
            else:
                raise ValueError("missing metadata assertion was admitted")
        if name == "reciprocal-seed-layouts":
            projection.need(final == projection.pinned(relative),
                            "the sixteen-case reciprocal seed observer must remain byte-identical")
        rows.append({"suite": name, "inherited_adapter": report, "metadata_adapter": metadata})
    projection.need(sum(row["metadata_adapter"]["metadata_replacement_sites"] for row in rows) == 10,
                    "exactly ten native build-metadata sites are expected")
    return {"schema": "heptatorch.inherited-observer-source-controls.v1",
            "status": "PASS_SOURCE_CONTROLS_ONLY", "suites": rows,
            "suite_count": 17, "metadata_replacement_sites": 10,
            "native_executed": False, "full_pytorch_rewrite_complete": False}


def main():
    projection.need(not sys.flags.optimize and len(sys.argv) >= 2,
                    "enabled assertions and an explicit inherited suite are required")
    if sys.argv[1] == "--check-source-adapters":
        print(json.dumps(source_controls(), indent=2, sort_keys=True))
        return
    name = sys.argv[1]
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--fixed-parent-source", type=Path, required=True)
    args, remaining = parser.parse_known_args(sys.argv[2:])
    output_parser = argparse.ArgumentParser(add_help=False)
    output_parser.add_argument("--output", type=Path, required=True)
    output, _ = output_parser.parse_known_args(remaining)
    parent = args.fixed_parent_source.read_bytes()
    admission = SharedAdmission(parent)
    relative, inherited, final, report, metadata, context = plan(name, admission)
    sys.argv = [sys.argv[0], *remaining]
    if name in REGULAR:
        # Reuse the bound original loader interception. This changes no
        # observer source bytes and retains each original predecessor projector.
        inherited_module("replay.py", admission).original_observer(name)
    else:
        context.update({"__name__": "__main__", "__file__": str(projection.RUNTIME / relative)})
        exec(compile(final, str(projection.RUNTIME / relative), "exec"), context)
    projection.need(args.fixed_parent_source.read_bytes() == parent and admission.calls,
                    "unchanged fixed parent and an actual full-source admission are required")
    projection.need(len({row["source_sha256"] for row in admission.calls}) == 1,
                    "all shared source admissions must bind one candidate")
    metadata.update(source_admission_calls=len(admission.calls), source_admissions=admission.calls,
                    actual_complete_source_admission=True)
    (output.output / "inherited-adapted-observer.py").write_bytes(inherited)
    (output.output / "executed-shared-observer.py").write_bytes(final)
    for filename, value in (("observer-adapter.json", report), ("shared-artifact-adapter.json", metadata)):
        (output.output / filename).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
