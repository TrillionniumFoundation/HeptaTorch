#!/usr/bin/env python3
"""Add explicit ambient F32/F64 scalar dtype for lazy public RMSprop state.

Only RMSprop consumes this setting. No claim is made that other optimizers or
dtype-inferred factories implement the full torch.set_default_dtype contract.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT={'bytes':11464199,'sha256':'1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420'}
HEADER='hia-asm.v1 hepta.hia.program.v8 rmsprop_default_scalar_dtype_v1\n'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def functions(text):
    matches=list(re.finditer(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S))
    need(len(matches)==len({x[1] for x in matches}),'unique whole source functions')
    return {x[1]:x[0] for x in matches}
def generate(parent):
    raw=Path(parent).read_bytes();need(pin(raw)==PARENT,'whole exact 3532 parent')
    original=functions(raw.decode());need(len(original)==3532,'complete parent population')
    # Source-level name/constant admission; inherited initialization and checks
    # remain whole. The normal public qualification separately tests persistence.
    for literal in (60080,60081,4072):
        need(not re.search(r'const\(\) \{"value":'+str(literal)+r'\}',raw.decode()),'fresh public opcode/header literal')
    helpers={};updated={};aliases={};derivations=[]
    def function(name,args,body):
        need(name not in original and name not in helpers,'fresh helper namespace')
        text=f'fn {name}({args}) -> (u64) effects(read,write,trap) entry(start)\nblock start({args})\n'+body.strip('\n')+'\nend\n'
        helpers[name]=text;return text
    def exact(text,before,after):
        need(text.count(before)==1,'unique source derivation '+before)
        result=text.replace(before,after,1)
        need(result.count(after)==1 and result.replace(after,before,1)==text,'complete single replacement inverse')
        return result
    def change(name,text,patches):
        source=original[name]
        for before,after in patches:source=exact(source,before,after)
        need(source==text,'recorded complete source replacements')
        updated[name]=text;alias='default_scalar_previous_'+name
        need(alias not in original and alias not in helpers,'fresh complete alias')
        aliases[alias]=exact(original[name],'fn '+name+'(','fn '+alias+'(')
        derivations.append(dict(source_function=name,original=pin(original[name].encode()),derived=pin(text.encode()),
            complete_original_alias=alias,exact_replacements=[dict(before=b,after=a) for b,a in patches]))
    function('runtime_default_scalar_dtype_valid','dtype:u64','''
  zero:u64 = const() {"value":0}
  four:u64 = const() {"value":4}
  f32:bool = compare.eq(dtype,zero)
  f64:bool = compare.eq(dtype,four)
  accepted:bool = bool.or(f32,f64)
  one:u64 = const() {"value":1}
  result:u64 = select(accepted,one,zero)
  ret(result)
''')
    function('runtime_default_scalar_dtype_get','s:mutbuf','''
  field:u64 = const() {"value":4072}
  dtype:u64 = call(s,field) {"function":"getw"}
  ret(dtype)
''')
    function('runtime_default_scalar_dtype_set','s:mutbuf,dtype:u64','''
  valid:u64 = call(dtype) {"function":"runtime_default_scalar_dtype_valid"}
  zero:u64 = const() {"value":0}
  accepted:bool = compare.ne(valid,zero)
  branch accepted commit(s,dtype) invalid(s)
block commit(cs:mutbuf,cd:u64)
  field:u64 = const() {"value":4072}
  stored:u64 = call(cs,field,cd) {"function":"putw"}
  one:u64 = const() {"value":1}
  ret(one)
block invalid(xs:mutbuf)
  code:u64 = const() {"value":7}
  result:u64 = call(xs,code) {"function":"terror"}
  ret(result)
''')
    function('runtime_default_scalar_dtype_command','r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64','''
  opcode:u64 = call(r,rec) {"function":"getr"}
  eight:u64 = const() {"value":8}
  arg_at:u64 = int.add.wrap(rec,eight)
  argument:u64 = call(r,arg_at) {"function":"getr"}
  two:u64 = const() {"value":2}
  zero:u64 = const() {"value":0}
  jump reserved(r,o,s,rec,at,opcode,argument,two,zero)
block reserved(lr:readbuf,lo:mutbuf,ls:mutbuf,lrec:u64,lat:u64,lop:u64,larg:u64,li:u64,lbad:u64)
  limit:u64 = const() {"value":8}
  more:bool = compare.lt(li,limit)
  branch more word(lr,lo,ls,lrec,lat,lop,larg,li,lbad) choose(lo,ls,lat,lop,larg,lbad)
block word(wr:readbuf,wo:mutbuf,ws:mutbuf,wrec:u64,wat:u64,wop:u64,warg:u64,wi:u64,wbad:u64)
  width:u64 = const() {"value":8}
  displacement:u64 = int.mul.wrap(wi,width)
  position:u64 = int.add.wrap(wrec,displacement)
  value:u64 = call(wr,position) {"function":"getr"}
  bad:u64 = bit.or(wbad,value)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(wi,one)
  jump reserved(wr,wo,ws,wrec,wat,wop,warg,next,bad)
block choose(co:mutbuf,cs:mutbuf,cat:u64,cop:u64,carg:u64,cbad:u64)
  zero2:u64 = const() {"value":0}
  clean:bool = compare.eq(cbad,zero2)
  branch clean kind(co,cs,cat,cop,carg) invalid(co,cs,cat,cop)
block kind(ko:mutbuf,ks:mutbuf,kat:u64,kop:u64,karg:u64)
  set_code:u64 = const() {"value":60080}
  setter:bool = compare.eq(kop,set_code)
  branch setter set(ko,ks,kat,kop,karg) get(ko,ks,kat,kop,karg)
block set(so:mutbuf,ss:mutbuf,sat:u64,sop:u64,sarg:u64)
  success:u64 = call(ss,sarg) {"function":"runtime_default_scalar_dtype_set"}
  jump response(so,ss,sat,sop,success)
block get(go:mutbuf,gs:mutbuf,gat:u64,gop:u64,garg:u64)
  get_zero:u64 = const() {"value":0}
  get_valid:bool = compare.eq(garg,get_zero)
  branch get_valid query(go,gs,gat,gop) invalid(go,gs,gat,gop)
block query(qo:mutbuf,qs:mutbuf,qat:u64,qop:u64)
  current:u64 = call(qs) {"function":"runtime_default_scalar_dtype_get"}
  jump response(qo,qs,qat,qop,current)
block invalid(xo:mutbuf,xs:mutbuf,xat:u64,xop:u64)
  code:u64 = const() {"value":7}
  failed:u64 = call(xs,code) {"function":"terror"}
  xzero:u64 = const() {"value":0}
  jump response(xo,xs,xat,xop,xzero)
block response(ro:mutbuf,rs:mutbuf,rat:u64,rop:u64,rvalue:u64)
  rzero:u64 = const() {"value":0}
  error:u64 = call(rs,rzero) {"function":"getw"}
  okay:bool = compare.eq(error,rzero)
  selected:u64 = select(okay,rvalue,rzero)
  first:u64 = call(ro,rat,rop) {"function":"putw"}
  e8:u64 = const() {"value":8}
  eat:u64 = int.add.wrap(rat,e8)
  second:u64 = call(ro,eat,error) {"function":"putw"}
  e16:u64 = const() {"value":16}
  vat:u64 = int.add.wrap(rat,e16)
  third:u64 = call(ro,vat,selected) {"function":"putw"}
  e24:u64 = const() {"value":24}
  pat:u64 = int.add.wrap(rat,e24)
  fourth:u64 = call(ro,pat,rzero) {"function":"putw"}
  e32:u64 = const() {"value":32}
  end:u64 = int.add.wrap(rat,e32)
  ret(end)
''')
    step=exact(original['owned_adam_new_step'],'fn owned_adam_new_step(','fn owned_rmsprop_default_new_step(')
    before='  v4:u64 = call(v0,v1,v2,v1,v3) {"function":"descriptor"}'
    after='  dtype:u64 = call(v0) {"function":"runtime_default_scalar_dtype_get"}\n  v4:u64 = call(v0,v1,v2,v1,v3,dtype) {"function":"typed_descriptor"}'
    step=exact(step,before,after);helpers['owned_rmsprop_default_new_step']=step
    derivations.append(dict(source_function='owned_adam_new_step',new_function='owned_rmsprop_default_new_step',
        original=pin(original['owned_adam_new_step'].encode()),derived=pin(step.encode()),
        exact_replacements=[dict(before=before,after=after)]))
    config=exact(original['owned_rmsprop_config'],'fn owned_rmsprop_config(s:mutbuf,group:u64)',
                 'fn owned_rmsprop_default_config(s:mutbuf,group:u64,step_node:u64)')
    config=exact(config,'block start(s:mutbuf,group:u64)','block start(s:mutbuf,group:u64,step_node:u64)')
    before='  step_f64:u64 = const() {"value":0}'
    after='''  actual_dtype:u64 = call(s,step_node) {"function":"tensor_dtype"}
  f64_dtype:u64 = const() {"value":4}
  wide_step:bool = compare.eq(actual_dtype,f64_dtype)
  flag_zero:u64 = const() {"value":0}
  flag_one:u64 = const() {"value":1}
  step_f64:u64 = select(wide_step,flag_one,flag_zero)'''
    config=exact(config,before,after);helpers['owned_rmsprop_default_config']=config
    derivations.append(dict(source_function='owned_rmsprop_config',new_function='owned_rmsprop_default_config',
        original=pin(original['owned_rmsprop_config'].encode()),derived=pin(config.encode()),
        actual_existing_state_dtype_controls_width=True,exact_replacements=[dict(before=before,after=after)]))
    name='owned_rmsprop_initialize';before='{"function":"owned_adam_new_step"}';after='{"function":"owned_rmsprop_default_new_step"}'
    change(name,exact(original[name],before,after),[(before,after)])
    name='owned_rmsprop_apply'
    before='''  cfg:u64 = call(us,ug) {"function":"owned_rmsprop_config"}
  c32:u64 = const() {"value":32}
  step_node:u64 = call(us,uk,c32) {"function":"owned_rmsprop_get_field"}'''
    after='''  c32:u64 = const() {"value":32}
  step_node:u64 = call(us,uk,c32) {"function":"owned_rmsprop_get_field"}
  cfg:u64 = call(us,ug,step_node) {"function":"owned_rmsprop_default_config"}'''
    change(name,exact(original[name],before,after),[(before,after)])
    # The two routed functions retain complete old bodies as aliases. They add
    # only the explicit public setting operations and its normal header check.
    command='''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  setter:u64 = const() {"value":60080}
  getter:u64 = const() {"value":60081}
  is_set:bool = compare.eq(opcode,setter)
  is_get:bool = compare.eq(opcode,getter)
  selected:bool = bool.or(is_set,is_get)
  branch selected setting(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block setting(nr:readbuf,no:mutbuf,ns:mutbuf,nrec:u64,nat:u64,nfloor:u64)
  result:u64 = call(nr,no,ns,nrec,nat,nfloor) {"function":"runtime_default_scalar_dtype_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  inherited:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"default_scalar_previous_command"}
  ret(inherited)
end
'''
    change('command',command,[(original['command'],command)])
    state='''fn state_header(s:mutbuf) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf)
  inherited:u64 = call(s) {"function":"default_scalar_previous_state_header"}
  zero:u64 = const() {"value":0}
  good:bool = compare.eq(inherited,zero)
  branch good size(s) previous(inherited)
block previous(error:u64)
  ret(error)
block size(ss:mutbuf)
  length:usize = buffer.len(ss)
  bytes:u64 = int.cast(length) {"mode":"wrap"}
  zero2:u64 = const() {"value":0}
  empty:bool = compare.eq(bytes,zero2)
  branch empty done(zero2) inspect(ss)
block inspect(ds:mutbuf)
  dtype:u64 = call(ds) {"function":"runtime_default_scalar_dtype_get"}
  valid:u64 = call(dtype) {"function":"runtime_default_scalar_dtype_valid"}
  zero3:u64 = const() {"value":0}
  accepted:bool = compare.ne(valid,zero3)
  seven:u64 = const() {"value":7}
  answer:u64 = select(accepted,zero3,seven)
  jump done(answer)
block done(result:u64)
  ret(result)
end
'''
    change('state_header',state,[(original['state_header'],state)])
    need(len(helpers)==6 and len(updated)==4 and len(aliases)==4,'complete planned extension population')
    return helpers,updated,aliases,derivations
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);a=p.parse_args()
    helpers,updated,aliases,derivations=generate(a.parent)
    for name,text in (('helpers.hepta',HEADER+''.join(helpers.values())),('replacements.hepta',HEADER+''.join(updated.values())),
                      ('aliases.hepta',HEADER+''.join(aliases.values())),('derivations.json',json.dumps(derivations,sort_keys=True,indent=2)+'\n')):
        (HERE/name).write_text(text)
    print(json.dumps(dict(helpers=len(helpers),replacements=len(updated),aliases=len(aliases),functions=3542)))
if __name__=='__main__':main()
