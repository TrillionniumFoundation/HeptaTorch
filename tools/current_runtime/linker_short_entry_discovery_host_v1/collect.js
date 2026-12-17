function createShortEntryDiscoveryCollector(host,identity,utf8) {
  "use strict";
  const need=(ok,label)=>{if(!ok)throw Error(label);};
  need(host&&typeof host.receive==="function"&&typeof host.decode==="function"
    &&typeof host.metadata==="function"&&host.config?.schema==="heptatorch.linker-short-entry.discovery-host.contract.v1",
    "whole reviewed dedicated host instance");
  const c=host.config,r=c.receiving;
  return async function collect(io) {
    need(io&&typeof io.getAPI==="function"&&typeof io.getJobLog==="function"
      &&typeof io.saveBytes==="function"&&typeof io.readSavedBytes==="function",
      "whole fixed API/log reads and immutable binary save/readback callbacks");
    const evidence=[],state={schema:"heptatorch.linker-short-entry.discovery-host.collection.v1",
      status:"FAIL_COMPLETE_ORIGINAL_DISCOVERY_COLLECTION",receiving:r,
      actual_job_log_requested:false,actual_job_log_received:false,complete_decoded_stream_count:0,
      actual_candidate_identity:null,actual_native_lock_created:false,native_or_Torch_executed_by_host:false,
      source_or_native_failures_reclassified:false,whole_archive_bytes_received:false,
      application_qualified:false,full_PyTorch_rewrite_complete:false,public_qualification:"HOLD"};
    async function save(name,bytes) {
      need(typeof name==="string"&&name.length>0&&bytes instanceof Uint8Array,"one complete named raw byte input");
      need(!evidence.some(row=>row.path===name),"one immutable save per original path");
      const fact=identity(bytes),token=await io.saveBytes(name,bytes),back=await io.readSavedBytes(token);
      need(back instanceof Uint8Array&&back.length===bytes.length&&back.every((b,i)=>b===bytes[i])
        &&JSON.stringify(identity(back))===JSON.stringify(fact),"every saved byte independently read back "+name);
      const record={path:name,identity:fact,token,whole_readback_equal:true};evidence.push(record);return record;
    }
    async function api(url,label) {
      const raw=await io.getAPI(url);need(typeof raw==="string","whole original API text");
      await save(label,utf8.encode(raw));return raw;
    }
    const prefix="https://api.github.com/repos/"+c.repository+"/actions/runs/"+r.run;
    try {
      const runBeforeRaw=await api(prefix+"/attempts/"+r.attempt,"official/run.before.json");
      const jobsBeforeRaw=await api(prefix+"/attempts/"+r.attempt+"/jobs?per_page=100","official/jobs.before.json");
      const before=host.metadata(runBeforeRaw,jobsBeforeRaw);
      state.actual_original_run_status=before.run.status;state.actual_original_run_conclusion=before.run.conclusion;
      state.actual_original_job_status=before.job.status;state.actual_original_job_conclusion=before.job.conclusion;
      if(before.run.status!=="completed"||before.job.status!=="completed") {
        state.status="HOLD_FIXED_DISCOVERY_JOB_NOT_COMPLETED";
      } else {
        state.actual_job_log_requested=true;
        const logRaw=await io.getJobLog(c.repository,r.job);
        need(typeof logRaw==="string","whole original job log text");
        await save("official/complete-job.log",utf8.encode(logRaw));
        state.actual_job_log_received=true;
        const decoded=host.decode(logRaw);
        for(const name of c.members)
          if(Object.hasOwn(decoded.members,name)) {
            await save("original-streams/"+name,decoded.members[name].bytes);
            state.complete_decoded_stream_count++;
          }
        state.complete_decoded_stream_receipt=decoded.proof;
        // Every full original stream is durable before later metadata or qualification checks.
        const runAfterRaw=await api(prefix+"/attempts/"+r.attempt,"official/run.after.json");
        const jobsAfterRaw=await api(prefix+"/attempts/"+r.attempt+"/jobs?per_page=100","official/jobs.after.json");
        const artifactsRaw=await api(prefix+"/artifacts?per_page=100","official/artifacts.json");
        const received=host.receive({logRaw,runBeforeRaw,jobsBeforeRaw,runAfterRaw,jobsAfterRaw,artifactsRaw});
        state.status="PASS_COMPLETE_ORIGINAL_DISCOVERY_BYTES_AND_TWO_COLD_CANDIDATES";
        state.actual_candidate_identity=received.proof.complete_native_candidate;
        state.complete_receiving_proof=received.proof;
      }
    } catch(error) {
      state.error={name:error.name||"Error",message:String(error.message||error),stack:String(error.stack||error)};
      state.status="FAIL_COMPLETE_ORIGINAL_DISCOVERY_COLLECTION";
    }
    state.complete_saved_evidence=evidence.slice();
    const proof=JSON.stringify(state,null,2)+"\n";
    const report=await save("collection.json",utf8.encode(proof));
    return {report:state,report_receipt:report,evidence:evidence.slice()};
  };
}
