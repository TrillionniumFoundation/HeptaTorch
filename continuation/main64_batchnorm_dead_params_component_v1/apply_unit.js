function createBatchNormDeadParameterUnitComposer(H) {
"use strict";
const FIXED={
  "before_unit": {
    "path": "continuation/main64_batchnorm_dead_params_component_v1/before/units/scan3920v1_19.hepta",
    "blob_sha": "1317ad56718435b42f5d42a6c7d4c7e9163ae59f",
    "bytes": 404775,
    "sha256": "1c740987392589e819b2fb7bfdd7010734ad7934abf11a92311e2636e5560e5c"
  },
  "after_unit": {
    "path": "continuation/main64_batchnorm_dead_params_component_v1/after/units/scan3920v1_19.hepta",
    "blob_sha": "93eda3d60f5a20d55c5d89e7caac86d5563ba451",
    "bytes": 404726,
    "sha256": "7291b8490e531a5d17ff5b14a941ab3216a3d1070c123957499215df8a5c8c9f"
  },
  "before_function": {
    "path": "continuation/main64_batchnorm_dead_params_component_v1/before/functions/batchnorm_eval.hepta",
    "blob_sha": "0964e0f49821509fab7a038d7272cf917efa3d34",
    "bytes": 6333,
    "sha256": "7d1ca7b6b4230e0137c706ef4622cfa8a6265554be7dd156251184539ec99b3b"
  },
  "after_function": {
    "path": "continuation/main64_batchnorm_dead_params_component_v1/after/functions/batchnorm_eval.hepta",
    "blob_sha": "462ac516e62df1481590372ad682097a23f4cead",
    "bytes": 6284,
    "sha256": "31171fc943e713f47956369db8bd437ec322a3dbc64e2652fbcdbe4e9483e31b"
  }
};
const EDITS=[
  {
    "before": "block b13(v148:mutbuf)\n",
    "after": "block b13()\n"
  },
  {
    "before": "block b21(v250:mutbuf)\n",
    "after": "block b21()\n"
  },
  {
    "before": "block b26(v306:mutbuf)\n",
    "after": "block b26()\n"
  },
  {
    "before": "  branch v122 b13(v106) b11(",
    "after": "  branch v122 b13() b11("
  },
  {
    "before": "  branch v147 b13(v123) b14(",
    "after": "  branch v147 b13() b14("
  },
  {
    "before": "  branch v249 b21(v227) b23(",
    "after": "  branch v249 b21() b23("
  },
  {
    "before": "  branch v305 b26(v283) b28(",
    "after": "  branch v305 b26() b28("
  }
];
function need(ok, label) { if (!ok) throw Error(label); }
function eq(a,b) { return JSON.stringify(a)===JSON.stringify(b); }
function check(raw,pin) { const got=H.identity(raw); need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete identity "+pin.path); return got; }
function one(raw,before,after) { need(raw.split(before).length===2&&!raw.includes(after),"unique literal"); return raw.replace(before,after); }
function functions(raw) {
 const starts=[...raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^)]*\)\n/gm)];
 need(starts.length>0,"whole unit definitions");
 const out=new Map();
 for(let i=0;i<starts.length;i++){const name=starts[i][1],text=raw.slice(starts[i].index,i+1<starts.length?starts[i+1].index:raw.length);need(!out.has(name)&&text.endsWith("\nend\n"),"complete unique function "+name);out.set(name,text);}
 return {header:raw.slice(0,starts[0].index),bodies:out,order:[...out.keys()]};
}
function blocks(raw) {
 const starts=[...raw.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)\n/gm)];
 need(starts.length>0&&raw.endsWith("\nend\n"),"complete function");
 const out=new Map();
 for(let i=0;i<starts.length;i++){
  const m=starts[i],text=raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length-4),lines=text.trimEnd().split("\n"),params=m[2]?m[2].split(",").map(x=>x.split(":")):[];
  need(!out.has(m[1])&&params.every(x=>x.length===2),"block definition");
  const term=lines.at(-1),ops=lines.slice(1,-1),edges=[];
  let kind,condition=null;
  if(term.startsWith("  branch ")){kind="branch";const p=/^  branch ([A-Za-z_][A-Za-z_0-9]*) (.*)$/.exec(term);need(p,"branch syntax");condition=p[1];for(const e of p[2].matchAll(/([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)/g))edges.push([e[1],e[2]?e[2].split(","):[]]);need(edges.length===2,"two branch edges");}
  else if(term.startsWith("  jump ")){kind="jump";const p=/^  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(term);need(p,"jump syntax");edges.push([p[1],p[2]?p[2].split(","):[]]);}
  else {kind="ret";need(/^  ret\([^)]*\)$/.test(term),"return syntax");}
  need(ops.every(x=>/^  [A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]* = /.test(x)),"assignment lines only");
  out.set(m[1],{raw:text,params,ops,term,kind,condition,edges});
 }
 for(const b of out.values())for(const[d,args]of b.edges){need(out.has(d)&&args.length===out.get(d).params.length,"complete edge parameter arity");}
 return {header:raw.slice(0,starts[0].index),order:[...out.keys()],data:out};
}
function reachable(graph,skip) {
 const seen=new Set(),todo=["b0"];
 while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);const b=graph.data.get(n);need(b,"reachable block");b.edges.forEach(([d],i)=>{if(!(skip&&skip[0]===n&&skip[1]===i))todo.push(d);});}
 return seen;
}
function apply(beforeUnit,beforeFunction,afterFunction,originalProof) {
 check(beforeUnit,FIXED.before_unit);check(beforeFunction,FIXED.before_function);check(afterFunction,FIXED.after_function);
 let forward=beforeFunction;for(const e of EDITS)forward=one(forward,e.before,e.after);need(forward===afterFunction,"complete seven-literal forward");
 let reverse=afterFunction;for(const e of [...EDITS].reverse())reverse=one(reverse,e.after,e.before);need(reverse===beforeFunction,"complete seven-literal inverse");
 const before=functions(beforeUnit);need(before.bodies.get("batchnorm_eval")===beforeFunction,"SOURCE4397 exact complete function");
 need(beforeUnit.split(beforeFunction).length===2,"one complete unit replacement");
 const afterUnit=beforeUnit.replace(beforeFunction,afterFunction);check(afterUnit,FIXED.after_unit);
 need(afterUnit.split(afterFunction).length===2&&afterUnit.replace(afterFunction,beforeFunction)===beforeUnit,"complete unit inverse");
 const after=functions(afterUnit);need(before.header===after.header&&eq(before.order,after.order),"all imports exports declarations and function order unchanged");
 const function_rows=[];let unchanged=0;
 for(const name of before.order){const x=before.bodies.get(name),y=after.bodies.get(name);if(name!=="batchnorm_eval"){need(x===y,"other complete function "+name);unchanged++;}need(x.split("\n")[0]===y.split("\n")[0],"all original ABI "+name);function_rows.push({name,before:H.identity(x),after:H.identity(y),whole_equal:x===y});}
 const B=blocks(beforeFunction),A=blocks(afterFunction);need(B.header===A.header&&eq(B.order,A.order),"entry ABI and full block order");
 const selected={b13:"v148",b21:"v250",b26:"v306"},expected=[["b10",0,"b13","v106"],["b11",0,"b13","v123"],["b19",0,"b21","v227"],["b24",0,"b26","v283"]],changes=[];
 for(const n of B.order){
  const x=B.data.get(n),y=A.data.get(n);need(eq(x.ops,y.ops)&&x.kind===y.kind&&x.condition===y.condition,"all operations and branch conditions "+n);
  if(selected[n]){need(eq(x.params,[[selected[n],"mutbuf"]])&&y.params.length===0,"only selected dead parameter "+n);need(x.kind==="ret"&&x.term===y.term&&x.ops.length===1&&x.ops[0].endsWith(' = const() {"value":0}'),"zero return unchanged "+n);need((beforeFunction.match(new RegExp("\\b"+selected[n]+"\\b","g"))||[]).length===1,"parameter has no use "+n);}
  else need(eq(x.params,y.params),"other block parameters unchanged "+n);
  need(x.edges.length===y.edges.length,"edge count "+n);
  if(!x.edges.length)need(x.term===y.term,"whole return "+n);
  x.edges.forEach(([d,args],i)=>{const[dd,aa]=y.edges[i];need(d===dd,"same destination");if(selected[d]){need(args.length===1&&aa.length===0,"removed paired incoming argument");changes.push([n,i,d,args[0]]);}else need(eq(args,aa),"other edge values unchanged");});
 }
 need(eq(changes,expected),"exact four incoming arguments");
 for(const n of ["b0","b1","b2","b3","b4","b5","b7","b9"])need(B.data.get(n).raw===A.data.get(n).raw,"whole original validation prefix "+n);
 for(const skip of [["b0",1],["b2",1]]){const seen=reachable(B,skip);for(const n of Object.keys(selected))need(!seen.has(n),"original success edge dominates deletion");}
 need(eq([...reachable(B)].sort(),[...reachable(A)].sort()),"full reachability unchanged");
 const operations=[...B.data.values()].flatMap(x=>x.ops),calls=beforeFunction.split("\n").filter(x=>/ = call\(/.test(x));
 need(operations.length===79&&B.order.length===25&&calls.length===29,"original finite function counts");
 need(eq(calls,afterFunction.split("\n").filter(x=>/ = call\(/.test(x))),"complete call lines unchanged");
 const p=originalProof.cold_qualified_6333;
 need(p&&p.whole_before===beforeFunction&&p.whole_after===afterFunction&&p.operation_count===79&&p.block_count===25&&eq(p.deleted_parameters,selected)&&eq(p.deleted_incoming_args,expected),"complete original selected proof fields");
 need(Object.keys(p.all_blocks).length===B.order.length,"complete original block proof census");
 for(const n of B.order)need(p.all_blocks[n].before===B.data.get(n).raw&&p.all_blocks[n].after===A.data.get(n).raw,"complete original proof block "+n);
 const assignments=r=>[...r.matchAll(/^  [A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]* = /gm)].length;
 const census={functions:before.order.length,blocks:[...beforeUnit.matchAll(/^block /gm)].length,instructions:assignments(beforeUnit),imports:[...beforeUnit.matchAll(/^fn [^\n]* external\(\)$/gm)].length};
 need(census.functions===after.order.length&&census.blocks===[...afterUnit.matchAll(/^block /gm)].length&&census.instructions===assignments(afterUnit),"unit definition/block/instruction counts unchanged");
 return {after_unit:afterUnit,finding:{schema:"heptatorch.batchnorm-dead-parameter-unit-composition.v1",status:"PASS_COMPLETE_ONE_UNIT_STATIC_COMPOSITION_ONLY",before_unit:FIXED.before_unit,after_unit:FIXED.after_unit,before_function:FIXED.before_function,after_function:FIXED.after_function,complete_function_rows:function_rows,other_complete_functions_unchanged:unchanged,unit_census:census,function_blocks:25,function_assignment_lines:79,function_call_lines:29,removed_block_parameters:3,removed_edge_arguments:4,source_byte_delta:-49,all_imports_exports_ABIs_calls_unchanged:true,full_source82_rebuilt:false,other63_units_not_reread:true,compiler_linear_lifetime_semantics_requalified:false,native_Torch_or_cases_executed:false,whole_image_saving:null,old_object_saving_transferred:false}};
}
return {apply,fixed:FIXED,edits:EDITS};
}