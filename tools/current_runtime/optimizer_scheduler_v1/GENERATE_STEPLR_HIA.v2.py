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
    for body in [floor_magnitude(),power(),value(),state(),values_loop(),command()]:add[body.split('(',1)[0].split()[1]]=body
    cmd=defs['command'];needle='  scalar_selected:bool = compare.eq(scalar_opcode,scalar_code)'
    replacement='  scalar_sgd_selected:bool = compare.eq(scalar_opcode,scalar_code)\n  scalar_scheduler_code:u64 = const() {"value":61131}\n  scalar_scheduler_selected:bool = compare.eq(scalar_opcode,scalar_scheduler_code)\n  scalar_selected:bool = bool.or(scalar_sgd_selected,scalar_scheduler_selected)'
    newcmd,cr=exact_edit(cmd,'command',[(needle,replacement)])
    oldsgd=defs['sgd_scalar64_command_v1'];oldheader=oldsgd.split('\n',1)[0]
    newheader=oldheader.replace('entry(lp_route)','entry(scheduler_route)')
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
    patch=dict(schema='heptatorch.steplr.native-source-patch.v1',parent_runtime=pin(raw),changed={'command':newcmd,'sgd_scalar64_command_v1':newsgd},additions=add,relations=[cr,sr],clone_relations=[log_relation],placements={n:'scan3920v1_26.hepta'for n in add},protocol=dict(opcode=OPCODE,version=1,modes={'0':'chain-get-lr','1':'closed-form-get-lr','2':'increment-step-count','3':'increment-epoch','4':'echo-explicit-epoch'},request_fields=['opcode','version','mode','signed_epoch_word','step_count','signed_step_size_word','gamma_f64_bits','payload_offset'],payload='u64 count, followed by count pairs of current-lr and base-lr binary64 words',reply='value=1; payload signed_epoch_word, step_count, semantic_error, count, binary64 lr words',semantic_errors={'0':'success','1':'integer modulo/division by zero','2':'zero to negative power','3':'finite float power overflow','4':'bounded counter overflow'}),scope=dict(HIA_does_epoch_step_and_all_learning_rate_arithmetic=True,Python_does_no_gamma_power_or_lr_multiply=True,shared_powers_and_global_dtype_unchanged=True,Owner_descriptor_and_refcounts_unchanged=True,all_groups_computed_before_frontend_commit=True,signed64_epoch_and_period=True,unsigned64_step_count=True,Tensor_learning_rates_not_added=True,fractional_epochs_not_added=True,native_or_VM_executed=False))
    for n,body in add.items():(out/(n+'.hepta')).write_text(body)
    for n,body in patch['changed'].items():(out/(n+'.before.hepta')).write_text(defs[n]);(out/(n+'.after.hepta')).write_text(body)
    data=(json.dumps(patch,indent=2,sort_keys=True)+'\n').encode();(out/'PATCH.json').write_bytes(data)
    report=dict(status='PASS_GENERATED_EXACT_HIA_RELATIONS_ONLY',patch=pin(data),new_functions=len(add),changed_functions=len(patch['changed']),actual_CPU_seconds=time.process_time()-c,actual_wall_seconds=time.monotonic()-t,native_or_VM_executed=False)
    (out/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
