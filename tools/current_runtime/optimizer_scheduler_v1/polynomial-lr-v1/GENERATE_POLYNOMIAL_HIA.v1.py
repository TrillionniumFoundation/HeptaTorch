#!/usr/bin/env python3
"""Create PolynomialLR HIA arithmetic on exact D7, preserving existing bodies."""
import argparse, hashlib, json, re, resource, signal, time, types
from pathlib import Path

RUNTIME = {'bytes': 16237479, 'sha256': '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7'}
MATH = 'source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta'
U26 = 'source82/tools/current_runtime/source/units/scan3920v1_26.hepta'
MATH_PIN = (201291, '817f87adabfa985c180808ddfeb310d4064308f7f15512498e9520e627ba771d')
U26_PIN = (570156, 'e1a97d6fc5ba0770b6b2707fc72b7d901fc8f23e510f40456d7dd6387029c697')
EMITTER_PIN = (50742, 'eac00b0a6a0cbee213f9d0cab38afc2518c9a2ffb684dd74af8b4b9e94f094c4')
SIGN, ABS, INF, ONE = 1 << 63, (1 << 63)-1, 0x7ff0000000000000, 0x3ff0000000000000
RELOCATIONS = ['pow192_put', 'powcompat_exp', 'powcompat_expscale', 'powcompat_exptail', 'powcompat_invc', 'powcompat_logc', 'powcompat_logtail', 'steplr_log_at_v1']
VALUE_PARAMS = [('o','mutbuf'),('work','u64'),('mode','u64'),('epoch','u64'),('iters','u64'),('iter_kind','u64'),('initial','u64'),('power','u64'),('power_kind','u64'),('reserved','u64'),('reserved_kind','u64'),('current','u64'),('current_kind','u64'),('base','u64'),('base_kind','u64')]
FACTOR_PARAMS = [('o','mutbuf'),('work','u64'),('mode','u64'),('epoch','u64'),('iters','u64'),('iter_kind','u64'),('power','u64'),('power_kind','u64')]

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb') as f: need(f.write(b)==len(b),'whole output write')
    need(p.read_bytes()==b,'whole output reread')
def whole(text,name):
    m=re.search(r'^fn '+re.escape(name)+r'\([^\n]* entry\([^\n]*\)\n.*?^end\n',text,re.M|re.S)
    need(m is not None,'whole provider '+name);return m.group(0)
def args(p,ps): return [p[n]for n,_ in ps]
def error_block(f,name,code):
    p=f.block(name,[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(code));f.ret(f.c(0))

def exponent_class(Fn):
    """Finite exponent: 0 noninteger, 1 even integer, 2 odd integer."""
    f=Fn('polynomiallr_exponent_class_v1',[('word','u64')]);p=f.block('start')
    ab=f.op('bit.and',(p['word'],f.c(ABS)));exp=f.op('int.shr.checked',(ab,f.c(52)))
    f.branch(f.op('compare.lt',(exp,f.c(1023)),'bool'),'fraction',[],'large',[ab,exp])
    f.block('fraction',[]);f.ret(f.c(0))
    p=f.block('large',[('ab','u64'),('exp','u64')]);f.branch(f.op('compare.gt',(p['exp'],f.c(1075)),'bool'),'even',[],'bits',[p['ab'],p['exp']])
    f.block('even',[]);f.ret(f.c(1))
    p=f.block('bits',[('ab','u64'),('exp','u64')]);shift=f.op('int.sub.wrap',(f.c(1075),p['exp']));mask=f.op('int.sub.wrap',(f.op('int.shl.checked',(f.c(1),shift)),f.c(1)))
    mant=f.op('bit.or',(f.op('bit.and',(p['ab'],f.c((1<<52)-1))),f.c(1<<52)));tail=f.op('bit.and',(mant,mask))
    f.branch(f.ne(tail,f.c(0)),'fraction',[],'integer',[mant,shift])
    p=f.block('integer',[('mant','u64'),('shift','u64')]);word=f.op('int.shr.checked',(p['mant'],p['shift']));odd=f.ne(f.op('bit.and',(word,f.c(1))),f.c(0));f.ret(f.select(odd,f.c(2),f.c(1)))
    return f.body()

def ratio(Fn):
    ps=[('o','mutbuf'),('work','u64'),('numerator','u64'),('numerator_kind','u64'),('denominator','u64'),('denominator_kind','u64'),('previous','u64')]
    f=Fn('polynomiallr_ratio_v1',ps);p=f.block('start');both=f.andb(f.ne(p['numerator_kind'],f.c(0)),f.ne(p['denominator_kind'],f.c(0)))
    f.branch(both,'integer',args(p,ps),'float',args(p,ps))
    p=f.block('integer');f.branch(f.eq(p['denominator'],f.c(0)),'integer_zero',[p['o'],p['work']],'integer_nonzero',args(p,ps));error_block(f,'integer_zero',8)
    p=f.block('integer_nonzero');wrapped=f.op('int.sub.wrap',(p['numerator'],p['previous']));min_previous=f.andb(f.ne(p['previous'],f.c(0)),f.eq(p['numerator'],f.c(SIGN)))
    negative=f.orb(min_previous,f.ne(f.op('bit.and',(wrapped,f.c(SIGN))),f.c(0)));nm=f.select(negative,f.op('int.sub.wrap',(f.c(0),wrapped)),wrapped);ns=f.select(negative,f.c(SIGN),f.c(0))
    ds=f.op('bit.and',(p['denominator'],f.c(SIGN)));dm=f.select(f.ne(ds,f.c(0)),f.op('int.sub.wrap',(f.c(0),p['denominator'])),p['denominator']);sg=f.op('bit.xor',(ns,ds));f.ret(f.call('linearlr_integer_ratio_v1',nm,dm,f.c(0),sg))
    p=f.block('float');n=f.call('linearlr_scalar_f64_v1',p['numerator'],p['numerator_kind']);previous=f.call('linearlr_epoch_previous_f64_v1',p['numerator']);n=f.select(f.ne(p['previous'],f.c(0)),previous,n);d=f.call('linearlr_scalar_f64_v1',p['denominator'],p['denominator_kind'])
    f.branch(f.eq(f.op('bit.and',(d,f.c(ABS))),f.c(0)),'float_zero',[p['o'],p['work']],'divide',[n,d]);error_block(f,'float_zero',7)
    p=f.block('divide',[('n','u64'),('d','u64')]);f.ret(f.call('linearlr_div64_v1',p['n'],p['d']))
    return f.body()

def factor(Fn):
    f=Fn('polynomiallr_factor_v1',FACTOR_PARAMS);p=f.block('start');f.call('putw',p['o'],p['work'],f.c(0));f.branch(f.eq(p['mode'],f.c(4)),'chain',args(p,FACTOR_PARAMS),'closed',args(p,FACTOR_PARAMS))
    p=f.block('chain');r=f.call('polynomiallr_ratio_v1',p['o'],p['work'],p['epoch'],f.c(1),p['iters'],p['iter_kind'],f.c(0));e=f.call('getw',p['o'],p['work'])
    f.branch(f.eq(e,f.c(0)),'chain_previous',args(p,FACTOR_PARAMS)+[r],'failed',[])
    p=f.block('chain_previous',FACTOR_PARAMS+[('ratio','u64')]);numerator=f.call('linearlr_sub64_v1',f.c(ONE),p['ratio']);r=f.call('polynomiallr_ratio_v1',p['o'],p['work'],p['epoch'],f.c(1),p['iters'],p['iter_kind'],f.c(1));e=f.call('getw',p['o'],p['work'])
    f.branch(f.eq(e,f.c(0)),'chain_denominator',[p['o'],p['work'],p['power'],p['power_kind'],numerator,r],'failed',[])
    cp=[('o','mutbuf'),('work','u64'),('power','u64'),('power_kind','u64'),('numerator','u64'),('ratio','u64')];p=f.block('chain_denominator',cp);den=f.call('linearlr_sub64_v1',f.c(ONE),p['ratio'])
    f.branch(f.eq(f.op('bit.and',(den,f.c(ABS))),f.c(0)),'denominator_zero',[p['o'],p['work']],'chain_divide',[p['o'],p['work'],p['power'],p['power_kind'],p['numerator'],den]);error_block(f,'denominator_zero',7)
    p=f.block('chain_divide',[('o','mutbuf'),('work','u64'),('power','u64'),('power_kind','u64'),('numerator','u64'),('denominator','u64')]);base=f.call('linearlr_div64_v1',p['numerator'],p['denominator']);f.jump('power',p['o'],p['work'],base,p['power'],p['power_kind'])
    p=f.block('closed');cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iter_kind']);less=f.eq(cmp,f.c(1));num=f.select(less,p['epoch'],p['iters']);kind=f.select(less,f.c(1),p['iter_kind']);r=f.call('polynomiallr_ratio_v1',p['o'],p['work'],num,kind,p['iters'],p['iter_kind'],f.c(0));e=f.call('getw',p['o'],p['work'])
    f.branch(f.eq(e,f.c(0)),'closed_subtract',[p['o'],p['work'],r,p['power'],p['power_kind']],'failed',[])
    p=f.block('closed_subtract',[('o','mutbuf'),('work','u64'),('ratio','u64'),('power','u64'),('power_kind','u64')]);base=f.call('linearlr_sub64_v1',f.c(ONE),p['ratio']);f.jump('power',p['o'],p['work'],base,p['power'],p['power_kind'])
    p=f.block('power',[('o','mutbuf'),('work','u64'),('base','u64'),('power','u64'),('power_kind','u64')]);y=f.call('linearlr_scalar_f64_v1',p['power'],p['power_kind']);f.ret(f.call('polynomiallr_power_v1',p['o'],p['work'],p['base'],y))
    f.block('failed',[]);f.ret(f.c(0));return f.body()

def value(Fn):
    f=Fn('polynomiallr_value_v1',VALUE_PARAMS);p=f.block('start');f.call('putw',p['o'],p['work'],f.c(0));f.branch(f.eq(p['mode'],f.c(4)),'chain',args(p,VALUE_PARAMS),'evaluate',args(p,VALUE_PARAMS))
    p=f.block('chain');f.branch(f.ne(p['initial'],f.c(0)),'unchanged',[p['o'],p['work'],p['current'],p['current_kind']],'later',args(p,VALUE_PARAMS))
    p=f.block('later');cmp=f.call('linearlr_compare_v1',p['epoch'],p['iters'],p['iter_kind']);f.branch(f.eq(cmp,f.c(2)),'unchanged',[p['o'],p['work'],p['current'],p['current_kind']],'evaluate',args(p,VALUE_PARAMS))
    p=f.block('unchanged',[('o','mutbuf'),('work','u64'),('rate','u64'),('kind','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),p['kind']);f.ret(p['rate'])
    p=f.block('evaluate');coefficient=f.call('polynomiallr_factor_v1',*args(p,FACTOR_PARAMS));e=f.call('getw',p['o'],p['work']);chain=f.eq(p['mode'],f.c(4));rate=f.select(chain,p['current'],p['base']);kind=f.select(chain,p['current_kind'],p['base_kind'])
    f.branch(f.eq(e,f.c(0)),'multiply',[p['o'],p['work'],rate,kind,coefficient],'failed',[])
    p=f.block('multiply',[('o','mutbuf'),('work','u64'),('rate','u64'),('kind','u64'),('coefficient','u64')]);f.ret(f.call('linearlr_typed_multiply_v1',p['o'],p['work'],p['rate'],p['kind'],p['coefficient'],f.c(0)))
    f.block('failed',[]);f.ret(f.c(0));return f.body()

def prefix_body(Fn,original,prefix):
    name=re.match(r'fn (\w+)\(',original).group(1)
    need(prefix.startswith('fn '+name+'(')and prefix.endswith('end\n'),'prefix exact target')
    prefix=re.sub(r'\b([pv][0-9]+)\b',r'polynomial_\1',prefix)
    prefix=prefix.replace('entry(start)','entry(polynomial_dispatch)').replace('block start(','block polynomial_dispatch(').replace('original_start(','start(')
    addition=prefix[:-4];old_header,blocks=original.split('\n',1);after=addition+blocks
    need(after[len(addition):]==blocks and old_header+'\n'+after[len(addition):]==original,'all original blocks exact suffix and whole inverse')
    return after,dict(kind='complete_original_blocks_exact_suffix',original_header=old_header,added_complete_prefix=addition,whole_original_blocks_unchanged=True)

def header_prefix(Fn,original):
    ps=[('r','readbuf'),('rec','u64'),('payload','u64')];f=Fn('linearlr_header_valid_v1',ps);p=f.block('start');mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))))
    f.branch(f.op('compare.le',(mode,f.c(3)),'bool'),'original_start',args(p,ps),'polynomial_header',args(p,ps));p=f.block('polynomial_header')
    rd=lambda off:f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(off))))
    pk,pw,rk,rw,ik=rd(8),rd(16),rd(24),rd(32),rd(40);iw=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))));initial=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))))
    pok=f.andb(f.op('compare.le',(pk,f.c(2)),'bool'),f.orb(f.ne(pk,f.c(2)),f.op('compare.le',(pw,f.c(1)),'bool')))
    iok=f.andb(f.op('compare.le',(ik,f.c(2)),'bool'),f.orb(f.ne(ik,f.c(2)),f.op('compare.le',(iw,f.c(1)),'bool')))
    reserved=f.andb(f.eq(rk,f.c(1)),f.eq(rw,f.c(1)));tail=f.andb(iok,f.op('compare.le',(initial,f.c(1)),'bool'));ok=f.andb(f.andb(pok,reserved),tail);f.ret(f.select(ok,f.c(1),f.c(0)))
    return prefix_body(Fn,original,f.body())

def value_prefix(Fn,original):
    f=Fn('linearlr_value_v1',VALUE_PARAMS);p=f.block('start');f.branch(f.op('compare.le',(p['mode'],f.c(3)),'bool'),'original_start',args(p,VALUE_PARAMS),'polynomial_value',args(p,VALUE_PARAMS))
    p=f.block('polynomial_value');f.ret(f.call('polynomiallr_value_v1',*args(p,VALUE_PARAMS)));return prefix_body(Fn,original,f.body())

def values_prefix(Fn,original):
    ps=[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64'),('payload','u64'),('count','u64')];f=Fn('linearlr_values_v1',ps);p=f.block('start');mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))));empty_chain=f.andb(f.eq(mode,f.c(4)),f.eq(p['count'],f.c(0)))
    f.branch(empty_chain,'polynomial_empty_initial',args(p,ps),'original_start',args(p,ps))
    p=f.block('polynomial_empty_initial');initial=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))));f.branch(f.ne(initial,f.c(0)),'original_start',args(p,ps),'polynomial_empty_later',args(p,ps))
    p=f.block('polynomial_empty_later');epoch=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(24))));iters=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))));ik=f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(40))));cmp=f.call('linearlr_compare_v1',epoch,iters,ik)
    f.branch(f.eq(cmp,f.c(2)),'original_start',args(p,ps),'polynomial_empty_evaluate',args(p,ps)+[epoch,iters,ik])
    p=f.block('polynomial_empty_evaluate',ps+[('epoch','u64'),('iters','u64'),('ik','u64')]);pk=f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(8))));pw=f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(16))));work=f.op('int.add.wrap',(p['out'],f.c(32)))
    f.call('polynomiallr_factor_v1',p['o'],work,f.c(4),p['epoch'],p['iters'],p['ik'],pw,pk);e=f.call('getw',p['o'],work)
    f.branch(f.eq(e,f.c(0)),'original_start',args(p,ps),'polynomial_empty_error',[p['o'],p['out'],e])
    p=f.block('polynomial_empty_error',[('o','mutbuf'),('out','u64'),('error','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),p['error']);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.ret(f.c(32))
    return prefix_body(Fn,original,f.body())

def replace_once(s,a,b):
    need(s.count(a)==1,'unique complete edit');t=s.replace(a,b);need(t.count(b)==1 and t.replace(b,a)==s,'complete exact inverse');return t
def unit_exports(text):
    line=text.splitlines(keepends=True)[1];need(line.startswith('exports(')and line.endswith(')\n'),'complete unit export line');return line,line[len('exports('):-2].split(',')
def relocate(math,u26,originals,additions):
    mx,mnames=unit_exports(math);ux,unames=unit_exports(u26);relations=[];declarations=[]
    for n in RELOCATIONS:
        body=whole(u26,n);need(body==originals[n],'full exact relocation source');header=body.splitlines()[0];decl=header[:header.index(' entry(')]+' external()\n'
        need(u26.count(body)==1,'one whole original moved definition');u26=u26.replace(body,'');declarations.append(decl);math+=body;need(n in unames and n not in mnames,'unique provider and export before relocation');unames.remove(n);mnames.append(n)
        relations.append(dict(name=n,source_unit=U26,destination_unit=MATH,body=body,source_import=decl,complete_body_unchanged=True,original_header=header))
    for n,b in additions.items():need(n not in mnames,'new private export');mnames.append(n);math+=b
    math=replace_once(math,mx,'exports('+','.join(mnames)+')\n');u26=replace_once(u26,ux,'exports('+','.join(unames)+')\n'+''.join(declarations))
    need(len(re.findall(r'^fn ',u26,re.M))==256,'original unit26 exact declaration cap')
    for source in(math,u26):need(len(re.findall(r'^fn ',source,re.M))<=256 and len(re.findall(r'^block ',source,re.M))<=2560 and source.count(' = ')<=8192,'original three source-unit caps')
    return math,u26,relations,dict(math_exports_before=mx,math_exports_after='exports('+','.join(mnames)+')\n',unit26_exports_before=ux,unit26_exports_after='exports('+','.join(unames)+')\n')

def power(Fn):
    """Scalar-pow classifications and the original split-log/exp HIA providers."""
    ps=[('o','mutbuf'),('work','u64'),('base','u64'),('exponent','u64')];f=Fn('polynomiallr_power_v1',ps);p=f.block('start');f.call('putw',p['o'],p['work'],f.c(0))
    ya=f.op('bit.and',(p['exponent'],f.c(ABS)));f.branch(f.eq(ya,f.c(0)),'one',[],'base_nan',args(p,ps)+[ya]);f.block('one',[]);f.ret(f.c(ONE))
    xs=ps+[('ya','u64')];p=f.block('base_nan',xs);xa=f.op('bit.and',(p['base'],f.c(ABS)))
    f.branch(f.op('compare.gt',(xa,f.c(INF)),'bool'),'return_word',[p['base']],'exponent_nan',args(p,xs)+[xa])
    p=f.block('return_word',[('word','u64')]);f.ret(p['word'])
    qs=xs+[('xa','u64')];p=f.block('exponent_nan',qs);nan=f.op('compare.gt',(p['ya'],f.c(INF)),'bool')
    f.branch(nan,'nan_exponent',[p['base'],p['exponent']],'exponent_infinite',args(p,qs))
    p=f.block('nan_exponent',[('base','u64'),('exponent','u64')]);f.ret(f.select(f.eq(p['base'],f.c(ONE)),f.c(ONE),p['exponent']))
    p=f.block('exponent_infinite',qs);f.branch(f.eq(p['ya'],f.c(INF)),'infinite_exponent',[p['xa'],p['exponent']],'finite_exponent',args(p,qs))
    p=f.block('infinite_exponent',[('xa','u64'),('exponent','u64')]);f.branch(f.eq(p['xa'],f.c(ONE)),'one',[],'infinite_limit',[p['xa'],p['exponent']])
    p=f.block('infinite_limit',[('xa','u64'),('exponent','u64')]);above=f.op('compare.gt',(p['xa'],f.c(ONE)),'bool');positive=f.eq(f.op('bit.and',(p['exponent'],f.c(SIGN))),f.c(0));grow=f.eq(above,positive);f.ret(f.select(grow,f.c(INF),f.c(0)))
    p=f.block('finite_exponent',qs);cl=f.call('polynomiallr_exponent_class_v1',p['exponent']);odd=f.eq(cl,f.c(2));sg=f.select(odd,f.op('bit.and',(p['base'],f.c(SIGN))),f.c(0));negative=f.ne(f.op('bit.and',(p['exponent'],f.c(SIGN))),f.c(0))
    f.branch(f.eq(p['xa'],f.c(INF)),'infinite_base',[sg,f.select(negative,f.c(0),f.c(INF))],'finite_base',args(p,qs)+[cl,sg])
    p=f.block('infinite_base',[('sign','u64'),('magnitude','u64')]);f.ret(f.op('bit.or',(p['sign'],p['magnitude'])))
    fs=qs+[('classification','u64'),('sign','u64')];p=f.block('finite_base',fs)
    f.branch(f.eq(p['xa'],f.c(0)),'zero_base',[p['o'],p['work'],p['exponent'],p['sign']],'negative_base',args(p,fs))
    p=f.block('zero_base',[('o','mutbuf'),('work','u64'),('exponent','u64'),('sign','u64')]);negative=f.ne(f.op('bit.and',(p['exponent'],f.c(SIGN))),f.c(0));f.branch(negative,'zero_error',[p['o'],p['work']],'return_word',[p['sign']])
    error_block(f,'zero_error',2)
    p=f.block('negative_base',fs);negative=f.ne(f.op('bit.and',(p['base'],f.c(SIGN))),f.c(0));complex_result=f.andb(negative,f.eq(p['classification'],f.c(0)))
    f.branch(complex_result,'complex_outside_scalar_protocol',[p['o'],p['work']],'unit_base',args(p,fs));error_block(f,'complex_outside_scalar_protocol',9)
    p=f.block('unit_base',fs);f.branch(f.eq(p['xa'],f.c(ONE)),'signed_one',[p['sign']],'unit_exponent',args(p,fs))
    p=f.block('signed_one',[('sign','u64')]);f.ret(f.op('bit.or',(f.c(ONE),p['sign'])))
    p=f.block('unit_exponent',fs);f.branch(f.eq(p['exponent'],f.c(ONE)),'return_word',[p['base']],'normality',[p['o'],p['work'],p['xa'],p['exponent'],p['sign']])
    ep=[('o','mutbuf'),('work','u64'),('absolute','u64'),('exponent','u64'),('sign','u64')];p=f.block('normality',ep)
    f.branch(f.op('compare.lt',(p['absolute'],f.c(1<<52)),'bool'),'normalize',args(p,ep),'evaluate',args(p,ep))
    p=f.block('normalize',ep);scaled=f.call('mul64',p['absolute'],f.c(0x4330000000000000));adjusted=f.op('int.sub.wrap',(scaled,f.c(52<<52)));f.jump('evaluate',p['o'],p['work'],adjusted,p['exponent'],p['sign'])
    p=f.block('evaluate',ep);head=f.call('steplr_log_at_v1',p['o'],p['work'],p['absolute']);tail=f.call('getw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))))
    high=f.call('mul64',p['exponent'],head);err=f.call('native_elu_fma64',p['exponent'],head,f.op('bit.xor',(high,f.c(SIGN))));low=f.call('native_elu_fma64',p['exponent'],tail,err);word=f.call('powcompat_exp',high,low)
    f.branch(f.eq(word,f.c(INF)),'overflow',[p['o'],p['work']],'signed_result',[word,p['sign']]);error_block(f,'overflow',3)
    p=f.block('signed_result',[('word','u64'),('sign','u64')]);f.ret(f.op('bit.or',(p['word'],p['sign'])))
    return f.body()

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu,wall=time.process_time(),time.monotonic();need(not a.output.exists(),'new generator output');a.output.mkdir(parents=True)
    def fixed(name,expected):
        b=(a.inputs/name).read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==expected,'fixed whole input '+name);return b.decode()
    mt=fixed('f64_normalization_math_r46_v1.hepta',MATH_PIN);ut=fixed('scan3920v1_26.hepta',U26_PIN);em=fixed('ORIGINAL_GENERATE_STEPLR.v4.py',EMITTER_PIN)
    module=types.ModuleType('fixed_original_emitter');module.__file__=str(a.inputs/'ORIGINAL_GENERATE_STEPLR.v4.py');exec(compile(em,module.__file__,'exec'),module.__dict__);Fn=module.Fn
    originals={m.group(1):m.group(0)for s in(mt,ut)for m in re.finditer(r'^fn (\w+)\([^\n]* entry\([^\n]*\)\n.*?^end\n',s,re.M|re.S)}
    additions={}
    for f in(exponent_class,power,ratio,factor,value):
        body=f(Fn);name=re.match(r'fn (\w+)\(',body).group(1);need(name not in originals,'new unique name');additions[name]=body
    changes={};relations=[];name='linearlr_command_v1';before=whole(mt,name);after=before
    edits=[('  v91:u64 = const() {"value":3}\n  v92:bool = compare.le(v85,v91)','  v91:u64 = const() {"value":5}\n  v92:bool = compare.le(v85,v91)'),('  v138:u64 = const() {"value":4}\n  v139:bool = compare.ge(p122,v138)','  v138:u64 = const() {"value":6}\n  v139:bool = compare.ge(p122,v138)'),('  v240:u64 = const() {"value":4}\n  v241:bool = compare.ge(p232,v240)','  v240:u64 = const() {"value":6}\n  v241:bool = compare.ge(p232,v240)')]
    for b,c in edits:after=replace_once(after,b,c)
    changes[name]=dict(before=before,after=after);relations.append(dict(name=name,kind='three_exact_mode_constants',edits=[dict(before=b,after=c,occurrences=1)for b,c in edits]))
    for name,make in [('linearlr_header_valid_v1',header_prefix),('linearlr_value_v1',value_prefix),('linearlr_values_v1',values_prefix)]:
        before=whole(mt,name);after,r=make(Fn,before);changes[name]=dict(before=before,after=after);relations.append(dict(name=name,**r))
    changed_math=mt
    for name,row in changes.items():
        # Parameter names change only in generated entry plumbing; ordered types,
        # result, and effects remain the original ABI.
        abi=lambda s:(re.findall(r':(\w+)',s.splitlines()[0]),s.splitlines()[0].split(' -> ',1)[1].split(' entry(',1)[0])
        need(abi(row['before'])==abi(row['after']),'original public ABI');changed_math=replace_once(changed_math,row['before'],row['after'])
    newmath,new26,moves,exports=relocate(changed_math,ut,originals,additions)
    for name,body in {**additions,**{n:r['after']for n,r in changes.items()}}.items():
        blocks=re.findall(r'^block (\w+)\(',body,re.M);need(len(blocks)==len(set(blocks)),name+' unique blocks')
        defs=re.findall(r'\b([A-Za-z_][A-Za-z_0-9]*):(?:u64|u32|u8|usize|bool|readbuf|mutbuf)',body.split('\n',1)[1]);need(len(defs)==len(set(defs)),name+' globally unique SSA definitions')
    patch=dict(schema='heptatorch.polynomiallr.scoped-five-function-HIA.v1',parent_runtime=RUNTIME,parent_units={MATH:pin(mt.encode()),U26:pin(ut.encode())},changed=changes,additions=additions,relations=relations,relocations=moves,unit_export_relations=exports,complete_units={MATH:dict(before=mt,after=newmath),U26:dict(before=ut,after=new26)},placement={n:MATH for n in additions},protocol=dict(opcode=61131,version=3,old_modes=[0,1,2,3],new_modes={'4':'PolynomialLR chain','5':'PolynomialLR closed'},payload='count,power_kind,power_word,reserved_kind=1,reserved_word=1,total_iters_kind; then current_kind/current_word/base_kind/base_word',counter_operations='unchanged version2 modes2/3/4',semantic_errors={'2':'zero to finite negative power','3':'finite power overflow','7':'float division by zero','8':'integer true division by zero','9':'complex-valued result outside this scalar protocol'}),scope=dict(rates='binary64/signed64 integer/bool',total_iters='binary64/signed64 integer/bool',power='binary64/signed64 integer/bool converted as CPython float-base power',epochs='existing signed64 epoch scope',complex_learning_rates=False,Tensor_learning_rates=False,unbounded_integer_learning_rates=False,all_old_modes_and_public_ABI_retained=True,empty_chain_factor_evaluated_before_group_iteration=True,empty_closed_list_skips_factor=True,all_group_output_before_client_assignment=True,old_functions_relocated_whole_without_arithmetic_edits=True,numerical_qualification=False,all14_caps_unchanged=True))
    put(a.output/'PATCH.json',enc(patch));put(a.output/'COMPLETE_NEW_BODIES.hepta',''.join(additions.values()).encode())
    report=dict(schema='heptatorch.polynomiallr.source-generation.v1',status='PASS_COMPLETE_PREPARED_HIA_SOURCE_ONLY',parent_runtime=RUNTIME,patch=pin(enc(patch)),changed_functions=sorted(changes),new_functions=sorted(additions),relocated_original_functions=RELOCATIONS,candidate_units={MATH:pin(newmath.encode()),U26:pin(new26.encode())},unit_census={n:dict(declarations=len(re.findall(r'^fn ',s,re.M)),blocks=len(re.findall(r'^block ',s,re.M)),instructions=s.count(' = '))for n,s in[(MATH,newmath),(U26,new26)]},original14_caps_unchanged=True,VM_native_Torch_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU=10,wall=15,AS=268435456));need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original source generation resource bounds');signal.alarm(0);put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
