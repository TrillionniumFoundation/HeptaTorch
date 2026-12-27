"""Small rejection controls for the independent four-rule verifier."""
def run(V):
 rejected=[]
 def reject(label,rule,before,after):
  parent=V.decode(before)
  try:V.CHECKS[rule](parent,V.decode(after))
  except (ValueError,AssertionError):rejected.append(label)
  else:raise ValueError('verifier accepted negative control '+label)
 # Read operations are observable even when the syntax/inputs are identical.
 b='fn negative_effect(s:mutbuf) -> (u64) effects(memory) entry(e)\nblock e(s:mutbuf)\n  a:u64 = call(s) {"function":"getw"}\n  b:u64 = call(s) {"function":"getw"}\n  ret(b)\nend\n'
 a=b.replace('  b:u64 = call(s) {"function":"getw"}\n','').replace('ret(b)','ret(a)')
 reject('duplicate read/call cannot be removed','integer_pure_cse',b,a)
 # Type checking applies to both result and operands, including select.
 b='fn negative_float(p:f64,c:bool) -> (f64) effects() entry(e)\nblock e(p:f64,c:bool)\n  a:f64 = select(c,p,p)\n  b:f64 = select(c,p,p)\n  ret(b)\nend\n'
 a=b.replace('  b:f64 = select(c,p,p)\n','').replace('ret(b)','ret(a)')
 reject('floating select excluded','integer_pure_cse',b,a)
 b=b.replace('f64','mutbuf').replace('negative_float','negative_reference')
 a=b.replace('  b:mutbuf = select(c,p,p)\n','').replace('ret(b)','ret(a)')
 reject('reference select excluded','integer_pure_cse',b,a)
 b='fn negative_literal() -> (u64) effects() entry(e)\nblock e()\n  a:u64 = const() {"value":18446744073709551615}\n  ret(a)\nend\n'
 reject('large integer literal exact text','integer_pure_cse',b,b.replace('18446744073709551615','18446744073709551614'))
 reject('used scalar constant retained','unused_scalar_constants',b,b.replace('  a:u64 = const() {"value":18446744073709551615}\n',''))
 b='fn negative_returns(c:bool) -> (u64) effects() entry(e)\nblock e(c:bool)\n  branch c one() two()\nblock one()\n  a:u64 = const() {"value":1}\n  ret(a)\nblock two()\n  b:u64 = const() {"value":2}\n  ret(b)\nend\n'
 a=b.replace('two()','one()',1).replace('block two()\n  b:u64 = const() {"value":2}\n  ret(b)\n','')
 reject('different integer return blocks cannot merge','integer_constant_return_sharing',b,a)
 b='fn negative_projection(a:u64,b:u64) -> (u64) effects() entry(e)\nblock e(a:u64,b:u64)\n  jump next(a,b)\nblock next(unused:u64,used:u64)\n  ret(used)\nend\n'
 a=b.replace('jump next(a,b)','jump next(a)').replace('block next(unused:u64,used:u64)','block next(used:u64)')
 reject('incoming argument positions preserved','unused_nonentry_scalar_parameters',b,a)
 b='fn negative_buffer(s:mutbuf) -> (u64) effects() entry(e)\nblock e(s:mutbuf)\n  jump next(s)\nblock next(unused:mutbuf)\n  a:u64 = const() {"value":0}\n  ret(a)\nend\n'
 a=b.replace('jump next(s)','jump next()').replace('block next(unused:mutbuf)','block next()')
 reject('unused buffer parameter retained','unused_nonentry_scalar_parameters',b,a)
 return {'status':'PASS_REJECTED_INVALID_SOURCE_TRANSFORMS','controls':rejected,'count':len(rejected),
         'native_executed':False,'qualification_population_changed':False}
