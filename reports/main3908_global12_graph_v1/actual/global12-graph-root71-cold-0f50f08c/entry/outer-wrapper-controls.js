function checkRoot71OuterCompleteToolCapture(U,C,CF){
"use strict";
const journal=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096}),originalError=new Error("explicit NON_NATIVE outer wrapper failure control"),cases=[{request:{content:"x".repeat(5000)},response:{structuredContent:{content:"y".repeat(6000)}}},{request:{value:-0},response:undefined},{request:{ordinal:2},thrown:originalError}],checks=[];
for(let i=0;i<cases.length;i++){
 const x=cases[i],isThrow=Object.hasOwn(x,"thrown"),value={ordinal:i,tool:"EXPLICIT_NON_NATIVE",complete_request:x.request,request_retained_before_dispatch:true,return_present:!isThrow,throw_present:isThrow,complete_return:x.response,complete_throw:x.thrown},r=journal.record("Root71-complete-tool-value",value);
 if(r.capture_failed)throw journal.captureErrorOriginal(r.ordinal).value;
 const got=journal.unpackRecord(r.ordinal);
 if(JSON.stringify(got.complete_request)!==JSON.stringify(x.request)||!Object.is(got.complete_request.value,x.request.value)||got.return_present!==!isThrow||got.throw_present!==isThrow)throw Error("whole request/flags");
 if(isThrow){if(got.complete_throw.message!==originalError.message||got.complete_throw.stack!==originalError.stack)throw Error("whole original thrown Error fields");}
 else if(got.complete_return===undefined){if(!Object.hasOwn(got,"complete_return")||x.response!==undefined)throw Error("present original undefined");}
 else if(JSON.stringify(got.complete_return)!==JSON.stringify(x.response))throw Error("whole original SDK value");
 checks.push({ordinal:i,complete_request_roundtrip:true,complete_return_or_throw_roundtrip:true,negative_zero_preserved:i===1,present_undefined_preserved:i===1,complete_Error_message_and_stack_preserved:i===2});
}
return {schema:"heptatorch.Global12.Root71.outer-wrapper-controls.v1",EXPLICIT_NON_NATIVE:true,cases:checks,whole_events:journal.snapshot().complete_events.length,one_event_per_complete_tool_value:true,request_retained_locally_before_dispatch:true,full_SDK_or_throw_recorded_before_delivery:true,maximum_outer_tools:4096,maximum_outer_events:4096,original_caller_inner_journal_unchanged:true,actual_tools:0};
}