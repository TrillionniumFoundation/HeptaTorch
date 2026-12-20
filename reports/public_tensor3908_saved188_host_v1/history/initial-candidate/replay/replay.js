function createTensor3908Saved188SourceReplay(U,UTF8,gitBlobSha){
"use strict";
return async function replayTensor3908Saved188Source(packet,readRaw,capture){
 const reads=[],checks=[],cache=new Map();
 function need(v,label){if(!v)throw Error("saved188 fresh SOURCE: "+label);checks.push({label,pass:true});}
 function captured(label,raw){need(typeof raw==="string"&&capture(label,raw)===undefined,"complete generated text captured before compare "+label);}
 async function read(p,label){
  const slot=reads.length;reads.push(null);const check=checks.length;checks.push(null,null,null);
  const prior=cache.has(p.blob_sha);if(!prior)cache.set(p.blob_sha,Promise.resolve().then(()=>readRaw(p,label)));
  const raw=await cache.get(p.blob_sha),id=typeof raw==="string"?U.identity(raw):null;
  const conditions=[typeof raw==="string",id&&id.bytes===p.bytes&&id.sha256===p.sha256,typeof raw==="string"&&gitBlobSha(raw)===p.blob_sha];
  for(let i=0;i<3;i++){if(!conditions[i]){const e=new Error("complete original SOURCE "+label+" check"+i);e.complete_original_received_raw=raw;throw e;}checks[check+i]={label:label+" / "+["complete raw","bytes and SHA256","Git blob identity"][i],pass:true};}
  reads[slot]={ordinal:slot,label,pin:{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},from_complete_verified_cache:prior};return raw;
 }
 const manifestRaw=await read(packet.input,"fixed source review input"),m=JSON.parse(manifestRaw);
 need(m.schema==="heptatorch.public.tensor3908.saved188-source-review-input.v1"&&m.no_actual_payload_or_GO_or_START===true,"fixed source-only input schema");
 const sources={};for(const n of m.original_required_order)sources[n]=null;
 const extras={};const names=Object.keys(m.current_modules);
 const fixedExtras={plan:m.complete_plan,pending:m.expected_pending,loader_capture:m.expected_loader_capture,controls:m.controls,controls_result:m.expected_control_result,controls_diagnostics:m.complete_control_diagnostics,controls_capture:m.complete_control_capture,loader_derivation:m.loader_derivation,first_bindings_draft:m.first_bindings_draft,original_failure:m.first_prepare_failure,correction:m.complete_source_correction,review:packet.review,expected_review:packet.expected_review,prior_loader:packet.prior_loader};
 for(const n of names)extras[n]=null;for(const n of Object.keys(fixedExtras))extras[n]=null;
 const jobs=[...m.original_required_order.map(n=>({label:"original/"+n,p:m.original_required_inputs[n],kind:"original",name:n})),...names.map(n=>({label:"current/"+n,p:m.current_modules[n],kind:"extra",name:n})),...Object.entries(fixedExtras).map(([n,p])=>({label:"evidence/"+n,p,kind:"extra",name:n}))];
 const complete=await Promise.allSettled(jobs.map(async j=>{const raw=await read(j.p,j.label);return{...j,raw};}));
 for(let i=0;i<complete.length;i++){const x=complete[i];need(x.status==="fulfilled","complete fixed read slot "+i);if(x.value.kind==="original")sources[x.value.name]=x.value.raw;else extras[x.value.name]=x.value.raw;}
 need(Object.values(sources).every(x=>typeof x==="string")&&Object.values(extras).every(x=>typeof x==="string"),"all full source dictionaries filled in reserved order");
 const forbidden=new Set(JSON.parse(sources["saved/join_result"]).complete_parts.map(x=>x.canonical_base64.blob_sha));
 need(reads.every(r=>!forbidden.has(r.pin.blob_sha)),"fresh SOURCE read roster contains zero actual ZIP payloads");
 const expected=JSON.parse(extras.loader_capture),bodyBySha=new Map();
 for(const [n,raw]of Object.entries(sources))bodyBySha.set(m.original_required_inputs[n].blob_sha,raw);
 for(const [n,raw]of Object.entries(m.current_modules))bodyBySha.set(raw.blob_sha,extras[n]);
 bodyBySha.set(m.complete_plan.blob_sha,extras.plan);
 const requested=[],sourceCaptures=[],loader=new Function(extras.loader+";return loadTensor3908Saved188OriginalFiles;")();
 const loaderValue=await loader({mode:"pending"},async p=>{need(!forbidden.has(p.blob_sha)&&bodyBySha.has(p.blob_sha),"loader requests only a complete SOURCE input");requested.push(p);return bodyBySha.get(p.blob_sha);},{capture_source:x=>{const raw=JSON.stringify(x,null,2)+"\n";captured("complete-source-before-plan-comparison",raw);sourceCaptures.push({complete_plan:U.identity(x.complete_plan_raw),complete_pending:U.identity(JSON.stringify(x.complete_pending,null,2)+"\n"),complete_read_roster:x.complete_read_roster});}});
 const generatedCapture={status:"PASS_SOURCE_ONLY_PENDING_LOADER",complete_result:loaderValue,complete_reads:requested,complete_source_capture_pins:sourceCaptures,actual_ZIP_payload_reads:0,actual_member_decodes:0};
 const generatedRaw=JSON.stringify(generatedCapture,null,2)+"\n";captured("complete-pending-loader-capture",generatedRaw);need(generatedRaw===extras.loader_capture,"entire pending loader result byte equality");
 const boundary=new Function(extras.controls+";return testTensor3908Saved188SourceBoundaries;")();
 const controlled=await boundary({profile:extras.profile,raws:sources,bindings:extras.bindings,receive:extras.receive,hostSourcePins:loaderValue.complete_host_source_pins},U,UTF8,gitBlobSha);
 const controlledRaw=JSON.stringify(controlled,null,2)+"\n";captured("complete-source-boundary-return-including-original-stacks",controlledRaw);
 const stableControlRaw=JSON.stringify(controlled.result,null,2)+"\n";captured("complete-source-boundary-result",stableControlRaw);
 need(stableControlRaw===extras.controls_result,"whole boundary result equal; full diagnostic stacks captured, not normalized or compared across calls");
 const originalCapture=JSON.parse(extras.controls_capture);
 need(JSON.stringify(originalCapture.complete_return.result,null,2)+"\n"===extras.controls_result&&JSON.stringify(originalCapture.complete_return.complete_diagnostics,null,2)+"\n"===extras.controls_diagnostics,"full original control capture and both saved sections");
 const reviewInput={profile:extras.profile,plan:extras.plan,pending:extras.pending,loader_capture:extras.loader_capture,controls_result:extras.controls_result,correction:extras.correction,loader_derivation:extras.loader_derivation,original_failure:extras.original_failure,raws:sources,bindings:extras.bindings,receive:extras.receive,loader:extras.loader,controls:extras.controls,prior_loader:extras.prior_loader,first_bindings_draft:extras.first_bindings_draft};
 const result=new Function(extras.review+";return reviewTensor3908Saved188Sources;")()(reviewInput,U,gitBlobSha),resultRaw=JSON.stringify(result,null,2)+"\n";
 captured("complete-source-review-result",resultRaw);need(resultRaw===extras.expected_review,"whole source review result byte equality");
 need(reads.every(Boolean)&&checks.every(Boolean),"no dropped read or check slots");
 return{schema:"heptatorch.public.tensor3908.saved188-source-replay.v1",status:"PASS_FULL_FIXED_SOURCE_REPLAY_ONLY",complete_read_roster:reads,complete_replay_checks:checks,check_count:checks.length,complete_loader_capture:generatedCapture,complete_boundary_result:controlled.result,complete_source_review:result,complete_original_boundary_diagnostics:packet.original_control_diagnostics,complete_fresh_boundary_diagnostics_captured:true,diagnostic_stack_equality_claimed:false,original_plan_identity:{blob_sha:gitBlobSha(extras.plan),...U.identity(extras.plan)},source_checks:3575,boundary_checks:25,source_interface_checks:result.check_count,actual_original_ZIP_payload_reads:0,actual_member_inflations:0,actual_GO_or_START_created:false,refs_written:false,native_or_Torch_executed:false,public_tensor_qualified:false};
};
}
