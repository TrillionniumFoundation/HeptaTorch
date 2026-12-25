function auditBatchNormPhysicalScope(before,after,wholeBefore,wholeAfter,scopeBodies,originalBodies,H,F,A,G,need,equal){
"use strict";
const BN="tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/";
const TR="tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/";
const S="continuation/batchnorm_vector_scope_succession_v1/";
const raw=p=>{need(Object.hasOwn(scopeBodies,p)||Object.hasOwn(originalBodies,p),"whole fixed scope body:"+p);return scopeBodies[p]??originalBodies[p];};
const id2=s=>{const p=H.identity(s);return{bytes:p.bytes,sha256:p.sha256};};
const E=JSON.parse(raw(BN+"SOURCE_INDEX.json")),V=E.variants["batchnorm-branch"],scope=JSON.parse(raw(BN+V.scope.path));
need(V.proof_kind==="batchnorm"&&equal(Object.keys(V.changed),["batchnorm_eval"])&&Object.keys(V.scope_functions).length===15,"exact original one-target15helper scope");
need(equal(before.order,after.order)&&equal(before.signatures,after.signatures)&&equal(wholeBefore.owners,wholeAfter.owners),"whole actual state ABI,order andownership");
for(const n of before.order)need(n==="batchnorm_eval"||before.definitions[n]===after.definitions[n],"complete non-BN current body:"+n);
need(wholeBefore.owners.batchnorm_eval===scope.owner&&scope.owner==="scan3920v1_19","actual BN owner");
const [projected,effect]=A.batchnorm(before.definitions.batchnorm_eval);
need(projected===after.definitions.batchnorm_eval&&projected===raw(BN+V.changed.batchnorm_eval.after.path),"original whole BN projection");
need(G.encode(effect,true)+"\n"===raw(BN+V.changed.batchnorm_eval.effect.path),"entire original BN effect byte equality");
need(effect.before_nonterminator_instructions===79&&effect.after_nonterminator_instructions===79,"all79 original BN nonterminators");
need(equal(effect.removed_blocks,["b6","b8","b12","b16"])&&effect.changed_terminator_blocks.length===7,"original four removed blocks and seven terminators");
for(const d of["before_dominators","after_dominators"])for(const n of effect.changed_terminator_blocks)need(["b0","b2","b4"].every(x=>effect[d][n].includes(x)),"every route dominated by original F32/rank guards");
const vectorBefore=raw(TR+"functions/before/vector_shape.hepta"),vectorAfter=raw(TR+"functions/after/vector_shape.hepta");
const [vector,vectorEffect]=A.vectorShape(vectorBefore);
need(vector===vectorAfter&&G.encode(vectorEffect,true)+"\n"===raw(TR+"effects/vector_shape.json"),"complete original8381-byte vector projection effect");
need(vectorBefore===raw(BN+"scope-functions/vector_shape.hepta")&&vectorBefore.length===1042&&vectorAfter.length===989,"exact1042to989helper succession");
need(before.definitions.vector_shape===vectorAfter&&after.definitions.vector_shape===vectorAfter&&wholeBefore.owners.vector_shape==="scan3920v1_19","real current vector unchanged in both physical maps");
const oldV=A.parse(vectorBefore,"vector_shape"),newV=A.parse(vectorAfter,"vector_shape");
A.typed(oldV);A.typed(newV);A.dominators(oldV);A.dominators(newV);
need(oldV.head===newV.head&&oldV.entry===newV.entry,"whole vector ABI and entry");
const calls=p=>Object.values(p.blocks).flatMap(b=>b.lines.slice(0,-1).filter(x=>x.includes(" = call(")));
need(equal(calls(oldV),calls(newV))&&calls(oldV).length===5,"five original full vector calls retained");
const gp=vectorEffect.F32_gate,gate=gp.gate,required=gp.required_original_tensor_arguments,rows=[],allprefix=new Set,comparisons={};
for(let k=0;k<2**required.length;k++){
 const flags=required.map((_,i)=>!!(k&(1<<(required.length-1-i)))),truth=Object.fromEntries(required.map((n,i)=>[n,flags[i]]));
 let env=Object.fromEntries(oldV.blocks[oldV.entry].params.map(([n])=>[n,["argument",n]])),node=oldV.entry;const visited=[],guardCalls=[];
 while(node!==gate){
  need(!visited.includes(node),"original arbitrary-u64 prefix acyclic");visited.push(node);allprefix.add(node);
  for(const line of oldV.blocks[node].lines.slice(0,-1)){
   const q=A.op(line),vals=q.args.map(n=>env[n]);
   if(q.opcode==="const")env[q.name]=["constant",JSON.parse(q.annotation).value];
   else if(q.opcode==="call"){
    need(q.annotation==='{"function":"valid_f32"}'&&vals.length===2&&vals[1][0]==="argument"&&Object.hasOwn(truth,vals[1][1]),"only original arbitrary-u64 valid_f32 guard");
    const arg=vals[1][1];need(!guardCalls.includes(arg),"original guard once");guardCalls.push(arg);env[q.name]=["guard",arg];
   }else if(q.opcode==="compare.eq"||q.opcode==="compare.ne"){
    const[a,b]=vals;let eq;
    if(a[0]==="guard"&&equal(b,["constant",0]))eq=!truth[a[1]];
    else if(b[0]==="guard"&&equal(a,["constant",0]))eq=!truth[b[1]];
    else{need(a[0]==="constant"&&b[0]==="constant","complete original zero partition");eq=a[1]===b[1];}
    env[q.name]=q.opcode==="compare.eq"?eq:!eq;comparisons[node+"::"+q.name]=line;
   }else need(false,"unexpected original prefix opcode");
  }
  let tr=A.term(oldV.blocks[node].lines.at(-1));if(Object.hasOwn(tr,"return")){node=null;break;}
  if(tr.condition){need(typeof env[tr.condition]==="boolean","original prefix branch exact bool");tr=env[tr.condition]?tr.true:tr.false;}
  const vals=tr.args.map(n=>env[n]);node=tr.edge;env=Object.fromEntries(oldV.blocks[node].params.map(([n],i)=>[n,vals[i]]));
 }
 need((node===gate)===flags.every(Boolean),"all arbitrary guard results partitioned only at zero");
 rows.push({zero_nonzero_assignment:truth,original_prefix_path:visited,guard_calls_in_order:guardCalls,gate_reached:node===gate});
}
need(equal([...allprefix].sort(),gp.prefix_blocks),"complete original prefix block domain");
for(const n of allprefix)need(equal(oldV.blocks[n],newV.blocks[n]),"whole original prefix block retained");
const prefix={before:id2(vectorBefore),after:id2(vectorAfter),gate,required_arguments:required,whole_zero_comparisons:comparisons,rows,arbitrary_u64_guard_results_partitioned_only_by_zero:true,no_numeric_memory_native_execution:true};
need(G.encode(prefix,true)+"\n"===raw(S+"vector-arbitrary-prefix.json"),"whole942-byte original arbitrary-u64 prefix proof");
const target=before.definitions.batchnorm_eval;
need(equal(id2(target),scope.target)&&target.split("block b4")[0]===after.definitions.batchnorm_eval.split("block b4")[0],"full pre-gate BNprefix and scope target");
need(target.split("block b1")[0].includes('{"function":"valid_f32"}')&&target.includes('v27:u64 = const() {"value":2}\n  v28:bool = compare.lt(v26,v27)\n  branch v28 b3(v17) b4('),"original F32 and lower-rank gates");
const defs=before.definitions;
need(defs.valid_f32.includes('{"function":"valid"}')&&defs.valid_f32.includes('{"function":"tensor_dtype"}')&&defs.valid_f32.includes('v11:u64 = const() {"value":0}\n  v12:bool = compare.ne(v10,v11)\n  branch v12 b3(v7) b4(v7)'),"original dtype0-only guard body");
need(defs.valid.includes('v6:u64 = const() {"value":4}\n  v7:bool = compare.gt(v5,v6)\n  branch v7 refuse(s_inspect)')&&defs.tensor_dtype.includes('v3:u64 = const() {"value":576}'),"original rank bound and metadata field");
need(defs.vector_shape.includes('{"function":"valid_f32"}')&&defs.vector_shape.includes('v15:u64 = const() {"value":1}'),"actual vector F32 and rank1 guards");
need(equal(Object.keys(scope.scope_helpers).sort(),Object.keys(V.scope_functions).sort()),"all15originalhelper descriptors");
const scopeFunctions={};
for(const n of [...new Set([...Object.keys(V.scope_functions),"batchnorm_eval"])].sort()){
 const body=defs[n],following=after.definitions[n];
 scopeFunctions[n]={owner:wholeBefore.owners[n],before:H.identity(body),after:H.identity(following)};
 if(n==="batchnorm_eval")continue;
 const original=raw(BN+V.scope_functions[n].path);
 need(equal(id2(original),scope.scope_helpers[n]),"original whole helper descriptor:"+n);
 need(body===(n==="vector_shape"?vectorAfter:original)&&following===body,"real current whole scope helper:"+n);
}
function allCallers(whole){
 const actual={batchnorm_eval:{}},vector={},logical={};
 for(const[unit,p]of Object.entries(whole.units))for(const[caller,body]of Object.entries(p.definitions)){
  const counts={};for(const t of p.callSites[caller]){(logical[t]??=new Set).add(caller);if(t==="batchnorm_eval"||t==="vector_shape")counts[t]=(counts[t]||0)+1;}
  for(const[t,count]of Object.entries(counts)){
   const sig=p.signatures[caller],row={function:id2(body),call_count:count,typed_ABI:[sig[0],sig[1],sig[2].slice().sort()]};
   (t==="batchnorm_eval"?actual.batchnorm_eval:vector)[unit+"::"+caller]=row;
  }
 }
 return{actual,vector,logical:Object.fromEntries(Object.entries(logical).map(([n,v])=>[n,[...v].sort()]))};
}
const bc=allCallers(wholeBefore),ac=allCallers(wholeAfter);
need(equal(bc.actual,ac.actual)&&equal(bc.logical,ac.logical),"all64 actual incoming callers and complete graph edges unchanged");
const originalCallers=JSON.parse(raw(BN+V.all_unit_callers.path));
const byteTuple=a=>"("+a.map(t=>{need(/^[A-Za-z_][A-Za-z_0-9]*$/.test(t),"original ABI token");return "b'"+t+"'";}).join(", ")+(a.length===1?",":"")+")";
const originalABIView={batchnorm_eval:Object.fromEntries(Object.entries(bc.actual.batchnorm_eval).map(([k,r])=>[k,{...r,typed_ABI:"("+r.typed_ABI.map(byteTuple).join(", ")+")"}]))};
need(equal(originalABIView,originalCallers)&&Object.keys(bc.actual.batchnorm_eval).length===1,"entire original all-unit BN caller record including Python bytes-tuple ABI repr");
need(equal(Object.keys(bc.actual.batchnorm_eval).sort(),Object.keys(scope.all_actual_unit_callers).sort()),"all original BN caller keys");
for(const[n,row]of Object.entries(scope.all_actual_unit_callers))need(equal(bc.actual.batchnorm_eval[n].function,row.function),"whole original BNcaller");
const reverse={};for(const[n,ts]of Object.entries(before.calls))for(const t of ts)(reverse[t]??=new Set).add(n);
for(const[n,row]of Object.entries(scope.direct_protocol_caller)){
 need(equal(row.function,id2(defs[n]))&&row.owner===wholeBefore.owners[n],"entire original direct protocol caller");
 need(equal(row.direct_callers,[...(reverse[n]??[])].sort())&&equal(row.calls,before.calls[n].slice().sort()),"all actual direct/reverse protocol caller edges");
}
const typed={before:F.auditSelectedCalls(before,["batchnorm_eval"],need,equal),after:F.auditSelectedCalls(after,["batchnorm_eval"],need,equal)};
return{scope_functions:scopeFunctions,actual_complete_before_callers:bc.actual,actual_complete_after_callers:ac.actual,current_vector_callers:bc.vector,complete_caller_edge_changes:{},complete_BatchNorm_effect_identity:H.identity(G.encode(effect,true)+"\n"),complete_vector_effect_identity:H.identity(G.encode(vectorEffect,true)+"\n"),complete_arbitrary_prefix_identity:H.identity(G.encode(prefix,true)+"\n"),typed,original15helper_scope_preserved:true,real_physical_before_and_after:true,seven_function_stage_absent:true,CPython_executed:false,native_executed:false};
}
