function reviewMain3908CompleteGlobalSourceAssociations(spec,profile,inputManifest,sourceRaw,inputRaw,U,P,git){
"use strict";
let checks=0;const findings=[];
function need(v,m){checks++;if(!v)throw Error("current3908 whole original source association: "+m);}
function exact(raw,p,label){need(typeof raw==="string","whole source body "+label);const a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256&&git(raw)===p.blob_sha,"whole immutable source identity "+label);}
need(spec.schema==="heptatorch.main3908.original48.global-source-function-associations.v1"&&spec.complete_associations.length===19,"fixed nineteen original interface scopes");
const B=P.parse(inputRaw.original_binding_package,"complete original source package").value;
function original(locator){
 const split=locator.indexOf(":"),kind=locator.slice(0,split),name=locator.slice(split+1);
 let row;if(kind==="input")row={pin:inputManifest.complete_inputs[name],raw:inputRaw[name]};else if(kind==="binding")row=B.complete_current_binding_sources[name];else if(kind==="python")row=B.complete_current_Python_sources[name];else throw Error("unknown original source group");
 need(row&&row.pin,"known complete original source locator "+locator);exact(row.raw,row.pin,locator);return row;
}
function span(raw,name){
 const starts=Array.from(raw.matchAll(/^(?:def|class)\s+([A-Za-z_][A-Za-z_0-9]*)\b/gm));
 const matching=starts.filter(x=>x[1]===name);need(matching.length===1,"unique complete original definition "+name);
 const at=matching[0].index,next=starts.find(x=>x.index>at),guard=raw.indexOf("\nif __name__",at);
 let end=next?next.index:raw.length;if(guard>=0&&guard+1<end)end=guard+1;
 const body=raw.slice(at,end);need(body.length>0&&raw.indexOf(body)===at&&raw.lastIndexOf(body)===at,"complete unique original definition span "+name);
 return{definition:name,start_character:at,end_character_exclusive:end,complete_source_span:body,complete_source_span_identity:U.identity(body),span_boundary:"Exact definition through the next top-level def/class or __main__ guard; any intervening comments/spacing remain unchanged."};
}
for(const row of spec.complete_associations){
 const old=original(row.source),definitions=row.functions.map(n=>span(old.raw,n)),targets=[];
 for(const t of row.targets){
  const raw=sourceRaw[t.module],p=profile.complete_sources[t.module];need(p,"fixed current source module "+t.module);exact(raw,p,t.module);
  const names=Array.from(raw.matchAll(/(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/g),m=>m[1]);
  for(const n of t.functions)need(names.filter(x=>x===n).length===1,"unique current function "+t.module+"."+n);
  targets.push({module:t.module,complete_module:p,functions:t.functions});
 }
 findings.push({original_source:row.source,complete_original_source:old.pin,complete_original_definitions:definitions,complete_current_consumers:targets,scope:row.scope});
}
const r=sourceRaw.review_global,e=sourceRaw.executor;
need(r.indexOf("image=I.finish()")>=0&&r.indexOf("image=I.finish()")<r.indexOf('const independent=await caseGroup('),"independent image admission before actual new case-binding branch");
need(r.includes('need(profile!=="f32step16"')&&r.includes('prior_numeric_or_saved_wire_reexecutions:0')&&r.includes('original_prior_case_bound_flag:false'),"finite32 reuse preserves old false flags and forbids prior case body reexecution");
need(r.includes('state.original_files_read===847')&&r.includes('state.prior_original_case_members_reused===224')&&r.includes('state.new_case_reviews===64')&&r.includes('state.prior_case_results_reused===32'),"complete original and case populations stay exact");
need(e.indexOf('need(missing.length===0')<e.indexOf('io.claim(')&&e.indexOf('startPin=await publish("START"')<e.indexOf('opened=E.createFiles('),"all missing receipts required before START and START before original reader");
need(e.includes('REQUIRED_FROM_SEPARATELY_REVIEWED_ACTUAL_IO_WRAPPER')&&!e.includes('all_original_tool_responses_captured_by_fixed_IO:true'),"IO response custody remains an explicit external source-review requirement");
need(r.includes('actual_ELF_binary_bytes_received:false')&&r.includes('unselected_native_custody_payloads_received:false')&&r.includes('global_qualification:"HOLD"'),"selected-report review never promotes private/global qualification");
return{schema:"heptatorch.main3908.original48.complete-global-source-association-result.v1",status:"PASS_SOURCE_FUNCTION_SPANS_AND_EXPLICIT_READER_INTERFACES_ONLY",complete_original_associations:findings,source_checks:checks,original_source_files:findings.length,original_definition_spans:findings.reduce((n,x)=>n+x.complete_original_definitions.length,0),complete_runtime_source_profile:U.identity(P.canonical(profile)+"\n"),original_payload_reads:0,prior_case_payload_reads:0,actual_STARTs:0,original_Python_or_native_or_Torch_executed:false,formal_equivalence_or_actual_numeric_claim:false,global_qualification:"HOLD"};
}