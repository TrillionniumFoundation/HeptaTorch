"""Three complete HIA body specializations with explicit byte inverses."""
import hashlib

EDITS = {
    "rankn_minmax_tensor": (
        ("rankn_minmax_tensor", "rankn_bool_bitwise_promoted_tensor", 1),
        ("rankn_minmax_common_tensor", "rankn_bool_bitwise_common_tensor", 1),
    ),
    "rankn_minmax_common_tensor": (
        ("rankn_minmax_common_tensor", "rankn_bool_bitwise_common_tensor", 1),
        ("rankn_minmax_fill", "rankn_bool_bitwise_fill", 1),
    ),
    "rankn_minmax_fill": (
        ("rankn_minmax_fill", "rankn_bool_bitwise_fill", 1),
        ("rankn_minmax_value", "rankn_bool_bitwise_value", 1),
        ('v11:u64 = call(v0,v1,v2,v3) {"function":"rankn_minmax_run"}',
         'v11:u64 = const() {"value":0}', 1),
    ),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def specialize(functions):
    results, proofs = {}, {}
    for name, edits in EDITS.items():
        original = functions[name]
        value = original
        for before, after, count in edits:
            a, b = before.encode(), after.encode()
            need(value.count(a) == count and b not in value, "exact whole-body forward site: " + name)
            value = value.replace(a, b)
        inverse = value
        for before, after, count in reversed(edits):
            a, b = before.encode(), after.encode()
            need(inverse.count(b) == count, "exact whole-body inverse site: " + name)
            inverse = inverse.replace(b, a)
        need(inverse == original, "entire original native body restores: " + name)
        target = edits[0][1]
        results[target] = value
        proofs[target] = dict(original_function=name, original_sha256=hashlib.sha256(original).hexdigest(),
            derived_sha256=hashlib.sha256(value).hexdigest(), complete_original_body_inverse=True,
            edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
    return results, proofs
