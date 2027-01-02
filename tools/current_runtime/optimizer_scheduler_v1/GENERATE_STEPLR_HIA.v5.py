#!/usr/bin/env python3
"""Generate a scoped native StepLR command; do not evaluate scheduler arithmetic."""
import argparse, hashlib, json, re, time
from pathlib import Path

PARENT_RUNTIME = (16107085, 'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719')
SIGN = 1 << 63
ABS = SIGN - 1
INF = 0x7ff0000000000000
ONE = 0x3ff0000000000000
OPCODE = 61131

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

class Fn:
    def __init__(self, name, params):
        self.name, self.params, self.lines, self.serial = name, params, [], 0
    def block(self, name, params=None):
        params = self.params if params is None else params
        args = {}
        for logical, typ in params:
            self.serial += 1
            args[logical] = f'p{self.serial}'
        self.lines.append('block ' + name + '(' + ','.join(args[n]+':'+t for n,t in params) + ')')
        return args
    def op(self, opcode, args=(), typ='u64', attrs=None):
        self.serial += 1
        v = f'v{self.serial}'
        text = f'  {v}:{typ} = {opcode}(' + ','.join(args) + ')'
        if attrs is not None:
            text += ' ' + json.dumps(attrs, separators=(',', ':'))
        self.lines.append(text)
        return v
    def c(self, value, typ='u64'):
        return self.op('const', (), typ, {'value': value})
    def call(self, name, *args):
        return self.op('call', args, attrs={'function': name})
    def eq(self, a, b): return self.op('compare.eq', (a,b), 'bool')
    def ne(self, a, b): return self.op('compare.ne', (a,b), 'bool')
    def andb(self, a, b): return self.op('bool.and', (a,b), 'bool')
    def orb(self, a, b): return self.op('bool.or', (a,b), 'bool')
    def select(self, c, a, b): return self.op('select', (c,a,b))
    def target(self, name, args): return name+'('+','.join(args)+')'
    def branch(self, c, yes, ya, no, na):
        self.lines.append('  branch '+c+' '+self.target(yes,ya)+' '+self.target(no,na))
    def jump(self, name, *args): self.lines.append('  jump '+self.target(name,args))
    def ret(self, v): self.lines.append('  ret('+v+')')
    def body(self):
        header = 'fn '+self.name+self.lines[0].removeprefix('block start')+' -> (u64) effects(read,write,trap) entry(start)'
        return header+'\n'+'\n'.join(self.lines)+'\nend\n'

def floor_magnitude():
    f=Fn('steplr_floor_magnitude_v1',[('epoch','u64'),('period','u64')]);p=f.block('start')
    z=f.c(0);one=f.c(1);sg=f.c(SIGN)
    sa=f.op('bit.and',(p['epoch'],sg));sb=f.op('bit.and',(p['period'],sg));neg=f.ne(sa,sb)
    aa=f.select(f.ne(sa,z),f.op('int.sub.wrap',(z,p['epoch'])),p['epoch'])
    ab=f.select(f.ne(sb,z),f.op('int.sub.wrap',(z,p['period'])),p['period'])
    q=f.op('int.div.checked',(aa,ab));rem=f.op('int.sub.wrap',(aa,f.op('int.mul.wrap',(q,ab))))
    correction=f.select(f.andb(neg,f.ne(rem,z)),one,z)
    f.ret(f.op('int.add.wrap',(q,correction)));return f.body()

def power():
    ps=[('o','mutbuf'),('at','u64'),('base','u64'),('magnitude','u64'),('negative','u64')]
    f=Fn('steplr_power_integer_v1',ps);p=f.block('start');z=f.c(0);f.call('putw',p['o'],p['at'],z)
    f.branch(f.eq(p['magnitude'],z),'one',[], 'classify',[p[n]for n,_ in ps])
    f.block('one',[]);f.ret(f.c(ONE))
    p=f.block('classify');ab=f.op('bit.and',(p['base'],f.c(ABS)));nan=f.op('compare.gt',(ab,f.c(INF)),'bool')
    f.branch(nan,'nan',[p['base']],'sign',[p[n]for n,_ in ps]+[ab])
    p=f.block('nan',[('base','u64')]);f.ret(p['base'])
    signps=ps+[('absolute','u64')];p=f.block('sign',signps);z=f.c(0)
    small=f.op('compare.lt',(p['magnitude'],f.c(1<<53)),'bool');odd=f.ne(f.op('bit.and',(p['magnitude'],f.c(1))),z)
    sign=f.select(f.andb(small,odd),f.op('bit.and',(p['base'],f.c(SIGN))),z)
    tail=[p['o'],p['at'],p['absolute'],p['magnitude'],p['negative'],sign]
    f.branch(f.eq(p['absolute'],f.c(INF)),'infinite',[p['negative'],sign],'finite',tail)
    p=f.block('infinite',[('negative','u64'),('sign','u64')]);val=f.select(f.ne(p['negative'],f.c(0)),f.c(0),f.c(INF));f.ret(f.op('bit.or',(val,p['sign'])))
    fp=[('o','mutbuf'),('at','u64'),('absolute','u64'),('magnitude','u64'),('negative','u64'),('sign','u64')]
    p=f.block('finite',fp);f.branch(f.eq(p['absolute'],f.c(0)),'zero',[p['o'],p['at'],p['negative'],p['sign']],'nonzero',[p[n]for n,_ in fp])
    p=f.block('zero',[('o','mutbuf'),('at','u64'),('negative','u64'),('sign','u64')]);f.branch(f.ne(p['negative'],f.c(0)),'zero_error',[p['o'],p['at']],'signed_zero',[p['sign']])
    p=f.block('zero_error',[('o','mutbuf'),('at','u64')]);f.call('putw',p['o'],p['at'],f.c(2));f.ret(f.c(0))
    p=f.block('signed_zero',[('sign','u64')]);f.ret(p['sign'])
    p=f.block('nonzero',fp);f.branch(f.eq(p['absolute'],f.c(ONE)),'signed_one',[p['sign']],'exponent',[p[n]for n,_ in fp])
    p=f.block('signed_one',[('sign','u64')]);f.ret(f.op('bit.or',(f.c(ONE),p['sign'])))
    p=f.block('exponent',fp)
    signed=f.call('integer_i64_to_f64',p['magnitude']);yp=f.select(f.eq(p['magnitude'],f.c(SIGN)),f.c(0x43e0000000000000),signed)
    y=f.op('bit.xor',(yp,f.select(f.ne(p['negative'],f.c(0)),f.c(SIGN),f.c(0))))
    f.branch(f.op('compare.lt',(p['absolute'],f.c(1<<52)),'bool'),'normalize',[p['o'],p['at'],p['absolute'],y,p['sign']],'evaluate',[p['o'],p['at'],p['absolute'],y,p['sign']])
    ep=[('o','mutbuf'),('at','u64'),('absolute','u64'),('exponent','u64'),('sign','u64')]
    p=f.block('normalize',ep);scaled=f.call('mul64',p['absolute'],f.c(0x4330000000000000));adjusted=f.op('int.sub.wrap',(scaled,f.c(52<<52)))
    f.jump('evaluate',p['o'],p['at'],adjusted,p['exponent'],p['sign'])
    p=f.block('evaluate',ep);head=f.call('steplr_log_at_v1',p['o'],p['at'],p['absolute'])
    tail=f.call('r43_local_getw_scan3920v1_26',p['o'],f.op('int.add.wrap',(p['at'],f.c(8))))
    high=f.call('mul64',p['exponent'],head);err=f.call('native_elu_fma64',p['exponent'],head,f.op('bit.xor',(high,f.c(SIGN))))
    low=f.call('native_elu_fma64',p['exponent'],tail,err);word=f.call('powcompat_exp',high,low)
    f.branch(f.eq(word,f.c(INF)),'overflow',[p['o'],p['at']],'result',[word,p['sign']])
    p=f.block('overflow',[('o','mutbuf'),('at','u64')]);f.call('putw',p['o'],p['at'],f.c(3));f.ret(f.c(0))
    p=f.block('result',[('word','u64'),('sign','u64')]);f.ret(f.op('bit.or',(p['word'],p['sign'])))
    return f.body()

def value():
    ps=[('o','mutbuf'),('work','u64'),('mode','u64'),('epoch','u64'),('period','u64'),('gamma','u64'),('current','u64'),('base','u64')]
    f=Fn('steplr_value_v1',ps);p=f.block('start');f.branch(f.eq(p['mode'],f.c(0)),'chain',[p[n]for n,_ in ps],'closed',[p[n]for n,_ in ps])
    p=f.block('chain');f.branch(f.eq(p['epoch'],f.c(0)),'current',[p['current']],'period',[p[n]for n,_ in ps])
    p=f.block('current',[('current','u64')]);f.ret(p['current'])
    p=f.block('period');f.branch(f.eq(p['period'],f.c(0)),'division_error',[p['o'],p['work']],'divisibility',[p[n]for n,_ in ps])
    p=f.block('divisibility');z=f.c(0);sg=f.c(SIGN)
    a=f.select(f.ne(f.op('bit.and',(p['epoch'],sg)),z),f.op('int.sub.wrap',(z,p['epoch'])),p['epoch'])
    b=f.select(f.ne(f.op('bit.and',(p['period'],sg)),z),f.op('int.sub.wrap',(z,p['period'])),p['period'])
    q=f.op('int.div.checked',(a,b));rem=f.op('int.sub.wrap',(a,f.op('int.mul.wrap',(q,b))))
    f.branch(f.eq(rem,z),'multiply',[p['current'],p['gamma']],'current',[p['current']])
    p=f.block('multiply',[('a','u64'),('b','u64')]);f.ret(f.call('mul64',p['a'],p['b']))
    p=f.block('closed');f.branch(f.eq(p['period'],f.c(0)),'division_error',[p['o'],p['work']],'power',[p[n]for n,_ in ps])
    p=f.block('division_error',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(1));f.ret(f.c(0))
    p=f.block('power');m=f.call('steplr_floor_magnitude_v1',p['epoch'],p['period']);negative=f.op('int.shr.checked',(f.op('bit.xor',(p['epoch'],p['period'])),f.c(63)))
    powered=f.call('steplr_power_integer_v1',p['o'],p['work'],p['gamma'],m,negative)
    error=f.call('r43_local_getw_scan3920v1_26',p['o'],p['work']);f.branch(f.eq(error,f.c(0)),'multiply',[p['base'],powered],'error',[])
    f.block('error',[]);f.ret(f.c(0));return f.body()

def state():
    ps=[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64')];f=Fn('steplr_state_v1',ps);p=f.block('start')
    def rd(off): return f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(off))))
    mode,epoch,count=rd(16),rd(24),rd(32)
    f.branch(f.eq(mode,f.c(2)),'count',[p['o'],p['out'],epoch,count],'epoch_dispatch',[p['o'],p['out'],mode,epoch,count])
    cp=[('o','mutbuf'),('out','u64'),('epoch','u64'),('count','u64')]
    p=f.block('count',cp);f.branch(f.eq(p['count'],f.c((1<<64)-1)),'overflow',[p[n]for n,_ in cp],'increment_count',[p[n]for n,_ in cp])
    p=f.block('increment_count',cp);f.jump('write',p['o'],p['out'],p['epoch'],f.op('int.add.wrap',(p['count'],f.c(1))),f.c(0))
    p=f.block('epoch_dispatch',[('o','mutbuf'),('out','u64'),('mode','u64'),('epoch','u64'),('count','u64')]);f.branch(f.eq(p['mode'],f.c(3)),'epoch',[p[n]for n,_ in cp],'unchanged',[p[n]for n,_ in cp])
    p=f.block('epoch',cp);f.branch(f.eq(p['epoch'],f.c(ABS)),'overflow',[p[n]for n,_ in cp],'increment_epoch',[p[n]for n,_ in cp])
    p=f.block('increment_epoch',cp);f.jump('write',p['o'],p['out'],f.op('int.add.wrap',(p['epoch'],f.c(1))),p['count'],f.c(0))
    p=f.block('unchanged',cp);f.jump('write',p['o'],p['out'],p['epoch'],p['count'],f.c(0))
    p=f.block('overflow',cp);f.jump('write',p['o'],p['out'],p['epoch'],p['count'],f.c(4))
    p=f.block('write',cp+[('error','u64')]);f.call('putw',p['o'],p['out'],p['epoch']);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(8))),p['count']);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),p['error']);f.ret(p['error']);return f.body()

def values_loop():
    ps=[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64'),('payload','u64'),('count','u64')];f=Fn('steplr_values_v1',ps);p=f.block('start')
    mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))))
    epoch=f.call('r43_local_getw_scan3920v1_26',p['o'],p['out'])
    period=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))))
    bad=f.andb(f.eq(mode,f.c(0)),f.andb(f.ne(epoch,f.c(0)),f.eq(period,f.c(0))))
    f.branch(bad,'division_error',[p['o'],p['out']],'loop',[p[n]for n,_ in ps]+[f.c(0)])
    lp=ps+[('index','u64')];p=f.block('loop',lp);f.branch(f.op('compare.lt',(p['index'],p['count']),'bool'),'item',[p[n]for n,_ in lp],'done',[p['o'],p['out'],p['count']])
    p=f.block('item',lp)
    mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))))
    epoch=f.call('r43_local_getw_scan3920v1_26',p['o'],p['out']);period=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))))
    gamma=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))))
    source_at=f.op('int.add.wrap',(p['payload'],f.op('int.add.wrap',(f.c(8),f.op('int.mul.wrap',(p['index'],f.c(16)))))))
    current=f.call('getr',p['r'],source_at);base=f.call('getr',p['r'],f.op('int.add.wrap',(source_at,f.c(8))))
    work=f.op('int.add.wrap',(p['out'],f.c(16)));word=f.call('steplr_value_v1',p['o'],work,mode,epoch,period,gamma,current,base)
    error=f.call('r43_local_getw_scan3920v1_26',p['o'],work)
    f.branch(f.eq(error,f.c(0)),'save',[p[n]for n,_ in lp]+[word],'failed',[p['o'],p['out']])
    p=f.block('save',lp+[('word','u64')]);dest=f.op('int.add.wrap',(p['out'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['index'],f.c(8)))))))
    f.call('putw',p['o'],dest,p['word']);f.jump('loop',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['index'],f.c(1))))
    p=f.block('division_error',[('o','mutbuf'),('out','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),f.c(1));f.jump('failed',p['o'],p['out'])
    p=f.block('failed',[('o','mutbuf'),('out','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.ret(f.c(32))
    p=f.block('done',[('o','mutbuf'),('out','u64'),('count','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),p['count']);f.ret(f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['count'],f.c(8))))));return f.body()

def command():
    ps=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64')];f=Fn('steplr_command_v1',ps);p=f.block('start')
    rl=f.op('int.cast',(f.op('buffer.len',(p['r'],),'usize'),),attrs={'mode':'wrap'});ol=f.op('int.cast',(f.op('buffer.len',(p['o'],),'usize'),),attrs={'mode':'wrap'})
    ok=f.andb(f.op('compare.ge',(rl,f.c(32)),'bool'),f.op('compare.le',(p['at'],ol),'bool'))
    f.branch(ok,'capacity',[p[n]for n,_ in ps]+[rl,ol],'unwritable',[])
    cp=ps+[('rlen','u64'),('olen','u64')];p=f.block('capacity',cp)
    remain=f.op('int.sub.wrap',(p['olen'],p['at']));f.branch(f.op('compare.ge',(remain,f.c(64)),'bool'),'records',[p[n]for n,_ in cp],'reply_capacity',[p['o'],p['s'],p['at'],remain])
    p=f.block('reply_capacity',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('remaining','u64')]);f.branch(f.op('compare.ge',(p['remaining'],f.c(32)),'bool'),'small',[p['o'],p['s'],p['at']],'unwritable',[])
    f.block('unwritable',[]);f.ret(f.c(0))
    p=f.block('records',cp);count=f.call('getr',p['r'],f.c(8));maximum=f.op('int.div.checked',(f.op('int.sub.wrap',(p['rlen'],f.c(32))),f.c(64)))
    f.branch(f.op('compare.le',(count,maximum),'bool'),'record',[p[n]for n,_ in cp]+[count],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('record',cp+[('commands','u64')]);floor=f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['commands'],f.c(64)))))
    low=f.op('compare.ge',(p['rec'],f.c(32)),'bool');high=f.op('compare.ge',(floor,p['rec']),'bool');delta=f.op('int.sub.wrap',(floor,p['rec']));aligned=f.eq(f.op('bit.and',(f.op('int.sub.wrap',(p['rec'],f.c(32))),f.c(63))),f.c(0))
    ok=f.andb(f.andb(low,high),f.andb(aligned,f.op('compare.ge',(delta,f.c(64)),'bool')))
    f.branch(ok,'fields',[p[n]for n,_ in cp]+[floor],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('fields',cp+[('floor','u64')]);version=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(8))));mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))));payload=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(56))))
    valid=f.andb(f.eq(version,f.c(1)),f.op('compare.le',(mode,f.c(4)),'bool'))
    valid=f.andb(valid,f.andb(f.op('compare.ge',(payload,p['floor']),'bool'),f.op('compare.le',(payload,p['rlen']),'bool')))
    valid=f.andb(valid,f.eq(f.op('bit.and',(payload,f.c(7))),f.c(0)))
    f.branch(valid,'payload',[p[n]for n,_ in cp]+[mode,payload],'invalid',[p['o'],p['s'],p['at']])
    pp=cp+[('mode','u64'),('payload','u64')];p=f.block('payload',pp);remain=f.op('int.sub.wrap',(p['rlen'],p['payload']))
    f.branch(f.op('compare.ge',(remain,f.c(8)),'bool'),'population',[p[n]for n,_ in pp]+[remain],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('population',pp+[('remaining','u64')]);n=f.call('getr',p['r'],p['payload']);imax=f.op('int.div.checked',(f.op('int.sub.wrap',(p['remaining'],f.c(8))),f.c(16)))
    omax=f.op('int.div.checked',(f.op('int.sub.wrap',(f.op('int.sub.wrap',(p['olen'],p['at'])),f.c(64))),f.c(8)))
    valid=f.andb(f.op('compare.le',(n,imax),'bool'),f.op('compare.le',(n,omax),'bool'))
    stateonly=f.op('compare.ge',(p['mode'],f.c(2)),'bool');nonempty=f.ne(n,f.c(0));invalid_state=f.andb(stateonly,nonempty);valid=f.andb(valid,f.eq(f.select(invalid_state,f.c(1),f.c(0)),f.c(0)))
    f.branch(valid,'run',[p[nm]for nm,_ in ps]+[p['mode'],p['payload'],n],'invalid',[p['o'],p['s'],p['at']])
    rp=ps+[('mode','u64'),('payload','u64'),('count','u64')];p=f.block('run',rp);out=f.op('int.add.wrap',(p['at'],f.c(32)));error=f.call('steplr_state_v1',p['r'],p['o'],p['rec'],out)
    skip=f.orb(f.ne(error,f.c(0)),f.op('compare.ge',(p['mode'],f.c(2)),'bool'))
    f.branch(skip,'state_reply',[p['o'],p['s'],p['at'],out],'values',[p['r'],p['o'],p['s'],p['rec'],p['at'],out,p['payload'],p['count']])
    p=f.block('state_reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('out','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.jump('reply',p['o'],p['s'],p['at'],f.c(32))
    p=f.block('values',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('out','u64'),('payload','u64'),('count','u64')]);amount=f.call('steplr_values_v1',p['r'],p['o'],p['rec'],p['out'],p['payload'],p['count']);f.jump('reply',p['o'],p['s'],p['at'],amount)
    p=f.block('invalid',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);f.call('terror',p['s'],f.c(7));f.jump('reply',p['o'],p['s'],p['at'],f.c(0))
    p=f.block('small',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);f.call('terror',p['s'],f.c(3));f.jump('reply',p['o'],p['s'],p['at'],f.c(0))
    p=f.block('reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('bytes','u64')]);f.ret(f.call('native_softmin_protocol_reply',p['s'],p['o'],p['at'],f.c(OPCODE),f.c(1),p['bytes']));return f.body()

def exact_edit(before, target, edits):
    current=before
    for x,y in edits:
        assert current.count(x)==1,(target,'forward',x)
        current=current.replace(x,y)
    inverse=current
    for x,y in reversed(edits):
        assert inverse.count(y)==1,(target,'inverse',y)
        inverse=inverse.replace(y,x)
    assert inverse==before
    return current,dict(source=target,target=target,before=before,after=current,edits=[dict(before=x,after=y,occurrences=1)for x,y in edits])

"""HIA builders for exact bounded integer StepLR coefficients; no evaluation.

The coefficient is an unsigned 1024-bit value in 32 base-2**32 limbs.
All arithmetic, exponent iteration and conversion rounding below become HIA.
Python only constructs instruction text.
"""

def big_multiply(Fn):
    ps=[('o','mutbuf'),('a','u64'),('b','u64'),('c','u64')]
    f=Fn('steplr_big_multiply_v1',ps);p=f.block('start');f.jump('clear',*[p[n]for n,_ in ps],f.c(0))
    cp=ps+[('i','u64')];p=f.block('clear',cp)
    f.branch(f.op('compare.lt',(p['i'],f.c(64)),'bool'),'clear_one',[p[n]for n,_ in cp],'outer',[p[n]for n,_ in ps]+[f.c(0)])
    p=f.block('clear_one',cp);f.call('putw',p['o'],f.op('int.add.wrap',(p['c'],f.op('int.mul.wrap',(p['i'],f.c(8))))),f.c(0));f.jump('clear',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['i'],f.c(1))))
    p=f.block('outer',cp);f.branch(f.op('compare.lt',(p['i'],f.c(32)),'bool'),'row',[p[n]for n,_ in cp],'scan',[p['o'],p['c'],f.c(32),f.c(0)])
    p=f.block('row',cp);av=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.op('int.mul.wrap',(p['i'],f.c(8))))));f.jump('inner',*[p[n]for n,_ in cp],av,f.c(0),f.c(0))
    ip=cp+[('av','u64'),('j','u64'),('carry','u64')];p=f.block('inner',ip)
    f.branch(f.op('compare.lt',(p['j'],f.c(32)),'bool'),'product',[p[n]for n,_ in ip],'carry',[p[n]for n,_ in cp]+[p['carry']])
    p=f.block('product',ip);bv=f.call('getw',p['o'],f.op('int.add.wrap',(p['b'],f.op('int.mul.wrap',(p['j'],f.c(8))))));at=f.op('int.add.wrap',(p['c'],f.op('int.mul.wrap',(f.op('int.add.wrap',(p['i'],p['j'])),f.c(8)))))
    old=f.call('getw',p['o'],at);product=f.op('int.mul.wrap',(p['av'],bv));total=f.op('int.add.wrap',(f.op('int.add.wrap',(product,old)),p['carry']))
    f.call('putw',p['o'],at,f.op('bit.and',(total,f.c(0xffffffff))));carry=f.op('int.shr.checked',(total,f.c(32)))
    f.jump('inner',*[p[n]for n,_ in cp],p['av'],f.op('int.add.wrap',(p['j'],f.c(1))),carry)
    p=f.block('carry',cp+[('carry','u64')]);at=f.op('int.add.wrap',(p['c'],f.op('int.mul.wrap',(f.op('int.add.wrap',(p['i'],f.c(32))),f.c(8)))))
    f.call('putw',p['o'],at,p['carry']);f.jump('outer',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['i'],f.c(1))))
    sp=[('o','mutbuf'),('c','u64'),('i','u64'),('any','u64')];p=f.block('scan',sp)
    f.branch(f.op('compare.lt',(p['i'],f.c(64)),'bool'),'scan_one',[p[n]for n,_ in sp],'done',[p['any']])
    p=f.block('scan_one',sp);v=f.call('getw',p['o'],f.op('int.add.wrap',(p['c'],f.op('int.mul.wrap',(p['i'],f.c(8))))));f.jump('scan',p['o'],p['c'],f.op('int.add.wrap',(p['i'],f.c(1))),f.op('bit.or',(p['any'],v)))
    p=f.block('done',[('any','u64')]);f.ret(f.select(f.ne(p['any'],f.c(0)),f.c(1),f.c(0)));return f.body()

def big_power(Fn):
    # work+0 error, +8 result kind; A=work+32, B=+288, C=+544.
    ps=[('o','mutbuf'),('work','u64'),('base','u64'),('exponent','u64')]
    f=Fn('steplr_big_power_v1',ps);p=f.block('start');f.jump('clear',*[p[n]for n,_ in ps],f.c(0))
    cp=ps+[('i','u64')];p=f.block('clear',cp);f.branch(f.op('compare.lt',(p['i'],f.c(64)),'bool'),'clear_one',[p[n]for n,_ in cp],'seed',[p[n]for n,_ in ps])
    p=f.block('clear_one',cp);at=f.op('int.add.wrap',(p['work'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['i'],f.c(8)))))));f.call('putw',p['o'],at,f.c(0));f.jump('clear',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['i'],f.c(1))))
    p=f.block('seed');a=f.op('int.add.wrap',(p['work'],f.c(32)));b=f.op('int.add.wrap',(p['work'],f.c(288)));f.call('putw',p['o'],a,f.c(1));f.call('putw',p['o'],b,f.op('bit.and',(p['base'],f.c(0xffffffff))));f.call('putw',p['o'],f.op('int.add.wrap',(b,f.c(8))),f.op('int.shr.checked',(p['base'],f.c(32))));f.jump('loop',p['o'],p['work'],p['exponent'])
    lp=[('o','mutbuf'),('work','u64'),('exponent','u64')];p=f.block('loop',lp);f.branch(f.eq(p['exponent'],f.c(0)),'done',[p['work']],'odd',[p[n]for n,_ in lp])
    p=f.block('odd',lp);f.branch(f.ne(f.op('bit.and',(p['exponent'],f.c(1))),f.c(0)),'multiply',[p[n]for n,_ in lp],'shift',[p[n]for n,_ in lp])
    p=f.block('multiply',lp);a=f.op('int.add.wrap',(p['work'],f.c(32)));b=f.op('int.add.wrap',(p['work'],f.c(288)));c=f.op('int.add.wrap',(p['work'],f.c(544)));overflow=f.call('steplr_big_multiply_v1',p['o'],a,b,c)
    f.branch(f.eq(overflow,f.c(0)),'copy',[p[n]for n,_ in lp]+[a,f.c(0),f.c(0)],'overflow',[p['o'],p['work']])
    xp=lp+[('dest','u64'),('mode','u64'),('i','u64')];p=f.block('copy',xp);f.branch(f.op('compare.lt',(p['i'],f.c(32)),'bool'),'copy_one',[p[n]for n,_ in xp],'copied',[p[n]for n,_ in lp]+[p['mode']])
    p=f.block('copy_one',xp);offset=f.op('int.mul.wrap',(p['i'],f.c(8)));v=f.call('getw',p['o'],f.op('int.add.wrap',(p['work'],f.op('int.add.wrap',(f.c(544),offset)))));f.call('putw',p['o'],f.op('int.add.wrap',(p['dest'],offset)),v);f.jump('copy',*[p[n]for n,_ in lp],p['dest'],p['mode'],f.op('int.add.wrap',(p['i'],f.c(1))))
    p=f.block('copied',lp+[('mode','u64')]);f.branch(f.eq(p['mode'],f.c(0)),'shift',[p[n]for n,_ in lp],'loop',[p[n]for n,_ in lp])
    p=f.block('shift',lp);q=f.op('int.shr.checked',(p['exponent'],f.c(1)));f.branch(f.eq(q,f.c(0)),'done',[p['work']],'square',[p['o'],p['work'],q])
    p=f.block('square',lp);b=f.op('int.add.wrap',(p['work'],f.c(288)));c=f.op('int.add.wrap',(p['work'],f.c(544)));overflow=f.call('steplr_big_multiply_v1',p['o'],b,b,c);f.branch(f.eq(overflow,f.c(0)),'copy',[p[n]for n,_ in lp]+[b,f.c(1),f.c(0)],'overflow',[p['o'],p['work']])
    p=f.block('overflow',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(5));f.ret(f.c(0))
    p=f.block('done',[('work','u64')]);f.ret(f.op('int.add.wrap',(p['work'],f.c(32))));return f.body()

def big_to_float(Fn):
    ps=[('o','mutbuf'),('work','u64'),('a','u64'),('sign','u64')]
    f=Fn('steplr_big_to_f64_v1',ps);p=f.block('start');f.jump('scan',*[p[n]for n,_ in ps],f.c(32))
    sp=ps+[('n','u64')];p=f.block('scan',sp);f.branch(f.eq(p['n'],f.c(0)),'zero',[p['sign']],'read',[p[n]for n,_ in sp])
    p=f.block('read',sp);i=f.op('int.sub.wrap',(p['n'],f.c(1)));v=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.op('int.mul.wrap',(i,f.c(8))))));f.branch(f.ne(v,f.c(0)),'bits',[p[n]for n,_ in ps]+[i,v,f.c(0)],'scan',[p[n]for n,_ in ps]+[i])
    bp=ps+[('index','u64'),('v','u64'),('bits','u64')];p=f.block('bits',bp);f.branch(f.ne(p['v'],f.c(0)),'bit',[p[n]for n,_ in bp],'extract',[p[n]for n,_ in ps]+[f.op('int.add.wrap',(f.op('int.mul.wrap',(p['index'],f.c(32))),p['bits']))])
    p=f.block('bit',bp);f.jump('bits',*[p[n]for n,_ in ps],p['index'],f.op('int.shr.checked',(p['v'],f.c(1))),f.op('int.add.wrap',(p['bits'],f.c(1))))
    ep=ps+[('bits','u64')];p=f.block('extract',ep);f.branch(f.op('compare.le',(p['bits'],f.c(53)),'bool'),'short',[p[n]for n,_ in ep],'long',[p[n]for n,_ in ep])
    p=f.block('short',ep);lo=f.call('getw',p['o'],p['a']);hi=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.c(8))));word=f.op('bit.or',(lo,f.op('int.shl.checked',(hi,f.c(32)))));m=f.op('int.shl.checked',(word,f.op('int.sub.wrap',(f.c(53),p['bits']))));f.jump('assemble',p['o'],p['work'],p['sign'],p['bits'],m)
    p=f.block('long',ep);shift=f.op('int.sub.wrap',(p['bits'],f.c(53)));index=f.op('int.shr.checked',(shift,f.c(5)));offset=f.op('bit.and',(shift,f.c(31)))
    vals=[]
    for add in (0,1,2):
        j=f.op('int.add.wrap',(index,f.c(add)));v=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.op('int.mul.wrap',(j,f.c(8))))));vals.append(f.select(f.op('compare.lt',(j,f.c(32)),'bool'),v,f.c(0)))
    lo=f.op('int.shr.checked',(vals[0],offset));mid=f.op('int.shl.checked',(vals[1],f.op('int.sub.wrap',(f.c(32),offset))))
    # Shift-by-64 is never emitted: the third term is zero for offset=0.
    safe=f.select(f.eq(offset,f.c(0)),f.c(1),offset);hi=f.op('int.shl.checked',(vals[2],f.op('int.sub.wrap',(f.c(64),safe))))
    hi=f.select(f.eq(offset,f.c(0)),f.c(0),hi);m=f.op('bit.and',(f.op('bit.or',(f.op('bit.or',(lo,mid)),hi)),f.c((1<<53)-1)))
    cutoff=f.op('int.sub.wrap',(shift,f.c(1)));round_index=f.op('int.shr.checked',(cutoff,f.c(5)));round_offset=f.op('bit.and',(cutoff,f.c(31)));rv=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.op('int.mul.wrap',(round_index,f.c(8))))));half=f.op('bit.and',(f.op('int.shr.checked',(rv,round_offset)),f.c(1)))
    mask=f.op('int.sub.wrap',(f.op('int.shl.checked',(f.c(1),round_offset)),f.c(1)));sticky=f.op('bit.and',(rv,mask));f.jump('sticky',*[p[n]for n,_ in ep],m,round_index,half,sticky,f.c(0))
    xp=ep+[('mantissa','u64'),('limit','u64'),('half','u64'),('sticky','u64'),('i','u64')];p=f.block('sticky',xp);f.branch(f.op('compare.lt',(p['i'],p['limit']),'bool'),'sticky_one',[p[n]for n,_ in xp],'round',[p['o'],p['work'],p['sign'],p['bits'],p['mantissa'],p['half'],p['sticky']])
    p=f.block('sticky_one',xp);v=f.call('getw',p['o'],f.op('int.add.wrap',(p['a'],f.op('int.mul.wrap',(p['i'],f.c(8))))));f.jump('sticky',*[p[n]for n,_ in ep],p['mantissa'],p['limit'],p['half'],f.op('bit.or',(p['sticky'],v)),f.op('int.add.wrap',(p['i'],f.c(1))))
    rp=[('o','mutbuf'),('work','u64'),('sign','u64'),('bits','u64'),('mantissa','u64'),('half','u64'),('sticky','u64')];p=f.block('round',rp);odd=f.ne(f.op('bit.and',(p['mantissa'],f.c(1))),f.c(0));up=f.andb(f.ne(p['half'],f.c(0)),f.orb(odd,f.ne(p['sticky'],f.c(0))));m=f.op('int.add.wrap',(p['mantissa'],f.select(up,f.c(1),f.c(0))));carry=f.eq(m,f.c(1<<53));f.jump('assemble',p['o'],p['work'],p['sign'],f.op('int.add.wrap',(p['bits'],f.select(carry,f.c(1),f.c(0)))),f.select(carry,f.op('int.shr.checked',(m,f.c(1))),m))
    ap=[('o','mutbuf'),('work','u64'),('sign','u64'),('bits','u64'),('mantissa','u64')];p=f.block('assemble',ap);f.branch(f.op('compare.gt',(p['bits'],f.c(1024)),'bool'),'overflow',[p['o'],p['work']],'normal',[p[n]for n,_ in ap])
    p=f.block('normal',ap);e=f.op('int.shl.checked',(f.op('int.add.wrap',(p['bits'],f.c(1022))),f.c(52)));fraction=f.op('bit.and',(p['mantissa'],f.c((1<<52)-1)));f.ret(f.op('bit.or',(p['sign'],f.op('bit.or',(e,fraction)))))
    p=f.block('overflow',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(5));f.ret(f.c(0))
    p=f.block('zero',[('sign','u64')]);f.ret(p['sign']);return f.body()

def signed_multiply(Fn):
    ps=[('o','mutbuf'),('work','u64'),('a','u64'),('b','u64')]
    f=Fn('steplr_i64_multiply_v1',ps);p=f.block('start');z=f.c(0);sg=f.c(1<<63)
    aa=f.select(f.ne(f.op('bit.and',(p['a'],sg)),z),f.op('int.sub.wrap',(z,p['a'])),p['a']);bb=f.select(f.ne(f.op('bit.and',(p['b'],sg)),z),f.op('int.sub.wrap',(z,p['b'])),p['b']);sign=f.op('bit.and',(f.op('bit.xor',(p['a'],p['b'])),sg))
    f.branch(f.eq(bb,z),'zero',[],'bound',[p['o'],p['work'],aa,bb,sign])
    bp=[('o','mutbuf'),('work','u64'),('a','u64'),('b','u64'),('sign','u64')];p=f.block('bound',bp);bound=f.select(f.ne(p['sign'],f.c(0)),f.c(1<<63),f.c((1<<63)-1));maximum=f.op('int.div.checked',(bound,p['b']));f.branch(f.op('compare.le',(p['a'],maximum),'bool'),'multiply',[p[n]for n,_ in bp],'overflow',[p['o'],p['work']])
    p=f.block('multiply',bp);v=f.op('int.mul.wrap',(p['a'],p['b']));f.ret(f.select(f.ne(p['sign'],f.c(0)),f.op('int.sub.wrap',(f.c(0),v)),v))
    p=f.block('overflow',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(6));f.ret(f.c(0))
    f.block('zero',[]);f.ret(f.c(0));return f.body()

def typed_multiply(Fn):
    ps=[('o','mutbuf'),('work','u64'),('a','u64'),('ak','u64'),('b','u64'),('bk','u64')]
    f=Fn('steplr_typed_multiply_v1',ps);p=f.block('start');integer=f.andb(f.ne(p['ak'],f.c(0)),f.ne(p['bk'],f.c(0)));f.branch(integer,'integer',[p[n]for n,_ in ps],'float',[p[n]for n,_ in ps])
    p=f.block('integer');f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),f.c(1));f.ret(f.call('steplr_i64_multiply_v1',p['o'],p['work'],p['a'],p['b']))
    p=f.block('float');a=f.select(f.eq(p['ak'],f.c(0)),p['a'],f.call('integer_i64_to_f64',p['a']));b=f.select(f.eq(p['bk'],f.c(0)),p['b'],f.call('integer_i64_to_f64',p['b']));f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),f.c(0));f.ret(f.call('steplr_mul64_v1',a,b));return f.body()

def big_times_signed(Fn):
    ps=[('o','mutbuf'),('work','u64'),('a','u64'),('sign','u64'),('base','u64')]
    f=Fn('steplr_big_times_i64_v1',ps);p=f.block('start');f.jump('clear',*[p[n]for n,_ in ps],f.c(0))
    cp=ps+[('i','u64')];p=f.block('clear',cp);f.branch(f.op('compare.lt',(p['i'],f.c(32)),'bool'),'clear_one',[p[n]for n,_ in cp],'multiply',[p[n]for n,_ in ps])
    p=f.block('clear_one',cp);at=f.op('int.add.wrap',(p['work'],f.op('int.add.wrap',(f.c(288),f.op('int.mul.wrap',(p['i'],f.c(8)))))));f.call('putw',p['o'],at,f.c(0));f.jump('clear',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['i'],f.c(1))))
    p=f.block('multiply');negative=f.ne(f.op('bit.and',(p['base'],f.c(1<<63))),f.c(0));v=f.select(negative,f.op('int.sub.wrap',(f.c(0),p['base'])),p['base']);b=f.op('int.add.wrap',(p['work'],f.c(288)));c=f.op('int.add.wrap',(p['work'],f.c(544)));f.call('putw',p['o'],b,f.op('bit.and',(v,f.c(0xffffffff))));f.call('putw',p['o'],f.op('int.add.wrap',(b,f.c(8))),f.op('int.shr.checked',(v,f.c(32))));over=f.call('steplr_big_multiply_v1',p['o'],p['a'],b,c);sign=f.op('bit.xor',(p['sign'],f.op('bit.and',(p['base'],f.c(1<<63)))))
    f.branch(f.eq(over,f.c(0)),'scan',[p['o'],p['work'],c,sign,f.c(2),f.c(0)],'overflow',[p['o'],p['work']])
    sp=[('o','mutbuf'),('work','u64'),('c','u64'),('sign','u64'),('i','u64'),('any','u64')];p=f.block('scan',sp);f.branch(f.op('compare.lt',(p['i'],f.c(32)),'bool'),'scan_one',[p[n]for n,_ in sp],'bound',[p['o'],p['work'],p['c'],p['sign'],p['any']])
    p=f.block('scan_one',sp);v=f.call('getw',p['o'],f.op('int.add.wrap',(p['c'],f.op('int.mul.wrap',(p['i'],f.c(8))))));f.jump('scan',p['o'],p['work'],p['c'],p['sign'],f.op('int.add.wrap',(p['i'],f.c(1))),f.op('bit.or',(p['any'],v)))
    bp=[('o','mutbuf'),('work','u64'),('c','u64'),('sign','u64'),('any','u64')];p=f.block('bound',bp);lo=f.call('getw',p['o'],p['c']);hi=f.call('getw',p['o'],f.op('int.add.wrap',(p['c'],f.c(8))));v=f.op('bit.or',(lo,f.op('int.shl.checked',(hi,f.c(32)))));limit=f.select(f.ne(p['sign'],f.c(0)),f.c(1<<63),f.c((1<<63)-1));ok=f.andb(f.eq(p['any'],f.c(0)),f.op('compare.le',(v,limit),'bool'));f.branch(ok,'result',[v,p['sign']],'overflow',[p['o'],p['work']])
    p=f.block('result',[('v','u64'),('sign','u64')]);f.ret(f.select(f.ne(p['sign'],f.c(0)),f.op('int.sub.wrap',(f.c(0),p['v'])),p['v']))
    p=f.block('overflow',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(6));f.ret(f.c(0));return f.body()

def typed_value(Fn):
    ps=[('o','mutbuf'),('work','u64'),('mode','u64'),('epoch','u64'),('period','u64'),('gamma','u64'),('gk','u64'),('current','u64'),('ck','u64'),('base','u64'),('bk','u64')]
    f=Fn('steplr_value_v1',ps);p=f.block('start');f.call('putw',p['o'],p['work'],f.c(0));f.branch(f.eq(p['mode'],f.c(0)),'chain',[p[n]for n,_ in ps],'closed',[p[n]for n,_ in ps])
    p=f.block('chain');f.branch(f.eq(p['epoch'],f.c(0)),'current',[p['o'],p['work'],p['current'],p['ck']],'period',[p[n]for n,_ in ps])
    p=f.block('current',[('o','mutbuf'),('work','u64'),('current','u64'),('ck','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),p['ck']);f.ret(p['current'])
    p=f.block('period');f.branch(f.eq(p['period'],f.c(0)),'division_error',[p['o'],p['work']],'divisibility',[p[n]for n,_ in ps])
    p=f.block('divisibility');z=f.c(0);sg=f.c(1<<63);a=f.select(f.ne(f.op('bit.and',(p['epoch'],sg)),z),f.op('int.sub.wrap',(z,p['epoch'])),p['epoch']);b=f.select(f.ne(f.op('bit.and',(p['period'],sg)),z),f.op('int.sub.wrap',(z,p['period'])),p['period']);q=f.op('int.div.checked',(a,b));rem=f.op('int.sub.wrap',(a,f.op('int.mul.wrap',(q,b))));f.branch(f.eq(rem,z),'multiply',[p['o'],p['work'],p['current'],p['ck'],p['gamma'],p['gk']],'current',[p['o'],p['work'],p['current'],p['ck']])
    mp=[('o','mutbuf'),('work','u64'),('a','u64'),('ak','u64'),('b','u64'),('bk','u64')];p=f.block('multiply',mp);f.ret(f.call('steplr_typed_multiply_v1',*[p[n]for n,_ in mp]))
    p=f.block('closed');f.branch(f.eq(p['period'],f.c(0)),'division_error',[p['o'],p['work']],'quotient',[p[n]for n,_ in ps])
    p=f.block('quotient');m=f.call('steplr_floor_magnitude_v1',p['epoch'],p['period']);negative=f.op('int.shr.checked',(f.op('bit.xor',(p['epoch'],p['period'])),f.c(63)));integer=f.andb(f.ne(p['gk'],f.c(0)),f.orb(f.eq(negative,f.c(0)),f.eq(m,f.c(0))));f.branch(integer,'integer_power',[p['o'],p['work'],p['gamma'],m,p['base'],p['bk']],'float_power',[p['o'],p['work'],p['gamma'],p['gk'],m,negative,p['base'],p['bk']])
    fp=[('o','mutbuf'),('work','u64'),('gamma','u64'),('gk','u64'),('m','u64'),('negative','u64'),('base','u64'),('bk','u64')];p=f.block('float_power',fp);g=f.select(f.eq(p['gk'],f.c(0)),p['gamma'],f.call('integer_i64_to_f64',p['gamma']));v=f.call('steplr_power_integer_v1',p['o'],p['work'],g,p['m'],p['negative']);err=f.call('getw',p['o'],p['work']);f.branch(f.eq(err,f.c(0)),'multiply',[p['o'],p['work'],p['base'],p['bk'],v,f.c(0)],'error',[])
    ip=[('o','mutbuf'),('work','u64'),('gamma','u64'),('m','u64'),('base','u64'),('bk','u64')];p=f.block('integer_power',ip);zero=f.andb(f.ne(p['bk'],f.c(0)),f.eq(p['base'],f.c(0)));f.branch(zero,'integer_zero',[p['o'],p['work']],'big',[p[n]for n,_ in ip])
    p=f.block('integer_zero',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),f.c(1));f.ret(f.c(0))
    p=f.block('big',ip);sg=f.op('bit.and',(p['gamma'],f.c(1<<63)));mag=f.select(f.ne(sg,f.c(0)),f.op('int.sub.wrap',(f.c(0),p['gamma'])),p['gamma']);sign=f.select(f.ne(f.op('bit.and',(p['m'],f.c(1))),f.c(0)),sg,f.c(0));a=f.call('steplr_big_power_v1',p['o'],p['work'],mag,p['m']);err=f.call('getw',p['o'],p['work']);f.branch(f.eq(err,f.c(0)),'big_type',[p['o'],p['work'],a,sign,p['base'],p['bk']],'error',[])
    bp=[('o','mutbuf'),('work','u64'),('a','u64'),('sign','u64'),('base','u64'),('bk','u64')];p=f.block('big_type',bp);f.branch(f.eq(p['bk'],f.c(0)),'big_float',[p[n]for n,_ in bp],'big_integer',[p[n]for n,_ in bp])
    p=f.block('big_float',bp);v=f.call('steplr_big_to_f64_v1',p['o'],p['work'],p['a'],p['sign']);err=f.call('getw',p['o'],p['work']);f.branch(f.eq(err,f.c(0)),'multiply',[p['o'],p['work'],p['base'],f.c(0),v,f.c(0)],'error',[])
    p=f.block('big_integer',bp);f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),f.c(1));f.ret(f.call('steplr_big_times_i64_v1',p['o'],p['work'],p['a'],p['sign'],p['base']))
    p=f.block('division_error',[('o','mutbuf'),('work','u64')]);f.call('putw',p['o'],p['work'],f.c(1));f.ret(f.c(0))
    f.block('error',[]);f.ret(f.c(0));return f.body()

"""HIA-only typed StepLR group evaluation and whole-request preflight."""

def typed_values_loop(Fn):
    ps=[('r','readbuf'),('o','mutbuf'),('rec','u64'),('out','u64'),('payload','u64'),('count','u64')]
    f=Fn('steplr_values_v1',ps);p=f.block('start');mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))));epoch=f.call('getw',p['o'],p['out']);period=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))))
    bad=f.andb(f.eq(mode,f.c(0)),f.andb(f.ne(epoch,f.c(0)),f.eq(period,f.c(0))));f.branch(bad,'division_error',[p['o'],p['out']],'loop',[p[n]for n,_ in ps]+[f.c(0)])
    lp=ps+[('index','u64')];p=f.block('loop',lp);f.branch(f.op('compare.lt',(p['index'],p['count']),'bool'),'item',[p[n]for n,_ in lp],'done',[p['o'],p['out'],p['count']])
    p=f.block('item',lp);mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))));epoch=f.call('getw',p['o'],p['out']);period=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(40))));gamma=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))));gk=f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(8))))
    at=f.op('int.add.wrap',(p['payload'],f.op('int.add.wrap',(f.c(16),f.op('int.mul.wrap',(p['index'],f.c(32)))))));ck=f.call('getr',p['r'],at);cur=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(8))));bk=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(16))));base=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(24))))
    work=f.op('int.add.wrap',(p['out'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['count'],f.c(16)))))));word=f.call('steplr_value_v1',p['o'],work,mode,epoch,period,gamma,gk,cur,ck,base,bk);err=f.call('getw',p['o'],work)
    f.branch(f.eq(err,f.c(0)),'save',[p[n]for n,_ in lp]+[word,work],'failed',[p['o'],p['out'],err])
    p=f.block('save',lp+[('word','u64'),('work','u64')]);at=f.op('int.add.wrap',(p['out'],f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['index'],f.c(16)))))));kind=f.call('getw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))));f.call('putw',p['o'],at,kind);f.call('putw',p['o'],f.op('int.add.wrap',(at,f.c(8))),p['word']);f.jump('loop',*[p[n]for n,_ in ps],f.op('int.add.wrap',(p['index'],f.c(1))))
    p=f.block('division_error',[('o','mutbuf'),('out','u64')]);f.jump('failed',p['o'],p['out'],f.c(1))
    p=f.block('failed',[('o','mutbuf'),('out','u64'),('error','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(16))),p['error']);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.ret(f.c(32))
    p=f.block('done',[('o','mutbuf'),('out','u64'),('count','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),p['count']);f.ret(f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['count'],f.c(16))))));return f.body()

def typed_command(Fn):
    ps=[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64')];f=Fn('steplr_command_v1',ps);p=f.block('start');rl=f.op('int.cast',(f.op('buffer.len',(p['r'],),'usize'),),attrs={'mode':'wrap'});ol=f.op('int.cast',(f.op('buffer.len',(p['o'],),'usize'),),attrs={'mode':'wrap'})
    ok=f.andb(f.op('compare.ge',(rl,f.c(32)),'bool'),f.op('compare.le',(p['at'],ol),'bool'));f.branch(ok,'capacity',[p[n]for n,_ in ps]+[rl,ol],'unwritable',[])
    cp=ps+[('rlen','u64'),('olen','u64')];p=f.block('capacity',cp);remain=f.op('int.sub.wrap',(p['olen'],p['at']));f.branch(f.op('compare.ge',(remain,f.c(1120)),'bool'),'records',[p[n]for n,_ in cp],'reply_capacity',[p['o'],p['s'],p['at'],remain])
    p=f.block('reply_capacity',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('remaining','u64')]);f.branch(f.op('compare.ge',(p['remaining'],f.c(32)),'bool'),'small',[p['o'],p['s'],p['at']],'unwritable',[])
    f.block('unwritable',[]);f.ret(f.c(0))
    p=f.block('records',cp);count=f.call('getr',p['r'],f.c(8));maximum=f.op('int.div.checked',(f.op('int.sub.wrap',(p['rlen'],f.c(32))),f.c(64)));f.branch(f.op('compare.le',(count,maximum),'bool'),'record',[p[n]for n,_ in cp]+[count],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('record',cp+[('commands','u64')]);floor=f.op('int.add.wrap',(f.c(32),f.op('int.mul.wrap',(p['commands'],f.c(64)))));low=f.op('compare.ge',(p['rec'],f.c(32)),'bool');high=f.op('compare.ge',(floor,p['rec']),'bool');delta=f.op('int.sub.wrap',(floor,p['rec']));aligned=f.eq(f.op('bit.and',(f.op('int.sub.wrap',(p['rec'],f.c(32))),f.c(63))),f.c(0));ok=f.andb(f.andb(low,high),f.andb(aligned,f.op('compare.ge',(delta,f.c(64)),'bool')));f.branch(ok,'fields',[p[n]for n,_ in cp]+[floor],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('fields',cp+[('floor','u64')]);version=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(8))));mode=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(16))));payload=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(56))));valid=f.andb(f.eq(version,f.c(2)),f.op('compare.le',(mode,f.c(4)),'bool'));valid=f.andb(valid,f.andb(f.op('compare.ge',(payload,p['floor']),'bool'),f.op('compare.le',(payload,p['rlen']),'bool')));valid=f.andb(valid,f.eq(f.op('bit.and',(payload,f.c(7))),f.c(0)));f.branch(valid,'payload',[p[n]for n,_ in cp]+[mode,payload],'invalid',[p['o'],p['s'],p['at']])
    pp=cp+[('mode','u64'),('payload','u64')];p=f.block('payload',pp);remain=f.op('int.sub.wrap',(p['rlen'],p['payload']));f.branch(f.op('compare.ge',(remain,f.c(16)),'bool'),'population',[p[n]for n,_ in pp]+[remain],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('population',pp+[('remaining','u64')]);n=f.call('getr',p['r'],p['payload']);imax=f.op('int.div.checked',(f.op('int.sub.wrap',(p['remaining'],f.c(16))),f.c(32)));omax=f.op('int.div.checked',(f.op('int.sub.wrap',(f.op('int.sub.wrap',(p['olen'],p['at'])),f.c(1120))),f.c(16)));valid=f.andb(f.op('compare.le',(n,imax),'bool'),f.op('compare.le',(n,omax),'bool'));stateonly=f.op('compare.ge',(p['mode'],f.c(2)),'bool');invalid_state=f.andb(stateonly,f.ne(n,f.c(0)));valid=f.andb(valid,f.eq(f.select(invalid_state,f.c(1),f.c(0)),f.c(0)));f.branch(valid,'gamma',[p[nm]for nm,_ in ps]+[p['mode'],p['payload'],n],'invalid',[p['o'],p['s'],p['at']])
    rp=ps+[('mode','u64'),('payload','u64'),('count','u64')];p=f.block('gamma',rp);kind=f.call('getr',p['r'],f.op('int.add.wrap',(p['payload'],f.c(8))));word=f.call('getr',p['r'],f.op('int.add.wrap',(p['rec'],f.c(48))));ok=f.andb(f.op('compare.le',(kind,f.c(2)),'bool'),f.orb(f.ne(kind,f.c(2)),f.op('compare.le',(word,f.c(1)),'bool')));f.branch(ok,'types',[p[n]for n,_ in rp]+[f.c(0)],'invalid',[p['o'],p['s'],p['at']])
    tp=rp+[('i','u64')];p=f.block('types',tp);f.branch(f.op('compare.lt',(p['i'],p['count']),'bool'),'type_one',[p[n]for n,_ in tp],'run',[p[n]for n,_ in rp])
    p=f.block('type_one',tp);at=f.op('int.add.wrap',(p['payload'],f.op('int.add.wrap',(f.c(16),f.op('int.mul.wrap',(p['i'],f.c(32)))))));valid=None
    for offset in (0,16):
        kind=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(offset))));word=f.call('getr',p['r'],f.op('int.add.wrap',(at,f.c(offset+8))));ok=f.andb(f.op('compare.le',(kind,f.c(2)),'bool'),f.orb(f.ne(kind,f.c(2)),f.op('compare.le',(word,f.c(1)),'bool')));valid=ok if valid is None else f.andb(valid,ok)
    f.branch(valid,'types',[p[n]for n,_ in rp]+[f.op('int.add.wrap',(p['i'],f.c(1)))],'invalid',[p['o'],p['s'],p['at']])
    p=f.block('run',rp);out=f.op('int.add.wrap',(p['at'],f.c(32)));error=f.call('steplr_state_v1',p['r'],p['o'],p['rec'],out);skip=f.orb(f.ne(error,f.c(0)),f.op('compare.ge',(p['mode'],f.c(2)),'bool'));f.branch(skip,'state_reply',[p['o'],p['s'],p['at'],out],'values',[p['r'],p['o'],p['s'],p['rec'],p['at'],out,p['payload'],p['count']])
    p=f.block('state_reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('out','u64')]);f.call('putw',p['o'],f.op('int.add.wrap',(p['out'],f.c(24))),f.c(0));f.jump('reply',p['o'],p['s'],p['at'],f.c(32))
    p=f.block('values',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('out','u64'),('payload','u64'),('count','u64')]);amount=f.call('steplr_values_v1',p['r'],p['o'],p['rec'],p['out'],p['payload'],p['count']);f.jump('reply',p['o'],p['s'],p['at'],amount)
    p=f.block('invalid',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);f.call('terror',p['s'],f.c(7));f.jump('reply',p['o'],p['s'],p['at'],f.c(0))
    p=f.block('small',[('o','mutbuf'),('s','mutbuf'),('at','u64')]);f.call('terror',p['s'],f.c(3));f.jump('reply',p['o'],p['s'],p['at'],f.c(0))
    p=f.block('reply',[('o','mutbuf'),('s','mutbuf'),('at','u64'),('bytes','u64')]);f.ret(f.call('native_softmin_protocol_reply',p['s'],p['o'],p['at'],f.c(61131),f.c(2),p['bytes']));return f.body()


"""Scoped binary64 multiplication for observed CPython scalar semantics.
Only StepLR calls this provider; the shared mul64 remains unchanged.
"""
def float_special_multiply(Fn):
    ps=[('a','u64'),('b','u64')];f=Fn('steplr_mul64_v1',ps);p=f.block('start')
    aa=f.op('bit.and',(p['a'],f.c((1<<63)-1)));bb=f.op('bit.and',(p['b'],f.c((1<<63)-1)))
    f.branch(f.op('compare.gt',(aa,f.c(0x7ff0000000000000)),'bool'),'nan',[p['a']],'right',[p['a'],p['b'],aa,bb])
    qs=ps+[('aa','u64'),('bb','u64')];p=f.block('right',qs);f.branch(f.op('compare.gt',(p['bb'],f.c(0x7ff0000000000000)),'bool'),'nan',[p['b']],'invalid',[p[n]for n,_ in qs])
    p=f.block('nan',[('word','u64')]);f.ret(f.op('bit.or',(p['word'],f.c(1<<51))))
    p=f.block('invalid',qs);x=f.andb(f.eq(p['aa'],f.c(0)),f.eq(p['bb'],f.c(0x7ff0000000000000)));y=f.andb(f.eq(p['bb'],f.c(0)),f.eq(p['aa'],f.c(0x7ff0000000000000)));f.branch(f.orb(x,y),'invalid_result',[],'ordinary',[p['a'],p['b']])
    f.block('invalid_result',[]);f.ret(f.c(0xfff8000000000000))
    p=f.block('ordinary');f.ret(f.call('mul64',p['a'],p['b']));return f.body()

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--runtime',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    t,c=time.monotonic(),time.process_time();raw=Path(a.runtime).read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==PARENT_RUNTIME
    defs={m.group(1):m.group(0)for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw.decode(),re.M|re.S)};assert len(defs)==4634
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    original=defs['powcompat_log'];log_edits=[
        ('fn powcompat_log(p0:mutbuf,p1:u64)','fn steplr_log_at_v1(p0:mutbuf,work_at:u64,p1:u64)'),
        ('block start(p0:mutbuf,p1:u64)','block start(p0:mutbuf,work_at:u64,p1:u64)'),
        ('  p62:u64 = call(p0,p61,p60) {"function":"pow192_put"}','  work_tail_at:u64 = int.add.wrap(work_at,p61)\n  p62:u64 = call(p0,work_tail_at,p60) {"function":"pow192_put"}')]
    log_body,log_relation=exact_edit(original,'powcompat_log',log_edits);log_relation['target']='steplr_log_at_v1'
    add={'steplr_log_at_v1':log_body}
    for body in [floor_magnitude(),power(),typed_value(Fn),state(),typed_values_loop(Fn),typed_command(Fn),big_multiply(Fn),big_power(Fn),big_to_float(Fn),signed_multiply(Fn),typed_multiply(Fn),big_times_signed(Fn),float_special_multiply(Fn)]:add[body.split('(',1)[0].split()[1]]=body
    cmd=defs['command'];needle='  scalar_selected:bool = compare.eq(scalar_opcode,scalar_code)'
    replacement='  scalar_sgd_selected:bool = compare.eq(scalar_opcode,scalar_code)\n  scalar_scheduler_code:u64 = const() {"value":61131}\n  scalar_scheduler_selected:bool = compare.eq(scalar_opcode,scalar_scheduler_code)\n  scalar_selected:bool = bool.or(scalar_sgd_selected,scalar_scheduler_selected)'
    newcmd,cr=exact_edit(cmd,'command',[(needle,replacement)])
    oldsgd=defs['sgd_scalar64_command_v1'];oldheader=oldsgd.split('\n',1)[0]
    newheader=oldheader.replace('entry(lp_route)','entry(scheduler_route)')
    for old_name,new_name in [('lp_route_a0','sch_r'),('lp_route_a1','sch_o'),('lp_route_a2','sch_s'),('lp_route_a3','sch_rec'),('lp_route_a4','sch_at')]:
        assert newheader.count(old_name)==1;newheader=newheader.replace(old_name,new_name)
    newblocks='''block scheduler_route(sch_r:readbuf,sch_o:mutbuf,sch_s:mutbuf,sch_rec:u64,sch_at:u64)
  sch_opcode:u64 = call(sch_r,sch_rec) {"function":"getr"}
  sch_expected:u64 = const() {"value":61131}
  sch_selected:bool = compare.eq(sch_opcode,sch_expected)
  branch sch_selected scheduler_selected(sch_r,sch_o,sch_s,sch_rec,sch_at) lp_route(sch_r,sch_o,sch_s,sch_rec,sch_at)
block scheduler_selected(sch2_r:readbuf,sch2_o:mutbuf,sch2_s:mutbuf,sch2_rec:u64,sch2_at:u64)
  sch_reply:u64 = call(sch2_r,sch2_o,sch2_s,sch2_rec,sch2_at) {"function":"steplr_command_v1"}
  ret(sch_reply)
'''
    newsgd,sr=exact_edit(oldsgd,'sgd_scalar64_command_v1',[(oldheader+'\n',newheader+'\n'+newblocks)])
    patch=dict(schema='heptatorch.steplr.native-source-patch.v1',parent_runtime=pin(raw),changed={'command':newcmd,'sgd_scalar64_command_v1':newsgd},additions=add,relations=[cr,sr],clone_relations=[log_relation],placements={n:('f64_normalization_math_r46_v1.hepta'if n in ['steplr_big_multiply_v1', 'steplr_big_power_v1', 'steplr_big_to_f64_v1', 'steplr_big_times_i64_v1', 'steplr_mul64_v1'] else 'scan3920v1_26.hepta')for n in add},protocol=dict(opcode=OPCODE,version=2,modes={'0':'chain-get-lr','1':'closed-form-get-lr','2':'increment-step-count','3':'increment-epoch','4':'echo-explicit-epoch'},request_fields=['opcode','version','mode','signed_epoch_word','step_count','signed_step_size_word','gamma_f64_bits','payload_offset'],payload='u64 count, gamma-kind; then count records current-kind/current-word/base-kind/base-word; kinds float=0,signed64-int=1,bool=2',reply='value=2; payload signed_epoch_word,step_count,semantic_error,count; then kind/word result pairs; 1056-byte disjoint reply scratch excluded from reply extent',semantic_errors={'0':'success','1':'integer modulo/division by zero','2':'zero to negative power','3':'finite float power overflow','4':'bounded counter overflow','5':'integer coefficient too large to convert to binary64','6':'integer result exceeds explicit signed64 scope'}),scope=dict(HIA_does_epoch_step_and_all_learning_rate_arithmetic=True,Python_does_no_gamma_power_or_lr_multiply=True,shared_powers_and_global_dtype_unchanged=True,Owner_descriptor_and_refcounts_unchanged=True,all_groups_computed_before_frontend_commit=True,signed64_epoch_and_period=True,signed64_integer_inputs_and_outputs=True,integer_gamma_nonnegative_power_uses_exact_1024bit_limb_arithmetic=True,integer_coefficient_to_binary64_is_RN_ties_even=True,arbitrary_size_integer_LRs_not_added=True,unsigned64_step_count=True,Tensor_learning_rates_not_added=True,fractional_epochs_not_added=True,native_or_VM_executed=False))
    for n,body in add.items():(out/(n+'.hepta')).write_text(body)
    for n,body in patch['changed'].items():(out/(n+'.before.hepta')).write_text(defs[n]);(out/(n+'.after.hepta')).write_text(body)
    data=(json.dumps(patch,indent=2,sort_keys=True)+'\n').encode();(out/'PATCH.json').write_bytes(data)
    report=dict(status='PASS_GENERATED_EXACT_HIA_RELATIONS_ONLY',patch=pin(data),new_functions=len(add),changed_functions=len(patch['changed']),actual_CPU_seconds=time.process_time()-c,actual_wall_seconds=time.monotonic()-t,native_or_VM_executed=False)
    (out/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
