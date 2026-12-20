async function runMain3908CompleteGlobalSourceChecks(profileRaw,profilePin,manifestRaw,sourceRaw,inputRaw,planRaw,scheduleRaw,associationSpecRaw,associationProgramRaw,pendingRaw){
"use strict";
const instantiate=s=>new Function("return ("+s+");")();
const U=new Function(sourceRaw.identity)(),P=instantiate(sourceRaw.json_types)(U),H=instantiate(sourceRaw.git),git=s=>H(s,U);
const profile=P.parse(profileRaw,"complete source profile").value,manifest=P.parse(manifestRaw,"complete input manifest").value,pendingInput=P.parse(pendingRaw,"whole source-only pending input").value;
const E=instantiate(sourceRaw.prepare_environment)(profile,profilePin,manifest,sourceRaw,inputRaw,planRaw,scheduleRaw);
let actualIO=0;const io=Object.fromEntries(["read","publish","capture","claim"].map(name=>[name,()=>{actualIO++;throw Error("SOURCE control attempted forbidden "+name);}]));
const pending=await E.execute(pendingInput,null,io,E);
if(pending.status!=="HOLD_MISSING_COMPLETE_ORIGINAL_RECEIPTS"||pending.pending_whole_receipt_ordinals.length!==243||pending.complete_known_whole_receipts!==828||actualIO!==0)throw Error("complete original243 missing SOURCE gate");
const clone=x=>P.parse(P.canonical(x),"source control input").value,variants=[
 {name:"actual flag cannot bypass missing243",edit:x=>{x.execute_actual_saved_original_bytes=true;x.execution_id="source-rejection";},authorization:null,message:"all1071 complete originals must be saved"},
 {name:"existing known827 receipt cannot be replaced",edit:x=>{x.complete_added_saved_whole_receipts=[{ordinal:827,whole_receipt:profilePin}];},authorization:null,message:"exact ordered suffix additions"},
 {name:"receipt locator bound cannot be enlarged",edit:x=>{x.complete_added_saved_whole_receipts=[{ordinal:828,whole_receipt:{blob_sha:profilePin.blob_sha,bytes:1048577,sha256:profilePin.sha256}}];},authorization:null,message:"complete bounded whole-file receipt locator"},
 {name:"START cannot be silently reused",edit:x=>{x.execution_start={unverified_reused_START:true};},authorization:null,message:"no implicit global resume or reused START"},
 {name:"prior global execution cannot be implicitly resumed",edit:x=>{x.prior_global_execution={unverified_prior_run:true};},authorization:null,message:"no implicit global resume or reused START"},
 {name:"nonboolean execution switch is refused",edit:x=>{x.execute_actual_saved_original_bytes=1;},authorization:null,message:"source-only pending has no execution grant"},
 {name:"pending mode cannot carry an execution grant",edit:x=>{},authorization:{unexpected:true},message:"source-only pending has no execution grant"}
],refusals=[];
for(const v of variants){
 const x=clone(pendingInput);v.edit(x);let caught=null;
 try{await E.execute(x,v.authorization,io,E);}catch(e){caught={name:String(e.name||"Error"),message:String(e.message||e)};}
 if(!caught||!caught.message.includes(v.message)||actualIO!==0)throw Error("SOURCE refusal did not stop before IO: "+v.name);
 refusals.push({name:v.name,complete_input:x,authorization:v.authorization,expected_message_substring:v.message,observed_error:caught,actual_IO_calls:actualIO,original_payload_reads:0,actual_STARTs:0,native_Python_or_Torch_executed:false});
}
const association=instantiate(associationProgramRaw)(P.parse(associationSpecRaw,"whole source association specification").value,profile,manifest,sourceRaw,inputRaw,U,P,git);
return{schema:"heptatorch.main3908.original48.complete-global-source-review.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_AND_PENDING_REFUSALS_ONLY",complete_source_profile:profilePin,complete_source_preparation:E.preparation,complete_pending_input:pendingInput,complete_pending_result:pending,complete_actual_gate_source_refusals:refusals,complete_source_function_associations:association,source_scope:{whole_source_checks:E.preparation.whole_source_checks,complete_plan_checks:E.preparation.complete_plan_checks,complete_read_schedule_checks:E.preparation.complete_read_schedule_checks,source_constructor_checks:E.preparation.source_constructor_checks,whole_function_interface_checks:association.source_checks,pre_IO_refusals:refusals.length},all_original_limits_unchanged:true,original_16MiB_refusals_preserved:true,complete_original_files_still_missing:243,prior32_result_bodies_not_read_here:true,original_payload_reads:0,actual_IO_calls:actualIO,actual_STARTs:0,Python_native_or_Torch_executed:false,archive_or_original_joblog_reads:0,global_qualification:"HOLD",actual_IO_wrapper_review_still_required:true};
}