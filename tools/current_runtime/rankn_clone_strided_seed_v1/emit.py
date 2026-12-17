#!/usr/bin/env python3
"""Emit only the direct-leaf clone strided-seed admission repair."""
import hashlib
import re
from pathlib import Path

PARENT_SHA = '772c108c414f4a4af8cf5925a77630a407720661d9b108bea4e04b6adead934f'
PARENT_FUNCTIONS = 2622
FUNCTIONS = 2625
PREFIX = 'cloneseed2622_'
WRAPPERS = {'rankn_clone_ad_backward': PREFIX + 'backward'}
ALIASES = {'rankn_clone_ad_backward': PREFIX + 'previous_backward'}
PINS = {
    'strided60015_gradient_valid': '559d500e423f888de06ed119fd1d685d01c9d4d39ef2230a7ac307bf31b6c182',
    'rankn_clone_ad_backward': '6925471787389ac179d5a84bbca5863e579c253511e7a665e492084f99c68518',
}
def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def once(source, old, new):
    if source.count(old) != 1 or new in source:
        raise ValueError('exact whole inherited source edit')
    return source.replace(old, new, 1)

def functions(raw):
    values = {}
    for match in re.finditer(rb'(?m)^fn ([^ (]+)[^\n]*\n[\s\S]*?^end\n', raw):
        name = match.group(1).decode()
        if name in values:
            raise ValueError('duplicate native function')
        values[name] = match.group(0)
    return values

def generate(parent):
    if hashlib.sha256(parent).hexdigest() != PARENT_SHA:
        raise ValueError('exact whole frozen2622 parent')
    before = functions(parent)
    if len(before) != PARENT_FUNCTIONS or PREFIX.encode() in parent:
        raise ValueError('whole parent function inventory and vacant native namespace')
    for name, sha in PINS.items():
        if hashlib.sha256(before[name]).hexdigest() != sha:
            raise ValueError('entire original native seed and backward functions')
    old = before['strided60015_gradient_valid']
    validator = once(old, b'fn strided60015_gradient_valid(', b'fn cloneseed2622_strided_gradient_valid(')
    exact = b'  a121:u64 = call(s_ok1,node_ok1) {"function":"strided60015_contiguous"}\n'
    expanded = b'  a121:u64 = const() {"value":1}\n'
    validator = once(validator, exact, expanded)
    inverse = validator.replace(expanded, exact, 1).replace(
        b'fn cloneseed2622_strided_gradient_valid(', b'fn strided60015_gradient_valid(', 1)
    if inverse != old:
        raise ValueError('every inherited geometry, lifetime, dtype and bound guard preserved')
    selection = b"""fn cloneseed2622_seed_valid(s:mutbuf,clone:u64,seed:u64,scratch:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,clone:u64,seed:u64,scratch:u64)
  target:u64 = call(s,clone) {"function":"cloneretain2611_clone_target_valid"}
  one:u64 = const() {"value":1}
  direct:bool = compare.eq(target,one)
  branch direct expanded(s,seed,scratch) previous(s,seed,scratch)
block expanded(s_expanded:mutbuf,seed_expanded:u64,scratch_expanded:u64)
  valid_expanded:u64 = call(s_expanded,seed_expanded,scratch_expanded) {"function":"cloneseed2622_strided_gradient_valid"}
  ret(valid_expanded)
block previous(s_previous:mutbuf,seed_previous:u64,scratch_previous:u64)
  valid_previous:u64 = call(s_previous,seed_previous,scratch_previous) {"function":"strided60015_gradient_valid"}
  ret(valid_previous)
end
"""
    backward = once(before['rankn_clone_ad_backward'],
        b'fn rankn_clone_ad_backward(', b'fn cloneseed2622_backward(')
    call_before = b'  v8:u64 = call(seed_s,seed_seed,v7) {"function":"strided60015_gradient_valid"}\n'
    call_after = b'  v8:u64 = call(seed_s,seed_node,seed_seed,v7) {"function":"cloneseed2622_seed_valid"}\n'
    backward = once(backward, call_before, call_after)
    inverse = backward.replace(call_after, call_before, 1).replace(
        b'fn cloneseed2622_backward(', b'fn rankn_clone_ad_backward(', 1)
    if inverse != before['rankn_clone_ad_backward']:
        raise ValueError('complete original backward including capture, math and cleanup inverse')
    raw = validator + selection + backward
    report = dict(schema='heptatorch.clone-strided-seed.emission.v1', parent=identity(parent),
        parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS, generated=identity(raw),
        new_functions={n:identity(b) for n,b in functions(raw).items()},
        original_functions={n:identity(before[n]) for n in PINS},
        complete_original_gradient_admission_inverse=True, complete_original_backward_inverse=True,
        only_strided_seed_layout_guard_expanded=True, direct_leaf_clone_parent_required=True,
        other_clone_parents_use_complete_original_seed_validator=True,
        original_seed_geometry_dtype_live_rows_and_bounds_preserved=True,
        original_tensor_math_capture_and_cleanup_preserved=True, no_new_opcodes=True,
        host_tensor_arithmetic=False, native_executed=False, runtime_qualified=False)
    return raw.decode(), report
