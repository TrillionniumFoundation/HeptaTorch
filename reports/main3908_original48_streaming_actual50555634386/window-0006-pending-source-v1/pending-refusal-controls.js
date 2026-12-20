async function checkFixed1071Window6PendingRefusals(derivation,U,gitBlobSha){
"use strict";
const fn=new Function(derivation.complete_program+";return prepareFixed1071Window6Pending;")(),cases=[],checks=[];
const need=(v,s)=>{if(!v)throw Error("W6 pending refusal control: "+s);checks.push(s);};
const seed=JSON.parse(derivation.complete_preparation_input_raw);
const tests=[
 ["non-null inherited official identity",h=>{h.window_input.complete_official_pins.run={blob_sha:"1300eae5990a8741a3057f4169382a6f4894b21d",bytes:13778,sha256:"aeb950ce69b05efbc051880fa7ef88affe89bd4f2c8df5963348a65a75e9d676"};},"all four W6 official inputs explicitly pending"],
 ["missing official role",h=>{delete h.window_input.complete_official_pins.log;},"all four W6 official inputs explicitly pending"],
 ["populated pending prior index",h=>{h.window_input.prior_part_receipt_pins["882"]={blob_sha:"b26a6c5eb89a83caa4adc1fc58bd87941008ccbf",bytes:1933,sha256:"de238bbd89e6b400f73fc7511214ad3b3b85f36d941d4c4d4a8005e6fe10411a"};},"no previous part supplied"],
 ["actual START injected",h=>{h.window_input.execution_start={blob_sha:"f11c7b9a2011253a848ad86d36e7d4193d5cb2d8",bytes:2943,sha256:"a8d7c85798e7632b43799adb28ca18117c624090ca30942e085d8cc442e54d70"};},"window6 and no actual execution START"],
 ["previous window selected",h=>{h.window_input.window=5;},"window6 and no actual execution START"]
];
for(const [label,change,expected]of tests){
 const input=JSON.parse(JSON.stringify(seed)),host=JSON.parse(input.complete_host_input_raw);change(host);
 input.complete_host_input_raw=JSON.stringify(host,null,2)+"\n";input.complete_host_input={blob_sha:gitBlobSha(input.complete_host_input_raw),...U.identity(input.complete_host_input_raw)};
 let reads=0,error=null;try{await fn(input,async()=>{reads++;throw Error("forbidden source read reached");},U,gitBlobSha);}catch(e){error={name:e.name,message:e.message};}
 need(error!==null&&error.name==="Error"&&error.message.includes(expected),"specific early refusal "+label);
 need(reads===0,"zero immutable reads before refusal "+label);
 cases.push({label,complete_test_host_raw:input.complete_host_input_raw,complete_test_host_identity:input.complete_host_input,error,expected_error_substring:expected,source_reads:reads,original_log_or_payload_reads:0,actual_START_created:false});
}
return{schema:"heptatorch.main3908.fixed1071.window6-pending-source-refusal-controls.v1",status:"PASS_FIVE_SOURCE_ONLY_EARLY_REFUSALS",checks:checks.length,complete_checks:checks,complete_cases:cases,actual_originals_or_decoder_executed:false,actual_state_callbacks_available:false,refs_written:false};
}
