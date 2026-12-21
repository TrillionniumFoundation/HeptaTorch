async function replayTensor188BoundedCaptureV2(fixed,phase,readWhole,onCapture){
"use strict";
if(!fixed||fixed.schema!=="heptatorch.tensor188.capture-v2.fixed-replay-input.v1"||!["source","graph","root","Root_findings","prepare"].includes(phase)||typeof readWhole!=="function")throw Error("fixed SOURCE-only replay arguments");
const cache=new Map(),reads=[],same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
async function initial(p,label){if(!p||typeof p.blob_sha!=="string"||!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>33554432||typeof p.sha256!=="string")throw Error("complete bounded SOURCE pin");const raw=await readWhole(p,label);if(typeof raw!=="string")throw Error("whole SOURCE body");cache.set(p.blob_sha,{pin:p,raw});reads.push({ordinal:reads.length,label,pin:p});return raw;}
const identityRaw=await initial(fixed.dependencies.identity,"identity"),U=new Function(identityRaw)();
const utfRaw=await initial(fixed.dependencies.utf8,"utf8"),T=new Function(utfRaw+";return createStrictUtf8;")()();
const gitRaw=await initial(fixed.dependencies.git_identity,"git_identity"),Git=new Function(gitRaw+";return createReceiptGitBlobIdentity;")()(T),G=s=>Git.gitBlob(T.encode(s));
const id=s=>({blob_sha:G(s),...U.identity(s)});
for(const r of reads)if(!same(id(cache.get(r.pin.blob_sha).raw),r.pin))throw Error("complete bootstrap SOURCE identity");
async function read(p,label){const previous=cache.get(p.blob_sha);if(previous){if(!same(previous.pin,p))throw Error("complete cached SOURCE pin");return previous.raw;}const raw=await initial(p,label);if(!same(id(raw),p))throw Error("complete SOURCE SHA/Git/length "+label);return raw;}
const J=new Function(await read(fixed.dependencies.lossless_json,"lossless_json")+";return parseLargeLosslessJson;")(),C=new Function(await read(fixed.dependencies.capture_codec,"capture_codec")+";return createDptrMetadataCaptureCodec;")()(U,J);
const render=v=>JSON.stringify(v,null,2)+"\n",core=await read(fixed.production.bounded_capture,"bounded_capture");
let result;
if(phase==="graph"){
 const program=await read(fixed.programs.graph_controls,"graph_controls");
 result=await new Function(program+";return runTensor188BoundedCaptureV2Controls;")()({U,UTF8:T,Git,J,C,GraphSource:core});
}else if(phase==="root"){
 const program=await read(fixed.programs.root_controls,"root_controls"),callerSource=await read(fixed.production.Root_bounded_caller,"Root_bounded_caller"),input=J(await read(fixed.production.finite_input,"finite_input")).value;
 result=await new Function(program+";return runTensor188CaptureV2RootCallerModels;")()({U,T,G,J,C,callerSource,captureSource:core,captureGitSource:gitRaw,fixedInput:input});
}else if(phase==="Root_findings"){
 const program=await read(fixed.programs.Root_findings,"Root_findings"),beforeSource=await read(fixed.history.core_before_Root_findings,"core_before_Root_findings");
 result=await new Function(program+";return reviewTensor188CaptureV2RootFindings;")()({U,T,Git,J,C,beforeSource,afterSource:core});
}else if(phase==="prepare"){
 const program=await read(fixed.programs.prepare_only,"prepare_only"),prepareSource=await read(fixed.production.finite_prepare,"finite_prepare"),input=J(await read(fixed.production.finite_input,"finite_input")).value;
 result=await new Function(program+";return replayTensor188CaptureV2SourcePreparation;")()({U,G,prepareSource,input,expectedSources:fixed.prepare_sources,readSource:read});
}else{
 const manifest=J(await read(fixed.derivation,"derivation_manifest")).value,parts=[];let at=0;
 for(const p of manifest.complete_parts){if(p.ordinal!==parts.length||p.start!==at)throw Error("complete source ledger part order");const raw=await read(p,"ledger_part_"+p.ordinal);if(p.end!==at+raw.length)throw Error("complete source ledger extent");parts.push(raw);at=p.end;}
 const raw=parts.join("");if(!same(id(raw),manifest.logical_whole))throw Error("entire source ledger identity");
 const ledger=J(raw).value,raws={};for(const [role,p]of Object.entries(fixed.production))raws[role]=await read(p,"production/"+role);
 const deriveSource=await read(fixed.programs.derive,"derive"),derive=new Function(deriveSource+";return deriveCompleteSourceCoordinates;")();
 const originalRootCapture=await read(fixed.dependencies.Root_capture,"Root_capture"),prepareResult=J(await read(fixed.expected.prepare,"complete_expected_prepare")).value,coreBeforeRootFix=await read(fixed.history.core_before_Root_findings,"core_before_Root_findings"),rootFix=J(await read(fixed.history.Root_two_edit_inverse,"Root_two_edit_inverse")).value,oldLargeModel=J(await read(fixed.history.large_model_receipt,"large_model_receipt")).value;
 const program=await read(fixed.programs.source_review,"source_review");
 result=new Function(program+";return reviewTensor188BoundedCaptureV2Source;")()({U,G,ledger,raws,derive,originalRootCapture,prepareResult,coreBeforeRootFix,rootFix,oldLargeModel});
}
const originalRaw=render(result);
if(typeof onCapture==="function")await onCapture({phase,kind:"COMPLETE_ORIGINAL_RESULT_AND_ENGINE_DIAGNOSTICS",raw:originalRaw,pin:id(originalRaw)});
const stable=JSON.parse(originalRaw);
for(const failure of stable.complete_engine_failures??[]){const value=failure.complete_error??failure;if(Object.hasOwn(value,"complete_stack"))value.complete_stack="SAVED_SEPARATELY_IN_COMPLETE_ORIGINAL_ENGINE_DIAGNOSTICS";}
const raw=render(stable),expected=await read(fixed.expected[phase],"expected/"+phase);
if(raw!==expected)throw Error("entire SOURCE/NON_NATIVE stable result differs "+phase);
const receipt={schema:"heptatorch.tensor188.capture-v2.complete-phase-replay.v1",phase,status:"PASS_COMPLETE_EXPECTED_BYTES",complete_result:id(raw),checks:stable.checks??null,models:stable.models??stable.cases??null,complete_original_engine_result:id(originalRaw),stable_projection:"Only complete_engine_failures complete_stack fields are separately retained; all other fields remain exact.",complete_read_roster:reads,unique_source_blobs:cache.size,actual_member_or_payload_or_log_or_START_or_refs:0};
if(typeof onCapture==="function")await onCapture({phase,kind:"COMPLETE_REPLAY_RECEIPT",raw:render(receipt),pin:id(render(receipt))});
return{result:stable,complete_raw:raw,receipt};
}
