async function replayMain3884CompleteNativeReportAdmission(ready, U, readBlobRawString) {
 "use strict";
 const need=(ok,label)=>{if(!ok)throw Error("main3884 complete native report admission replay: "+label);};
 const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const identities=new Map();let blobReadCalls=0;
 async function read(pin) {
  need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha),"exact immutable blob locator");
  const raw=await readBlobRawString(pin.blob_sha);blobReadCalls++;
  need(typeof raw==="string"&&same(U.identity(raw),pin),"complete blob bytes/SHA "+pin.blob_sha);
  const old=identities.get(pin.blob_sha);need(!old||same(old,pin),"consistent repeated blob identity");
  identities.set(pin.blob_sha,{bytes:pin.bytes,sha256:pin.sha256});return raw;
 }
 need(ready.schema==="heptatorch.main3884.actual-native-report-admission-ready.v1","fixed ready schema");
 const [code,inputRaw,expectedRaw,readerRaw,transportRaw,strictRaw,deltaRaw,failureRaw]=await Promise.all([
  read(ready.complete_program),read(ready.complete_input),read(ready.complete_result),
  read(ready.complete_original_report_reader),read(ready.complete_existing_transport_ready),
  read(ready.strict_json),read(ready.complete_reader_correction),read(ready.original_reader_failure)
 ]);
 const input=JSON.parse(inputRaw),transport=JSON.parse(transportRaw),delta=JSON.parse(deltaRaw),failure=JSON.parse(failureRaw);
 need(delta.complete_after_source===code&&same(U.identity(code),delta.complete_after_source_identity),"entire corrected program");
 need(same(U.identity(inputRaw),delta.input_after_identity)&&delta.complete_edits.length===3,"exact corrected input and three source edits");
 need(failure.status==="FAILED_READ_ONLY_REVIEW_NO_QUALIFICATION"&&failure.complete_reports_read.length===80,"preserve original actual reader failure");
 let forward=delta.complete_before_source;
 for(const edit of delta.complete_edits) {
  need(same(U.identity(forward),edit.before_complete_identity)&&forward.indexOf(edit.before)===edit.offset
    &&forward.lastIndexOf(edit.before)===edit.offset,"unique complete forward source edit");
  forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
  need(same(U.identity(forward),edit.after_complete_identity),"complete forward source identity");
 }
 need(forward===code,"all complete forward source edits");
 let inverse=code;
 for(const edit of [...delta.complete_edits].reverse()) {
  need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact inverse source span");
  inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
 }
 need(inverse===delta.complete_before_source&&same(U.identity(inverse),delta.complete_before_source_identity),"entire original source restored");
 const oldInput=JSON.parse(inputRaw);
 delete oldInput.complete_fixed_inputs.custody_producer;delete oldInput.complete_fixed_inputs.snapshot_helper;
 need(same(U.identity(JSON.stringify(oldInput,null,2)+"\n"),delta.input_before),"entire original input restored");
 const parseJSON=new Function(strictRaw)();
 const readOriginal=new Function(readerRaw+"\nreturn readMain3884ActualReport;")();
 const review=new Function(code+"\nreturn reviewMain3884CompleteNativeReportBindings;")();
 let completeReports=0,completeReportBytes=0,partReads=0;
 async function part(sha) {
  need(/^[a-f0-9]{40}$/.test(sha),"saved original report part locator");
  const raw=await readBlobRawString(sha);blobReadCalls++;partReads++;
  need(typeof raw==="string","complete saved original UTF-8 report part");return raw;
 }
 const result=await review(input,U,parseJSON,async path=>{
  const raw=await readOriginal(transport,path,U,part);completeReports++;completeReportBytes+=U.identity(raw).bytes;return raw;
 });
 const actualRaw=JSON.stringify(result,null,2)+"\n";
 need(actualRaw===expectedRaw&&same(U.identity(actualRaw),ready.complete_result),"complete actual result byte equality");
 need(result.status==="PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_BINDINGS_AND_APPLICATION_STDOUT_ONLY"
  &&result.check_count===1318&&completeReports===80&&completeReportBytes===13264051,
  "exact finite original-report admission scope");
 need(result.full_archive_received===false&&result.complete_application_reports_received===false
  &&result.complete_case_wire_received===false&&result.custody_copied_reports_independently_received===false,
  "unreceived bodies remain unreceived");
 return {schema:"heptatorch.main3884.actual-native-report-admission-root-replay.v1",
  status:"PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_ADMISSION_REPLAY_ONLY",
  complete_result:U.identity(actualRaw),complete_result_byte_equal:true,check_count:result.check_count,
  original_reports:completeReports,original_report_bytes:completeReportBytes,original_part_read_calls:partReads,
  direct_fixed_unique_blobs:identities.size,whole_blob_read_calls:blobReadCalls,
  complete_three_source_edits_forward_and_inverse:true,complete_input_inverse:true,
  original_compressed_log_decoder_executed:false,archive_decoder_executed:false,
  native_or_Torch_executed:false,full_case_or_numerical_qualification:false};
}
