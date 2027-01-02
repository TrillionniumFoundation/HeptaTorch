#!/usr/bin/env python3
"""Generate scoped LinearLR HIA arithmetic and a versioned 61131 admission path."""
import argparse, hashlib, json, re, resource, signal, time, types
from pathlib import Path

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1')
FN_SOURCE = ROOT / 'GENERATE_STEPLR_HIA.v2.py'
FN_PIN = (21867, '016f2b62de3c1b0a5bccf9140b287f78675098f09939255aa757e8d5d767eae6')
PARENT = (16159752, '6ced6faa98b2aaf71129ecaf67e1fb6a8e19bd25b287506ceb98d1422de4d1a0')
SIGN, ABS, INF, ONE, QUIET = 1 << 63, (1 << 63)-1, 0x7ff0000000000000, 0x3ff0000000000000, 1 << 51
MATH = 'f64_normalization_math_r46_v1.hepta'

def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def dump(v): return (json.dumps(v, indent=2, sort_keys=True)+'\n').encode()
def need(v, message):
    if not v: raise AssertionError(message)
def put(p,b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f: f.write(b)
    need(p.read_bytes()==b, 'complete output reread')
def make_fn():
    b=FN_SOURCE.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==FN_PIN,'fixed HIA emitter source')
    m=types.ModuleType('fixed_emitter');m.__file__=str(FN_SOURCE);exec(compile(b,str(FN_SOURCE),'exec'),m.__dict__)
    return m.Fn
Fn=make_fn()

def scalar():
    f=Fn('linearlr_scalar_f64_v1',[('word','u64'),('kind','u64')]);p=f.block('start')
    cv=f.call('integer_i64_to_f64',p['word']);f.ret(f.select(f.eq(p['kind'],f.c(0)),p['word'],cv));return f.body()

def binary(name, opcode):
    f=Fn(name,[('a','u64'),('b','u64')]);p=f.block('start');aa=f.op('bit.and',(p['a'],f.c(ABS)))
    bb=f.op('bit.and',(p['b'],f.c(ABS)));f.branch(f.op('compare.gt',(aa,f.c(INF)),'bool'),'nan',[p['a']],'right',[p['a'],p['b'],aa,bb])
    p=f.block('right',[('a','u64'),('b','u64'),('aa','u64'),('bb','u64')]);f.branch(f.op('compare.gt',(p['bb'],f.c(INF)),'bool'),'nan',[p['b']],'classify',[p[n]for n in ('a','b','aa','bb')])
    p=f.block('nan',[('word','u64')]);f.ret(f.op('bit.or',(p['word'],f.c(QUIET))))
    p=f.block('classify',[('a','u64'),('b','u64'),('aa','u64'),('bb','u64')])
    both=f.andb(f.eq(p['aa'],f.c(INF)),f.eq(p['bb'],f.c(INF)))
    if opcode in ('add64','sub64'):
        different=f.ne(f.op('bit.and',(f.op('bit.xor',(p['a'],p['b'])),f.c(SIGN))),f.c(0))
        opposite=different if opcode=='add64' else f.eq(f.op('bit.and',(f.op('bit.xor',(p['a'],p['b'])),f.c(SIGN))),f.c(0))
        invalid=f.andb(both,opposite)
    else: invalid=f.orb(both,f.andb(f.eq(p['aa'],f.c(0)),f.eq(p['bb'],f.c(0))))
    f.branch(invalid,'invalid',[],'ordinary',[p['a'],p['b']]);f.block('invalid',[]);f.ret(f.c(0xfff8000000000000))
    p=f.block('ordinary',[('a','u64'),('b','u64')]);f.ret(f.call(opcode,p['a'],p['b']));return f.body()

def float_compare():
    """Return 0 equal, 1 less, 2 greater, 3 unordered for binary64."""
    f=Fn('linearlr_float_compare_v1',[('a','u64'),('b','u64')]);p=f.block('start')
    aa=f.op('bit.and',(p['a'],f.c(ABS)));bb=f.op('bit.and',(p['b'],f.c(ABS)))
    nan=f.orb(f.op('compare.gt',(aa,f.c(INF)),'bool'),f.op('compare.gt',(bb,f.c(INF)),'bool'))
    f.branch(nan,'unordered',[],'ordered',[p['a'],p['b'],aa,bb]);f.block('unordered',[]);f.ret(f.c(3))
    p=f.block('ordered',[('a','u64'),('b','u64'),('aa','u64'),('bb','u64')])
    equal=f.orb(f.eq(p['a'],p['b']),f.andb(f.eq(p['aa'],f.c(0)),f.eq(p['bb'],f.c(0))))
    f.branch(equal,'equal',[],'unequal',[p[n]for n in ('a','b','aa','bb')]);f.block('equal',[]);f.ret(f.c(0))
    p=f.block('unequal',[('a','u64'),('b','u64'),('aa','u64'),('bb','u64')]);sa=f.op('bit.and',(p['a'],f.c(SIGN)));sb=f.op('bit.and',(p['b'],f.c(SIGN)))
    same=f.eq(sa,sb);magnitude=f.op('compare.lt',(p['aa'],p['bb']),'bool');neg=f.ne(sa,f.c(0))
    signed=f.op('select',(neg,f.op('bool.not',(magnitude,),'bool'),magnitude),'bool');less=f.op('select',(same,signed,neg),'bool')
    f.ret(f.select(less,f.c(1),f.c(2)));return f.body()

def compare():
    """Exact signed64 epoch versus signed64/bool or binary64 total_iters."""
    ps=[('epoch','u64'),('iters','u64'),('kind','u64')];f=Fn('linearlr_compare_v1',ps);p=f.block('start')
    f.branch(f.eq(p['kind'],f.c(0)),'float',[p['epoch'],p['iters']],'integer',[p['epoch'],p['iters']])
    p=f.block('integer',[('epoch','u64'),('iters','u64')]);a=f.op('bit.xor',(p['epoch'],f.c(SIGN)));b=f.op('bit.xor',(p['iters'],f.c(SIGN)))
    f.ret(f.select(f.eq(a,b),f.c(0),f.select(f.op('compare.lt',(a,b),'bool'),f.c(1),f.c(2))))
    p=f.block('float',[('epoch','u64'),('iters','u64')]);cv=f.call('integer_i64_to_f64',p['epoch']);cmp=f.call('linearlr_float_compare_v1',cv,p['iters'])
    f.branch(f.eq(cmp,f.c(0)),'tie',[p['epoch'],cv],'different',[cmp]);p=f.block('different',[('cmp','u64')]);f.ret(p['cmp'])
    p=f.block('tie',[('epoch','u64'),('converted','u64')]);ab=f.op('bit.and',(p['converted'],f.c(ABS)))
    f.branch(f.eq(ab,f.c(0)),'zero',[],'nonzero',[p['epoch'],p['converted'],ab]);f.block('zero',[]);f.ret(f.c(0))
    p=f.block('nonzero',[('epoch','u64'),('converted','u64'),('ab','u64')]);f.branch(f.eq(p['converted'],f.c(0x43e0000000000000)),'too_positive',[],'decode',[p['epoch'],p['converted'],p['ab']])
    f.block('too_positive',[]);f.ret(f.c(1))
    p=f.block('decode',[('epoch','u64'),('converted','u64'),('ab','u64')]);exp=f.op('int.sub.wrap',(f.op('int.shr.checked',(p['ab'],f.c(52))),f.c(1023)))
    mant=f.op('bit.or',(f.op('bit.and',(p['ab'],f.c((1<<52)-1))),f.c(1<<52)))
    f.branch(f.op('compare.le',(exp,f.c(52)),'bool'),'small',[p['epoch'],p['converted'],mant,exp],'large',[p['epoch'],p['converted'],mant,exp])
    q=[('epoch','u64'),('converted','u64'),('mant','u64'),('exp','u64')]
    p=f.block('small',q);m=f.op('int.shr.checked',(p['mant'],f.op('int.sub.wrap',(f.c(52),p['exp']))));f.jump('signed',p['epoch'],p['converted'],m)
    p=f.block('large',q);m=f.op('int.shl.checked',(p['mant'],f.op('int.sub.wrap',(p['exp'],f.c(52)))));f.jump('signed',p['epoch'],p['converted'],m)
    p=f.block('signed',[('epoch','u64'),('converted','u64'),('magnitude','u64')]);negative=f.ne(f.op('bit.and',(p['converted'],f.c(SIGN))),f.c(0))
    whole=f.select(negative,f.op('int.sub.wrap',(f.c(0),p['magnitude'])),p['magnitude']);f.jump('integer',p['epoch'],whole);return f.body()

def prev_float():
    f=Fn('linearlr_epoch_previous_f64_v1',[('epoch','u64')]);p=f.block('start')
    # -(2**63)-1 rounds to exactly -(2**63), without signed64 wrap.
    cv=f.call('integer_i64_to_f64',f.op('int.sub.wrap',(p['epoch'],f.c(1))))
    f.ret(f.select(f.eq(p['epoch'],f.c(SIGN)),f.c(0xc3e0000000000000),cv));return f.body()

def msb():
    f=Fn('linearlr_msb_v1',[('value','u64')]);p=f.block('start');f.jump('loop',p['value'],f.c(0))
    p=f.block('loop',[('value','u64'),('index','u64')]);f.branch(f.op('compare.gt',(p['value'],f.c(1)),'bool'),'next',[p['value'],p['index']],'done',[p['index']])
    p=f.block('next',[('value','u64'),('index','u64')]);f.jump('loop',f.op('int.shr.checked',(p['value'],f.c(1))),f.op('int.add.wrap',(p['index'],f.c(1))))
    p=f.block('done',[('index','u64')]);f.ret(p['index']);return f.body()

def ratio():
    """RNE of an exact unsigned64 numerator / unsigned65 denominator.

    The denominator high flag is 0, or 1 with low word 0 (exact 2**64).
    All call sites establish a positive denominator. No rounded operands are
    substituted for integer true division; the 52 quotient bits and remainder
    are computed with carry-aware unsigned arithmetic.
    """
    ps=[('numerator','u64'),('denominator','u64'),('den_high','u64'),('sign','u64')]
    f=Fn('linearlr_integer_ratio_v1',ps);p=f.block('start');f.branch(f.eq(p['numerator'],f.c(0)),'zero',[p['sign']],'normalize',[p[n]for n,_ in ps])
    p=f.block('zero',[('sign','u64')]);f.ret(p['sign'])
    p=f.block('normalize');ka=f.call('linearlr_msb_v1',p['numerator']);kd=f.call('linearlr_msb_v1',p['denominator']);a=f.op('int.shl.checked',(p['numerator'],f.op('int.sub.wrap',(f.c(63),ka))))
    f.branch(f.ne(p['den_high'],f.c(0)),'high',[a,ka,p['sign']],'low',[a,ka,p['denominator'],kd,p['sign']])
    p=f.block('high',[('a','u64'),('ka','u64'),('sign','u64')]);f.jump('aligned',p['a'],f.c(SIGN),p['ka'],f.c(64),p['sign'])
    p=f.block('low',[('a','u64'),('ka','u64'),('den','u64'),('kd','u64'),('sign','u64')]);d=f.op('int.shl.checked',(p['den'],f.op('int.sub.wrap',(f.c(63),p['kd']))));f.jump('aligned',p['a'],d,p['ka'],p['kd'],p['sign'])
    p=f.block('aligned',[('a','u64'),('d','u64'),('ka','u64'),('kd','u64'),('sign','u64')]);less=f.op('compare.lt',(p['a'],p['d']),'bool')
    exp=f.op('int.sub.wrap',(f.op('int.add.wrap',(f.c(1023),p['ka'])),p['kd']));exp=f.op('int.sub.wrap',(exp,f.select(less,f.c(1),f.c(0))))
    shifted=f.op('int.shl.checked',(p['a'],f.c(1)));remainder=f.op('int.sub.wrap',(f.select(less,shifted,p['a']),p['d']))
    f.jump('loop',p['d'],p['sign'],exp,f.c(1),remainder,f.c(0))
    lp=[('d','u64'),('sign','u64'),('exp','u64'),('q','u64'),('rem','u64'),('index','u64')]
    p=f.block('loop',lp);f.branch(f.op('compare.lt',(p['index'],f.c(52)),'bool'),'bit',[p[n]for n,_ in lp],'round',[p['d'],p['sign'],p['exp'],p['q'],p['rem']])
    p=f.block('bit',lp);carry=f.ne(f.op('int.shr.checked',(p['rem'],f.c(63))),f.c(0));doubled=f.op('int.shl.checked',(p['rem'],f.c(1)))
    take=f.orb(carry,f.op('compare.ge',(doubled,p['d']),'bool'));rem=f.select(take,f.op('int.sub.wrap',(doubled,p['d'])),doubled)
    q=f.op('bit.or',(f.op('int.shl.checked',(p['q'],f.c(1))),f.select(take,f.c(1),f.c(0))))
    f.jump('loop',p['d'],p['sign'],p['exp'],q,rem,f.op('int.add.wrap',(p['index'],f.c(1))))
    p=f.block('round',[('d','u64'),('sign','u64'),('exp','u64'),('q','u64'),('rem','u64')]);carry=f.ne(f.op('int.shr.checked',(p['rem'],f.c(63))),f.c(0));doubled=f.op('int.shl.checked',(p['rem'],f.c(1)))
    above=f.orb(carry,f.op('compare.gt',(doubled,p['d']),'bool'));tie=f.andb(f.eq(doubled,p['d']),f.ne(f.op('bit.and',(p['q'],f.c(1))),f.c(0)))
    rounded=f.op('int.add.wrap',(p['q'],f.select(f.orb(above,tie),f.c(1),f.c(0))));overflow=f.eq(rounded,f.c(1<<53))
    q=f.select(overflow,f.op('int.shr.checked',(rounded,f.c(1))),rounded);e=f.op('int.add.wrap',(p['exp'],f.select(overflow,f.c(1),f.c(0))))
    word=f.op('bit.or',(p['sign'],f.op('int.shl.checked',(e,f.c(52)))));f.ret(f.op('bit.or',(word,f.op('bit.and',(q,f.c((1<<52)-1))))));return f.body()

def previous_product():
    ps=[('epoch','u64'),('delta','u64'),('delta_kind','u64')];f=Fn('linearlr_previous_product_v1',ps);p=f.block('start')
    previous=f.call('linearlr_epoch_previous_f64_v1',p['epoch']);f.branch(f.eq(p['delta_kind'],f.c(0)),'float',[previous,p['delta']],'integer',[p['epoch'],p['delta'],previous])
    p=f.block('float',[('previous','u64'),('delta','u64')]);f.ret(f.call('steplr_mul64_v1',p['previous'],p['delta']))
    p=f.block('integer',[('epoch','u64'),('delta','u64'),('previous','u64')]);zero=f.orb(f.eq(p['delta'],f.c(0)),f.eq(p['epoch'],f.c(1)))
    f.ret(f.select(zero,f.c(0),f.op('bit.xor',(p['previous'],f.c(SIGN)))));return f.body()

def scaled_delta():
    ps=[('delta','u64'),('delta_kind','u64'),('operand','u64'),('operand_kind','u64')];f=Fn('linearlr_scaled_delta_v1',ps);p=f.block('start')
    integer=f.andb(f.ne(p['delta_kind'],f.c(0)),f.ne(p['operand_kind'],f.c(0)));f.branch(integer,'integer',[p['delta'],p['operand']],'float',[p[n]for n,_ in ps])
    p=f.block('integer',[('delta','u64'),('operand','u64')]);cv=f.call('integer_i64_to_f64',p['operand']);zero=f.orb(f.eq(p['delta'],f.c(0)),f.eq(p['operand'],f.c(0)))
    f.ret(f.select(zero,f.c(0),f.op('bit.xor',(cv,f.c(SIGN)))))
    p=f.block('float');a=f.call('linearlr_scalar_f64_v1',p['delta'],p['delta_kind']);b=f.call('linearlr_scalar_f64_v1',p['operand'],p['operand_kind']);f.ret(f.call('steplr_mul64_v1',a,b));return f.body()

FACTOR_PARAMS=[('o','mutbuf'),('work','u64'),('epoch','u64'),('iters','u64'),('iter_kind','u64'),('start','u64'),('start_kind','u64'),('end','u64'),('end_kind','u64')]
def factor(name, closed):
    f=Fn(name,FACTOR_PARAMS);p=f.block('start')
    both=f.andb(f.ne(p['start_kind'],f.c(0)),f.ne(p['end_kind'],f.c(0)));exact=f.andb(both,f.ne(p['iter_kind'],f.c(0)))
    f.branch(exact,'integer',[p[n]for n,_ in FACTOR_PARAMS],'float',[p[n]for n,_ in FACTOR_PARAMS])
    p=f.block('integer');delta=f.op('int.sub.wrap',(p['end'],p['start']))
    if closed:
        cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iter_kind']);minimum=f.select(f.eq(cmp,f.c(1)),p['epoch'],p['iters'])
        ns=f.op('bit.and',(minimum,f.c(SIGN)));nm=f.select(f.ne(ns,f.c(0)),f.op('int.sub.wrap',(f.c(0),minimum)),minimum)
        ds=f.op('bit.and',(p['iters'],f.c(SIGN)));dm=f.select(f.ne(ds,f.c(0)),f.op('int.sub.wrap',(f.c(0),p['iters'])),p['iters'])
        zero=f.eq(delta,f.c(0));num=f.select(zero,f.c(0),nm)
        product_sign=f.select(f.orb(zero,f.eq(nm,f.c(0))),f.c(0),f.op('bit.xor',(ns,f.c(SIGN))))
        sign=f.op('bit.xor',(product_sign,ds));f.jump('ratio',p['o'],p['work'],num,dm,f.c(0),sign)
    else:
        # total_iters - epoch + 1 in signed128; its magnitude is at most 2**64.
        a,b=p['iters'],p['epoch'];diff=f.op('int.sub.wrap',(a,b));low=f.op('int.add.wrap',(diff,f.c(1)))
        ah=f.select(f.ne(f.op('bit.and',(a,f.c(SIGN))),f.c(0)),f.c((1<<64)-1),f.c(0));bh=f.select(f.ne(f.op('bit.and',(b,f.c(SIGN))),f.c(0)),f.c((1<<64)-1),f.c(0))
        borrow=f.select(f.op('compare.lt',(a,b),'bool'),f.c(1),f.c(0));carry=f.select(f.eq(diff,f.c((1<<64)-1)),f.c(1),f.c(0))
        high=f.op('int.add.wrap',(f.op('int.sub.wrap',(f.op('int.sub.wrap',(ah,bh)),borrow)),carry))
        zero=f.eq(delta,f.c(0));dl=f.select(zero,a,low);dh=f.select(zero,ah,high)
        negative=f.ne(f.op('bit.and',(dh,f.c(SIGN))),f.c(0));ml=f.select(negative,f.op('int.sub.wrap',(f.c(0),dl)),dl)
        neg_hi=f.op('int.add.wrap',(f.op('bit.xor',(dh,f.c((1<<64)-1))),f.select(f.eq(dl,f.c(0)),f.c(1),f.c(0))))
        mh=f.select(negative,neg_hi,dh);ds=f.select(negative,f.c(SIGN),f.c(0));ns=f.select(zero,f.c(0),f.c(SIGN))
        f.jump('ratio',p['o'],p['work'],f.select(zero,f.c(0),f.c(1)),ml,mh,f.op('bit.xor',(ns,ds)))
    rp=[('o','mutbuf'),('work','u64'),('num','u64'),('den','u64'),('high','u64'),('sign','u64')]
    p=f.block('ratio',rp);empty=f.andb(f.eq(p['den'],f.c(0)),f.eq(p['high'],f.c(0)));f.branch(empty,'integer_zero',[p['o'],p['work']],'exact',[p[n]for n,_ in rp])
    p=f.block('integer_zero',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(8));f.ret(f.c(0))
    p=f.block('exact',rp);r=f.call('linearlr_integer_ratio_v1',p['num'],p['den'],p['high'],p['sign']);f.ret(f.call('linearlr_add64_v1',f.c(ONE),r))
    p=f.block('float');sf=f.call('linearlr_scalar_f64_v1',p['start'],p['start_kind']);ef=f.call('linearlr_scalar_f64_v1',p['end'],p['end_kind']);itf=f.call('linearlr_scalar_f64_v1',p['iters'],p['iter_kind'])
    both=f.andb(f.ne(p['start_kind'],f.c(0)),f.ne(p['end_kind'],f.c(0)));dk=f.select(both,f.c(1),f.c(0))
    df=f.call('linearlr_sub64_v1',ef,sf);delta=f.select(both,f.op('int.sub.wrap',(p['end'],p['start'])),df)
    if closed:
        cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iter_kind']);less=f.eq(cmp,f.c(1));minimum=f.select(less,p['epoch'],p['iters']);mk=f.select(less,f.c(1),p['iter_kind'])
        numerator=f.call('linearlr_scaled_delta_v1',delta,dk,minimum,mk);den=itf;base=sf
    else:
        total=f.call('steplr_mul64_v1',itf,sf);previous=f.call('linearlr_previous_product_v1',p['epoch'],delta,dk)
        den=f.call('linearlr_add64_v1',total,previous);numerator=f.call('linearlr_scalar_f64_v1',delta,dk);base=f.c(ONE)
    f.branch(f.eq(f.op('bit.and',(den,f.c(ABS))),f.c(0)),'float_zero',[p['o'],p['work']],'divide',[base,numerator,den])
    p=f.block('float_zero',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(7));f.ret(f.c(0))
    p=f.block('divide',[('base','u64'),('num','u64'),('den','u64')]);r=f.call('linearlr_div64_v1',p['num'],p['den']);f.ret(f.call('linearlr_add64_v1',p['base'],r));return f.body()

VALUE_PARAMS=[('o','mutbuf'),('work','u64'),('mode','u64'),('epoch','u64'),('iters','u64'),('iter_kind','u64'),('initial','u64'),('start','u64'),('start_kind','u64'),('end','u64'),('end_kind','u64'),('current','u64'),('current_kind','u64'),('base','u64'),('base_kind','u64')]
def value():
    f=Fn('linearlr_value_v1',VALUE_PARAMS);p=f.block('start');f.call('putw',p['o'],p['work'],f.c(0))
    f.branch(f.eq(p['mode'],f.c(0)),'chain',[p[n]for n,_ in VALUE_PARAMS],'closed',[p[n]for n,_ in VALUE_PARAMS])
    p=f.block('chain');f.branch(f.eq(p['epoch'],f.c(0)),'initial_scale',[p['o'],p['work'],p['current'],p['current_kind'],p['start'],p['start_kind']],'later',[p[n]for n,_ in VALUE_PARAMS])
    mp=[('o','mutbuf'),('work','u64'),('current','u64'),('current_kind','u64'),('start','u64'),('start_kind','u64')]
    p=f.block('initial_scale',mp);f.ret(f.call('linearlr_typed_multiply_v1',p['o'],p['work'],p['current'],p['current_kind'],p['start'],p['start_kind']))
    p=f.block('later');cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iter_kind']);preserve=f.orb(f.ne(p['initial'],f.c(0)),f.eq(cmp,f.c(2)))
    f.branch(preserve,'unchanged',[p['o'],p['work'],p['current'],p['current_kind']],'evaluate_chain',[p[n]for n,_ in VALUE_PARAMS])
    p=f.block('unchanged',[('o','mutbuf'),('work','u64'),('current','u64'),('current_kind','u64')])
    f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),p['current_kind']);f.ret(p['current'])
    for label,callee,current,kind in [('evaluate_chain','linearlr_chain_factor_v1','current','current_kind'),('closed','linearlr_closed_factor_v1','base','base_kind')]:
        p=f.block(label);factor=f.call(callee,*[p[n]for n,_ in FACTOR_PARAMS]);f.ret(f.call('linearlr_typed_multiply_v1',p['o'],p['work'],p[current],p[kind],factor,f.c(0)))
    return f.body()

def header_valid():
    f=Fn('linearlr_header_valid_v1',[('r','readbuf'),('rec','u64'),('payload','u64')]);p=f.block('start')
    def rd(off):return f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(off))))
    sk,sw,ek,ew,ik=rd(8),rd(16),rd(24),rd(32),rd(40)
    iw=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))));initial=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))))
    start_ok=f.andb(f.op('compare.le',(sk,f.c(2)),'bool'),f.orb(f.eq(sk,f.c(0)),f.eq(sw,f.c(1))))
    end_ok=f.andb(f.op('compare.le',(ek,f.c(2)),'bool'),f.orb(f.eq(ek,f.c(0)),f.op('compare.le',(ew,f.c(1)),'bool')))
    iter_ok=f.andb(f.op('compare.le',(ik,f.c(2)),'bool'),f.orb(f.ne(ik,f.c(2)),f.op('compare.le',(iw,f.c(1)),'bool')))
    ok=f.andb(f.andb(start_ok,end_ok),f.andb(iter_ok,f.op('compare.le',(initial,f.c(1)),'bool')));f.ret(f.select(ok,f.c(1),f.c(0)));return f.body()

def state():
    f=Fn('linearlr_state_v1',[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64')]);p=f.block('start')
    epoch=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(24))));count=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(32))))
    f.call('putw',p['o'],p['out'],epoch);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(8))),count);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),f.c(0));f.ret(f.c(0));return f.body()

def values():
    ps=[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64'),('payload','u64'),('count','u64')];f=Fn('linearlr_values_v1',ps);p=f.block('start');f.jump('loop',*[p[n]for n,_ in ps],f.c(0))
    lp=ps+[('index','u64')];p=f.block('loop',lp);f.branch(f.op('compare.lt',(p['index'],p['count']),'bool'),'item',[p[n]for n,_ in lp],'done',[p['o'],p['out'],p['count']])
    p=f.block('item',lp)
    def rr(off):return f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(off))))
    def ph(off):return f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(off))))
    mode,epoch,iters,initial=rr(16),rr(24),rr(40),rr(48);sk,sw,ek,ew,ik=ph(8),ph(16),ph(24),ph(32),ph(40)
    at=f.op('int.add.wrap',(p['payload'],f.op('int.add.wrap',(f.c(48),f.op('int.mul.wrap',(p['index'],f.c(32)))))))
    ck=f.call('getr',p['r'],at);cw=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(8))));bk=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(16))));bw=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(24))))
    work=f.op('int.add.wrap',(p['out'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['count'],f.c(16)))))))
    word=f.call('linearlr_value_v1',p['o'],work,mode,epoch,iters,ik,initial,sw,sk,ew,ek,cw,ck,bw,bk);error=f.call('getw',p['o'],work)
    f.branch(f.eq(error,f.c(0)),'save',[p[n]for n,_ in lp]+[word,work],'failed',[p['o'],p['out'],error])
    p=f.block('save',lp+[('word','u64'),('work','u64')]);dest=f.op('int.add.wrap',(p['out'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['index'],f.c(16)))))))
    kind=f.call('getw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))));f.call('putw',p['o'],dest,kind);f.call('putw',p['o'],f.op('int.add.wrap',(dest,f.c(8))),p['word']);f.jump('loop',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['index'],f.c(1))))
    p=f.block('failed',[('o','mutbuf'),('out','u64'),('error','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),p['error']);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.ret(f.c(32))
    p=f.block('done',[('o','mutbuf'),('out','u64'),('count','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),p['count']);f.ret(f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['count'],f.c(16))))));return f.body()

def clone_command(before):
    edits=[];value=before
    def replace(a,b):
        nonlocal value
        need(value.count(a)==1,'one exact command clone edit');value=value.replace(a,b);edits.append(dict(before=a,after=b,occurrences=1))
    replace('fn steplr_command_v1(', 'fn linearlr_command_v1(')
    replace('  v89:u64 = const() {"value":2}', '  v89:u64 = const() {"value":3}')
    replace('  v91:u64 = const() {"value":4}', '  v91:u64 = const() {"value":1}')
    for n in (113,126,191):replace(f'  v{n}:u64 = const() {{"value":16}}',f'  v{n}:u64 = const() {{"value":48}}')
    old=value[value.index('block gamma('):value.index('block types(')]
    new=old.split('\n',1)[0]+'\n'+'''  linear_header:u64 = call(p149,p152,p155) {"function":"linearlr_header_valid_v1"}
  linear_one:u64 = const() {"value":1}
  linear_ok:bool = compare.eq(linear_header,linear_one)
  linear_index:u64 = const() {"value":0}
  branch linear_ok types(p149,p150,p151,p152,p153,p154,p155,p156,linear_index) invalid(p150,p151,p153)
'''
    replace(old,new);replace('"function":"steplr_state_v1"','"function":"linearlr_state_v1"');replace('"function":"steplr_values_v1"','"function":"linearlr_values_v1"');replace('  v278:u64 = const() {"value":2}','  v278:u64 = const() {"value":3}')
    inverse=value
    for e in reversed(edits):need(inverse.count(e['after'])==1,'one command reverse edit');inverse=inverse.replace(e['after'],e['before'])
    need(inverse==before,'whole command clone inverse')
    return value,dict(source='steplr_command_v1',target='linearlr_command_v1',before=before,after=value,edits=edits)

def dispatch(before):
    ps=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('reply','u64')];f=Fn('steplr_command_v1',ps);p=f.block('start')
    length=f.op('int.cast',(f.op('buffer.len',(p['r'],),'usize'),),attrs={'mode':'wrap'});remaining=f.op('int.sub.wrap',(length,p['rec']))
    safe=f.andb(f.op('compare.le',(p['rec'],length),'bool'),f.op('compare.ge',(remaining,f.c(16)),'bool'))
    f.branch(safe,'version',[p[n]for n,_ in ps],'legacy',[p[n]for n,_ in ps]);p=f.block('version')
    version=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(8))));f.branch(f.eq(version,f.c(3)),'linear',[p[n]for n,_ in ps],'legacy',[p[n]for n,_ in ps])
    p=f.block('linear');f.ret(f.call('linearlr_command_v1',*[p[n]for n,_ in ps]));prefix=f.body().removesuffix('end\n')
    prefix=re.sub(r'\b([pv]\d+)\b',r'linear_dispatch_\1',prefix);prefix=prefix.replace('entry(start)','entry(linear_dispatch)').replace('block start(','block linear_dispatch(').replace(' legacy(',' start(')
    after=prefix+before.split('\n',1)[1]
    need(after[len(prefix):]==before.split('\n',1)[1],'entire original command block suffix retained')
    return after,dict(source='steplr_command_v1',target='steplr_command_v1',before=before,after=after,edits=[dict(before=before.split('\n',1)[0]+'\n',after=prefix,occurrences=1)],old_blocks_exact_suffix=True,old_version2_dispatch_uses_original_complete_blocks=True,additional_read_is_preceded_by_exact_readbuf_bounds=True)

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--runtime',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);cpu=time.process_time();start=time.monotonic()
    source=Path(a.runtime).resolve(strict=True);raw=source.read_bytes();need((len(raw),hashlib.sha256(raw).hexdigest())==PARENT,'exact whole v6 parent runtime');text=raw.decode()
    defs={m.group(1):m.group(0)for m in re.finditer(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S)};need(len(defs)==4648,'fixed complete parent function population')
    bodies=[scalar(),binary('linearlr_add64_v1','add64'),binary('linearlr_sub64_v1','sub64'),binary('linearlr_div64_v1','div64'),float_compare(),compare(),prev_float(),msb(),ratio(),previous_product(),scaled_delta(),factor('linearlr_chain_factor_v1',False),factor('linearlr_closed_factor_v1',True),value(),header_valid(),state(),values()]
    additions={re.match(r'fn (\w+)\(',b).group(1):b for b in bodies};clones=[]
    for source_name,target in [('steplr_i64_multiply_v1','linearlr_i64_multiply_v1'),('steplr_typed_multiply_v1','linearlr_typed_multiply_v1')]:
        before=defs[source_name];after=before.replace('fn '+source_name+'(','fn '+target+'(');edits=[dict(before='fn '+source_name+'(',after='fn '+target+'(',occurrences=1)]
        if source_name=='steplr_typed_multiply_v1':
            x='"function":"steplr_i64_multiply_v1"';y='"function":"linearlr_i64_multiply_v1"';need(after.count(x)==1,'one typed multiply callee');after=after.replace(x,y);edits.append(dict(before=x,after=y,occurrences=1))
        additions[target]=after;clones.append(dict(source=source_name,target=target,before=before,after=after,edits=edits))
    command,relation=clone_command(defs['steplr_command_v1']);additions['linearlr_command_v1']=command;clones.append(relation)
    after,relation=dispatch(defs['steplr_command_v1']);changed={'steplr_command_v1':after}
    for row in [relation,*clones]:
        v=row['before']
        for e in row['edits']:need(v.count(e['before'])==1,'whole relation forward uniqueness');v=v.replace(e['before'],e['after'])
        need(v==row['after'],'whole relation forward')
        for e in reversed(row['edits']):need(v.count(e['after'])==1,'whole relation reverse uniqueness');v=v.replace(e['after'],e['before'])
        need(v==row['before'],'whole relation inverse')
    need(not(set(additions)&set(defs)),'new private function names distinct')
    protocol=dict(opcode=61131,version=3,modes={'0':'chain get_lr','1':'closed-form get_lr'},request_fields=['opcode','version','mode','signed_epoch_word','step_count','typed_total_iters_word','is_initial','payload_offset'],payload='count,start_kind,start_word,end_kind,end_word,total_iters_kind; then count current_kind/current_word/base_kind/base_word records',reply='value=3; epoch_word,step_count,semantic_error,count; count kind/word results; same 1056-byte reply scratch capacity',semantic_errors={'0':'success','6':'signed64 initial integer-product scope','7':'float division by zero','8':'integer division by zero'},counter_operations='unchanged 61131 version2 modes2/3/4')
    scope=dict(new_public_api='LinearLR',rates='float64/signed64 integer/bool as existing native profile',factors='float64, or constructor-valid integer/bool start=1 and end=0/1',total_iters='binary64/signed64 integer/bool',epochs='existing signed64 epoch scope',integer_ratio='unsigned64 numerator / positive unsigned65 denominator, exact quotient bits and RNE',Tensor_LR=False,unbounded_integer_LR=False,arbitrary_invalid_integer_factor_state_load=False,numerical_qualification=False,old_StepLR_ExponentialLR_bodies_unchanged=True,all_group_results_before_client_commit=True,whole_Owner_qualification=False,all14_limits_unchanged=True)
    patch=dict(schema='heptatorch.linearlr.scoped-HIA-patch.v1',parent_runtime=pin(raw),changed=changed,additions=additions,relations=[relation],clone_relations=clones,placements={n:MATH for n in additions},protocol=protocol,scope=scope)
    out=Path(a.output).absolute();need(not out.exists(),'fresh output');out.mkdir(parents=True);put(out/'PATCH.json',dump(patch));put(out/'COMPLETE_NEW_BODIES.hepta',''.join(additions.values()).encode())
    report=dict(schema='heptatorch.linearlr.source-generator.v1',status='PASS_SOURCE_GENERATION_ONLY',source=pin(raw),emitter=pin(FN_SOURCE.read_bytes()),control=pin(Path(__file__).read_bytes()),patch=pin(dump(patch)),old_functions=4648,changed_functions=sorted(changed),new_functions=sorted(additions),new_population=4648+len(additions),all_complete_relations_reversed=True,HIA_VM_native_Torch_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=512<<20));put(out/'REPORT.json',dump(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__': main()
