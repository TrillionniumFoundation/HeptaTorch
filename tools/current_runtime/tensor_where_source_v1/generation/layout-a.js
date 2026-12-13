(function(Fn,parent){
const out={},derivations={};
function strict(name,source,edits){let t=source;for(const e of edits){const n=t.split(e.before).length-1;if(n!==e.count)throw Error("edit "+name+" "+n);t=t.split(e.before).join(e.after);}let back=t;for(const e of [...edits].reverse()){if(back.split(e.after).length-1!==e.count)throw Error("inverse "+name);back=back.split(e.after).join(e.before);}if(back!==source)throw Error("whole inverse "+name);out[name]=t;derivations[name]={source,edits,whole_before_sha_pending:true};}
strict("rankn_where_byte_stride",parent.rankn_i64_default_byte_stride,[
{before:"fn rankn_i64_default_byte_stride(",after:"fn rankn_where_byte_stride(",count:1},
{before:'  eight:u64 = const() {"value":8}\n  bytes:u64 = int.mul.wrap(elements,eight)\n',after:'  where_dtype:u64 = call(st_s,st_node) {"function":"tensor_dtype"}\n  where_width:u64 = call(where_dtype) {"function":"dtype_width"}\n  bytes:u64 = int.mul.wrap(elements,where_width)\n',count:1}
]);
strict("rankn_where_operand_compare",parent.rankn_i64_default_operand_compare,[
{before:"fn rankn_i64_default_operand_compare(",after:"fn rankn_where_operand_compare(",count:1},
{before:'"function":"rankn_i64_default_byte_stride"',after:'"function":"rankn_where_byte_stride"',count:2}
]);
{
const f=new Fn("rankn_where_compare",[["s","mutbuf"],["ctx","u64"],["first","u64"],["second","u64"]]);let a=f.a;
const rank=f.get(a.s,a.ctx,48),shape=f.at(a.ctx,256),condition=f.get(a.s,a.ctx,32);
const d=f.call("rankn_where_operand_compare",[a.s,condition,rank,shape,a.first,a.second]);
f.branch(f.cmp("ne",d,f.c(0)),"done",[d],"self",[a.s,a.ctx,rank,shape,a.first,a.second]);
a=f.block("self",[["s","mutbuf"],["ctx","u64"],["rank","u64"],["shape","u64"],["first","u64"],["second","u64"]]);
const self=f.get(a.s,a.ctx,24),sd=f.call("rankn_where_operand_compare",[a.s,self,a.rank,a.shape,a.first,a.second]);
f.branch(f.cmp("ne",sd,f.c(0)),"done",[sd],"other",[a.s,a.ctx,a.rank,a.shape,a.first,a.second]);
a=f.block("other",[["s","mutbuf"],["ctx","u64"],["rank","u64"],["shape","u64"],["first","u64"],["second","u64"]]);
const other=f.get(a.s,a.ctx,168);f.ret(f.call("rankn_where_operand_compare",[a.s,other,a.rank,a.shape,a.first,a.second]));
a=f.block("done",[["decision","u64"]]);f.ret(a.decision);out[f.name]=f.finish();
}
{
const f=new Fn("rankn_where_permutation",[["s","mutbuf"],["ctx","u64"],["perm","u64"]]);let a=f.a;
const rank=f.get(a.s,a.ctx,48);f.jump("initialize",[a.s,a.ctx,a.perm,rank,f.c(0)]);
const init=[["s","mutbuf"],["ctx","u64"],["perm","u64"],["rank","u64"],["position","u64"]];
a=f.block("initialize",init);f.branch(f.cmp("lt",a.position,a.rank),"reversed",Object.values(a),"begin_sort",[a.s,a.ctx,a.perm,a.rank]);
a=f.block("reversed",init);const axis=f.sub(f.sub(a.rank,f.c(1)),a.position);f.put(a.s,f.add(a.perm,f.mul(a.position,f.c(8))),0,axis);f.jump("initialize",[a.s,a.ctx,a.perm,a.rank,f.add(a.position,f.c(1))]);
a=f.block("begin_sort",init.slice(0,4));f.jump("position",[a.s,a.ctx,a.perm,a.rank,f.c(1)]);
a=f.block("position",init);f.branch(f.cmp("lt",a.position,a.rank),"prior",[a.s,a.ctx,a.perm,a.rank,a.position,a.position,a.position],"done",[]);
const scan=[...init,["cursor","u64"],["remaining","u64"]];
a=f.block("prior",scan);f.branch(f.cmp("ne",a.remaining,f.c(0)),"compare_pair",Object.values(a),"advance",[a.s,a.ctx,a.perm,a.rank,a.position]);
a=f.block("compare_pair",scan);const previous=f.sub(a.remaining,f.c(1)),firstAt=f.add(a.perm,f.mul(previous,f.c(8))),secondAt=f.add(a.perm,f.mul(a.cursor,f.c(8))),first=f.get(a.s,firstAt),second=f.get(a.s,secondAt),decision=f.call("rankn_where_compare",[a.s,a.ctx,first,second]);
f.branch(f.cmp("eq",decision,f.c(1)),"exchange",[a.s,a.ctx,a.perm,a.rank,a.position,previous,firstAt,secondAt,first,second],"break_gate",[a.s,a.ctx,a.perm,a.rank,a.position,a.cursor,previous,decision]);
a=f.block("exchange",[...init,["previous","u64"],["first_at","u64"],["second_at","u64"],["first","u64"],["second","u64"]]);f.put(a.s,a.first_at,0,a.second);f.put(a.s,a.second_at,0,a.first);f.jump("prior",[a.s,a.ctx,a.perm,a.rank,a.position,a.previous,a.previous]);
a=f.block("break_gate",[...init,["cursor","u64"],["previous","u64"],["decision","u64"]]);f.branch(f.cmp("eq",a.decision,f.c(2)),"advance",[a.s,a.ctx,a.perm,a.rank,a.position],"prior",[a.s,a.ctx,a.perm,a.rank,a.position,a.cursor,a.previous]);
a=f.block("advance",init);f.jump("position",[a.s,a.ctx,a.perm,a.rank,f.add(a.position,f.c(1))]);f.block("done");f.ret(f.c(1));out[f.name]=f.finish();
}
{
const f=new Fn("rankn_where_permuted_strides",[["s","mutbuf"],["ctx","u64"],["perm","u64"]]);let a=f.a;
const rank=f.get(a.s,a.ctx,48),shape=f.at(a.ctx,256),strides=f.add(shape,f.mul(rank,f.c(8)));f.jump("reversed_scan",[a.s,a.ctx,a.perm,rank,shape,strides,f.c(0)]);
const params=[["s","mutbuf"],["ctx","u64"],["perm","u64"],["rank","u64"],["shape","u64"],["strides","u64"],["position","u64"]];
a=f.block("reversed_scan",params);f.branch(f.cmp("lt",a.position,a.rank),"reversed_axis",Object.values(a),"contiguous",[a.s,a.rank,a.shape,a.strides]);
a=f.block("reversed_axis",params);const expected=f.sub(f.sub(a.rank,f.c(1)),a.position),axis=f.get(a.s,f.add(a.perm,f.mul(a.position,f.c(8))));f.branch(f.cmp("eq",axis,expected),"reversed_scan",[a.s,a.ctx,a.perm,a.rank,a.shape,a.strides,f.add(a.position,f.c(1))],"begin_write",[a.s,a.ctx,a.perm,a.rank,a.shape,a.strides]);
a=f.block("contiguous",[["s","mutbuf"],["rank","u64"],["shape","u64"],["strides","u64"]]);f.ret(f.call("rankn_i64_binary_strides",[a.s,a.rank,a.shape,a.strides]));
a=f.block("begin_write",params.slice(0,6));const width=f.get(a.s,a.ctx,16);f.jump("position",[a.s,a.perm,a.rank,a.shape,a.strides,f.c(0),width,width]);
const write=[["s","mutbuf"],["perm","u64"],["rank","u64"],["shape","u64"],["strides","u64"],["position","u64"],["bytes","u64"],["width","u64"]];
a=f.block("position",write);f.branch(f.cmp("lt",a.position,a.rank),"write_stride",Object.values(a),"normalize",[a.s,a.rank,a.shape,a.strides]);
a=f.block("write_stride",write);const ax=f.get(a.s,f.add(a.perm,f.mul(a.position,f.c(8)))),delta=f.mul(ax,f.c(8)),sign=f.op("u64","int.shl.checked",[f.c(1),f.c(63)]),negative=f.cmp("ge",a.bytes,sign),magnitude=f.sel(negative,f.sub(f.c(0),a.bytes),a.bytes),quotient=f.op("u64","int.div.checked",[magnitude,a.width]),elements=f.sel(negative,f.sub(f.c(0),quotient),quotient);f.put(a.s,f.add(a.strides,delta),0,elements);
const size=f.get(a.s,f.add(a.shape,delta)),nextBytes=f.mul(a.bytes,size);f.jump("position",[a.s,a.perm,a.rank,a.shape,a.strides,f.add(a.position,f.c(1)),nextBytes,a.width]);
a=f.block("normalize",[["s","mutbuf"],["rank","u64"],["shape","u64"],["strides","u64"]]);f.ret(f.call("rankn_i64_empty_normalize_strides",[a.s,a.rank,a.shape,a.strides]));out[f.name]=f.finish();
}
return{out,derivations};
})