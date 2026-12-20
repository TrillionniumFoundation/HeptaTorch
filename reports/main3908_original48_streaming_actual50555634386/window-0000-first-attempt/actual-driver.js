async function runReviewedMain3908Fixed1071Window(input,host,publication,state){
"use strict";
let partCount=0,wholeCount=0;
function capture(key,value){
 state.store(key,value);
 if(key.startsWith("R1071:PART:")&&value&&value.complete_index){partCount++;if(partCount%25===0)state.progress({phase:"complete-part-index-readback",window:input.window_input.window,parts:partCount,last_part:Number(key.slice("R1071:PART:".length))});}
 if(key.startsWith("R1071:WHOLE_FILE:")&&value&&value.complete_receipt){wholeCount++;if(wholeCount%25===0)state.progress({phase:"complete-whole-file-SHA-and-EOF",window:input.window_input.window,files:wholeCount,last_file:Number(key.slice("R1071:WHOLE_FILE:".length))});}
}
let result;
try{
 result=await host(input,{read:publication.read,tools:state.tools,load:state.load,store:capture},{execute_actual_window_bytes:true});
}catch(error){
 const raw=JSON.stringify({schema:"heptatorch.main3908.fixed1071.outer-host-exception.v1",window:input.window_input.window,error:{name:error.name,message:String(error),stack:error.stack},entire_actual_input:input,complete_bootstrap_IO:publication.snapshot(),original_decoding_not_retried:true},null,2)+"\n";
 state.store("R1071:OUTER_EXCEPTION_PENDING:"+input.window_input.window,{complete_raw:raw});
 const pin=await publication.publish(raw,"window-"+input.window_input.window+"/outer-exception.json");
 state.store("R1071:OUTER_EXCEPTION_PENDING:"+input.window_input.window,{complete_exception:pin,complete_raw:null});
 return{status:"FAIL_OUTER_HOST_EXCEPTION",complete_exception:pin};
}
const raw=JSON.stringify(result,null,2)+"\n",key="R1071:OUTER_RESULT_PENDING:"+input.window_input.window;
state.store(key,{complete_raw:raw});
const pin=await publication.publish(raw,"window-"+input.window_input.window+"/complete-outer-host-result.json");
state.store(key,{complete_result:pin,complete_raw:null});
state.progress({phase:"complete-window-terminal",window:input.window_input.window,status:result.complete_result.status,complete_result:pin,complete_terminal:result.complete_result.complete_terminal||null,complete_failure:result.complete_result.complete_failure||null,parts:partCount,files:wholeCount});
return{status:result.complete_result.status,complete_result:pin,complete_terminal:result.complete_result.complete_terminal||null,complete_failure:result.complete_result.complete_failure||null,parts:partCount,files:wholeCount};
}
