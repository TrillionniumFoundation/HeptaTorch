#!/usr/bin/env python3
"""Render only the normal finite-math fixture transport, not an optimizer API."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
parts = ['hia-asm.v1 hepta.hia.program.v8 rmsprop_finite_fixture_driver_v1\n']


def function(name, args, body, result='u64'):
    parts.append(f'fn {name}({args}) -> ({result}) effects(read,write,trap) entry(start)\n')
    parts.append(f'block start({args})\n' + body.strip('\n') + '\nend\n')


function('rmsprop_fixture_copy', 's:readbuf,o:mutbuf,size:u64', '''
  zero:u64 = const() {"value":0}
  jump loop(s,o,size,zero)
block loop(ls:readbuf,lo:mutbuf,ln:u64,li:u64)
  more:bool = compare.lt(li,ln)
  branch more copy(ls,lo,ln,li) done(ln)
block copy(cs:readbuf,co:mutbuf,cn:u64,ci:u64)
  input_base:u64 = const() {"value":160}
  output_base:u64 = const() {"value":64}
  from:u64 = int.add.checked(input_base,ci)
  to:u64 = int.add.checked(output_base,ci)
  from_index:usize = int.cast(from) {"mode":"wrap"}
  to_index:usize = int.cast(to) {"mode":"wrap"}
  byte:u8 = buffer.load(cs,from_index)
  _ = buffer.store(co,to_index,byte)
  one:u64 = const() {"value":1}
  next:u64 = int.add.checked(ci,one)
  jump loop(cs,co,cn,next)
block done(final_size:u64)
  ret(final_size)
''')

body = '  cfg:u64 = const() {"value":64}\n'
for name, offset in zip(('lr','alpha','eps','wd','mu','centered','maximize','width','step_f64'), range(64,136,8)):
    body += f'  at_{name}:u64 = const() {{"value":{offset}}}\n'
    body += f'  {name}:u64 = call(s,at_{name}) {{"function":"getr"}}\n'
body += '''  initialized:u64 = call(o,cfg,lr,alpha,eps,wd,mu,centered,maximize,width,step_f64) {"function":"rmsprop_math_config"}
  configured:u64 = const() {"value":2}
  ret(configured)
'''
function('rmsprop_fixture_config', 's:readbuf,o:mutbuf', body)

function('rmsprop_fixture_apply', 's:readbuf,o:mutbuf', '''
  numel_at:u64 = const() {"value":40}
  present_at:u64 = const() {"value":48}
  n:u64 = call(s,numel_at) {"function":"getr"}
  present:u64 = call(s,present_at) {"function":"getr"}
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  four:u64 = const() {"value":4}
  margin:u64 = const() {"value":64}
  is_empty:bool = compare.eq(n,zero)
  allocated_count:u64 = select(is_empty,one,n)
  used:u64 = int.mul.checked(allocated_count,four)
  span:u64 = int.add.checked(used,margin)
  p:u64 = const() {"value":320}
  g:u64 = int.add.checked(p,span)
  v:u64 = int.add.checked(g,span)
  a:u64 = int.add.checked(v,span)
  b:u64 = int.add.checked(a,span)
  step:u64 = const() {"value":192}
  cfg:u64 = const() {"value":64}
  applied:u64 = call(o,p,g,v,a,b,step,n,cfg,present) {"function":"rmsprop_math_contiguous"}
  ret(applied)
''')

function('rmsprop_fixture_controls', 'o:mutbuf', '''
  two:u64 = const() {"value":1073741824}
  one:u64 = const() {"value":1065353216}
  quarter:u64 = const() {"value":1048576000}
  yes:u64 = const() {"value":1}
  no:u64 = const() {"value":0}
  gradient:u64 = call(two,one,quarter,yes,yes) {"function":"rmsprop_math_gradient"}
  alpha:u64 = const() {"value":4607092346807469998}
  complement:u64 = call(alpha) {"function":"rmsprop_math_alpha_weight"}
  large32:u64 = const() {"value":1266679808}
  large64:u64 = const() {"value":4715268809856909312}
  step32:u64 = call(large32,yes,no) {"function":"rmsprop_math_step_word"}
  step64:u64 = call(large64,yes,yes) {"function":"rmsprop_math_step_word"}
  absent32:u64 = call(large32,no,no) {"function":"rmsprop_math_step_word"}
  absent64:u64 = call(large64,no,yes) {"function":"rmsprop_math_step_word"}
  width:u64 = const() {"value":8}
  at0:u64 = const() {"value":64}
  at1:u64 = const() {"value":72}
  at2:u64 = const() {"value":80}
  at3:u64 = const() {"value":88}
  at4:u64 = const() {"value":96}
  at5:u64 = const() {"value":104}
  put0:u64 = call(o,at0,gradient,width) {"function":"rmsprop_math_store_le"}
  put1:u64 = call(o,at1,complement,width) {"function":"rmsprop_math_store_le"}
  put2:u64 = call(o,at2,step32,width) {"function":"rmsprop_math_store_le"}
  put3:u64 = call(o,at3,step64,width) {"function":"rmsprop_math_store_le"}
  put4:u64 = call(o,at4,absent32,width) {"function":"rmsprop_math_store_le"}
  put5:u64 = call(o,at5,absent64,width) {"function":"rmsprop_math_store_le"}
  controls:u64 = const() {"value":3}
  ret(controls)
''')

function('entry', 's:readbuf,o:mutbuf,w:mutbuf,r:mutbuf', '''
  size_at:u64 = const() {"value":32}
  operation_at:u64 = const() {"value":56}
  size:u64 = call(s,size_at) {"function":"getr"}
  operation:u64 = call(s,operation_at) {"function":"getr"}
  copied:u64 = call(s,o,size) {"function":"rmsprop_fixture_copy"}
  zero:u64 = const() {"value":0}
  configuration:bool = compare.eq(operation,zero)
  branch configuration config(s,o,size) choose_apply(s,o,size,operation)
block config(cs:readbuf,co:mutbuf,cn:u64)
  configured:u64 = call(cs,co) {"function":"rmsprop_fixture_config"}
  jump finish(cs,co,cn,configured)
block choose_apply(as:readbuf,ao:mutbuf,an:u64,op:u64)
  one:u64 = const() {"value":1}
  apply:bool = compare.eq(op,one)
  branch apply update(as,ao,an) controls(as,ao,an)
block update(us:readbuf,uo:mutbuf,un:u64)
  applied:u64 = call(us,uo) {"function":"rmsprop_fixture_apply"}
  jump finish(us,uo,un,applied)
block controls(ks:readbuf,ko:mutbuf,kn:u64)
  controlled:u64 = call(ko) {"function":"rmsprop_fixture_controls"}
  jump finish(ks,ko,kn,controlled)
block finish(fs:readbuf,fo:mutbuf,fn:u64,result:u64)
  success:u64 = const() {"value":0}
  header:u64 = call(fo,success) {"function":"reply_error"}
  field16:u64 = const() {"value":16}
  field32:u64 = const() {"value":32}
  field40:u64 = const() {"value":40}
  field48:u64 = const() {"value":48}
  field56:u64 = const() {"value":56}
  field136:u64 = const() {"value":136}
  singleton:u64 = const() {"value":1}
  count:u64 = call(fo,field16,singleton) {"function":"putw"}
  length:u64 = call(fo,field32,fn) {"function":"putw"}
  changed:u64 = call(fo,field40,result) {"function":"putw"}
  sequence:u64 = call(fs,field136) {"function":"getr"}
  tag:u64 = call(fo,field48,sequence) {"function":"putw"}
  numel:u64 = call(fs,field40) {"function":"getr"}
  size_tag:u64 = call(fo,field56,numel) {"function":"putw"}
  prefix:u64 = const() {"value":64}
  total:u64 = int.add.checked(fn,prefix)
  returned:u32 = int.cast(total) {"mode":"wrap"}
  ret(returned)
''', result='u32')

if __name__ == '__main__':
    raw = ''.join(parts).encode()
    (HERE/'native-fixture-driver.hepta').write_bytes(raw)
    print('rendered finite fixture transport', len(raw), 'bytes')
