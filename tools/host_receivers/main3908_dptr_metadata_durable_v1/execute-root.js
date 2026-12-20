function createDptrMetadataRootRunner(S,U,git,Capture,Adapter,Base,hostLoaderRaw,manifest,manifestPin,configuration,tools,state,bootstrapAudit) {
 "use strict";
 const need=(value,message)=>{if(!value)throw Error("dptr durable Root runner: "+message);};
 const clone=value=>Capture.unpack(Capture.pack(value));
 const clean=p=>({...(p.path?{path:p.path}:{}),blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 let invocationSpent=false;
 need(manifest.schema==="heptatorch.main3908.dptr-inline.durable-runner-source-manifest.v1","exact source manifest");
 need(configuration.host_source_publication==="4a909ad458cfe429b901421fb3334befc47bc3d9"
      &&configuration.source_read_roster.length===35&&configuration.publication_plan.length===48,
      "one published unchanged host and complete original IO population");
 need(U.identity(hostLoaderRaw).bytes===manifest.programs.host_loader.bytes
      &&U.identity(hostLoaderRaw).sha256===manifest.programs.host_loader.sha256
      &&git(hostLoaderRaw)===manifest.programs.host_loader.blob_sha,"complete unchanged host loader");
 function expectedControls(bindings) {
  bindings=bindings||{};
  const c=configuration,whole={bytes:c.frozen_log.bytes,sha256:c.frozen_log.sha256};
  const host_start={schema:"heptatorch.main3908.dptr-inline.metadata-host-start.v1",status:"STARTED",
   profile:clone(c.profile),fixed_inputs:clone(c.fixed_inputs),bare_input_identity:clone(c.bare_input_identity),
   metadata_run:clone(c.metadata_run),whole_log:whole,execute_actual_metadata_bytes:true,
   archive_download_or_decode:false,native_or_Torch_execution:false,previous_actual_attempt_reused:false};
  const durable_io_binding={schema:"heptatorch.main3908.dptr-inline.durable-source-binding.v1",
   source_manifest:clone(manifestPin),configuration:clone(manifest.configuration),
   complete_source_read_roster:clone(manifest.source_read_roster),
   complete_programs:clone(manifest.programs),namespace:c.namespace,metadata_workflow_id:c.metadata_workflow_id,
   host_source_publication:c.host_source_publication,frozen_log:clone(c.frozen_log),
   single_actual_receiver_invocation:true,unknown_create_one_readonly_probe_then_stop:true,
   original_log_read_once_only_after_all_START_GO_readbacks:true,cross_runtime_resume_permitted:false};
  const root_authorization={schema:"heptatorch.main3908.dptr-inline.metadata-host-root-authorization.v1",
   status:"GO_EXACTLY_ONCE_COMPLETE_METADATA",actual_executor:"root",profile:clone(c.profile),
   fixed_inputs:clone(c.fixed_inputs),bare_input_identity:clone(c.bare_input_identity),whole_log:whole,
   metadata_run:clone(c.metadata_run),prior_actual_attempt:null,no_original_ZIP_or_TAR_decode:true,
   no_native_or_Torch_execution:true,durable_io_binding};
  const runner_start=bindings.host_start&&bindings.root_authorization?{
   schema:"heptatorch.main3908.dptr-inline.durable-runner-start.v1",status:"STARTED",
   namespace:c.namespace,source_manifest:clone(manifestPin),complete_source_read_roster:clone(manifest.source_read_roster),
   complete_host_START:clean(bindings.host_start),complete_Root_authorization:clean(bindings.root_authorization),
   complete_original_frozen_log:clone(c.frozen_log),metadata_run:clone(c.metadata_run),
   original_host_loader:clone(manifest.programs.host_loader),prior_actual_attempt:null,
   complete_return_capture_precedes_storage:true,unknown_create_stops_after_one_readonly_probe:true,
   cross_runtime_resume_permitted:false,archive_download_or_decode:false,native_or_Torch_execution:false
  }:null;
  return {host_start,root_authorization,runner_start,
   templates_only_not_published:true,actual_START_pins_supplied:!!(bindings.host_start&&bindings.root_authorization)};
 }
 function boundedTools() {
  async function invoke(fn,args){
   let timer;
   try{return await Promise.race([fn(args),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45 second immutable Git IO outcome unknown; no automatic retry")),45000);})]);}
   finally{clearTimeout(timer);}
  }
  return {
   mcp__codex_apps__github_fetch_blob:args=>invoke(tools.mcp__codex_apps__github_fetch_blob,args),
   mcp__codex_apps__github_create_blob:args=>invoke(tools.mcp__codex_apps__github_create_blob,args)
  };
 }
 function makeIO(bindings) {
  const c=clone(configuration);
  c.source_manifest=clone(manifestPin);
  c.control_pins=bindings?{host_start:clean(bindings.host_start),root_authorization:clean(bindings.root_authorization),runner_start:clean(bindings.runner_start)}:null;
  c.expected_controls=bindings?expectedControls(bindings):null;
  return Adapter(S,U,git,Capture,Base,boundedTools(),state,c);
 }
 async function sourceOnly() {
  need(!invocationSpent,"source preparation cannot follow an actual invocation");
  const io=makeIO(null);
  for(const pin of configuration.source_read_roster)await io.readBlobRaw(pin);
  const result={schema:"heptatorch.main3908.dptr-inline.durable-runner-source-preparation.v1",
   status:"HOLD_ACTUAL_ROOT_GO_AND_THREE_DURABLE_CONTROL_READBACKS_REQUIRED",
   source_manifest:clone(manifestPin),complete_source_read_roster:clone(configuration.source_read_roster),
   complete_source_count:35,complete_source_bytes:configuration.source_read_roster.reduce((n,p)=>n+p.bytes,0),
   complete_IO:io.snapshot(),complete_bootstrap_IO:clone(bootstrapAudit),
   actual_receiver_invocations:0,actual_host_instantiations:0,original_log_reads:0,
   START_published:false,metadata_payloads_decoded:false,native_executed:false,Torch_executed:false,refs_changed:false};
  io.capture({kind:"complete-durable-source-preparation",complete_result:result});
  return result;
 }
 async function execute(bindings) {
  need(!invocationSpent,"one Root actual invocation; never repeat after failure");invocationSpent=true;
  need(bindings&&bindings.mode==="decode-and-persist"&&bindings.actual_executor==="root",
       "explicit actual Root-only mode");
  for(const role of ["host_start","root_authorization","runner_start"])
   need(bindings[role]&&/^[0-9a-f]{40}$/.test(bindings[role].blob_sha)
        &&Number.isSafeInteger(bindings[role].bytes)&&bindings[role].bytes>0&&bindings[role].bytes<=1048576
        &&/^[0-9a-f]{64}$/.test(bindings[role].sha256),"complete independent durable control pin: "+role);
  const io=makeIO(bindings);let stage="complete-source-inputs",hostCalls=0,hostInstances=0,hostResult=null;
  try{
   for(const pin of configuration.source_read_roster)await io.readBlobRaw(pin);
   stage="complete-three-control-readbacks";
   const admission=await io.admit();
   io.capture({kind:"complete-root-durable-admission",complete_admission:admission,source_manifest:manifestPin});
   stage="single-original-host-invocation";
   const loadHost=new Function(hostLoaderRaw+"\nreturn loadDptrMetadataHost;")();hostInstances++;
   const actualInput={schema:configuration.host_input_schema,profile:clone(configuration.profile),
    execution_start:clean(bindings.host_start),root_authorization:clean(bindings.root_authorization)};
   io.capture({kind:"complete-exact-host-input-before-call",complete_input_raw:S.canonical(actualInput)+"\n",
    original_host_loader:manifest.programs.host_loader});
   hostCalls++;
   hostResult=await loadHost(S.canonical(actualInput)+"\n",io,{execute_actual_metadata_bytes:true});
   io.capture({kind:"complete-root-host-return-before-terminal-storage",complete_result:hostResult});
   stage="persist-complete-captures-only";
   const captureStorage=await io.persistCaptured();
   const releasedCaptures=io.releaseCapturedCopies(captureStorage);
   const result={schema:"heptatorch.main3908.dptr-inline.durable-root-attempt.v1",
    status:hostResult.status==="PASS_COMPLETE22_ORIGINAL_METADATA_ONLY"?"PASS_COMPLETE_DURABLE_ORIGINAL_METADATA_ONLY":"FAIL_ORIGINAL_HOST_RESULT_PRESERVED",
    source_manifest:clone(manifestPin),complete_control_pins:{host_start:clean(bindings.host_start),root_authorization:clean(bindings.root_authorization),runner_start:clean(bindings.runner_start)},
    complete_original_host_result:hostResult,complete_capture_storage:captureStorage,
    complete_verified_capture_release:releasedCaptures,
    complete_final_IO:io.snapshot(),complete_bootstrap_IO:clone(bootstrapAudit),
    actual_receiver_invocations:hostCalls,actual_host_instantiations:hostInstances,
    automatic_retry:false,original_ZIP_or_TAR_reopened:false,original_native_or_Torch_reexecuted:false,
    native_qualified:false,source_image_qualified:false,full_original_qualification:false,refs_changed:false};
   io.capture({kind:"complete-root-return-before-caller-freeze",complete_result:result});
   return result;
  }catch(e){
   const result={schema:"heptatorch.main3908.dptr-inline.durable-root-attempt.v1",
    status:"FAIL_COMPLETE_ROOT_ATTEMPT_CAPTURED_NO_AUTOMATIC_CONTINUATION",stage,
    complete_error:S.error(e),complete_original_host_result_if_returned:hostResult,
    source_manifest:clone(manifestPin),complete_control_pins:clone(bindings),
    complete_final_IO:io.snapshot(),complete_bootstrap_IO:clone(bootstrapAudit),
    complete_primary_IO_failure:io.snapshot().complete_primary_IO_failure,
    complete_secondary_capture_failures:io.snapshot().complete_state_write_failures,
    original_IO_failure_not_replaced_by_capture_failure:true,
    actual_receiver_invocations:hostCalls,actual_host_instantiations:hostInstances,
    automatic_retry:false,original_ZIP_or_TAR_reopened:false,original_native_or_Torch_reexecuted:false,
    native_qualified:false,source_image_qualified:false,full_original_qualification:false,refs_changed:false};
   try{io.capture({kind:"complete-root-failure-before-caller-freeze",complete_result:result});}
   catch(secondary){result.complete_outer_capture_failure=S.error(secondary);}
   result.complete_local_state_fallback=io.stateRows();
   result.complete_host_capture_values=io.snapshot().complete_capture_roster.map(row=>({row,...io.captureValue(row.key)}));
   return result;
  }
 }
 return Object.freeze({sourceOnly,expectedControls,execute});
}