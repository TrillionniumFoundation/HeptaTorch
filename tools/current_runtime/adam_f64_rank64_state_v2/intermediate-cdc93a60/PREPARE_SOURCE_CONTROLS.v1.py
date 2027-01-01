#!/usr/bin/env python3
"""Derive the rank64 source builder and original bounded supervisor bindings."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = BASE / "owner/adam-f64-state-v1"

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def put(path, body):
    with path.open("xb") as stream:
        assert stream.write(body) == len(body)
    assert path.read_bytes() == body
    return pin(body)

def transform(raw, edits):
    value = raw.decode("utf-8")
    rows = []
    for before, after, count in edits:
        assert value.count(before) == count, (before, value.count(before), count)
        value = value.replace(before, after)
        rows.append({"before": before, "after": after, "occurrences": count})
    recovered = value
    for row in reversed(rows):
        assert recovered.count(row["after"]) == row["occurrences"], row["after"]
        recovered = recovered.replace(row["after"], row["before"])
    assert recovered.encode("utf-8") == raw
    return value.encode("utf-8"), rows

def main():
    patch = (HERE / "ADAM_F64_RANK64_PATCH.v1.py").read_bytes()
    patchpin = pin(patch)
    old = (OLD / "BUILD_COMPLETE_ADAM_F64_INLINE113.v1.py").read_bytes()
    assert pin(old) == {"bytes": 16389, "sha256": "453a7860f2d350c957cfb869c620090544fa9f13ad46f365d5efc7dbef7e261b"}
    edits = [
        ('PARENT_PROFILE=(118015,"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3")', 'PARENT_PROFILE=(123645,"67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6")', 1),
        ('PARENT_RUNTIME=(15866790,"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac")', 'PARENT_RUNTIME=(15868752,"fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac")', 1),
        ('PATCH=(4951,"443453814a9e0eb05b2d1e4880ae4456b212447bf1d246db9ef14c5409cd3ef9")', 'PATCH=(' + str(patchpin['bytes']) + ',"' + patchpin['sha256'] + '")', 1),
        ('NAME="current4540-adam-f64-inline-state-v1"', 'NAME="current4540-adam-f64-rank64-state-v1"', 1),
        ('OWNERS={OWNER}', 'OWNERS={OWNER,"numeric_capacity_partition_r40_v1"}', 1),
        ('ADAM_F64_STATE_PATCH.v1.py', 'ADAM_F64_RANK64_PATCH.v1.py', 3),
        ('counts=dict(functions=4540,blocks=44504,instructions=210332,units_planned=64)', 'counts=dict(functions=4540,blocks=44506,instructions=210354,units_planned=64)', 1),
        ('blocks=counts["blocks"]+2,instructions=counts["instructions"]+22', 'blocks=counts["blocks"]+0,instructions=counts["instructions"]+6', 1),
        ('==2 and nr.count(b" = ")-runtime.count(b" = ")==22', '==0 and nr.count(b" = ")-runtime.count(b" = ")==6', 1),
        ('new_blocks=2,new_operations=22', 'new_blocks=0,new_operations=6', 2),
        ('added_blocks=2,added_operations=22', 'added_blocks=0,added_operations=6', 1),
        ('new_F64_rank_scope=[0,4]', 'new_F64_rank_scope=[0,64]', 1),
        ('all4537', 'all4536', 3),
        ('all63_other', 'all62_other', 1),
        ('all_other63', 'all_other62', 1),
        ('all other63', 'all other62', 1),
        ('three complete originals in exact unit26', 'four complete originals in exact unit26 and numeric unit', 1),
        ('exact two blocks/twenty-two operations', 'exact zero new blocks/six new operations', 1),
        ('only runtime/unit26/manifest/profile change', 'only runtime/unit26/numeric unit/manifest/profile change', 1),
        ('heptatorch.adam-f64.complete113-source.v1', 'heptatorch.adam-f64-rank64.complete113-source.v1', 1),
        ('heptatorch.adam-f64.three-functions.complete-source-inverse.v1', 'heptatorch.adam-f64-rank64.four-functions.complete-source-inverse.v1', 1),
        ('heptatorch.adam-f64.inline-state-source.v1', 'heptatorch.adam-f64.rank64-state-source.v1', 1),
        ('PASS_ADAM_F64_INLINE_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY', 'PASS_ADAM_F64_RANK64_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY', 1),
        ('Extend three public Adam state bodies for F64 rank0..4 on fixed38b5 MOV32 complete113; no native/VM execution.', 'Extend four typed Adam state bodies to F64 rank0..64 over fixed fce3c16f complete113; no native/VM execution.', 1),
    ]
    new, relations = transform(old, edits)
    builderpin = put(HERE / "BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py", new)
    beforeouter = (OLD / "RUN_SOURCE_COMPONENT_ONCE.v1.py").read_bytes()
    assert pin(beforeouter) == {"bytes": 2951, "sha256": "55f9b5543d46ca14b467badec01fc530de3b2b576b855e3067fa82307f4ea5aa"}
    pairs = [
        ('BUILD_COMPLETE_ADAM_F64_INLINE113.v1.py', 'BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py', 1),
        ('ADAM_F64_STATE_PATCH.v1.py', 'ADAM_F64_RANK64_PATCH.v1.py', 1),
        ('/integration38b5-mov32-v1/package', '/owner/adam-f64-state-v1/source-v1/package', 1),
        ('(16389,"453a7860f2d350c957cfb869c620090544fa9f13ad46f365d5efc7dbef7e261b")', '(' + str(builderpin['bytes']) + ',"' + builderpin['sha256'] + '")', 1),
        ('(4951,"443453814a9e0eb05b2d1e4880ae4456b212447bf1d246db9ef14c5409cd3ef9")', '(' + str(patchpin['bytes']) + ',"' + patchpin['sha256'] + '")', 1),
        ('PASS_ADAM_F64_INLINE_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY', 'PASS_ADAM_F64_RANK64_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY', 1),
    ]
    newouter, outerrelations = transform(beforeouter, pairs)
    outerpin = put(HERE / "RUN_SOURCE_COMPONENT_ONCE.v1.py", newouter)
    relation = {
        "schema": "heptatorch.root-f64-rank64.source-control-complete-inverse.v1",
        "original_builder": pin(old), "candidate_builder": builderpin,
        "original_builder_complete_utf8": old.decode(), "candidate_builder_complete_utf8": new.decode(),
        "builder_edits": relations, "original_outer": pin(beforeouter), "candidate_outer": outerpin,
        "original_outer_complete_utf8": beforeouter.decode(), "candidate_outer_complete_utf8": newouter.decode(),
        "outer_edits": outerrelations, "patch": patchpin,
        "whole_forward_and_reverse": True, "source_resource_limits_unchanged": True,
        "original_14_native_caps_unchanged": True, "numerical_code_executed": False,
    }
    put(HERE / "COMPLETE_SOURCE_CONTROL_RELATION.json", (json.dumps(relation, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"builder": builderpin, "outer": outerpin, "patch": patchpin, "whole_inverse": True}))

if __name__ == "__main__":
    main()
