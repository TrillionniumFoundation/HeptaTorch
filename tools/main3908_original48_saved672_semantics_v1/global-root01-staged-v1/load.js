async function prepareMain3908GlobalSegmentRecovery(profilePin,input,readSourceRaw,tools,state){
"use strict";
const repo="TrillionniumFoundation/HeptaTorch",roster=[];
function need(v,m){if(!v)throw Error("global segment SOURCE loader: "+m);}
need(typeof readSourceRaw==="function","full immutable SOURCE callback");
const bootstrap={identity:{blob_sha:"b941e0e007540b1c2e7e4badf2867f0d30449de3",bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},git:{blob_sha:"04e6b32ecc7c80b05a4ca8f35e0f7893e4cbcdf4",bytes:1190,sha256:"5ca719cec9708810629c85cfdfeac8374b799fed1b87b68b02733bbb420c269b"}};
const identityRaw=await readSourceRaw(bootstrap.identity,"original-identity"),gitRaw=await readSourceRaw(bootstrap.git,"original-Git-helper");
need(typeof identityRaw==="string"&&typeof gitRaw==="string","complete fixed identity sources");
const U=new Function(identityRaw)(),gitFunction=new Function("return ("+gitRaw+");")(),git=raw=>gitFunction(raw,U),instantiate=raw=>new Function("return ("+raw+");")();
function verify(raw,p,label){const got=U.identity(raw);need(typeof raw==="string"&&got.bytes===p.bytes&&got.sha256===p.sha256&&git(raw)===p.blob_sha,"entire fixed SOURCE "+label);return raw;}
verify(identityRaw,bootstrap.identity,"identity");verify(gitRaw,bootstrap.git,"Git");
roster.push({role:"original-identity",pin:bootstrap.identity},{role:"original-Git-helper",pin:bootstrap.git});
async function read(p,label){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded SOURCE pin");
 need(!["1fad490edb97c22e8ef2a64b1567a27fa24910b1","e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b"].includes(p.blob_sha),"old timed-out actual inputs are not SOURCE dependencies");
 const slot=roster.length;roster.push({role:label,pin:p,status:"READ_PENDING"});const raw=verify(await readSourceRaw(p,label),p,label);roster[slot]={role:label,pin:p,status:"COMPLETE_VERIFIED"};return raw;}
const profileRaw=await read(profilePin,"new-recovery-profile"),profile=JSON.parse(profileRaw);
need(profile.schema==="heptatorch.main3908.global1071.segmented-recovery-source-profile.v1"&&profile.execution_enabled===false&&profile.original_failure_publication==="4b90b7f6f4ad5497867945c72243896ef4fc1c76","new explicit SOURCE only profile");
need(profile.original_source_profile.blob_sha==="9a89c68f1f4357b44ea75549d2e05836db6fd556"&&profile.original_fixed_inputs.blob_sha==="53ead19840aa1e85b0b3626465feed604b35bf9b","exact original complete environment sources");
const originalProfileRaw=await read(profile.original_source_profile,"original-source-profile"),originalProfile=JSON.parse(originalProfileRaw),manifestRaw=await read(profile.original_fixed_inputs,"original-fixed-inputs"),manifest=JSON.parse(manifestRaw),sourceRaw={identity:identityRaw,git:gitRaw},inputRaw={};
for(const[name,p]of Object.entries(originalProfile.complete_sources)){if(name==="identity"||name==="git")verify(sourceRaw[name],p,"original/"+name);else sourceRaw[name]=await read(p,"original-reader/"+name);}
for(const[name,p]of Object.entries(manifest.complete_inputs))inputRaw[name]=await read(p,"original-fixed/"+name);
const planRaw=await read(manifest.complete_global_plan,"original-global-plan"),scheduleRaw=await read(manifest.complete_read_schedule,"original-read-schedule");
const E=instantiate(sourceRaw.prepare_environment)(originalProfile,profile.original_source_profile,manifest,sourceRaw,inputRaw,planRaw,scheduleRaw);
need(E.preparation.status==="PASS_COMPLETE_FIXED_SOURCE_AND_PENDING_DATA_ONLY"&&E.preparation.actual_original_payload_reads===0&&E.preparation.actual_STARTs===0,"unchanged original SOURCE constructor only");
const localRaw={};for(const[name,p]of Object.entries(profile.complete_local_sources))localRaw[name]=await read(p,"new-local/"+name);
const dependencyRaw={};for(const[name,p]of Object.entries(profile.complete_transport_dependencies))dependencyRaw[name]=await read(p,"unchanged-dependency/"+name);
const anchorRaw={};for(const[name,p]of Object.entries(profile.complete_original_anchor))anchorRaw[name]=await read(p,"saved-failure-context/"+name);
const anchor=instantiate(localRaw.anchor)(E,anchorRaw,profile.complete_original_anchor),stages=E.P.parse(localRaw.stage_plan,"complete segmented source plan").value;
const rebuilt=instantiate(localRaw.stage_plan_builder)(E.plan,E.readSchedule,JSON.parse(inputRaw.original_binding_package));
need(E.P.valueEqual(rebuilt,stages)&&U.identity(JSON.stringify(rebuilt,null,2)+"\n").sha256===profile.complete_local_sources.stage_plan.sha256,"entire source-derived301 stage population");
const parser=new Function(dependencyRaw.lossless_json)(),codec=instantiate(dependencyRaw.capture_codec)(U,parser);
const dependencies={createState:instantiate(localRaw.state),advance:instantiate(localRaw.engine),createIO:instantiate(dependencyRaw.original_io),captureCodec:codec,createCapture:instantiate(dependencyRaw.capture)};
const factory=instantiate(localRaw.controller),controller=factory(E,profile,profilePin,stages,anchor,dependencies,tools,state);let activeController=controller,activeStage=input.stage_index;
const pending=controller.pending({...input,execute_actual_saved_original_bytes:false});
function prepareAdditionalStage(nextInput){const completed=activeController.snapshot();need(completed.phase==="DONE"&&completed.last_complete_terminal&&nextInput.stage_index===activeStage+1&&E.P.valueEqual(nextInput.previous_terminal,completed.last_complete_terminal.terminalPin),"explicit next input only after complete preceding terminal, never automatic resume");const next=factory(E,profile,profilePin,stages,anchor,dependencies,tools,state);next.pending({...nextInput,execute_actual_saved_original_bytes:false});activeStage=nextInput.stage_index;activeController=next;return next;}
return Object.freeze({SOURCE:{schema:"heptatorch.main3908.global1071.segment-SOURCE-preparation.v1",status:"PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY",repository:repo,complete_source_profile:profilePin,complete_source_read_roster:roster,original_environment_preparation:E.preparation,whole_original_failure:pinsOnly(profile.complete_original_anchor),reusable_semantic_originals:49,old_uncheckpointed_byte_evidence:37,original_failed_execution:"global1071-original50545500536-root01",complete_pending:pending,new_actual_data_reads:0,new_STARTs:0,old_executor_calls:0,original_log_or_archive_reads:0,explicit_next_stage_can_reuse_verified_source_environment:true,global_qualification:"HOLD"},prepareAdditionalStage,pending:controller.pending,expectedGO:controller.expectedGO,execute:controller.execute,snapshot:controller.snapshot,originalThrown:controller.originalThrown,originalReturned:controller.originalReturned});
function pinsOnly(map){return Object.fromEntries(Object.entries(map).map(([k,v])=>[k,{blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256}]));}
}