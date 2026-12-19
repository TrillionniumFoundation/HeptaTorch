async function replay3908DptrInlinePublication(packet,readBlob){
"use strict";
const U=new Function(packet.complete_identity_source)(),checks=[],received=[],lex=(a,b)=>a<b?-1:a>b?1:0,N=(v,m)=>{checks.push({name:m,pass:!!v});if(!v)throw Error(m);},id=p=>({bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function get(p,label){const raw=await readBlob(p.blob||p.blob_sha);N(typeof raw==="string"&&same(U.identity(raw),id(p)),"complete whole input "+label);received.push({label,blob:p.blob||p.blob_sha,...id(p)});return raw;}
const production=JSON.parse(await get(packet.production_roster,"complete90 production roster")).files;
N(production.length===90&&new Set(production.map(x=>x.path)).size===90,"all90 unique complete production paths");
for(const row of production)await get(row,"production "+row.path);
const derived={};
for(const[name,p]of Object.entries(packet.complete_derivations)){
 const d=JSON.parse(await get(p,"full before-after derivation "+name));let result,back;
 if(name==="compose.py"){
  N(d.before===d.preserved_prefix_before+d.old_compose_function,"whole original composer before image");
  result=d.preserved_prefix_before;
  for(const e of d.complete_prefix_edits){N(result.indexOf(e.before)===e.before_current_offset&&result.split(e.before).length===2,"exact composer prefix edit "+e.label);result=result.replace(e.before,e.after);}
  N(result===d.preserved_prefix_after,"entire preserved composer helper prefix");
  back=result;
  for(const e of [...d.complete_prefix_edits].reverse()){N(back.slice(e.before_current_offset,e.before_current_offset+e.after.length)===e.after,"composer inverse coordinate "+e.label);back=back.slice(0,e.before_current_offset)+e.before+back.slice(e.before_current_offset+e.after.length);}
  N(back===d.preserved_prefix_before,"entire original composer prefix inverse");
  result+=d.new_compose_function;
 }else{
  result=d.before;
  for(const e of d.complete_edits){
   if(e.all){const positions=[];let start=0;while((start=result.indexOf(e.before,start))>=0){positions.push(start);start+=e.before.length;}N(same(positions,e.before_offsets)&&positions.length===e.count,"all exact full-source replacements "+name+" "+e.label);result=result.split(e.before).join(e.after);}
   else{N(result.indexOf(e.before)===e.at&&result.split(e.before).length===2,"complete one-edit before image "+name+" "+e.label);result=result.slice(0,e.at)+e.after+result.slice(e.at+e.before.length);}
  }
  back=result;
  for(const e of [...d.complete_edits].reverse()){
   if(e.all){N(back.split(e.after).length-1===e.count,"all full inverse replacements "+name+" "+e.label);back=back.split(e.after).join(e.before);}
   else{N(back.slice(e.at,e.at+e.after.length)===e.after,"full inverse coordinate "+name+" "+e.label);back=back.slice(0,e.at)+e.before+back.slice(e.at+e.after.length);}
  }
  N(back===d.before,"whole original before-image restored "+name);
 }
 N(result===d.after&&same(U.identity(result),id(packet.generated_files[name])),"complete current production bytes regenerated "+name);derived[name]=U.identity(result);
}
const w=JSON.parse(await get(packet.workflow_derivation,"whole workflow derivation")),before=JSON.parse(w.complete_before),after=JSON.parse(w.complete_after),M=JSON.parse(await get(packet.preflight_manifest,"complete preflight manifest")),ns=packet.source_namespace,pre=packet.preflight_namespace,dollar=String.fromCharCode(36),expected=JSON.parse(JSON.stringify(before)),steps=expected.jobs.source_preflight.steps;
expected.name="HIA current3908 exact dptr-inline complete CPython source preflight";
expected.on.push.paths=[ns+"/**",pre+"/**",packet.workflow_path];
steps[0].name="Checkout exact dptr-inline candidate and all207 unchanged3908 parent inputs";
steps[0].with["sparse-checkout"]=[...Object.keys(M.inputs),pre+"/input-pins.json",pre+"/verify.py"].sort(lex).map(x=>"/"+x).join("\n");
steps[1].name="Compile and verify exact controller and all294 whole source inputs";
const pins={};pins[pre+"/verify.py"]=id(packet.generated_files["verify.py"]);pins[pre+"/input-pins.json"]=id(packet.preflight_manifest);
steps[1].run=steps[1].run.replace(/^expected = .+$/m,"expected = "+JSON.stringify(pins)).split("tools/current_runtime/main3884_call_forwarders_preflight_v1").join(pre).split("hia-main3884-call-forwarders-source-preflight").join("hia-main3908-dptr-inline-source-preflight").split("PASS_COMPLETE_MAIN3908_PREFLIGHT_CONTROLLER_PINS").join("PASS_COMPLETE_MAIN3908_DPTR_INLINE_PREFLIGHT_CONTROLLER_PINS");
steps[2].name="Run unchanged3908 parent then exact dptr inlining and64-unit original check-only";
steps[2].run=steps[2].run.split("tools/current_runtime/main3884_call_forwarders_source_v1").join(ns).split("hia-main3884-call-forwarders-source-preflight").join("hia-main3908-dptr-inline-source-preflight");
for(const j of [3,4])steps[j].run=steps[j].run.split("tools/current_runtime/main3884_call_forwarders_preflight_v1").join(pre).split("hia-main3884-call-forwarders-source-preflight").join("hia-main3908-dptr-inline-source-preflight");
steps[5].with.name="dptr-inline3908-source-preflight-"+dollar+"{{ github.run_id }}-"+dollar+"{{ github.run_attempt }}";
steps[5].with.path=dollar+"{{ runner.temp }}/hia-main3908-dptr-inline-source-preflight/";
steps[6].run=steps[6].run.replace("COMPLETE_MAIN3908_SOURCE_PREFLIGHT_ARTIFACT","COMPLETE_MAIN3908_DPTR_INLINE_SOURCE_PREFLIGHT_ARTIFACT");
const workflowRaw=JSON.stringify(expected,null,2)+"\n";
N(workflowRaw===w.complete_after&&same(expected,after)&&same(U.identity(workflowRaw),id(packet.workflow)),"complete seven-step current workflow regenerated byte-for-byte");
const reviewRaw=await get(packet.interface_program,"whole interface reviewer"),input=JSON.parse(await get(packet.interface_input,"whole interface input")),review=await new Function("return ("+reviewRaw+");")()(input,readBlob,U),reviewText=JSON.stringify(review,null,2)+"\n",wanted=await get(packet.interface_result,"complete original interface result");
N(reviewText===wanted,"complete913 source interface result reproduced byte-for-byte");
return {schema:"heptatorch.main3908.dptr-inline.publication-fresh-replay.v1",status:"PASS_SOURCE_ONLY",source:packet.source,parent:packet.parent,complete_received_inputs:received,complete_checks:checks,complete_derived_code:derived,workflow:U.identity(workflowRaw),complete_source_interface_result:review,source_package_files:90,actual_Python_executed:false,actual_native_executed:false,actual_ELF_or_stack_verified:false,actual_original48x2_behavior_verified:false,qualification:"HOLD"};
}