#!/usr/bin/env python3
"""Typed F64 rank-5..64 state admission over the fixed inline Adam increment."""
import hashlib

TARGETS = (
    "owned_rankn_adam_counts",
    "adam_public_state_command_r46_v1",
    "adam_public_state_bind_r46_v1",
    "adam_public_state_tensor_r46_v1",
)
CALLEES = ()
EXPECTED = {
    "owned_rankn_adam_counts": (2230, "2c51c6fc434547587478ecfae6cac93b91cdc98597186850315b09229d8d7cc3"),
    "adam_public_state_command_r46_v1": (9237, "805cb31ad37d8dcbe80e30080f3b7fa6db8e5ed6f57383e92d8e313c370c3e88"),
    "adam_public_state_bind_r46_v1": (13840, "0c71a45fad63edecd6769d5f5003c2d5f5e4b066c931a09acee839319df8b9f7"),
    "adam_public_state_tensor_r46_v1": (9612, "05aab377eea445e42e9123b654ecec86caabed91560f49cefbf2fbe94968107c"),
}
EDITS = {
    "owned_rankn_adam_counts": [
        ('  f32:bool = compare.eq(dtype,zero)\n',
         '  f32:bool = compare.eq(dtype,zero)\n'
         '  f64_code:u64 = const() {"value":4}\n'
         '  f64:bool = compare.eq(dtype,f64_code)\n'
         '  real_dtype:bool = bool.or(f32,f64)\n'),
        ('  type_ok:bool = bool.and(high,f32)\n',
         '  type_ok:bool = bool.and(high,real_dtype)\n'),
    ],
    "adam_public_state_command_r46_v1": [
        ('  adam_f64_inline:bool = compare.le(adam_new_v51,adam_f64_code)\n',
         '  adam_f64_rank_limit:u64 = const() {"value":64}\n'
         '  adam_f64_inline:bool = compare.le(adam_new_v51,adam_f64_rank_limit)\n'),
    ],
    "adam_public_state_bind_r46_v1": [
        ('  adam_f64_inline:bool = compare.le(adam_new_v27,adam_f64_code)\n',
         '  adam_f64_rank_limit:u64 = const() {"value":64}\n'
         '  adam_f64_inline:bool = compare.le(adam_new_v27,adam_f64_rank_limit)\n'),
    ],
    "adam_public_state_tensor_r46_v1": [
        ('  adam_f64_inline:bool = compare.le(wide_r,adam_f64_code)\n',
         '  adam_f64_rank_limit:u64 = const() {"value":64}\n'
         '  adam_f64_inline:bool = compare.le(wide_r,adam_f64_rank_limit)\n'),
    ],
}

EDITS["adam_public_state_tensor_r46_v1"].append(('  adam_pub_typeok:bool = compare.eq(adam_pub_dtype,adam_pub_F32)\n', '  adam_pub_f32_ok:bool = compare.eq(adam_pub_dtype,adam_pub_F32)\n  adam_pub_F64:u64 = const() {"value":4}\n  adam_pub_f64_ok:bool = compare.eq(adam_pub_dtype,adam_pub_F64)\n  adam_pub_typeok:bool = bool.or(adam_pub_f32_ok,adam_pub_f64_ok)\n'))

def pin(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def derive(old):
    if set(old) != set(TARGETS):
        raise ValueError("exact four original bodies required")
    new, relations = {}, []
    for name in TARGETS:
        before = old[name]
        if (len(before), hashlib.sha256(before).hexdigest()) != EXPECTED[name]:
            raise ValueError("complete original body pin: " + name)
        original = before.decode("utf-8")
        after = original
        for left, right in EDITS[name]:
            if after.count(left) != 1:
                raise ValueError("unique original hunk: " + name)
            after = after.replace(left, right, 1)
        restored = after
        for left, right in reversed(EDITS[name]):
            if restored.count(right) != 1:
                raise ValueError("unique reverse hunk: " + name)
            restored = restored.replace(right, left, 1)
        if restored != original or after.split("\n", 1)[0] != original.split("\n", 1)[0]:
            raise ValueError("whole body inverse and unchanged ABI")
        new[name] = after.encode("utf-8")
        relations.append({
            "name": name, "before": pin(before), "after": pin(new[name]),
            "before_body": original, "after_body": after,
            "edits": [{"before": a, "after": z, "count": 1} for a, z in EDITS[name]],
            "complete_forward_inverse": True,
        })
    return new, relations
