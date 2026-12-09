#!/usr/bin/env python3
"""Emit the separate public ELU wrapper and its fixed-source word formulas."""
import argparse
import hashlib
from pathlib import Path
import re
from generate_math import Function

HERE=Path(__file__).resolve().parent

def bodies(raw):
    result={}
    for match in re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(',raw):
        end=raw.find(b'\nend\n',match.start())
        assert end>=0 and match[1].decode() not in result
        result[match[1].decode()]=raw[match.start():end+5]
    return result

def forward_word():
    f=Function('native_parameterized_elu_forward_word',('input','value','alpha','phase'))
    magnitude=f.op('bit.and','input',f.c(0x7fffffff))
    f.branch(f.cmp('gt',magnitude,f.c(0x7f800000)),('nan',('input',)),('ordered',('input','alpha','phase',magnitude)))
    (x,)=f.block('nan',1)
    f.ret(f.op('bit.or',x,f.c(0x400000)))
    x,a,p,m=f.block('ordered',4)
    negative=f.cmp('ne',f.op('bit.and',x,f.c(0x80000000)),f.c(0))
    nonzero=f.cmp('ne',m,f.c(0))
    f.branch(f.boolean('and',negative,nonzero),('negative',(x,a,p,m)),('unchanged',(x,)))
    (x,)=f.block('unchanged',1)
    f.ret(x)
    x,a,p,m=f.block('negative',4)
    f.branch(f.cmp('eq',m,f.c(0x7f800000)),('negative_infinity',(a,)),('finite',(x,a,p)))
    (a,)=f.block('negative_infinity',1)
    f.ret(f.call('half_mul_f32',f.c(0xbf800000),a,f.c(0)))
    x,a,p=f.block('finite',3)
    f.branch(f.cmp('eq',p,f.c(0)),('scalar',(x,a)),('vector',(x,a)))
    x,a=f.block('scalar',2)
    result=f.call('native_elu_scalar_expm1_negative',x)
    f.ret(f.call('half_mul_f32',result,a,f.c(0)))
    x,a=f.block('vector',2)
    result=f.call('native_elu_vector_expm1_negative',x)
    f.ret(f.call('half_mul_f32',result,a,f.c(0)))
    return f.finish()

def backward_word():
    f=Function('native_parameterized_elu_backward_word',('input','value','alpha','phase'))
    magnitude=f.op('bit.and','input',f.c(0x7fffffff))
    f.branch(f.cmp('gt',magnitude,f.c(0x7f800000)),('input_nan',('input','value','alpha','phase')),('ordered',('input','value','alpha','phase',magnitude)))
    x,v,a,p=f.block('input_nan',4)
    f.branch(f.cmp('eq',p,f.c(0)),('positive',(v,)),('vector_nan',(x,v,a)))
    x,v,a=f.block('vector_nan',3)
    exp=f.op('bit.or',x,f.c(0x400000))
    coefficient=f.call('half_mul_f32',a,f.f(1.0),f.c(0))
    seed=f.call('half_mul_f32',v,f.f(1.0),f.c(0))
    multiplied=f.call('half_mul_f32',seed,coefficient,f.c(0))
    f.ret(f.call('half_mul_f32',multiplied,exp,f.c(0)))
    x,v,a,p,m=f.block('ordered',5)
    positive=f.boolean('and',f.cmp('eq',f.op('bit.and',x,f.c(0x80000000)),f.c(0)),f.cmp('ne',m,f.c(0)))
    f.branch(positive,('positive',(v,)),('negative',(x,v,a,p,m)))
    (v,)=f.block('positive',1)
    f.ret(f.call('half_mul_f32',v,f.f(1.0),f.c(0)))
    x,v,a,p,m=f.block('negative',5)
    coefficient=f.call('half_mul_f32',a,f.f(1.0),f.c(0))
    seed=f.call('half_mul_f32',v,f.f(1.0),f.c(0))
    multiplied=f.call('half_mul_f32',seed,coefficient,f.c(0))
    f.branch(f.cmp('eq',m,f.c(0)),('zero',(multiplied,)),('nonzero',(x,multiplied,p,m)))
    (v,)=f.block('zero',1)
    f.ret(f.call('half_mul_f32',v,f.f(1.0),f.c(0)))
    x,v,p,m=f.block('nonzero',4)
    f.branch(f.cmp('eq',m,f.c(0x7f800000)),('infinite',(v,)),('finite',(x,v,p)))
    (v,)=f.block('infinite',1)
    f.ret(f.call('half_mul_f32',v,f.c(0),f.c(0)))
    x,v,p=f.block('finite',3)
    f.branch(f.cmp('eq',p,f.c(0)),('scalar',(x,v)),('vector',(x,v)))
    x,v=f.block('scalar',2)
    exp=f.call('native_elu_scalar_exp_negative',x)
    f.ret(f.call('half_mul_f32',v,exp,f.c(0)))
    x,v=f.block('vector',2)
    exp=f.call('native_elu_vector_exp_negative',x)
    f.ret(f.call('half_mul_f32',v,exp,f.c(0)))
    return f.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-source',type=Path,required=True)
    args=parser.parse_args()
    raw=args.parent_source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'
    old=bodies(raw)
    assert len(old)==972
    unary=old['native_parameterized_leaky_unary'].replace(b'native_parameterized_leaky_unary',b'native_parameterized_elu_unary').replace(b'{"value":65541}',b'{"value":65545}').replace(b'"native_parameterized_hardtanh_unary"',b'"native_parameterized_threshold_unary"').replace(b'"native_parameterized_leaky_relu"',b'"native_parameterized_elu"')
    forward=old['native_parameterized_leaky_relu'].replace(b'native_parameterized_leaky_relu',b'native_parameterized_elu').replace(b'"native_parameterized_leaky_word"',b'"native_parameterized_elu_forward_word"').replace(b'{"value":62}',b'{"value":66}')
    backward=old['native_parameterized_leaky_backward'].replace(b'native_parameterized_leaky_backward',b'native_parameterized_elu_backward').replace(b'"native_parameterized_leaky_word"',b'"native_parameterized_elu_backward_word"')
    (HERE/'unary.hepta').write_bytes(unary)
    (HERE/'forward.hepta').write_bytes(forward)
    (HERE/'backward.hepta').write_bytes(backward)
    (HERE/'words.hepta').write_text(forward_word()+backward_word())
    for name in ('unary.hepta','forward.hepta','backward.hepta','words.hepta'):
        value=(HERE/name).read_bytes()
        print(name,len(value),hashlib.sha256(value).hexdigest())

if __name__=='__main__':
    main()
