function createVectorPrefixReview(H,A,need,encode){
"use strict";
const eq=(a,b)=>encode(a)===encode(b), id2=r=>{const p=H.identity(r);return {bytes:p.bytes,sha256:p.sha256};};
function arbitraryPrefix(before,after,effect){
const old=A.parse(before,effect.target),next=A.parse(after,effect.target);
need(old.head===next.head&&old.entry===next.entry,"whole prefix ABI and entry");
const gp=effect.F32_gate,gate=gp.gate,required=gp.required_original_tensor_arguments,rows=[],allprefix=new Set(),comparisons={};
need(required.length===1&&required[0]==="v1"&&effect.target==="vector_shape"&&gate==="b2","fixed single original vector guard");
for(const flag of [false,true]){
const truth={v1:flag};let env=Object.fromEntries(old.blocks[old.entry].params.map(([n])=>[n,["argument",n]])),node=old.entry;const visited=[],calls=[];
while(node!==gate){
need(!visited.includes(node),"acyclic original prefix");visited.push(node);allprefix.add(node);
for(const line of old.blocks[node].lines.slice(0,-1)){
const q=A.op(line),vals=q.args.map(a=>env[a]);
if(q.opcode==="const")env[q.name]=["constant",JSON.parse(q.annotation).value];
else if(q.opcode==="call"){
need(eq(JSON.parse(q.annotation),{function:"valid_f32"})&&vals.length===2&&vals[1][0]==="argument"&&Object.hasOwn(truth,vals[1][1]),"only complete original F32 guard call");
const arg=vals[1][1];need(!calls.includes(arg),"guard called once");calls.push(arg);env[q.name]=["guard",arg];
}else if(q.opcode==="compare.eq"||q.opcode==="compare.ne"){
const [a,b]=vals;let equal;
if(a[0]==="guard"&&eq(b,["constant",0]))equal=!truth[a[1]];
else if(b[0]==="guard"&&eq(a,["constant",0]))equal=!truth[b[1]];
else {need(a[0]==="constant"&&b[0]==="constant","only exact zero partition");equal=a[1]===b[1];}
env[q.name]=q.opcode==="compare.eq"?equal:!equal;comparisons[node+"::"+q.name]=line;
}else throw Error("unreviewed prefix operation");
}
let tr=A.term(old.blocks[node].lines.at(-1));if(Object.hasOwn(tr,"return")){node=null;break;}
if(Object.hasOwn(tr,"condition")){need(typeof env[tr.condition]==="boolean","symbolic guard comparison Boolean");tr=env[tr.condition]?tr.true:tr.false;}
const vals=tr.args.map(a=>env[a]);node=tr.edge;env=Object.fromEntries(old.blocks[node].params.map(([n],i)=>[n,vals[i]]));
}
need((node===gate)===flag,"gate iff arbitrary original guard is nonzero");
rows.push({zero_nonzero_assignment:truth,original_prefix_path:visited,guard_calls_in_order:calls,gate_reached:node===gate});
}
need(eq([...allprefix].sort(),gp.prefix_blocks),"whole original prefix set");
for(const n of allprefix)need(eq(next.blocks[n],old.blocks[n]),"each entire prefix block unchanged");
return {before:id2(before),after:id2(after),gate,required_arguments:required,whole_zero_comparisons:comparisons,rows,arbitrary_u64_guard_results_partitioned_only_by_zero:true,no_numeric_memory_native_execution:true};
}
return {arbitraryPrefix};
}
