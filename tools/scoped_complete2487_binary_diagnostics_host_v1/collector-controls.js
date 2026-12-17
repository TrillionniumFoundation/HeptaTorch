async function runGuardedBinaryDiagnosticCollectorControls(identity,collectorFactory,kit,fixture,sources) {
  "use strict";
  const c=JSON.parse(kit.contractRaw);
  const need=(ok,why)=>{if(!ok)throw Error(why);};
  async function one(kind) {
    let serial=1,apiCalls=0,logCalls=0,fileCalls=0;
    const blobs=new Map(),trace=[];
    const io={
      async mcp__codex_apps__github_create_blob(args){need(args.repository_full_name===c.repository
          &&args.encoding==="utf-8"&&typeof args.content==="string","mock exact original blob API");
        const key=(serial++).toString(16).padStart(40,"0");blobs.set(key,args.content);
        trace.push({kind:"create",bytes:args.content.length});return {structuredContent:{sha:key}};},
      async mcp__codex_apps__github_fetch_blob(args){need(blobs.has(args.blob_sha),"mock full existing immutable blob");
        return {structuredContent:{content:blobs.get(args.blob_sha)}};},
      async mcp__codex_apps__github_fetch(args){apiCalls++;trace.push({kind:"api",url:args.url});
        if(kind==="after_api_failure"&&apiCalls===3)throw Error("SOURCE_ONLY_CONTROL_AFTER_API_FAILURE");
        const isJobs=args.url.includes("/jobs?");
        let raw=isJobs?fixture.jobsRaw[0]:fixture.runRaw;
        if(kind==="pending") {
          const value=JSON.parse(raw);
          if(isJobs){value.jobs[0].status="queued";value.jobs[0].conclusion=null;value.jobs[0].steps=[];}
          else{value.status="queued";value.conclusion=null;}
          raw=JSON.stringify(value)+"\n";
        }
        return {structuredContent:{content:raw}};},
      async mcp__codex_apps__github_fetch_file(args){fileCalls++;need(args.ref===c.receiving_head
          &&args.repository_full_name===c.repository&&Object.hasOwn(sources,args.path),"mock immutable exact source API");
        return {structuredContent:{content:sources[args.path]}};},
      async mcp__codex_apps__github_fetch_workflow_job_logs(args){logCalls++;
        need(args.repo_full_name===c.repository&&args.job_id===c.receiving_job,"mock exact one original job log");
        trace.push({kind:"log"});return {structuredContent:{content:fixture.logRaw}};}
    };
    const collect=collectorFactory(identity,kit),out=await collect(io),r=out.report;
    need(blobs.get(out.receipt.blob)===JSON.stringify(r,null,2)+"\n",
      "final complete collection receipt is physically read back in the source model");
    if(kind==="pending") {
      need(r.status==="PENDING_FIXED_ORIGINAL_DIAGNOSTIC_JOB"&&logCalls===0&&fileCalls===0
        &&apiCalls===2&&r.original_job_log_requested===false,"pending cannot request or invent a log");
    } else {
      need(fileCalls===18&&logCalls===1,"one complete18-source collection and one whole log request");
      need(blobs.get(r.complete_original_job_log.blob)===fixture.logRaw
        &&blobs.get(r.complete_original_diagnostic.blob)===fixture.diagnosticRaw
        &&blobs.get(r.complete_original_census.blob)===fixture.censusRaw,
        "all original raw log/diagnostic/census bytes persist before any after-API failure");
      need(blobs.get(r.complete_original_diagnostic.blob).includes("9007199254740993"),
        "unsafe original integer bytes preserved without JSON reserialization");
      if(kind==="after_api_failure") {
        need(r.status==="FAIL_COMPLETE_FIXED_DIAGNOSTIC_COLLECTION"
          &&r.error.message==="SOURCE_ONLY_CONTROL_AFTER_API_FAILURE"
          &&r.complete_reception_proof===undefined&&apiCalls===3,
          "late metadata failure retains raw evidence but cannot claim completed reception");
      } else {
        need(r.status==="PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_BYTES_FROM_FAILED_PREPARATION"
          &&r.receiving_job_conclusion==="failure"&&r.original_job_conclusion==="failure"
          &&r.current_raw_equals_previous_actual_diagnostic===false&&apiCalls===4,
          "successful byte reception preserves both actual-style failures and identity difference");
      }
    }
    need(r.Git_refs_changed===false&&r.native_or_Torch_executed===false
      &&r.whole_selected_payload_bytes_received===false&&r.application_qualified===false,
      "all modeled cases retain the narrow transport scope");
    return {name:kind,passed:true,whole_source_api_calls:fileCalls,whole_job_log_requests:logCalls,
      complete_metadata_API_calls:apiCalls,complete_saved_model_files:blobs.size,
      after_failure_retains_log_diagnostic_census:kind==="after_api_failure",
      actual_API_or_Git_blobs_created:false,actual_native_or_Torch_executed:false};
  }
  const settled=await Promise.allSettled(["success","after_api_failure","pending"].map(one)),results=[];
  for(let index=0;index<settled.length;index++){
    const row=settled[index];if(row.status!=="fulfilled")throw Error("collector control "+index+": "+String(row.reason?.stack||row.reason));
    results.push(row.value);
  }
  return {schema:"heptatorch.guarded2487.binary-diagnostics-host.collector-source-controls.v1",
    status:"PASS_THREE_EXACT_COLLECTOR_SOURCE_CONTROLS",controls:results,
    mocked_IO_only:true,mock_identifiers_are_not_repository_evidence:true,
    real_Git_refs_changed:false,actual_original_diagnostic_received:false,Python_executed:false,
    native_or_Torch_executed:false,application_qualified:false,public_qualification:"HOLD"};
}
