#!/usr/bin/env python3
"""Emit normal low-rank Half/BFloat16 clone chains and leaf/retained gradients.

The entire combined2806 parent is reversible. Python generates and admits HIA;
all Tensor arithmetic, graph transitions and ownership execute in native HIA.
"""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT_SHA='5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e'
PARENT_BYTES=9324076
PARENT_COUNT=2806
PREFIX='halfclone2806_'
HERE=Path(__file__).resolve().parent
WRAPPED=('halfad2774_leaf_valid','typed_clone','gradient_assign','backward_execute','scalar_previous_dtype_audit','u1542_rankn_adview_admit','tensor_row_release','dtype_original_graph_node_release','command_argument')
LEAF_ZERO=(24,160,168,176,184,248,256,264,272,288,344,352,368,376,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664,40,48,56,72,80,280,296,328,360,384,392)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load_dsl():
 p=HERE/'basis-hia-dsl.py';raw=p.read_bytes()
 need(pin(raw)==dict(bytes=50301,sha256='22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'),'whole original HIA emitter')
 spec=importlib.util.spec_from_file_location('halfclone2806_hia_dsl',p);d=importlib.util.module_from_spec(spec);sys.modules[spec.name]=d;spec.loader.exec_module(d);d.PREFIX=PREFIX;return d
def generate(raw):
 need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA),'whole combined2806 parent')
 text=raw.decode();matches=list(re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',text,re.M));old={m[1]:m[0] for m in matches}
 need(len(matches)==len(old)==PARENT_COUNT and PREFIX not in text,'exact parent function population')
 d=load_dsl();F=d.Function;args=d.args;result=d.result;error=d.error
 replacements={};helpers=[];inverse=[]
 def add(f):helpers.append(f.done())
 def allof(f,*xs):
  v=xs[0]
  for x in xs[1:]:v=f.op('bool.and',v,x)
  return v
 def altered(name,suffix,calls=None,edits=()):
  before=old[name];after=before;steps=[]
  for a,b in [('fn '+name+'(','fn '+PREFIX+suffix+'(')]+[( '"function":"'+a+'"','"function":"'+b+'"') for a,b in (calls or {}).items()]+list(edits):
   n=after.count(a);need(n>0 and a!=b and b not in after,'exact reversible HIA edit '+name+': '+a)
   after=after.replace(a,b);steps.append(dict(before=a,after=b,count=n))
  recover=after
  for e in reversed(steps):need(recover.count(e['after'])==e['count'],'specialization inverse cardinality');recover=recover.replace(e['after'],e['before'])
  need(recover==before,'entire specialized function recovered')
  inverse.append(dict(original=name,derived=PREFIX+suffix,original_pin=pin(before),derived_pin=pin(after),edits=steps,complete_original_inverse=True));return after
 def wrapper_select(name,tail,kind):
  f=F('route_'+name,args('s','node',*tail));f.name=name;vals=f.start;s,node=vals[:2]
  yes=f.own('selected',s,node);f.branch(f.op('compare.eq',yes,f.const(1)),'native',vals,'legacy',vals)
  vals=f.block('native',args('s','node',*tail));f.ret(f.own(kind,*vals))
  vals=f.block('legacy',args('s','node',*tail));f.ret(f.call(PREFIX+'previous_'+name,*vals));replacements[name]=f.done()
 # Selection reads only bounded, live low-rank floating descriptors. It is not
 # admission: every selected operation still executes the complete validator.
 f=F('selected',args('s','node'));s,node=f.start;end=f.call('getw',s,f.const(8))
 f.branch(allof(f,f.op('compare.gt',node,f.const(0)),f.op('compare.lt',node,end)),'inspect',[s,node],'no',[])
 s,node=f.block('inspect',args('s','node'));p=f.call('dptr',s,node);dtype=f.load(s,p,576)
 good=allof(f,f.op('compare.le',f.load(s,p),f.const(4)),f.op('compare.eq',f.load(s,p,304),f.const(1)),f.op('bool.or',f.op('compare.eq',dtype,f.const(5)),f.op('compare.eq',dtype,f.const(6))))
 f.ret(f.choose(good,f.const(1),f.const(0)));result(f,'no',0);add(f)
 # A bound contribution is a real no-AD owned Tensor, with all old leaf fields
 # validated. Calling the complete old leaf predicate avoids admission cycles.
 f=F('gradient_value_valid',args('s','node'));s,node=f.start
 v=f.call(PREFIX+'previous_halfad2774_leaf_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'requires',[s,node],'no',[])
 s,node=f.block('requires',args('s','node'));p=f.call('dptr',s,node)
 f.ret(f.choose(f.op('compare.eq',f.load(s,p,32),f.const(0)),f.const(1),f.const(0)));result(f,'no',0);add(f)
 f=F('binding_valid',args('s','node'));s,node=f.start;p=f.call('dptr',s,node);g=f.load(s,p,384);gen=f.load(s,p,392);flag=f.load(s,p,360)
 f.branch(f.op('compare.eq',g,f.const(0)),'absent',[gen,flag],'private',[s,node,g,gen,flag])
 gen,flag=f.block('absent',args('gen','flag'));f.ret(f.choose(f.op('compare.eq',f.op('bit.or',gen,flag),f.const(0)),f.const(1),f.const(0)))
 s,node,g,gen,flag=f.block('private',args('s','node','g','gen','flag'));p=f.call('rankn_previous_private_tensor',s,g,gen)
 f.branch(allof(f,f.op('compare.ne',p,f.const(0)),f.op('compare.ne',node,g),f.op('compare.eq',flag,f.const(1))),'value',[s,node,g,p],'no',[])
 s,node,g,p=f.block('value',args('s','node','g','p'));v=f.own('gradient_value_valid',s,g);same=f.call('ua2019_gradient_shape_matches',s,node,g)
 good=allof(f,f.op('compare.eq',v,f.const(1)),f.op('compare.eq',same,f.const(1)),f.op('compare.gt',f.load(s,p,400),f.const(0)))
 f.ret(f.choose(good,f.const(1),f.const(0)));result(f,'no',0);add(f)
 f=F('leaf_valid',args('s','node'));f.name='halfad2774_leaf_valid';s,node=f.start;v=f.call('halfad2774_geometry',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'fields',[s,node],'no',[])
 s,node=f.block('fields',args('s','node'));p=f.call('dptr',s,node);acc=f.const(0)
 for off in LEAF_ZERO:
  if off not in (360,384,392):acc=f.op('bit.or',acc,f.load(s,p,off))
 good=allof(f,f.op('compare.eq',acc,f.const(0)),f.op('compare.le',f.load(s,p,312),f.load(s,p,208)))
 f.branch(good,'binding',[s,node],'no',[])
 s,node=f.block('binding',args('s','node'));f.ret(f.own('binding_valid',s,node));result(f,'no',0);replacements['halfad2774_leaf_valid']=f.done()
 # This local clone structure has exactly one strictly older live parent. The
 # full node validator iterates all such edges until a complete legal leaf.
 f=F('clone_structure',args('s','node'));s,node=f.start;v=f.call('halfad2774_geometry',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'fields',[s,node],'no',[])
 s,node=f.block('fields',args('s','node'));p=f.call('dptr',s,node);acc=f.const(0)
 for off in LEAF_ZERO:
  if off not in (40,48,72,360,384,392):acc=f.op('bit.or',acc,f.load(s,p,off))
 for off in (88,232,336,400):acc=f.op('bit.or',acc,f.load(s,p,off))
 parent=f.load(s,p,48)
 good=allof(f,f.op('compare.eq',acc,f.const(0)),f.op('compare.eq',f.load(s,p,40),f.const(17)),f.op('compare.eq',f.load(s,p,32),f.const(1)),f.op('compare.eq',f.load(s,p,72),f.const(1)),f.op('compare.gt',parent,f.const(0)),f.op('compare.lt',parent,node),f.op('compare.le',f.load(s,p,312),f.load(s,p,208)))
 f.branch(good,'parent',[s,node,parent],'no',[])
 s,node,parent=f.block('parent',args('s','node','parent'));v=f.call('halfad2774_geometry',s,parent);same=f.call('ua2019_gradient_shape_matches',s,node,parent);p=f.call('dptr',s,parent)
 good=allof(f,f.op('compare.eq',v,f.const(1)),f.op('compare.eq',same,f.const(1)),f.op('compare.eq',f.load(s,p,32),f.const(1)))
 f.branch(good,'binding',[s,node],'no',[])
 s,node=f.block('binding',args('s','node'));v=f.own('binding_valid',s,node);row=f.call('stridedretain60025_readonly_row',s,node)
 f.branch(allof(f,f.op('compare.eq',v,f.const(1)),f.op('compare.ne',row,f.const(0))),'retained',[s,node,row],'no',[])
 s,node,row=f.block('retained',args('s','node','row'));flag=f.call('so_uget',s,f.at(row,56));p=f.call('dptr',s,node);g=f.load(s,p,384)
 good=allof(f,f.op('compare.le',flag,f.const(1)),f.op('bool.or',f.op('compare.eq',g,f.const(0)),f.op('compare.eq',flag,f.const(1))))
 f.ret(f.choose(good,f.const(1),f.const(0)));result(f,'no',0);add(f)
 f=F('node_valid',args('s','node'));s,node=f.start;f.jump('loop',[s,node])
 s,node=f.block('loop',args('s','node'));v=f.call('halfad2774_leaf_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'yes',[],'clone',[s,node])
 s,node=f.block('clone',args('s','node'));v=f.own('clone_structure',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'parent',[s,node],'no',[])
 s,node=f.block('parent',args('s','node'));p=f.call('dptr',s,node);parent=f.load(s,p,48);f.jump('loop',[s,parent]);result(f,'yes',1);result(f,'no',0);add(f)
 # Preserve the complete F64 audit and all its evolving F64 validator calls.
 f=F('audit_node',args('s','node'));s,node=f.start;v=f.call('f64ad_node_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'yes',[],'half',[s,node]);s,node=f.block('half',args('s','node'));f.ret(f.own('node_valid',s,node));result(f,'yes',1);add(f)
 helpers.append(altered('f64ad_global_dtype_audit','global_dtype_audit',{'f64ad_node_valid':PREFIX+'audit_node'}))
 replacements['scalar_previous_dtype_audit']=old['scalar_previous_dtype_audit'].replace('"function":"f64ad_global_dtype_audit"','"function":"'+PREFIX+'global_dtype_audit"')
 f=F('admit',args('s','node'));f.name='u1542_rankn_adview_admit';s,node=f.start;v=f.own('node_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'yes',[],'legacy',[s,node]);s,node=f.block('legacy',args('s','node'));f.ret(f.call(PREFIX+'previous_u1542_rankn_adview_admit',s,node));result(f,'yes',1);replacements['u1542_rankn_adview_admit']=f.done()
 # Preserve-format clone copies through the whole old typed_clone; record17
 # supplies the true native graph edge and incoming/leaf accumulator counts.
 f=F('clone',args('s','node'));f.name='typed_clone';s,node=f.start;v=f.own('selected',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'requires',[s,node],'legacy',[s,node])
 s,node=f.block('requires',args('s','node'));p=f.call('dptr',s,node)
 f.branch(f.op('compare.eq',f.load(s,p,32),f.const(1)),'validate',[s,node],'legacy',[s,node])
 s,node=f.block('validate',args('s','node'));v=f.own('node_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'copy',[s,node],'bad',[s])
 s,node=f.block('copy',args('s','node'));y=f.call(PREFIX+'previous_typed_clone',s,node)
 f.branch(f.op('compare.ne',y,f.const(0)),'record',[s,node,y],'zero',[])
 s,node,y=f.block('record',args('s','node','y'));p=f.call('dptr',s,y);f.put(s,p,32,f.const(1));f.ret(f.call('record',s,y,f.const(17),node,f.const(0)))
 s,node=f.block('legacy',args('s','node'));f.ret(f.call(PREFIX+'previous_typed_clone',s,node));result(f,'zero',0);error(f,'bad',7);replacements['typed_clone']=f.done()
 helpers.append(altered('f64ad_assign','assign',edits=[
  ('  v25:u64 = call(v20,v22) {"function":"valid"}','  v25:u64 = call(v20,v22) {"function":"'+PREFIX+'gradient_value_valid"}'),
  ('  v62:u64 = const() {"value":4}\n  v63:bool = compare.ne(v61,v62)','  v62:u64 = const() {"value":5}\n  halfclone_not_f16:bool = compare.ne(v61,v62)\n  halfclone_dtype6:u64 = const() {"value":6}\n  halfclone_not_bf16:bool = compare.ne(v61,halfclone_dtype6)\n  v63:bool = bool.and(halfclone_not_f16,halfclone_not_bf16)')]))
 wrapper_select('gradient_assign',('gradient',),'assign')
 helpers.append(altered('f64ad_empty_like','empty_like',edits=[('  v7:u64 = const() {"value":4}','  v7:u64 = call(start_s,start_node) {"function":"tensor_dtype"}')]))
 helpers.append(altered('f64ad_seed','seed',{'f64ad_empty_like':PREFIX+'empty_like'},edits=[
  ('  v12:u64 = const() {"value":4607182418800017408}','  halfclone_dtype:u64 = call(one_s,one_y) {"function":"tensor_dtype"}\n  halfclone_five:u64 = const() {"value":5}\n  halfclone_is_half:bool = compare.eq(halfclone_dtype,halfclone_five)\n  halfclone_one_f16:u64 = const() {"value":15360}\n  halfclone_one_bf16:u64 = const() {"value":16256}\n  v12:u64 = select(halfclone_is_half,halfclone_one_f16,halfclone_one_bf16)'),
  ('  v15:u64 = const() {"value":8}','  v15:u64 = const() {"value":2}')]))
 # Use the exact existing Half/BFloat16 add element and iterator extent for
 # every accumulation. No host numeric answer participates in this kernel.
 f=F('add_into',args('s','result','left','right','bump'));s,y,left,right,bump=f.start;p=f.call('dptr',s,y);n=f.load(s,p,8);inner=f.call('half_mul_inner_extent',s,y,left,right,f.const(0))
 f.jump('loop',[s,y,left,right,bump,n,inner,f.const(0)])
 s,y,left,right,bump,n,inner,i=f.block('loop',args('s','result','left','right','bump','n','inner','i'))
 f.branch(f.op('compare.lt',i,n),'element',[s,y,left,right,bump,n,inner,i],'done',[s,y,bump])
 s,y,left,right,bump,n,inner,i=f.block('element',args('s','result','left','right','bump','n','inner','i'));f.call('half_addsub_element',s,f.const(1),y,left,right,i,inner);f.jump('loop',[s,y,left,right,bump,n,inner,f.op('int.add.wrap',i,f.const(1))])
 s,y,bump=f.block('done',args('s','result','bump'));f.branch(f.op('compare.eq',bump,f.const(1)),'version',[s,y],'yes',[])
 s,y=f.block('version',args('s','result'));f.ret(f.call('bump_version',s,y));result(f,'yes',1);add(f)
 f=F('retained_sum',args('s','node','left','right'));s,node,left,right=f.start;y=f.own('empty_like',s,node)
 f.branch(f.op('compare.ne',y,f.const(0)),'sum',[s,y,left,right],'zero',[])
 s,y,left,right=f.block('sum',args('s','y','left','right'));v=f.own('add_into',s,y,left,right,f.const(0));f.ret(f.choose(f.op('compare.eq',v,f.const(1)),y,f.const(0)));result(f,'zero',0);add(f)
 f=F('accumulate',args('s','node','contribution'));s,node,g=f.start;oldg=f.call('gradient_binding',s,node)
 f.branch(f.op('compare.eq',oldg,f.const(0)),'first',[s,node,g],'existing',[s,node,g,oldg])
 s,node,g=f.block('first',args('s','node','contribution'));f.ret(f.own('assign',s,node,g))
 s,node,g,oldg=f.block('existing',args('s','node','contribution','oldg'));p=f.call('dptr',s,node)
 f.branch(f.op('compare.eq',f.load(s,p,40),f.const(0)),'leaf',[s,node,g,oldg],'retained',[s,node,g,oldg])
 s,node,g,oldg=f.block('retained',args('s','node','contribution','oldg'));y=f.own('retained_sum',s,node,oldg,g)
 f.branch(f.op('compare.ne',y,f.const(0)),'replace',[s,node,y],'zero',[])
 s,node,y=f.block('replace',args('s','node','y'));f.ret(f.own('assign',s,node,y))
 s,node,g,oldg=f.block('leaf',args('s','node','contribution','oldg'));v=f.call('ua2019_gradient_shape_matches',s,node,oldg);b=f.call('version_can_bump',s,oldg,f.const(1))
 f.branch(allof(f,f.op('compare.eq',v,f.const(1)),f.op('compare.eq',b,f.const(1))),'add',[s,oldg,g],'bad',[s])
 s,oldg,g=f.block('add',args('s','oldg','g'));f.ret(f.own('add_into',s,oldg,oldg,g,f.const(1)));result(f,'zero',0);error(f,'bad',9);add(f)
 f=F('step',args('s','node','gradient'));s,node,g=f.start;p=f.call('dptr',s,node);parent=f.load(s,p,48);f.ret(f.own('seed',s,parent,g));add(f)
 f=F('chain_check',args('s','node'));s,node=f.start;f.ret(f.own('node_valid',s,node));add(f)
 # Clone has no saved values. Backward(False) therefore preserves its reusable
 # identity edge; public graph destruction is still performed by normal GC.
 back=altered('f64ad_backward','backward',{'f64ad_node_valid':PREFIX+'node_valid','f64ad_chain_check':PREFIX+'chain_check','f64ad_seed':PREFIX+'seed','f64ad_step':PREFIX+'step','f64ad_accumulate':PREFIX+'accumulate'})
 a=back.index('block release(');b=back.index('block yes()',a);before=back[a:b]
 after='block release(release_s:mutbuf,release_node:u64,release_retain:u64,release_parent:u64,release_nextgrad:u64)\n  jump loop(release_s,release_parent,release_nextgrad,release_retain)\n'
 back=back[:a]+after+back[b:];inverse.append(dict(original=PREFIX+'backward-before-no-saved-specialization',original_pin=pin(back.replace(after,before,1)),derived_pin=pin(back),edits=[dict(before=before,after=after,count=1)],complete_original_inverse=True));helpers.append(back)
 f=F('execute',args('s','node','seed','retain'));s,node,seed,retain=f.start;floor=f.call('getw',s,f.const(8));v=f.own('backward',s,node,seed,retain)
 f.branch(f.op('compare.eq',v,f.const(1)),'finish',[s,floor],'zero',[]);s,floor=f.block('finish',args('s','floor'));f.ret(f.call('finish_command',s,floor));result(f,'zero',0);add(f)
 wrapper_select('backward_execute',('seed','retain'),'execute')
 # A private clone TensorImpl is kept while a genuine younger edge owns it.
 # Final dead clones use the original ordered Tensor/parent teardown.
 f=F('row_release',args('s','node'));f.name='tensor_row_release';s,node=f.start;v=f.own('selected',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'classify',[s,node],'legacy',[s,node])
 s,node=f.block('classify',args('s','node'));p=f.call('dptr',s,node)
 good=allof(f,f.op('compare.eq',f.load(s,p,40),f.const(17)),f.op('compare.eq',f.load(s,p,200),f.const(0)),f.op('compare.gt',f.load(s,p,208),f.const(0)))
 f.branch(good,'validate',[s,node],'legacy',[s,node])
 s,node=f.block('validate',args('s','node'));v=f.own('node_valid',s,node);c=f.call('clonemix2670_previous_stridedchain2414_incoming_valid',s,node)
 f.branch(allof(f,f.op('compare.eq',v,f.const(1)),f.op('compare.eq',c,f.const(1))),'yes',[],'bad',[s])
 s,node=f.block('legacy',args('s','node'));f.ret(f.call(PREFIX+'previous_tensor_row_release',s,node));result(f,'yes',1);error(f,'bad',9);replacements['tensor_row_release']=f.done()
 f=F('graph_release',args('s','node'));f.name='dtype_original_graph_node_release';s,node=f.start;v=f.own('selected',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'classify',[s,node],'legacy',[s,node])
 s,node=f.block('classify',args('s','node'));p=f.call('dptr',s,node)
 good=allof(f,f.op('compare.eq',f.load(s,p,40),f.const(17)),f.op('compare.eq',f.op('bit.or',f.load(s,p,200),f.load(s,p,208)),f.const(0)))
 f.branch(good,'validate',[s,node],'legacy',[s,node]);s,node=f.block('validate',args('s','node'));v=f.own('node_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'ordered',[s,node],'bad',[s]);s,node=f.block('ordered',args('s','node'));f.ret(f.call('tb221_graph_node_release_ordered',s,node))
 s,node=f.block('legacy',args('s','node'));f.ret(f.call(PREFIX+'previous_dtype_original_graph_node_release',s,node));error(f,'bad',9);replacements['dtype_original_graph_node_release']=f.done()
 # Only this real normal public clone entry is admitted. The whole original
 # argument route, including every other opcode/dtype/position, stays intact.
 f=F('argument',args('s','opcode','position','handle'));f.name='command_argument';s,opcode,position,handle=f.start
 match=allof(f,f.op('compare.eq',opcode,f.const(18)),f.op('compare.eq',position,f.const(1)))
 f.branch(match,'lookup',[s,opcode,position,handle],'legacy',[s,opcode,position,handle])
 s,opcode,position,handle=f.block('lookup',args('s','opcode','position','handle'));node=f.call('public_node',s,handle)
 f.branch(f.op('compare.ne',node,f.const(0)),'selected',[s,opcode,position,handle,node],'zero',[])
 s,opcode,position,handle,node=f.block('selected',args('s','opcode','position','handle','node'));v=f.own('selected',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'validate',[s,opcode,position,handle,node],'legacy',[s,opcode,position,handle])
 s,opcode,position,handle,node=f.block('validate',args('s','opcode','position','handle','node'));v=f.own('node_valid',s,node)
 f.branch(f.op('compare.eq',v,f.const(1)),'yes',[node],'legacy',[s,opcode,position,handle])
 node,=f.block('yes',args('node'));f.ret(node)
 s,opcode,position,handle=f.block('legacy',args('s','opcode','position','handle'));f.ret(f.call(PREFIX+'previous_command_argument',s,opcode,position,handle))
 result(f,'zero',0);replacements['command_argument']=f.done()
 need(set(replacements)==set(WRAPPED),'all exact named entry-point changes')
 aliases={PREFIX+'previous_'+n:old[n].replace('fn '+n+'(','fn '+PREFIX+'previous_'+n+'(',1) for n in WRAPPED}
 current=text
 for n,body in replacements.items():need(current.count(old[n])==1,'unique whole original body');current=current.replace(old[n],body)
 suffix=''.join(list(aliases.values())+helpers);current+=suffix;recovered=current[:-len(suffix)]
 for n,body in replacements.items():need(recovered.count(body)==1,'unique wrapper inverse');recovered=recovered.replace(body,old[n])
 need(recovered==text,'every byte of complete combined2806 restored')
 allmatches=list(re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\n[\s\S]*?^end\n',current,re.M));functions={m[1]:m[0] for m in allmatches}
 need(len(functions)==len(allmatches)==PARENT_COUNT+len(aliases)+len(helpers),'exact new unique function census')
 need(current==text[:matches[0].start()]+''.join(m[0] for m in allmatches),'complete aggregate envelope')
 arities={m[1]:0 if not m[2] else len(m[2].split(',')) for m in allmatches};edges={};external={'cg_putw':3,'rng_next':1,'rng_next64':1,'rng_restore':3,'rng_seed':2,'rng_unit32':1,'rng_unit64':1,'round_bf16':1,'round_f16':1}
 def extern(source,names):return {(c,0 if not v else len(v.split(','))) for v,c in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',source) if c not in names}
 need(extern(text,old)==extern(current,functions)==set(external.items()),'same nine external calls');arities.update(external)
 for n,body in functions.items():
  edges[n]=set()
  for values,callee in re.findall(r'= call\(([^\n]*)\) \{"function":"([^"]+)"\}',body):
   need(callee in arities and (0 if not values else len(values.split(',')))==arities[callee],'whole call arity '+n+' -> '+callee)
   if callee in functions:edges[n].add(callee)
 active=set();done=set()
 def visit(n):
  need(n not in active,'acyclic complete native call graph '+n)
  if n in done:return
  active.add(n)
  for c in sorted(edges[n]):visit(c)
  active.remove(n);done.add(n)
 for n in functions:visit(n)
 closures={};forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
 for root in (PREFIX+'selected',PREFIX+'binding_valid',PREFIX+'node_valid','halfad2774_leaf_valid'):
  closure=set()
  def collect(n):
   if n in closure:return
   closure.add(n)
   for c in edges[n]:collect(c)
  collect(root)
  for n in closure:need(not extern(functions[n],functions) and not any(x in functions[n] for x in forbidden),'read-only full admission closure '+n)
  closures[root]=sorted(closure)
 report=dict(schema='heptatorch.lowrank-half-clonead2806.complete-source.v1',status='PASS_COMPLETE_SOURCE_INVERSE',parent=pin(raw),source=pin(current),parent_functions=PARENT_COUNT,functions=len(functions),complete_parent_inverse=True,changed_originals=list(WRAPPED),preserved_original_functions=PARENT_COUNT-len(WRAPPED),complete_original_aliases={n:pin(b) for n,b in aliases.items()},new_helpers=[re.match(r'fn ([^(]+)',x)[1] for x in helpers],helper_readonly_closures=closures,full_call_graph_acyclic=True,all_call_arities_valid=True,unchanged_external_call_signatures=external,whole_function_specializations=inverse,native_built=False,native_executed=False,scope='New lowrank dtype5/6 owned leaf and clone-op17 chains, explicit/implicit seed, leaf and retained gradient accumulation, normal public lifecycle; independent fixedTorch and runtime qualification pending.',reference_qualification_transferred=False)
 return current,report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'actual -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();source,report=generate(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_bytes(source.encode());(a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:report[k] for k in ('status','parent','source','functions','complete_parent_inverse')},sort_keys=True))
if __name__=='__main__':main()
