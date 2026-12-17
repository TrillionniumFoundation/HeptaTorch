"""Whole native unary templates, each restored by an exact inverse."""
import hashlib
import importlib.util
from pathlib import Path

PREFIX = "rankn_typed_classify_"
PREVIOUS = Path(__file__).resolve().parent.parent / "rankn_logical_not_v2/derive.py"
PREVIOUS_SHA256 = "5f99a06f86c55a35890f809d4e160da015c48a2b465d7f88bc90f6d282fcc1ad"
if hashlib.sha256(PREVIOUS.read_bytes()).hexdigest() != PREVIOUS_SHA256:
    raise ValueError("complete frozen unary derivation changed")
spec = importlib.util.spec_from_file_location("typed_classify_frozen_unary_derivation", PREVIOUS)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
rewrite = original.rewrite


def recipes():
    return [
        ("rankn_logical_not_common_tensor", PREFIX + "common_tensor",
         {"rankn_logical_not_fill": PREFIX + "fill", "rankn_minmax_layout": PREFIX + "layout"},
         [(b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides) {"function":"rankn_typed_classify_layout"}',
           b'call(st_s,st_left,st_right,st_rank,st_shape,output_strides,st_action) {"function":"rankn_typed_classify_layout"}')]),
        ("rankn_logical_not_fill", PREFIX + "fill", {"rankn_logical_not_value": PREFIX + "value"}, []),
        ("rankn_logical_not_emit_response", PREFIX + "emit_response", {},
         [(b'{"value":60026}', b'{"value":60027}')]),
        ("rankn_logical_not_command", PREFIX + "command",
         {"rankn_logical_not_common_tensor": PREFIX + "common_tensor",
          "rankn_logical_not_emit_response": PREFIX + "emit_response"},
         [(b'ac_ceiling:u64 = const() {"value":1}', b'ac_ceiling:u64 = const() {"value":3}')]),
    ]


def specialize(functions):
    return {new: rewrite(functions[old], {old: new, **mapping}, changes)
            for old, new, mapping, changes in recipes()}


def records(functions):
    result = []
    for old, new, mapping, changes in recipes():
        before = functions[old]
        after = rewrite(before, {old: new, **mapping}, changes)
        result.append(dict(original=old, derived=new, original_sha256=hashlib.sha256(before).hexdigest(),
                           derived_sha256=hashlib.sha256(after).hexdigest(),
                           complete_original_inverse=True, token_mapping={old: new, **mapping},
                           exact_changes=[dict(before=a.decode(), after=b.decode()) for a, b in changes]))
    return result


def wrapper(previous):
    return rewrite(previous, {
        "rankn_logical_not_command": PREFIX + "command",
        "rankn_logical_not_previous_command": PREFIX + "previous_command",
    }, [(b'{"value":60026}', b'{"value":60027}')])
