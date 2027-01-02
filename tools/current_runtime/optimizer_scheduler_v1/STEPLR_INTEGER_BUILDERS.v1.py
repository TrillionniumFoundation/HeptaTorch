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
    p=f.block('float');a=f.select(f.eq(p['ak'],f.c(0)),p['a'],f.call('integer_i64_to_f64',p['a']));b=f.select(f.eq(p['bk'],f.c(0)),p['b'],f.call('integer_i64_to_f64',p['b']));f.call('putw',p['o'],f.op('int.add.wrap',(p['work'],f.c(8))),f.c(0));f.ret(f.call('mul64',a,b));return f.body()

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
