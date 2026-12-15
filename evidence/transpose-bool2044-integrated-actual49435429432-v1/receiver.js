function receiveIntegratedRun(p,h) {
  const need=(ok,m)=>{if(!ok)throw Error(m);};
  const pin=s=>{need(typeof s==="string","original UTF8 text");const b=h.utf8(s);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
  const expected=p.expected;
  need(expected&&/^[0-9a-f]{40}$/.test(expected.head)&&Number.isSafeInteger(expected.run_id)&&Number.isSafeInteger(expected.job_id)&&Number.isSafeInteger(expected.attempt)&&expected.attempt>=1,"explicit ROOT run/head/job/attempt");
  const run=JSON.parse(p.run_text),jobsSDK=JSON.parse(p.jobs_text),artifactsSDK=JSON.parse(p.artifacts_text);
  const jobs=jobsSDK.structuredContent||jobsSDK,artifactList=artifactsSDK.structuredContent||artifactsSDK;
  need(run.id===expected.run_id&&run.head_sha===expected.head&&run.run_attempt===expected.attempt,"exact original run identity");
  need(run.event==="push"&&run.head_branch==="codex/hia-native-20261210-closure"&&run.path===".github/workflows/transpose2044-bool-integrated.yml","only the exact push workflow");
  const rows=Array.isArray(jobs)?jobs:jobs.jobs;
  need(Array.isArray(rows)&&rows.filter(j=>j.id===expected.job_id).length===1,"single exact job");
  const job=rows.find(j=>j.id===expected.job_id);
  need(job.run_id===expected.run_id&&Array.isArray(job.steps),"job belongs to original head-pinned run");
  if(job.head_sha!==undefined)need(job.head_sha===expected.head,"original job head when exposed by the dedicated SDK");
  if(job.run_attempt!==undefined)need(job.run_attempt===expected.attempt,"original job attempt");
  const artifacts=Array.isArray(artifactList)?artifactList:artifactList.artifacts;
  need(Array.isArray(artifacts),"entire returned artifact metadata page");
  for(const row of artifacts){
    need(row.workflow_run&&row.workflow_run.id===expected.run_id&&row.workflow_run.head_sha===expected.head,"artifact belongs to original run/head");
    need(row.name==="transpose2044-bool-integrated-"+expected.run_id+"-"+expected.attempt||row.name==="transpose2044-bool-integrated-"+expected.run_id+"-"+expected.attempt+"-retry","exact independent evidence artifact name");
  }
  const jsonRows=[];
  for(const [index,line]of p.log_text.split(/\r?\n/).entries()){
    const normalized=(index===0?line.replace(/^\uFEFF/,""):line).replace(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z\s/,"");
    if(!normalized.startsWith("{"))continue;
    let value;try{value=JSON.parse(normalized);}catch{continue;}
    if(value&&typeof value==="object"&&!Array.isArray(value))jsonRows.push({line:index+1,raw_json:normalized,value});
  }
  const select=status=>jsonRows.filter(r=>r.value.status===status);
  const before=select("PASS_BEFORE_ALL_NATIVE_SOURCE_AND117_BINDING"),after=select("PASS_AFTER_ALL_NATIVE_SOURCE_AND117_BINDING"),final=select("PASS_SAME_BOOL2044_IMAGE_144_PLUS4_PLUS12");
  need(before.length<=1&&after.length<=1&&final.length<=1,"no mixed or duplicated full result markers");
  const source="7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",elf="061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14";
  for(const row of [...before,...after]){
    need(row.value.source_sha256===source&&row.value.native_sha256===elf&&row.value.files===35&&row.value.cold_artifacts===117,"whole source/cold bind marker");
  }
  if(final.length){
    const value=final[0].value;
    need(before.length===1&&after.length===1&&before[0].line<after[0].line&&after[0].line<final[0].line,"original before/after/final order");
    need(value.source_sha256===source&&value.native_sha256===elf&&value.native_bytes===7864320,"all finite results bind exact actual source/ELF");
    const same=(a,b)=>JSON.stringify(Object.keys(a).sort().map(k=>[k,a[k]]))===JSON.stringify(Object.keys(b).sort().map(k=>[k,b[k]]));
    need(same(value.transpose,{cases:72,lifetimes:144,native_children:145,snapshots:9936,fields:168912,protocol_refusals:16,differences:0}),"complete transpose denominator");
    need(same(value.original4,{cases:4,frames:118,owners:384,physical_snapshots:106,common_checkpoints:98,common_snapshots:466,fields:7922,differences:0}),"complete original4 denominator");
    need(same(value.separate12,{cases:12,frames:168,owners:588,checkpoints:168,snapshots:564,fields:9588})&&value.separate12_differences===0,"complete separate12 denominator");
    need(value.all_three_native_gates_share_exact_source_and_ELF===true&&value.original_failures_preserved===true&&value.no_native_or_Torch_executed_by_this_verifier===true&&value.complete_autograd_or_full_PyTorch_claimed===false,"finite result boundaries");
  }
  if(run.status==="completed"&&run.conclusion==="success"){
    need(job.status==="completed"&&job.conclusion==="success"&&final.length===1,"successful run requires exact successful job and complete finite marker");
    need(artifacts.length>=1,"successful workflow retained a finalized artifact");
  }
  return {
    schema:"heptatorch.bool2044.original-CI-log-readonly.v1",
    status:final.length?"CI_REPORTED_FINITE_PASS; FULL_ARTIFACT_AND_RAW_RECORD_VERIFICATION_PENDING":"ORIGINAL_CI_OBSERVED; NO_COMPLETE_FINITE_PASS_MARKER",
    exact_identity:expected,run_status:run.status,run_conclusion:run.conclusion,job_status:job.status,job_conclusion:job.conclusion,
    original_run:pin(p.run_text),original_jobs:pin(p.jobs_text),original_artifacts_metadata:pin(p.artifacts_text),whole_original_log:pin(p.log_text),
    steps:job.steps,artifact_metadata:artifacts,reported_before:before,reported_after:after,reported_complete_result:final,
    jobs_representation:jobsSDK.structuredContent?"complete serialized original MCP SDK":"original supplied JSON",artifacts_representation:artifactsSDK.structuredContent?"complete serialized original MCP SDK":"original supplied JSON",job_head_binding:"Exact job.run_id joins the original head-pinned run; optional SDK job.head_sha is also checked when exposed.",
    original_diagnostic_rows:jsonRows.filter(r=>typeof r.value.path==="string"&&typeof r.value.present==="boolean"),
    full_artifact_body_read:false,independent_full_frame_Owner_replay:false,product_reexecuted:false,Torch_reexecuted:false,workflow_dispatched:false,Git_ref_updated:false
  };
}
