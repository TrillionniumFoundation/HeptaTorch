function createGuardedBinaryDiagnosticsCollector(identity,kit) {
  "use strict";
  const HOST_PINS = {
  "contractRaw": {
    "bytes": 20488,
    "sha256": "c27ffe54e5d2ffde937dd915e03dcd209039c0b05090b0a1e1c9f67cae7f5fbc"
  },
  "dependenciesRaw": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "receiverRaw": {
    "bytes": 21724,
    "sha256": "3cce3d3269a07bcd421fb6dfbaa9d2fe5880def1d407f3f463ffb676bc4b8f45"
  },
  "strictJsonRaw": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  }
};
  const need=(ok,why)=>{if(!ok)throw Error(why);};
  need(kit&&Object.keys(kit).sort().join(",")==="contractRaw,dependenciesRaw,receiverRaw,strictJsonRaw",
    "all four complete immutable host inputs");
  for(const [name,expected]of Object.entries(HOST_PINS)) {
    need(typeof kit[name]==="string","entire host input "+name);
    const actual=identity(kit[name]);
    need(actual.bytes===expected.bytes&&actual.sha256===expected.sha256,"exact whole reviewed host input "+name);
  }
  const deps=JSON.parse(kit.dependenciesRaw);
  for(const name of ["identity","codec","lossless_json"]) {
    const actual=identity(deps[name].source);
    need(actual.bytes===deps[name].identity.bytes&&actual.sha256===deps[name].identity.sha256,
      "whole original dependency factory "+name);
  }
  const originalIdentity=new Function(deps.identity.source)().identity;
  const codec=new Function(deps.codec.source)();
  const parseJSON=new Function(kit.strictJsonRaw)();
  const factory=new Function(kit.receiverRaw+";return createGuardedBinaryDiagnosticsHost;")();
  const receiver=factory(originalIdentity,codec,kit.strictJsonRaw),c=receiver.contract(kit.contractRaw);
  const API="https://api.github.com/repos/"+c.repository;
  function textResult(value,label) {
    need(value&&!value.isError&&typeof value.structuredContent?.content==="string",
      label+" requires the complete original connector content");
    return value.structuredContent.content;
  }
  return async function collect(tools) {
    const receipts=[],sourceBodies={},state={schema:"heptatorch.guarded2487.binary-diagnostics-host.collection.v1",
      status:"FAIL_COMPLETE_FIXED_DIAGNOSTIC_COLLECTION",receiving_run:c.receiving_run,
      receiving_attempt:c.receiving_attempt,receiving_head:c.receiving_head,receiving_job:c.receiving_job,
      complete_original_job_log:null,complete_original_diagnostic:null,complete_original_census:null,
      original_failure_reclassified:false,receiving_failure_reclassified:false,
      original_ZIP_or_TAR_downloaded:false,whole_selected_payload_bytes_received:false,
      native_or_Torch_executed:false,application_qualified:false,public_qualification:"HOLD"};
    async function persist(label,raw) {
      need(typeof label==="string"&&label.length>0&&typeof raw==="string","one complete named evidence body");
      need(!receipts.some(row=>row.label===label),"unique evidence label");
      const expected=identity(raw);
      const created=await tools.mcp__codex_apps__github_create_blob({
        repository_full_name:c.repository,content:raw,encoding:"utf-8"});
      const blob=created.structuredContent?.sha;
      need(!created.isError&&typeof blob==="string"&&/^[0-9a-f]{40}$/.test(blob),
        "immutable Git blob creation for complete "+label);
      const result=await tools.mcp__codex_apps__github_fetch_blob({
        repository_full_name:c.repository,blob_sha:blob});
      const readback=textResult(result,"immutable readback "+label);
      need(readback===raw&&identity(readback).bytes===expected.bytes
        &&identity(readback).sha256===expected.sha256,"every whole evidence byte read back: "+label);
      const receipt={label,blob,...expected,full_blob_readback:true};
      receipts.push(receipt);return receipt;
    }
    async function api(url,label) {
      need(url.startsWith(API+"/actions/runs/"+c.receiving_run+"/attempts/"+c.receiving_attempt),
        "only fixed original attempt-specific API paths");
      const response=await tools.mcp__codex_apps__github_fetch({url});
      const raw=textResult(response,label);
      await persist(label,raw);
      return raw;
    }
    async function official(phase) {
      const base=API+"/actions/runs/"+c.receiving_run+"/attempts/"+c.receiving_attempt;
      const runRaw=await api(base,phase+"-run.json"),pages=[];
      const first=await api(base+"/jobs?per_page="+c.api_page_size+"&page=1",phase+"-jobs-page-1.json");
      pages.push(first);
      const parsed=parseJSON(first);
      need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,
        "whole official attempt job-list page");
      const total=parsed.value.total_count;
      need(Number.isSafeInteger(total)&&total>=1&&total<=c.maximum_jobs,"complete bounded actual jobs count");
      for(let page=2;page<=Math.ceil(total/c.api_page_size);page++)
        pages.push(await api(base+"/jobs?per_page="+c.api_page_size+"&page="+page,
          phase+"-jobs-page-"+page+".json"));
      return {runRaw,pages};
    }
    try {
      for(const [name,raw]of Object.entries(kit))await persist("host-inputs/"+name,raw);
      const before=await official("before");
      const run=parseJSON(before.runRaw).value;
      const jobs=before.pages.flatMap(raw=>parseJSON(raw).value.jobs||[]);
      const job=jobs.find(row=>row.id===c.receiving_job);
      need(run.id===c.receiving_run&&run.run_attempt===c.receiving_attempt
        &&run.head_sha===c.receiving_head&&run.path===c.receiving_workflow
        &&run.repository?.full_name===c.repository&&job&&job.run_id===c.receiving_run
        &&job.run_attempt===c.receiving_attempt&&job.head_sha===c.receiving_head
        &&job.name===c.receiving_job_name,"exact actual fixed job before any log request");
      if(run.status!=="completed"||job.status!=="completed") {
        need(["queued","in_progress","completed","waiting","pending"].includes(run.status)
          &&["queued","in_progress","waiting","pending","completed"].includes(job.status),
          "observed nonterminal original workflow state");
        state.status="PENDING_FIXED_ORIGINAL_DIAGNOSTIC_JOB";
        state.actual_run_status=run.status;state.actual_run_conclusion=run.conclusion;
        state.actual_job_status=job.status;state.actual_job_conclusion=job.conclusion;
        state.original_job_log_requested=false;
      } else {
        receiver.metadata(before.runRaw,before.pages,c);
        const paths=Object.keys(c.source_pins);
        const results=await Promise.allSettled(paths.map(path=>tools.mcp__codex_apps__github_fetch_file({
          repository_full_name:c.repository,path,ref:c.receiving_head})));
        const errors=[];
        for(let index=0;index<results.length;index++) {
          const result=results[index],path=paths[index];
          if(result.status!=="fulfilled"){errors.push({path,error:String(result.reason)});continue;}
          try {
            const raw=textResult(result.value,"whole immutable source "+path);
            await persist("receiving-sources/"+path,raw);
            const expected=c.source_pins[path],actual=identity(raw);
            need(actual.bytes===expected.bytes&&actual.sha256===expected.sha256,
              "complete actual receiving source at immutable head "+path);
            sourceBodies[path]=raw;
          }catch(error){errors.push({path,error:String(error.stack||error)});}
        }
        need(errors.length===0,"all eighteen source reads: "+JSON.stringify(errors));
        state.original_job_log_requested=true;
        const result=await tools.mcp__codex_apps__github_fetch_workflow_job_logs({
          repo_full_name:c.repository,job_id:c.receiving_job});
        const logRaw=textResult(result,"complete original fixed receiving job log");
        state.complete_original_job_log=await persist("official-job.log",logRaw);
        const diagnostic=receiver.decodeMember(logRaw,kit.contractRaw,"diagnostic");
        state.complete_original_diagnostic=await persist(c.diagnostic_member,diagnostic.raw);
        const census=receiver.decodeMember(logRaw,kit.contractRaw,"census");
        state.complete_original_census=await persist(c.census_member,census.raw);
        const after=await official("after");
        const resultProof=receiver.receive({contractRaw:kit.contractRaw,sources:sourceBodies,
          runBeforeRaw:before.runRaw,jobsBeforeRaw:before.pages,logRaw,
          runAfterRaw:after.runRaw,jobsAfterRaw:after.pages});
        need(resultProof.diagnosticRaw===diagnostic.raw&&resultProof.censusRaw===census.raw,
          "revalidated exact full original raw report strings");
        state.complete_reception_proof=await persist("complete-reception-proof.json",
          JSON.stringify(resultProof.proof,null,2)+"\n");
        state.status="PASS_COMPLETE_ORIGINAL_DIAGNOSTIC_BYTES_FROM_FAILED_PREPARATION";
        state.current_raw_equals_previous_actual_diagnostic=
          resultProof.proof.current_raw_equals_previous_actual_diagnostic;
        state.original_run_conclusion="failure";state.original_job_conclusion="failure";
        state.receiving_run_conclusion="failure";state.receiving_job_conclusion="failure";
        state.full_735486145_byte_payload_not_received=true;
      }
    }catch(error) {
      state.error={name:error.name||"Error",message:String(error.message||error),stack:String(error.stack||error)};
    }
    state.complete_evidence_inputs=receipts.slice();
    state.Git_refs_changed=false;
    const finalRaw=JSON.stringify(state,null,2)+"\n";
    const finalReceipt=await persist("collection.json",finalRaw);
    return {report:state,receipt:finalReceipt,evidence:receipts.slice()};
  };
}
