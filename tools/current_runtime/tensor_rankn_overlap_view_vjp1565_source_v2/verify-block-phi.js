(function(U, original, revised, edits, functions){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function parse(text){
 const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(text);
 need(h,"function header");const blocks={},order=[];let block=null;
 for(const line of text.slice(h[0].length).trimEnd().split("\n")){
  if(line==="end")continue;
  const b=/^block (\w+)\(([^)]*)\)$/.exec(line);
  if(b){need(!(b[1]in blocks),"unique block");block={name:b[1],parameters:b[2]?b[2].split(",").map(p=>{const r=/^(\w+):(\w+)$/.exec(p);need(r,"typed parameter");return{name:r[1],type:r[2]}}):[],instructions:[],terminator:null};blocks[b[1]]=block;order.push(b[1]);continue}
  need(block&&!block.terminator,"ordered body");const t=line.trim();
  const m=/^([^=]+?) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(t);
  if(m){const definitions=m[1].split(",").map(x=>{const d=/^(\w+):(\w+)$/.exec(x);need(d,"typed result");return{name:d[1],type:d[2]}});block.instructions.push({text:line,definitions,op:m[2],arguments:m[3]?m[3].split(","):[],attributes:m[4]?JSON.parse(m[4]):null});continue}
  let edges=[],kind,condition=null,arguments1=[];
  let j=/^jump (\w+)\(([^)]*)\)$/.exec(t),br=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(t),r=/^ret\(([^)]*)\)$/.exec(t);
  if(j){kind="jump";edges=[{target:j[1],arguments:j[2]?j[2].split(","):[]}];}
  else if(br){kind="branch";condition=br[1];edges=[{target:br[2],arguments:br[3]?br[3].split(","):[]},{target:br[4],arguments:br[5]?br[5].split(","):[]}];}
  else if(r){kind="ret";arguments1=r[1]?r[1].split(","):[];}
  else throw Error("unknown line: "+line);
  block.terminator={text:line,kind,condition,arguments:arguments1,edges};
 }
 need(order.length&&order.includes(h[5]),"entry exists");
 return{name:h[1],header:h[0],parameters:h[2]?h[2].split(",").map(p=>p.split(":")[1]):[],results:h[3]?h[3].split(","):[],effects:h[4]?h[4].split(","):[],entry:h[5],blocks,order};
}
function signature(text){const m=/^fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)/.exec(text);need(m,"dependency signature");return{parameters:m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],results:m[2]?m[2].split(","):[]};}
function typed(fn,max){
 const rows=[];
 for(const name of fn.order){
  const b=fn.blocks[name],types={};need(b.parameters.length<=max,"fixed block parameter bound");
  for(const p of b.parameters){need(!(p.name in types),"unique param");types[p.name]=p.type}
  for(const i of b.instructions){
   const inputs=i.arguments.map(a=>{need(a in types,"block local defined operand");return types[a]});
   const output=i.definitions.map(d=>d.type);
   if(i.op==="call"){need(i.attributes&&i.attributes.function in functions,"known complete call body");const s=signature(functions[i.attributes.function]);need(eq(inputs,s.parameters)&&eq(output,s.results),"call types");}
   else if(i.op==="const"){need(!inputs.length&&output.length===1&&i.attributes&&Object.keys(i.attributes).length===1,"constant");}
   else if(i.op.startsWith("compare.")){need(inputs.length===2&&inputs[0]===inputs[1]&&eq(output,["bool"]),"compare types");}
   else if(i.op.startsWith("int.")){need(eq(inputs,["u64","u64"])&&eq(output,["u64"]),"integer operation types");}
   else if(i.op.startsWith("bool.")){need(eq(inputs,["bool","bool"])&&eq(output,["bool"]),"boolean operation types");}
   else if(i.op==="select"){need(inputs.length===3&&inputs[0]==="bool"&&inputs[1]===inputs[2]&&eq(output,[inputs[1]]),"select types");}
   else throw Error("unsupported checked opcode "+i.op);
   for(const d of i.definitions){need(!(d.name in types),"no redefinition");types[d.name]=d.type;}
  }
  const t=b.terminator;need(t,"one terminator");
  if(t.kind==="branch")need(types[t.condition]==="bool","typed branch condition");
  if(t.kind==="ret")need(eq(t.arguments.map(x=>types[x]),fn.results),"return types");
  for(const e of t.edges){need(e.target in fn.blocks,"target exists");need(eq(e.arguments.map(x=>types[x]),fn.blocks[e.target].parameters.map(x=>x.type)),"complete edge arity/type");rows.push({from:name,to:e.target,arguments:e.arguments,parameters:fn.blocks[e.target].parameters,types:e.arguments.map(x=>types[x])});}
 }
 return rows;
}
let f=original;for(const e of edits){need(f.split(e.before).length===2,"unique forward endpoint");f=f.replace(e.before,e.after)}need(f===revised,"complete forward");
let r=revised;for(const e of [...edits].reverse()){need(r.split(e.after).length===2,"unique inverse endpoint");r=r.replace(e.after,e.before)}need(r===original,"complete inverse");
const old=parse(original),now=parse(revised);need(old.header===now.header&&eq(old.order,now.order),"same signature, entry and block order");
const oldEdges=typed(old,17),newEdges=typed(now,16),width={loop:"av59",element:"av75",ok0:"av97",ok1:"av130",ok2:"av150"};
const dtype={loop:"av58",element:"av74",ok0:"av96",ok1:"av129",ok2:"av149"},added={ok0:'  av97:u64 = call(av96) {"function":"rankn_typed_view_vjp_dtype_width"}',ok1:'  av130:u64 = call(av129) {"function":"rankn_typed_view_vjp_dtype_width"}'};
const blocks=[],edges=[];
for(const name of old.order){
 const b=old.blocks[name],a=now.blocks[name],removed=width[name]??null,projected=b.parameters.filter(p=>p.name!==removed);
 need(eq(projected,a.parameters),"only exact width phi removed");
 let ai=a.instructions.slice();if(name in added){need(ai[0].text===added[name],"exact width recomputation first");ai=ai.slice(1);}
 need(eq(ai,b.instructions),"all existing instructions byte-identical");
 need(b.terminator.kind===a.terminator.kind&&b.terminator.condition===a.terminator.condition&&eq(b.terminator.arguments,a.terminator.arguments),"same branch conditions, returns");
 need(b.terminator.edges.length===a.terminator.edges.length,"edge count");
 for(let k=0;k<b.terminator.edges.length;k++){
  const be=b.terminator.edges[k],ae=a.terminator.edges[k];need(be.target===ae.target,"same target");
  const tp=old.blocks[be.target].parameters,at=width[be.target]?tp.findIndex(p=>p.name===width[be.target]):-1;
  const args=be.arguments.filter((_,i)=>i!==at);need(eq(args,ae.arguments),"edge is exact target parameter projection");
  let invariant=null;
  if(at>=0){
   need(at===4&&tp[3].name===dtype[be.target]&&tp[at].type==="u64","exact dtype/width pair");
   const sourceDtype=name==="scatter"?"av29":dtype[name],sourceWidth=name==="scatter"?"av30":width[name];
   need(be.arguments[3]===sourceDtype&&be.arguments[4]===sourceWidth,"every incoming edge carries same dtype-width invariant");
   if(name==="scatter")need(b.instructions.some(i=>i.text==='  av30:u64 = call(av29) {"function":"rankn_typed_view_vjp_dtype_width"}'),"invariant anchored by original computation");
   else need(b.parameters[3].name===sourceDtype&&b.parameters[4].name===sourceWidth,"inductive block parameter invariant");
   invariant={dtype_operand:sourceDtype,width_operand:sourceWidth,target_dtype:dtype[be.target],target_width:width[be.target],relationship:"width = rankn_typed_view_vjp_dtype_width(dtype)"};
  }
  edges.push({from:name,to:be.target,edge_index:k,old_arguments:be.arguments,new_arguments:ae.arguments,old_parameters:tp,new_parameters:now.blocks[be.target].parameters,removed_index:at>=0?at:null,all_remaining_operands_and_types_identical:true,width_invariant:invariant});
 }
 blocks.push({name,old_parameter_count:b.parameters.length,new_parameter_count:a.parameters.length,old_parameters:b.parameters,new_parameters:a.parameters,removed_parameter:removed,added_instruction:added[name]??null,old_instruction_count:b.instructions.length,new_instruction_count:a.instructions.length,original_instruction_sequence_unchanged:true,terminator_kind:b.terminator.kind,condition:b.terminator.condition});
}
const widthNames=["rankn_typed_view_vjp_dtype_width","dtype_width"];
const dependencyRows=widthNames.map(n=>{
 const text=functions[n],fn=parse(text);
 need(fn.parameters.every(x=>x==="u64")&&eq(fn.results,["u64"]),"width function cannot receive Owner/address buffer");
 const allowed=new Set(["const","compare.eq","bool.or","select","call"]);
 const calls=[];
 for(const b of Object.values(fn.blocks))for(const i of b.instructions){
  need(allowed.has(i.op),"width dependency is scalar-only");
  if(i.op==="call"){need(n==="rankn_typed_view_vjp_dtype_width"&&i.attributes.function==="dtype_width","closed scalar width dependency");calls.push(i.attributes.function);}
 }
 typed(fn,16);
 return{name:n,...U.pin(text),declared_effects:fn.effects,scalar_only_actual_instructions:true,no_buffer_argument:true,no_load_store_allocator_error_or_owner_instruction:true,complete_calls:calls};
});
return{schema:"scope.overlap1565.block-parameter-projection-proof.v1",status:"PASS_COMPLETE_TEXT_INVERSE_AND_ALL_EDGE_TYPE_PROJECTIONS",
execution:"V8 structural/source analysis only; no HIA interpreter, compiler, Tensor, model, Python parser or H",before:U.pin(original),after:U.pin(revised),whole_edits:edits.length,
fixed_parameter_limit:16,original_limit_violations:blocks.filter(b=>b.old_parameter_count>16).map(b=>({block:b.name,parameters:b.old_parameter_count})),
block_count:blocks.length,edge_count:edges.length,changed_edge_count:edges.filter(e=>e.removed_index!==null).length,
old_typed_edges:oldEdges.length,new_typed_edges:newEdges.length,blocks,edges,dependencies:dependencyRows,
width_invariant_induction:"scatter establishes width(dtype); six carried edges preserve the dtype and width pair, including the loop backedge. New ok0 and ok1 recompute the same function of the unchanged dtype. The other three removed width variables were used only on projected edges.",
scope_preserved:"copy branch, finite checks, add/rounding/load/store order, all branch conditions, error status and Owner call sequence are byte-identical. Two scalar width calls are the only added instructions. Existing conservative declared effects remain unchanged; purity is derived from both complete scalar bodies, not from the effect annotation.",
actual_SOURCE:null,actual_cold:null,actual_native:null};
})