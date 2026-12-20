async function replayGenerator64ActualSourceSemantics(input, io, U, G) {
  "use strict";
  const reads=[],seen=new Map();
  function need(value,label){if(!value)throw new Error("Generator64 complete semantic replay: "+label);}
  function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
  async function bound(role,pin){
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=8388608&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete bounded pin "+role);
    let response;
    try{response=await io.fetch_blob(pin.blob_sha);}catch(error){
      const failure={stage:"whole-read-threw",role,pin,error:String(error),complete_stack:error.stack||null,complete_prior_reads:reads.slice()};
      if(io.capture_failure)await io.capture_failure(failure);throw error;
    }
    const raw=response?.structuredContent?.content;
    if(response?.isError||typeof raw!=="string"){
      const failure={stage:"whole-read-missing-content",role,pin,complete_tool_response:response,complete_prior_reads:reads.slice()};
      if(io.capture_failure)await io.capture_failure(failure);throw new Error("Generator64 replay complete body missing: "+role);
    }
    const actual=U.identity(raw),git=G(raw,U);
    if(!same(actual,pin)||git!==pin.blob_sha){
      const failure={stage:"whole-read-identity-mismatch",role,pin,actual,git,complete_tool_response:response,complete_prior_reads:reads.slice()};
      if(io.capture_failure)await io.capture_failure(failure);throw new Error("Generator64 replay identity mismatch: "+role);
    }
    reads.push({role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
  }
  need(input.schema==="heptatorch.generator64.actual-independent-source-semantics-replay.v1","exact replay schema");
  need(input.original_log_reads===0&&input.original_stream_decodes===0&&input.archive_reads===0&&input.repository_ref_writes===0,"strict immutable-report replay scope");
  const identityRaw=await bound("identity-source",input.identity_source),gitRaw=await bound("git-source",input.git_source);
  const loadedU=new Function(identityRaw)(),loadedG=new Function("return ("+gitRaw+");")();
  need(same(loadedU.identity(identityRaw),U.identity(identityRaw))&&loadedG(gitRaw,loadedU)===G(gitRaw,U),"same original source identity helpers");
  const parserRaw=await bound("lossless-JSON-source",input.lossless_JSON_source),parseJSON=new Function(parserRaw)();
  const fixedRaw=await bound("complete-semantic-input",input.semantic_input),fixed=parseJSON(fixedRaw).value;
  need(fixed.complete_input_order.length===31&&Object.values(fixed.complete_inputs).reduce((n,p)=>n+p.bytes,0)===17167708,"complete original31-input byte population");
  const programs=Object.create(null);
  for(const name of ["support.js","small-reports.js","composition.js","review-v2.js"]){
    const raw=await bound("semantic-program:"+name,input.programs[name]);programs[name]={raw,fn:new Function("return ("+raw+");")()};
  }
  const proofRaw=await bound("complete-reader-lifetime-derivation",input.reader_lifetime_derivation),proof=parseJSON(proofRaw).value;
  need(proof.complete_edits.length===4&&proof.entire_inverse_equal===true&&proof.executed_before_candidate===false,"four source-lifetime edits with original candidate retained");
  need(proof.complete_after===programs["review-v2.js"].raw&&same(U.identity(proof.complete_before),proof.before)&&G(proof.complete_before,U)===proof.before.blob_sha&&same(U.identity(proof.complete_after),proof.after)&&G(proof.complete_after,U)===proof.after.blob_sha,"entire before/after reader source bindings");
  let derived=proof.complete_before;
  for(const edit of proof.complete_edits){need(derived.slice(edit.start,edit.start+edit.before.length)===edit.before,"whole forward source edit");derived=derived.slice(0,edit.start)+edit.after+derived.slice(edit.start+edit.before.length);}
  need(derived===proof.complete_after,"whole reader forward equality");
  for(const edit of proof.complete_edits.slice().reverse()){need(derived.slice(edit.start,edit.start+edit.after.length)===edit.after,"whole reverse source edit");derived=derived.slice(0,edit.start)+edit.before+derived.slice(edit.start+edit.after.length);}
  need(derived===proof.complete_before,"whole reader inverse equality");
  const result=await programs["review-v2.js"].fn(fixed,{read_complete:async(name,pin)=>{
    need(Object.prototype.hasOwnProperty.call(fixed.complete_inputs,name)&&!seen.has(name),"one declared immutable input per semantic stage");
    seen.set(name,true);
    if(name==="lossless-json.js"){need(same(pin,input.lossless_JSON_source)&&pin.blob_sha===input.lossless_JSON_source.blob_sha,"same complete strict JSON dependency");return parserRaw;}
    return await bound("actual-input:"+name,pin);
  }},loadedU,loadedG,parseJSON,programs["support.js"].fn,programs["small-reports.js"].fn,programs["composition.js"].fn);
  const raw=JSON.stringify(result,null,2)+"\n";
  const expected=await bound("complete-expected-semantic-result",input.expected_complete_result);
  need(raw===expected,"entire independent semantic result byte-for-byte");
  return {schema:"heptatorch.generator64.actual-independent-source-semantics-replay-result.v1",status:"PASS_ENTIRE_ACTUAL_SOURCE_SEMANTICS_RESULT_REPRODUCED",semantic_input:input.semantic_input,complete_result_identity:U.identity(raw),complete_result:result,complete_whole_read_roster:reads,original_job_log_reads:0,original_stream_decodes:0,original_archive_reads:0,original_Python_or_native_or_Torch_executions:0,repository_ref_writes:0};
}
