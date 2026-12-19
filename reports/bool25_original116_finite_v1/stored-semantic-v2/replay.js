async function replayBool116StoredSemanticPreparation(pins,io){
 "use strict";
 if(!pins||pins.schema!=="heptatorch.bool25-original116.stored-semantic-preparation-replay-inputs.v2"||!io||typeof io.fetchBlob!=="function")throw Error("exact stored-semantic preparation replay input");
 const first=await io.fetchBlob(pins.identity.blob_sha),U=new Function(first)(),bootstrap=[];
 async function read(pin,label,raw){if(raw===undefined)raw=await io.fetchBlob(pin.blob_sha);const got=U.identity(raw);if(typeof raw!=="string"||got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole preparation replay input "+label);bootstrap.push({label,blob_sha:pin.blob_sha,identity:got});return raw;}
 await read(pins.identity,"identity",first);
 const program=await read(pins.program,"program"),inputRaw=await read(pins.inputs,"inputs"),expectedRaw=await read(pins.expected,"expected");
 const inputs=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw),allowed=new Set(expected.complete_fresh_source_reads.map(x=>x.blob_sha)),reads=[];
 if(allowed.size!==16||allowed.has(inputs.original_failed_inner_result.blob_sha))throw Error("exact source-only population");
 let writes=0;
 const pending=await new Function(program+";return loadBool116StoredSemanticOnly;")()(inputs,{
  fetchBlob:async sha=>{if(!allowed.has(sha))throw Error("preparation attempted data or ZIP read");const raw=await io.fetchBlob(sha);reads.push({blob_sha:sha,identity:U.identity(raw)});return raw;},
  saveResult:async()=>{writes++;throw Error("preparation attempted terminal writer");}
 },{});
 if(pending.status!=="PENDING_NO_STORED_MEMBER_OR_SEMANTIC_READ"||reads.length!==16||new Set(reads.map(x=>x.blob_sha)).size!==16||writes!==0||pending.semantic_reader_calls!==0||pending.stored_member_blob_reads!==0||pending.original_ZIP_parts_fetched!==0)throw Error("entire original-data pending guard");
 const result={schema:"heptatorch.bool25-original116.stored-semantic-pending-control.v2",status:"PASS_COMPLETE_SOURCE_LOADING_ONLY_NO_ACTUAL_MEMBER_OR_SEMANTIC_READ",program:pins.program,inputs:pins.inputs,complete_fresh_source_reads:reads,complete_pending_result:pending,source_read_count:16,member_read_count:0,ZIP_read_count:0,semantic_reader_calls:0,writer_calls:writes,actual_semantic_authorization:false};
 const raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expectedRaw)throw Error("entire pending result byte inequality");
 return{schema:"heptatorch.bool25-original116.stored-semantic-preparation-replay.v2",status:"PASS_COMPLETE_SOURCE_ONLY_PREPARATION_REPLAY",complete_bootstrap_reads:bootstrap,complete_result_identity:U.identity(raw),entire_result_byte_equal:true,source_reads:16,stored_member_reads:0,ZIP_reads:0,semantic_reader_calls:0,writer_calls:0};
}
