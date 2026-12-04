#!/usr/bin/env python3
"""Adversarial source-only controls for the exact800-to-fixed858 successor."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("checked_source_successor", HERE / "source_successor.py")
successor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(successor)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "candidate-source", "parent-profile-root", "candidate-profile-root", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    successor.need(not sys.flags.optimize, "predicates must remain enabled")
    sys.addaudithook(successor.prohibit_execution)
    inputs = successor.Inputs()
    parent = inputs.bind(a.parent_source, successor.PARENT_SOURCE)
    candidate = inputs.bind(a.candidate_source, successor.SOURCE)
    report = successor.source_report(parent, candidate, inputs.bind)
    profiles = successor.profile_report(a.parent_profile_root, a.candidate_profile_root, inputs.bind)
    fixed = successor.contract(inputs.bind)
    header, bodies = successor.parse(candidate)
    rows = []

    def rejection(name, operation):
        try:
            operation()
        except ValueError as error:
            rows.append({"name": name, "status": "PASS_REJECTED", "reason": str(error)})
        else:
            raise AssertionError("invalid source was admitted: " + name)

    def alter_body(name):
        return candidate.replace(bodies[name], bodies[name] + b"\n", 1)

    def poisoned(path, transform):
        path = Path(path)
        def bind(requested, expected=None):
            # Deliberately ignore the caller's digest on this one input. The
            # succession checker must verify the returned bytes independently.
            raw = inputs.bind(requested)
            return transform(raw) if Path(requested) == path else raw
        return bind

    rejection("wrong_parent_source", lambda: successor.source_report(parent + b"\n", candidate))
    scalar = b'  v11:u64 = call(v6,v7) {"function":"scalar_add_preserving_bits"}'
    merge = b'  v142:u64 = call(v141,v126) {"function":"scalar_add_preserving_bits"}'
    successor.need(candidate.count(scalar) == candidate.count(merge) == 1, "exact two correction anchors")
    forward_only = candidate.replace(merge, merge.replace(b'"scalar_add_preserving_bits"', b'"addf"'), 1)
    uncorrected = forward_only.replace(scalar, scalar.replace(b'"scalar_add_preserving_bits"', b'"addf"'), 1)
    successor.need(successor.sha(forward_only) == "334716a54a0a2cb0cdea74072648893372e59318cb0dd56aa84457d832be25d4",
                   "actual intermediate source recovered")
    successor.need(successor.sha(uncorrected) == "4003b18743e6e21c8662401d3f5bc4e02dcf382c0db18c44b7801f768d225f55",
                   "actual expanded source recovered")
    rejection("reject_forward_only334716", lambda: successor.restore_source(forward_only))
    rejection("reject_uncorrected4003", lambda: successor.restore_source(uncorrected))
    added = next(iter(fixed["added_functions"]))
    rejection("missing_declared_helper", lambda: successor.restore_source(candidate.replace(bodies[added], b"", 1)))
    rejection("duplicate_declared_helper", lambda: successor.restore_source(candidate + bodies[added]))
    retained = next(name for name in fixed["parent_function_order"] if name not in fixed["changed_functions"])
    rejection("changed_retained_body", lambda: successor.restore_source(alter_body(retained)))
    rejection("changed_declared_body", lambda: successor.restore_source(alter_body("scalar_binary")))
    names = list(bodies)
    names[0], names[1] = names[1], names[0]
    reordered = header + b"".join(bodies[name] for name in names)
    rejection("changed_function_order", lambda: successor.restore_source(reordered))
    rejection("modified_frozen_parent_fragment", lambda: successor.restore_source(
        candidate, poisoned(HERE / "parent-changed.hepta", lambda raw: raw + b"\n")))
    rejection("modified_contract", lambda: successor.restore_source(
        candidate, poisoned(HERE / "contract.json", lambda raw: raw + b"\n")))

    def changed_manifest(raw, object_pin=False):
        value = json.loads(raw)
        if object_pin:
            value["units"][1]["expected_object_sha256"] = "0" * 64
        else:
            value["expected_native_sha256"] = "0" * 64
        return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()

    rejection("wrong_parent_image_pin", lambda: successor.profile_report(
        a.parent_profile_root, a.candidate_profile_root,
        poisoned(a.parent_profile_root / "manifest.json", changed_manifest)))
    rejection("wrong_candidate_object_pin", lambda: successor.profile_report(
        a.parent_profile_root, a.candidate_profile_root,
        poisoned(a.candidate_profile_root / "manifest.json", lambda raw: changed_manifest(raw, True))))
    candidate_unit = a.candidate_profile_root / fixed["candidate"]["manifest"]["units"][1]["path"]
    rejection("modified_candidate_unit", lambda: successor.profile_report(
        a.parent_profile_root, a.candidate_profile_root,
        poisoned(candidate_unit, lambda raw: raw + b"\n")))
    successor.need(len(rows) == 13 and all(row["status"] == "PASS_REJECTED" for row in rows),
                   "all source admission negative controls required")
    result = {"schema": "heptatorch.current800-fixed858-source-controls.v1",
              "status": "PASS_SOURCE_ADMISSION_CONTROLS_ONLY", "controls": rows,
              "control_count": len(rows), "source_report": report,
              "complete_parent_and_candidate_profiles_checked": True,
              "parent_manifest_sha256": profiles["profiles"]["parent"]["manifest_sha256"],
              "candidate_manifest_sha256": profiles["profiles"]["candidate"]["manifest_sha256"],
              "inputs": inputs.finish(), "repository_fixtures_modified": False,
              "compiler_executed": False, "native_executed": False, "Torch_executed": False,
              "runtime_qualification_transferred": False, "full_pytorch_rewrite_complete": False}
    with a.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "control_count": len(rows)}, sort_keys=True))


if __name__ == "__main__":
    main()
