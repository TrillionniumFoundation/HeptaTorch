async function executeAndFreezeSingleOwner3424ExplicitRetain(input){
 const U=new Function(input.identityCode)(),id=U.identity,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 if(!eq(id(input.complete_packet_raw),{bytes:2426731,sha256:"2073cd17666aded5ab9a981db0c2b46a5004d7734a07868bd455338d174a3b67"})||JSON.stringify(JSON.parse(input.complete_packet_raw))!==JSON.stringify(input.packet))throw Error("complete fixed single-Owner retained raw and parsed packet");
 if(input.fixture_index!==0)throw Error("only independently reviewed rank5 fixture0 runnable");
 const started=Date.now();let report;try{report=eval("("+input.packet.complete_executor+")")({packet:input.packet,complete_source:input.complete_source,fixture_index:input.fixture_index,onProgress:input.onProgress});}catch(error){report={status:"FAIL_BEFORE_OR_OUTSIDE_EXPLICIT_RETAIN_RUNNER_CATCH",error:String(error.stack||error)};}
 const elapsed_ms=Date.now()-started,raw=JSON.stringify(report);input.onCompletedReport?.({report,raw});
 const summary={status:report.status,case:report.case?.name,index:input.fixture_index,failed_stage:report.failed_stage,error:report.error,commands:report.public_source_histories?.length,attempts:report.complete_original_entry_attempts?.length,states:Object.keys(report.complete_states||{}).length,tensors:report.complete_tensor_observations?.length,elapsed_ms,identity:id(raw)};
 input.onStatus?.(summary);const receipt=await input.persist(raw);let partsIndex=null;
 if(raw.length>3000000){let parts;if(receipt.parts){parts=receipt.parts;}else{parts=[];for(let start=0;start<raw.length;start+=3000000){const end=Math.min(start+3000000,raw.length);parts.push({part:parts.length,start,end_exclusive:end,...await input.persist(raw.slice(start,end))});}}
 const complete_index={schema:"heptatorch.complete-ordered-UTF8-blob-parts.v1",whole:receipt,parts,concatenation:"All parts in declared order with no separators"};partsIndex={index:await input.persist(JSON.stringify(complete_index)),complete_index};
 }
 return{summary,report:receipt,ordered_parts:partsIndex,complete_execution_input:input.packet_receipt,complete_execution_manifest:input.manifest_receipt,original_returned_report_unmodified:true,semantic_reader_not_run_here:true};
}