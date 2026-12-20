function createSqrtIntegrationReplay(U,T,G){
"use strict";
return async function replaySqrtIntegration(packet,readRaw,capture){
"use strict";
const checks=[],reads=[],captures=[],cache=new Map(),pins=new Map();
const json=v=>JSON.stringify(v,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(v,label)=>{checks.push({label,pass:!!v});if(!v)throw Error(label);};
if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("explicit readonly reader and complete-before-comparison capture required");
function pinOnly(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function verify(raw,p){return typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha;}
async function read(p,label){
 const i=reads.length,ci=checks.length,pin=pinOnly(p);
 reads.push({ordinal:i,label,...pin,first_reference:!cache.has(pin.blob_sha),complete:false});
 checks.push({label:"complete immutable bytes/SHA/Git "+label,pass:false});
 if(!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||pin.bytes<0||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("invalid immutable pin "+label);
 const previous=pins.get(pin.blob_sha);
 if(previous&&!same(previous,pin))throw Error("conflicting complete identity "+label);
 pins.set(pin.blob_sha,pin);
 if(!cache.has(pin.blob_sha))cache.set(pin.blob_sha,Promise.resolve().then(()=>readRaw(pin.blob_sha,label,pin)));
 const raw=await cache.get(pin.blob_sha);
 const ok=verify(raw,pin);checks[ci]={label:"complete immutable bytes/SHA/Git "+label,pass:ok};
 if(!ok)throw Error("whole immutable input differs "+label);
 reads[i]={...reads[i],complete:true};return raw;
}
async function batch(tasks){
 const settled=await Promise.allSettled(tasks.map(f=>f()));
 let first=null;for(const r of settled)if(r.status==="rejected"&&first===null)first=r.reason;
 if(first!==null)throw first;return settled.map(r=>r.value);
}
async function group(entries){
 const out={};for(const[key]of entries)out[key]=null;
 for(let at=0;at<entries.length;at+=4){const part=entries.slice(at,at+4),values=await batch(part.map(([key,p])=>()=>read(p,key)));for(let j=0;j<part.length;j++)out[part[j][0]]=values[j];}
 return out;
}
async function joined(manifestPin,label){
 const manifest=JSON.parse(await read(manifestPin,label+"/manifest"));
 const generic=manifest.schema==="heptatorch.complete-ordered-UTF8-source-storage.v1";
 const component=manifest.schema==="heptatorch.public.tensor-main3908.sqrt-component.ordered-UTF8-parts.v1";
 need(generic||component,"known complete bounded source schema "+label);
 const rows=generic?manifest.parts:manifest.complete_parts;
 need(Array.isArray(rows)&&rows.length>0&&rows.length<=32,"finite complete ordered source pieces "+label);
 if(component)need(manifest.separator==="","no inserted source separators "+label);
 const pieces=new Array(rows.length);
 for(let at=0;at<rows.length;at+=4){const slice=rows.slice(at,at+4),values=await batch(slice.map((p,j)=>()=>read(p,label+"/part-"+(at+j))));for(let j=0;j<slice.length;j++)pieces[at+j]=values[j];}
 let bytes=0,characters=0;
 for(let i=0;i<rows.length;i++){const p=rows[i],raw=pieces[i];need(p.ordinal===i&&p.bytes<=900000&&p.bytes>0,"exact nonempty part ordinal and cap "+label+"/"+i);if(generic)need(p.byte_offset===bytes&&p.character_offset===characters&&p.character_end===characters+raw.length,"complete contiguous byte/UTF16 extent "+label+"/"+i);else need(p.start===bytes&&p.end===bytes+p.bytes,"complete contiguous component byte extent "+label+"/"+i);bytes+=p.bytes;characters+=raw.length;}
 const raw=pieces.join("");pieces.fill(null);
 need(verify(raw,manifest.whole)&&bytes===manifest.whole.bytes&&(!generic||characters===manifest.whole_characters),"entire reconstructed source identity "+label);
 return raw;
}
async function dictionary(map,order,label,lineagePath,lineageRaw){
 need(same(Object.keys(map),order),"fixed source map order "+label);
 const out={};for(const p of order)out[p]=null;
 const tasks=order.filter(p=>p!==lineagePath);
 for(let at=0;at<tasks.length;at+=4){const p=tasks.slice(at,at+4),values=await batch(p.map(path=>()=>read(map[path],label+"/"+path)));for(let j=0;j<p.length;j++)out[p[j]]=values[j];}
 if(lineagePath){need(verify(lineageRaw,map[lineagePath]),"bounded complete lineage maps to source "+label);out[lineagePath]=lineageRaw;}
 return out;
}
async function compared(label,value,expected){
 const raw=typeof value==="string"?value:json(value),identity=U.identity(raw);
 await capture(label,raw);
 captures.push({ordinal:captures.length,label,...identity});
 need(raw===expected,"entire generated text equals saved expectation "+label);
 return raw;
}
try{
 need(packet.schema==="heptatorch.sqrt.integration-complete-replay-input.v1","fixed SOURCE replay packet schema");
 const boot=await group(Object.entries(packet.helpers));
 need(Object.keys(boot).join(",")==="identity,utf8,git","three complete fixed bootstrap helpers");
 const I=JSON.parse(await read(packet.fixed_input,"fixed-input"));
 need(same(I.helpers,packet.helpers),"whole helper identities agree");
 const {N,T:TP,R}=I.paths,lineagePath=N+"/source-derivations.json";
 const programs=await group([...Object.entries(I.programs),["review",packet.reviewer]].map(([name,p])=>["program/"+name,p]));
 const predecessors=await group([["parent-Ready",I.parent_Ready],["component-Ready",I.component_Ready]]);
 const parentLineage=await joined(I.parent_lineage.manifest,"parent-lineage");
 const B=await dictionary(I.parent_sources,I.parent_source_order,"parent",lineagePath,parentLineage);
 const currentLineage=await joined(I.current_lineage.manifest,"current-lineage");
 const A=await dictionary(I.current_sources,I.current_source_order,"current",lineagePath,currentLineage);
 const componentRaw=await joined(I.component_storage.composition,"complete-component-composition");
 const cutRaw=await joined(I.component_storage.source_cut,"complete-component-source-cut");
 const component=JSON.parse(componentRaw),cut=JSON.parse(cutRaw);
 const originalInputs=await group(Object.entries(I.complete_inputs).map(([name,p])=>["input/"+name,p]));
 const expected=await group(Object.entries(I.expected).filter(([name])=>name!=="complete_ledger_manifest").map(([name,p])=>["expected/"+name,p]));
 const ledgerRaw=await joined(I.expected.complete_ledger_manifest,"complete-edit-ledger");
 const expectedReview=await read(packet.expected_review,"expected/full-integration-review");
 const history=await group([...Object.entries(I.history),...Object.entries(packet.reviewer_history)].map(([name,p])=>["history/"+name,p]));
 const run=(name,input)=>new Function("return ("+programs["program/"+name]+");")()(input,U);
 const ci=JSON.parse(originalInputs["input/consumers"]),gi=JSON.parse(originalInputs["input/guard"]),li=JSON.parse(originalInputs["input/layers"]);
 for(const[p,raw]of Object.entries(ci.complete_before))need(B[p]===raw,"complete consumer input is actual Square parent "+p);
 need(same(ci.parent_fixture_identity,U.identity(B[TP+"/autograd-fixtures.json"]))&&same(ci.current_fixture_identity,U.identity(A[TP+"/autograd-fixtures.json"])),"both consumer fixture identities");
 need(gi.complete_Square_guard===B[TP+"/square_source.py"]&&gi.complete_current_API===A[N+"/package/heptatorch/tensors.py"]&&gi.complete_current_profile===A[N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],"complete guard inputs are exact fixed before/current");
 for(const[p,raw]of Object.entries(li.complete_before))need(B[p]===raw,"complete layer input is actual Square parent "+p);
 const consumers=run("consumers",ci);await compared("consumers",consumers,expected["expected/consumers"]);
 const extensionInput={complete_parent_extension:B[N+"/square-extension.json"],complete_component_result:componentRaw,complete_source_cut:cutRaw,complete_parent:{API:component.complete_before.API,profile:component.complete_before.profile,fixture:component.complete_before.fixture},complete_current:{API:component.complete_after.API,profile:component.complete_after.profile,fixture:component.complete_after.fixture},...I.extension_parameters};
 const extension=run("extension",extensionInput),extensionRaw=json(extension.complete_extension);
 await compared("complete-sqrt-extension",extensionRaw,A[N+"/sqrt-extension.json"]);
 const er={schema:"heptatorch.public.sqrt-extension-source-checks.v1",complete_extension_identity:U.identity(extensionRaw),complete_source_checks:extension.complete_source_checks,scope:extension.scope};
 await compared("extension-complete-source-review",er,expected["expected/extension_review"]);
 const guard=run("guard",gi);await compared("guard",guard,expected["expected/guard"]);
 const layers=run("layers",li);await compared("layers",layers,expected["expected/layers"]);
 const files={},ledgers={};for(const p of I.phase_A_order)files[p]=null;
 const componentNames={[N+"/package/heptatorch/tensors.py"]:"API",[N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]:"profile",[TP+"/autograd-fixtures.json"]:"fixture",[R+"/fixtures.json"]:"fixture"};
 function invert(before,after,edits,label){let forward=before,reverse=after;for(const e of edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact generated forward coordinate "+label+"/"+e.label);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact generated inverse coordinate "+label+"/"+e.label);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}need(forward===after&&reverse===before,"whole generated forward/inverse "+label);}
 for(const p of I.phase_A_order){
  let raw,edits;
  if(componentNames[p]){const name=componentNames[p];raw=component.complete_after[name];need(component.complete_before[name]===B[p],"whole component source before "+p);edits=component.complete_edits.filter(e=>e.file===name).map(({label,offset,before,after})=>({label,offset,before,after}));}
  else if(p===N+"/sqrt-extension.json")raw=extensionRaw;
  else if(p===TP+"/sqrt_source.py")raw=guard.complete_after;
  else if(p in consumers.complete_after){raw=consumers.complete_after[p];edits=consumers.complete_edits.filter(e=>e.path===p).map(({path,...e})=>e);}
  else if(p in layers.complete_after){raw=layers.complete_after[p];edits=layers.complete_edits.filter(e=>e.path===p).map(({path,...e})=>e);}
  else throw Error("unknown fixed phase source "+p);
  need(typeof raw==="string","complete generated phase source "+p);files[p]=raw;
  if(p in B){need(Array.isArray(edits),"complete exact edit list "+p);invert(B[p],raw,edits,p);ledgers[p]={parent_identity:U.identity(B[p]),current_identity:U.identity(raw),complete_edits:edits,whole_forward_and_inverse:true};}
 }
 need(same(Object.keys(files),I.phase_A_order),"all phase dictionary slots fixed before generation");
 const metadata=run("metadata",{paths:I.paths,source_parent_publication:I.source_parent_publication,component_publication:I.component_publication,phase_A_order:I.phase_A_order,complete_parent_sources:B,complete_phase_A:{files,complete_file_derivations:ledgers},complete_sqrt_metadata:I.complete_sqrt_metadata,complete_README:A[N+"/README.md"],complete_INTEGRATION:A[N+"/INTEGRATION.md"]});
 need(same(Object.keys(metadata.files),I.current_source_order),"all29 generated source dictionary slots preserve fixed order");
 for(const p of I.current_source_order)await compared("production/"+p,metadata.files[p],A[p]);
 await compared("complete27-file113-edit-ledger",metadata.complete_file_derivations,ledgerRaw);
 const {files:unusedFiles,complete_file_derivations:unusedLedger,...remainder}=metadata;
 await compared("metadata-complete-remaining-fields",remainder,expected["expected/metadata_remainder"]);
 const review=run("review",{fixed:I,before:B,after:metadata.files,ledger:metadata.complete_file_derivations,component,cut});
 await compared("complete-integration-review",review,expectedReview);
 need(reads.every(row=>row.complete)&&checks.every(row=>row.pass),"all preallocated read/check slots completed successfully");
 const complete_generated_source_checks={consumers:consumers.complete_source_checks,extension:extension.complete_source_checks,guard:guard.complete_source_checks,layers:layers.complete_source_checks,metadata:metadata.complete_source_checks};
 return {schema:"heptatorch.sqrt.complete-integration-fresh-replay.v1",status:"PASS_ENTIRE_SOURCE_GENERATION_AND_INTEGRATION_REPLAY_ONLY",source_parent_publication:I.source_parent_publication,component_publication:I.component_publication,complete_read_roster:reads,whole_unique_input_count:cache.size,whole_unique_input_bytes:[...pins.values()].reduce((n,p)=>n+p.bytes,0),loader_checks:checks.length,complete_loader_checks:checks,complete_generated_source_checks,generator_checks:Object.values(complete_generated_source_checks).reduce((n,a)=>n+a.length,0),complete_integration_review:review,complete_capture_roster:captures,complete_production_roster:metadata.complete_production_roster,full_edit_ledger_identity:U.identity(ledgerRaw),scope:{source_only:true,all_complete_generated_text_captured_before_comparison:true,read_slots_reserved_before_await:true,check_slots_reserved_before_await:true,dictionary_slots_reserved_before_await:true,posthoc_sorting:false,component_numeric_controls_repeated:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_payload_or_log_read:false,START_created:false,refs_written:false,actual_runtime_qualification:false}};
}catch(error){error.sqrt_complete_replay_failure={error:String(error),stack:error.stack,complete_read_roster:reads,complete_loader_checks:checks,complete_capture_roster:captures,actual_execution:false};throw error;}
};
}