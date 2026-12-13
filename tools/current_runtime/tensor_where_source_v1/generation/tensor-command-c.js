(function(Fn,parent){
const out={},derivations={};
{
const f=new Fn("rankn_where_tensor",[["s","mutbuf"],["condition","u64"],["self","u64"],["other","u64"]]);let a=f.a;
const cond=f.call("rankn_masked_select_admit",[a.s,a.condition,f.c(1)]);f.branch(f.cmp("ne",cond,f.c(0)),"admit_self",Object.values(a),"zero",[]);
const four=[["s","mutbuf"],["condition","u64"],["self","u64"],["other","u64"]];
a=f.block("admit_self",four);const dtype=f.call("rankn_masked_select_admit",[a.s,a.self,f.c(0)]);f.branch(f.cmp("ne",dtype,f.c(0)),"admit_other",[...Object.values(a),dtype],"zero",[]);
a=f.block("admit_other",[...four,["encoded_dtype","u64"]]);const otherdtype=f.call("rankn_masked_select_admit",[a.s,a.other,f.c(0)]);f.branch(f.cmp("ne",otherdtype,f.c(0)),"same_dtype",[...Object.values(a),otherdtype],"zero",[]);
a=f.block("same_dtype",[...four,["encoded_dtype","u64"],["other_dtype","u64"]]);f.branch(f.cmp("eq",a.encoded_dtype,a.other_dtype),"allocate",[a.s,a.condition,a.self,a.other,a.encoded_dtype],"shape_error",[a.s]);
a=f.block("allocate",[...four,["encoded_dtype","u64"]]);const cr=f.get(a.s,f.call("dptr",[a.s,a.condition])),sr=f.get(a.s,f.call("dptr",[a.s,a.self])),ar=f.get(a.s,f.call("dptr",[a.s,a.other])),firstRank=f.sel(f.cmp("ge",cr,sr),cr,sr),rank=f.sel(f.cmp("ge",firstRank,ar),firstRank,ar),size=f.add(f.c(256),f.mul(rank,f.c(32))),ctx=f.call("alloc",[a.s,size]),error=f.get(a.s,f.c(0));f.branch(f.cmp("eq",error,f.c(0)),"context",[...Object.values(a),rank,ctx,firstRank],"zero",[]);
a=f.block("context",[...four,["encoded_dtype","u64"],["rank","u64"],["ctx","u64"],["first_rank","u64"]]);const dt=f.sub(a.encoded_dtype,f.c(1)),width=f.call("dtype_width",[dt]),hold=f.get(a.s,f.c(80));f.put(a.s,a.ctx,0,hold);f.put(a.s,a.ctx,8,dt);f.put(a.s,a.ctx,16,width);f.put(a.s,a.ctx,24,a.self);f.put(a.s,a.ctx,32,a.condition);f.put(a.s,a.ctx,48,a.rank);f.put(a.s,a.ctx,56,f.c(0));f.put(a.s,a.ctx,168,a.other);f.put(a.s,a.ctx,176,f.c(0));
const cp=f.call("dptr",[a.s,a.condition]),sp=f.call("dptr",[a.s,a.self]),cRank=f.get(a.s,cp),sRank=f.get(a.s,sp),cShape=f.call("rankn_shape_base",[a.s,a.condition]),sShape=f.call("rankn_shape_base",[a.s,a.self]),temporary=f.add(f.at(a.ctx,256),f.mul(a.rank,f.c(16))),first=f.call("rankn_checked_broadcast_shape",[a.s,cRank,cShape,sRank,sShape,temporary]);f.branch(f.cmp("eq",first,f.add(a.first_rank,f.c(1))),"other_shape",[a.s,a.ctx,a.other,a.rank,a.first_rank,temporary],"shape_error",[a.s]);
a=f.block("other_shape",[["s","mutbuf"],["ctx","u64"],["other","u64"],["rank","u64"],["first_rank","u64"],["temporary","u64"]]);const op=f.call("dptr",[a.s,a.other]),oRank=f.get(a.s,op),oShape=f.call("rankn_shape_base",[a.s,a.other]),shape=f.at(a.ctx,256),combined=f.call("rankn_checked_broadcast_shape",[a.s,a.first_rank,a.temporary,oRank,oShape,shape]);f.branch(f.cmp("eq",combined,f.add(a.rank,f.c(1))),"count",[a.s,a.ctx,a.rank,shape],"shape_error",[a.s]);
a=f.block("count",[["s","mutbuf"],["ctx","u64"],["rank","u64"],["shape","u64"]]);const count=f.call("rankn_i64_binary_count",[a.s,a.rank,a.shape]);f.branch(f.cmp("ne",count,f.c(0)),"layout",[a.s,a.ctx,count],"zero",[]);
a=f.block("layout",[["s","mutbuf"],["ctx","u64"],["encoded_count","u64"]]);f.put(a.s,a.ctx,40,f.sub(a.encoded_count,f.c(1)));const layout=f.call("rankn_where_layout",[a.s,a.ctx]);f.branch(f.cmp("eq",layout,f.c(1)),"output",[a.s,a.ctx],"zero",[]);
a=f.block("output",[["s","mutbuf"],["ctx","u64"]]);const output=f.call("rankn_masked_scatter_output",[a.s,a.ctx]);f.branch(f.cmp("ne",output,f.c(0)),"validate",[a.s,a.ctx,output],"zero",[]);
a=f.block("validate",[["s","mutbuf"],["ctx","u64"],["node","u64"]]);const valid=f.call("rankn_masked_scatter_output_valid",[a.s,a.ctx,a.node]);f.branch(f.cmp("eq",valid,f.c(1)),"empty_gate",Object.values(a),"zero",[]);
const triple=[["s","mutbuf"],["ctx","u64"],["node","u64"]];
a=f.block("empty_gate",triple);const total=f.get(a.s,a.ctx,40);f.branch(f.cmp("eq",total,f.c(0)),"release",Object.values(a),"cache_condition",Object.values(a));
for(const [label,nodeOffset,cacheOffset,widthKind,next]of [["cache_condition",32,104,"bool","cache_self"],["cache_self",24,64,"value","cache_other"],["cache_other",168,184,"value","fill"]]){
 a=f.block(label,triple);const n=f.get(a.s,a.ctx,nodeOffset),w=widthKind==="bool"?f.c(1):f.get(a.s,a.ctx,16),cached=f.call("rankn_masked_select_cache",[a.s,a.ctx,n,f.c(cacheOffset),w]);f.branch(f.cmp("eq",cached,f.c(1)),next,Object.values(a),"zero",[]);
}
a=f.block("fill",triple);const filled=f.call("rankn_where_fill",[a.s,a.ctx]);f.branch(f.cmp("eq",filled,f.c(1)),"release",Object.values(a),"zero",[]);
a=f.block("release",triple);const ctxHold=f.get(a.s,a.ctx),released=f.call("hold_release",[a.s,ctxHold]),err=f.get(a.s,f.c(0)),ok=f.and(f.cmp("eq",released,f.c(1)),f.cmp("eq",err,f.c(0)));f.branch(ok,"done",[a.node],"zero",[]);
a=f.block("done",[["node","u64"]]);f.ret(a.node);f.err("shape_error",2);f.zero();out[f.name]=f.finish();
}
{
const before=parent.rankn_masked_scatter_command;
let after=before.replaceAll("rankn_masked_scatter_command","rankn_where_command").replaceAll("rankn_masked_scatter_tensor","rankn_where_tensor").replaceAll("rankn_masked_scatter_emit_response","rankn_where_emit_response");
const names={self:"condition",mask:"self",source:"other"};
after=after.replace(/\b[A-Za-z_]\w*\b/g,t=>t.split("_").map(x=>names[x]||x).join("_"));
const backnames={condition:"self",self:"mask",other:"source"};
let reversed=after.replace(/\b[A-Za-z_]\w*\b/g,t=>t.split("_").map(x=>backnames[x]||x).join("_")).replaceAll("rankn_where_command","rankn_masked_scatter_command").replaceAll("rankn_where_tensor","rankn_masked_scatter_tensor").replaceAll("rankn_where_emit_response","rankn_masked_scatter_emit_response");
if(reversed!==before)throw Error("complete command inverse");
out.rankn_where_command=after;derivations.rankn_where_command={before,after,identifier_map:names,complete_inverse_verified:true};
}
{
const before=parent.rankn_masked_scatter_emit_response;
if(before.split('"value":161').length!==2)throw Error("emitter opcode");
const after=before.replace("fn rankn_masked_scatter_emit_response(","fn rankn_where_emit_response(").replace('"value":161','"value":162');
out.rankn_where_emit_response=after;derivations.rankn_where_emit_response={before,after,complete_inverse_verified:after.replace("fn rankn_where_emit_response(","fn rankn_masked_scatter_emit_response(").replace('"value":162','"value":161')===before};
}
const beforeCommand=parent.command;
out.rankn_where_previous_command=beforeCommand.replace("fn command(","fn rankn_where_previous_command(");
const afterCommand=beforeCommand.replace('"value":161','"value":162').replaceAll('"function":"rankn_masked_scatter_command"','"function":"rankn_where_command"').replaceAll('"function":"rankn_masked_scatter_previous_command"','"function":"rankn_where_previous_command"');
return{out,derivations,beforeCommand,afterCommand};
})