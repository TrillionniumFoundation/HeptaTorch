"use strict";
function generateMseF64QueueBridge(B, input) {
 const A=s=>s? s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]):[];
 const F=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);
 const out={}, edits=[];
 function change(raw,from,to,label){if(raw.split(from).length!==2)throw Error("unique complete literal "+label);const after=raw.replace(from,to);if(after.replace(to,from)!==raw)throw Error("whole inverse "+label);edits.push({label,offset:raw.indexOf(from),before:from,after:to});return after;}
 let f=B("mse_f64_v1_private_gradient",A("s node scratch")),a=f.block("start"),g=f.call("f64ad_geometry",[a.s,a.node]),ok=f.b("compare.eq",[g,f.c(1)]),scratch=f.b("compare.eq",[a.scratch,f.c(0)]);ok=f.b("bool.and",[ok,scratch]);f.branch(ok,"fields",[a.s,a.node],"no",[]);
 a=f.block("fields",A("s node"));const p=f.call("dptr",[a.s,a.node]);let z=f.c(0);
 const geometric=new Set([0,8,16,64,96,104,112,120,128,136,144,152,192,200,216,224,232,240,304,320,576]);
 for(let offset=0;offset<672;offset+=8)if(!geometric.has(offset))z=f.u("bit.or",[z,F(f,a.s,p,offset)]);
 const raw=F(f,a.s,p,200);ok=f.b("compare.eq",[z,f.c(0)]);ok=f.b("bool.and",[ok,f.b("compare.le",[raw,f.c(2)])]);f.ret(f.op("u64","select",[ok,f.c(1),f.c(0)]));f.block("no",[]);f.ret(f.c(0));out.gradient=f.end();
 f=B("mse_f64_v1_accumulate_fill",A("s left right output action"));a=f.block("start");ok=f.b("compare.eq",[a.left,a.output]);ok=f.b("bool.and",[ok,f.b("compare.eq",[a.action,f.c(1)])]);let shape=f.call("gradient_shape_matches",[a.s,a.left,a.right]);ok=f.b("bool.and",[ok,f.b("compare.eq",[shape,f.c(1)])]);f.branch(ok,"begin",[a.s,a.left,a.right],"bad",[a.s]);
 a=f.block("begin",A("s left right"));let dp=f.call("dptr",[a.s,a.left]),count=F(f,a.s,dp,8);f.jump("loop",[a.s,a.left,a.right,count,f.c(0)]);
 a=f.block("loop",A("s left right count index"));f.branch(f.b("compare.lt",[a.index,a.count]),"word",Object.values(a),"yes",[]);
 a=f.block("word",A("s left right count index"));let lw=f.call("tget",[a.s,a.left,a.index]),rw=f.call("tget",[a.s,a.right,a.index]),sum=f.call("add64",[lw,rw]),at=f.call("taddr",[a.s,a.left,a.index]),written=f.call("typed_store",[a.s,at,f.c(8),sum]);f.branch(f.b("compare.eq",[written,f.c(1)]),"loop",[a.s,a.left,a.right,a.count,f.u("int.add.wrap",[a.index,f.c(1)])],"zero",[]);
 f.block("yes",[]);f.ret(f.c(1));f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(9)]));out.fill=f.end();
 f=B("mse_f64_v1_partial_sum",A("s left right"));a=f.block("start");let lg=f.call("mse_f64_v1_private_gradient",[a.s,a.left,f.c(0)]),rg=f.call("mse_f64_v1_private_gradient",[a.s,a.right,f.c(0)]);shape=f.call("gradient_shape_matches",[a.s,a.left,a.right]);ok=f.b("compare.eq",[lg,f.c(1)]);ok=f.b("bool.and",[ok,f.b("compare.eq",[rg,f.c(1)])]);ok=f.b("bool.and",[ok,f.b("compare.eq",[shape,f.c(1)])]);f.branch(ok,"allocate",Object.values(a),"bad",[a.s]);
 a=f.block("allocate",A("s left right"));let result=f.call("f64ad_empty_like",[a.s,a.left]);f.branch(f.b("compare.ne",[result,f.c(0)]),"begin",[a.s,a.left,a.right,result],"zero",[]);
 a=f.block("begin",A("s left right result"));dp=f.call("dptr",[a.s,a.left]);count=F(f,a.s,dp,8);f.jump("loop",[a.s,a.left,a.right,a.result,count,f.c(0)]);
 a=f.block("loop",A("s left right result count index"));f.branch(f.b("compare.lt",[a.index,a.count]),"word",Object.values(a),"validate",[a.s,a.result]);
 a=f.block("word",A("s left right result count index"));lw=f.call("tget",[a.s,a.left,a.index]);rw=f.call("tget",[a.s,a.right,a.index]);sum=f.call("add64",[lw,rw]);at=f.call("taddr",[a.s,a.result,a.index]);written=f.call("typed_store",[a.s,at,f.c(8),sum]);f.branch(f.b("compare.eq",[written,f.c(1)]),"loop",[a.s,a.left,a.right,a.result,a.count,f.u("int.add.wrap",[a.index,f.c(1)])],"zero",[]);
 a=f.block("validate",A("s result"));g=f.call("mse_f64_v1_private_gradient",[a.s,a.result,f.c(0)]);f.branch(f.b("compare.eq",[g,f.c(1)]),"done",[a.result],"bad",[a.s]);a=f.block("done",A("result"));f.ret(a.result);f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(9)]));out.sum=f.end();
 let rawDeposit=input.deposit;
 rawDeposit=change(rawDeposit,"fn ranknf64partialversion_deposit(","fn mse_f64_v1_deposit(","independent private queue name");
 const substitutions=[
 ['{"function":"ranknmmad3128_gradient"}','{"function":"mse_f64_v1_private_gradient"}',2],
 ['{"function":"ranknmmad3128_shape_equal"}','{"function":"gradient_shape_matches"}',1],
 ['  v26:u64 = const() {"value":1}\n  v27:bool = compare.le(v25,v26)\n','  v26:u64 = const() {"value":2}\n  v27:bool = compare.le(v25,v26)\n',1],
 ['{"function":"ranknmmad3128_accumulate_fill"}','{"function":"mse_f64_v1_accumulate_fill"}',1],
 ['{"function":"ranknf64partialversion_sum"}','{"function":"mse_f64_v1_partial_sum"}',1]];
 for(const [from,to,countExpected] of substitutions){if(rawDeposit.split(from).length-1!==countExpected)throw Error("exact occurrence "+from);for(let k=0;k<countExpected;k++){const at=rawDeposit.indexOf(from);const after=rawDeposit.slice(0,at)+to+rawDeposit.slice(at+from.length);if(after.slice(0,at)+from+after.slice(at+to.length)!==rawDeposit)throw Error("coordinate inverse");edits.push({label:"queue scalar/ownership bridge "+from,offset:at,before:from,after:to});rawDeposit=after;}}
 let restore=rawDeposit;for(const e of [...edits].reverse()){if(restore.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("reverse coordinate");restore=restore.slice(0,e.offset)+e.before+restore.slice(e.offset+e.after.length);}if(restore!==input.deposit)throw Error("whole original deposit recovered");
 out.deposit=rawDeposit;
 const consumerEdits=[], consumers={};
 for(const [key,body]of Object.entries(input.consumers)){let after=body;const changes=[];let old='{"function":"ranknf64partialversion_deposit"}',replacement='{"function":"mse_f64_v1_deposit"}';for(let at=after.indexOf(old);at>=0;at=after.indexOf(old)){changes.push({offset:at,before:old,after:replacement});after=after.slice(0,at)+replacement+after.slice(at+old.length);}
 if(key==="apply"){old='{"function":"ranknf64partialversion_leaf"}';replacement='{"function":"f64binaryad_computed_leaf"}';const at=after.indexOf(old);if(at<0||after.indexOf(old,at+1)>=0)throw Error("whole leaf route");changes.push({offset:at,before:old,after:replacement});after=after.slice(0,at)+replacement+after.slice(at+old.length);}
 let before=after;for(const e of [...changes].reverse()){if(before.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("consumer reverse");before=before.slice(0,e.offset)+e.before+before.slice(e.offset+e.after.length);}if(before!==body)throw Error("complete consumer inverse "+key);consumers[key]=after;consumerEdits.push({key,before:body,after,edits:changes});}
 return {functions:out,deposit_derivation:{before:input.deposit,after:rawDeposit,edits},consumers,consumer_derivations:consumerEdits};
}
