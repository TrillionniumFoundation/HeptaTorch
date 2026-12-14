#!/usr/bin/env python3
"""Build an inactive rank-N Half/BF16 view-of-leaf source successor of exact1524."""
from pathlib import Path
import hashlib,json,re

HERE=Path(__file__).resolve().parent
PARENT=HERE/'parent1524.hepta'
PARENT_SHA='9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807'
raw=PARENT.read_bytes()
assert len(raw)==4991576 and hashlib.sha256(raw).hexdigest()==PARENT_SHA
text=raw.decode()
matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',text,re.M|re.S))
assert len(matches)==1524 and len({m[1]for m in matches})==1524
before={m[1]:m[0]for m in matches}
added={};changed={};derivations=[]

def pin(t):
 b=t.encode()if isinstance(t,str)else t
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

def derive(name,source,edits,new=False):
 old=before[source];out=old
 for label,a,b in edits:
  assert out.count(a)==1,(name,label,out.count(a));out=out.replace(a,b,1)
 recovered=out
 for label,a,b in reversed(edits):
  assert recovered.count(b)==1,(name,label,'inverse',recovered.count(b));recovered=recovered.replace(b,a,1)
 assert recovered==old
 (added if new else changed)[name]=out
 derivations.append(dict(name=name,source=source,before=dict(pin(old),text=old),after=dict(pin(out),text=out),edits=[dict(label=l,before=a,after=b)for l,a,b in edits],whole_inverse=True))
 return out

class Fn:
 def __init__(self,name,types):
  self.name=name;self.counter=0;self.labels=0;self.types={};self.bad_types=None
  self.args=[self.var(t)for t in types]
  signature=','.join(v+':'+self.types[v]for v in self.args)
  self.lines=[f'fn {name}({signature}) -> (u64) effects(read,write,trap) entry(start)',f'block start({signature})']
 def var(self,t):
  v='av'+str(self.counter);self.counter+=1;self.types[v]=t;return v
 def val(self,t,expr):
  v=self.var(t);self.lines.append(f'  {v}:{t} = {expr}');return v
 def c(self,n):return self.val('u64','const() '+json.dumps({'value':n},separators=(',',':')))
 def call(self,name,*args):return self.val('u64','call('+','.join(args)+') '+json.dumps({'function':name},separators=(',',':')))
 def op(self,name,a,b,t='u64'):return self.val(t,name+'('+a+','+b+')')
 def cmp(self,name,a,b):return self.op('compare.'+name,a,b,'bool')
 def all(self,values):
  assert values
  v=values[0]
  for x in values[1:]:v=self.op('bool.and',v,x,'bool')
  return v
 def any(self,a,b):return self.op('bool.or',a,b,'bool')
 def word(self,s,p,off):return self.call('getw',s,self.op('int.add.wrap',p,self.c(off)))
 def write(self,s,p,off,v):return self.call('putw',s,self.op('int.add.wrap',p,self.c(off)),v)
 def branch(self,v,left,lv,right,rv):self.lines.append('  branch '+v+' '+left+'('+','.join(lv)+') '+right+'('+','.join(rv)+')')
 def block(self,label,values):
  result=[self.var(self.types[v])for v in values]
  self.lines.append('block '+label+'('+','.join(v+':'+self.types[v]for v in result)+')')
  return result
 def jump(self,label,values):self.lines.append('  jump '+label+'('+','.join(values)+')')
 def guard(self,condition,carry,badargs=()):
  types=[self.types[v]for v in badargs]
  if self.bad_types is None:self.bad_types=types
  assert self.bad_types==types
  label='ok'+str(self.labels);self.labels+=1
  self.branch(condition,label,carry,'bad',badargs)
  return self.block(label,carry)
 def ret(self,v):self.lines.append('  ret('+v+')')
 def zero_fields(self,s,n,p,offsets):
  z=self.c(0);acc=z
  for off in offsets:acc=self.op('bit.or',acc,self.word(s,p,off))
  return self.guard(self.cmp('eq',acc,z),[s,n,p])
 def end(self,error=None):
  if self.bad_types is not None:
   values=[self.var(t)for t in self.bad_types]
   self.lines.append('block bad('+','.join(v+':'+self.types[v]for v in values)+')')
   if error is None:self.ret(self.c(0))
   else:
    assert len(values)==1 and self.types[values[0]]=='mutbuf'
    self.ret(self.call('terror',values[0],self.c(error)))
  self.lines.append('end')
  result='\n'.join(self.lines)+'\n';assert self.name not in added
  added[self.name]=result;return result

# The entire geometry/storage/Version/geometry-hold proof is retained.  Only the
# old extended-descriptor all-AD-zero block is separated from geometry; exact AD
# state is checked below, never erased or temporarily rewritten in the Owner.
geometry=before['rankn_leaf_geometry_valid']
a=geometry.index('block g149(');b=geometry.index('block data(',a)
old_state=geometry[a:b]
head=old_state.splitlines()[0]
new_state=head+'\n  jump data(s_g149,node_g149,p_g149,rank_g149)\n'
derive('rankn_adview_geometry_valid','rankn_leaf_geometry_valid',[
 ('unique_definition_name','fn rankn_leaf_geometry_valid(','fn rankn_adview_geometry_valid('),
 ('separate_complete_AD_state_from_unchanged_geometry',old_state,new_state)],new=True)

# Shared admission: extended rank5..64, public Half/BF16, true requires_grad,
# exact own root, live Version and nonzero incarnation.  No gradient tensors.
f=Fn('rankn_adview_header_valid',['mutbuf','u64']);s,n=f.args
v=f.call('rankn_adview_geometry_valid',s,n);s,n=f.guard(f.cmp('eq',v,f.c(1)),[s,n])
p=f.call('dptr',s,n);rank=f.call('getw',s,p);dtype=f.word(s,p,576)
ok=f.all([f.cmp('gt',rank,f.c(4)),f.any(f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6))),f.cmp('eq',f.word(s,p,32),f.c(1)),f.cmp('eq',f.word(s,p,64),n),f.cmp('gt',f.word(s,p,320),f.c(0))])
s,n,p=f.guard(ok,[s,n,p]);row=f.call('so_version_live',s,f.word(s,p,224))
f.ret(f.val('u64','select('+f.cmp('ne',row,f.c(0))+','+f.c(1)+','+f.c(0)+')'));f.end()

strict_zero=[24,40,48,56,72,80,88,160,168,176,184,208,248,256,264,272,280,288,296,312,328,344,352,360,368,376,384,392,400,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664]

# This internal predicate permits only original graph-GC queue state and the
# existing +616 audit accumulator.  Stable public admission separately checks
# that all live leaf-view edges and ViewInfo holds are present one-for-one.
f=Fn('rankn_adview_base_valid',['mutbuf','u64']);s,n=f.args
v=f.call('rankn_adview_header_valid',s,n);s,n=f.guard(f.cmp('eq',v,f.c(1)),[s,n]);p=f.call('dptr',s,n)
s,n,p=f.zero_fields(s,n,p,[x for x in strict_zero if x not in {88,208,424,432,600,616}])
edges=f.word(s,p,88);private=f.word(s,p,208);views=f.word(s,p,600);count=f.call('getw',s,f.c(8));qnext=f.word(s,p,424);queued=f.word(s,p,432);scratch=f.word(s,p,616)
ok=f.all([f.cmp('lt',views,count),f.cmp('le',edges,views),f.cmp('eq',private,f.op('int.add.wrap',edges,views)),f.cmp('lt',scratch,count),f.cmp('lt',qnext,count),f.cmp('le',queued,f.c(1)),f.any(f.cmp('ne',queued,f.c(0)),f.cmp('eq',qnext,f.c(0)))])
f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'));f.end()

f=Fn('rankn_adview_view_valid',['mutbuf','u64']);s,n=f.args
v=f.call('rankn_adview_header_valid',s,n);s,n=f.guard(f.cmp('eq',v,f.c(1)),[s,n]);p=f.call('dptr',s,n)
s,n,p=f.zero_fields(s,n,p,[x for x in strict_zero if x not in {40,48,72,408,640,648,656,664}])
base=f.word(s,p,48)
ok=f.all([f.cmp('eq',f.word(s,p,40),f.c(44)),f.cmp('eq',f.word(s,p,72),f.c(1)),f.cmp('eq',f.word(s,p,408),f.c(1)),f.cmp('eq',f.word(s,p,664),f.c(1)),f.cmp('eq',f.word(s,p,640),base),f.cmp('ne',base,n)])
s,n,p,base=f.guard(ok,[s,n,p,base]);valid=f.call('rankn_adview_base_valid',s,base)
s,n,p,base=f.guard(f.cmp('eq',valid,f.c(1)),[s,n,p,base]);bp=f.call('dptr',s,base);binc=f.word(s,bp,320)
ok=f.all([f.cmp('eq',f.word(s,p,648),binc),f.cmp('lt',binc,f.word(s,p,320)),f.cmp('eq',f.word(s,p,576),f.word(s,bp,576)),f.cmp('eq',f.word(s,p,216),f.word(s,bp,216)),f.cmp('eq',f.word(s,p,224),f.word(s,bp,224)),f.cmp('gt',f.word(s,bp,600),f.c(0)),f.cmp('le',f.word(s,p,656),f.call('tversion',s,n))])
f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'));f.end()

f=Fn('rankn_adview_descriptor_valid',['mutbuf','u64']);s,n=f.args
v=f.call('rankn_adview_header_valid',s,n);s,n=f.guard(f.cmp('eq',v,f.c(1)),[s,n]);p=f.call('dptr',s,n)
f.branch(f.cmp('eq',f.word(s,p,40),f.c(0)),'base',[s,n],'view',[s,n])
s,n=f.block('base',[s,n]);f.ret(f.call('rankn_adview_base_valid',s,n))
s,n=f.block('view',[s,n]);f.ret(f.call('rankn_adview_view_valid',s,n));f.end()

f=Fn('rankn_adview_public_state_valid',['mutbuf','u64']);s,n=f.args
valid=f.call('rankn_adview_descriptor_valid',s,n);s,n=f.guard(f.cmp('eq',valid,f.c(1)),[s,n]);p=f.call('dptr',s,n)
isbase=f.cmp('eq',f.word(s,p,40),f.c(0));base=f.val('u64','select('+isbase+','+n+','+f.word(s,p,48)+')');bp=f.call('dptr',s,base)
ok=f.all([f.cmp('eq',f.word(s,bp,88),f.word(s,bp,600)),f.cmp('eq',f.word(s,bp,424),f.c(0)),f.cmp('eq',f.word(s,bp,432),f.c(0)),f.cmp('eq',f.word(s,p,424),f.c(0)),f.cmp('eq',f.word(s,p,432),f.c(0))])
f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'));f.end()

def either(name,old,new):
 f=Fn(name,['mutbuf','u64']);s,n=f.args;v=f.call(old,s,n);f.branch(f.cmp('eq',v,f.c(1)),'accepted',[],'new_domain',[s,n])
 f.block('accepted',[]);f.ret(f.c(1));s,n=f.block('new_domain',[s,n]);f.ret(f.call(new,s,n));f.end()
either('rankn_adview_admit','rankn_leaf_descriptor_valid','rankn_adview_public_state_valid')
either('rankn_adview_or_original_descriptor_valid','rankn_leaf_or_original_descriptor_valid','rankn_adview_descriptor_valid')

# Only the two existing ViewInfo base calls use this extended private access.
# The global private_tensor API, low-rank semantics and leaf164 body stay exact.
f=Fn('rankn_adview_private_base',['mutbuf','u64','u64']);s,n,inc=f.args
p=f.call('rankn_previous_private_tensor',s,n,inc);s,n,inc,p=f.guard(f.cmp('ne',p,f.c(0)),[s,n,inc,p])
f.branch(f.cmp('gt',f.call('getw',s,p),f.c(4)),'extended',[s,n,p],'previous',[s,n,inc])
s,n,inc=f.block('previous',[s,n,inc]);f.ret(f.call('private_tensor',s,n,inc))
s,n,p=f.block('extended',[s,n,p]);v=f.call('rankn_adview_base_valid',s,n);p,=f.guard(f.cmp('eq',v,f.c(1)),[p]);f.ret(p);f.end()

# A view-of-leaf has a fixed AsStridedBackward recipe and fixed base edge.
# Under no_grad only the shared Version changes.  Refresh validates that exact
# graph before updating the lazy attribute-version marker; it does not invent
# an accumulator, replace the base edge or claim typed numerical backward.
f=Fn('rankn_adview_refresh',['mutbuf','u64']);s,n=f.args
v=f.call('rankn_adview_public_state_valid',s,n);s,n=f.guard(f.cmp('eq',v,f.c(1)),[s,n],[s]);p=f.call('dptr',s,n)
f.branch(f.cmp('eq',f.word(s,p,664),f.c(1)),'view',[s,n,p],'base',[])
f.block('base',[]);f.ret(f.c(1));s,n,p=f.block('view',[s,n,p]);f.write(s,p,656,f.call('tversion',s,n));f.ret(f.c(1));f.end(error=9)

derive('rankn_adview_lookup','rankn_leaf_lookup',[
 ('unique_definition_name','fn rankn_leaf_lookup(','fn rankn_adview_lookup('),
 ('strict_public_state_and_lazy_view_refresh','"function":"rankn_leaf_descriptor_valid"','"function":"rankn_adview_refresh"')],new=True)

derive('rankn_adview_alias_from_wire','rankn_leaf_alias_from_wire',[
 ('unique_definition_name','fn rankn_leaf_alias_from_wire(','fn rankn_adview_alias_from_wire('),
 ('only_strict_half_bfloat_leaf_or_view_sources','"function":"rankn_leaf_descriptor_valid"','"function":"rankn_adview_public_state_valid"'),
 ('explicit_extended_output_rank','  v21:bool = compare.le(rank_g19,v20)\n','  av_rank_max:bool = compare.le(rank_g19,v20)\n  av_rank_four:u64 = const() {"value":4}\n  av_rank_min:bool = compare.gt(rank_g19,av_rank_four)\n  v21:bool = bool.and(av_rank_min,av_rank_max)\n')],new=True)

f=Fn('rankn_adview_create',['readbuf','mutbuf','u64','u64','u64']);r,s,goff,glen,base=f.args
v=f.call('rankn_adview_base_valid',s,base);r,s,goff,glen,base=f.guard(f.cmp('eq',v,f.c(1)),[r,s,goff,glen,base],[s])
zero=f.c(0);node=f.call('rankn_adview_alias_from_wire',r,s,goff,glen,zero,zero,base)
ok=f.all([f.cmp('ne',node,zero),f.cmp('eq',f.call('getw',s,zero),zero)]);s,node,base=f.guard(ok,[s,node,base],[s])
retained=f.call('to_view_root_retain',s,node,base);s,node,base=f.guard(f.cmp('eq',retained,f.c(1)),[s,node,base],[s])
p=f.call('dptr',s,node);f.write(s,p,32,f.c(1));recorded=f.call('record',s,node,f.c(44),base,f.c(0))
s,node=f.guard(f.cmp('ne',recorded,f.c(0)),[s,node],[s]);valid=f.call('rankn_adview_public_state_valid',s,node)
node,=f.guard(f.cmp('eq',valid,f.c(1)),[node],[s]);f.ret(node);f.end(error=7)

f=Fn('rankn_adview_dispatch_create',['readbuf','mutbuf','u64','u64','u64','u64']);r,s,goff,glen,node,action=f.args
f.branch(f.cmp('eq',action,f.c(1)),'view',[r,s,goff,glen,node],'detached',[r,s,goff,glen,node])
r,s,goff,glen,node=f.block('view',[r,s,goff,glen,node]);f.ret(f.call('rankn_adview_create',r,s,goff,glen,node))
r,s,goff,glen,node=f.block('detached',[r,s,goff,glen,node]);zero=f.c(0);f.ret(f.call('rankn_adview_alias_from_wire',r,s,goff,glen,zero,zero,node));f.end()

derive('rankn_adview_drop_tensor','rankn_leaf_drop_tensor',[
 ('unique_definition_name','fn rankn_leaf_drop_tensor(','fn rankn_adview_drop_tensor('),
 ('strict_managed_lookup','"function":"rankn_leaf_lookup"','"function":"rankn_adview_lookup"')],new=True)
derive('rankn_adview_emit_response','rankn_leaf_emit_response',[
 ('unique_definition_name','fn rankn_leaf_emit_response(','fn rankn_adview_emit_response('),
 ('separate_wire165','{"value":164}','{"value":165}')],new=True)

# Action1 creates a differentiable as_strided view; action5 creates an explicit
# detached alias.  Query/read/drop retain the original payload/layout/release
# machinery, but enter only the new managed domain.  Wire164 is not rewritten.
command=before['rankn_leaf_command']
command_edits=[('unique_definition_name','fn rankn_leaf_command(','fn rankn_adview_command(')]
for old_name,new_name in [('rankn_leaf_lookup','rankn_adview_lookup'),('rankn_leaf_drop_tensor','rankn_adview_drop_tensor'),('rankn_leaf_emit_response','rankn_adview_emit_response')]:
 for i,line in enumerate(command.splitlines(keepends=True)):
  needle='"function":"'+old_name+'"'
  if needle in line:command_edits.append((old_name+'_call_'+str(i),line,line.replace(needle,'"function":"'+new_name+'"')))
old_class='''  cfive:u64 = const() {"value":5}
  calias:bool = compare.eq(caction,cfive)
  branch calias alias_range(cr,co,cs,cat,cfloor,chandle,cw4,cw5) generic(co,cs,cat,caction,chandle,cw4,cw5)
'''
new_class='''  cfive:u64 = const() {"value":5}
  calias:bool = compare.eq(caction,cfive)
  cone:u64 = const() {"value":1}
  cview:bool = compare.eq(caction,cone)
  ccreate:bool = bool.or(calias,cview)
  branch ccreate alias_range(cr,co,cs,cat,cfloor,chandle,cw4,cw5,caction) generic(co,cs,cat,caction,chandle,cw4,cw5)
'''
command_edits.append(('both_explicit_creation_actions',old_class,new_class))
command_edits.append(('non_creation_actions_use_strict_lookup','  branch greserved choose(go,gs,gat,gaction,ghandle) bad(gs,go,gat)\n','  branch greserved lookup(go,gs,gat,gaction,ghandle) bad(gs,go,gat)\n'))
start=command.index('block choose(');end=command.index('block lookup(',start)
# A unique adjacent boundary makes the whole-block removal mechanically invertible.
removed=command[start:end]+'block lookup('
command_edits.append(('remove_old_enable_action_only',removed,'block lookup('))
for label,a,b in [
 ('carry_action_to_range','block alias_range(alr:readbuf,alo:mutbuf,als:mutbuf,alat:u64,alfloor:u64,alhandle:u64,algoff:u64,alglen:u64)','block alias_range(alr:readbuf,alo:mutbuf,als:mutbuf,alat:u64,alfloor:u64,alhandle:u64,algoff:u64,alglen:u64,alaction:u64)'),
 ('carry_action_to_lookup','alias_lookup(alr,alo,als,alat,alhandle,algoff,alglen)','alias_lookup(alr,alo,als,alat,alhandle,algoff,alglen,alaction)'),
 ('lookup_action_parameter','block alias_lookup(allr:readbuf,allo:mutbuf,alls:mutbuf,allat:u64,allhandle:u64,allgoff:u64,allglen:u64)','block alias_lookup(allr:readbuf,allo:mutbuf,alls:mutbuf,allat:u64,allhandle:u64,allgoff:u64,allglen:u64,allaction:u64)'),
 ('carry_action_to_creation','alias_create(allr,allo,alls,allat,allnode,allgoff,allglen)','alias_create(allr,allo,alls,allat,allnode,allgoff,allglen,allaction)'),
 ('creation_action_parameter','block alias_create(acr:readbuf,aco:mutbuf,acs:mutbuf,acat:u64,acnode:u64,acgoff:u64,acglen:u64)','block alias_create(acr:readbuf,aco:mutbuf,acs:mutbuf,acat:u64,acnode:u64,acgoff:u64,acglen:u64,acaction:u64)'),
 ('actual_view_or_detached_constructor','  acnew:u64 = call(acr,acs,acgoff,acglen,aczero,aczero,acnode) {"function":"rankn_leaf_alias_from_wire"}\n','  acnew:u64 = call(acr,acs,acgoff,acglen,acnode,acaction) {"function":"rankn_adview_dispatch_create"}\n')]:command_edits.append((label,a,b))
# Remove the complete old enable block before rewriting remaining call sites;
# a removed call site must not also appear as an independent replacement.
removal=next(e for e in command_edits if e[0]=='remove_old_enable_action_only')
command_edits=[command_edits[0],removal]+[e for e in command_edits[1:]if e!=removal and not(e[1]in removal[1])]
derive('rankn_adview_command','rankn_leaf_command',command_edits,new=True)

# Preserve every original function in place except these explicit exact call
# sites.  Old leaf/noAD predicates themselves and all HIA numerical loops stay
# byte-for-byte; graph_audit, gradient_audit, history and edge release stay exact.
for name,mapping in [
 ('rankn_fill_lookup',{'rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid'}),
 ('rankn_fill_admit',{'rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid','rankn_leaf_descriptor_valid':'rankn_adview_admit'}),
 ('so_audit',{'rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid'}),
 ('rankn_geometry_hold_valid',{'rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid'}),
 ('retained_row_release_original',{'rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid'}),
 ('half_dtype_audit',{'rankn_leaf_descriptor_valid':'rankn_adview_admit','rankn_leaf_or_original_descriptor_valid':'rankn_adview_or_original_descriptor_valid'}),
 ('scalar_previous_dtype_audit',{'rankn_leaf_descriptor_valid':'rankn_adview_admit'}),
 ('to_view_base_node',{'private_tensor':'rankn_adview_private_base'}),
 ('to_view_base_release',{'private_tensor':'rankn_adview_private_base'}),
]:
 edits=[('explicit_'+a+'_call','"function":"'+a+'"','"function":"'+b+'"')for a,b in mapping.items()]
 derive(name,name,edits)

derive('rankn_adview_previous_command','command',[
 ('whole_original_dispatcher_alias','fn command(','fn rankn_adview_previous_command(')],new=True)
derive('command','command',[
 ('new_unique_opcode_only','{"value":164}','{"value":165}'),
 ('selected_entry_only','"function":"rankn_leaf_command"','"function":"rankn_adview_command"'),
 ('whole_original_fallback','"function":"rankn_leaf_previous_command"','"function":"rankn_adview_previous_command"')])

candidate=text
for name,value in changed.items():
 assert candidate.count(before[name])==1
 candidate=candidate.replace(before[name],value,1)
suffix='\n'+'\n'.join(added.values())
candidate+=suffix
recovered=candidate[:-len(suffix)]
for name,value in changed.items():
 assert recovered.count(value)==1
 recovered=recovered.replace(value,before[name],1)
assert recovered==text
all_matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',candidate,re.M|re.S))
all_functions={m[1]:m[0]for m in all_matches}
assert len(all_matches)==len(all_functions)==1524+len(added)
assert list(all_functions)[:1524]==list(before)
assert all(all_functions[n]==b for n,b in before.items()if n not in changed)
assert not(set(added)&set(before))
calls=lambda bodies:{n for t in bodies.values()for n in re.findall(r'"function":"([^"]+)"',t)}
assert calls(all_functions)-set(all_functions)==calls(before)-set(before)
assert all(n in all_functions or n in calls(before)-set(before) for t in added.values()for n in re.findall(r'"function":"([^"]+)"',t))

if __name__=='__main__':
 out=HERE/'source-draft-v1';out.mkdir(exist_ok=True)
 def write(name,b):
  p=out/name
  with p.open('xb')as f:f.write(b)
 def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 write('aggregate.hepta',candidate.encode())
 for name,value in added.items():write(name+'.hepta',value.encode())
 for name,value in changed.items():
  write(name+'.before.hepta',before[name].encode());write(name+'.after.hepta',value.encode())
 write('whole-derivation.json',js(dict(parent=dict(pin(raw),git_actual='ccf031b134cc5b66195447b4f620e55ffbb65070'),candidate=pin(candidate),functions=len(all_functions),changed_originals=list(changed),unchanged_original_functions=1524-len(changed),added_functions=list(added),whole_parent_inverse=True,derivations=derivations)))
 write('scope.json',js(dict(status='INACTIVE_SOURCE_DRAFT_NOT_PARSED_OR_EXECUTED',wire=165,version=1,dtypes=['Half','BFloat16'],base_rank=[5,64],view_rank=[5,64],base='strict ordinary requires_grad leaf; no retained gradient or non-leaf history',view='real op44 edge to exact live leaf plus original ViewInfo base hold; shared Storage and Version, own rank-N geometry hold',actions={'1':'as_strided differentiable view of leaf','2':'query with lazy attr-version refresh','3':'read logical bytes','4':'release public Tensor','5':'detached as_strided alias with no graph or base hold'},mutation='unchanged opcode163; grad-enabled leaf/view fill refused before mutation; no_grad fill shares Version and preserves op44/base edge',not_implemented=['typed numerical backward','view of non-leaf or nested differentiable view','view creation under no_grad','retained .grad or hook behavior'],unchanged_implementation=['wire164 strictleaf and its complete validators','all HIA fill loops and scalar conversion','dtype_backward_admit','gradient_audit','graph_audit','graph edge retain/release','original ViewInfo retain/release except private-base access routing'],root_source_parent_qualification_transferred=False,reference_cases=[36,37,38,39],reference_job='1a2717a1c2e-10ced-151e2',reference_reexecuted=False)))
 print(json.dumps(dict(candidate=pin(candidate),functions=len(all_functions),changed=len(changed),added=len(added),unchanged=1524-len(changed),output=str(out)),sort_keys=True))

