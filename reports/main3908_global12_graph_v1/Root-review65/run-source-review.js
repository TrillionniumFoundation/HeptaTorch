async function reviewGlobal12Root65(I,read,capture){
"use strict";
if(I.schema!=="heptatorch.Root.global12.source-review-input65.v1"||I.execute_actual_stage!==false)throw Error("fixed SOURCE-only scope");
const program=await read(I.replayer,"complete replayer"),packet=JSON.parse(await read(I.packet,"complete packet"));
const original=await new Function("return ("+program+");")()(packet,p=>read(p,"original SOURCE callback"));
capture("complete-original-replay-return",original);
if(original.status!=="PASS_COMPLETE_SOURCE_AND_EXPLICIT_NON_NATIVE_CONTROLS_ONLY"||original.SOURCE_checks!==184||original.NON_NATIVE_checks!==78||original.NON_NATIVE_cases!==17)throw Error("complete source/control counts");
if(original.SOURCE_callback_reads!==41||original.unique_complete_source_blobs!==39||original.complete_read_roster.reduce((n,r)=>n+r.pin.bytes,0)!==1297567)throw Error("complete original read population");
if(original.actual_original819_payload_reads!==0||original.actual_original_Plan_loader_engine_calls!==0||original.actual_GO_START_ref_actions!==0||original.global_qualification!=="HOLD")throw Error("SOURCE-only boundary");
if(original.whole_SOURCE_result_byte_equal!==true||original.control_stable_projection_equal!==true||original.complete_real_stack_outputs_are_retained_without_claim_of_identical_callsite_stacks!==true)throw Error("whole equality boundary");
return original;
}
