"use strict";
function createTypedViewCumsumFunctionMerge(U,Git,T,SSA) {
 const REPLACE=["partial_apply_node","partial_check_node","u1524_rankn_i64_cumsum_tensor"];
 const ADD=["cumsumad_f32_v1_make","cumsumad_f32_v1_check","cumsumad_f32_v1_back","cumsumad_f32_v1_getw"];
 const NS="tools/current_runtime/main3908_cumsum_autograd_f32_v1/";
 const canonical=x=>JSON.stringify(x);
 const identity=raw=>Object.assign({blob_sha:Git(raw,U)},U.identity(raw));
 function same(a,b){return !!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
 function need(ok,m){if(!ok)throw Error(m);}
 function definitions(raw) {
  const pref="hia-asm.v1 hepta.hia.program.v8 merge_fragment\n", whole=pref+raw;
  const parsed=T.parse(whole,false),map={};
  for(const row of parsed.rows){need(!row.external,"fragment contains implementation only");map[row.name]={raw:T.body(whole,row),row};}
  return map;
 }
 function one(raw,name){const d=definitions(raw);need(Object.keys(d).length===1&&d[name],"one complete named function "+name);return d[name].row;}
 function spliceOne(raw,before,after,label) {
  const at=raw.indexOf(before);need(before.length>0&&at>=0&&raw.indexOf(before,at+before.length)<0,"unique exact edit "+label);
  return raw.slice(0,at)+after+raw.slice(at+before.length);
 }
 function difference(before,after) {
  let a=0;while(a<before.length&&a<after.length&&before[a]===after[a])a++;
  let z=0;while(z<before.length-a&&z<after.length-a&&before[before.length-1-z]===after[after.length-1-z])z++;
  const e={offset:a,before:before.slice(a,before.length-z),after:after.slice(a,after.length-z),prefix:before.slice(0,a),suffix:before.slice(before.length-z)};
  need(e.prefix+e.before+e.suffix===before&&e.prefix+e.after+e.suffix===after,"complete central edit both inverses");
  return e;
 }
 function derive(I,R) {
  const checks=[],readRows=[];
  function check(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={complete_checks:checks,complete_read_roster:readRows};throw e;}}
  function get(role) {
   const pin=I.sources[role],raw=R[role];
   check(pin&&typeof raw==="string"&&same(identity(raw),pin),"complete fixed source "+role);
   readRows.push({role,pin,complete_identity:identity(raw)});return raw;
  }
  check(I.schema==="heptatorch.typed-view-cumsum.function-merge-input.v1"&&I.actual_execution_allowed===false,"fixed SOURCE-only input");
  check(canonical(I.replace_names)===canonical(REPLACE)&&canonical(I.add_names)===canonical(ADD),"exact three replacements and four additions");
  const ready=JSON.parse(get("cumsum_ready")),roster=JSON.parse(get("cumsum_roster"));
  check(same(ready.production_roster,I.sources.cumsum_roster),"final Cumsum Ready production roster");
  const cumsumByPath={};for(const row of roster.rows){check(!cumsumByPath[row.path],"unique Cumsum production path "+row.path);cumsumByPath[row.path]=row;}
  const fready=JSON.parse(get("f64_ready")),finput=JSON.parse(get("f64_input"));
  check(same(fready.candidate_functions,I.sources.f64_candidates)&&same(fready.before_functions,I.sources.f64_before),"F64 Ready complete before and after sources");
  check(same(fready.complete_fixed_input,I.sources.f64_input),"F64 Ready complete input");
  const fbefore=definitions(get("f64_before")),fafter=definitions(get("f64_candidates"));
  const fchanged=finput.actions.map(x=>x.name),fadded=finput.added.map(x=>x.name);
  check(Object.keys(fbefore).length===21&&Object.keys(fafter).length===37,"complete F64 21 before and 37 after definitions");
  check(canonical(Object.keys(fbefore))===canonical(fchanged)&&canonical(Object.keys(fafter))===canonical(fchanged.concat(fadded)),"all F64 functions in exact declared order");
  for(const name of fchanged)check(canonical(fbefore[name].row.ABI)===canonical(fafter[name].row.ABI),"preserved F64 existing ABI "+name);
  check(fafter.f64leafviewad_previous_node_valid_v1.raw.replace("fn f64leafviewad_previous_node_valid_v1(","fn f64ad_node_valid(")===fbefore.f64ad_node_valid.raw,"complete original F64 Linear validator preserved by exact rename");
  const linear=fbefore.f64ad_chain_check.raw.slice(fbefore.f64ad_chain_check.raw.indexOf("block linear_f64_choose("),fbefore.f64ad_chain_check.raw.indexOf("block matmul_check("));
  check(linear.length>0&&linear.includes('"value":63291')&&fafter.f64ad_chain_check.raw.includes(linear),"complete 63291 selection and Linear preflight branches preserved");
  const typed=JSON.parse(get("typed_unit_derivation"));
  check(typed.units.length===1&&typed.units[0].name==="main_callforward_3908_v1_59","only exact typed60202 unit");
  const tu=typed.units[0],td=typed.body_derivation;
  check(same(identity(tu.complete_before),tu.before)&&same(identity(tu.complete_after),tu.after),"complete typed unit before and after identity");
  const tb=T.parse(tu.complete_before),ta=T.parse(tu.complete_after),typedName="optimizer_state60202_command";
  const oldTyped=tb.rows.find(r=>!r.external&&r.name===typedName),newTyped=ta.rows.find(r=>!r.external&&r.name===typedName);
  check(oldTyped&&newTyped&&T.body(tu.complete_before,oldTyped)===td.before&&T.body(tu.complete_after,newTyped)===td.after,"complete typed60202 function belongs to whole units");
  check(td.edits.length===2,"two fixed dtype edits");let tforward=td.before;
  for(const e of td.edits)tforward=spliceOne(tforward,e.before,e.after,"typed/"+e.label);
  let treverse=td.after;for(const e of [...td.edits].reverse())treverse=spliceOne(treverse,e.after,e.before,"typed inverse/"+e.label);
  check(tforward===td.after&&treverse===td.before,"complete typed function two-way inverse");
  check(canonical(oldTyped.ABI)===canonical(newTyped.ABI),"typed60202 existing ABI preserved");
  const changedTyped=[];
  for(const r of tb.rows.filter(r=>!r.external)){const n=ta.rows.find(x=>!x.external&&x.name===r.name);check(!!n,"typed original function still present "+r.name);if(T.body(tu.complete_before,r)!==T.body(tu.complete_after,n))changedTyped.push(r.name);}
  check(canonical(changedTyped)===canonical([typedName]),"typed60202 only changed function name");
  const originals={},parsedUnits={},declarations={};
  function recordDeclarations(role,raw,pin){const p=T.parse(raw);parsedUnits[role]={raw,parsed:p,pin};for(const row of p.rows){const prev=declarations[row.name];if(prev)check(canonical(prev.ABI)===canonical(row.ABI),"same complete declaration ABI "+row.name+"/"+role);else declarations[row.name]={ABI:row.ABI,complete_declaration:row.header,source_role:role,source_pin:pin,external:row.external};}return p;}
  for(const role of ["unit43","unit44","unit45","unit61","unit53","afterunit61"]){const raw=get(role);recordDeclarations(role,raw,I.sources[role]);}
  check(same(cumsumByPath[NS+"units/main_callforward_3908_v1_61.hepta"],I.sources.afterunit61),"final Cumsum unit61 import declarations");
  const component=JSON.parse(get("cumsum_component"));
  for(const d of component.complete_original_definitions){check(Object.keys(d.identity).sort().join(",")==="bytes,sha256"&&canonical(U.identity(d.raw))===canonical(d.identity),"bound complete old function "+d.name);const row=one(d.raw,d.name);originals[d.name]=d;if(declarations[d.name])check(canonical(declarations[d.name].ABI)===canonical(row.ABI),"old definition agrees with declared ABI "+d.name);else declarations[d.name]={ABI:row.ABI,complete_declaration:row.header,source_role:"cumsum_component/complete_original_definitions/"+d.name,source_pin:I.sources.cumsum_component,original_source_unit_pin:d.source_unit_pin,external:false};}
  const replacements=[],additions=[],afterBodies={};
  for(const name of ADD.concat(REPLACE)){
   const role="body:"+name,raw=get(role),row=one(raw,name);
   check(same(cumsumByPath[NS+"bodies/"+name+".hia"],I.sources[role]),"final Cumsum body has exact production pin "+name);
   afterBodies[name]=raw;declarations[name]={ABI:row.ABI,complete_declaration:row.header,source_role:role,source_pin:I.sources[role],external:false};
   if(ADD.includes(name))additions.push({name,complete_body:raw,identity:identity(raw),ABI:row.ABI,source_pin:I.sources[role]});
  }
  for(let i=0;i<REPLACE.length;i++){
   const name=REPLACE[i],role=["unit43","unit44","unit45"][i],u=parsedUnits[role],row=u.parsed.rows.find(x=>!x.external&&x.name===name);
   check(!!row,"current unified original function "+name);const before=T.body(u.raw,row),old=originals[name];
   check(old&&before===old.raw&&row.offset===old.character_offset,"exact original, current unified, and Cumsum parent function "+name);
   check(canonical(row.ABI)===canonical(one(afterBodies[name],name).ABI),"unchanged replaced function ABI "+name);
   const e=difference(before,afterBodies[name]);
   replacements.push({name,source_unit_pin:u.pin,byte_offset:row.offset,byte_end:row.end,common_ancestor:before,cumsum_before:old.raw,unified_before:before,cumsum_after:afterBodies[name],merged_after:afterBodies[name],before_identity:identity(before),after_identity:identity(afterBodies[name]),ABI:row.ABI,complete_exact_edit:e,source_after_pin:I.sources["body:"+name]});
  }
  const protectedRows=Object.entries(fafter).map(([name,d])=>({name,identity:identity(d.raw),source_pin:I.sources.f64_candidates,source_kind:"complete F64 view/clone candidate"}));
  protectedRows.push({name:typedName,identity:identity(td.after),source_pin:I.sources.typed_unit_derivation,source_kind:"complete typed60202 afterimage"});
  for(const row of protectedRows)check(!REPLACE.includes(row.name)&&!ADD.includes(row.name),"protected current function has no change-name intersection "+row.name);
  check(protectedRows.length===38&&new Set(protectedRows.map(x=>x.name)).size===38,"37 F64 and one typed60202 protected functions");
  const ap=replacements.find(x=>x.name==="partial_apply_node"),ch=replacements.find(x=>x.name==="partial_check_node"),cu=replacements.find(x=>x.name==="u1524_rankn_i64_cumsum_tensor");
  for(const [r,start]of [[ap,"block mse("],[ch,"block kind("],[cu,"block float_path("]])check(r.unified_before.slice(r.unified_before.indexOf(start))===r.merged_after.slice(r.merged_after.indexOf(start)),"complete inherited branch suffix preserved "+r.name);
  check(ap.merged_after.includes('"value":63290')&&ch.merged_after.includes('"value":63290'),"new kind63290 cannot replace kind63291");
  const calleeNames=[...new Set(Object.values(afterBodies).flatMap(raw=>[...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(x=>x[1])))],headers={},callEvidence=[];
  for(const name of calleeNames){check(!!declarations[name],"complete known callee ABI "+name);headers[name]=declarations[name].ABI;callEvidence.push({name,...declarations[name]});}
  check(calleeNames.length===32,"all 32 distinct callees bound");
  const ssa=SSA.run(afterBodies,headers);
  check(ssa.functions===7&&ssa.status==="PASS_FINITE_SOURCE_SSA_TYPED_CALLS","whole seven-body SSA and call-ABI result");
  const patch={schema:"heptatorch.typed-view-cumsum.complete-function-patch.v1",status:"SOURCE_ONLY_FUNCTION_PATCH",input_scope:I.scope,source_inputs:I.sources,replacements,additions,protected_functions:protectedRows,complete_call_ABIs:callEvidence,required_preservation:["all input map functions except the exact three replacements","all complete typed60202 and F64 view/clone bodies","complete 63291 Linear validator and chain branch","original Owner, RNG, GC and saved-version providers"],boundaries:{opcode:193,new_kind:63290,tracked_F32_rank_min:0,tracked_F32_rank_max:4,first_order_only:true,tracked_F64_remains_status7:true,untracked_F32_F64_and_I64_paths_preserved:true,original224_population_unchanged:true,unit_placement_applied:false,complete_64_graph_admitted:false,main_external_calls:null,probe_external_calls:null,strict_external_call_limit:32768,actual_native:false,actual_Torch:false,actual_compiler:false}};
  const baseline={};for(const [name,d]of Object.entries(fafter))baseline[name]=d.raw;baseline[typedName]=td.after;for(const r of replacements)baseline[r.name]=r.unified_before;
  const patchRaw=JSON.stringify(patch,null,2)+"\n", bound=bindPatch(patchRaw,identity(patchRaw));
  const applied=bound.apply(baseline),reversed=bound.reverse(applied.functions);
  check(canonical(reversed.functions)===canonical(baseline),"all 41 bounded complete originals restored after forward/reverse");
  return{schema:"heptatorch.typed-view-cumsum.function-merge-source-result.v1",status:"PASS_COMPLETE_FUNCTION_SOURCE_ONLY",patch,patch_identity:identity(patchRaw),checks:checks.length,complete_checks:checks,complete_read_roster:readRows,complete_SSA:ssa,bounded_application:applied.proof,bounded_inverse:reversed.proof,complete_unified_image_qualification:false,actual_compiler:false,actual_native:false,actual_Torch:false};
 }
 function bindPatch(raw,pin) {
  need(typeof raw==="string"&&same(identity(raw),pin),"whole immutable function patch identity");const P=JSON.parse(raw);
  need(P.schema==="heptatorch.typed-view-cumsum.complete-function-patch.v1"&&P.status==="SOURCE_ONLY_FUNCTION_PATCH","function patch schema");
  need(canonical(P.replacements.map(x=>x.name))===canonical(REPLACE)&&canonical(P.additions.map(x=>x.name))===canonical(ADD),"fixed patch names");
  need(P.protected_functions.length===38&&new Set(P.protected_functions.map(x=>x.name)).size===38,"complete protected name set");
  for(const r of P.replacements){need(r.common_ancestor===r.cumsum_before&&r.cumsum_before===r.unified_before&&r.cumsum_after===r.merged_after,"explicit three-way whole bodies "+r.name);need(same(identity(r.unified_before),r.before_identity)&&same(identity(r.merged_after),r.after_identity),"whole replacement identities "+r.name);need(canonical(one(r.unified_before,r.name).ABI)===canonical(one(r.merged_after,r.name).ABI),"replacement ABI "+r.name);const e=r.complete_exact_edit;need(e.offset===e.prefix.length&&e.prefix+e.before+e.suffix===r.unified_before&&e.prefix+e.after+e.suffix===r.merged_after,"complete exact function edit inverse "+r.name);}
  for(const a of P.additions){need(same(identity(a.complete_body),a.identity),"whole added function "+a.name);need(canonical(one(a.complete_body,a.name).ABI)===canonical(a.ABI),"added function ABI "+a.name);}
  function transform(current,reverse) {
   need(current&&typeof current==="object"&&!Array.isArray(current)&&[null,Object.prototype].includes(Object.getPrototypeOf(current)),"plain complete function map");
   const names=Object.keys(current),descriptors=Object.getOwnPropertyDescriptors(current);
   for(const name of names)need(Object.hasOwn(descriptors[name],"value")&&typeof descriptors[name].value==="string","data-only function source "+name);
   for(const r of P.protected_functions)need(Object.hasOwn(current,r.name)&&same(identity(current[r.name]),r.identity),"protected complete current body "+r.name);
   for(const r of P.replacements)need(Object.hasOwn(current,r.name)&&current[r.name]===(reverse?r.merged_after:r.unified_before),"exact current replacement beforeimage "+r.name);
   for(const a of P.additions)need(reverse?Object.hasOwn(current,a.name)&&current[a.name]===a.complete_body:!Object.hasOwn(current,a.name),reverse?"exact added body before inverse "+a.name:"new helper must be absent "+a.name);
   const next=Object.fromEntries(names.map(name=>[name,current[name]]));
   for(const r of P.replacements)next[r.name]=reverse?r.unified_before:r.merged_after;
   for(const a of P.additions)if(reverse)delete next[a.name];else next[a.name]=a.complete_body;
   const changed=new Set(REPLACE.concat(reverse?ADD:[])),preserved=[];
   for(const name of names)if(!changed.has(name)){need(next[name]===current[name],"all unrelated complete bodies preserved "+name);preserved.push({name,identity:identity(current[name])});}
   const desired=reverse?names.filter(n=>!ADD.includes(n)):names.concat(ADD);
   need(canonical(Object.keys(next))===canonical(desired),"complete map order preserved");
   return{functions:next,proof:{direction:reverse?"reverse":"forward",input_definitions:names.length,output_definitions:Object.keys(next).length,replaced:REPLACE,added:reverse?[]:ADD,removed:reverse?ADD:[],complete_preserved_bodies:preserved,protected_functions:P.protected_functions,all_unlisted_bodies_byte_equal:true,patch_identity:pin,full_graph_or_native_admission:false}};
  }
  return Object.freeze({apply:current=>transform(current,false),reverse:current=>transform(current,true),patch_identity:pin});
 }
 return Object.freeze({derive,bindPatch,identity});
}
