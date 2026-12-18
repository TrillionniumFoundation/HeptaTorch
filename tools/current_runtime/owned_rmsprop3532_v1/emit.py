#!/usr/bin/env python3
"""Derive public RMSprop HIA from the exact owned-optimizer parent and its math.

The inherited implementations remain complete.  Each deliberate derivation is
recorded, and compose.py reconstructs the entire parent byte string.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11334645,'sha256':'46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe'}
HEADER='hia-asm.v1 hepta.hia.program.v8 owned_rmsprop_f32_v1\n'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,message):
    if not value:raise ValueError(message)
def functions(text):
    rows=re.findall(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S)
    bodies=re.findall(r'^fn \w+\(.*?^end\n',text,re.M|re.S)
    need(len(rows)==len(set(rows)),'unique complete source functions')
    return dict(zip(rows,bodies,strict=True))

SIMPLE=('blob','group_at','entry_at','occurrence','key','group_payload','fill_group',
        'create','add_group','drop','zero','plan_group','step','group_inventory',
        'state_inventory','command','audit_entry','audit_record')
RENAMES={('owned_adam_'+x):('owned_rmsprop_'+x) for x in SIMPLE}
RENAMES.update({
    'owned_adam_defaults':'owned_rmsprop_defaults',
    'owned_adam_word':'owned_rmsprop_word',
    'owned_adam_apply':'owned_rmsprop_apply',
    'owned_adam_audit_config':'owned_rmsprop_audit_config',
    'owned_adam_audit_state':'owned_rmsprop_audit_state',
    'owned_adam_audit_group':'owned_rmsprop_audit_group_base',
    'owned_amsgrad_audit_group':'owned_rmsprop_audit_group',
    'owned_amsgrad_expected_mask':'owned_rmsprop_expected_mask',
    'owned_amsgrad_initialize':'owned_rmsprop_initialize',
    'owned_amsgrad_state_count':'owned_rmsprop_state_count',
    'owned_amsgrad_inventory_size':'owned_rmsprop_inventory_size',
    'owned_amsgrad_command_key':'owned_rmsprop_command_key',
    'rmsprop_math_get_field':'owned_rmsprop_get_field',
    'rmsprop_math_put_field':'owned_rmsprop_put_field'})

def generate(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'complete exact 3487 parent')
    original=functions(raw.decode());need(len(original)==3487,'complete parent inventory')
    parts=[HEADER];derivations=[]
    def function(name,args,body):
        parts.append(f'fn {name}({args}) -> (u64) effects(read,write,trap) entry(start)\n')
        parts.append('block start('+args+')\n'+body.strip('\n')+'\nend\n')
    def replace(body,before,after):
        need(body.count(before)==1,'one exact source derivation: '+before)
        return body.replace(before,after)
    def clone(old,new=None,patches=()):
        new=new or RENAMES[old];body=original[old]
        body=replace(body,'fn '+old+'(','fn '+new+'(')
        for source,target in RENAMES.items():
            body=body.replace('"function":"'+source+'"','"function":"'+target+'"')
        for before,after in patches:body=replace(body,before,after)
        parts.append(body)
        derivations.append(dict(source_function=old,new_function=new,
            source=pin(original[old].encode()),derived=pin(body.encode()),
            call_renames={s:t for s,t in RENAMES.items() if '"function":"'+s+'"' in original[old]},
            exact_replacements=[dict(before=a,after=b) for a,b in patches]))
    special={
        'blob':[
            ('v40:u64 = const() {"value":1}','v40:u64 = const() {"value":4}'),
            ('v43:u64 = const() {"value":2}','v43:u64 = const() {"value":4}')],
        'create':[
            ('v6:u64 = const() {"value":1}','v6:u64 = const() {"value":4}'),
            ('v8:u64 = const() {"value":2}','v8:u64 = const() {"value":4}')],
        'audit_record':[
            ('v19:u64 = const() {"value":1}','v19:u64 = const() {"value":4}'),
            ('v22:u64 = const() {"value":2}','v22:u64 = const() {"value":4}')],
        'state_inventory':[(
            '  v44:bool = compare.ne(v43,v40)',
            '  rms_one:u64 = const() {"value":1}\n'
            '  rms_field:u64 = int.add.wrap(v25,rms_one)\n'
            '  rms_bit:u64 = int.shl.checked(rms_one,rms_field)\n'
            '  rms_active:u64 = bit.and(v43,rms_bit)\n'
            '  v44:bool = compare.ne(rms_active,v40)')],
        'drop':[(
            'v162:u64 = call(v136,v157,v161) {"function":"private_tensor_release"}',
            'v162:u64 = call(v136,v157,v161) {"function":"owned_rmsprop_optional_release"}')]}
    for suffix in SIMPLE:clone('owned_adam_'+suffix,patches=special.get(suffix,()))
    clone('owned_adam_audit_group')
    clone('owned_amsgrad_audit_group')
    clone('owned_amsgrad_key_mode','owned_rmsprop_key_group',[(
        '  c40:u64 = const() {"value":40}\n'
        '  ma:u64 = int.add.wrap(sg,c40)\n'
        '  mode:u64 = call(sw,ma) {"function":"getw"}\n'
        '  ret(mode)',
        '  ret(sg)')])
    clone('owned_amsgrad_audit_state4','owned_rmsprop_audit_state',[(
        '  v6:u64 = const() {"value":0}\n'
        '  v7:bool = compare.ne(v5,v6)\n'
        '  v8:u64 = const() {"value":30}\n'
        '  v9:bool = compare.ne(v5,v8)\n'
        '  v10:bool = bool.and(v7,v9)',
        '  v6:u64 = const() {"value":0}\n'
        '  rms_valid:u64 = call(v5) {"function":"owned_rmsprop_mask_valid"}\n'
        '  v10:bool = compare.eq(rms_valid,v6)'),(
        '  v49:bool = compare.eq(v31,v48)',
        '  rms_one:u64 = const() {"value":1}\n'
        '  rms_field:u64 = int.add.wrap(v32,rms_one)\n'
        '  rms_bit:u64 = int.shl.checked(rms_one,rms_field)\n'
        '  rms_active:u64 = bit.and(v31,rms_bit)\n'
        '  v49:bool = compare.eq(rms_active,v48)')])

    function('owned_rmsprop_get_field','s:mutbuf,base:u64,field:u64','''
  address:u64 = int.add.wrap(base,field)
  result:u64 = call(s,address) {"function":"getw"}
  ret(result)
''')
    function('owned_rmsprop_put_field','s:mutbuf,base:u64,field:u64,value:u64','''
  address:u64 = int.add.wrap(base,field)
  result:u64 = call(s,address,value) {"function":"putw"}
  ret(result)
''')
    function('owned_rmsprop_option_good','index:u64,value:u64','''
  five:u64 = const() {"value":5}
  number:bool = compare.lt(index,five)
  branch number scalar(value) flag(index,value)
block scalar(sv:u64)
  magnitude_mask:u64 = const() {"value":9223372036854775807}
  magnitude:u64 = bit.and(sv,magnitude_mask)
  infinity:u64 = const() {"value":9218868437227405312}
  ordered:bool = compare.le(magnitude,infinity)
  positive:bool = compare.le(sv,magnitude_mask)
  sz:u64 = const() {"value":0}
  iszero:bool = compare.eq(magnitude,sz)
  nonnegative:bool = bool.or(positive,iszero)
  good_number:bool = bool.and(ordered,nonnegative)
  sone:u64 = const() {"value":1}
  scalar_result:u64 = select(good_number,sone,sz)
  ret(scalar_result)
block flag(fi:u64,fv:u64)
  six:u64 = const() {"value":6}
  boolean:bool = compare.le(fi,six)
  fone:u64 = const() {"value":1}
  fzero:u64 = const() {"value":0}
  limit:u64 = select(boolean,fone,fzero)
  valid_flag:bool = compare.le(fv,limit)
  flag_result:u64 = select(valid_flag,fone,fzero)
  ret(flag_result)
''')
    function('owned_rmsprop_word','s:mutbuf,index:u64,value:u64','''
  good:u64 = call(index,value) {"function":"owned_rmsprop_option_good"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(good,zero)
  branch valid yes() no(s)
block yes()
  one:u64 = const() {"value":1}
  ret(one)
block no(ns:mutbuf)
  code:u64 = const() {"value":7}
  result:u64 = call(ns,code) {"function":"terror"}
  ret(result)
''')
    function('owned_rmsprop_defaults','r:readbuf,s:mutbuf,base:u64,limit:u64','''
  size:u64 = const() {"value":64}
  admitted:u64 = call(r,s,base,size,limit) {"function":"optimizer_payload"}
  zero:u64 = const() {"value":0}
  ok:bool = compare.ne(admitted,zero)
  branch ok loop(r,s,base,zero) failed()
block loop(lr:readbuf,ls:mutbuf,lb:u64,li:u64)
  eight:u64 = const() {"value":8}
  more:bool = compare.lt(li,eight)
  branch more inspect(lr,ls,lb,li) done()
block inspect(ir:readbuf,is:mutbuf,ib:u64,ii:u64)
  ieight:u64 = const() {"value":8}
  offset:u64 = int.mul.wrap(ii,ieight)
  at:u64 = int.add.wrap(ib,offset)
  value:u64 = call(ir,at) {"function":"getr"}
  good:u64 = call(is,ii,value) {"function":"owned_rmsprop_word"}
  izero:u64 = const() {"value":0}
  valid:bool = compare.ne(good,izero)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(ii,one)
  branch valid loop(ir,is,ib,next) failed()
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')
    function('owned_rmsprop_audit_config','s:mutbuf,base:u64','''
  zero:u64 = const() {"value":0}
  jump loop(s,base,zero)
block loop(ls:mutbuf,lb:u64,li:u64)
  eight:u64 = const() {"value":8}
  more:bool = compare.lt(li,eight)
  branch more inspect(ls,lb,li) done()
block inspect(is:mutbuf,ib:u64,ii:u64)
  ieight:u64 = const() {"value":8}
  offset:u64 = int.mul.wrap(ii,ieight)
  at:u64 = int.add.wrap(ib,offset)
  value:u64 = call(is,at) {"function":"getw"}
  good:u64 = call(ii,value) {"function":"owned_rmsprop_option_good"}
  izero:u64 = const() {"value":0}
  valid:bool = compare.ne(good,izero)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(ii,one)
  branch valid loop(is,ib,next) failed()
block failed()
  failure:u64 = const() {"value":9}
  ret(failure)
block done()
  success:u64 = const() {"value":0}
  ret(success)
''')
    function('owned_rmsprop_expected_mask','s:mutbuf,group:u64','''
  c32:u64 = const() {"value":32}
  momentum:u64 = call(s,group,c32) {"function":"owned_rmsprop_get_field"}
  magnitude_mask:u64 = const() {"value":9223372036854775807}
  magnitude:u64 = bit.and(momentum,magnitude_mask)
  zero:u64 = const() {"value":0}
  momentum_enabled:bool = compare.ne(magnitude,zero)
  c40:u64 = const() {"value":40}
  centered:u64 = call(s,group,c40) {"function":"owned_rmsprop_get_field"}
  centered_enabled:bool = compare.ne(centered,zero)
  c8:u64 = const() {"value":8}
  c16:u64 = const() {"value":16}
  ga:u64 = select(centered_enabled,c8,zero)
  mb:u64 = select(momentum_enabled,c16,zero)
  c6:u64 = const() {"value":6}
  first:u64 = bit.or(c6,ga)
  result:u64 = bit.or(first,mb)
  ret(result)
''')
    function('owned_rmsprop_mask_valid','mask:u64','''
  zero:u64 = const() {"value":0}
  six:u64 = const() {"value":6}
  fourteen:u64 = const() {"value":14}
  twenty_two:u64 = const() {"value":22}
  thirty:u64 = const() {"value":30}
  a:bool = compare.eq(mask,zero)
  b:bool = compare.eq(mask,six)
  c:bool = compare.eq(mask,fourteen)
  d:bool = compare.eq(mask,twenty_two)
  e:bool = compare.eq(mask,thirty)
  ab:bool = bool.or(a,b)
  cd:bool = bool.or(c,d)
  abcd:bool = bool.or(ab,cd)
  good:bool = bool.or(abcd,e)
  one:u64 = const() {"value":1}
  result:u64 = select(good,one,zero)
  ret(result)
''')
    function('owned_rmsprop_command_key','s:mutbuf,blob:u64,entry:u64,field:u64','''
  key:u64 = call(s,blob,entry) {"function":"owned_rmsprop_key"}
  zero:u64 = const() {"value":0}
  missing:bool = compare.eq(key,zero)
  branch missing failed() selected(s,blob,key,field)
block selected(ss:mutbuf,sb:u64,sk:u64,sf:u64)
  szero:u64 = const() {"value":0}
  inventory:bool = compare.eq(sf,szero)
  branch inventory done(sk) check(ss,sb,sk,sf)
block check(cs:mutbuf,cb:u64,ck:u64,cf:u64)
  group:u64 = call(cs,cb,ck) {"function":"owned_rmsprop_key_group"}
  expected:u64 = call(cs,group) {"function":"owned_rmsprop_expected_mask"}
  one:u64 = const() {"value":1}
  bit:u64 = int.shl.checked(one,cf)
  active:u64 = bit.and(expected,bit)
  czero:u64 = const() {"value":0}
  available:bool = compare.ne(active,czero)
  branch available done(ck) invalid(cs)
block invalid(es:mutbuf)
  code:u64 = const() {"value":7}
  error:u64 = call(es,code) {"function":"terror"}
  ret(error)
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done(result:u64)
  ret(result)
''')
    for name,value in (('state_count',4),('inventory_size',80)):
        function('owned_rmsprop_'+name,'s:mutbuf,key:u64',
                 '  value:u64 = const() {"value":'+str(value)+'}\n  ret(value)')

    function('owned_rmsprop_initialize','s:mutbuf,key:u64,blob:u64','''
  c24:u64 = const() {"value":24}
  oldmask:u64 = call(s,key,c24) {"function":"owned_rmsprop_get_field"}
  zero:u64 = const() {"value":0}
  present:bool = compare.ne(oldmask,zero)
  branch present done() prepare(s,key,blob)
block prepare(ps:mutbuf,pk:u64,pb:u64)
  parameter:u64 = call(ps,pk) {"function":"getw"}
  c8:u64 = const() {"value":8}
  generation:u64 = call(ps,pk,c8) {"function":"owned_rmsprop_get_field"}
  retained:u64 = call(ps,parameter,generation) {"function":"private_tensor_retain"}
  pzero:u64 = const() {"value":0}
  ok:bool = compare.ne(retained,pzero)
  branch ok group(ps,pk,pb,parameter) failed()
block group(gs:mutbuf,gk:u64,gb:u64,gp:u64)
  gpaddr:u64 = call(gs,gb,gk) {"function":"owned_rmsprop_key_group"}
  mask:u64 = call(gs,gpaddr) {"function":"owned_rmsprop_expected_mask"}
  first:u64 = const() {"value":1}
  jump loop(gs,gk,gp,mask,first)
block loop(ls:mutbuf,lk:u64,lp:u64,lm:u64,li:u64)
  four:u64 = const() {"value":4}
  more:bool = compare.le(li,four)
  branch more inspect(ls,lk,lp,lm,li) commit(ls,lk,lm)
block inspect(is:mutbuf,ik:u64,ip:u64,im:u64,ii:u64)
  one:u64 = const() {"value":1}
  bit:u64 = int.shl.checked(one,ii)
  active:u64 = bit.and(im,bit)
  izero:u64 = const() {"value":0}
  enabled:bool = compare.ne(active,izero)
  branch enabled choose(is,ik,ip,im,ii) next(is,ik,ip,im,ii)
block choose(cs:mutbuf,ck:u64,cp:u64,cm:u64,ci:u64)
  cone:u64 = const() {"value":1}
  scalar:bool = compare.eq(ci,cone)
  branch scalar step(cs,ck,cp,cm,ci) moment(cs,ck,cp,cm,ci)
block step(ts:mutbuf,tk:u64,tp:u64,tm:u64,ti:u64)
  scalar_node:u64 = call(ts) {"function":"owned_adam_new_step"}
  jump store(ts,tk,tp,tm,ti,scalar_node)
block moment(ms:mutbuf,mk:u64,mp:u64,mm:u64,mi:u64)
  moment_node:u64 = call(ms,mp) {"function":"owned_adam_new_moment"}
  jump store(ms,mk,mp,mm,mi,moment_node)
block store(ws:mutbuf,wk:u64,wp:u64,wm:u64,wi:u64,wn:u64)
  wzero:u64 = const() {"value":0}
  exists:bool = compare.ne(wn,wzero)
  branch exists save(ws,wk,wp,wm,wi,wn) failed()
block save(vs:mutbuf,vk:u64,vp:u64,vm:u64,vi:u64,vn:u64)
  c16:u64 = const() {"value":16}
  position:u64 = int.mul.wrap(vi,c16)
  node_offset:u64 = int.add.wrap(c16,position)
  saved_node:u64 = call(vs,vk,node_offset,vn) {"function":"owned_rmsprop_put_field"}
  desc:u64 = call(vs,vn) {"function":"dptr"}
  c320:u64 = const() {"value":320}
  incarnation:u64 = call(vs,desc,c320) {"function":"owned_rmsprop_get_field"}
  veight:u64 = const() {"value":8}
  gen_offset:u64 = int.add.wrap(node_offset,veight)
  saved_gen:u64 = call(vs,vk,gen_offset,incarnation) {"function":"owned_rmsprop_put_field"}
  jump next(vs,vk,vp,vm,vi)
block next(ns:mutbuf,nk:u64,np:u64,nm:u64,ni:u64)
  none:u64 = const() {"value":1}
  after:u64 = int.add.wrap(ni,none)
  jump loop(ns,nk,np,nm,after)
block commit(fs:mutbuf,fk:u64,fm:u64)
  f24:u64 = const() {"value":24}
  written:u64 = call(fs,fk,f24,fm) {"function":"owned_rmsprop_put_field"}
  jump done()
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')
    function('owned_rmsprop_optional_release','s:mutbuf,node:u64,generation:u64','''
  zero:u64 = const() {"value":0}
  absent:bool = compare.eq(node,zero)
  branch absent empty(s,generation) present(s,node,generation)
block empty(es:mutbuf,eg:u64)
  ezero:u64 = const() {"value":0}
  clean:bool = compare.eq(eg,ezero)
  branch clean done() invalid(es)
block invalid(xs:mutbuf)
  code:u64 = const() {"value":9}
  error:u64 = call(xs,code) {"function":"terror"}
  ret(error)
block present(ps:mutbuf,pn:u64,pg:u64)
  released:u64 = call(ps,pn,pg) {"function":"private_tensor_release"}
  ret(released)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')
    function('owned_rmsprop_one_version','s:mutbuf,node:u64,generation:u64,count:u64,commit:u64','''
  desc:u64 = call(s,node,generation) {"function":"private_tensor"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(desc,zero)
  branch valid choose(s,node,count,commit) invalid(s)
block invalid(xs:mutbuf)
  code:u64 = const() {"value":9}
  error:u64 = call(xs,code) {"function":"terror"}
  ret(error)
block choose(cs:mutbuf,cn:u64,cc:u64,cm:u64)
  czero:u64 = const() {"value":0}
  write:bool = compare.ne(cm,czero)
  branch write loop(cs,cn,cc,czero) check(cs,cn,cc)
block check(ks:mutbuf,kn:u64,kc:u64)
  ready:u64 = call(ks,kn,kc) {"function":"version_can_bump"}
  ret(ready)
block loop(ls:mutbuf,ln:u64,lc:u64,li:u64)
  more:bool = compare.lt(li,lc)
  branch more bump(ls,ln,lc,li) done()
block bump(bs:mutbuf,bn:u64,bc:u64,bi:u64)
  changed:u64 = call(bs,bn) {"function":"bump_version"}
  bzero:u64 = const() {"value":0}
  success:bool = compare.ne(changed,bzero)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(bi,one)
  branch success loop(bs,bn,bc,next) failed()
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done()
  result:u64 = const() {"value":1}
  ret(result)
''')
    function('owned_rmsprop_versions','s:mutbuf,key:u64,commit:u64','''
  parameter:u64 = call(s,key) {"function":"getw"}
  c8:u64 = const() {"value":8}
  pgen:u64 = call(s,key,c8) {"function":"owned_rmsprop_get_field"}
  one:u64 = const() {"value":1}
  pversion:u64 = call(s,parameter,pgen,one,commit) {"function":"owned_rmsprop_one_version"}
  zero:u64 = const() {"value":0}
  ok:bool = compare.ne(pversion,zero)
  branch ok loop(s,key,commit,one) failed()
block loop(ls:mutbuf,lk:u64,lc:u64,li:u64)
  four:u64 = const() {"value":4}
  more:bool = compare.le(li,four)
  branch more inspect(ls,lk,lc,li) done()
block inspect(is:mutbuf,ik:u64,ic:u64,ii:u64)
  c24:u64 = const() {"value":24}
  mask:u64 = call(is,ik,c24) {"function":"owned_rmsprop_get_field"}
  ione:u64 = const() {"value":1}
  bit:u64 = int.shl.checked(ione,ii)
  active:u64 = bit.and(mask,bit)
  izero:u64 = const() {"value":0}
  enabled:bool = compare.ne(active,izero)
  branch enabled apply(is,ik,ic,ii) next(is,ik,ic,ii)
block apply(as:mutbuf,ak:u64,ac:u64,ai:u64)
  c16:u64 = const() {"value":16}
  displacement:u64 = int.mul.wrap(ai,c16)
  offset:u64 = int.add.wrap(c16,displacement)
  node:u64 = call(as,ak,offset) {"function":"owned_rmsprop_get_field"}
  aeight:u64 = const() {"value":8}
  goffset:u64 = int.add.wrap(offset,aeight)
  generation:u64 = call(as,ak,goffset) {"function":"owned_rmsprop_get_field"}
  two:u64 = const() {"value":2}
  square:bool = compare.eq(ai,two)
  afour:u64 = const() {"value":4}
  momentum:bool = compare.eq(ai,afour)
  double:bool = bool.or(square,momentum)
  aone:u64 = const() {"value":1}
  count:u64 = select(double,two,aone)
  version:u64 = call(as,node,generation,count,ac) {"function":"owned_rmsprop_one_version"}
  azero:u64 = const() {"value":0}
  good:bool = compare.ne(version,azero)
  branch good next(as,ak,ac,ai) failed()
block next(ns:mutbuf,nk:u64,nc:u64,ni:u64)
  none:u64 = const() {"value":1}
  after:u64 = int.add.wrap(ni,none)
  jump loop(ns,nk,nc,after)
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')
    function('owned_rmsprop_optional_address','s:mutbuf,node:u64,index:u64','''
  zero:u64 = const() {"value":0}
  absent:bool = compare.eq(node,zero)
  branch absent empty() present(s,node,index)
block empty()
  no:u64 = const() {"value":0}
  ret(no)
block present(ps:mutbuf,pn:u64,pi:u64)
  address:u64 = call(ps,pn,pi) {"function":"owned_rankn_adam_address"}
  offset:u64 = call(ps,address) {"function":"object_address"}
  ret(offset)
''')
    function('owned_rmsprop_optional_lane','s:mutbuf,parameter:u64,average:u64,index:u64','''
  zero:u64 = const() {"value":0}
  absent:bool = compare.eq(average,zero)
  branch absent empty() present(s,parameter,average,index)
block empty()
  no:u64 = const() {"value":0}
  ret(no)
block present(ps:mutbuf,pp:u64,pa:u64,pi:u64)
  lane:u64 = call(ps,pp,pa,pi) {"function":"owned_adam_lerp_vector_lane"}
  ret(lane)
''')
    config=''
    for i,name in enumerate(('lr','alpha','eps','wd','momentum','centered','maximize')):
        config+=f'  offset{i}:u64 = const() {{"value":{i*8}}}\n'
        config+=f'  {name}:u64 = call(s,group,offset{i}) {{"function":"owned_rmsprop_get_field"}}\n'
    config+='''  scratch:u64 = const() {"value":2080}
  width:u64 = const() {"value":16}
  step_f64:u64 = const() {"value":0}
  result:u64 = call(s,scratch,lr,alpha,eps,wd,momentum,centered,maximize,width,step_f64) {"function":"rmsprop_math_config"}
  ret(result)
'''
    function('owned_rmsprop_config','s:mutbuf,group:u64',config)
    clone('rmsprop_math_element','owned_rmsprop_value_element',[(
        '  gradient:u64 = call(s,gaddr,four) {"function":"rmsprop_math_load_le"}',
        '  gradient:u64 = bit.or(gaddr,gaddr)')])
    function('owned_rmsprop_element','s:mutbuf,parameter:u64,square:u64,average:u64,momentum:u64,index:u64,cfg:u64','''
  parameter_address:u64 = call(s,parameter,index) {"function":"owned_rankn_adam_address"}
  paddr:u64 = call(s,parameter_address) {"function":"object_address"}
  square_address:u64 = call(s,square,index) {"function":"owned_rankn_adam_address"}
  vaddr:u64 = call(s,square_address) {"function":"object_address"}
  aaddr:u64 = call(s,average,index) {"function":"owned_rmsprop_optional_address"}
  baddr:u64 = call(s,momentum,index) {"function":"owned_rmsprop_optional_address"}
  gradient:u64 = call(s,parameter,index) {"function":"owned_rankn_adam_gradient_value"}
  lane:u64 = call(s,parameter,average,index) {"function":"owned_rmsprop_optional_lane"}
  result:u64 = call(s,paddr,gradient,vaddr,aaddr,baddr,cfg,lane) {"function":"owned_rmsprop_value_element"}
  ret(result)
''')
    function('owned_rmsprop_apply','s:mutbuf,blob:u64,group:u64,entry:u64','''
  parameter:u64 = call(s,entry) {"function":"getw"}
  c8:u64 = const() {"value":8}
  generation:u64 = call(s,entry,c8) {"function":"owned_rmsprop_get_field"}
  desc:u64 = call(s,parameter,generation) {"function":"private_tensor"}
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(desc,zero)
  branch valid gradient(s,blob,group,entry,parameter,desc) invalid(s)
block invalid(xs:mutbuf)
  code:u64 = const() {"value":9}
  error:u64 = call(xs,code) {"function":"terror"}
  ret(error)
block gradient(gs:mutbuf,gb:u64,gg:u64,ge:u64,gp:u64,gd:u64)
  c360:u64 = const() {"value":360}
  binding:u64 = call(gs,gd,c360) {"function":"owned_rmsprop_get_field"}
  gzero:u64 = const() {"value":0}
  present:bool = compare.ne(binding,gzero)
  branch present canonical(gs,gb,gg,ge,gp,gd) done()
block canonical(cs:mutbuf,cb:u64,cg:u64,ce:u64,cp:u64,cd:u64)
  key:u64 = call(cs,cb,ce) {"function":"owned_rmsprop_key"}
  czero:u64 = const() {"value":0}
  exists:bool = compare.ne(key,czero)
  branch exists state(cs,cg,cp,cd,key) invalid(cs)
block state(ts:mutbuf,tg:u64,tp:u64,td:u64,tk:u64)
  c24:u64 = const() {"value":24}
  mask:u64 = call(ts,tk,c24) {"function":"owned_rmsprop_get_field"}
  expected:u64 = call(ts,tg) {"function":"owned_rmsprop_expected_mask"}
  correct:bool = compare.eq(mask,expected)
  branch correct versions(ts,tg,tp,td,tk) invalid(ts)
block versions(vs:mutbuf,vg:u64,vp:u64,vd:u64,vk:u64)
  vzero:u64 = const() {"value":0}
  ready:u64 = call(vs,vk,vzero) {"function":"owned_rmsprop_versions"}
  prepared:bool = compare.ne(ready,vzero)
  branch prepared update(vs,vg,vp,vd,vk) failed()
block update(us:mutbuf,ug:u64,up:u64,ud:u64,uk:u64)
  cfg:u64 = call(us,ug) {"function":"owned_rmsprop_config"}
  c32:u64 = const() {"value":32}
  step_node:u64 = call(us,uk,c32) {"function":"owned_rmsprop_get_field"}
  uzero:u64 = const() {"value":0}
  step_address:u64 = call(us,step_node,uzero) {"function":"taddr"}
  step_addr:u64 = call(us,step_address) {"function":"object_address"}
  step_changed:u64 = call(us,step_addr,cfg) {"function":"rmsprop_math_step_at"}
  c48:u64 = const() {"value":48}
  square:u64 = call(us,uk,c48) {"function":"owned_rmsprop_get_field"}
  c64:u64 = const() {"value":64}
  average:u64 = call(us,uk,c64) {"function":"owned_rmsprop_get_field"}
  c80:u64 = const() {"value":80}
  momentum:u64 = call(us,uk,c80) {"function":"owned_rmsprop_get_field"}
  ueight:u64 = const() {"value":8}
  count:u64 = call(us,ud,ueight) {"function":"owned_rmsprop_get_field"}
  jump loop(us,up,uk,cfg,square,average,momentum,count,uzero)
block loop(ls:mutbuf,lp:u64,lk:u64,lc:u64,lv:u64,la:u64,lm:u64,ln:u64,li:u64)
  more:bool = compare.lt(li,ln)
  branch more element(ls,lp,lk,lc,lv,la,lm,ln,li) commit(ls,lk)
block element(es:mutbuf,ep:u64,ek:u64,ec:u64,ev:u64,ea:u64,em:u64,en:u64,ei:u64)
  result:u64 = call(es,ep,ev,ea,em,ei,ec) {"function":"owned_rmsprop_element"}
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(ei,one)
  jump loop(es,ep,ek,ec,ev,ea,em,en,next)
block commit(fs:mutbuf,fk:u64)
  fzero:u64 = const() {"value":0}
  current_error:u64 = call(fs,fzero) {"function":"getw"}
  no_error:bool = compare.eq(current_error,fzero)
  branch no_error finish(fs,fk) failed()
block finish(bs:mutbuf,bk:u64)
  bone:u64 = const() {"value":1}
  changed:u64 = call(bs,bk,bone) {"function":"owned_rmsprop_versions"}
  ret(changed)
block failed()
  failure:u64 = const() {"value":0}
  ret(failure)
block done()
  success:u64 = const() {"value":1}
  ret(success)
''')

    # Route kind 4 before complete old routes; old bodies are retained as aliases.
    wrappers={};aliases={}
    for old in ('owned_optimizer_command','optimizer_audit_record'):
        alias='rmsprop_previous_'+old
        aliases[alias]=replace(original[old],'fn '+old+'(','fn '+alias+'(')
        body=original[old]
        if old=='owned_optimizer_command':
            body=replace(body,'b18:u64 = const() {"value":3}','b18:u64 = const() {"value":4}')
            body=replace(body,'b56:u64 = const() {"value":3}','b56:u64 = const() {"value":4}')
            body=replace(body,'"function":"tosgd_command"','"function":"owned_rmsprop_command"')
            body=replace(body,'"function":"tosgd_previous_owned_optimizer_command"','"function":"'+alias+'"')
        else:
            body=replace(body,'b5:u64 = const() {"value":3}','b5:u64 = const() {"value":4}')
            body=replace(body,'"function":"tosgd_audit_record"','"function":"owned_rmsprop_audit_record"')
            body=replace(body,'"function":"tosgd_previous_optimizer_audit_record"','"function":"'+alias+'"')
        wrappers[old]=body
    helpers=''.join(parts)
    return helpers,wrappers,aliases,derivations

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True)
    a=p.parse_args();helpers,wrappers,aliases,derivations=generate(a.parent)
    (HERE/'helpers.hepta').write_text(helpers)
    (HERE/'wrappers.hepta').write_text(HEADER+''.join(wrappers.values()))
    (HERE/'aliases.hepta').write_text(HEADER+''.join(aliases.values()))
    (HERE/'derivations.json').write_text(json.dumps(derivations,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(helpers=len(functions(helpers)),wrappers=list(wrappers),aliases=list(aliases),source=pin(helpers.encode()))))

if __name__=='__main__':main()
