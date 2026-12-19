async function replayAdam16ActualFailureFieldDiagnostics(ready,U,readBlobRaw){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Adam16 original failure-field replay: "+m);};
async function read(p){const raw=await readBlobRaw(p.blob_sha),got=U.identity(raw);need(typeof raw==="string"&&got.bytes===p.bytes&&got.sha256===p.sha256,"whole original source/input "+p.blob_sha);return raw;}
const UTF8=new Function("return ("+await read(ready.bootstrap.utf8)+");")()(),codec=new Function("return ("+await read(ready.bootstrap.zip_codec)+");")()(),parseJSON=new Function(await read(ready.bootstrap.json))();
const R=new Function("return ("+await read(ready.stored_reader)+");")()(U,UTF8,codec,parseJSON),diagnose=new Function("return ("+await read(ready.failure_field_reader)+");")();
const all=await R.complete(ready,readBlobRaw),summary=parseJSON(await read(ready.complete_twelve_class_diagnostics)).value;
need(summary.complete_received_original_cases===32&&summary.complete24_original_failure_diagnostics.length===24&&summary.complete_twelve_case_classes.length===12,"entire original population and twelve concrete failure profiles");
const matched=[];
for(const row of summary.complete24_original_failure_diagnostics){
 const one=await R.oneCase(all.result,row.side,row.ordinal,readBlobRaw),actual=diagnose(one.interpretation),wanted=await read(row.diagnostic),raw=JSON.stringify(actual,null,2)+"\n";
 need(raw===wanted,"entire independently replayed actual case field diagnostic "+row.side+"/"+row.ordinal);
 const first=actual.first_actual_predicate_mismatch;
 need(actual.original_case_status==="FAIL"&&actual.all_native_responses_error0&&actual.complete_original_predicate_mismatches.length===1&&first.actual_complete_public_snapshot.dtype===0&&first.original_observer_expected_dtype===4,"actual original failure and exact dtype pair");
 need(JSON.stringify(first.actual_complete_public_snapshot)===JSON.stringify(row.first_mismatch.actual_complete_public_snapshot)&&first.metadata_wire===row.first_mismatch.metadata_wire_ordinal&&first.parameter===row.first_mismatch.parameter,"all actual step fields and exact failing position");
 matched.push({side:row.side,ordinal:row.ordinal,case_name:actual.case_name,whole_diagnostic:U.identity(raw),metadata_wire_ordinal:first.metadata_wire,original_expected_dtype:4,actual_dtype:0,original_status:"FAIL",native_nonzero_responses:0});
}
const census={a:{PASS_PUBLIC_NATIVE_OBSERVATION:0,FAIL:0},b:{PASS_PUBLIC_NATIVE_OBSERVATION:0,FAIL:0}};
let requests=0,responses=0;
for(const c of all.result.complete_case_population){need(c.side in census&&c.original_case_status in census[c.side]&&c.first_native_nonzero_response===null,"all original statuses and response results");census[c.side][c.original_case_status]++;requests+=c.complete_request_frames;responses+=c.complete_response_frames;}
need(JSON.stringify(census)===JSON.stringify(summary.preserved_original_status_counts)&&requests===9988&&responses===9988,"actual complete original census, never planned counts");
return {schema:"heptatorch.adam16.actual50498695624.failure-field-replay-result.v1",status:"PASS_COMPLETE24_ORIGINAL_FAILURE_FIELDS_REPLAY_ONLY",complete_result:U.identity(all.resultRaw),complete24_diagnostics:matched,preserved_original_status_counts:census,actual_request_frames:requests,actual_response_frames:responses,original_application_qualification:"HOLD",compressed_log_or_ZIP_or_gzip_or_TAR_redecoded:false,original_native_or_Torch_or_CI_reexecuted:false};
}
