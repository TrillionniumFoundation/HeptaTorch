function planOriginalLogBlobReadback(inputs,h,canonical){
 const need=(v,m)=>{if(!v)throw Error(m);},pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
 const c=h.losslessJson(inputs.config_text),o=h.losslessJson(inputs.original_config_text),e=inputs.expected_transport;
 const r=h.losslessJson(inputs.transport_run_text),sdk=h.losslessJson(inputs.transport_jobs_text);
 const jobs=sdk.structuredContent?sdk.structuredContent.jobs:sdk.jobs;
 need(e.workflow===".github/workflows/transpose2026-original-log-blobs.yml"&&e.attempt===1,"one new blob-transport workflow");
 need(r.id===e.run_id&&r.run_attempt===1&&r.head_sha===e.head_sha&&r.path===e.workflow&&r.event==="push"&&r.status==="completed"&&r.conclusion==="success","actual successful exact relay push");
 need(Array.isArray(jobs)&&jobs.length===1&&jobs[0].id===e.job_id&&jobs[0].run_id===e.run_id&&jobs[0].status==="completed"&&jobs[0].conclusion==="success","actual relay job");
 need(c.source.run_id===49418759034&&c.source.job_id===152113279043&&c.source.head_sha==="29384453c91365a9bc24896e9ce2f0caa3e99c28","fixed original successful diagnostic");
 need(pin(inputs.original_config_text).bytes===c.source.original_config.bytes&&pin(inputs.original_config_text).sha256===c.source.original_config.sha256,"whole original diagnostic config");
 const allowed=new Set(["source-diagnostic-job.log","source-diagnostic-run.json","source-diagnostic-jobs.json","original-run.json","original-jobs.json","original-artifact.json","diagnostic-result.json",...o.selected_paths]);
 let start=null,verified=null,complete=null,count=0;const emitted={},frames=[];
 for(const rawLine of inputs.log_text.split("\n")){
  const line=rawLine.replace(/\r$/,""),prefix="HT_TRANSPOSE2026_ORIGINAL_LOG_BLOBS_V1 ",at=line.indexOf(prefix);
  if(at<0)continue;const raw=line.slice(at+prefix.length);if(!raw.startsWith("{"))continue;
  need(/^(?:\uFEFF)?(?:\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z )?$/.test(line.slice(0,at)),"exact relay timestamp framing");
  const f=h.losslessJson(raw);frames.push(f);need(f.kind!=="failure","original relay failure retained");
  if(f.kind==="start"){
   need(start===null&&verified===null&&complete===null,"one leading relay start");start=f;
   need(f.context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&f.context.GITHUB_SHA===e.head_sha&&String(f.context.GITHUB_RUN_ID)===String(e.run_id)&&String(f.context.GITHUB_RUN_ATTEMPT)==="1","same actual relay context");
   need(f.config.bytes===pin(inputs.config_text).bytes&&f.config.sha256===pin(inputs.config_text).sha256&&canonical(f.source)===canonical(c.source),"complete frozen relay config");
   for(const k of ["SOURCE","cold","native","Torch","product_rerun","ref_writes"])need(f[k]===false,"no product/ref action");
  }else if(f.kind==="source_verified"){
   need(start!==null&&verified===null&&complete===null,"single original-log verification");verified=f;
   need(canonical(f.source)===canonical(c.source)&&f.new_product_execution===false&&f.download.authorization_forwarded_to_download_host===false,"fixed original log and credential boundary");
   need(f.original_complete.kind==="complete"&&f.original_complete.status==="PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT"&&canonical(f.original_complete.roles)===canonical(f.original_manifest.roles),"entire original role manifest");
  }else if(f.kind==="blob"){
   need(verified!==null&&complete===null&&allowed.has(f.role),"immutable part of declared evidence family");
   const a=emitted[f.role]??(emitted[f.role]=[]);
   need(f.index===a.length&&f.offset===(a.length?a[a.length-1].offset+a[a.length-1].bytes:0)&&Number.isSafeInteger(f.bytes)&&f.bytes>0&&f.bytes<=1048576,"contiguous bounded UTF8 chunks");
   need(/^[0-9a-f]{40}$/.test(f.actual_git)&&f.actual_git===f.git_blob_sha1&&/^[0-9a-f]{64}$/.test(f.sha256)&&f.full_readback===true,"actual whole immutable part identity");
   if(f.create_original_response_text!==null)need(h.losslessJson(f.create_original_response_text).sha===f.actual_git&&!f.ambiguous_create_reconciled_only_by_exact_GET,"original successful immutable-create response");
   else need(f.create_original_error!==null&&f.ambiguous_create_reconciled_only_by_exact_GET===true,"unknown original POST reconciled by same identity only");
   const {kind,...receipt}=f;a.push(receipt);count++;
  }else if(f.kind==="complete"){
   need(verified!==null&&complete===null,"one final relay result");complete=f;
   need(f.status==="PASS_ORIGINAL_DIAGNOSTIC_LOG_AND_ROLES_IMMUTABLE_BLOBS"&&canonical(f.source)===canonical(c.source),"same full relay result target");
   for(const k of ["SOURCE","cold","native","Torch","product_rerun","ref_writes","original_artifact_downloaded_again"])need(f[k]===false,"transport boundary");
   need(canonical(f.original_complete)===canonical(verified.original_complete),"unchanged complete original completion frame");
  }else throw Error("unknown relay frame");
 }
 need(start!==null&&verified!==null&&complete!==null&&complete.total_chunks===count,"whole relay protocol");
 const files=complete.files;need(Object.keys(files).length===complete.total_files&&Object.keys(files).length===Object.keys(emitted).length,"exact complete file/chunk populations");
 let total=0;const unique=new Map();
 for(const [name,p]of Object.entries(files)){
  need(allowed.has(name)&&p.complete_UTF8_bytes===true&&canonical(p.chunks)===canonical(emitted[name]),"all original full readback receipts retained");
  need(p.chunks.reduce((n,x)=>n+x.bytes,0)===p.bytes&&p.bytes<=104857600&&/^[0-9a-f]{64}$/.test(p.sha256),"whole file extent");
  total+=p.bytes;for(const x of p.chunks){const old=unique.get(x.actual_git);if(old)need(old.bytes===x.bytes&&old.sha256===x.sha256,"same immutable part cannot conflict");unique.set(x.actual_git,{actual_git:x.actual_git,bytes:x.bytes,sha256:x.sha256});}
 }
 need(total===complete.total_bytes,"complete publication byte count");
 for(const name of ["source-diagnostic-job.log","source-diagnostic-run.json","source-diagnostic-jobs.json"])need(files[name],"all source provenance files");
 for(const [name,p]of Object.entries(verified.original_manifest.roles))need(files[name]&&files[name].bytes===p.bytes&&files[name].sha256===p.sha256,"recovered original role exact whole identity");
 need(Object.keys(files).length===3+Object.keys(verified.original_manifest.roles).length,"no omitted/added original role");
 need(files["source-diagnostic-job.log"].bytes===verified.download.whole.bytes&&files["source-diagnostic-job.log"].sha256===verified.download.whole.sha256,"complete original downloaded job log");
 return{schema:"heptatorch.original-diagnostic-log-blob-readback-plan.v1",files,needed_blobs:[...unique.values()],original_config_text:inputs.original_config_text,source:c.source,transport:e,original_complete:complete.original_complete,transport_log:pin(inputs.log_text),original_relay_result:complete};
}
function assembleOriginalLogBlobReadback(plan,blobTexts,h,oldReceive,canonical){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const files={},pins={};
 for(const [name,p]of Object.entries(plan.files)){
  const texts=[];let size=0;
  for(const c of p.chunks){
   const text=blobTexts[c.actual_git];need(typeof text==="string","every whole remote blob body fetched");
   const b=h.utf8(text);need(b.length===c.bytes&&h.sha256(b)===c.sha256&&h.gitBlob(b)===c.actual_git,"every complete immutable part read independently");
   texts.push(text);size+=b.length;
  }
  const text=texts.join(""),b=h.utf8(text);need(size===p.bytes&&b.length===p.bytes&&h.sha256(b)===p.sha256,"whole original source exact UTF8 reassembly");
  files[name]=text;pins[name]={bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};
 }
 const source=plan.source;
 const oldInputs={config_text:plan.original_config_text,log_text:files["source-diagnostic-job.log"],
  transport_run_text:files["source-diagnostic-run.json"],transport_jobs_text:files["source-diagnostic-jobs.json"],
  expected_transport:{workflow:source.workflow,attempt:source.attempt,run_id:source.run_id,job_id:source.job_id,head_sha:source.head_sha}};
 const oldResult=oldReceive(oldInputs,h,canonical);
 for(const [name,text]of Object.entries(oldResult.original_roles))need(files[name]===text,"both independent transports reconstruct identical complete role bytes");
 return{proof:{schema:"heptatorch.original-diagnostic-log-immutable-blob-readback.v1",status:"PASS_COMPLETE_ORIGINAL_LOG_AND_ROLES",source,transport:plan.transport,complete_files:pins,original_receiver_proof:oldResult.proof,product_rerun:false,original_artifact_redownloaded:false},original_receiver_inputs:oldInputs,original_roles:oldResult.original_roles};
}