#!/usr/bin/env python3
"""Route AD and noAD F64 tanh through the same unchanged precise HIA kernel.

Only the complete noAD scalar dispatch function is replaced. The former
function is recovered byte-for-byte during the whole-parent inverse. This
source claim does not transfer any numerical qualification to the new image.
"""
import hashlib
import re

PARENT_SHA256 = "1c6a9042984a703e276c8c69fea1d3d09e19ba06c9d568d36507289ca56c0596"
PARENT_BYTES = 7868867
PARENT_FUNCTIONS = 2475
NAME = "trans64_2448_tanh"
ORIGINAL_BYTES = 2161
ORIGINAL_SHA256 = "361e1b70ff88ef2307cc364b6f786c906fe60af90151dc10f6fef7bc9485ec36"
KERNEL_SHA256 = "1de52ec18005027a6da71d8363701e983bcbaf5351277a9d3897a36e07d285c2"
PATTERN = rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
REPLACEMENT = b"""fn trans64_2448_tanh(x:u64) -> (u64) effects(read,write,trap) entry(start)
block start(x:u64)
  value:u64 = call(x) {"function":"f64ad_precise_tanh_word"}
  ret(value)
end
"""


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    matches = list(re.finditer(PATTERN, raw, re.M))
    result = {m[1].decode():m[0] for m in matches}
    need(len(matches)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),
         "all complete function definitions unique")
    return result


def generate(raw):
    need(identity(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),
         "exact complete DD2475 parent")
    before = functions(raw)
    need(len(before)==PARENT_FUNCTIONS,"complete fixed parent function census")
    original = before[NAME]
    need(identity(original)==dict(bytes=ORIGINAL_BYTES,sha256=ORIGINAL_SHA256),
         "whole original noAD tanh function")
    need(identity(before["f64ad_precise_tanh_word"])["sha256"]==KERNEL_SHA256,
         "unchanged already authored precise HIA implementation")
    need(raw.count(original)==1 and REPLACEMENT not in raw,
         "one complete noAD function replacement")
    source = raw.replace(original,REPLACEMENT,1)
    inverse = source.replace(REPLACEMENT,original,1)
    need(source.count(REPLACEMENT)==1 and inverse==raw,
         "entire 2475-function parent inverse")
    after = functions(source)
    need(list(before)==list(after) and len(after)==PARENT_FUNCTIONS,
         "same full function inventory and order")
    changed = [name for name in before if before[name]!=after[name]]
    need(changed==[NAME],"only complete noAD tanh dispatch changed")
    for name in ("f64ad_precise_tanh_word","f64ad_compute","f64ad_vjp_word"):
        need(before[name]==after[name],"AD implementation remains byte-identical: "+name)
    proof = dict(status="PASS_COMPLETE_SOURCE_INVERSE",complete_parent_inverse=True,
        parent=identity(raw),source=identity(source),parent_functions=len(before),functions=len(after),
        changed_functions=changed,added_functions=[],removed_functions=[],
        original_dispatch=identity(original),replacement_dispatch=identity(REPLACEMENT),
        shared_kernel=identity(after["f64ad_precise_tanh_word"]),
        unchanged_AD_compute=identity(after["f64ad_compute"]),
        unchanged_corrected_fma_backward=identity(after["f64ad_vjp_word"]),
        all_other_functions_byte_identical=True,entire_parent_inverse=identity(inverse),
        noAD_forward_semantics_changed=True,AD_forward_and_backward_byte_identical=True,
        mathematical_contract_changed=False,native_numerical_qualification_transferred=False,
        original_image_preserved=True,original_strict_parity_status="FAIL",
        prior_requires_grad_forward_parity_status="FAIL_REQUIRES_GRAD_FORWARD_PARITY",
        host_runtime_arithmetic=False,
        scope="Shared ordinary/rank-N noAD F64 tanh dispatch to the existing AD precise kernel; same input words",
        edits=[dict(name=NAME,before=original.decode(),after=REPLACEMENT.decode(),occurrences=1)])
    return source,REPLACEMENT,proof
