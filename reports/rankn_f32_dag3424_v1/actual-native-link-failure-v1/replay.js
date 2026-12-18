async function replayA0ebActualLinkFailure(packet, readBlob){
 const identity=new Function(packet.complete_identity_utility)().identity,parse=new Function(packet.complete_lossless_json_parser)(),H=new Function("return ("+packet.complete_edit_helper+")")()(identity);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n",receipts=[];
 const check=(raw,pin,label)=>{if(typeof raw!=="string"||!same(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}))throw Error("whole actual link failure source "+label);};
 const fetch=async(pin,label)=>{const raw=await readBlob(pin.blob);check(raw,pin,label);receipts.push({label,...pin,complete_bytes_read:true});return parse(raw).value;};
 const oldNative=await fetch(packet.original_native_gate,"whole original cbf60 native gate");
 const oldSource=await fetch(packet.original_source_gate,"whole original c5bc source gate");
 for(const[path,row]of Object.entries(packet.complete_fixed_source_files))check(row.content,row,path);
 for(const[path,row]of Object.entries(packet.complete_actual_reports))check(row.content,row,path);
 const build=packet.complete_actual_reports["cold/a/native/build.json"].content,linker=packet.complete_actual_reports["linker16/build.json"].content;
 const compiled=new Function(packet.complete_compiler_reader+"\nreturn reviewA0ebActualCompilerMetadata;")()(build,oldNative,oldSource,identity,parse);
 check(pretty(compiled),packet.expected_compiler_review,"complete62 original compiler receipt proof");
 const originalLinker=new Function(packet.complete_linker_source_recovery+"\nreturn recoverPinnedImage16Linker;")()(packet.complete_fixed_source_files,linker,identity,parse,H);
 check(pretty(originalLinker),packet.expected_linker_source_review,"complete44 actual image16 linker source recovery");
 return{schema:"heptatorch.a0eb.actual-link-refusal.independent-replay.v1",status:"PASS_COMPLETE_ORIGINAL_FAILURE_SOURCE_REVIEW_ONLY",official_target:packet.official_target,complete_compiler_proof:identity(pretty(compiled)),complete_linker_source_proof:identity(pretty(originalLinker)),complete_read_inputs:receipts,
  actual_first_cold_compiler_successes:62,actual_first_cold_linker_exit_code:2,actual_first_cold_linker_stdout_bytes:0,actual_first_cold_linker_stderr_bytes:0,actual_link_request_bytes:16299836,complete_actual_link_request_or_object_payloads_received:false,
  concrete_linker_refusal_predicate_identified:false,original_relocation_cap:32768,actual_relocation_count_received:false,Python_executed_in_this_review:false,HIA_executed_in_this_review:false,native_reexecuted:false,second_cold_completed:false,qualification:"HOLD"};
}