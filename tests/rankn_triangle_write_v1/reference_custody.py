#!/usr/bin/env python3
"""Bind every actual write observation to the complete unchanged private interpreter."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "triangle_owned_training_v1/reference_custody.py"
ORIGINAL_SHA = "e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04"


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("complete original private-interpreter custody reader")
    old_counts = original[original.index(b"    expected_counts = "):
                          original.index(b'    need(read(evidence / "owned-reference-read.json")')]
    new_counts = b'''    expected_counts = dict(success=sum(row["outcome"]["status"] == "success" for row in rows),
        error=sum(row["outcome"]["status"] == "error" for row in rows), backward_success=0, backward_error=0)
    need(expected_counts["success"] + expected_counts["error"] == 6660
         and report["counts"] == provenance["counts"] == expected_counts,
         "every literal actual outcome, without a preselected success population")
'''
    old_totals = original[original.index(b"    totals = "):
                          original.index(b'    bind(reference / "report.json"')]
    new_totals = b'''    scopes = {}
    for name, bounded in (("bounded", True), ("diagnostic", False)):
        selected = [row for row in rows if row["recipe"]["bounded_contract"] is bounded]
        scopes[name] = dict(cases=len(selected),
            success=sum(row["outcome"]["status"] == "success" for row in selected),
            error=sum(row["outcome"]["status"] == "error" for row in selected),
            warnings=sum(len(row["outcome"]["warnings"]) for row in selected))
    need(scopes["bounded"]["cases"] == 5580 and scopes["diagnostic"]["cases"] == 1080,
         "all fixed bounded cases and all fixed overlap diagnostics retained")
    versions = {}
    for label in ("source", "destination"):
        deltas = [row["after"][label]["version"] - row["before"][label]["version"] for row in rows]
        versions[label] = {str(delta): deltas.count(delta) for delta in sorted(set(deltas))}
    categories = {}
    for name in sorted({row["recipe"]["category"] for row in rows}):
        selected = [row for row in rows if row["recipe"]["category"] == name]
        categories[name] = {status: sum(row["outcome"]["status"] == status for row in selected)
                            for status in ("success", "error")}
    totals = dict(scopes=scopes, categories=categories, observed_version_deltas=versions,
        raw_bool_cases=sum(row["recipe"]["raw_bool"] for row in rows),
        returned_destination=sum(row["outcome"].get("result_is_destination", False) for row in rows),
        error_source_state_changed=sum(row["outcome"]["status"] == "error" and
            row["before"]["source"] != row["after"]["source"] for row in rows),
        error_destination_state_changed=sum(row["outcome"]["status"] == "error" and
            row["before"]["destination"] != row["after"]["destination"] for row in rows))
    need(totals["raw_bool_cases"] == 576, "all fixed noncanonical Bool observations retained")
'''
    old_bind = b'    bind(HERE / "reference_custody.py", identity(HERE / "reference_custody.py"))\n'
    edits = (
        (old_counts, new_counts, 1), (old_totals, new_totals, 1),
        (old_bind, old_bind + b'    bind(ORIGINAL_CUSTODY, identity(ORIGINAL_CUSTODY))\n', 1),
        (b"training48_custody", b"triangle_write_custody", 2),
        (b"owned-reference", b"write-reference", 2),
        (b'len(rows) == len(recipes) == report["cases"] == 48',
         b'len(rows) == len(recipes) == report["cases"] == 6660', 1),
        (b"cases=48", b"cases=6660", 1),
        (b"TRIANGLE_OWNED_TRAINING_REFERENCE", b"TRIANGLE_WRITE_REFERENCE", 2),
        (b"TRAINING48_REFERENCE", b"WRITE6660_REFERENCE", 1),
        (b"triangle-owned-training.complete-reference-custody", b"rankn-triangle-write.complete-reference-custody", 1),
        (b"training=totals", b"observed_outcomes=totals", 1),
        (b'"training"', b'"observed_outcomes"', 1),
        (b"native_training_qualified", b"native_write_qualified", 1),
        (b'"Bind complete actual training observations to the unchanged private interpreter."',
         b'"Bind complete actual write observations to the unchanged private interpreter."', 1),
    )
    source = original
    for before, after, count in edits:
        if source.count(before) != count or after in source:
            raise ValueError("exact counted complete write custody derivation: " + repr(before[:80]))
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        if inverse.count(after) != count:
            raise ValueError("exact complete private custody derivation inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original:
        raise ValueError("entire original private interpreter and dependency predicates recovered unchanged")
    return source


_namespace = dict(__name__="heptatorch_triangle_write_reference_custody", __file__=str(HERE / "reference_custody.py"),
                  ORIGINAL_CUSTODY=ORIGINAL)
exec(compile(derive(), str(HERE / "derived-reference-custody.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
