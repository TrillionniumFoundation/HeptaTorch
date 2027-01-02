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
