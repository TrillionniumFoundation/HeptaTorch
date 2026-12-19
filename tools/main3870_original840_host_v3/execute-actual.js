async function executeMain3870Original840Reviewed(packet,readSourceBlobRaw,io,session,mode,authorization,U){
 "use strict";
 if(packet.schema!=="heptatorch.main3870.original840.host-source-ready.v1")throw Error("one exact fixed840 ready");
 const tools=packet.source_namespace;
 const names=[tools+"/execute.js",tools+"/execution-inputs.json"],raws=[];
 for(const path of names){
  const row=packet.complete_source_roster.find(x=>x.path===path);if(!row)throw Error("missing exact execution source "+path);
  const raw=await readSourceBlobRaw(row.blob_sha),got=U.identity(raw);
  if(got.bytes!==row.bytes||got.sha256!==row.sha256)throw Error("complete frozen executor source mismatch "+path);
  raws.push(raw);
 }
 const input=JSON.parse(raws[1]);
 if(input.output_namespace!==packet.actual_output_namespace)throw Error("exact independent actual output namespace");
 const factory=new Function(raws[0]+"\nreturn createMain3870Original840DurableExecutor;")(),executor=factory(input,U);
 return await executor.execute(mode,io,session,authorization);
}