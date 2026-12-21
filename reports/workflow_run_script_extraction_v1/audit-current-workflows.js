async function auditWorkflowDirectoryBatch(queue,start,count,fetchBlob,scanner,U,G) {
 const selected=queue.slice(start,start+count),records=[];
 const results=await Promise.allSettled(selected.map(async pin=>{
  let response;
  try {response=await fetchBlob(pin);}
  catch(e){return{pin,status:"SOURCE_TOOL_THROW",complete_error:{type:typeof e,name:e?.name,message:e?.message,stack:e?.stack}};}
  if(response.isError||typeof response.structuredContent?.content!=="string")return{pin,status:"SOURCE_READ_ERROR",complete_response:response};
  const raw=response.structuredContent.content,actual={blob_sha:G(raw,U),...U.identity(raw)};
  for(const k of ["blob_sha","bytes"])if(actual[k]!==pin[k])return{pin,status:"WHOLE_SOURCE_IDENTITY_FAILURE",actual,complete_response:response};
  try {
   const parsed=scanner.scan(raw),literals=parsed.runs.filter(r=>r.kind==="literal");
   const actualRunHeaders=[...raw.matchAll(/^[ ]+run:[ \t]*(\S[^\n]*)/gm)].length;
   const other=parsed.runs.filter(r=>r.kind!=="literal");
   return{pin:{...pin,...actual},status:"WHOLE_SOURCE_SCANNED",complete_source_identity_verified:true,read_scope:"SOURCE_ONLY_NO_EXECUTION",jobs:parsed.jobs.map(j=>j.name),steps:parsed.steps.length,run_scalars:parsed.runs.length,literal_runs:literals.length,inline_runs:other.filter(r=>r.kind==="inline").map(r=>({job:r.job,name:r.name,header:r.header,encoded_characters:r.encoded_characters})),unsupported_block_runs:other.filter(r=>r.kind!=="inline"),unscanned_nonempty_run_headers:actualRunHeaders-parsed.runs.length,maximum_literal_characters:Math.max(0,...literals.map(r=>r.characters)),oversized:literals.filter(r=>r.characters>21000).map(({value,...row})=>row),complete_scalar_source_identities:literals.map(r=>({job:r.job,name:r.name,id:r.id,line:r.line,header:r.header,characters:r.characters,identity:r.identity}))};
  }catch(e){return{pin:{...pin,...actual},status:"WHOLE_SOURCE_SCANNER_FAILURE",complete_error:{type:typeof e,name:e?.name,message:e?.message,stack:e?.stack}};}
 }));
 for(let i=0;i<results.length;i++){
  const result=results[i];
  if(result.status==="fulfilled")records.push(result.value);
  else{const e=result.reason;records.push({pin:selected[i],status:"AUDIT_INFRASTRUCTURE_THROW",complete_error:{type:typeof e,name:e?.name,message:e?.message,stack:e?.stack}});}
 }
 return{schema:"heptatorch.workflow-run-length.current-directory-source-batch.v1",start,end:start+selected.length,records,tools_are_read_only:true,actual_workflow_execution:false};
}