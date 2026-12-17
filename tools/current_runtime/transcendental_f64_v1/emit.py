#!/usr/bin/env python3
"""Generate HIA F64 exp/log/sigmoid/tanh and retain the complete parent inverse."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from emit_math import Math, constants, exponential, table, f64, PREFIX, PINS
from emit_log import logarithm
from emit_tanh import tanh_expm1, hyperbolic_tangent

PARENT_SHA = '3ab2ff79f720e0b5d1db364939b6c4ddd791e42ab50277c1584dd1b9ba1b65a7'
ORIGINAL_UNARY = 'e650392a866aa058dd253f2dc30aa2515363b2ae201a0e5d599886de66a615d7'
ORIGINAL_TENSOR = '2a34d8418ef7be30db58efb9351f7b0681c1394ea1416c50d8eb76a99e5d5c08'
PINS.update({
    'openlibm/src/s_tanh.c': '4a1d91c374982102e1ddddf6e9867003a69fcccb310ea0dd11decb1e5c1b53fc',
    'openlibm/src/s_expm1.c': 'da4d89a2060253bd4b6a63b3c0357ce16f569f68512cc54c6563ea639c21ec8d',
})


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    marks = list(re.finditer(rb'^fn (\w+)\(', raw, re.M))
    result = {m[1].decode(): raw[m.start():marks[i+1].start() if i+1<len(marks) else len(raw)]
              for i,m in enumerate(marks)}
    if len(result) != len(marks):
        raise ValueError('unique full HIA function names')
    return result


def once(text, before, after):
    if text.count(before) != 1:
        raise ValueError('one exact source edit: '+repr(before))
    return text.replace(before, after)


def math_source():
    ep, et, lp, near, lt = constants()
    b = Math('sigmoid', ['x'])
    exponent = b.local('exp', b.neg64('x'))
    b.ret(b.div(b.d(1), b.add(b.d(1), exponent)))
    sigmoid = b.text()
    b = Math('word', ['word', 'operation'])
    b.branch(b.cmp('eq', 'operation', b.c(12)), 'exp', ['word'], 'log_test', ['word', 'operation'])
    x, = b.block('exp', 1); b.ret(b.local('exp', x))
    x, op = b.block('log_test', 2)
    b.branch(b.cmp('eq', op, b.c(13)), 'log', [x], 'sigmoid_test', [x, op])
    x, = b.block('log', 1); b.ret(b.local('log', x))
    x, op = b.block('sigmoid_test', 2)
    b.branch(b.cmp('eq', op, b.c(14)), 'sigmoid', [x], 'tanh', [x])
    x, = b.block('sigmoid', 1); b.ret(b.local('sigmoid', x))
    x, = b.block('tanh', 1); b.ret(b.local('tanh', x))
    out = [table('exp_tail', et[0::2]), table('exp_scale', et[1::2]),
           table('log_inverse', [f64(v) for v in lt[0::2]]),
           table('log_center', [f64(v) for v in lt[1::2]]),
           exponential(ep), logarithm(lp, near), tanh_expm1(),
           hyperbolic_tangent(), sigmoid, b.text()]
    return ''.join(out).encode()


WRAPPER = '''fn trans64_2448_wrap(s:mutbuf,operation:u64,input:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,operation:u64,input:u64)
  first:u64 = const() {"value":12}
  last:u64 = const() {"value":15}
  low:bool = compare.ge(operation,first)
  high:bool = compare.le(operation,last)
  selected:bool = bool.and(low,high)
  branch selected validate(s,operation,input) previous(s,operation,input)
block validate(sv:mutbuf,ov:u64,xv:u64)
  admitted:u64 = call(sv,xv) {"function":"valid"}
  zero:u64 = const() {"value":0}
  failed:bool = compare.eq(admitted,zero)
  branch failed failure() dtype(sv,ov,xv)
block dtype(sd:mutbuf,od:u64,xd:u64)
  actual:u64 = call(sd,xd) {"function":"tensor_dtype"}
  f64:u64 = const() {"value":4}
  selected_dtype:bool = compare.eq(actual,f64)
  branch selected_dtype execute(sd,od,xd) previous(sd,od,xd)
block execute(se:mutbuf,oe:u64,xe:u64)
  result:u64 = call(se,xe,oe) {"function":"trans64_2448_tensor"}
  ret(result)
block previous(sp:mutbuf,op:u64,xp:u64)
  previous_result:u64 = call(sp,op,xp) {"function":"trans64_2448_previous_unary"}
  ret(previous_result)
block failure()
  failed_result:u64 = const() {"value":0}
  ret(failed_result)
end
'''


def generate(parent):
    if sha(parent) != PARENT_SHA or len(parent) != 7607796:
        raise ValueError('complete retained2436 native source')
    before = functions(parent)
    if len(before) != 2436 or PREFIX.encode() in parent:
        raise ValueError('complete original2436 function population')
    if sha(before['unary']) != ORIGINAL_UNARY or sha(before['opt_in_f64_unary']) != ORIGINAL_TENSOR:
        raise ValueError('whole original unary and F64 tensor implementations')
    edits = [
        ('fn opt_in_f64_unary(', 'fn '+PREFIX+'tensor('),
        ('first:u64 = const() {"value":16}', 'first:u64 = const() {"value":12}'),
        ('last:u64 = const() {"value":18}', 'last:u64 = const() {"value":15}'),
        ('"function":"opt_in_f64_unary_word"', '"function":"'+PREFIX+'word"'),
    ]
    tensor = before['opt_in_f64_unary'].decode()
    for a,b in edits: tensor = once(tensor,a,b)
    inverse = tensor
    for a,b in reversed(edits): inverse = once(inverse,b,a)
    if inverse.encode() != before['opt_in_f64_unary']:
        raise ValueError('entire inherited shape/layout/allocation/grad/error inverse')
    kernels = math_source() + tensor.encode() + WRAPPER.encode()
    authored = functions(kernels)
    if len(authored) != 12 or set(authored) & set(before):
        raise ValueError('exact12 new native functions')
    old_alias = once(before['unary'], b'fn unary(', ('fn '+PREFIX+'previous_unary(').encode())
    wrapper = once(authored[PREFIX+'wrap'], ('fn '+PREFIX+'wrap(').encode(), b'fn unary(')
    source = once(parent, before['unary'], wrapper)
    suffix = b''.join(v for k,v in authored.items() if k != PREFIX+'wrap') + old_alias
    source += suffix
    after = functions(source)
    restored = once(source[:-len(suffix)], wrapper, before['unary'])
    if restored != parent or len(after) != 2448:
        raise ValueError('complete original2436 source inverse and current2448 inventory')
    changed = [k for k in before if before[k] != after[k]]
    if changed != ['unary']:
        raise ValueError('only the outer unary dispatcher is wrapped')
    proof = dict(schema='heptatorch.transcendental-f64-2448.source.v1',
        parent=dict(bytes=len(parent),sha256=sha(parent),functions=2436),
        source=dict(bytes=len(source),sha256=sha(source),functions=2448),
        kernels=dict(bytes=len(kernels),sha256=sha(kernels),functions=12),
        complete_parent_inverse=True,old_unary_complete_alias=True,
        changed_parent_functions=changed,unchanged_parent_functions=2435,
        f64_tensor_complete_original_inverse=True,tensor_edits=[dict(before=a,after=b,count=1) for a,b in edits],
        primary_source_pins=PINS,scalar_rounding='binary64 round-to-nearest ties-to-even',
        public_operations=[12,13,14,15],dtype_id=4,
        inherited_tensor_layout_and_transaction_machinery=True,
        autograd_implemented=False,rank_greater_than_4_qualified=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualification=False,full_pytorch_rewrite_complete=False)
    return source,kernels,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parent',type=Path)
    p.add_argument('--math-only',action='store_true')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    if a.math_only:
        if a.parent is not None: raise ValueError('math-only source emission takes no native parent')
        raw=math_source()
        (a.output/'math.hepta').write_bytes(raw)
        proof=dict(bytes=len(raw),sha256=sha(raw),functions=10,source_only=True,native_executed=False)
    else:
        if a.parent is None: raise ValueError('entire original parent is required')
        original=a.parent.read_bytes()
        raw,kernels,proof=generate(original)
        if a.parent.read_bytes()!=original: raise ValueError('parent changed during generation')
        (a.output/'runtime.hepta').write_bytes(raw)
        (a.output/'kernels.hepta').write_bytes(kernels)
    (a.output/'emission.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ('source','parent','functions','sha256','source_only') if k in proof}))


if __name__=='__main__':main()
