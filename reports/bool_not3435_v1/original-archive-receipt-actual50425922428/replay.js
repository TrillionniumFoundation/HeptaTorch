function replayActualBoolOriginalReceipt(input,U){
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const m=input.manifest;
 for(const k of["run","jobs","artifacts","job_log"])if(!same(U.identity(input.actual[k+"_raw"]),m.complete_official_input_blobs[k]))throw Error("full raw "+k);
 if(!same(U.identity(input.host),m.host)||!same(U.identity(input.host_source_input),m.host_source_input))throw Error("fixed host inputs");
 const factory=new Function(input.host+"\nreturn createBool25OriginalReceiptStdoutHost;")();
 const result=factory(JSON.parse(input.host_source_input),U).receive(input.actual);
 const raw=JSON.stringify(result,null,2)+"\n";
 if(!same(U.identity(raw),m.expected_complete_result)||!same(U.identity(result.diagnostic_raw),m.complete_original_diagnostic))throw Error("complete actual output");
 return result;
}