#!/usr/bin/env python3
"""Combine the complete2478 retention source with the exact2449 rank-N F64 kernels."""
import hashlib
import re
PARENT_SHA = "bc4961f840f453372c9a8e5d2d05d93ab56d188e3511f54f8d67c39b7db4e2b7"
PARENT_BYTES = 7828961
COMMAND_SHA = "0d63f03be02cae89e0b38da0772e8b88bbda90382f0c438873beeedcf6809076"
VALUE_SHA = "0cd6ee04013db074e0020597daa9076bcd8d4183185efc50bad9e7cad584bf0a"
PREFIX = "rankn_trans64_2449_"
COMMAND_BEFORE = b"  operation_valid:bool = bool.and(above_floor,below_ceiling)\n"
COMMAND_AFTER = b'''  legacy_valid:bool = bool.and(above_floor,below_ceiling)
  math_first:u64 = const() {"value":12}
  math_last:u64 = const() {"value":15}
  math_above:bool = compare.ge(operation,math_first)
  math_below:bool = compare.le(operation,math_last)
  math_valid:bool = bool.and(math_above,math_below)
  operation_valid:bool = bool.or(legacy_valid,math_valid)
'''
WRAPPER = b'''fn rankn_f64_unary_value(action:u64,word:u64) -> (u64) effects(read,write,trap) entry(start)
block start(action:u64,word:u64)
  first:u64 = const() {"value":12}
  last:u64 = const() {"value":15}
  lower:bool = compare.ge(action,first)
  upper:bool = compare.le(action,last)
  selected:bool = bool.and(lower,upper)
  branch selected math(action,word) previous(action,word)
block math(ma_action:u64,ma_word:u64)
  result:u64 = call(ma_word,ma_action) {"function":"trans64_2448_word"}
  ret(result)
block previous(pr_action:u64,pr_word:u64)
  previous_result:u64 = call(pr_action,pr_word) {"function":"rankn_trans64_2449_previous_value"}
  ret(previous_result)
end
'''

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def functions(raw):
    marks = list(re.finditer(rb"^fn (\w+)\(", raw, re.M))
    result = {m[1].decode(): raw[m.start():marks[i+1].start() if i+1<len(marks) else len(raw)] for i,m in enumerate(marks)}
    if len(result) != len(marks):
        raise ValueError("unique entire function definitions")
    return result

def once(raw, before, after):
    if not before or raw.count(before) != 1:
        raise ValueError("one complete counted edit: " + repr(before[:128]))
    return raw.replace(before, after)

def generate(parent):
    if len(parent) != PARENT_BYTES or sha(parent) != PARENT_SHA:
        raise ValueError("entire fixed2478 native source")
    original = functions(parent)
    if len(original) != 2478 or PREFIX.encode() in parent:
        raise ValueError("entire fixed2478 function census and fresh prefix")
    command, value = original["rankn_f64_unary_command"], original["rankn_f64_unary_value"]
    if sha(command) != COMMAND_SHA or sha(value) != VALUE_SHA:
        raise ValueError("complete original dispatcher and scalar selector")
    changed_command = once(command, COMMAND_BEFORE, COMMAND_AFTER)
    if once(changed_command, COMMAND_AFTER, COMMAND_BEFORE) != command:
        raise ValueError("entire original command inverse")
    alias = once(value, b"fn rankn_f64_unary_value(", b"fn rankn_trans64_2449_previous_value(")
    if once(alias, b"fn rankn_trans64_2449_previous_value(", b"fn rankn_f64_unary_value(") != value:
        raise ValueError("entire original scalar selector alias")
    source = once(once(parent, command, changed_command), value, WRAPPER) + alias
    restored = once(once(source[:-len(alias)], WRAPPER, value), changed_command, command)
    current = functions(source)
    changes = [name for name in original if original[name] != current[name]]
    if restored != parent or len(current) != 2479 or set(changes) != {"rankn_f64_unary_command", "rankn_f64_unary_value"}:
        raise ValueError("complete2478 inverse, exact2479 census and two changed definitions")
    retained = ("rankn_f64_unary_tensor", "rankn_f64_unary_fill", "rankn_f64_unary_emit_response",
                "rankn_f64_binary_admit", "rankn_lookup", "rankn_created_result", "trans64_2448_word",
                "trans64_2448_exp", "trans64_2448_log", "trans64_2448_sigmoid", "trans64_2448_tanh")
    for name in retained:
        if current[name] != original[name]:
            raise ValueError("entire unchanged kernel, layout, Owner or transaction dependency: " + name)
    kernels = changed_command + WRAPPER + alias
    if sha(kernels) != "bbb9013a1016c185202801b40aa300254b339d2fc395e2d857f7d039cac4c6da":
        raise ValueError("every authored rankN math kernel byte equals the separately qualified2449 extension")
    proof = dict(schema="heptatorch.rankn-math-retained-2479.source.v1",
        parent=dict(bytes=len(parent), sha256=sha(parent), functions=2478),
        source=dict(bytes=len(source), sha256=sha(source), functions=2479),
        kernels=dict(bytes=len(kernels), sha256=sha(kernels), functions=3),
        complete_parent_inverse=True, old_scalar_complete_alias=True,
        changed_parent_functions=changes, unchanged_parent_functions=2476,
        changed_command_predicate=dict(before=COMMAND_BEFORE.decode(), after=COMMAND_AFTER.decode(), count=1),
        unchanged_selected_dependencies={name: dict(bytes=len(original[name]), sha256=sha(original[name])) for name in retained},
        opcode=170, dtype_id=4, inherited_actions=[1, 2, 3], additional_actions=[12, 13, 14, 15],
        invalid_actions_preserved=[0, 4, 5, 6, 7, 8, 9, 10, 11, 16, (1 << 64) - 1],
        noAD_only=True, tensor_geometry_and_owner_machinery_unchanged=True,
        scalar_kernels_unchanged=True, compiler_executed=False, native_executed=False,
        Torch_executed=False, numerical_qualification=False, full_pytorch_rewrite_complete=False)
    proof.update(whole_rankn2449_kernel_bytes_identical=True,retained2478_parent_source_qualification_transferred=False,combined_image_requires_new_same_image_regressions=True)
    return source, kernels, proof
