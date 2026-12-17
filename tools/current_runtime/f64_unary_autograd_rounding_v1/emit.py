#!/usr/bin/env python3
"""Correct only F64 AD tanh's fused complement in the exact 2474 source.

This is a new candidate. It does not transfer the failed 597-case numerical
qualification, change the noAD tanh kernel, or relax any comparison predicate.
The existing native_elu_fma64 executes a binary64 fused multiply-add in HIA.
"""
import hashlib
import re

PARENT_SHA256 = "3435959efc0b3b5392e8c54320e90ad9826bdaec624ac2e5ee0cfa438afb2643"
PARENT_BYTES = 7843382
PARENT_FUNCTIONS = 2474
ORIGINAL_WORD_SHA256 = "dbd0c28917bb81ae969b63691eba40b0a3e2daf84bef9b9cdba4b61ff043f2ba"

BEFORE = '''block tanh(tanh_gradient:u64,tanh_value:u64)
  v18:u64 = const() {"value":0}
  v19:u64 = call(tanh_value,tanh_value,v18) {"function":"half_mul_f64"}
  v20:u64 = const() {"value":4607182418800017408}
  v21:u64 = const() {"value":2}
  v22:u64 = const() {"value":0}
  v23:u64 = call(v20,v19,v21,v22) {"function":"half_addsub_f64"}
  v24:u64 = const() {"value":0}
  v25:u64 = call(tanh_gradient,v23,v24) {"function":"half_mul_f64"}
  ret(v25)
'''
AFTER = '''block tanh(tanh_gradient:u64,tanh_value:u64)
  fused_sign:u64 = const() {"value":9223372036854775808}
  fused_negative_value:u64 = bit.xor(tanh_value,fused_sign)
  fused_one:u64 = const() {"value":4607182418800017408}
  fused_complement:u64 = call(fused_negative_value,tanh_value,fused_one) {"function":"native_elu_fma64"}
  fused_zero:u64 = const() {"value":0}
  fused_result:u64 = call(tanh_gradient,fused_complement,fused_zero) {"function":"half_mul_f64"}
  ret(fused_result)
'''

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(condition, message):
    if not condition:
        raise ValueError(message)

def generate(parent):
    raw = parent if isinstance(parent, bytes) else parent.encode()
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256),
         "exact complete failed-numerical 2474 parent")
    pattern = rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
    functions = {m[1].decode(): m[0] for m in re.finditer(pattern, raw, re.M)}
    need(len(functions) == PARENT_FUNCTIONS, "all complete parent functions")
    old = functions['f64ad_vjp_word']
    need(identity(old)['sha256'] == ORIGINAL_WORD_SHA256 and old.count(BEFORE.encode()) == 1
         and AFTER.encode() not in raw, "whole fixed VJP and unique fused replacement")
    new = old.replace(BEFORE.encode(), AFTER.encode())
    need(new.replace(AFTER.encode(), BEFORE.encode()) == old, "whole original VJP inverse")
    need(raw.count(old) == 1, "one original complete VJP")
    source = raw.replace(old, new)
    need(source.count(new) == 1 and source.replace(new, old) == raw,
         "complete 2474 source inverse, not a selected function comparison")
    after = {m[1].decode(): m[0] for m in re.finditer(pattern, source, re.M)}
    changed = [name for name in functions if functions[name] != after.get(name)]
    need(changed == ['f64ad_vjp_word'] and set(after) == set(functions),
         "exactly one changed native function and unchanged population")
    proof = dict(status='PASS_COMPLETE_SOURCE_INVERSE', complete_parent_inverse=True,
        parent=identity(raw), source=identity(source), parent_functions=PARENT_FUNCTIONS,
        functions=len(after), changed_functions=changed, added_functions=[],
        all_other_functions_byte_identical=True, noAD_forward_kernels_byte_identical=True,
        native_numerical_qualification_transferred=False,
        original_numerical_status='FAIL', mathematical_contract_changed=False,
        original_vjp=identity(old), corrected_vjp=identity(new),
        edits=[dict(before=BEFORE, after=AFTER, occurrences=1)],
        operation='F64 AD tanh: gradient * RN(1 - exact(value*value))',
        native_fused_implementation=identity(functions['native_elu_fma64']))
    return source, new, proof
