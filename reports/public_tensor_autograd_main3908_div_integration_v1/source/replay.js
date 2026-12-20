async function replayMain3908DivisionCompleteIntegration(input,readBlobRawString,onEvent,onCapture){
"use strict";
if(onEvent===undefined)onEvent=function(){};
if(typeof readBlobRawString!=="function"||typeof onEvent!=="function")throw Error("complete raw reader and event callback required");
if(input.schema!=="heptatorch.public.div-complete-integration-replay-input.v1"||!/^[0-9a-f]{40}$/.test(input.source_parent_publication)||input.source_parent_publication!==input.required_AST_publication)throw Error("fixed whole Div input schema/actual repaired parent");
const checks=[],audit=[],cache=new Map(),remote=[],storageReceipts=[],captures=Object.create(null);
if(onCapture!==undefined&&typeof onCapture!=="function")throw Error("source capture callback must be a function");
function capture(label,raw){if(typeof raw!=="string"||Object.prototype.hasOwnProperty.call(captures,label))throw Error("one complete generated source per capture label");captures[label]=raw;if(onCapture!==undefined&&onCapture(label,raw)!==undefined)throw Error("source capture callback must return undefined");}
function need(ok,label,slot){if(!ok)throw Error("Div full source replay: "+label);if(slot===undefined){checks.push({label,pass:true});}else{const row=checks[slot];if(!row||row.label!==label||row.pass!==false)throw Error("exact reserved source verification slot");checks[slot]={label,pass:true};}}
function reserve(label){const slot=checks.length;checks.push({label,pass:false});return slot;}
function pinShape(pin){return pin&&typeof pin==="object"&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256);}
async function all(work,label){const settled=await Promise.allSettled(work);const bad=settled.map((r,i)=>r.status==="rejected"?{index:i,name:r.reason?.name,message:r.reason?.message}:null).filter(Boolean);if(bad.length)throw Error(label+" "+JSON.stringify(bad));return settled.map(r=>r.value);}
async function initial(pin,label){if(!pinShape(pin))throw Error("initial complete pin "+label);const raw=await readBlobRawString(pin.blob_sha);if(typeof raw!=="string")throw Error("missing complete raw bootstrap "+label);return raw;}
try {
const bootNames=["identity","utf8","git"];
const boot=await all(bootNames.map(k=>initial(input.helpers[k],"bootstrap/"+k)),"bootstrap complete reads");
const U=new Function(boot[0])(),UTF8=new Function(boot[1]+";return createStrictUtf8;")()(),G=new Function("return ("+boot[2]+");")()(UTF8);
const identity=raw=>U.identity(raw),fullPin=raw=>({blob_sha:G.gitBlob(UTF8.encode(raw)),...identity(raw)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(let i=0;i<bootNames.length;i++){const key=bootNames[i],pin=input.helpers[key],raw=boot[i];need(same(fullPin(raw),pin),"entire fixed bootstrap "+key);cache.set(pin.blob_sha,Promise.resolve({raw,pin}));remote.push({...pin});audit.push({label:"bootstrap/"+key,...pin});}
async function get(pin,label){
need(pinShape(pin),"exact source locator "+label);const index=audit.length;audit.push(null);
let promise=cache.get(pin.blob_sha);
if(!promise){
remote.push({...pin});
const rawSlot=reserve("complete raw source "+label),wholeSlot=reserve("whole UTF8/SHA/Git source "+label);
promise=(async()=>{const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete raw source "+label,rawSlot);const actual=fullPin(raw);need(same(actual,pin),"whole UTF8/SHA/Git source "+label,wholeSlot);return {raw,pin:actual};})();
cache.set(pin.blob_sha,promise);
}
const duplicateSlot=reserve("all duplicate-source pins agree "+label);
const item=await promise;need(same(item.pin,pin),"all duplicate-source pins agree "+label,duplicateSlot);audit[index]={label,...pin};return item.raw;
}

const {N,T,R,W,S}=input.paths,lineagePath=N+"/source-derivations.json";
const programEntries=Object.entries(input.programs);
const programValues=await all(programEntries.map(([key,pin])=>get(pin,"program/"+key)),"complete fixed generators and reviewer");
const programs=Object.fromEntries(programEntries.map(([key],i)=>[key,programValues[i]]));
async function readStorage(record,label){
 const m=JSON.parse(await get(record.manifest,label+"/manifest"));
 need(m.schema==="heptatorch.complete-ordered-UTF8-source-storage.v1"&&same(m.whole,record.whole)&&m.max_piece_bytes===900000&&Array.isArray(m.parts)&&m.parts.length>0,"fixed entire source storage manifest "+label);
 let text="",byte=0,character=0;const pieces=[];
 for(let i=0;i<m.parts.length;i++){
  const p=m.parts[i];need(p.ordinal===i&&p.byte_offset===byte&&p.character_offset===character&&Number.isSafeInteger(p.character_end)&&p.character_end>character&&p.bytes>0&&p.bytes<=900000,"consecutive bounded complete source part "+label+" "+i);
  const pin={blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},part=await get(pin,label+"/part-"+i);
  need(part.length===p.character_end-character,"entire part character extent "+label+" "+i);
  text+=part;byte+=p.bytes;character=p.character_end;pieces.push({ordinal:i,byte_offset:p.byte_offset,character_offset:p.character_offset,character_end:p.character_end,...pin});
 }
 need(byte===m.whole.bytes&&character===m.whole_characters&&same(fullPin(text),record.whole),"complete ordered whole source UTF8/SHA/Git "+label);
 storageReceipts.push({label,manifest:record.manifest,whole:record.whole,whole_characters:character,complete_parts:pieces,whole_direct_GET:false});
 return text;
}
const before={},after={};
need(Array.isArray(input.current_source_order)&&input.current_source_order.length===27&&new Set(input.current_source_order).size===27&&Object.keys(input.current_sources).length===27&&input.current_source_order.every(p=>Object.prototype.hasOwnProperty.call(input.current_sources,p)),"fixed full27 current dictionary positions");
for(const p of Object.keys(input.parent_sources))before[p]=null;
for(const p of input.current_source_order)after[p]=null;
for(const [label,map,target,order] of [["parent",input.parent_sources,before,Object.keys(input.parent_sources)],["current",input.current_sources,after,input.current_source_order]]){
 const entries=order.filter(p=>p!==lineagePath).map(p=>[p,map[p]]);
 for(let at=0;at<entries.length;at+=8){const batch=entries.slice(at,at+8),values=await all(batch.map(([p,pin])=>get(pin,label+"/"+p)),"entire "+label+" source batch");for(let i=0;i<batch.length;i++)target[batch[i][0]]=values[i];}
 target[lineagePath]=await readStorage(label==="parent"?input.parent_lineage:input.current_lineage,label+"-lineage");
 need(same(fullPin(target[lineagePath]),map[lineagePath]),"full current/parent production lineage "+label);
}
const extraEntries=Object.entries(input.extra_inputs),extraValues=await all(extraEntries.map(([label,pin])=>get(pin,label)),"all fixed component and stage input texts");
const extra=Object.fromEntries(extraEntries.map(([key],i)=>[key,extraValues[i]]));
before[R+"/warning_controls.py"]=extra.warning_controls;
need(Object.keys(before).length===27&&Object.keys(after).length===27,"all26 actual parent texts plus unchanged warning control and27 candidates");
onEvent({stage:"complete27-sources-bound",remote_unique_objects:remote.length,whole_binding_rows:audit.length,native_executed:false});
const component=JSON.parse(extra.component),cm=input.component_bindings;
const consumerInput=JSON.parse(extra.consumer_input);
for(const [p,raw] of Object.entries(consumerInput.complete_before))need(raw===before[p],"consumer entire actual parent "+p);
const consumers=new Function("return ("+programs.consumers+");")()(consumerInput,U);
const consumersRaw=JSON.stringify(consumers,null,2)+"\n";capture("generated-consumers",consumersRaw);
need(consumersRaw===extra.expected_consumers,"whole seven-consumer full derivation result exact");
const extensionResult=new Function("return ("+programs.extension+");")()({
 complete_component_result:extra.component,complete_source_cut:extra.source_cut,complete_selector_source:extra.selector,
 complete_parent_API:component.complete_before.API,complete_parent_profile:component.complete_before.profile,complete_parent_fixture:component.complete_before.fixture,
 complete_current_API:component.complete_after.API,complete_current_profile:component.complete_after.profile,complete_current_fixture:component.complete_after.fixture,
 parent_Sub_publication:input.logical_Sub_parent,required_Sub_refusal_repair:cm.required_Sub_refusal_repair,required_Sub_AST_method_census_repair:input.required_AST_repair,
 baseline_fixture_identity:cm.baseline_fixture_identity,component_ready:cm.component_ready,component_review:cm.component_review,fixture_review:cm.fixture_review,source_cut_pin:cm.source_cut,selector_pin:cm.selector
},U);
const extensionRaw=JSON.stringify(extensionResult.complete_extension,null,2)+"\n";
capture("generated-extension",extensionRaw);need(extensionRaw===after[N+"/div-extension.json"],"whole complete Div source extension exact");
const extensionReviewRaw=JSON.stringify({complete_source_checks:extensionResult.complete_source_checks,scope:extensionResult.scope,complete_extension_identity:identity(extensionRaw)},null,2)+"\n";
capture("generated-extension-review",extensionReviewRaw);need(extensionReviewRaw===extra.expected_extension_review,"whole normalized source review exact");
const guard=new Function("return ("+programs.guard+");")()({
 complete_Sub_guard:before[T+"/sub_source.py"],complete_extension:extensionRaw,
 complete_current_API:component.complete_after.API,complete_current_profile:component.complete_after.profile,
 complete_division_predicates:extra.division_predicates
},U);
const guardRaw=JSON.stringify(guard,null,2)+"\n";capture("generated-guard",guardRaw);
need(guardRaw===extra.expected_guard&&guard.complete_after===after[T+"/div_source.py"],"whole source guard and all reverse edits exact");
const layerInput=JSON.parse(extra.layer_input);
for(const [p,raw] of Object.entries(layerInput.complete_before))need(raw===before[p],"whole layer input uses actual corrected parent "+p);
const layers=new Function("return ("+programs.layers+");")()(layerInput,U),layersRaw=JSON.stringify(layers,null,2)+"\n";
capture("generated-layers",layersRaw);need(layersRaw===extra.expected_layers,"whole six source layer projection result exact");

const phaseFiles={},phaseLedger={},api=N+"/package/heptatorch/tensors.py",profile=N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json";
const componentKeys={[api]:"API",[profile]:"profile",[T+"/autograd-fixtures.json"]:"fixture",[R+"/fixtures.json"]:"fixture"};
function derivation(path,raw,edits){
 let f=before[path],r=raw;need(typeof f==="string","whole phase parent "+path);
 for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"phase full forward "+path+" "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
 for(const e of [...edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"phase full reverse "+path+" "+e.label);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
 need(f===raw&&r===before[path],"phase whole original bytes recovered "+path);
 return {parent_identity:identity(before[path]),current_identity:identity(raw),complete_edits:edits,whole_forward_and_inverse:true};
}
const compactEdits=es=>es.map(({label,offset,before,after})=>({label,offset,before,after}));
need(Array.isArray(input.phase_A_order)&&input.phase_A_order.length===19&&same(input.phase_A_order,input.current_source_order.slice(0,19)),"whole phase source ordering");
for(const path of input.phase_A_order){
 if(path in componentKeys){const key=componentKeys[path];phaseFiles[path]=component.complete_after[key];need(component.complete_before[key]===before[path],"entire original component beforeimage "+path);phaseLedger[path]=derivation(path,phaseFiles[path],compactEdits(component.complete_edits.filter(e=>e.file===key)));}
 else if(path===N+"/div-extension.json")phaseFiles[path]=extensionRaw;
 else if(path===T+"/div_source.py")phaseFiles[path]=guard.complete_after;
 else if(path in consumers.complete_after){phaseFiles[path]=consumers.complete_after[path];phaseLedger[path]=derivation(path,phaseFiles[path],compactEdits(consumers.complete_edits.filter(e=>e.path===path)));}
 else if(path in layers.complete_after){phaseFiles[path]=layers.complete_after[path];phaseLedger[path]=derivation(path,phaseFiles[path],compactEdits(layers.complete_edits.filter(e=>e.path===path)));}
 else need(false,"declared exact phase source "+path);
 need(phaseFiles[path]===after[path],"whole phase output matches fixed source "+path);
}
const phaseA={files:phaseFiles,complete_file_derivations:phaseLedger};
need(Object.keys(phaseLedger).length===17,"all17 complete phase source inverses");
const metadata=new Function("return ("+programs.metadata+");")()({
 paths:input.paths,source_parent_publication:input.source_parent_publication,refusal_fix_publication:input.refusal_fix_publication,
 required_refusal_repair:cm.required_Sub_refusal_repair,required_AST_repair:input.required_AST_repair,required_AST_afterimages:input.required_AST_afterimages,
 complete_parent_sources:before,complete_phase_A:phaseA,phase_A_order:input.phase_A_order,
 complete_README:after[N+"/README.md"],complete_INTEGRATION:after[N+"/INTEGRATION.md"]
},U);
let entireMetadataRaw=JSON.stringify(metadata,null,2)+"\n";
capture("generated-complete-metadata-result",entireMetadataRaw);
need(same(fullPin(entireMetadataRaw),input.expected_complete_metadata_result),"entire complete generated metadata result identity");
const entireMetadataPin=fullPin(entireMetadataRaw);entireMetadataRaw=null;
const prototype={...metadata,files:null,complete_file_derivations:null},prototypeRaw=JSON.stringify(prototype,null,2)+"\n";
capture("generated-metadata-prototype",prototypeRaw);
need(prototypeRaw===extra.expected_metadata_prototype,"all complete metadata fields and ordered source checks byte exact");
need(same(Object.keys(metadata.files),input.current_source_order),"fixed generator full source dictionary order");
for(const [path,raw] of Object.entries(metadata.files)){
 capture("production/"+path,raw);
 need(raw===after[path]&&same(fullPin(raw),input.current_sources[path]),"whole generated production source byte equality "+path);
}
let ledgerRaw=JSON.stringify(metadata.complete_file_derivations,null,2)+"\n";
capture("generated-complete-ledger",ledgerRaw);
const expectedLedger=await readStorage(input.expected_ledger,"complete-source-edit-ledger");
need(ledgerRaw===expectedLedger,"entire final source edit ledger exact");
const generatedLedgerPin=fullPin(ledgerRaw);ledgerRaw=null;
onEvent({stage:"whole27-production-and-complete-inverses-equal",metadata:entireMetadataPin,ledger:generatedLedgerPin,native_executed:false});

const review=new Function("return ("+programs.review+");")()({
 paths:input.paths,source_parent_publication:input.source_parent_publication,required_AST_publication:input.required_AST_publication,
 required_AST_repair:input.required_AST_repair,required_AST_afterimages:input.required_AST_afterimages,
 complete_parent_sources:before,complete_current_sources:after,complete_edit_ledger:metadata.complete_file_derivations,
 current_source_order:input.current_source_order,complete_component_result:extra.component,unchanged_warning_controls_text:extra.warning_controls
},U);
const reviewRaw=JSON.stringify(review,null,2)+"\n";capture("generated-complete-source-review",reviewRaw);
need(reviewRaw===extra.expected_review,"entire independent finite integration source review byte exact");
need(review.Python_executed===false&&review.native_executed===false&&review.Torch_executed===false&&review.full_frontend_qualified===false,"complete SOURCE-only final result scope");
need(audit.every(r=>r&&pinShape(r))&&checks.every(r=>r&&r.pass===true),"all reserved source read and verification slots complete");
return {schema:"heptatorch.public.div-complete-integration-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_BYTE_REPLAY_ONLY",
 source_parent_publication:input.source_parent_publication,required_AST_repair:input.required_AST_repair,
 complete_read_roster:audit,complete_remote_unique_inputs:remote,remote_unique_objects:remote.length,
 remote_whole_input_bytes:remote.reduce((n,p)=>n+p.bytes,0),complete_loader_checks:checks,loader_checks:checks.length,
 complete_bounded_source_receipts:storageReceipts,complete_generated_capture_labels:Object.keys(captures),
 all_generated_results_captured_before_comparison:true,complete_generated_metadata_result:entireMetadataPin,
 complete_generated_metadata_prototype:identity(prototypeRaw),complete_generated_ledger:generatedLedgerPin,
 complete_generated_production_roster:metadata.complete_production_roster,complete_source_review:review,
 source_review_whole:identity(reviewRaw),whole_source_generation_byte_equal:true,all27_production_files_byte_equal:true,
 read_roster_and_check_slots_reserved_before_await:true,current_source_dictionary_reserved_before_await:true,
 no_posthoc_sorting_or_dropped_checks:true,Python_executed:false,native_executed:false,Torch_executed:false,
 actual_log_or_payload_read:false,workflow_dispatched:false,refs_written:false,full_frontend_qualified:false,
 nonfinite_runtime_equivalence_qualified:false};
}catch(error){error.complete_generated_source_captures=captures;throw error;}
}