#!/usr/bin/env python3
"""Whole-function specializations for the rank-N leaf matmul graph.

The caller supplies the fully pinned current runtime. No original body is
edited in place: every specialization receives a new name and carries the
complete old text, every replacement and an exact reverse reconstruction.
"""
import hashlib
import re

PREFIX = "ranknmmad3128_"

def pin(source):
    raw = source.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def emit_derived(originals):
    additions, inverses = {}, []

    def clone(name, suffix, calls=None, changes=()):
        before = originals[name]
        target = PREFIX + suffix
        if not before.startswith("fn " + name + "("):
            raise ValueError("whole original declaration " + name)
        edits = [("fn " + name + "(", "fn " + target + "(")]
        for old, new in (calls or {}).items():
            edits.append(('"function":"' + old + '"', '"function":"' + new + '"'))
        edits.extend(changes)
        source, actual = before, []
        for old, new in edits:
            count = source.count(old)
            if count == 0 or old == new or new in source:
                raise ValueError(("exact reversible replacement", name, old, new, count))
            source = source.replace(old, new)
            actual.append({"before": old, "after": new, "occurrences": count})
        recovered = source
        for edit in reversed(actual):
            if recovered.count(edit["after"]) != edit["occurrences"]:
                raise ValueError("whole reverse occurrence " + name)
            recovered = recovered.replace(edit["after"], edit["before"])
        if recovered != before or target in additions or target in originals:
            raise ValueError("complete old function inverse " + name)
        additions[target] = source
        inverses.append({"old_name": name, "new_name": target,
            "old": pin(before), "new": pin(source), "edits": actual,
            "complete_original": before, "whole_inverse": True})

    # Keep every original geometry/hold/Storage/Version/extent/census check.
    # These 12 graph/gradient fields are checked semantically in emit_state
    # rather than being forced to zero by the original no-history geometry.
    folds = [
        ("v162", "v158", "v161", 40), ("v166", "v162", "v165", 48),
        ("v170", "v166", "v169", 56), ("v174", "v170", "v173", 88),
        ("v178", "v174", "v177", 208), ("v198", "v194", "v197", 280),
        ("v202", "v198", "v201", 288), ("v214", "v210", "v213", 328),
        ("v218", "v214", "v217", 360), ("v222", "v218", "v221", 384),
        ("v226", "v222", "v225", 392), ("v230", "v226", "v229", 400)]
    changes = []
    original_geometry = originals["u1524_rankn_leaf_geometry_valid"]
    for result, previous, field_value, field in folds:
        old = "  " + result + ":u64 = bit.or(" + previous + "," + field_value + ")\n"
        new = "  " + result + ":u64 = bit.or(" + previous + ",v150)\n"
        if original_geometry.count(old) != 1:
            raise ValueError(("exact old geometry fold", field))
        changes.append((old, new))
    clone("u1524_rankn_leaf_geometry_valid", "geometry", changes=changes)

    clone("typed_autograd217_binding_valid", "binding", {
        "typed_autograd217_gradient_valid": PREFIX + "gradient",
        "typed_autograd217_shape_equal": PREFIX + "shape_equal"})
    clone("rankn_clone_ad_allocate", "allocate", {
        "rankn_clone_ad_allocate_admit": PREFIX + "allocate_admit",
        "rankn_clone_common_fill": PREFIX + "zero_fill"})
    clone("ranknmm_restore_v1_tensor", "tensor", {
        "ranknmm_restore_v1_admit": PREFIX + "admit"})

    # The complete original indexing calculation ends at v48. Return that
    # checked byte address instead of loading/casting its value; keep all
    # original rank, broadcast, offset and capacity branches unchanged.
    original_value = originals["ranknmm_restore_v1_value"]
    beginning = '  v49:u64 = call(read_s,v48,v40) {"function":"typed_load"}\n'
    ending = "block bad(bad_s:mutbuf)\n"
    if original_value.count(beginning) != 1 or original_value.count(ending) != 1:
        raise ValueError("complete original matrix-address block boundary")
    tail = original_value[original_value.index(beginning):original_value.index(ending)]
    if not tail.endswith("  ret(raw_word)\n"):
        raise ValueError("whole original value load and typed conversion")
    clone("ranknmm_restore_v1_value", "matrix_address",
          changes=[(tail, "  ret(v48)\n")])

    clone("f64mmad2806_record_body", "record_body", {
        "matmul_copy_side": PREFIX + "copy_side"})
    clone("f64mmad2806_history_original_record", "record", {
        "f64mmad2806_record_body": PREFIX + "record_body"})
    clone("typed_autograd217_accumulate", "accumulate", {
        "u1542_rankn_adview_base_valid": PREFIX + "leaf",
        "typed_autograd217_gradient_valid": PREFIX + "gradient",
        "typed_autograd217_shape_equal": PREFIX + "shape_equal",
        "typed_autograd217_binding_valid": PREFIX + "binding",
        "leaflayout2849_accumulate_fill": PREFIX + "accumulate_fill"})
    clone("typed_autograd217_retained_publish", "retained_publish", {
        "typed_autograd217_public_valid": PREFIX + "any"})
    clone("typed_autograd217_publish", "publish", {
        "typed_autograd217_public_valid": PREFIX + "any",
        "typed_autograd217_retained_publish": PREFIX + "retained_publish"})
    clone("typed_autograd217_grad_get", "grad_get", {
        "u1542_rankn_adview_base_valid": PREFIX + "leaf",
        "typed_autograd217_publish": PREFIX + "publish"})

    for item in inverses:
        recovered = additions[item["new_name"]]
        for edit in reversed(item["edits"]):
            if recovered.count(edit["after"]) != edit["occurrences"]:
                raise ValueError("final reverse census")
            recovered = recovered.replace(edit["after"], edit["before"])
        if recovered != originals[item["old_name"]]:
            raise ValueError("final complete inverse")
    if any(re.findall(r"^fn (\w+)\(", body, re.M) != [name]
           for name, body in additions.items()):
        raise ValueError("each specialization has one complete function")
    return additions, inverses
