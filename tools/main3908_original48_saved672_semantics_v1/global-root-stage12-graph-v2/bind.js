function bindMain3908GlobalStage12GraphInput(template,parameters){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Global12 explicit new scope: "+m);};
need(template&&template.schema==="heptatorch.main3908.global1071.stage12-graph-input.v1"&&template.execute_actual_saved_original_bytes===false&&template.permit_new_scope_read_of_old_timeout819===false&&template.caller_source_publication===null,"complete SOURCE-only pending template");
need(template.original_source_publication==="8d9486cfb21edd6d8b4e7666db134d591ce4ebac"&&template.previous_terminal?.blob_sha==="9d5394efa0d25ce11f9e9fb08245d4058aed88ce"&&template.previous_terminal.bytes===5297&&template.previous_terminal.sha256==="4bff3379c640706cc54c4219a56c8e1265a16d16fc512a9676cc75b42fe7d46f","fixed actual complete stage11");
need(parameters&&parameters.authorization==="ROOT_REVIEWED_GLOBAL_STAGE12_BOUNDED_GRAPH_V2"&&parameters.explicit_new_scope_819_authorized===true,"separate explicit Root decision for new819 scope");
need(typeof parameters.execution_id==="string"&&/^global12-graph-[a-z0-9][a-z0-9._-]{0,47}$/.test(parameters.execution_id)&&parameters.execution_id!==template.execution_id,"distinct bounded stage12 execution identity");
need(typeof parameters.caller_source_publication==="string"&&/^[0-9a-f]{40}$/.test(parameters.caller_source_publication),"actual newly published caller source commit");
return{schema:template.schema,execution_id:parameters.execution_id,caller_source_publication:parameters.caller_source_publication,original_source_publication:template.original_source_publication,previous_terminal:{blob_sha:template.previous_terminal.blob_sha,bytes:template.previous_terminal.bytes,sha256:template.previous_terminal.sha256},execute_actual_saved_original_bytes:true,permit_new_scope_read_of_old_timeout819:true};
}
