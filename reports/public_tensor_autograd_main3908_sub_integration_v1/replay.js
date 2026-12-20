async function replayMain3908SubtractionCompleteIntegration(input,readBlobRawString,onEvent,onCapture){
"use strict";
if(onEvent===undefined)onEvent=function(){};
if(typeof readBlobRawString!=="function"||typeof onEvent!=="function")throw Error("complete raw reader and event callback required");
if(input.schema!=="heptatorch.public.sub-complete-integration-replay-input.v1"||input.source_parent_publication!=="083f40522eb8d0913e22e1f9e035ec594739596e")throw Error("fixed whole Sub input schema/parent");
const checks=[],audit=[],cache=new Map(),remote=[],storageReceipts=[],captures=Object.create(null);
if(onCapture!==undefined&&typeof onCapture!=="function")throw Error("source capture callback must be a function");
function capture(label,raw){if(typeof raw!=="string"||Object.prototype.hasOwnProperty.call(captures,label))throw Error("one complete generated source per capture label");captures[label]=raw;if(onCapture!==undefined&&onCapture(label,raw)!==undefined)throw Error("source capture callback must return undefined");}
function need(ok,label,slot){if(!ok)throw Error("Sub full source replay: "+label);if(slot===undefined){checks.push({label,pass:true});}else{const row=checks[slot];if(!row||row.label!==label||row.pass!==false)throw Error("exact reserved source verification slot");checks[slot]={label,pass:true};}}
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
const helperEntries=[["parent_lineage_reader",input.helpers.parent_lineage_reader],["bounded_reader",input.helpers.bounded_reader],...Object.entries(input.programs).map(([key,pin])=>["program/"+key,pin])];
const helperValues=await all(helperEntries.map(([label,pin])=>get(pin,label)),"complete frozen source programs");
const helpers=Object.fromEntries(helperEntries.map(([key],i)=>[key,helperValues[i]]));
const parentReader=new Function("return ("+helpers.parent_lineage_reader+");")(),bounded=new Function("return ("+helpers.bounded_reader+");")();
const N="tools/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",lineagePath=N+"source-derivations.json";
async function readStorage(record,label){
const manifest=JSON.parse(await get(record.manifest,label+"/manifest"));
const bySha=new Map(manifest.parts.map(p=>[p.blob_sha,p]));
const got=await bounded(manifest,record.expected,sha=>{const p=bySha.get(sha);need(!!p,"only declared storage part "+label);return get({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},label+"/part-"+p.ordinal);},U,UTF8,G);
storageReceipts.push({label,...got.receipt});return got.raw;
}
const before={},after={};
need(Array.isArray(input.current_source_order)&&input.current_source_order.length===26&&new Set(input.current_source_order).size===26&&Object.keys(input.current_sources).length===26&&input.current_source_order.every(p=>Object.prototype.hasOwnProperty.call(input.current_sources,p)),"fixed complete26 generation source order");
for(const path of input.current_source_order)after[path]=null;
const parentEntries=Object.entries(input.parent_sources).filter(([p])=>p!==lineagePath),currentEntries=input.current_source_order.filter(p=>p!==lineagePath).map(p=>[p,input.current_sources[p]]);
for(let at=0;at<parentEntries.length;at+=8){
const batch=parentEntries.slice(at,at+8),values=await all(batch.map(([p,pin])=>get(pin,"parent/"+p)),"whole parent sources");
for(let i=0;i<batch.length;i++)before[batch[i][0]]=values[i];
}
const oldManifest=JSON.parse(await get(input.parent_lineage.manifest,"parent-lineage/manifest"));
const oldBySha=new Map(oldManifest.parts.map(p=>[p.blob_sha,p]));
let originalLineage=await parentReader(oldManifest,sha=>{const p=oldBySha.get(sha);need(!!p,"original lineage part declared");return get({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"parent-lineage/part-"+p.ordinal);},U,UTF8,G);
need(same(originalLineage.receipt.whole,input.parent_sources[lineagePath])&&same(originalLineage.receipt.whole,input.parent_lineage.whole),"full original lineage assembled at its exact production pin");
before[lineagePath]=originalLineage.raw;storageReceipts.push({label:"original-Abs-lineage",...originalLineage.receipt});originalLineage=null;
for(let at=0;at<currentEntries.length;at+=8){
const batch=currentEntries.slice(at,at+8),values=await all(batch.map(([p,pin])=>get(pin,"current/"+p)),"whole current sources");
for(let i=0;i<batch.length;i++)after[batch[i][0]]=values[i];
}
after[lineagePath]=await readStorage(input.current_lineage,"current-Sub-lineage");
need(same(input.current_lineage.expected.whole,input.current_sources[lineagePath]),"whole reconstructed current production lineage pin");
const componentEntries=Object.entries(input.component_inputs),componentValues=await all(componentEntries.map(([k,pin])=>get(pin,"component/"+k)),"complete source component inputs");
const sourceComponent=Object.fromEntries(componentEntries.map(([k],i)=>[k,componentValues[i]]));
const supportEntries=[["source_plan",input.source_plan],["current_ABI",input.current_ABI],["baseline",input.baseline],["warning_controls",input.warning_controls],["expected_metadata",input.expected_metadata],["expected_review",input.expected_review]];
const supportValues=await all(supportEntries.map(([k,pin])=>get(pin,k)),"complete fixed source/support inputs");
const support=Object.fromEntries(supportEntries.map(([k],i)=>[k,supportValues[i]]));
before[R+"warning_controls.py"]=support.warning_controls;
need(Object.keys(before).length===26&&Object.keys(after).length===26,"all25 parent sources plus unchanged warning control and all26 candidates");
onEvent({stage:"complete-whole-sources-bound",remote_unique_objects:remote.length,complete_binding_rows:audit.length,native_executed:false});

const makeExtension=new Function("return ("+helpers["program/extension"]+");")();
const generatedExtension=makeExtension({complete_component:sourceComponent.component,complete_source_cut:sourceComponent.source_cut,component_ready:input.component_inputs.component_ready,component_review:input.component_inputs.component_review,fixture_review:input.component_inputs.fixture_review},U);
capture("generated-extension",generatedExtension);
need(generatedExtension===after[N+"sub-extension.json"],"entire source extension reproduced from fixed component and complete cut");
let expectedPhaseA=await readStorage(input.expected_phase_A,"expected-phase-A");
let phaseA=new Function("return ("+helpers["program/phase_A"]+");")()({complete_parent_files:before,complete_component:sourceComponent.component,complete_sub_extension:generatedExtension,complete_sub_source:after["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"]},U);
let phaseARaw=JSON.stringify(phaseA,null,2)+"\n";
capture("generated-phase-A",phaseARaw);
need(phaseARaw===expectedPhaseA,"entire phase-A source/complete-before-after/inverse result byte equal");
const generatedPhaseA=identity(phaseARaw);expectedPhaseA=null;phaseARaw=null;
onEvent({stage:"complete-phase-A-byte-equal",whole:generatedPhaseA,files:Object.keys(phaseA.files).length,native_executed:false});
let expectedLedger=await readStorage(input.expected_ledger,"expected-complete-source-ledger");
let phaseB=new Function("return ("+helpers["program/phase_B"]+");")()({complete_parent_sources:before,complete_phase_A:phaseA},U);
phaseA=null;
const generated=phaseB.files,derivations=phaseB.complete_file_derivations;
const metadata={};for(const [key,value] of Object.entries(phaseB))if(key!=="files"&&key!=="complete_file_derivations")metadata[key]=value;
const metadataRaw=JSON.stringify(metadata,null,2)+"\n";
capture("generated-metadata",metadataRaw);
need(same(Object.keys(after),metadata.complete_production_roster.map(row=>row.path)),"afterimage positions follow complete fixed generation roster");
need(metadataRaw===support.expected_metadata,"entire final source metadata byte equal");
need(Object.keys(generated).length===26&&Object.keys(after).length===26,"entire source generation population");
for(const [path,raw] of Object.entries(generated)){capture("production/"+path,raw);need(after[path]===raw,"whole generated production bytes "+path);need(same(identity(raw),{bytes:input.current_sources[path].bytes,sha256:input.current_sources[path].sha256}),"whole generated production identity "+path);}
let ledgerRaw=JSON.stringify({schema:"heptatorch.public.sub-integration-whole-source-ledger.v1",complete_file_derivations:derivations,source_only:true},null,2)+"\n";
capture("generated-complete-ledger",ledgerRaw);
need(ledgerRaw===expectedLedger,"entire final88-edit source ledger byte equal");
const generatedLedger=identity(ledgerRaw);
ledgerRaw=null;phaseB=null;
onEvent({stage:"complete26-production-and-ledger-byte-equal",ledger:generatedLedger,metadata:identity(metadataRaw),native_executed:false});
const review=new Function("return ("+helpers["program/review"]+");")()({
complete_parent_sources:before,complete_current_sources:after,
complete_source_ledger:expectedLedger,complete_metadata:metadataRaw,
complete_component:sourceComponent.component,complete_baseline:support.baseline,
complete_warning_controls:support.warning_controls,complete_source_plan:support.source_plan,
complete_current_ABI:support.current_ABI},U);
const reviewRaw=JSON.stringify(review,null,2)+"\n";
capture("generated-source-review",reviewRaw);
need(reviewRaw===support.expected_review,"entire2163-check source-interface result byte equal");
need(review.check_count===2163&&review.native_executed===false&&review.Torch_executed===false&&review.CPython_executed===false&&review.numeric_qualified===false,"exact reviewed SOURCE boundary");
expectedLedger=null;
need(audit.every(row=>row&&pinShape(row)),"all stable request-order complete input audit rows");
need(checks.every(row=>row&&row.pass===true),"all reserved source check slots completed at their original positions");
onEvent({stage:"complete-source-replay-finished",source_checks:review.check_count,loader_checks:checks.length,remote_unique_objects:remote.length,native_executed:false});
return {
schema:"heptatorch.public.sub-complete-integration-fresh-replay.v1",
status:"PASS_COMPLETE_SOURCE_BYTE_REPLAY_ONLY",
source_parent_publication:input.source_parent_publication,
loader_check_count:checks.length,complete_loader_checks:checks,
complete_read_roster:audit,complete_remote_unique_inputs:remote,
remote_unique_object_count:remote.length,remote_whole_input_bytes:remote.reduce((n,r)=>n+r.bytes,0),
read_roster_order:"read rows and all asynchronous validation slots allocated before await; repeated bindings retained; no sorting",
complete_bounded_source_receipts:storageReceipts,
complete_generated_capture_labels:Object.keys(captures),
all_generated_results_captured_before_comparison:true,
complete_generated_extension:identity(generatedExtension),
complete_generated_phase_A:generatedPhaseA,
complete_generated_ledger:generatedLedger,
complete_generated_metadata:identity(metadataRaw),
complete_generated_production_roster:metadata.complete_production_roster,
complete_source_review:review,
source_review_whole:identity(reviewRaw),
source_derivation_whole_bytes_equal:true,
all26_production_files_whole_equal:true,
all88_edits_complete_inverse_equal:true,
native_executed:false,Torch_executed:false,CPython_executed:false,
actual_log_or_archive_read:false,workflow_dispatched:false,refs_written:false,
numeric_qualified:false,full_frontend_qualified:false
};
}catch(error){error.complete_generated_source_captures=captures;throw error;}
}