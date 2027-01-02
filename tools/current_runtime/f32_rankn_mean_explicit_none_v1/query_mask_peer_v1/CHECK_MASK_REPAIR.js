function reviewMaskRepair(C, relationRaw, finalPatchRaw, compilerRaw) {
"use strict";
const need=C.need, pin=s=>C.pin(C.bytes(s));
const rel=JSON.parse(relationRaw), patch=JSON.parse(finalPatchRaw);
const eqPin=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha===b.git_blob_sha;
need(pin(relationRaw).git_blob_sha==="5a34338f9217b3fa3aa790735ff36f46eb006c97","complete relation identity");
need(pin(finalPatchRaw).git_blob_sha==="91afb89c40076749d84e28e0c31e7eb438454ef8","complete final PATCH identity");
need(pin(compilerRaw).git_blob_sha==="a7807a93e9c5c7f01b0963feabab17d02551ca16","complete frozen compiler identity");
need(eqPin(pin(rel.before_body),rel.before)&&eqPin(pin(rel.after_body),rel.after),"full body pins");
need(patch.changed.native_f32_owned_graph_query_r46_v1.after===rel.after_body,"final PATCH uses exact reviewed body");
const countOccurrence=(s,x)=>s.split(x).length-1;
need(countOccurrence(rel.before_body,rel.old_dispatch)===1&&countOccurrence(rel.after_body,rel.new_dispatch)===1,"one complete dispatch block each");
need(rel.before_body.replace(rel.old_dispatch,rel.new_dispatch)===rel.after_body,"whole function forward equality");
need(rel.after_body.replace(rel.new_dispatch,rel.old_dispatch)===rel.before_body,"whole function inverse equality");
need(rel.before_body.split("\n")[0]===rel.after_body.split("\n")[0],"ABI unchanged");
function census(body) {
  const names=new Map(), resultNames=[], parameterNames=[];
  const add=(name,type,kind)=>{need(!names.has(name),"unique global SSA definition "+name);names.set(name,{type,kind});};
  for(const line of body.split("\n")) {
    let m=line.match(/^block ([A-Za-z_]\w*)\((.*)\)$/);
    if(m){if(m[2])for(const entry of m[2].split(",")){const n=entry.match(/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/);need(n,"typed block parameter");add(n[1],n[2],"block_parameter");parameterNames.push(n[1]);}continue;}
    const i=line.indexOf(" = ");if(i>=0)for(const entry of line.slice(0,i).trim().split(",")){const n=entry.match(/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/);need(n,"typed assignment result");add(n[1],n[2],"assignment_result");resultNames.push(n[1]);}
  }
  const typed=new Set([...body.matchAll(/\b([A-Za-z_]\w*):(?:u64|i64|usize|isize|u32|i32|u16|i16|u8|i8|bool|mutbuf|readbuf|ownedbuf|borrowedbuf)\b/g)].map(x=>x[1]));
  need(typed.size===names.size&&[...typed].every(n=>names.has(n)),"all typed names match independent definition census");
  return {assignment_results:resultNames.length,block_parameters:parameterNames.length,unique_names:names.size,names:[...names.keys()],overflow_names:[...names.keys()].slice(2048)};
}
const before=census(rel.before_body),after=census(rel.after_body);
need(before.unique_names===2051&&after.unique_names===2044,"independent 2051 to 2044 census");
need(before.assignment_results-after.assignment_results===7&&before.block_parameters===after.block_parameters,"exact seven-result reduction");
const a=rel.old_dispatch.trimEnd().split("\n"),b=rel.new_dispatch.trimEnd().split("\n");
need(a[0]===b[0]&&a[a.length-1]===b[b.length-1],"same block inputs and ordered branch targets/arguments");
const branch=a[a.length-1].match(/^  branch ([A-Za-z_]\w*) sg_request\(([^)]*)\) real_graph_query_entry\(([^)]*)\)$/);
need(branch,"unchanged original branch");
const MAX=(1n<<64n)-1n, input={op:"input",name:"sg_dispatch_action",type:"u64"};
function parseBlock(lines) {
  const env=new Map([[input.name,input]]),definitions=[];
  for(const line of lines.slice(1,-1)) {
    const m=line.match(/^  ([A-Za-z_]\w*):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: \{"value":([0-9]+)\})?$/);
    need(m,"pure total scalar operation syntax");
    const name=m[1],type=m[2],op=m[3],args=m[4]?m[4].split(",").map(n=>{need(env.has(n),"defined scalar input "+n);return env.get(n);}):[];
    need(!env.has(name),"unique dispatch result");
    let value;
    if(op==="const"){need(type==="u64"&&args.length===0&&m[5]!==undefined,"u64 const");const n=BigInt(m[5]);need(n>=0n&&n<=MAX,"full uint64 decimal constant");value={op:"const",value:n,type};}
    else if(op==="compare.eq"){need(type==="bool"&&args.length===2&&args[0].type===args[1].type,"typed equality");value={op,args,type};}
    else if(op==="bool.or"){need(type==="bool"&&args.length===2&&args.every(x=>x.type==="bool"),"typed Boolean OR");value={op,args,type};}
    else if(op==="bit.and"){need(type==="u64"&&args.length===2&&args.every(x=>x.type==="u64"),"typed unsigned AND");value={op,args,type};}
    else throw Error("unsupported/non-total dispatch operation "+op);
    definitions.push(name);env.set(name,value);
  }
  need(env.has(branch[1])&&env.get(branch[1]).type==="bool","Boolean branch predicate");
  return {predicate:env.get(branch[1]),definitions,operations:lines.length-2};
}
const old=parseBlock(a),next=parseBlock(b);
function solve(expr) {
  if(expr.op==="bool.or")return [...new Set(expr.args.flatMap(solve).map(String))].map(BigInt).sort((x,y)=>x<y?-1:x>y?1:0);
  need(expr.op==="compare.eq","predicate equality");
  let [x,y]=expr.args;if(x.op==="const")[x,y]=[y,x];
  need(y.op==="const"&&y.type==="u64","constant comparison");
  if(x.op==="input")return [y.value];
  need(x.op==="bit.and","masked equality");
  let [v,m]=x.args;if(v.op==="const")[v,m]=[m,v];
  need(v.op==="input"&&m.op==="const","mask uses original full u64 action");
  const mask=m.value,target=y.value;
  if((target & (MAX^mask))!==0n)return [];
  const free=[];for(let bit=0;bit<64;bit++)if((mask&(1n<<BigInt(bit)))===0n)free.push(bit);
  need(free.length<=8,"bounded symbolic free-bit expansion");
  let solutions=[target];for(const bit of free)solutions=solutions.flatMap(z=>[z,z|(1n<<BigInt(bit))]);
  return solutions.sort((x,y)=>x<y?-1:x>y?1:0);
}
const oldSolutions=solve(old.predicate),newSolutions=solve(next.predicate);
need(JSON.stringify(oldSolutions.map(String))==='["4","5","6","7"]',"actual old exhaustive solution set");
need(JSON.stringify(newSolutions.map(String))===JSON.stringify(oldSolutions.map(String)),"all 64-bit inputs have equivalent branch predicate");
const removed=old.definitions.filter(n=>!next.definitions.includes(n)),outside=rel.before_body.replace(rel.old_dispatch,"");
for(const name of removed)need(!new RegExp("\\b"+name+"\\b").test(outside),"removed SSA result has no external consumer");
const pureOps={old:old.operations,new:next.operations};
need(pureOps.old===11&&pureOps.new===4,"11 total scalar assignments to 4");
function evaluate(expr,value) {
  if(expr.op==="input")return value;
  if(expr.op==="const")return expr.value;
  const [x,y]=expr.args.map(e=>evaluate(e,value));
  if(expr.op==="bit.and")return x&y;
  if(expr.op==="compare.eq")return x===y;
  if(expr.op==="bool.or")return x||y;
  throw Error("unexpected scalar evaluator operation");
}
const negativeControls=[
 ["high_bits_discarded",rel.new_dispatch.replace("18446744073709551612","252"),260n],
 ["extra_low_bit_cleared",rel.new_dispatch.replace("18446744073709551612","18446744073709551608"),4n],
 ["wrong_compared_group",rel.new_dispatch.replace('{"value":4}','{"value":0}'),0n]
].map(([name,s,witness])=>{const mutant=parseBlock(s.trimEnd().split("\n")).predicate;const oldResult=evaluate(old.predicate,witness),mutantResult=evaluate(mutant,witness);need(oldResult!==mutantResult,"semantic mutant actual counterexample "+name);return{name,rejected:true,witness_uint64:String(witness),old_result:oldResult,mutant_result:mutantResult};});
const starts=[...compilerRaw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],defs={};for(let i=0;i<starts.length;i++)defs[starts[i][1]]=compilerRaw.slice(starts[i].index,starts[i+1]?.index??compilerRaw.length);
need(defs.parse_function.includes("put(w, 480, 0)")&&defs.parse_function.includes("fill_range(w, 1447440, 49152, 0)"),"original per-function table reset");
need(defs.read_value_name.includes("if index >= 2048:\n                return fail(w, 37)"),"unchanged 2048 interning bound");
need(defs.define.includes("if v >= 2048 or t == 0 or t > 16:")&&defs.variable.includes("if v >= 2048:"),"unchanged definition/use bounds");
return {schema:"heptatorch.mean-query-mask-independent-static-review.v1",status:"PASS_FULL_UINT64_PREDICATE_AND_COMPLETE_FUNCTION_INVERSE",inputs:{relation:pin(relationRaw),final_patch:pin(finalPatchRaw),compiler:pin(compilerRaw)},before:{pin:rel.before,assignment_results:before.assignment_results,block_parameters:before.block_parameters,unique_names:before.unique_names,overflow_names:before.overflow_names},after:{pin:rel.after,assignment_results:after.assignment_results,block_parameters:after.block_parameters,unique_names:after.unique_names,remaining_names:2048-after.unique_names},unchanged_full_function_except_dispatch:true,unchanged_ABI_and_ordered_branch_arguments:true,whole_forward_inverse_equal:true,pure_total_assignments:pureOps,all_uint64_exact_accepted_values:newSolutions.map(String),proof:"A masked equality fixes each set-mask bit to the corresponding target bit. The actual mask sets bits 2..63 and clears bits 0..1; target 4 satisfies every fixed bit. Only the two free bits vary, yielding exactly 4,5,6,7 over all 2^64 inputs. Constants are parsed directly from their decimal lexical digits as BigInt, never through a floating-point JSON number.",removed_SSA_values_no_external_consumers:removed,negative_controls:negativeControls,original_limit:2048,original_limit_modified:false,compiler_or_native_or_VM_executed:false,original_2af2_failure_preserved:true,scope_limit:"Pure Git/static V8 review only. This does not claim a successful candidate compiler run or grant SOURCE/native/MACHINE/application qualification."};
}