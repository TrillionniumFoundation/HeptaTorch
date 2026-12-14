#!/usr/bin/env python3
"""Independent wire167 overlap VJP source; no H, Torch, compiler or native run."""
from pathlib import Path
import hashlib,json,re,sys,difflib
from emitter import Fn,added
HERE=Path(__file__).resolve().parent
OLD='rankn_typed_view_vjp_'
NEW='rankn_overlap_view_vjp_'
def pin(x):
 b=x.encode()if isinstance(x,str)else x
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def replace_once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
parent=(HERE/'parent1556.hepta').read_bytes()
assert pin(parent)==dict(bytes=5097111,sha256='447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7',git_blob_sha1='66dbebbfdcc9249ba9813c2ebf12c90fda391f65')
text=parent.decode()
ms=list(re.finditer(r'^fn (\w+)\([^\n]*\n.*?^end\n',text,re.M|re.S))
before={m[1]:m[0]for m in ms};assert len(before)==len(ms)==1556
derivations=[]
def clone(name,new_name,edits):
 original=before[name];current=replace_once(original,'fn '+name+'(','fn '+new_name+'(')
 for a,b in edits:current=replace_once(current,a,b)
 added[new_name]=current
 derivations.append(dict(parent_name=name,new_name=new_name,before=original,after=current,edits=[dict(before='fn '+name+'(',after='fn '+new_name+'(')]+[dict(before=a,after=b)for a,b in edits]))
 return current
# No reduction over a zero-stride axis in this first accumulating wire.
f=Fn(NEW+'positive_strides',['mutbuf','u64']);s,v=f.args
p=f.call('dptr',s,v);rank=f.call('getw',s,p);shape=f.call('rankn_shape_base',s,v);strides=f.call('rankn_stride_base',s,v);zero=f.c(0)
f.jump('loop',[s,rank,shape,strides,zero]);s,rank,shape,strides,i=f.block('loop',[s,rank,shape,strides,zero])
f.branch(f.cmp('lt',i,rank),'axis',[s,rank,shape,strides,i],'yes',[])
s,rank,shape,strides,i=f.block('axis',[s,rank,shape,strides,i]);d=f.op('int.mul.wrap',i,f.c(8));size=f.call('getw',s,f.op('int.add.wrap',shape,d));stride=f.call('getw',s,f.op('int.add.wrap',strides,d))
valid=f.all([f.cmp('gt',size,f.c(0)),f.any(f.cmp('eq',size,f.c(1)),f.cmp('gt',stride,f.c(0)))])
s,rank,shape,strides,i=f.guard(valid,[s,rank,shape,strides,i]);f.jump('loop',[s,rank,shape,strides,f.op('int.add.wrap',i,f.c(1))]);f.block('yes',[]);f.ret(f.c(1));f.end()
# Exact finite rawword classification. Nonfinite overlap inputs/results refuse.
f=Fn(NEW+'finite_word',['u64','u64']);dtype,x=f.args
f.branch(f.cmp('eq',dtype,f.c(4)),'double',[x],'not_double',[dtype,x])
x,=f.block('double',[x]);mag=f.op('bit.and',x,f.c(9223372036854775807));ok=f.cmp('lt',mag,f.c(9218868437227405312));f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'))
dtype,x=f.block('not_double',[dtype,x]);f.branch(f.cmp('eq',dtype,f.c(0)),'float',[x],'short',[dtype,x])
x,=f.block('float',[x]);ok=f.all([f.cmp('le',x,f.c(4294967295)),f.cmp('lt',f.op('bit.and',x,f.c(2147483647)),f.c(2139095040))]);f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'))
dtype,x=f.block('short',[dtype,x]);is_half=f.cmp('eq',dtype,f.c(5));is_bf=f.cmp('eq',dtype,f.c(6));valid=f.any(is_half,is_bf);limit=f.val('u64','select('+is_half+','+f.c(31744)+','+f.c(32640)+')');ok=f.all([valid,f.cmp('le',x,f.c(65535)),f.cmp('lt',f.op('bit.and',x,f.c(32767)),limit)]);f.ret(f.val('u64','select('+ok+','+f.c(1)+','+f.c(0)+')'));f.end()
# The complete HIA arithmetic helpers run, not a host-float substitute.
f=Fn(NEW+'add_word',['mutbuf','u64','u64','u64']);s,dtype,a,b=f.args
ok=f.all([f.cmp('eq',f.call(NEW+'finite_word',dtype,a),f.c(1)),f.cmp('eq',f.call(NEW+'finite_word',dtype,b),f.c(1))])
s,dtype,a,b=f.guard(ok,[s,dtype,a,b],[s]);f.branch(f.cmp('eq',dtype,f.c(4)),'double',[s,dtype,a,b],'small',[s,dtype,a,b])
s,dtype,a,b=f.block('double',[s,dtype,a,b]);value=f.call('add64',a,b);f.jump('check',[s,dtype,value])
s,dtype,a,b=f.block('small',[s,dtype,a,b]);aw=f.call('half_mul_to_f32',a,dtype);bw=f.call('half_mul_to_f32',b,dtype);sumword=f.call('addf',aw,bw)
value=f.call('half_mul_cast',sumword,f.c(0),dtype,f.c(32704));f.jump('check',[s,dtype,value])
s,dtype,value=f.block('check',[s,dtype,value]);s,value=f.guard(f.cmp('eq',f.call(NEW+'finite_word',dtype,value),f.c(1)),[s,value],[s]);f.ret(value);f.end(2)
# Preserve every old metadata/alias/direct-view check; only the new count bound
# and view stride predicate differ. No mutation of the original admit body.
clone(OLD+'admit',NEW+'admit',[
 ('  av76:bool = compare.le(av31,av28)','  ov_count_limit:u64 = const() {"value":262144}\n  av76:bool = compare.le(av31,ov_count_limit)'),
 ('{"function":"'+OLD+'nonoverlap"}','{"function":"'+NEW+'positive_strides"}')])
# Output is always complete zeroed base-gradient storage. Conservative
# nonoverlap branch exactly delegates the unchanged raw-copy fill.
f=Fn(NEW+'fill',['mutbuf','u64','u64','u64','u64']);s,view,base,seed,out=f.args
simple=f.call(OLD+'nonoverlap',s,view);f.branch(f.cmp('eq',simple,f.c(1)),'copy',[s,view,base,seed,out],'scatter',[s,view,base,seed,out])
s,view,base,seed,out=f.block('copy',[s,view,base,seed,out]);f.ret(f.call(OLD+'fill',s,view,base,seed,out))
s,view,base,seed,out=f.block('scatter',[s,view,base,seed,out])
vp=f.call('dptr',s,view);bp=f.call('dptr',s,base);sp=f.call('dptr',s,seed);op=f.call('dptr',s,out)
count=f.word(s,vp,8);rank=f.call('getw',s,vp);dtype=f.word(s,bp,576);width=f.call(OLD+'dtype_width',dtype)
delta=f.op('int.div.checked',f.op('int.sub.wrap',f.word(s,vp,232),f.word(s,bp,232)),width)
available=f.op('int.sub.wrap',f.word(s,bp,8),delta);seed_available=f.call(OLD+'available',s,seed)
vs=f.call('rankn_shape_base',s,view);vt=f.call('rankn_stride_base',s,view);ss=f.call('rankn_shape_base',s,seed);st=f.call('rankn_stride_base',s,seed)
data=f.word(s,sp,16);dest=f.word(s,op,16);zero=f.c(0)
args=[s,count,rank,dtype,width,delta,available,seed_available,vs,vt,ss,st,data,dest,zero]
f.jump('loop',args)
s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i=f.block('loop',args)
carry=[s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i]
f.branch(f.cmp('lt',i,count),'element',carry,'yes',[])
s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i=f.block('element',carry)
vo=f.call('rankn_checked_linear_offset',s,rank,vs,vt,i,available);so=f.call('rankn_checked_linear_offset',s,rank,ss,st,i,sa)
ok=f.all([f.cmp('gt',vo,f.c(0)),f.cmp('gt',so,f.c(0))])
carry=[s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i,vo,so]
s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i,vo,so=f.guard(ok,carry)
seed_at=f.op('int.add.wrap',data,f.op('int.mul.wrap',f.op('int.sub.wrap',so,f.c(1)),width))
out_index=f.op('int.add.wrap',delta,f.op('int.sub.wrap',vo,f.c(1)));out_at=f.op('int.add.wrap',dest,f.op('int.mul.wrap',out_index,width))
seed_word=f.call('typed_load',s,seed_at,width);old_word=f.call('typed_load',s,out_at,width)
sumword=f.call(NEW+'add_word',s,dtype,old_word,seed_word)
ok=f.cmp('eq',f.call('getw',s,f.c(0)),f.c(0));carry=[s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i,out_at,sumword]
s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i,out_at,sumword=f.guard(ok,carry)
stored=f.call('typed_store',s,out_at,width,sumword);carry=[s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i]
s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,i=f.guard(f.cmp('eq',stored,f.c(1)),carry)
f.jump('loop',[s,count,rank,dtype,width,delta,available,sa,vs,vt,ss,st,data,dest,f.op('int.add.wrap',i,f.c(1))]);f.block('yes',[]);f.ret(f.c(1));f.end()
# Any late finite-domain refusal preserves status2. Internal failures get9;
# public step owns all-or-nothing rollback, including output allocation.
f=Fn(NEW+'tensor',['mutbuf','u64','u64','u64']);s,view,base,seed=f.args
ok=f.call(NEW+'admit',s,view,base,seed);f.branch(f.cmp('eq',ok,f.c(1)),'allocate',[s,view,base,seed],'zero',[])
s,view,base,seed=f.block('allocate',[s,view,base,seed]);out=f.call(OLD+'output',s,base);ok=f.all([f.cmp('ne',out,f.c(0)),f.cmp('eq',f.call('getw',s,f.c(0)),f.c(0))]);f.branch(ok,'fill',[s,view,base,seed,out],'zero',[])
s,view,base,seed,out=f.block('fill',[s,view,base,seed,out]);value=f.call(NEW+'fill',s,view,base,seed,out);f.branch(f.cmp('eq',value,f.c(1)),'done',[out],'failed',[s])
out,=f.block('done',[out]);f.ret(out)
s,=f.block('failed',[s]);err=f.call('getw',s,f.c(0));f.branch(f.cmp('ne',err,f.c(0)),'zero',[],'internal',[s])
s,=f.block('internal',[s]);f.ret(f.call('terror',s,f.c(9)))
f.block('zero',[]);f.ret(f.c(0));f.end()
clone(OLD+'emit_response',NEW+'emit_response',[('{"value":166}','{"value":167}')])
command_before=before[OLD+'command'];command_after=command_before.replace('fn '+OLD+'command(','fn '+NEW+'command(').replace('"function":"'+OLD+'tensor"','"function":"'+NEW+'tensor"').replace('"function":"'+OLD+'emit_response"','"function":"'+NEW+'emit_response"')
assert command_after.count('"function":"'+NEW+'emit_response"')==2
added[NEW+'command']=command_after
derivations.append(dict(parent_name=OLD+'command',new_name=NEW+'command',before=command_before,after=command_after,complete_ndiff=list(difflib.ndiff(command_before.splitlines(True),command_after.splitlines(True)))))
clone('command',NEW+'previous_command',[])
dispatch=replace_once(before['command'],'{"value":166}','{"value":167}').replace('"function":"'+OLD+'command"','"function":"'+NEW+'command"').replace('"function":"'+OLD+'previous_command"','"function":"'+NEW+'previous_command"')
assert len(added)==9 and all(n not in before for n in added)
candidate=replace_once(text,before['command'],dispatch)+''.join(added.values())
after={m[1]:m[0]for m in re.finditer(r'^fn (\w+)\([^\n]*\n.*?^end\n',candidate,re.M|re.S)}
assert len(after)==1565 and all(after[n]==body for n,body in before.items()if n!='command')
back=candidate
for n,body in added.items():back=replace_once(back,body,'')
back=replace_once(back,dispatch,before['command']);assert back==text
out=Path(sys.argv[1])if len(sys.argv)>1 else HERE/'source-v1';out.mkdir(exist_ok=False)
def put(n,b):
 b=b.encode()if isinstance(b,str)else b;p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
put('aggregate.hepta',candidate)
for n,b in added.items():put('added/'+n+'.hepta',b)
put('before/command.hepta',before['command']);put('after/command.hepta',dispatch)
closure=set();pending=list(added)
while pending:
 n=pending.pop()
 if n in closure:continue
 closure.add(n)
 for callee in re.findall(r'"function":"([^"]+)"',after.get(n,'')):
  if callee not in closure:pending.append(callee)
missing=sorted(closure-set(after))
body_deps={n:after[n]for n in sorted(closure&set(after))}
for n,b in body_deps.items():
 if n not in added and n!='command':put('dependencies/'+n+'.hepta',b)
deriv=dict(schema='heptatorch.inactive.overlap-vjp167.whole-inverse.v1',parent=pin(parent),candidate=pin(candidate),functions=1565,added_functions=list(added),changed_originals=['command'],unchanged_parent_bodies=1555,old_wire166_complete_body_unchanged=True,command_before=before['command'],command_after=dispatch,complete_clone_derivations=derivations,delegation_closure_functions=len(closure),delegation_closure_defined_functions=len(body_deps),external_support_functions=missing,actual_SOURCE=None,actual_cold=None,actual_reference=None,actual_native=None)
put('whole-derivation.json',js(deriv));print(json.dumps(dict(candidate=pin(candidate),new=len(added),closure=len(closure),externals=missing,directory=str(out)),sort_keys=True),flush=True)
