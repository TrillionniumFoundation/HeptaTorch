#!/usr/bin/env python3
"""Add the separately identified high-rank ordinary-moment dtype entry."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "v2"

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def put(path, raw):
    with path.open("xb") as f:
        assert f.write(raw) == len(raw)
    assert path.read_bytes() == raw
    return pin(raw)

def apply(raw, edits):
    text = raw.decode()
    for a, z, count in edits:
        assert text.count(a) == count, (a, text.count(a), count)
        text = text.replace(a, z)
    reverse = text
    for a, z, count in reversed(edits):
        assert reverse.count(z) == count, (z, reverse.count(z), count)
        reverse = reverse.replace(z, a)
    assert reverse.encode() == raw
    return text.encode()

def main():
    OUT.mkdir(exist_ok=False)
    oldpatch = (ROOT / "ADAM_F64_RANK64_PATCH.v1.py").read_bytes()
    assert pin(oldpatch) == {"bytes": 3446, "sha256": "43b81c23c7793ceaafd2d8b88317d358cd1dbe5dcff27fcccd305bc395649c55"}
    before = '  adam_pub_typeok:bool = compare.eq(adam_pub_dtype,adam_pub_F32)\n'
    after = ('  adam_pub_f32_ok:bool = compare.eq(adam_pub_dtype,adam_pub_F32)\n'
             '  adam_pub_F64:u64 = const() {"value":4}\n'
             '  adam_pub_f64_ok:bool = compare.eq(adam_pub_dtype,adam_pub_F64)\n'
             '  adam_pub_typeok:bool = bool.or(adam_pub_f32_ok,adam_pub_f64_ok)\n')
    marker = '\ndef pin(body):\n'
    extra = '\nEDITS["adam_public_state_tensor_r46_v1"].append((' + repr(before) + ', ' + repr(after) + '))\n'
    patchedits = [(marker, extra + marker, 1)]
    patch = apply(oldpatch, patchedits)
    pp = put(OUT / "ADAM_F64_RANK64_PATCH.v2.py", patch)
    oldbuilder = (ROOT / "BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py").read_bytes()
    assert pin(oldbuilder) == {"bytes": 16467, "sha256": "ab4f9024b99d3ced1028fed6b900bcae3135bf914f830538da351cd09b78b66e"}
    builderedits = [
        ('PATCH=(3446,"43b81c23c7793ceaafd2d8b88317d358cd1dbe5dcff27fcccd305bc395649c55")', 'PATCH=(' + str(pp['bytes']) + ',"' + pp['sha256'] + '")', 1),
        ('ADAM_F64_RANK64_PATCH.v1.py', 'ADAM_F64_RANK64_PATCH.v2.py', 3),
        ('NAME="current4540-adam-f64-rank64-state-v1"', 'NAME="current4540-adam-f64-rank64-state-v2"', 1),
        ('instructions=counts["instructions"]+6', 'instructions=counts["instructions"]+9', 1),
        ('nr.count(b" = ")-runtime.count(b" = ")==6', 'nr.count(b" = ")-runtime.count(b" = ")==9', 1),
        ('new_operations=6', 'new_operations=9', 2),
        ('added_operations=6', 'added_operations=9', 1),
        ('exact zero new blocks/six new operations', 'exact zero new blocks/nine new operations', 1),
    ]
    builder = apply(oldbuilder, builderedits)
    bp = put(OUT / "BUILD_COMPLETE_ADAM_F64_RANK64_113.v2.py", builder)
    oldouter = (ROOT / "RUN_SOURCE_COMPONENT_ONCE.v1.py").read_bytes()
    assert pin(oldouter) == {"bytes": 2962, "sha256": "68644fc758dc16fec0a9daca48893911292728c9fb72d8034a5758537dab10c3"}
    outeredits = [
        ('BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py', 'BUILD_COMPLETE_ADAM_F64_RANK64_113.v2.py', 1),
        ('ADAM_F64_RANK64_PATCH.v1.py', 'ADAM_F64_RANK64_PATCH.v2.py', 1),
        ('(16467,"ab4f9024b99d3ced1028fed6b900bcae3135bf914f830538da351cd09b78b66e")', '(' + str(bp['bytes']) + ',"' + bp['sha256'] + '")', 1),
        ('(3446,"43b81c23c7793ceaafd2d8b88317d358cd1dbe5dcff27fcccd305bc395649c55")', '(' + str(pp['bytes']) + ',"' + pp['sha256'] + '")', 1),
    ]
    outer = apply(oldouter, outeredits)
    op = put(OUT / "RUN_SOURCE_COMPONENT_ONCE.v2.py", outer)
    report = {
        "schema": "heptatorch.adam-f64-rank64-v2.complete-control-source-inverse.v1",
        "reason": "The previous source retained an F32-only rankn_type ordinary-moment entry before its typed meta check. Explicit F32/F64 admission is required there too.",
        "new_rankn_type_hunk": {"before": before, "after": after},
        "controls": [{"role": role, "before": pin(a), "after": pin(z), "before_complete_utf8": a.decode(), "after_complete_utf8": z.decode(), "edits": [{"before": l, "after": r, "count": n} for l, r, n in edits]} for role, a, z, edits in [("patch", oldpatch, patch, patchedits), ("builder", oldbuilder, builder, builderedits), ("outer", oldouter, outer, outeredits)]],
        "all_forward_and_reverse_equal": True,
        "original_resource_limits_unchanged": True,
        "previous_cdc93a60_source_and_native65_preserved": True,
        "previous_native_application_run": False,
        "new_native_application_run": False,
    }
    put(OUT / "COMPLETE_V1_TO_V2_CONTROL_RELATIONS.json", (json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"patch": pp, "builder": bp, "outer": op, "additional_operations": 3, "changed_source_bodies": 4}))

if __name__ == "__main__":
    main()
