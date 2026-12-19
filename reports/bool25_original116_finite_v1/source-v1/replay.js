async function replayBool25Original116Source(inputs,io) {
 "use strict";
 const need=(ok,label)=>{if(!ok)throw Error("Bool116 source replay: "+label);};
 need(inputs.schema==="heptatorch.bool25-original116.source-replay-inputs.v1"&&inputs.execute_actual_member_decoding===false&&io&&typeof io.fetchBlob==="function","fixed source-only replay interface");
 need(inputs.identity.blob_sha==="b941e0e007540b1c2e7e4badf2867f0d30449de3","fixed original identity helper");
 const identityRaw=await io.fetchBlob(inputs.identity.blob_sha),U=new Function(identityRaw)(),reads=[];
 async function read(row,label,already){
  const raw=already===undefined?await io.fetchBlob(row.blob_sha):already;
  const got=U.identity(raw);need(typeof raw==="string"&&got.bytes===row.bytes&&got.sha256===row.sha256,"whole immutable replay source "+label);
  reads.push({role:label,blob_sha:row.blob_sha,identity:got});return raw;
 }
 await read(inputs.identity,"identity",identityRaw);
 const code=await read(inputs.program,"complete review program"),inputRaw=await read(inputs.input,"complete source review input"),expectedRaw=await read(inputs.expected,"complete expected source result");
 const subject=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw);
 need(subject.source_only===true&&subject.execute_actual_member_decoding===false,"source data only, no actual payload decoding");
 const reviewer=new Function(code+";return reviewBool25Original116;")();
 const actual={schema:"heptatorch.bool25-original116.source-review-execution.v1",status:"PASS_COMPLETE_SOURCE_REVIEW",program:inputs.program,input:inputs.input,complete_result:await reviewer(subject,U),actual_archive_decode:false};
 const raw=JSON.stringify(actual,null,2)+"\n";
 need(raw===expectedRaw,"complete entire execution result reproduced byte for byte");
 return{schema:"heptatorch.bool25-original116.source-replay.v1",status:"PASS_COMPLETE_FROZEN_SOURCE_REPLAY_ONLY",complete_readbacks:reads,complete_reproduced_result_identity:U.identity(raw),check_count:actual.complete_result.check_count,control_count:actual.complete_result.complete_control_results.length,actual_original_ZIP_reads:0,actual_member_decoding:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,qualification:"HOLD_PENDING_COORDINATED_ACTUAL_RECEIPT"};
}
