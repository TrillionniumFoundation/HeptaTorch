async function replayAdam16ContextFix(ready,readBlobRawString,identity){
"use strict";
if(ready.schema!=="heptatorch.adam16.context-fix.ready.v1"||typeof readBlobRawString!=="function"||typeof identity!=="function")throw Error("fixed complete Adam16 replay API");
const cache=new Map();
async function get(row){
 if(!row||!/^[0-9a-f]{40}$/.test(row.blob_sha)||typeof row.bytes!=="number"||!/^[0-9a-f]{64}$/.test(row.sha256))throw Error("complete immutable blob locator required");
 let raw=cache.get(row.blob_sha);if(raw===undefined){raw=await readBlobRawString(row.blob_sha);if(typeof raw!=="string")throw Error("blob reader must return whole raw string");cache.set(row.blob_sha,raw);}
 const p=identity(raw);if(p.bytes!==row.bytes||p.sha256!==row.sha256)throw Error("complete raw blob identity mismatch "+row.blob_sha);return raw;
}
const inp=JSON.parse(await get(ready.complete_input));
if(inp.schema!=="heptatorch.adam16.context-fix.complete-replay-inputs.v1")throw Error("complete original replay input shape");
for(const source of Object.values(inp.diagnostic_sources)){
 if(await get({...source.identity,blob_sha:source.origin.blob_sha})!==source.raw)throw Error("entire original diagnostic source mismatch");
}
for(const source of Object.values(inp.review_dependencies)){
 if(await get({...source.identity,blob_sha:source.origin.blob_sha})!==source.raw)throw Error("entire original review dependency mismatch");
}
for(const source of Object.values(inp.generator_input.originals)){
 if(await get({...source.identity,blob_sha:source.blob_sha})!==source.raw)throw Error("entire original generator source mismatch");
}
const generator=new Function(await get(ready.programs.generator)+"\nreturn generateAdam16VerifiedOuterContextBridge;")();
const generated=generator(inp.generator_input,identity);
if(JSON.stringify(generated,null,2)+"\n"!==await get(ready.expected.derivation))throw Error("full twelve-edit source derivation differs");
for(const row of ready.production_files){
 const made=generated.production.find(x=>x.path===row.path);if(!made||await get(row)!==made.raw)throw Error("complete generated production differs");
}
const decoder=new Function(await get(ready.programs.decoder)+"\nreturn decodeAdam16RegistryEvidence;")();
const capsule=JSON.parse(await get(inp.codec_inputs.codec));
const decoderInput={logRaw:await get(inp.official.log),codecRaw:capsule.codec.source,utf8Raw:await get(inp.codec_inputs.utf8),jsonRaw:await get(inp.codec_inputs.json),shaRaw:await get(inp.codec_inputs.sha),receiverRaw:await get(inp.codec_inputs.receiver),pins:inp.decoder_input_identities};
const decoded=decoder(decoderInput,identity);
for(const row of inp.reports){
 const fromLog=decoded.files.find(x=>x.path===row.original_path);if(!fromLog||await get(row)!==fromLog.raw)throw Error("whole original report does not match official log "+row.original_path);
}
if(inp.reports.length!==decoded.files.length)throw Error("entire selected report population differs");
const transport={...decoded,files:decoded.files.map(f=>{const {raw,...m}=f;return{...m,complete_raw_blob:inp.reports.find(r=>r.original_path===f.path)};})};
if(JSON.stringify(transport,null,2)+"\n"!==await get(ready.expected.transport))throw Error("whole transport proof differs");
const official={};for(const k of ["run","jobs","artifacts"]){const row=inp.official[k];official[k]={raw:await get(row),identity:{bytes:row.bytes,sha256:row.sha256},origin:{blob_sha:row.blob_sha}};}
const diagnostic=new Function(await get(ready.programs.diagnostic)+"\nreturn diagnoseAdam16ActualContextFailure;")()({
 sources:inp.diagnostic_sources,official,reports:decoded.files,strictJSON:{raw:decoderInput.jsonRaw,identity:{bytes:inp.codec_inputs.json.bytes,sha256:inp.codec_inputs.json.sha256},blob_sha:inp.codec_inputs.json.blob_sha},
 log:{raw:decoderInput.logRaw,identity:{bytes:inp.official.log.bytes,sha256:inp.official.log.sha256},blob_sha:inp.official.log.blob_sha}
},identity);
if(JSON.stringify(diagnostic,null,2)+"\n"!==await get(ready.expected.diagnostic))throw Error("whole original failure diagnosis differs");
const finite=new Function(await get(ready.programs.finite)+"\nreturn reviewAdam16OuterContextBridge;")()({
 generated,originals:inp.generator_input.originals,paths:inp.generator_input.paths,dependencies:inp.review_dependencies,
 actualContext:diagnostic.application_boundary.outer_context,actualNative:diagnostic.original_complete_native_reports.native
},identity);
if(JSON.stringify(finite,null,2)+"\n"!==await get(ready.expected.finite))throw Error("whole finite context-bridge source review differs");
const output={schema:"heptatorch.adam16.context-fix.complete-replay.v1",status:"PASS_COMPLETE_READ_ONLY_FAILURE_AND_SOURCE_FIX_REPLAY",
 complete_source_derivation:generated,complete_actual_transport:transport,complete_actual_diagnosis:diagnostic,complete_finite_source_review:finite,
 received_original_reports:inp.reports,actual_original_failure_conclusion:"failure",corrected_application_qualification:"PENDING_ACTUAL_EXECUTION",
 production_files:ready.production_files,Python_native_or_Torch_executed:false,refs_written:false};
if(JSON.stringify(output,null,2)+"\n"!==await get(ready.expected.complete_replay))throw Error("whole complete replay output differs");
return output;
}