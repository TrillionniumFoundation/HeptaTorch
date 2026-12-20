async function replayTensor3908CompleteTerminalReceipt(input,io,U){
 const reads=[],cache=new Map();
 function need(ok,why){if(!ok)throw Error("Tensor3908 complete terminal replay: "+why);}
 async function read(pin){need(/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=8000000&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete fixed blob descriptor");let raw=cache.get(pin.blob_sha);if(raw===undefined){raw=await io.read(pin);need(typeof raw==="string","whole UTF8 source/receipt text");cache.set(pin.blob_sha,raw);}const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole byte identity "+pin.blob_sha);reads.push({blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;}
 need(input.schema==="heptatorch.public-tensor3908.terminal-replay-inputs.v1"&&input.run_id===50553892940&&input.job_id===155988895868,"one fixed original tuple");
 const raw={};for(const [role,pin]of Object.entries(input.inputs))raw[role]=await read(pin);
 for(const pin of input.complete_read_source_roster)await read(pin);
 const derive=new Function(raw.derive+";return deriveTensor3908ActualTerminalReviewer;")();
 const constructed=derive({parent:raw.parent_review},U);
 need(JSON.stringify(constructed)+"\n"===raw.expected_derivation,"whole17-edit source derivation reproduced");
 need(constructed.complete_current===raw.review,"whole current reviewer reproduced");
 const parse=new Function(raw.strict_JSON)();
 const profile=JSON.parse(raw.catalog).profiles.main3908,contract=JSON.parse(raw.native_contract);
 const result=new Function(raw.review+";return reviewTensor3908OriginalTerminal;")()(
   {run:raw.run,jobs:raw.jobs,artifacts:raw.artifacts,log:raw.log},profile,contract,parse,U);
 const actual=JSON.stringify(result)+"\n";
 need(actual===raw.expected_result,"entire complete actual result reproduced byte for byte");
 need(result.launcherRaw===raw.original_launcher&&result.invocationRaw===raw.inline_invocation,"both complete original inline records reproduced exactly");
 need(result.review.check_count===20147&&constructed.check_count===36,"complete fixed finite check populations");
 need(result.review.complete_Tensor_application_reports_received_here===false&&result.review.independent_Tensor_numerical_qualification===false&&result.review.complete_original_artifact_payload_received_here===false,"no unretrieved artifact or numerical scope transfer");
 return {schema:"heptatorch.public-tensor3908.complete-terminal-replay.v1",status:"PASS_ALL_ORIGINAL_TERMINAL_BYTES_AND_FULL_FINITE_REVIEW_REPRODUCED",run_id:input.run_id,job_id:input.job_id,complete_reads:reads,unique_whole_blobs:cache.size,derivation_checks:36,actual_terminal_checks:20147,complete_result:U.identity(actual),complete_original_launcher:U.identity(result.launcherRaw),complete_inline_invocation:U.identity(result.invocationRaw),complete_result_byte_equal:true,all_original_unsafe_integer_lexemes_preserved:result.review.original_physical_numeric_parse.all_unsafe_numeric_lexemes_preserved,archived_code_executed:false,native_reexecuted:false,Tensor_application_reports_received:false,Tensor_numerical_qualification:false};
}
