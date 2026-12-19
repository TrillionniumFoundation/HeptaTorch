function createMain3870Original840Support(U,bundle){
 "use strict";
 let checks=0;
 function need(ok,label){checks++;if(!ok)throw Error("fixed main3870 original840 host: "+label);}
 function canonical(v){
  if(v===null||typeof v!=="object")return JSON.stringify(v);
  if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";
  return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
 }
 function equal(a,b,label){need(canonical(a)===canonical(b),label);}
 function same(a,b,label){need(a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256,label);}
 function integer(v,min,max,label){need(Number.isSafeInteger(v)&&v>=min&&v<=max,label);}
 function fact(v,max,label){need(v&&Object.keys(v).sort().join(",")==="bytes,sha256",label+" identity fields");integer(v.bytes,0,max,label+" bytes");need(/^[a-f0-9]{64}$/.test(v.sha256),label+" digest");}
 function whole(raw,pin,label){need(typeof raw==="string",label+" complete UTF8 raw");same(U.identity(raw),pin,label+" whole bytes/SHA");return raw;}
 function copy(v){const out=JSON.parse(JSON.stringify(v));function f(x){if(x&&typeof x==="object"){for(const y of Object.values(x))f(y);Object.freeze(x);}return x;}return f(out);}
 need(bundle&&bundle.schema==="heptatorch.main3870.original840.complete-host-source-inputs.v1","exact complete source bundle");
 const fixed=copy(bundle.complete_profile),deps=bundle.complete_dependency_sources;
 need(fixed.schema==="heptatorch.main3870.original840.fixed-host-profile.v1","exact fixed profile schema");
 need(fixed.expected_actual_receipt_status==="PASS_COMPLETE_ORIGINAL840_APPLICATION_BYTES_ONLY"&&fixed.actual_receipt_status===null,"fixed expected transport status without claiming an actual receipt");
 need(fixed.repository==="TrillionniumFoundation/HeptaTorch"&&fixed.repository_id===1458991568,"one repository");
 need(fixed.source_publication==="1252f643bf605e02e30e2e8ebca81ce1d8883073","one corrected receiving source publication");
 for(const name of ["identity","utf8","codec","parseJSON","strictChunks","streamingSHA256"])whole(deps[name],fixed.dependencies[name],"complete unchanged dependency "+name);
 same(fixed.dependencies.identity,{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"original identity source");
 same(fixed.dependencies.codec,{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"},"original zlib/Base64 codec");
 same(fixed.dependencies.strictChunks,{bytes:54859,sha256:"338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"},"whole original 12-field receiver");
 same(fixed.dependencies.parseJSON,{bytes:2839,sha256:"161cde94a48302c1cddf748dff2e06b12e1b392fb3586ba12f3e304cb91cce70"},"whole original lossless JSON parser");
 const UTF8=new Function(deps.utf8+"\nreturn createStrictUtf8;")()();
 const parseJSON=new Function(deps.parseJSON)(),codec=new Function(deps.codec)();
 const SHA=new Function(deps.streamingSHA256+"\nreturn createStreamingSHA256;")()();
 const strict=new Function(deps.strictChunks+"\nreturn createShort32FailureReceiver;")()(U.identity,codec,parseJSON,SHA);
 function parse(raw,label){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,label+" complete lossless JSON");return p.value;}
 const sources=bundle.complete_sources;
 equal(Object.keys(sources).sort(),Object.keys(fixed.source_files).sort(),"all and only26 complete locked source files");
 for(const [name,pin] of Object.entries(fixed.source_files)){
  whole(sources[name],pin,"complete source "+name);
  equal(bundle.complete_source_origins[name],pin,"immutable original source origin "+name);
 }
 const lock=parse(whole(sources["source-lock.json"],fixed.source_lock,"whole source lock"),"source lock");
 need(lock.schema==="heptatorch.main3870.original-application-receipt-source-lock.v1"&&lock.namespace===fixed.source_namespace,"original source-lock namespace");
 equal(Object.keys(lock.files).sort(),Object.keys(sources).filter(x=>x!=="source-lock.json").sort(),"all25 original lock members");
 for(const [name,pin]of Object.entries(lock.files))same(pin,U.identity(sources[name]),"all25 complete original source pins "+name);
 const contract=parse(whole(sources["source-contract.json"],fixed.source_contract,"whole source contract"),"source contract");
 const gate=parse(sources["original_gate_contract.json"],"original native contract"),app=parse(sources["original_application_contract.json"],"original application contract");
 need(contract.schema==="heptatorch.main3870.actual50485801261.application-archive-receipt-contract.v1"&&contract.namespace===fixed.source_namespace,"one exact original archive contract");
 const L=contract.limits;
 equal(L,{maximum_outer_member_bytes:536870912,maximum_manifest_bytes:16777216,maximum_original_file_count:32768,maximum_tar_bytes:8589934592,maximum_selected_file_count:128,maximum_member_bytes:16777216,maximum_selected_original_bytes:67108864,maximum_total_export_bytes:100663296,maximum_new_proof_bytes:16777216,maximum_encoded_characters:4194304,maximum_part_bytes:900000,maximum_original_stream_bytes:1048576,chunk_characters:16384,maximum_all_window_original_bytes:201326592,maximum_windows:16},"all16 original receiver limits unchanged");
 equal(L,fixed.unchanged_limits,"all fixed profile budgets");
 need(contract.run_id===fixed.original.run_id&&contract.job_id===fixed.original.job_id&&contract.run_head===fixed.original.head&&contract.run_attempt===1&&contract.artifact_id===fixed.original.artifact_id,"exact original producing execution");
 same(contract.zip,fixed.original.ZIP,"whole original127450064-byte ZIP");same(contract.gzip,fixed.original.gzip,"whole original gzip");
 need(contract.complete_original_file_count===4385,"all4385 original archive members");
 same(contract.source,gate.candidate,"complete original native source");same(contract.source,app.source,"complete original application source");
 same(contract.Owner_source,gate.Owner_source,"complete original native Owner");same(contract.Owner_source,app.Owner_source,"complete original application Owner");
 same(app.native_producer.contract,U.identity(sources["original_gate_contract.json"]),"original application/native contract binding");
 need(app.profiles.public48.case_count===48&&app.profiles.wide8.case_count===8&&app.expected_populations.independent_native_case_processes===112,"all original112 cases");
 need(app.public_fields.length===12&&app.archived_reference_fields.length===14,"original12 public and14 archived fields kept");
 const workflow=parse(whole(bundle.complete_workflow,fixed.complete_workflow,"whole receiver workflow"),"workflow");
 need(workflow.jobs.prepare&&workflow.jobs.window&&Object.keys(workflow.jobs).length===2,"exact prepare/window workflow");
 equal(workflow.permissions,{contents:"read",actions:"read"},"original read-only workflow permissions");
 const wfPins={};
 for(const kind of ["prepare","window"]){
  const step=workflow.jobs[kind].steps.find(x=>x.name==="Verify every complete receiver source and all original evidence pins");
  need(step&&typeof step.run==="string","whole original source verification command "+kind);
  const m=/pins=(\{[\s\S]*?\n\})\nroot=/.exec(step.run);need(m,"complete original workflow pin map "+kind);
  const values=parse(m[1],"complete workflow pins "+kind);
  const expected=Object.fromEntries(Object.entries(fixed.source_files).map(([name,pin])=>[fixed.source_namespace+"/"+name,{bytes:pin.bytes,sha256:pin.sha256}]));
  equal(values,expected,"every complete workflow source pin "+kind);wfPins[kind]=values;
  need(workflow.jobs[kind]["timeout-minutes"]===30,"original30-minute receipt job limit "+kind);
 }
 need(workflow.jobs.window.needs==="prepare"&&workflow.jobs.window.strategy["fail-fast"]===false&&workflow.jobs.window.strategy["max-parallel"]===2,"original independent bounded window policy");
 function exactGroups(){
  const APP="applications/wide48-8",caseFiles=["report.json","transport.json","stderr.bin","stdout-after-eof.bin","requests.frames.bin","responses.frames.bin","frames.json"],profileFiles=["result.json","observed/report.json","observed/native/report.json","qualification/report.json"];
  const context=["report.json","outer-context.json","source-admission/report.json","historical-reference/report.json","image-admission/report.json","historical-reference/complete-originals/inputs/fixed48-reference.json","historical-reference/complete-originals/inputs/fixed65-wide8-reference.json"].map(x=>APP+"/"+x);
  const labels=["source","reference-restoration","image-admission"];
  const groups=[{index:0,role:"complete_application_context_and_full_references",required:context,case_ordinals:[]}];
  for(const side of ["a","b"])for(const [profile,count]of [["public48",48],["wide8",8]]){
   const prefix=APP+"/"+side+"/"+profile;context.push(...profileFiles.map(x=>prefix+"/"+x));labels.push(side+"/"+profile+"/native",side+"/"+profile+"/pure");
   for(let first=0;first<count;first+=16){const ordinals=Array.from({length:Math.min(16,count-first)},(_,i)=>first+i);groups.push({index:groups.length,role:"complete_original_case_wire_files",side,profile,case_ordinals:ordinals,required:ordinals.flatMap(i=>caseFiles.map(x=>prefix+"/observed/native/"+String(i).padStart(2,"0")+"/"+x))});}
  }
  context.push(...labels.flatMap(label=>["runner.json","runner.stdout","runner.stderr"].map(x=>APP+"/processes/"+label+"/"+x)));
  for(const g of groups)g.required.sort();
  return groups;
 }
 const groups=exactGroups(),selectedPaths=groups.flatMap(x=>x.required);
 equal(groups,contract.logical_selection_groups,"all complete original logical selection groups");
 need(groups.length===9&&selectedPaths.length===840&&new Set(selectedPaths).size===840&&groups[0].required.length===56,"exact840 paths and56 context paths");
 equal(contract.complete_case_file_leaves,["report.json","transport.json","stderr.bin","stdout-after-eof.bin","requests.frames.bin","responses.frames.bin","frames.json"],"all seven original case leaves");
 function contained(path,label){need(typeof path==="string"&&path.length>0&&!path.startsWith("/")&&!path.includes("\\")&&!path.includes("\0")&&path.split("/").every(x=>x!==""&&x!=="."&&x!==".."),label+" contained exact path");}
 for(const path of selectedPaths)contained(path,"original selection");
 function exactInteger(value){return Number.isSafeInteger(value)||(value&&typeof value==="object"&&Object.keys(value).join(",")==="exact_integer"&&/^-?(?:0|[1-9][0-9]*)$/.test(value.exact_integer));}
 function physical(value,bytes,label,independent){
  need(value&&typeof value==="object"&&!Array.isArray(value),label+" physical row");
  equal(Object.keys(value).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort(),label+" all seven original physical fields");
  need(Object.values(value).every(exactInteger),label+" all original integer words preserved losslessly");
  integer(value.st_mode,0,0x7fffffff,label+" original mode word");need((value.st_mode&0xf000)===0x8000,label+" recorded regular file");
  need(value.st_size===bytes,label+" reported whole byte extent");
  if(independent)need(value.st_nlink===1,label+" recorded independent extracted file");
  return value;
 }
 function originalMetadata(run,jobs,arts,artifact){
  need(run.id===contract.run_id&&run.head_sha===contract.run_head&&run.run_attempt===1&&run.workflow_id===contract.workflow_id&&run.path===contract.original_workflow&&run.event==="push"&&run.head_branch===contract.branch,"original producing run identity");
  need(run.repository.full_name===fixed.repository&&run.head_repository.full_name===fixed.repository&&run.repository.id===fixed.repository_id&&run.head_repository.id===fixed.repository_id,"original producing repository identity");
  need(run.status==="completed"&&run.conclusion==="success","original successful terminal run kept");
  need(jobs.total_count===1&&jobs.jobs.length===1,"whole original single-job metadata page");
  const j=jobs.jobs[0];need(j.id===contract.job_id&&j.run_id===run.id&&j.run_attempt===1&&j.head_sha===contract.run_head&&j.head_branch===contract.branch&&j.name==="native"&&j.status==="completed"&&j.conclusion==="success","original producing job full identity");
  equal(j.steps,contract.complete_original_steps,"entire original step records preserved");
  need(arts.total_count===1&&arts.artifacts.length===1,"whole original single-artifact page");
  equal(arts.artifacts,[contract.complete_fixed_artifact],"entire original finalized artifact");
  if(artifact!==undefined)equal(artifact,contract.complete_fixed_artifact,"complete original direct artifact endpoint");
  const a=arts.artifacts[0];need(a.id===contract.artifact_id&&!a.expired&&a.size_in_bytes===contract.zip.bytes&&a.digest==="sha256:"+contract.zip.sha256&&a.workflow_run.id===contract.run_id&&a.workflow_run.head_sha===contract.run_head,"exact original artifact content identity");
  return {run:run.id,job:j.id,artifact:a.id,head:run.head_sha,original_outcome_preserved:true};
 }
 originalMetadata(parse(sources["original-run.json"],"fixed original run"),parse(sources["original-jobs.json"],"fixed original jobs"),parse(sources["original-artifacts.json"],"fixed original artifacts"));
 const index=parse(whole(bundle.complete_root_log_index,fixed.root_complete_log_index,"complete root log index"),"root log index");
 need(index.run_id===fixed.receiving.run_id&&index.run_attempt===1&&index.head===fixed.receiving.head&&index.full_log_count===9&&index.full_log_bytes===11849467&&index.archived_payload_decompressed_by_this_review===false,"original root source-only log index");
 equal(index.logs,fixed.logs,"all nine complete immutable log identities");
 const official={};
 for(const [name,pin]of Object.entries(fixed.official_sources))official[name]=parse(whole(bundle.complete_official_raw[name],pin,"complete official "+name),"official "+name);
 const run=official["run.json"],jobs=official["jobs.json"],artifacts=official["artifacts.json"];
 need(run.id===50504367476&&run.workflow_id===460445070&&run.run_attempt===1&&run.head_sha===fixed.receiving.head&&run.path===fixed.workflow_path&&run.event==="push"&&run.head_branch===fixed.receiving.branch&&run.status==="completed"&&run.conclusion==="failure","exact receiving terminal failure retained");
 need(run.repository.full_name===fixed.repository&&run.head_repository.full_name===fixed.repository&&run.repository.id===fixed.repository_id&&run.head_repository.id===fixed.repository_id,"same receiving repository");
 need(jobs.total_count===9&&jobs.jobs.length===9&&new Set(jobs.jobs.map(x=>x.id)).size===9,"whole actual nine-job page");
 const jobsByID=new Map(jobs.jobs.map(x=>[x.id,x])),logsByID=new Map(index.logs.map(x=>[x.job_id,x]));
 need(logsByID.size===9,"one whole log per exact job");
 for(const row of index.logs){
  const j=jobsByID.get(row.job_id),kind=row.job_name==="prepare"?"prepare":"window";
  need(j&&j.name===row.job_name&&j.run_id===run.id&&j.head_sha===run.head_sha&&j.run_attempt===1&&j.status==="completed"&&j.conclusion===row.job_conclusion,"exact terminal log/job association "+row.job_id);
  const names=["Set up job",...workflow.jobs[kind].steps.map(x=>x.name),"Post "+workflow.jobs[kind].steps[0].name,"Complete job"];
  equal(j.steps.map(x=>x.name),names,"every complete original job step name/order "+row.job_id);
  equal(j.steps.map(x=>x.number),[1,2,3,4,5,6,7,14,15],"every original job step number "+row.job_id);
  for(const s of j.steps)need(s.status==="completed"&&s.conclusion===(row.job_name==="window (2)"&&s.number===7?"failure":"success"),"exact unmodified terminal step outcome "+row.job_id+"/"+s.number);
 }
 need(artifacts.total_count===10&&artifacts.artifacts.length===10&&new Set(artifacts.artifacts.map(x=>x.id)).size===10,"whole actual ten-artifact page");
 const artifactByID=new Map(artifacts.artifacts.map(x=>[x.id,x]));
 for(const a of artifacts.artifacts)need(a.expired===false&&Number.isSafeInteger(a.size_in_bytes)&&a.size_in_bytes>0&&/^sha256:[a-f0-9]{64}$/.test(a.digest)&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha&&a.workflow_run.repository_id===fixed.repository_id&&a.workflow_run.head_repository_id===fixed.repository_id,"every actual receiving artifact identity "+a.id);
 const finals=[index.prepare.original_finalization,...index.complete_window_stdout.map(x=>x.original_finalization)];
 const finalIDs=[];
 for(const f of finals){
  need(f.receive_step_outcome==="success"&&f.native_reexecuted===false&&f.Torch_reexecuted===false&&f.original_application_outcomes_changed===false,"original successful byte-emission step remains separate from finalization");
  for(const row of Object.values(f.complete_artifacts)){
   need(row.upload_outcome==="success"&&/^[1-9][0-9]*$/.test(row.artifact_id_text),"original upload observation");
   const id=Number(row.artifact_id_text),a=artifactByID.get(id);need(a&&a.name===row.expected_name&&a.digest==="sha256:"+row.digest_text,"independent whole artifact page binds upload "+id);finalIDs.push(id);
   if(id===17320930958){need(f.status==="FAIL_OR_INCOMPLETE_FINALIZATION"&&row.complete_official_artifact===null&&typeof f.complete_failure==="string"&&f.complete_failure.endsWith("urllib.error.HTTPError: HTTP Error 404: Not Found\n"),"original window2 complete404 failure and null direct receipt retained");}
   else{need(f.status==="PASS_COMPLETE_CURRENT_READONLY_RELAY_ARTIFACT_IDENTITIES","original other finalization success");equal(row.complete_official_artifact,a,"complete original finalization artifact row "+id);}
  }
 }
 need(finalIDs.length===10&&new Set(finalIDs).size===10,"all ten artifacts accounted for without inventing window2 finalization success");
 const expectedCensus={metadata_files:22,metadata_streams:38,metadata_chunks:109,metadata_encoded_characters:1428812,application_files:840,application_bytes:112578843,application_cases:112,case_files:784,context_files:56,windows:8,window_streams:892,window_chunks:1227,window_encoded_characters:9012272,whole_archive_files:4385};
 equal(fixed.expected_census,expectedCensus,"all actual bounded original log census");
 function context(role){return {GITHUB_JOB:role,GITHUB_REF:"refs/heads/"+fixed.receiving.branch,GITHUB_REPOSITORY:fixed.repository,GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:String(fixed.receiving.run_id),GITHUB_SHA:fixed.receiving.head,GITHUB_WORKFLOW_REF:fixed.repository+"/"+fixed.workflow_path+"@refs/heads/"+fixed.receiving.branch};}
 function parseLog(raw,row){
  whole(raw,row.whole_log,"entire immutable original log "+row.job_id);
  const bom=[];
  let at=0,line=1;
  while(at<raw.length){let end=raw.indexOf("\n",at);if(end<0)end=raw.length;const text=raw.slice(at,end);
   if(text.startsWith("\uFEFF")){const m=/^\uFEFF[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /.exec(text);need(m,"only one BOM before a complete original timestamp");bom.push({line,prefix:m[0],length:text.length});}
   at=end+1;line++;
  }
  const initial=fixed.exact_initial_BOM_prefix_rows.filter(x=>x.job_name===row.job_name&&x.job_id===row.job_id);
  need(initial.length===1,"one exact original first-line BOM row for this fixed job");equal(initial[0].whole_log,row.whole_log,"first-line BOM row binds the entire original log");
  const expected=[...initial.map(x=>({line:x.line,prefix:x.prefix,length:x.length})),...(row.job_name==="window (0)"?fixed.exact_BOM_prefix_rows.map(x=>({line:x.line,prefix:x.prefix,length:x.length})):[])];
  equal(bom,expected,"exact original optional-BOM prefix census");
  const records=strict.records(raw);
  const sourceRows=records.filter(x=>x.value.status==="PASS_COMPLETE_MAIN3870_ARCHIVE_RECEIPT_SOURCE_PINS");
  need(sourceRows.length===1,"one whole actual source pin report");
  equal(sourceRows[0].value.complete_inputs,wfPins[row.job_name==="prepare"?"prepare":"window"],"all actual source pins in complete job log");
  need(sourceRows[0].value.native_executed===false&&sourceRows[0].value.Torch_executed===false,"source check is not a native invocation");
  const sourceProofRows=records.filter(x=>x.value.status==="PASS_COMPLETE_MAIN3870_ARCHIVE_RECEIVER_SOURCE_ONLY");
  need(sourceProofRows.length===1,"one whole actual source admission log record");
  const sp=sourceProofRows[0].value;
  same(sp.source_lock,fixed.source_lock,"logged exact source lock");same(sp.source_contract,fixed.source_contract,"logged exact receiver contract");
  equal(Object.keys(sp.complete_inputs).sort(),Object.keys(lock.files).sort(),"all logged25 source custody rows");
  for(const [name,id]of Object.entries(lock.files)){same(sp.complete_inputs[name].identity,id,"logged complete source "+name);physical(sp.complete_inputs[name].physical,id.bytes,"logged source physical "+name,true);}
  const final=records.filter(x=>x.value.schema==="heptatorch.main3870.original-archive-relay-artifacts.v1");
  need(final.length===1,"one complete original finalization stdout record");
  const expectedFinal=row.job_name==="prepare"?index.prepare.original_finalization:index.complete_window_stdout.find(x=>x.job_id===row.job_id).original_finalization;
  equal(final[0].value,expectedFinal,"whole original finalization unchanged, including window2 failure");
  const chunks=records.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  const observation=row.job_name==="prepare"?index.prepare:index.complete_window_stdout.find(x=>x.job_id===row.job_id);
  need(chunks.length===observation.actual_chunk_census.chunks&&chunks.reduce((n,x)=>n+x.value.encoded.length,0)===observation.actual_chunk_census.encoded_characters,"all complete actual chunk records and encoded extents");
  need(chunks.reduce((n,x)=>n+x.value.encoded.length,0)<=L.maximum_encoded_characters,"original4MiB aggregate encoded log budget");
  return {records,chunks,original_finalization:final[0].value,complete_log:row.whole_log,BOM_prefix_observations:bom};
 }
 const sourceAdmission={
  schema:"heptatorch.main3870.original840.complete-host-source-admission.v1",
  status:"PASS_FIXED840_HOST_SOURCES_AND_OFFICIAL_METADATA_ONLY",
  source_publication:fixed.source_publication,complete_source_lock:fixed.source_lock,
  complete_source_contract:fixed.source_contract,complete_workflow:fixed.complete_workflow,
  complete_sources:fixed.source_files,complete_dependencies:fixed.dependencies,
  complete_source_count:26,complete_original_selected_paths:selectedPaths,
  complete_log_index:fixed.root_complete_log_index,complete_official_sources:fixed.official_sources,
  receiving_run_status:run.status,receiving_run_conclusion:run.conclusion,
  original_window2_finalization_failure_preserved:true,
  strict12_field_decoder_unchanged:true,original_BOM_prefix_parser_unchanged:true,
  original_byte_payloads_decoded:false,original_application_semantics_recomputed:false,
  checks
 };
 return Object.freeze({U,UTF8,parseJSON,codec,SHA,strict,need,equal,same,fact,integer,whole,copy,canonical,parse,physical,contained,originalMetadata,context,parseLog,exactGroups,selectedPaths,groups,fixed,L,contract,gate,app,lock,index,official,sourceAdmission,sources,getChecks:()=>checks});
}