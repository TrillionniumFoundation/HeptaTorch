async function replayDptrSavedOutputIndependent(configRaw,readBlobRaw,U,G,options){
"use strict";
const c=JSON.parse(configRaw),events=[];
function need(v,m){if(!v)throw Error("Dptr saved-result replay: "+m);}
async function read(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha),"complete pinned "+role);const raw=await readBlobRaw(p.blob_sha);need(typeof raw==="string","whole source/result text "+role);const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"complete pinned identity "+role);events.push({role,...p,whole_read_verified:true});return raw;}
need(c.schema==="heptatorch.main3908.dptr-saved-output-independent-replay-input.v1","exact replay input");
const code=await read(c.program,"independent-reviewer"),input=await read(c.input,"fixed-saved-input"),expectedRaw=await read(c.expected_result,"complete-saved-review"),jsonCode=await read(c.lossless_json,"original-lossless-parser");
const P=new Function(jsonCode)(),expected=P(expectedRaw).value,fixed=JSON.parse(input);
need(expected.status==="PASS_COMPLETE_SAVED_METADATA_OUTPUTS_AND_CUSTODY_ONLY"&&expected.complete_255_saved_path_roster.length===255,"complete recorded independent result");
need(expected.reviewer_execution.original_log_API_reads===0&&expected.reviewer_execution.original_zlib_or_archive_decodes===0&&expected.reviewer_execution.actual_STARTs===0,"original receiver not part of this replay");
const allowed=new Set(expected.complete_read_roster.map(p=>p.blob_sha));
need(!allowed.has(fixed.forbidden_original_log_blob),"original frozen log not allowed as a callback");
if(!options?.execute_saved_output_review)return{schema:"heptatorch.main3908.dptr-saved-output-independent-replay.v1",status:"SOURCE_READY_SAVED_OUTPUT_REPLAY_NOT_EXECUTED",complete_source_reads:events,expected_full_review:c.expected_result,expected_saved_path_count:255,expected_original_metadata_files:22,execute_saved_output_review:false,original_receiver_invoked:false,actual_START_created:false,original_log_read:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false};
let callbacks=0;
const reviewer=new Function(code+";return reviewDptrSavedOutputs;")();
const result=await reviewer(input,async sha=>{need(allowed.has(sha)&&sha!==fixed.forbidden_original_log_blob,"read restricted to complete saved outputs and fixed utilities");callbacks++;return await readBlobRaw(sha);},U,G);
const raw=JSON.stringify(result,null,2)+"\n";
need(raw===expectedRaw,"every independent result byte reproduced");
need(callbacks===267,"complete fixed saved read census");
return{schema:"heptatorch.main3908.dptr-saved-output-independent-replay.v1",status:"PASS_COMPLETE_SAVED_OUTPUT_REVIEW_EXACT_REPLAY_ONLY",complete_source_reads:events,complete_review:result,complete_review_identity:U.identity(raw),saved_output_callbacks:callbacks,original_receiver_invoked:false,actual_START_created:false,original_log_read:false,original_zlib_or_archive_decode:false,native_qualified:false,source_image_qualified:false,full_original_qualification:false};
}
