#!/usr/bin/env python3
"""Generate the finite typed-autograd217 successor from the exact whole2019.

No original VJP, arithmetic, graph GC, Owner transaction, or F32 backward
function is replaced. Every replacement and every derived complete function
has an explicit original body and an executable exact inverse.
"""
from pathlib import Path
import hashlib,json,re

ROOT=Path(__file__).resolve().parent
PARENT_SHA='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
def js(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
raw=(ROOT/'parent2019.hepta').read_bytes()
assert pin(raw)['sha256']==PARENT_SHA
text=raw.decode()
MATCH=list(re.finditer(r'^fn ([^(]+)\(.*?^end\n',text,re.M|re.S))
OLD={m[1]:m[0] for m in MATCH}
assert len(OLD)==2019 and len(MATCH)==2019
NEW={}; CHANGED={}; DERIVED=[]

def derive(old,new,edits=()):
 b=OLD[old];a=b
 changes=[('fn '+old+'(', 'fn '+new+'(')]+list(edits)
 for before,after in changes:
  assert a.count(before)==1,(old,before,a.count(before))
  a=a.replace(before,after,1)
 inverse=a
 for before,after in reversed(changes):
  assert inverse.count(after)==1,(new,'inverse',after)
  inverse=inverse.replace(after,before,1)
 assert inverse==b
 DERIVED.append({'from':old,'to':new,'before':b,'after':a,'edits':[{'before':x,'after':y}for x,y in changes]})
 assert new not in NEW
 NEW[new]=a
 return a

class H:
 def __init__(self,name,args):
  self.name=name;self.args=args;self.lines=[];self.serial=0;self.block_serial=0;self.done=False
  sig=','.join(k+':'+t for k,t in args)
  self.lines.append(f'fn {name}({sig}) -> (u64) effects(read,write,trap) entry(start)')
  self.e=self.block('start',args,initial=True)
 def block(self,label,args,initial=False):
  assert not self.lines or self.done or initial or len(self.lines)==1,('unterminated',self.name,label)
  self.done=False
  e={k:(k if initial else k+'_'+label,t) for k,t in args}
  self.lines.append('block '+label+'('+','.join(v+':'+t for v,t in e.values())+')')
  return e
 def emit(self,op,*args,ty='u64',attrs=None):
  assert not self.done
  n='a'+str(self.serial);self.serial+=1
  a=','.join(x[0]if isinstance(x,tuple)else x for x in args)
  suffix=''if attrs is None else' '+json.dumps(attrs,separators=(',',':'))
  self.lines.append('  '+n+':'+ty+' = '+op+'('+a+')'+suffix)
  return(n,ty)
 def c(self,v):return self.emit('const',attrs={'value':v})
 def call(self,n,*a):return self.emit('call',*a,attrs={'function':n})
 def cmp(self,n,a,b):return self.emit('compare.'+n,a,b,ty='bool')
 def both(self,*xs):
  assert xs
  out=xs[0]
  for x in xs[1:]:out=self.emit('bool.and',out,x,ty='bool')
  return out
 def either(self,*xs):
  out=xs[0]
  for x in xs[1:]:out=self.emit('bool.or',out,x,ty='bool')
  return out
 def add(self,a,b):return self.emit('int.add.wrap',a,b)
 def field(self,s,p,offset):return self.call('getw',s,self.add(p,self.c(offset)))
 def put(self,s,p,offset,value):return self.call('putw',s,self.add(p,self.c(offset)),value)
 def target(self,label,e):return label+'('+','.join(v for v,t in e.values())+')'
 def branch(self,c,yes,ye,no,ne):
  self.lines.append('  branch '+c[0]+' '+self.target(yes,ye)+' '+self.target(no,ne));self.done=True
 def jump(self,label,e):self.lines.append('  jump '+self.target(label,e));self.done=True
 def ret(self,v):self.lines.append('  ret('+v[0]+')');self.done=True
 def guard(self,condition,e,failed='no',failargs=None):
  label='ok'+str(self.block_serial);self.block_serial+=1
  self.branch(condition,label,e,failed,{}if failargs is None else failargs)
  return self.block(label,[(k,t)for k,(v,t)in e.items()])
 def finish(self,fail=True,error=None):
  if fail:
   if error is None:self.block('no',[]);self.ret(self.c(0))
   else:
    e=self.block('bad',[('s','mutbuf')]);self.ret(self.call('terror',e['s'],self.c(error)))
  assert self.done
  self.lines.append('end')
  body='\n'.join(self.lines)+'\n'
  assert self.name not in NEW
  NEW[self.name]=body
  return body

def ok(h,value):return h.cmp('eq',value,h.c(1))
def bad_guard(h,c,e):return h.guard(c,e,failed='bad',failargs={'s':e['s']})

def generate_validators():
 # The five fields are read in the derived structural body, but removed only
 # from its zero fold. The new validator below checks each field exactly.
 derive('u1555_rankn_descriptor_valid','typed_autograd217_gradient_structure',[
  ('v178:u64 = bit.or(v174,v177)','v178:u64 = bit.or(v174,v150)'),
  ('v230:u64 = bit.or(v226,v229)','v230:u64 = bit.or(v226,v150)'),
  ('v238:u64 = bit.or(v234,v237)','v238:u64 = bit.or(v234,v150)'),
  ('v242:u64 = bit.or(v238,v241)','v242:u64 = bit.or(v238,v150)'),
  ('v246:u64 = bit.or(v242,v245)','v246:u64 = bit.or(v242,v150)')])
 derive('u1542_rankn_adview_base_valid','typed_autograd217_base_structure',[
  ('av96:u64 = bit.or(av92,av95)','av96:u64 = bit.or(av92,av8)'),
  ('av108:u64 = bit.or(av104,av107)','av108:u64 = bit.or(av104,av8)'),
  ('av112:u64 = bit.or(av108,av111)','av112:u64 = bit.or(av108,av8)')])
 h=H('typed_autograd217_shape_equal',[('s','mutbuf'),('left','u64'),('right','u64')]);e=h.e
 lp=h.call('dptr',e['s'],e['left']);rp=h.call('dptr',e['s'],e['right'])
 lr=h.call('getw',e['s'],lp);rr=h.call('getw',e['s'],rp)
 ld=h.field(e['s'],lp,576);rd=h.field(e['s'],rp,576)
 cond=h.both(h.cmp('eq',lr,rr),h.cmp('ge',lr,h.c(5)),h.cmp('le',lr,h.c(64)),h.cmp('eq',ld,rd),h.either(h.cmp('eq',ld,h.c(5)),h.cmp('eq',ld,h.c(6))))
 e=h.guard(cond,{**e,'rank':lr})
 lshape=h.call('rankn_shape_base',e['s'],e['left']);rshape=h.call('rankn_shape_base',e['s'],e['right'])
 loop={'s':e['s'],'ls':lshape,'rs':rshape,'rank':e['rank'],'i':h.c(0)}
 h.jump('loop',loop);e=h.block('loop',[(k,t)for k,(v,t)in loop.items()])
 h.branch(h.cmp('lt',e['i'],e['rank']),'axis',e,'yes',{})
 e=h.block('axis',[(k,t)for k,(v,t)in loop.items()]);offset=h.emit('int.mul.wrap',e['i'],h.c(8))
 l=h.call('getw',e['s'],h.add(e['ls'],offset));r=h.call('getw',e['s'],h.add(e['rs'],offset))
 e=h.guard(h.cmp('eq',l,r),e);e['i']=h.add(e['i'],h.c(1));h.jump('loop',e)
 h.block('yes',[]);h.ret(h.c(1));h.finish()
 h=H('typed_autograd217_gradient_valid',[('s','mutbuf'),('node','u64'),('scratch','u64')]);e=h.e
 e=h.guard(ok(h,h.call('typed_autograd217_gradient_structure',e['s'],e['node'])),e)
 p=h.call('dptr',e['s'],e['node']);rank=h.call('getw',e['s'],p);dtype=h.field(e['s'],p,576)
 zeros=h.c(0)
 for field in [160,168,176,184,344,352,368,376,600]:zeros=h.emit('bit.or',zeros,h.field(e['s'],p,field))
 conditions=[h.cmp('gt',rank,h.c(4)),h.cmp('le',rank,h.c(64)),h.either(h.cmp('eq',dtype,h.c(5)),h.cmp('eq',dtype,h.c(6))),h.cmp('eq',zeros,h.c(0)),h.cmp('eq',h.field(e['s'],p,64),e['node']),h.cmp('gt',h.field(e['s'],p,320),h.c(0))]
 refs=h.field(e['s'],p,400);incoming=h.field(e['s'],p,208);scratch=h.field(e['s'],p,416)
 nextnode=h.field(e['s'],p,424);queued=h.field(e['s'],p,432);count=h.call('getw',e['s'],h.c(8))
 scratchok=h.either(h.cmp('eq',scratch,h.c(0)),h.both(h.cmp('eq',e['scratch'],h.c(1)),h.cmp('le',scratch,refs)))
 conditions += [h.cmp('le',refs,h.c(1)),h.cmp('eq',incoming,refs),scratchok,h.cmp('le',e['scratch'],h.c(1)),h.cmp('lt',nextnode,count),h.cmp('le',queued,h.c(1)),h.either(h.cmp('ne',queued,h.c(0)),h.cmp('eq',nextnode,h.c(0)))]
 version=h.call('so_version_live',e['s'],h.field(e['s'],p,224));conditions.append(h.cmp('ne',version,h.c(0)))
 e=h.guard(h.both(*conditions),e)
 h.ret(h.call('u1555_rankn_typed_view_vjp_base_contiguous',e['s'],e['node']));h.finish()
 h=H('typed_autograd217_binding_valid',[('s','mutbuf'),('leaf','u64')]);e=h.e
 p=h.call('dptr',e['s'],e['leaf']);g=h.field(e['s'],p,384);uid=h.field(e['s'],p,392);flag=h.field(e['s'],p,360)
 e={**e,'g':g,'uid':uid,'flag':flag}
 h.branch(h.cmp('eq',g,h.c(0)),'empty',e,'bound',e)
 a=[(k,t)for k,(v,t)in e.items()];e=h.block('empty',a)
 clean=h.cmp('eq',h.emit('bit.or',e['uid'],e['flag']),h.c(0));h.ret(h.emit('select',clean,h.c(1),h.c(0)))
 e=h.block('bound',a)
 e=h.guard(h.both(h.cmp('eq',e['flag'],h.c(1)),h.cmp('ne',e['leaf'],e['g']),ok(h,h.call('typed_autograd217_gradient_valid',e['s'],e['g'],h.c(0)))),e)
 gp=h.call('dptr',e['s'],e['g']);conditions=[h.cmp('eq',h.field(e['s'],gp,320),e['uid']),h.cmp('eq',h.field(e['s'],gp,400),h.c(1)),ok(h,h.call('typed_autograd217_shape_equal',e['s'],e['leaf'],e['g']))]
 h.ret(h.emit('select',h.both(*conditions),h.c(1),h.c(0)));h.finish()
 h=H('u1542_rankn_adview_base_valid',[('s','mutbuf'),('node','u64')]);e=h.e
 e=h.guard(ok(h,h.call('typed_autograd217_base_structure',e['s'],e['node'])),e)
 h.ret(h.call('typed_autograd217_binding_valid',e['s'],e['node']));CHANGED[h.name]=h.finish();del NEW[h.name]
 derive('rankn_descriptor_valid','typed_autograd217_previous_descriptor_valid')
 h=H('rankn_descriptor_valid',[('s','mutbuf'),('node','u64')]);e=h.e
 accepted=ok(h,h.call('typed_autograd217_previous_descriptor_valid',e['s'],e['node']))
 h.branch(accepted,'yes',{},'gradient',e);h.block('yes',[]);h.ret(h.c(1));e=h.block('gradient',h.args)
 h.ret(h.call('typed_autograd217_gradient_valid',e['s'],e['node'],h.c(0)));CHANGED[h.name]=h.finish(False);del NEW[h.name]
 derive('private_tensor','typed_autograd217_previous_private_tensor')
 h=H('private_tensor',[('s','mutbuf'),('node','u64'),('uid','u64')]);e=h.e
 p=h.call('typed_autograd217_previous_private_tensor',e['s'],e['node'],e['uid'])
 h.branch(h.cmp('ne',p,h.c(0)),'old',{'p':p},'extended',e);e=h.block('old',[('p','u64')]);h.ret(e['p']);e=h.block('extended',h.args)
 p=h.call('rankn_previous_private_tensor',e['s'],e['node'],e['uid']);e=h.guard(h.cmp('ne',p,h.c(0)),{**e,'p':p})
 valid=ok(h,h.call('typed_autograd217_gradient_valid',e['s'],e['node'],h.c(1)))
 h.ret(h.emit('select',valid,e['p'],h.c(0)));CHANGED[h.name]=h.finish();del NEW[h.name]
 derive('gradient_shape_matches','typed_autograd217_previous_shape_matches')
 h=H('gradient_shape_matches',[('s','mutbuf'),('left','u64'),('right','u64')]);e=h.e
 p=h.call('dptr',e['s'],e['left']);rank=h.call('getw',e['s'],p)
 h.branch(h.cmp('gt',rank,h.c(4)),'extended',e,'old',e)
 e=h.block('extended',h.args);h.ret(h.call('typed_autograd217_shape_equal',e['s'],e['left'],e['right']))
 e=h.block('old',h.args);h.ret(h.call('typed_autograd217_previous_shape_matches',e['s'],e['left'],e['right']))
 CHANGED[h.name]=h.finish(False);del NEW[h.name]

def generate_audit_route():
 # The original scalar dtype audit rejects every non-F32 +384 binding.
 # Admit only the complete strict typed leaf binding validated above; every
 # saved-value, view, scratch, and reference-count check remains unchanged.
 before='''block b19(v112:mutbuf,v113:u64,v114:u64,v115:u64)
  v126:u64 = const() {"value":384}
  v127:u64 = int.add.wrap(v115,v126)
  v128:u64 = call(v112,v127) {"function":"getw"}
  v129:u64 = const() {"value":0}
  v130:bool = compare.ne(v128,v129)
  jump b18(v112,v113,v114,v115,v130)
'''
 after=before.replace('  jump b18(v112,v113,v114,v115,v130)\n','''  branch v130 typed_autograd217_bound_leaf(v112,v113,v114,v115) b18(v112,v113,v114,v115,v130)
block typed_autograd217_bound_leaf(tga_s:mutbuf,tga_result:u64,tga_index:u64,tga_pointer:u64)
  tga_valid:u64 = call(tga_s,tga_index) {"function":"u1542_rankn_adview_base_valid"}
  tga_one:u64 = const() {"value":1}
  tga_reject:bool = compare.ne(tga_valid,tga_one)
  jump b18(tga_s,tga_result,tga_index,tga_pointer,tga_reject)
''')
 body=OLD['scalar_previous_dtype_audit'];assert body.count(before)==1
 CHANGED['scalar_previous_dtype_audit']=body.replace(before,after,1)
 assert CHANGED['scalar_previous_dtype_audit'].replace(after,before,1)==body

def generate_engine():
 # The result of 216 is fresh and independent. The first contribution is
 # adopted as the private .grad Tensor; later contributions use the original
 # typed TensorIterator addition in place and bump that same Version.
 h=H('typed_autograd217_accumulate',[('s','mutbuf'),('leaf','u64'),('contribution','u64')]);e=h.e
 tests=[ok(h,h.call('u1542_rankn_adview_base_valid',e['s'],e['leaf'])),ok(h,h.call('typed_autograd217_gradient_valid',e['s'],e['contribution'],h.c(0))),ok(h,h.call('typed_autograd217_shape_equal',e['s'],e['leaf'],e['contribution']))]
 e=bad_guard(h,h.both(*tests),e);lp=h.call('dptr',e['s'],e['leaf']);cp=h.call('dptr',e['s'],e['contribution'])
 clean=h.both(h.cmp('eq',h.field(e['s'],cp,400),h.c(0)),h.cmp('eq',h.field(e['s'],cp,200),h.c(1)),h.cmp('ne',e['leaf'],e['contribution']))
 e=bad_guard(h,clean,{**e,'lp':lp,'cp':cp});g=h.field(e['s'],e['lp'],384)
 h.branch(h.cmp('eq',g,h.c(0)),'first',e,'add',{**e,'g':g})
 a=[(k,t)for k,(v,t)in e.items()];e=h.block('first',a)
 uid=h.field(e['s'],e['cp'],320);retained=h.call('gradient_reference_retain',e['s'],e['contribution'],uid)
 e=bad_guard(h,ok(h,retained),{**e,'uid':uid})
 h.put(e['s'],e['cp'],200,h.c(0));h.put(e['s'],e['lp'],384,e['contribution']);h.put(e['s'],e['lp'],392,e['uid']);h.put(e['s'],e['lp'],360,h.c(1))
 e=bad_guard(h,ok(h,h.call('typed_autograd217_binding_valid',e['s'],e['leaf'])),e);h.ret(h.c(1))
 e=h.block('add',a+[('g','u64')]);e=bad_guard(h,h.cmp('ne',e['g'],e['contribution']),e)
 version=h.call('version_can_bump',e['s'],e['g'],h.c(1));e=bad_guard(h,ok(h,version),e)
 added=h.call('rankn_half_arithmetic_fill',e['s'],e['g'],e['contribution'],e['g'],h.c(1));e=bad_guard(h,ok(h,added),e)
 bumped=h.call('bump_version',e['s'],e['g']);e=bad_guard(h,ok(h,bumped),e)
 h.put(e['s'],e['cp'],200,h.c(0));h.ret(h.c(1));h.finish(error=9)
 h=H('typed_autograd217_backward',[('s','mutbuf'),('root','u64'),('seed','u64')]);e=h.e
 e=bad_guard(h,ok(h,h.call('u1542_rankn_adview_view_valid',e['s'],e['root'])),e)
 # Traversal reads the actual enabled op44 graph edge. No base handle or
 # destination gradient is accepted from the public command.
 edge=h.call('graph_edge_enabled',e['s'],e['root'],h.c(0));other=h.call('graph_edge_enabled',e['s'],e['root'],h.c(1))
 base=h.call('graph_parent_at',e['s'],e['root'],h.c(0))
 e=bad_guard(h,h.both(h.cmp('eq',edge,h.c(1)),h.cmp('eq',other,h.c(0))),{**e,'base':base})
 e=bad_guard(h,h.both(ok(h,h.call('u1542_rankn_adview_base_valid',e['s'],e['base'])),ok(h,h.call('u1555_rankn_typed_view_vjp_base_contiguous',e['s'],e['base']))),e)
 floor=h.call('getw',e['s'],h.c(8));contribution=h.call('tvjp216_tensor',e['s'],e['root'],e['base'],e['seed'])
 e=bad_guard(h,h.cmp('ne',contribution,h.c(0)),{**e,'floor':floor,'contribution':contribution})
 accumulated=h.call('typed_autograd217_accumulate',e['s'],e['base'],e['contribution']);e=bad_guard(h,ok(h,accumulated),e)
 h.call('finish_command',e['s'],e['floor']);error=h.call('getw',e['s'],h.c(0));e=bad_guard(h,h.cmp('eq',error,h.c(0)),e)
 h.ret(h.c(1));h.finish(error=9)

def generate_public():
 # Exact original publish rotation is retained: reacquiring a private Tensor
 # invalidates a previously released public handle, while multiple live
 # public acquisitions are counted by the original protocol function.
 h=H('typed_autograd217_public_valid',[('s','mutbuf'),('node','u64')]);e=h.e
 h.ret(h.call('typed_autograd217_gradient_valid',e['s'],e['node'],h.c(0)));h.finish(False)
 derive('retained_publish_original','typed_autograd217_retained_publish',[( '"function":"valid"','"function":"typed_autograd217_public_valid"')])
 derive('publish_tensor','typed_autograd217_publish',[( '"function":"valid"','"function":"typed_autograd217_public_valid"'),('"function":"retained_publish_original"','"function":"typed_autograd217_retained_publish"')])
 h=H('typed_autograd217_grad_get',[('s','mutbuf'),('leaf','u64')]);e=h.e
 e=bad_guard(h,ok(h,h.call('u1542_rankn_adview_base_valid',e['s'],e['leaf'])),e)
 p=h.call('dptr',e['s'],e['leaf']);g=h.field(e['s'],p,384)
 h.branch(h.cmp('eq',g,h.c(0)),'empty',{},'bound',{'s':e['s'],'g':g})
 h.block('empty',[]);h.ret(h.c(0));e=h.block('bound',[('s','mutbuf'),('g','u64')])
 p=h.call('dptr',e['s'],e['g']);count=h.call('native_softmin_protocol_public_count',h.field(e['s'],p,200))
 h.branch(h.cmp('eq',count,h.c(0)),'publish',e,'retain',e)
 e=h.block('publish',[('s','mutbuf'),('g','u64')]);h.ret(h.call('typed_autograd217_publish',e['s'],e['g']))
 e=h.block('retain',[('s','mutbuf'),('g','u64')]);h.ret(h.call('native_softmin_protocol_public_acquire',e['s'],e['g'],h.c(1)));h.finish(error=9)
 h=H('typed_autograd217_grad_clear',[('s','mutbuf'),('leaf','u64')]);e=h.e
 e=bad_guard(h,ok(h,h.call('u1542_rankn_adview_base_valid',e['s'],e['leaf'])),e)
 e=bad_guard(h,ok(h,h.call('gradient_unbind',e['s'],e['leaf'])),e)
 e=bad_guard(h,ok(h,h.call('graph_collect',e['s'])),e);h.ret(h.c(1));h.finish(error=9)
 derive('u1555_rankn_typed_view_vjp_emit_response','typed_autograd217_emit_response',[( '"value":212','"value":217')])
 h=H('typed_autograd217_command',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('floor','u64')]);e=h.e
 space=h.call('rankn_response_space',e['s'],e['o'],e['at'],h.c(0))
 e=h.guard(ok(h,space),e,failed='failed',failargs={k:e[k]for k in ('s','o','at')})
 values={off:h.call('getr',e['r'],h.add(e['rec'],h.c(off)))for off in [8,16,24,32,40,48,56]}
 version=values[8];action=values[16];handle=values[24];seedhandle=values[32]
 reserved=h.emit('bit.or',h.emit('bit.or',values[40],values[48]),values[56])
 form=h.both(h.cmp('eq',version,h.c(1)),h.cmp('ge',action,h.c(1)),h.cmp('le',action,h.c(3)),h.cmp('eq',reserved,h.c(0)))
 e=h.guard(form,{'s':e['s'],'o':e['o'],'at':e['at'],'action':action,'handle':handle,'seedhandle':seedhandle},failed='format',failargs={k:e[k]for k in ('s','o','at')})
 isback=h.cmp('eq',e['action'],h.c(1));seedok=h.either(isback,h.cmp('eq',e['seedhandle'],h.c(0)))
 e=h.guard(seedok,e,failed='format',failargs={k:e[k]for k in ('s','o','at')})
 node=h.call('u1542_rankn_adview_lookup',e['s'],e['handle'])
 e=h.guard(h.cmp('ne',node,h.c(0)),{**e,'node':node},failed='failed',failargs={k:e[k]for k in ('s','o','at')})
 h.branch(h.cmp('eq',e['action'],h.c(1)),'backward',e,'manage',e);a=[(k,t)for k,(v,t)in e.items()]
 e=h.block('backward',a);seed=h.call('u1555_rankn_lookup',e['s'],e['seedhandle'])
 e=h.guard(h.cmp('ne',seed,h.c(0)),{**e,'seed':seed},failed='failed',failargs={k:e[k]for k in ('s','o','at')})
 result=h.call('typed_autograd217_backward',e['s'],e['node'],e['seed']);h.jump('emit',{'s':e['s'],'o':e['o'],'at':e['at'],'result':result})
 e=h.block('manage',a);h.branch(h.cmp('eq',e['action'],h.c(2)),'get',e,'clear',e)
 e=h.block('get',a);result=h.call('typed_autograd217_grad_get',e['s'],e['node']);h.jump('emit',{'s':e['s'],'o':e['o'],'at':e['at'],'result':result})
 e=h.block('clear',a);result=h.call('typed_autograd217_grad_clear',e['s'],e['node']);h.jump('emit',{'s':e['s'],'o':e['o'],'at':e['at'],'result':result})
 e=h.block('format',[('s','mutbuf'),('o','mutbuf'),('at','u64')]);h.call('terror',e['s'],h.c(7));h.jump('failed',e)
 e=h.block('failed',[('s','mutbuf'),('o','mutbuf'),('at','u64')]);h.jump('emit',{**e,'result':h.c(0)})
 e=h.block('emit',[('s','mutbuf'),('o','mutbuf'),('at','u64'),('result','u64')]);h.ret(h.call('typed_autograd217_emit_response',e['s'],e['o'],e['at'],e['result'],h.c(0)));h.finish(False)
 derive('command','typed_autograd217_previous_command')
 h=H('command',[('r','readbuf'),('o','mutbuf'),('s','mutbuf'),('rec','u64'),('at','u64'),('floor','u64')]);e=h.e
 opcode=h.call('getr',e['r'],e['rec']);h.branch(h.cmp('eq',opcode,h.c(217)),'typed',e,'previous',e)
 e=h.block('typed',h.args);h.ret(h.call('typed_autograd217_command',*e.values()))
 e=h.block('previous',h.args);h.ret(h.call('typed_autograd217_previous_command',*e.values()))
 CHANGED[h.name]=h.finish(False);del NEW[h.name]

def main():
 generate_validators();generate_audit_route();generate_engine();generate_public()
 out=text
 for name,body in CHANGED.items():
  assert out.count(OLD[name])==1
  out=out.replace(OLD[name],body,1)
 out+=''.join(NEW.values())
 final={m[1]:m[0]for m in re.finditer(r'^fn ([^(]+)\(.*?^end\n',out,re.M|re.S)}
 assert len(final)==2019+len(NEW)
 assert all(final[n]==b for n,b in OLD.items()if n not in CHANGED)
 inv=out
 suffix=''.join(NEW.values());assert inv.endswith(suffix);inv=inv[:-len(suffix)]
 for name,body in reversed(list(CHANGED.items())):
  assert inv.count(body)==1;inv=inv.replace(body,OLD[name],1)
 assert inv==text
 dest=ROOT/'generated';dest.mkdir(exist_ok=True)
 for name,body in {**NEW,**CHANGED}.items():(dest/(name+'.hepta')).write_text(body)
 (ROOT/'candidate217.hepta').write_text(out)
 report={'schema':'heptatorch.typed-autograd217.whole-derivation.v1','parent':pin(raw),'candidate':pin(out),'parent_functions':2019,'candidate_functions':len(final),'changed':[{ 'name':n,'before':OLD[n],'after':b,'before_pin':pin(OLD[n]),'after_pin':pin(b)}for n,b in CHANGED.items()],'added':[{ 'name':n,'text':b,**pin(b)}for n,b in NEW.items()],'derived_complete_functions':DERIVED,'unchanged_functions':[{'name':n,**pin(b)}for n,b in OLD.items()if n not in CHANGED],'whole_inverse':True,'native_execution':None,'SOURCE_execution':None}
 (ROOT/'whole-derivation.json').write_text(js(report))
 print(js({'parent':report['parent'],'candidate':report['candidate'],'changed':list(CHANGED),'added':list(NEW),'unchanged':2019-len(CHANGED),'functions':len(final)}),end='')

if __name__=='__main__':main()
