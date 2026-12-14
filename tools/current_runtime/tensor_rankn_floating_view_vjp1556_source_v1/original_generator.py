#!/usr/bin/env python3
"""Recovered complete inactive wire166 generator. No H, Torch or native run."""
from pathlib import Path
import hashlib,json,re,sys
from emitter import Fn,added
HERE=Path(__file__).resolve().parent
P='rankn_typed_view_vjp_'
raw=(HERE/'parent1542.hepta').read_bytes()
assert len(raw)==5062247 and hashlib.sha256(raw).hexdigest()=='329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1'
text=raw.decode();matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',text,re.M|re.S));before={m[1]:m[0]for m in matches};assert len(before)==len(matches)==1542
def pin(x):
 b=x.encode()if isinstance(x,str)else x
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def truth(f,c):return f.val('u64','select('+c+','+f.c(1)+','+f.c(0)+')')
def field(f,s,p,off):return f.word(s,p,off)

f=Fn(P+'available',['mutbuf','u64']);s,n=f.args
p=f.call('dptr',s,n);storage=f.word(s,p,216);row=f.call('so_storage_live',s,storage)
s,p,row=f.guard(f.cmp('ne',row,f.c(0)),[s,p,row]);length=f.call('so_uget',s,f.op('int.add.wrap',row,f.c(24)));off=f.word(s,p,232)
ok=f.all([f.cmp('gt',length,f.c(0)),f.cmp('le',length,f.c(524288)),f.cmp('eq',f.op('int.rem.checked',length,f.c(2)),f.c(0)),f.cmp('eq',f.op('int.rem.checked',off,f.c(2)),f.c(0)),f.cmp('lt',off,length)])
s,length,off=f.guard(ok,[s,length,off]);f.ret(f.op('int.div.checked',f.op('int.sub.wrap',length,off),f.c(2)));f.end()

f=Fn(P+'base_contiguous',['mutbuf','u64']);s,n=f.args
p=f.call('dptr',s,n);rank=f.call('getw',s,p);shape=f.call('rankn_shape_base',s,n);strides=f.call('rankn_stride_base',s,n)
one=f.c(1);f.jump('loop',[s,shape,strides,rank,one])
s,shape,strides,k,step=f.block('loop',[s,shape,strides,rank,one])
f.branch(f.cmp('gt',k,f.c(0)),'axis',[s,shape,strides,k,step],'yes',[])
s,shape,strides,k,step=f.block('axis',[s,shape,strides,k,step]);axis=f.op('int.sub.wrap',k,f.c(1));delta=f.op('int.mul.wrap',axis,f.c(8));size=f.call('getw',s,f.op('int.add.wrap',shape,delta));stride=f.call('getw',s,f.op('int.add.wrap',strides,delta))
ok=f.all([f.cmp('gt',size,f.c(0)),f.any(f.cmp('eq',size,f.c(1)),f.cmp('eq',stride,step))]);s,shape,strides,axis,step,size=f.guard(ok,[s,shape,strides,axis,step,size]);limit=f.op('int.div.checked',f.c(262144),size)
s,shape,strides,axis,step,size=f.guard(f.cmp('le',step,limit),[s,shape,strides,axis,step,size]);f.jump('loop',[s,shape,strides,axis,f.op('int.mul.wrap',step,size)])
f.block('yes',[]);f.ret(f.c(1));f.end()

f=Fn(P+'same_shape',['mutbuf','u64','u64']);s,a,b=f.args
ap=f.call('dptr',s,a);bp=f.call('dptr',s,b);rank=f.call('getw',s,ap);br=f.call('getw',s,bp)
s,a,b,rank=f.guard(f.cmp('eq',rank,br),[s,a,b,rank]);ash=f.call('rankn_shape_base',s,a);bsh=f.call('rankn_shape_base',s,b);zero=f.c(0)
f.jump('loop',[s,ash,bsh,rank,zero]);s,ash,bsh,rank,i=f.block('loop',[s,ash,bsh,rank,zero]);f.branch(f.cmp('lt',i,rank),'axis',[s,ash,bsh,rank,i],'yes',[])
s,ash,bsh,rank,i=f.block('axis',[s,ash,bsh,rank,i]);delta=f.op('int.mul.wrap',i,f.c(8));av=f.call('getw',s,f.op('int.add.wrap',ash,delta));bv=f.call('getw',s,f.op('int.add.wrap',bsh,delta));s,ash,bsh,rank,i=f.guard(f.cmp('eq',av,bv),[s,ash,bsh,rank,i]);f.jump('loop',[s,ash,bsh,rank,f.op('int.add.wrap',i,f.c(1))]);f.block('yes',[]);f.ret(f.c(1));f.end()

f=Fn(P+'view_span',['mutbuf','u64','u64']);s,base,view=f.args
bp=f.call('dptr',s,base);vp=f.call('dptr',s,view);boff=f.word(s,bp,232);voff=f.word(s,vp,232);count=f.word(s,bp,8)
ok=f.all([f.cmp('ge',voff,boff),f.cmp('eq',f.op('int.rem.checked',boff,f.c(2)),f.c(0)),f.cmp('eq',f.op('int.rem.checked',voff,f.c(2)),f.c(0))]);s,view,count,boff,voff=f.guard(ok,[s,view,count,boff,voff]);delta=f.op('int.div.checked',f.op('int.sub.wrap',voff,boff),f.c(2));s,view,count,delta=f.guard(f.cmp('lt',delta,count),[s,view,count,delta]);limit=f.op('int.sub.wrap',f.op('int.sub.wrap',count,delta),f.c(1));vp=f.call('dptr',s,view);rank=f.call('getw',s,vp);shape=f.call('rankn_shape_base',s,view);strides=f.call('rankn_stride_base',s,view);zero=f.c(0)
f.jump('loop',[s,rank,shape,strides,delta,limit,zero,zero]);s,rank,shape,strides,delta,limit,i,span=f.block('loop',[s,rank,shape,strides,delta,limit,zero,zero]);f.branch(f.cmp('lt',i,rank),'axis',[s,rank,shape,strides,delta,limit,i,span],'yes',[delta])
s,rank,shape,strides,delta,limit,i,span=f.block('axis',[s,rank,shape,strides,delta,limit,i,span]);at=f.op('int.mul.wrap',i,f.c(8));size=f.call('getw',s,f.op('int.add.wrap',shape,at));stride=f.call('getw',s,f.op('int.add.wrap',strides,at));s,rank,shape,strides,delta,limit,i,span,size,stride=f.guard(f.cmp('gt',size,f.c(0)),[s,rank,shape,strides,delta,limit,i,span,size,stride]);f.branch(f.cmp('eq',size,f.c(1)),'advance',[s,rank,shape,strides,delta,limit,i,span],'extent',[s,rank,shape,strides,delta,limit,i,span,size,stride])
s,rank,shape,strides,delta,limit,i,span,size,stride=f.block('extent',[s,rank,shape,strides,delta,limit,i,span,size,stride]);factor=f.op('int.sub.wrap',size,f.c(1));remaining=f.op('int.sub.wrap',limit,span);maxstride=f.op('int.div.checked',remaining,factor);s,rank,shape,strides,delta,limit,i,span,factor,stride=f.guard(f.cmp('le',stride,maxstride),[s,rank,shape,strides,delta,limit,i,span,factor,stride]);span2=f.op('int.add.wrap',span,f.op('int.mul.wrap',factor,stride));f.jump('advance',[s,rank,shape,strides,delta,limit,i,span2])
s,rank,shape,strides,delta,limit,i,span=f.block('advance',[s,rank,shape,strides,delta,limit,i,span2]);f.jump('loop',[s,rank,shape,strides,delta,limit,f.op('int.add.wrap',i,f.c(1)),span]);delta,=f.block('yes',[delta]);f.ret(f.op('int.add.wrap',delta,f.c(1)));f.end()

f=Fn(P+'nonoverlap',['mutbuf','u64']);s,node=f.args
p=f.call('dptr',s,node);rank=f.call('getw',s,p);shape=f.call('rankn_shape_base',s,node);strides=f.call('rankn_stride_base',s,node);zero=f.c(0)
f.jump('outer',[s,rank,shape,strides,zero]);s,rank,shape,strides,i=f.block('outer',[s,rank,shape,strides,zero]);f.branch(f.cmp('lt',i,rank),'outer_axis',[s,rank,shape,strides,i],'yes',[])
s,rank,shape,strides,i=f.block('outer_axis',[s,rank,shape,strides,i]);at=f.op('int.mul.wrap',i,f.c(8));size=f.call('getw',s,f.op('int.add.wrap',shape,at));stride=f.call('getw',s,f.op('int.add.wrap',strides,at));f.branch(f.cmp('gt',size,f.c(1)),'inner_init',[s,rank,shape,strides,i,stride],'advance',[s,rank,shape,strides,i])
s,rank,shape,strides,i,stride=f.block('inner_init',[s,rank,shape,strides,i,stride]);s,rank,shape,strides,i,stride=f.guard(f.cmp('gt',stride,f.c(0)),[s,rank,shape,strides,i,stride]);zero=f.c(0);f.jump('inner',[s,rank,shape,strides,i,stride,zero,zero])
s,rank,shape,strides,i,stride,j,total=f.block('inner',[s,rank,shape,strides,i,stride,zero,zero]);f.branch(f.cmp('lt',j,rank),'inner_axis',[s,rank,shape,strides,i,stride,j,total],'inner_done',[s,rank,shape,strides,i,stride,total])
s,rank,shape,strides,i,stride,j,total=f.block('inner_axis',[s,rank,shape,strides,i,stride,j,total]);at=f.op('int.mul.wrap',j,f.c(8));sizej=f.call('getw',s,f.op('int.add.wrap',shape,at));stridej=f.call('getw',s,f.op('int.add.wrap',strides,at));other=f.all([f.cmp('ne',i,j),f.cmp('gt',sizej,f.c(1))]);f.branch(other,'other',[s,rank,shape,strides,i,stride,j,total,sizej,stridej],'inner_next',[s,rank,shape,strides,i,stride,j,total])
s,rank,shape,strides,i,stride,j,total,sizej,stridej=f.block('other',[s,rank,shape,strides,i,stride,j,total,sizej,stridej]);s,rank,shape,strides,i,stride,j,total,sizej,stridej=f.guard(f.cmp('ne',stride,stridej),[s,rank,shape,strides,i,stride,j,total,sizej,stridej]);f.branch(f.cmp('lt',stridej,stride),'add',[s,rank,shape,strides,i,stride,j,total,sizej,stridej],'inner_next',[s,rank,shape,strides,i,stride,j,total])
s,rank,shape,strides,i,stride,j,total,sizej,stridej=f.block('add',[s,rank,shape,strides,i,stride,j,total,sizej,stridej]);factor=f.op('int.sub.wrap',sizej,f.c(1));remaining=f.op('int.sub.wrap',f.c(262144),total);bound=f.op('int.div.checked',remaining,factor);s,rank,shape,strides,i,stride,j,total,factor,stridej=f.guard(f.cmp('le',stridej,bound),[s,rank,shape,strides,i,stride,j,total,factor,stridej]);newtotal=f.op('int.add.wrap',total,f.op('int.mul.wrap',factor,stridej));f.jump('inner_next',[s,rank,shape,strides,i,stride,j,newtotal])
s,rank,shape,strides,i,stride,j,total=f.block('inner_next',[s,rank,shape,strides,i,stride,j,newtotal]);f.jump('inner',[s,rank,shape,strides,i,stride,f.op('int.add.wrap',j,f.c(1)),total])
s,rank,shape,strides,i,stride,total=f.block('inner_done',[s,rank,shape,strides,i,stride,total]);s,rank,shape,strides,i=f.guard(f.cmp('gt',stride,total),[s,rank,shape,strides,i]);f.jump('advance',[s,rank,shape,strides,i])
s,rank,shape,strides,i=f.block('advance',[s,rank,shape,strides,i]);f.jump('outer',[s,rank,shape,strides,f.op('int.add.wrap',i,f.c(1))]);f.block('yes',[]);f.ret(f.c(1));f.end()

f=Fn(P+'admit',['mutbuf','u64','u64','u64']);s,view,base,seed=f.args
checks=[f.cmp('eq',f.call('rankn_adview_view_valid',s,view),f.c(1)),f.cmp('eq',f.call('rankn_adview_public_state_valid',s,view),f.c(1)),f.cmp('eq',f.call('rankn_adview_public_state_valid',s,base),f.c(1)),f.cmp('eq',f.call('rankn_descriptor_valid',s,seed),f.c(1))]
s,view,base,seed=f.guard(f.all(checks),[s,view,base,seed],[s]);bp=f.call('dptr',s,base);vp=f.call('dptr',s,view);sp=f.call('dptr',s,seed);bc=f.word(s,bp,8);vc=f.word(s,vp,8);sc=f.word(s,sp,8);dtype=f.word(s,bp,576)
ok=f.all([f.cmp('eq',f.word(s,vp,48),base),f.cmp('eq',f.word(s,bp,40),f.c(0)),f.cmp('eq',f.word(s,vp,576),dtype),f.cmp('eq',f.word(s,sp,576),dtype),f.any(f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6))),f.cmp('ge',f.call('getw',s,bp),f.c(5)),f.cmp('le',f.call('getw',s,bp),f.c(64)),f.cmp('ge',f.call('getw',s,vp),f.c(5)),f.cmp('le',f.call('getw',s,vp),f.c(64)),f.cmp('gt',bc,f.c(0)),f.cmp('le',bc,f.c(262144)),f.cmp('gt',vc,f.c(0)),f.cmp('le',vc,bc),f.cmp('eq',sc,vc),f.cmp('ne',f.word(s,sp,216),f.word(s,bp,216)),f.cmp('ne',f.word(s,sp,224),f.word(s,bp,224))])
s,view,base,seed,bc=f.guard(ok,[s,view,base,seed,bc],[s]);avb=f.call(P+'available',s,base);avs=f.call(P+'available',s,seed)
ok=f.all([f.cmp('ge',avb,bc),f.cmp('gt',avs,f.c(0)),f.cmp('eq',f.call(P+'same_shape',s,view,seed),f.c(1)),f.cmp('eq',f.call(P+'base_contiguous',s,base),f.c(1)),f.cmp('gt',f.call(P+'view_span',s,base,view),f.c(0)),f.cmp('eq',f.call(P+'nonoverlap',s,view),f.c(1))]);s=f.guard(ok,[s],[s])[0];f.ret(f.c(1));f.end(error=2)

f=Fn(P+'output',['mutbuf','u64']);s,base=f.args
bp=f.call('dptr',s,base);rank=f.call('getw',s,bp);count=f.word(s,bp,8);dtype=f.word(s,bp,576);size=f.op('int.add.wrap',f.c(64),f.op('int.mul.wrap',rank,f.c(16)));geo=f.call('alloc',s,size);err=f.call('getw',s,f.c(0));f.branch(f.cmp('eq',err,f.c(0)),'prepare',[s,base,rank,count,dtype,geo],'zero',[])
s,base,rank,count,dtype,geo=f.block('prepare',[s,base,rank,count,dtype,geo]);hold=f.call('getw',s,f.c(80));shape=f.call('rankn_shape_base',s,base);gshape=f.op('int.add.wrap',geo,f.c(64));dimbytes=f.op('int.mul.wrap',rank,f.c(8));copied=f.call('rankn_copy_within_owner',s,shape,gshape,dimbytes);s,rank,count,dtype,geo,hold,gshape,dimbytes=f.guard(f.cmp('eq',copied,f.c(1)),[s,rank,count,dtype,geo,hold,gshape,dimbytes],[s]);gstrides=f.op('int.add.wrap',gshape,dimbytes);one=f.c(1);f.jump('strides',[s,rank,count,dtype,geo,hold,gshape,gstrides,rank,one])
s,rank,count,dtype,geo,hold,gshape,gstrides,k,step=f.block('strides',[s,rank,count,dtype,geo,hold,gshape,gstrides,rank,one]);f.branch(f.cmp('gt',k,f.c(0)),'axis',[s,rank,count,dtype,geo,hold,gshape,gstrides,k,step],'make',[s,rank,count,dtype,geo,hold])
s,rank,count,dtype,geo,hold,gshape,gstrides,k,step=f.block('axis',[s,rank,count,dtype,geo,hold,gshape,gstrides,k,step]);axis=f.op('int.sub.wrap',k,f.c(1));at=f.op('int.mul.wrap',axis,f.c(8));f.call('putw',s,f.op('int.add.wrap',gstrides,at),step);size=f.call('getw',s,f.op('int.add.wrap',gshape,at));f.jump('strides',[s,rank,count,dtype,geo,hold,gshape,gstrides,axis,f.op('int.mul.wrap',step,size)])
s,rank,count,dtype,geo,hold=f.block('make',[s,rank,count,dtype,geo,hold]);zero=f.c(0);node=f.call('rankn_make_descriptor',s,dtype,rank,count,count,zero,geo,hold,zero);err=f.call('getw',s,zero);ok=f.all([f.cmp('ne',node,zero),f.cmp('eq',err,zero)]);f.branch(ok,'clear',[s,node,count],'zero',[])
s,node,count=f.block('clear',[s,node,count]);p=f.call('dptr',s,node);data=f.word(s,p,16);f.call('memory_fill',s,data,f.op('int.mul.wrap',count,f.c(2)),f.c(0));f.ret(node);f.block('zero',[]);f.ret(f.c(0));f.end(error=9)

f=Fn(P+'fill',['mutbuf','u64','u64','u64','u64']);s,view,base,seed,out=f.args
bp=f.call('dptr',s,base);vp=f.call('dptr',s,view);sp=f.call('dptr',s,seed);op=f.call('dptr',s,out);count=f.word(s,vp,8);rank=f.call('getw',s,vp);bc=f.word(s,bp,8);voff=f.word(s,vp,232);boff=f.word(s,bp,232);delta=f.op('int.div.checked',f.op('int.sub.wrap',voff,boff),f.c(2));available=f.op('int.sub.wrap',bc,delta);seedavailable=f.call(P+'available',s,seed);vshape=f.call('rankn_shape_base',s,view);vstrides=f.call('rankn_stride_base',s,view);sshape=f.call('rankn_shape_base',s,seed);sstrides=f.call('rankn_stride_base',s,seed);fromdata=f.word(s,sp,16);todata=f.word(s,op,16);zero=f.c(0)
f.jump('loop',[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,zero]);s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i=f.block('loop',[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,zero]);f.branch(f.cmp('lt',i,count),'element',[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i],'yes',[])
s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i=f.block('element',[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i]);ve=f.call('rankn_checked_linear_offset',s,rank,vshape,vstrides,i,available);se=f.call('rankn_checked_linear_offset',s,rank,sshape,sstrides,i,seedavailable);ok=f.all([f.cmp('gt',ve,f.c(0)),f.cmp('gt',se,f.c(0))]);s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i,ve,se=f.guard(ok,[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i,ve,se]);source_offset=f.op('int.mul.wrap',f.op('int.sub.wrap',se,f.c(1)),f.c(2));target_element=f.op('int.add.wrap',delta,f.op('int.sub.wrap',ve,f.c(1)));target_offset=f.op('int.mul.wrap',target_element,f.c(2));word=f.call('typed_load',s,f.op('int.add.wrap',fromdata,source_offset),f.c(2));stored=f.call('typed_store',s,f.op('int.add.wrap',todata,target_offset),f.c(2),word);s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i=f.guard(f.cmp('eq',stored,f.c(1)),[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,i]);f.jump('loop',[s,count,rank,delta,available,seedavailable,vshape,vstrides,sshape,sstrides,fromdata,todata,f.op('int.add.wrap',i,f.c(1))]);f.block('yes',[]);f.ret(f.c(1));f.end()

f=Fn(P+'tensor',['mutbuf','u64','u64','u64']);s,view,base,seed=f.args
admit=f.call(P+'admit',s,view,base,seed);f.branch(f.cmp('eq',admit,f.c(1)),'allocate',[s,view,base,seed],'zero',[])
s,view,base,seed=f.block('allocate',[s,view,base,seed]);out=f.call(P+'output',s,base);err=f.call('getw',s,f.c(0));ok=f.all([f.cmp('ne',out,f.c(0)),f.cmp('eq',err,f.c(0))]);f.branch(ok,'fill',[s,view,base,seed,out],'zero',[])
s,view,base,seed,out=f.block('fill',[s,view,base,seed,out]);filled=f.call(P+'fill',s,view,base,seed,out);s,out=f.guard(f.cmp('eq',filled,f.c(1)),[s,out],[s]);f.ret(out);f.block('zero',[]);f.ret(f.c(0));f.end(error=9)

old=before['rankn_adview_emit_response'];new=old.replace('fn rankn_adview_emit_response(','fn '+P+'emit_response(',1).replace('{"value":165}','{"value":166}',1);assert new.count('{"value":166}')==1;added[P+'emit_response']=new

f=Fn(P+'command',['readbuf','mutbuf','mutbuf','u64','u64','u64']);r,o,s,rec,at,floor=f.args
z=f.c(0);space=f.call('rankn_response_space',s,o,at,z);f.branch(f.cmp('eq',space,f.c(1)),'header',[r,o,s,rec,at],'failed',[s,o,at])
r,o,s,rec,at=f.block('header',[r,o,s,rec,at]);version=f.call('getr',r,f.op('int.add.wrap',rec,f.c(8)));action=f.call('getr',r,f.op('int.add.wrap',rec,f.c(16)));w6=f.call('getr',r,f.op('int.add.wrap',rec,f.c(48)));w7=f.call('getr',r,f.op('int.add.wrap',rec,f.c(56)));ok=f.all([f.cmp('eq',version,f.c(1)),f.cmp('eq',action,f.c(1)),f.cmp('eq',f.op('bit.or',w6,w7),f.c(0))]);f.branch(ok,'view',[r,o,s,rec,at],'format',[s,o,at])
r,o,s,rec,at=f.block('view',[r,o,s,rec,at]);start=f.call('getw',s,f.c(8));h=f.call('getr',r,f.op('int.add.wrap',rec,f.c(24)));view=f.call('rankn_adview_lookup',s,h);f.branch(f.cmp('ne',view,f.c(0)),'base',[r,o,s,rec,at,start,view],'failed',[s,o,at])
r,o,s,rec,at,start,view=f.block('base',[r,o,s,rec,at,start,view]);h=f.call('getr',r,f.op('int.add.wrap',rec,f.c(32)));base=f.call('rankn_adview_lookup',s,h);f.branch(f.cmp('ne',base,f.c(0)),'seed',[r,o,s,rec,at,start,view,base],'failed',[s,o,at])
r,o,s,rec,at,start,view,base=f.block('seed',[r,o,s,rec,at,start,view,base]);h=f.call('getr',r,f.op('int.add.wrap',rec,f.c(40)));seed=f.call('rankn_lookup',s,h);f.branch(f.cmp('ne',seed,f.c(0)),'compute',[o,s,at,start,view,base,seed],'failed',[s,o,at])
o,s,at,start,view,base,seed=f.block('compute',[o,s,at,start,view,base,seed]);node=f.call(P+'tensor',s,view,base,seed);result=f.call('rankn_created_result',s,node,start);f.ret(f.call(P+'emit_response',s,o,at,result,f.c(0)))
s,o,at=f.block('format',[s,o,at]);f.call('terror',s,f.c(7));f.jump('failed',[s,o,at]);s,o,at=f.block('failed',[s,o,at]);z=f.c(0);f.ret(f.call(P+'emit_response',s,o,at,z,z));f.end()

old_command=before['command'];previous=old_command.replace('fn command(','fn '+P+'previous_command(',1);added[P+'previous_command']=previous
new_command=old_command.replace('{"value":165}','{"value":166}',1).replace('"function":"rankn_adview_command"','"function":"'+P+'command"',1).replace('"function":"rankn_adview_previous_command"','"function":"'+P+'previous_command"',1)
assert new_command.count('"value":166')==1 and new_command!=old_command
candidate=text.replace(old_command,new_command,1)+''.join(added.values())
cm=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',candidate,re.M|re.S));after={m[1]:m[0]for m in cm}
assert len(after)==len(cm)==1542+len(added)
assert all(after[n]==b for n,b in before.items()if n!='command')
recovered=candidate
for n,b in reversed(list(added.items())):
 assert recovered.endswith(b);recovered=recovered[:-len(b)]
assert recovered.count(new_command)==1;recovered=recovered.replace(new_command,old_command,1);assert recovered==text
assert pin(candidate)=={'bytes':5094534,'git_blob_sha1':'8e6b33a5657c0aa67ff1119ee9655587c0308969','sha256':'996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d'}
out=HERE/'source-v2';out.mkdir(exist_ok=False)
for n,b in added.items():(out/(n+'.hepta')).write_text(b)
(out/'command.before.hepta').write_text(old_command);(out/'command.after.hepta').write_text(new_command);(out/'aggregate.hepta').write_text(candidate)
closure=set();todo=list(added)
while todo:
 n=todo.pop()
 if n in closure:continue
 closure.add(n)
 if n in after:todo.extend(re.findall(r'"function":"([A-Za-z0-9_]+)"',after[n]))
local=set();todo=[P+'tensor']
while todo:
 n=todo.pop()
 if n in local:continue
 local.add(n)
 if n in after:todo.extend(re.findall(r'"function":"([A-Za-z0-9_]+)"',after[n]))
def body_rows(names):return {n:dict(pin(after[n]),text=after[n])for n in sorted(names)if n in after}
derivation=dict(schema='heptatorch.inactive.typed-view-vjp166.whole-inverse.v1',parent=dict(pin(raw),actual_git_blob='1db891a39d3af72982a1ee9b195e45561b480ee1'),candidate=pin(candidate),functions=len(after),added_functions=list(added),changed_originals=['command'],unchanged_original_functions=1541,complete_inverse=True,command_before=dict(pin(old_command),text=old_command),command_after=dict(pin(new_command),text=new_command),previous_alias=dict(pin(previous),text=previous),added_bodies=body_rows(added),operation_data_path_closure=dict(functions=len(local & after.keys()),external=sorted(local-after.keys()),bodies=body_rows(local)),complete_delegation_closure=dict(functions=len(closure & after.keys()),external=sorted(closure-after.keys()),body_pins={n:pin(after[n])for n in sorted(closure & after.keys())}),no_H_no_Torch_no_compiler_no_native=True)
(out/'whole-derivation.json').write_text(json.dumps(derivation,sort_keys=True,indent=2)+'\n')
print(json.dumps({'candidate':pin(candidate),'added':len(added),'functions':len(after),'data_path':len(local & after.keys()),'delegation':len(closure & after.keys()),'directory':str(out)},sort_keys=True))
