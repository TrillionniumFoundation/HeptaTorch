#!/usr/bin/env python3
"""Emit the additive HIA RMSprop arithmetic overlay; no optimizer executes here."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
parts = ['hia-asm.v1 hepta.hia.program.v8 rmsprop_math_f32_v1\n']

def function(name, arguments, body):
    parts.append(f'fn {name}({arguments}) -> (u64) effects(read,write,trap) entry(start)\n')
    parts.append(f'block start({arguments})\n' + body.strip('\n') + '\nend\n')

function('rmsprop_math_load_le', 's:mutbuf,base:u64,width:u64', '''
  z:u64 = const() {"value":0}
  jump loop(s,base,width,z,z)
block loop(ls:mutbuf,lb:u64,lw:u64,li:u64,lv:u64)
  more:bool = compare.lt(li,lw)
  branch more read_byte(ls,lb,lw,li,lv) done(lv)
block read_byte(rs:mutbuf,rb:u64,rw:u64,ri:u64,rv:u64)
  at:u64 = int.add.checked(rb,ri)
  addr:usize = int.cast(at) {"mode":"wrap"}
  byte:u8 = buffer.load(rs,addr)
  word:u64 = int.cast(byte) {"mode":"wrap"}
  eight:u64 = const() {"value":8}
  shift:u64 = int.mul.checked(ri,eight)
  positioned:u64 = int.shl.checked(word,shift)
  combined:u64 = bit.or(rv,positioned)
  one:u64 = const() {"value":1}
  next:u64 = int.add.checked(ri,one)
  jump loop(rs,rb,rw,next,combined)
block done(value:u64)
  ret(value)
''')
function('rmsprop_math_store_le', 's:mutbuf,base:u64,value:u64,width:u64', '''
  z:u64 = const() {"value":0}
  jump loop(s,base,value,width,z)
block loop(ls:mutbuf,lb:u64,lv:u64,lw:u64,li:u64)
  more:bool = compare.lt(li,lw)
  branch more write_byte(ls,lb,lv,lw,li) done(lv)
block write_byte(ws:mutbuf,wb:u64,wv:u64,ww:u64,wi:u64)
  at:u64 = int.add.checked(wb,wi)
  addr:usize = int.cast(at) {"mode":"wrap"}
  eight:u64 = const() {"value":8}
  shift:u64 = int.mul.checked(wi,eight)
  shifted:u64 = int.shr.checked(wv,shift)
  byte:u8 = int.cast(shifted) {"mode":"wrap"}
  _ = buffer.store(ws,addr,byte)
  one:u64 = const() {"value":1}
  next:u64 = int.add.checked(wi,one)
  jump loop(ws,wb,wv,ww,next)
block done(final_value:u64)
  ret(final_value)
''')
function('rmsprop_math_get_field', 's:mutbuf,cfg:u64,field:u64', '''
  at:u64 = int.add.checked(cfg,field)
  eight:u64 = const() {"value":8}
  value:u64 = call(s,at,eight) {"function":"rmsprop_math_load_le"}
  ret(value)
''')
function('rmsprop_math_put_field', 's:mutbuf,cfg:u64,field:u64,value:u64', '''
  at:u64 = int.add.checked(cfg,field)
  eight:u64 = const() {"value":8}
  written:u64 = call(s,at,value,eight) {"function":"rmsprop_math_store_le"}
  ret(written)
''')
function('rmsprop_math_alpha_weight', 'alpha64:u64', '''
  one64:u64 = const() {"value":4607182418800017408}
  complement64:u64 = call(one64,alpha64) {"function":"sub64"}
  weight32:u64 = call(complement64) {"function":"narrow64"}
  ret(weight32)
''')
config_body = '''
  lr32:u64 = call(lr64) {"function":"narrow64"}
  alpha32:u64 = call(alpha64) {"function":"narrow64"}
  weight32:u64 = call(alpha64) {"function":"rmsprop_math_alpha_weight"}
  eps32:u64 = call(eps64) {"function":"narrow64"}
  wd32:u64 = call(wd64) {"function":"narrow64"}
  momentum32:u64 = call(momentum64) {"function":"narrow64"}
  magnitude:u64 = const() {"value":9223372036854775807}
  wd_mag:u64 = bit.and(wd64,magnitude)
  momentum_mag:u64 = bit.and(momentum64,magnitude)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  wd_present:bool = compare.ne(wd_mag,zero)
  momentum_present:bool = compare.ne(momentum_mag,zero)
  wd_enabled:u64 = select(wd_present,one,zero)
  momentum_enabled:u64 = select(momentum_present,one,zero)
'''
for i, value in enumerate(('lr32','alpha32','weight32','eps32','wd32','momentum32','centered','maximize','wd_enabled','momentum_enabled','lerp_width','step_f64')):
    config_body += f'  field_{i}:u64 = const() {{"value":{i*8}}}\n'
    config_body += f'  stored_{i}:u64 = call(s,cfg,field_{i},{value}) {{"function":"rmsprop_math_put_field"}}\n'
config_body += '  ret(cfg)\n'
function('rmsprop_math_config', 's:mutbuf,cfg:u64,lr64:u64,alpha64:u64,eps64:u64,wd64:u64,momentum64:u64,centered:u64,maximize:u64,lerp_width:u64,step_f64:u64', config_body)
function('rmsprop_math_gradient', 'parameter:u64,gradient:u64,weight_decay:u64,maximize:u64,weight_decay_enabled:u64', '''
  zero:u64 = const() {"value":0}
  reverse:bool = compare.ne(maximize,zero)
  branch reverse negate(parameter,gradient,weight_decay,weight_decay_enabled) decay(parameter,gradient,weight_decay,weight_decay_enabled)
block negate(np:u64,ng:u64,nw:u64,ne:u64)
  negative:u64 = call(ng) {"function":"negf"}
  jump decay(np,negative,nw,ne)
block decay(dp:u64,dg:u64,dw:u64,de:u64)
  dz:u64 = const() {"value":0}
  enabled:bool = compare.ne(de,dz)
  branch enabled coupled(dp,dg,dw) unchanged(dg)
block coupled(cp:u64,cg:u64,cw:u64)
  result:u64 = call(cw,cp,cg) {"function":"fmaf"}
  ret(result)
block unchanged(ug:u64)
  ret(ug)
''')
function('rmsprop_math_square_avg', 'previous:u64,gradient:u64,alpha:u64,weight:u64', '''
  decayed:u64 = call(previous,alpha) {"function":"mulf"}
  scaled_gradient:u64 = call(weight,gradient) {"function":"mulf"}
  updated:u64 = call(scaled_gradient,gradient,decayed) {"function":"fmaf"}
  ret(updated)
''')
function('rmsprop_math_grad_avg', 'previous:u64,gradient:u64,weight:u64,vector_lane:u64', '''
  difference:u64 = call(gradient,previous) {"function":"subf"}
  magnitude:u64 = call(weight) {"function":"absf"}
  half:u64 = const() {"value":1056964608}
  less:u64 = call(magnitude,half) {"function":"ltf"}
  zero:u64 = const() {"value":0}
  small:bool = compare.ne(less,zero)
  branch small from_start(previous,difference,weight) large_weight(gradient,difference,weight,vector_lane)
block from_start(sp:u64,sd:u64,sw:u64)
  low:u64 = call(sw,sd,sp) {"function":"fmaf"}
  ret(low)
block large_weight(lg:u64,ld:u64,lw:u64,ll:u64)
  lz:u64 = const() {"value":0}
  vector:bool = compare.ne(ll,lz)
  branch vector vector_end(lg,ld,lw) scalar_end(lg,ld,lw)
block vector_end(vg:u64,vd:u64,vw:u64)
  vone:u64 = const() {"value":1065353216}
  coefficient:u64 = call(vw,vone) {"function":"subf"}
  vector_result:u64 = call(coefficient,vd,vg) {"function":"fmaf"}
  ret(vector_result)
block scalar_end(eg:u64,ed:u64,ew:u64)
  eone:u64 = const() {"value":1065353216}
  complement:u64 = call(eone,ew) {"function":"subf"}
  negative:u64 = call(complement) {"function":"negf"}
  scalar_result:u64 = call(negative,ed,eg) {"function":"fmaf"}
  ret(scalar_result)
''')
function('rmsprop_math_denominator', 'square_avg:u64,grad_avg:u64,eps:u64,centered:u64', '''
  zero:u64 = const() {"value":0}
  enabled:bool = compare.ne(centered,zero)
  branch enabled variance(square_avg,grad_avg,eps) root(square_avg,eps)
block variance(vs:u64,vg:u64,ve:u64)
  negative:u64 = call(vg) {"function":"negf"}
  centered_square:u64 = call(negative,vg,vs) {"function":"fmaf"}
  jump root(centered_square,ve)
block root(rs:u64,re:u64)
  square_root:u64 = call(rs) {"function":"sqrtf"}
  denominator:u64 = call(square_root,re) {"function":"addf"}
  ret(denominator)
''')
function('rmsprop_math_momentum', 'previous:u64,gradient:u64,denominator:u64,momentum:u64', '''
  decayed:u64 = call(previous,momentum) {"function":"mulf"}
  normalized:u64 = call(gradient,denominator) {"function":"divf"}
  updated:u64 = call(decayed,normalized) {"function":"addf"}
  ret(updated)
''')
function('rmsprop_math_parameter', 'previous:u64,gradient:u64,denominator:u64,buffer:u64,lr:u64,momentum_enabled:u64', '''
  negative_lr:u64 = call(lr) {"function":"negf"}
  zero:u64 = const() {"value":0}
  enabled:bool = compare.ne(momentum_enabled,zero)
  branch enabled momentum(previous,buffer,negative_lr) normalized(previous,gradient,denominator,negative_lr)
block momentum(mp:u64,mb:u64,ml:u64)
  updated_momentum:u64 = call(ml,mb,mp) {"function":"fmaf"}
  ret(updated_momentum)
block normalized(np:u64,ng:u64,nd:u64,nl:u64)
  numerator:u64 = call(nl,ng) {"function":"mulf"}
  delta:u64 = call(numerator,nd) {"function":"divf"}
  updated_plain:u64 = call(np,delta) {"function":"addf"}
  ret(updated_plain)
''')
function('rmsprop_math_step_word', 'step:u64,grad_present:u64,step_f64:u64', '''
  zero:u64 = const() {"value":0}
  present:bool = compare.ne(grad_present,zero)
  branch present dtype(step,step_f64) unchanged(step)
block unchanged(us:u64)
  ret(us)
block dtype(ds:u64,dd:u64)
  dz:u64 = const() {"value":0}
  wide:bool = compare.ne(dd,dz)
  branch wide f64_step(ds) f32_step(ds)
block f64_step(ws:u64)
  one64:u64 = const() {"value":4607182418800017408}
  wide_result:u64 = call(ws,one64) {"function":"add64"}
  ret(wide_result)
block f32_step(fs:u64)
  one32:u64 = const() {"value":1065353216}
  narrow_result:u64 = call(fs,one32) {"function":"addf"}
  ret(narrow_result)
''')
function('rmsprop_math_step_at', 's:mutbuf,step_address:u64,cfg:u64', '''
  field:u64 = const() {"value":88}
  step_f64:u64 = call(s,cfg,field) {"function":"rmsprop_math_get_field"}
  zero:u64 = const() {"value":0}
  wide:bool = compare.ne(step_f64,zero)
  four:u64 = const() {"value":4}
  eight:u64 = const() {"value":8}
  width:u64 = select(wide,eight,four)
  previous:u64 = call(s,step_address,width) {"function":"rmsprop_math_load_le"}
  present:u64 = const() {"value":1}
  next:u64 = call(previous,present,step_f64) {"function":"rmsprop_math_step_word"}
  result:u64 = call(s,step_address,next,width) {"function":"rmsprop_math_store_le"}
  ret(result)
''')
function('rmsprop_math_element', 's:mutbuf,paddr:u64,gaddr:u64,vaddr:u64,aaddr:u64,baddr:u64,cfg:u64,vector_lane:u64', '''
  four:u64 = const() {"value":4}
  parameter:u64 = call(s,paddr,four) {"function":"rmsprop_math_load_le"}
  gradient:u64 = call(s,gaddr,four) {"function":"rmsprop_math_load_le"}
  previous_square:u64 = call(s,vaddr,four) {"function":"rmsprop_math_load_le"}
  wd_field:u64 = const() {"value":32}
  weight_decay:u64 = call(s,cfg,wd_field) {"function":"rmsprop_math_get_field"}
  maximize_field:u64 = const() {"value":56}
  maximize:u64 = call(s,cfg,maximize_field) {"function":"rmsprop_math_get_field"}
  wd_enabled_field:u64 = const() {"value":64}
  wd_enabled:u64 = call(s,cfg,wd_enabled_field) {"function":"rmsprop_math_get_field"}
  effective_gradient:u64 = call(parameter,gradient,weight_decay,maximize,wd_enabled) {"function":"rmsprop_math_gradient"}
  alpha_field:u64 = const() {"value":8}
  alpha:u64 = call(s,cfg,alpha_field) {"function":"rmsprop_math_get_field"}
  weight_field:u64 = const() {"value":16}
  weight:u64 = call(s,cfg,weight_field) {"function":"rmsprop_math_get_field"}
  next_square:u64 = call(previous_square,effective_gradient,alpha,weight) {"function":"rmsprop_math_square_avg"}
  square_written:u64 = call(s,vaddr,next_square,four) {"function":"rmsprop_math_store_le"}
  centered_field:u64 = const() {"value":48}
  centered:u64 = call(s,cfg,centered_field) {"function":"rmsprop_math_get_field"}
  zero:u64 = const() {"value":0}
  enabled:bool = compare.ne(centered,zero)
  branch enabled centered_average(s,paddr,aaddr,baddr,cfg,vector_lane,parameter,effective_gradient,next_square,weight) plain_average(s,paddr,baddr,cfg,parameter,effective_gradient,next_square)
block centered_average(cs:mutbuf,cp:u64,ca:u64,cb:u64,cc:u64,cl:u64,cv:u64,cg:u64,cq:u64,cw:u64)
  cfour:u64 = const() {"value":4}
  previous_average:u64 = call(cs,ca,cfour) {"function":"rmsprop_math_load_le"}
  next_average:u64 = call(previous_average,cg,cw,cl) {"function":"rmsprop_math_grad_avg"}
  average_written:u64 = call(cs,ca,next_average,cfour) {"function":"rmsprop_math_store_le"}
  cone:u64 = const() {"value":1}
  jump denominator(cs,cp,cb,cc,cv,cg,cq,next_average,cone)
block plain_average(ps:mutbuf,pp:u64,pb:u64,pc:u64,pv:u64,pg:u64,pq:u64)
  absent:u64 = const() {"value":0}
  jump denominator(ps,pp,pb,pc,pv,pg,pq,absent,absent)
block denominator(ds:mutbuf,dp:u64,db:u64,dc:u64,dv:u64,dg:u64,dq:u64,da:u64,centered_mode:u64)
  eps_field:u64 = const() {"value":24}
  epsilon:u64 = call(ds,dc,eps_field) {"function":"rmsprop_math_get_field"}
  denom:u64 = call(dq,da,epsilon,centered_mode) {"function":"rmsprop_math_denominator"}
  enabled_field:u64 = const() {"value":72}
  momentum_enabled:u64 = call(ds,dc,enabled_field) {"function":"rmsprop_math_get_field"}
  dz:u64 = const() {"value":0}
  with_buffer:bool = compare.ne(momentum_enabled,dz)
  branch with_buffer buffered(ds,dp,db,dc,dv,dg,denom) unbuffered(ds,dp,dc,dv,dg,denom)
block buffered(bs:mutbuf,bp:u64,bb:u64,bc:u64,bv:u64,bg:u64,bd:u64)
  bfour:u64 = const() {"value":4}
  previous_buffer:u64 = call(bs,bb,bfour) {"function":"rmsprop_math_load_le"}
  momentum_field:u64 = const() {"value":40}
  momentum:u64 = call(bs,bc,momentum_field) {"function":"rmsprop_math_get_field"}
  next_buffer:u64 = call(previous_buffer,bg,bd,momentum) {"function":"rmsprop_math_momentum"}
  buffer_written:u64 = call(bs,bb,next_buffer,bfour) {"function":"rmsprop_math_store_le"}
  lr_field:u64 = const() {"value":0}
  learning_rate:u64 = call(bs,bc,lr_field) {"function":"rmsprop_math_get_field"}
  bone:u64 = const() {"value":1}
  buffered_parameter:u64 = call(bv,bg,bd,next_buffer,learning_rate,bone) {"function":"rmsprop_math_parameter"}
  buffered_written:u64 = call(bs,bp,buffered_parameter,bfour) {"function":"rmsprop_math_store_le"}
  ret(bone)
block unbuffered(us:mutbuf,up:u64,uc:u64,uv:u64,ug:u64,ud:u64)
  uzero:u64 = const() {"value":0}
  plain_lr:u64 = call(us,uc,uzero) {"function":"rmsprop_math_get_field"}
  plain_parameter:u64 = call(uv,ug,ud,uzero,plain_lr,uzero) {"function":"rmsprop_math_parameter"}
  ufour:u64 = const() {"value":4}
  plain_written:u64 = call(us,up,plain_parameter,ufour) {"function":"rmsprop_math_store_le"}
  uone:u64 = const() {"value":1}
  ret(uone)
''')
function('rmsprop_math_contiguous', 's:mutbuf,pbase:u64,gbase:u64,vbase:u64,abase:u64,bbase:u64,step_address:u64,numel:u64,cfg:u64,grad_present:u64', '''
  zero:u64 = const() {"value":0}
  present:bool = compare.ne(grad_present,zero)
  branch present active(s,pbase,gbase,vbase,abase,bbase,step_address,numel,cfg) skipped()
block skipped()
  no_update:u64 = const() {"value":0}
  ret(no_update)
block active(xs:mutbuf,xp:u64,xg:u64,xv:u64,xa:u64,xb:u64,xt:u64,xn:u64,xc:u64)
  step_updated:u64 = call(xs,xt,xc) {"function":"rmsprop_math_step_at"}
  width_field:u64 = const() {"value":80}
  width:u64 = call(xs,xc,width_field) {"function":"rmsprop_math_get_field"}
  xzero:u64 = const() {"value":0}
  scalar:bool = compare.eq(width,xzero)
  branch scalar scalar_prefix(xs,xp,xg,xv,xa,xb,xn,xc) vector_prefix(xs,xp,xg,xv,xa,xb,xn,xc,width)
block scalar_prefix(ss:mutbuf,sp:u64,sg:u64,sv:u64,sa:u64,sb:u64,sn:u64,sc:u64)
  scalar_end:u64 = const() {"value":0}
  jump loop(ss,sp,sg,sv,sa,sb,sn,sc,scalar_end,scalar_end)
block vector_prefix(vs:mutbuf,vp:u64,vg:u64,vv:u64,va:u64,vb:u64,vn:u64,vc:u64,vw:u64)
  chunks:u64 = int.div.checked(vn,vw)
  vector_end:u64 = int.mul.checked(chunks,vw)
  vector_start:u64 = const() {"value":0}
  jump loop(vs,vp,vg,vv,va,vb,vn,vc,vector_end,vector_start)
block loop(ls:mutbuf,lp:u64,lg:u64,lv:u64,la:u64,lb:u64,ln:u64,lc:u64,le:u64,li:u64)
  more:bool = compare.lt(li,ln)
  branch more element(ls,lp,lg,lv,la,lb,ln,lc,le,li) done()
block element(es:mutbuf,ep:u64,eg:u64,ev:u64,ea:u64,eb:u64,en:u64,ec:u64,ee:u64,ei:u64)
  four:u64 = const() {"value":4}
  offset:u64 = int.mul.checked(ei,four)
  parameter_address:u64 = int.add.checked(ep,offset)
  gradient_address:u64 = int.add.checked(eg,offset)
  square_address:u64 = int.add.checked(ev,offset)
  average_address:u64 = int.add.checked(ea,offset)
  buffer_address:u64 = int.add.checked(eb,offset)
  is_vector:bool = compare.lt(ei,ee)
  ezero:u64 = const() {"value":0}
  eone:u64 = const() {"value":1}
  vector_lane:u64 = select(is_vector,eone,ezero)
  result:u64 = call(es,parameter_address,gradient_address,square_address,average_address,buffer_address,ec,vector_lane) {"function":"rmsprop_math_element"}
  next:u64 = int.add.checked(ei,eone)
  jump loop(es,ep,eg,ev,ea,eb,en,ec,ee,next)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')

if __name__ == '__main__':
    output = HERE / 'helpers.hepta'
    output.write_text(''.join(parts), encoding='utf-8')
    print(output)
