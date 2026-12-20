async function testTensor3908Saved188CaptureRepair(receiveSource,U){
"use strict";
const checks=[],diagnostics=[],cases=[];
function need(v,label){if(!v)throw Error("saved188 capture repair: "+label);checks.push({label,pass:true});}
const exports=new Function(receiveSource+";return {Receive:createTensor3908Saved188Receiver,Capture:createTensor3908Saved188LocalCapture};")();
const fakePin={blob_sha:"1".repeat(40),bytes:1,sha256:"2".repeat(64)},whole={bytes:1,sha256:"3".repeat(64)},profile={fixed_original_ZIP:whole,fixed_publications:{scope:"NON_NATIVE_CAPTURE_CONTROL_ONLY"},required_inputs:{"saved/join_result":fakePin}},data={profile,plan:{whole_ZIP:whole},planPin:fakePin};
const B={data:()=>data,equal:(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin:x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256}),identity:x=>({bytes:x.bytes,sha256:x.sha256}),profilePin:fakePin};
async function scenario(label,primary,secondary,options){
 const calls={read:0,state:0,publish:0,snapshot:0,codec:0},attempted=[];
 const IO={async read(){calls.read++;throw primary;},async publish(raw,path){calls.publish++;attempted.push({publication_path:path,complete_publication_raw:raw});throw options.publication;},snapshot(){calls.snapshot++;if(options.snapshot_throws)throw options.snapshot_error;return[{scope:"NON_NATIVE",operation:"mock_read",status:"REJECTED"}];},gitBlobSha:()=>"1".repeat(40)};
 const codec=new Proxy({}, {get(){calls.codec++;throw Error("NON_NATIVE codec must not be touched");}});
 const instance=exports.Receive({B,token:{NON_NATIVE:true},U,UTF8:{},codec,zipReader:codec,streamingSHA256:null,IO,hostSourcePins:{NON_NATIVE:true}},()=>undefined,(key,value)=>{
  calls.state++;attempted.push({state_key:key,complete_state_before_callback:JSON.parse(JSON.stringify(value))});
  if(options.mutate){value.status="EXTERNAL_MUTATION";value.complete_original_error.message="EXTERNAL_MUTATION";value.complete_members_before_failure.push({not_original:true});}
  if(options.reject_state_from===undefined||calls.state>=options.reject_state_from)throw secondary;
 });
 let caught=false,thrown;
 try{await instance.execute({mode:"receive-fixed188-original-members-once",execution_id:"NON_NATIVE-"+label,root_go:fakePin,start:fakePin,root_go_publication:"4".repeat(40)});}catch(e){caught=true;thrown=e;}
 const snap=instance.snapshot(),first=JSON.parse(snap.complete_first_failure_raw),last=JSON.parse(snap.complete_final_failure_raw);
 need(caught&&Object.is(thrown,primary),label+": identical original thrown value");
 need(snap.original_primary_present===true&&Object.prototype.hasOwnProperty.call(snap,"original_primary_value")&&Object.is(snap.original_primary_value,primary),label+": exact original value independently exposed");
 need(first.durable_START_entered===false&&first.complete_members_before_failure.length===0&&first.complete_published_parts_before_failure.length===0&&first.public_tensor_qualified===false&&first.automatic_retry_permitted===false,label+": complete original failure and explicit no-START scope");
 need(calls.read===1&&calls.codec===0&&last.durable_START_entered===false,label+": one mock read and zero codec/ZIP/START");
 const expectedStage=options.reject_state_from===2?"final_failure_state_callback":"initial_failure_state_callback";
 need(snap.complete_secondary_values.some(r=>r.stage===expectedStage&&Object.is(r.value,secondary)),label+": exact secondary error separately retained");
 need(snap.complete_secondary_errors.some(r=>r.stage===expectedStage&&r.complete_error.value_type===(secondary===null?"null":typeof secondary)),label+": secondary type remains losslessly described");
 if(options.reject_state_from===2){
  need(calls.state===2&&calls.publish===1&&snap.complete_secondary_values.some(r=>r.stage==="failure_publication"&&Object.is(r.value,options.publication)),label+": publication and final-state errors kept separately");
  need(last.complete_failure_publication_error.value_type===(options.publication===null?"null":typeof options.publication),label+": original publication throw type retained");
 }else need(calls.state===1&&calls.publish===0&&last.failure_publication_skipped_after_state_error===true,label+": stop external operations after failed state callback");
 if(options.mutate)need(first.status==="FAIL_OR_UNKNOWN_STOP_NO_RETRY"&&last.status==="FAIL_OR_UNKNOWN_STOP_NO_RETRY"&&first.complete_original_error.message!=="EXTERNAL_MUTATION"&&first.complete_members_before_failure.length===0,label+": independent local capture cannot be mutated through state callback");
 if(options.snapshot_throws)need(snap.complete_secondary_values.filter(r=>r.stage.endsWith("_IO_snapshot")&&Object.is(r.value,options.snapshot_error)).length===2&&first.complete_IO_before_failure_publication.status==="IO_SNAPSHOT_FAILED",label+": both snapshot errors preserved without replacing primary");
 if(options.sealed)need(snap.complete_secondary_errors.some(r=>r.stage==="primary_error_capture_attachment"),label+": sealed primary remains recoverable through receiver snapshot");
 if(primary===undefined||primary===null)need(first.complete_original_error.value_type===(primary===null?"null":"undefined"),label+": null and undefined are never conflated");
 const checkBefore=JSON.stringify(instance.snapshot().complete_secondary_errors);snap.complete_secondary_errors[0].stage="EXTERNAL_MUTATION";
 need(JSON.stringify(instance.snapshot().complete_secondary_errors)===checkBefore,label+": exposed secondary metadata is an independent copy");
 diagnostics.push({label,scope:"NON_NATIVE_SOURCE_CONTROL_ONLY",complete_snapshot:instance.snapshot(),complete_attempted_external_values:attempted,complete_calls:calls});
 cases.push({label,scope:"NON_NATIVE_SOURCE_CONTROL_ONLY",original_type:primary===null?"null":typeof primary,secondary_type:secondary===null?"null":typeof secondary,exact_primary_preserved:true,complete_local_failure_preserved:true,complete_calls:calls,actual_START_created:false,actual_payload_reads:0,actual_Git_tools:0,actual_codec_calls:0});
}
await scenario("error-state-error",new Error("NON_NATIVE_PRIMARY_READ"),new Error("NON_NATIVE_STATE_THROW"),{mutate:true});
await scenario("null-primary",null,new Error("NON_NATIVE_STATE_THROW"),{});
await scenario("undefined-primary",undefined,new Error("NON_NATIVE_STATE_THROW"),{});
await scenario("null-secondary",new Error("NON_NATIVE_PRIMARY_READ"),null,{});
await scenario("undefined-secondary",new Error("NON_NATIVE_PRIMARY_READ"),undefined,{});
await scenario("false-primary",false,new Error("NON_NATIVE_STATE_THROW"),{});
await scenario("zero-primary",0,new Error("NON_NATIVE_STATE_THROW"),{});
await scenario("snapshot-null-secondary",new Error("NON_NATIVE_PRIMARY_READ"),undefined,{snapshot_throws:true,snapshot_error:null});
await scenario("publication-and-final-state",new Error("NON_NATIVE_PRIMARY_READ"),new Error("NON_NATIVE_FINAL_STATE_THROW"),{reject_state_from:2,publication:undefined});
await scenario("sealed-primary",Object.freeze(new Error("NON_NATIVE_SEALED_PRIMARY")),new Error("NON_NATIVE_STATE_THROW"),{sealed:true});
const local=exports.Capture(),neutral={schema:"NON_NATIVE_CAPTURE_HELPER_CONTROL_ONLY",complete_result:{bytes:[0,255,128],meaning:"neutral data, not a current188 receipt"}},neutralRaw=JSON.stringify(neutral,null,2)+"\n",stateFailure=new Error("NON_NATIVE_NEUTRAL_RETURN_STATE_THROW");
local.terminal(neutralRaw);local.returned(neutral);
let stateThrown;
try{const external=local.state("NON_NATIVE-neutral",{scope:"NON_NATIVE",complete_result:neutral});external.complete_result.complete_result.bytes[0]=99;throw stateFailure;}catch(e){local.primary(e);stateThrown=e;}
const neutralSnapshot=local.snapshot();
need(stateThrown===stateFailure&&neutralSnapshot.original_primary_value===stateFailure,"neutral helper: exact state error");
need(neutralSnapshot.complete_terminal_raw===neutralRaw&&neutralSnapshot.complete_primary_return_raw===neutralRaw,"neutral helper: complete return and terminal retained before external state failure");
need(JSON.parse(neutralSnapshot.complete_last_state_raw).complete_result.complete_result.bytes[0]===0,"neutral helper: independent full state before callback mutation");
need(neutralSnapshot.complete_first_failure_raw===null&&neutralSnapshot.complete_final_failure_raw===null,"neutral helper never fabricates a current188 success or failure receipt");
diagnostics.push({label:"neutral primary return capture",scope:"NON_NATIVE_HELPER_ONLY_NOT_A_CURRENT_RECEIPT",complete_snapshot:neutralSnapshot,complete_neutral_input:neutral});
need(cases.length===10&&cases.every(x=>x.actual_START_created===false&&x.actual_payload_reads===0&&x.actual_Git_tools===0&&x.actual_codec_calls===0),"all focused controls remain SOURCE-only");
return{result:{schema:"heptatorch.public.tensor3908.saved188-capture-repair-controls.v1",status:"PASS_FOCUSED_NON_NATIVE_CAPTURE_CONTROLS_ONLY",complete_checks:checks,check_count:checks.length,complete_scenarios:cases,neutral_helper_control:true,actual_current_receipts_created:false,actual_GO_or_START_created:false,actual_original_payload_reads:0,actual_codec_or_ZIP_calls:0,actual_Git_tool_calls:0,public_tensor_qualified:false,complete_original_stacks_stored_separately:true},complete_diagnostics:diagnostics};
}
