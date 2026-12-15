function receiveOriginalTransposeDiagnostics(inputs,h,canonical) {
 const need=(v,m)=>{if(!v)throw Error(m);},pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
 function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((bytes[i+1]||0)<<8)|(bytes[i+2]||0);out.push(a[n>>>18],a[(n>>>12)&63],i+1<bytes.length?a[(n>>>6)&63]:"=",i+2<bytes.length?a[n&63]:"=");}return out.join("");}
 const prefix="HT_TRANSPOSE2026_DIAGNOSTIC_V1 ",config=h.losslessJson(inputs.config_text),e=inputs.expected_transport;
 const tr=h.losslessJson(inputs.transport_run_text),tj=h.losslessJson(inputs.transport_jobs_text);
 need(e.workflow===".github/workflows/transpose2026-original-diagnostics.yml"&&e.attempt===1,"fixed new diagnostic workflow and original attempt");
 need(tr.id===e.run_id&&tr.run_attempt===e.attempt&&tr.head_sha===e.head_sha&&tr.path===e.workflow&&tr.event==="push"&&tr.status==="completed"&&tr.conclusion==="success","exact successful diagnostic run");
 const transportJobRows=tj.structuredContent?tj.structuredContent.jobs:tj.jobs;
 need(Array.isArray(transportJobRows)&&transportJobRows.length===1,"one original dedicated-wrapper diagnostic job");
 const job=transportJobRows[0];
 need(job.id===e.job_id&&job.run_id===e.run_id&&(!("head_sha" in job)||job.head_sha===e.head_sha)&&job.status==="completed"&&job.conclusion==="success","exact complete diagnostic job");
 need(typeof inputs.log_text==="string"&&inputs.log_text.length<=100*1024*1024,"bounded complete original log");
 let start=null,manifest=null,complete=null,frames=0,at=0,totalBytes=0;const accum=new Map();
 while(at<inputs.log_text.length){
  let end=inputs.log_text.indexOf("\n",at);if(end<0)end=inputs.log_text.length;
  const line=inputs.log_text.slice(at,end).replace(/\r$/,"");at=end+1;const pos=line.indexOf(prefix);if(pos<0)continue;
  const raw=line.slice(pos+prefix.length);if(!raw.startsWith("{"))continue;
  need(/^(?:\uFEFF)?(?:\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z )?$/.test(line.slice(0,pos)),"only original timestamp/BOM protocol framing");
  const f=h.losslessJson(raw);frames++;
  need(f.kind!=="failure","retained diagnostic failure has no success claim");
  if(f.kind==="start"){
   need(start===null&&manifest===null&&complete===null,"single leading start");start=f;
   need(f.context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&f.context.GITHUB_SHA===e.head_sha&&String(f.context.GITHUB_RUN_ID)===String(e.run_id)&&String(f.context.GITHUB_RUN_ATTEMPT)===String(e.attempt),"same actual diagnostic context");
   const p=pin(inputs.config_text);need(f.config.bytes===p.bytes&&f.config.sha256===p.sha256,"whole exact config");
   need(canonical(f.original)===canonical(config.original)&&canonical(f.artifact)===canonical(config.artifact),"original target unchanged");
  }else if(f.kind==="manifest"){
   need(start!==null&&manifest===null&&complete===null,"single manifest after start");manifest=f;
   need(f.roles&&typeof f.roles==="object"&&!Array.isArray(f.roles),"full role manifest");
   const names=Object.keys(f.roles),allowed=new Set(["original-run.json","original-jobs.json","original-artifact.json","diagnostic-result.json",...config.selected_paths]);
   need(names.length>=6&&names.length<=10,"four provenance roles plus selected original subset");
   for(const name of names){need(allowed.has(name),"only frozen roles");const p=f.roles[name];need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=67108864&&/^[0-9a-f]{64}$/.test(p.sha256)&&p.parts===Math.ceil(p.bytes/8192),"full bounded role pin");totalBytes+=p.bytes;accum.set(name,{parts:[],offset:0,index:0});}
   need(totalBytes<=67108864,"complete diagnostic output cap");
   for(const name of ["original-run.json","original-jobs.json","original-artifact.json","diagnostic-result.json"])need(names.includes(name),"all complete provenance roles");
  }else if(f.kind==="part"){
   need(manifest!==null&&complete===null&&accum.has(f.role),"part inside declared role");
   const p=manifest.roles[f.role],a=accum.get(f.role);
   need(f.index===a.index&&f.offset===a.offset&&Number.isSafeInteger(f.bytes)&&f.bytes>0&&f.bytes<=8192,"complete contiguous part index/offset");
   const bytes=h.b64decode(f.base64);need(bytes.length===f.bytes&&b64(bytes)===f.base64&&h.sha256(bytes)===f.sha256,"exact original part bytes/base64/SHA");
   need(a.offset+bytes.length<=p.bytes,"bounded role extent");a.parts.push(bytes);a.offset+=bytes.length;a.index++;
  }else if(f.kind==="complete"){
   need(manifest!==null&&complete===null,"single final complete");complete=f;
   need(f.status==="PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT"&&f.original_run_id===config.original.run_id&&f.artifact_id===config.artifact.id,"exact completed target");
   need(canonical(f.roles)===canonical(manifest.roles),"final complete role manifest unchanged");
  }else throw Error("unknown diagnostic protocol frame");
 }
 need(start!==null&&manifest!==null&&complete!==null,"entire actual protocol");
 for(const f of [start,complete])for(const k of ["SOURCE","cold","native","Torch","product_rerun"])need(f[k]===false,"transport has no product execution");
 const roles={},pins={};
 for(const [name,a] of accum){const p=manifest.roles[name];need(a.offset===p.bytes&&a.index===p.parts&&complete.parts[name]===p.parts,"all role parts through final extent");const bytes=new Uint8Array(p.bytes);let off=0;for(const b of a.parts){bytes.set(b,off);off+=b.length;}a.parts.length=0;need(h.sha256(bytes)===p.sha256,"whole original role SHA");const text=h.decode(bytes),q=pin(text);need(q.bytes===p.bytes&&q.sha256===p.sha256,"exact UTF8 roundtrip");roles[name]=text;pins[name]=q;}
 const run=h.losslessJson(roles["original-run.json"]),jobs=h.losslessJson(roles["original-jobs.json"]),artifact=h.losslessJson(roles["original-artifact.json"]),r=h.losslessJson(roles["diagnostic-result.json"]),o=config.original;
 need(run.id===o.run_id&&run.run_attempt===o.attempt&&run.head_sha===o.head_sha&&run.head_branch===o.branch&&run.path===o.workflow&&run.status==="completed"&&run.conclusion==="failure","complete original failed2026 run");
 need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===o.job_id&&jobs.jobs[0].run_id===o.run_id&&jobs.jobs[0].head_sha===o.head_sha&&jobs.jobs[0].status==="completed"&&jobs.jobs[0].conclusion==="failure","complete original failed2026 job");
 const cs=jobs.jobs[0].steps.filter(s=>s.number===18);
 need(cs.length===1&&cs[0].conclusion==="failure"&&cs[0].name==="Compare every actual17-field observation against the private reference","original comparison failure");
 need(artifact.id===config.artifact.id&&artifact.name===config.artifact.name&&artifact.size_in_bytes===config.artifact.bytes&&artifact.digest==="sha256:"+config.artifact.sha256&&artifact.expired===false&&artifact.workflow_run.id===o.run_id&&artifact.workflow_run.head_sha===o.head_sha,"complete original artifact identity");
 need(r.status==="PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT"&&r.raw_bytes_transformed===false&&r.download.authorization_forwarded_to_download_host===false,"complete diagnostic result and credential boundary");
 need(canonical(r.original)===canonical(o)&&canonical(r.artifact)===canonical(config.artifact),"original fixed result target");
 for(const k of ["SOURCE","cold","native","Torch","product_rerun"])need(r[k]===false,"no new product execution in result");
 need(r.metadata.zip.bytes===config.artifact.bytes&&r.metadata.zip.sha256===config.artifact.sha256,"whole original ZIP verified by diagnostic");
 need(r.full_tar.tar_bytes===r.metadata.headers.archive.size&&r.full_tar.tar_sha256===r.metadata.headers.archive.sha256&&r.full_tar.members===r.metadata.population.members,"whole inner TAR and every member");
 const present=r.full_tar.selection.map(s=>s.path),absent=r.absent_selected_paths;
 need(new Set([...present,...absent]).size===config.selected_paths.length&&canonical([...present,...absent].sort())===canonical([...config.selected_paths].sort()),"all six paths present or explicitly absent");
 need(canonical(absent)===canonical(manifest.absent_selected_paths)&&canonical(absent)===canonical(complete.absent_selected_paths),"same explicit absence boundary");
 for(const item of r.full_tar.selection)need(roles[item.path]!==undefined&&pins[item.path].bytes===item.original_record.size&&pins[item.path].sha256===item.original_record.sha256,"selected original bytes equal full original manifest");
 need(Object.keys(roles).length===4+present.length,"exact emitted original roles");
 const base="runner-temp/transpose2026-ci/",native=h.losslessJson(roles[base+"transpose-native/report.json"]),custody=h.losslessJson(roles[base+"transpose-reference/report.json"]);
 let summary={present:false};
 const comparisonText=roles[base+"transpose-comparison.json"];
 if(comparisonText!==undefined){
  const c=h.losslessJson(comparisonText);
  need(c.schema==="heptatorch.transpose2026.full-observation-comparison.v1"&&c.cases===72&&c.lifetime_instances===144&&c.snapshot_fields===17,"original full finite comparison report");
  need(c.source_sha256==="1c397db2248bdaa0ad0520dd4081dae5dd6e687f53581610553e4eac01aaab11"&&c.native_sha256==="abaabf86be6061751f13a272c70f776a8a655f01046201df89bc52ee5f5082e9","original2026 exact source and binary");
  const inputRoles={native_report:base+"transpose-native/report.json",reference_report:base+"transpose-reference/reference/observer-report.json",reference_observations:base+"transpose-reference/reference/observations.jsonl"};
  for(const [key,name]of Object.entries(inputRoles))need(pins[name]&&c[key].bytes===pins[name].bytes&&c[key].sha256===pins[name].sha256,"comparison binds whole "+key);
  need(Array.isArray(c.differences)&&Array.isArray(c.comparisons)&&c.comparisons.length===144&&c.new_native_processes===0&&c.Torch_imported===false,"complete original comparison population");
  const stdout=config.original_observation_boundary.original_complete_comparison_stdout;
  for(const key of Object.keys(stdout))need(canonical(c[key])===canonical(stdout[key]),"complete original printed comparison field "+key);
  const fields={},cases={};
  for(const d of c.differences){const key=d.field||d.kind||"UNSPECIFIED";fields[key]=(fields[key]||0)+1;const ci=String(d.case_id)+"/"+String(d.order);cases[ci]=(cases[ci]||0)+1;}
  summary={present:true,status:c.status,compared_fields:c.compared_fields,reported_differences:c.differences.length,reported_cases_with_differences:Object.keys(cases).length,by_field:fields,by_case:cases};
 }
 const proof={schema:"heptatorch.transpose2026.original-diagnostic-receiver.v1",status:"PASS_COMPLETE_DIAGNOSTIC_TRANSPORT",original_run_id:o.run_id,original_head_sha:o.head_sha,original_run_conclusion:"failure",artifact:config.artifact,transport_run:e,transport_job_metadata_fields:Object.keys(job).sort(),job_head_if_omitted_bound_through_exact_run_id:true,whole_original_log:pin(inputs.log_text),whole_config:pin(inputs.config_text),protocol_frames:frames,complete_roles:Object.keys(roles).length,complete_role_bytes:totalBytes,original_roles:pins,absent_selected_paths:absent,original_native_report_status:native.status,original_reference_custody_status:custody.status,comparison:summary,new_product_executions:0,independent_recompute_of_all_native_child_observations:false,interpretation:"Complete original comparison report and selected actual bytes. This is no replacement of the failed run and no new numerical qualification."};
 return{proof,original_roles:roles};
}
