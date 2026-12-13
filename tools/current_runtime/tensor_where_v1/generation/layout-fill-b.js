(function(Fn,parent){
const out={};
{
const f=new Fn("rankn_where_layout",[["s","mutbuf"],["ctx","u64"]]);let a=f.a;
const self=f.get(a.s,a.ctx,24),condition=f.get(a.s,a.ctx,32),other=f.get(a.s,a.ctx,168),rank=f.get(a.s,a.ctx,48),shape=f.at(a.ctx,256),strides=f.add(shape,f.mul(rank,f.c(8)));
const eq1=f.call("rankn_i64_default_equal",[a.s,condition,self,f.c(0)]),eq2=f.call("rankn_i64_default_equal",[a.s,condition,other,f.c(0)]),equal=f.op("u64","bit.and",[eq1,eq2]);
const params=[["s","mutbuf"],["ctx","u64"],["condition","u64"],["self","u64"],["other","u64"],["rank","u64"],["shape","u64"],["strides","u64"]];
const args=[a.s,a.ctx,condition,self,other,rank,shape,strides];
f.branch(f.cmp("ne",equal,f.c(0)),"contiguous_gate",args,"reordered",[a.s,a.ctx,rank]);
a=f.block("contiguous_gate",params);let vals=[a.condition,a.self,a.other].map(n=>f.call("rankn_i64_default_contiguous",[a.s,n])),all=f.op("u64","bit.and",[f.op("u64","bit.and",[vals[0],vals[1]]),vals[2]]);f.branch(f.cmp("ne",all,f.c(0)),"contiguous",[a.s,a.rank,a.shape,a.strides],"channels_gate",Object.values(a));
a=f.block("contiguous",[["s","mutbuf"],["rank","u64"],["shape","u64"],["strides","u64"]]);f.ret(f.call("rankn_i64_binary_strides",[a.s,a.rank,a.shape,a.strides]));
a=f.block("channels_gate",params);vals=[a.condition,a.self,a.other].map(n=>f.call("rankn_i64_default_channels_last",[a.s,n]));all=f.op("u64","bit.and",[f.op("u64","bit.and",[vals[0],vals[1]]),vals[2]]);f.branch(f.cmp("ne",all,f.c(0)),"channels",[a.s,a.shape,a.strides],"same_strides",Object.values(a));
a=f.block("channels",[["s","mutbuf"],["shape","u64"],["strides","u64"]]);f.ret(f.call("rankn_i64_default_write_channels",[a.s,a.shape,a.strides]));
a=f.block("same_strides",params);const st1=f.call("rankn_i64_default_equal",[a.s,a.condition,a.self,f.c(1)]),st2=f.call("rankn_i64_default_equal",[a.s,a.condition,a.other,f.c(1)]),same=f.op("u64","bit.and",[st1,st2]);f.branch(f.cmp("ne",same,f.c(0)),"dense_gate",Object.values(a),"reordered",[a.s,a.ctx,a.rank]);
a=f.block("dense_gate",params);vals=[a.condition,a.self,a.other].map(n=>f.call("rankn_i64_default_dense",[a.s,n]));all=f.op("u64","bit.and",[f.op("u64","bit.and",[vals[0],vals[1]]),vals[2]]);f.branch(f.cmp("ne",all,f.c(0)),"dense",[a.s,a.other,a.rank,a.strides],"reordered",[a.s,a.ctx,a.rank]);
a=f.block("dense",[["s","mutbuf"],["other","u64"],["rank","u64"],["strides","u64"]]);const source=f.call("rankn_stride_base",[a.s,a.other]);f.ret(f.call("rankn_copy_within_owner",[a.s,source,a.strides,f.mul(a.rank,f.c(8))]));
a=f.block("reordered",[["s","mutbuf"],["ctx","u64"],["rank","u64"]]);const perm=f.add(f.at(a.ctx,256),f.mul(a.rank,f.c(24))),sorted=f.call("rankn_where_permutation",[a.s,a.ctx,perm]);f.branch(f.cmp("eq",sorted,f.c(1)),"write",[a.s,a.ctx,perm],"corrupt",[a.s]);
a=f.block("write",[["s","mutbuf"],["ctx","u64"],["perm","u64"]]);f.ret(f.call("rankn_where_permuted_strides",[a.s,a.ctx,a.perm]));f.err("corrupt",9);out[f.name]=f.finish();
}
{
const f=new Fn("rankn_where_fill",[["s","mutbuf"],["ctx","u64"]]);let a=f.a;
f.jump("loop",[a.s,a.ctx,f.c(0)]);
a=f.block("loop",[["s","mutbuf"],["ctx","u64"],["index","u64"]]);const total=f.get(a.s,a.ctx,40);f.branch(f.cmp("lt",a.index,total),"condition",Object.values(a),"done",[]);
a=f.block("condition",[["s","mutbuf"],["ctx","u64"],["index","u64"]]);const rank=f.get(a.s,a.ctx,48),shape=f.at(a.ctx,256),irank=f.get(a.s,a.ctx,104),ishape=f.get(a.s,a.ctx,112),istride=f.get(a.s,a.ctx,120),available=f.get(a.s,a.ctx,136),offset=f.call("rankn_checked_broadcast_offset",[a.s,rank,shape,irank,ishape,istride,a.index,available]);f.branch(f.cmp("ne",offset,f.c(0)),"choose",[a.s,a.ctx,a.index,offset],"corrupt",[a.s]);
a=f.block("choose",[["s","mutbuf"],["ctx","u64"],["index","u64"],["encoded","u64"]]);const cdata=f.get(a.s,a.ctx,128),raw=f.call("typed_load",[a.s,f.add(cdata,f.sub(a.encoded,f.c(1))),f.c(1)]),base=f.sel(f.cmp("ne",raw,f.c(0)),f.c(64),f.c(184));f.jump("operand",[a.s,a.ctx,a.index,base]);
a=f.block("operand",[["s","mutbuf"],["ctx","u64"],["index","u64"],["base","u64"]]);const cached=f.add(a.ctx,a.base),orank=f.get(a.s,a.ctx,48),oshape=f.at(a.ctx,256),inrank=f.get(a.s,cached),inshape=f.get(a.s,cached,8),instrides=f.get(a.s,cached,16),inavailable=f.get(a.s,cached,32),encoded=f.call("rankn_checked_broadcast_offset",[a.s,orank,oshape,inrank,inshape,instrides,a.index,inavailable]);f.branch(f.cmp("ne",encoded,f.c(0)),"load",[a.s,a.ctx,a.index,cached,encoded],"corrupt",[a.s]);
a=f.block("load",[["s","mutbuf"],["ctx","u64"],["index","u64"],["cache","u64"],["encoded","u64"]]);const width=f.get(a.s,a.ctx,16),data=f.get(a.s,a.cache,24),word=f.call("typed_load",[a.s,f.add(data,f.mul(f.sub(a.encoded,f.c(1)),width)),width]),r=f.get(a.s,a.ctx,48),sh=f.at(a.ctx,256),st=f.add(sh,f.mul(r,f.c(8))),n=f.get(a.s,a.ctx,40),dest=f.call("rankn_checked_linear_offset",[a.s,r,sh,st,a.index,n]);f.branch(f.cmp("ne",dest,f.c(0)),"store",[a.s,a.ctx,a.index,width,word,dest],"corrupt",[a.s]);
a=f.block("store",[["s","mutbuf"],["ctx","u64"],["index","u64"],["width","u64"],["word","u64"],["encoded","u64"]]);const outdata=f.get(a.s,a.ctx,152),address=f.add(outdata,f.mul(f.sub(a.encoded,f.c(1)),a.width)),stored=f.call("typed_store",[a.s,address,a.width,a.word]);f.branch(f.cmp("eq",stored,f.c(1)),"loop",[a.s,a.ctx,f.add(a.index,f.c(1))],"corrupt",[a.s]);
f.block("done");f.ret(f.c(1));f.err("corrupt",9);out[f.name]=f.finish();
}
return{out};
})