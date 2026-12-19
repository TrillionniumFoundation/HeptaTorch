function createNative3908ReportBindings(U, J, parseJSON) {
"use strict";
const META=["after-artifacts.json","after-binding.json","after-jobs.json","after-run.json","before-artifacts.json","before-binding.json","before-jobs.json","before-run.json","complete-TAR-readback.json","complete-ZIP-readback.json","complete-selection.json","download.json","result.json","source-after.json","source-before.json","workflow-context.json"];
const PHYSICAL=["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"];
const RUN_KEYS=["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"];
let checks=0;function need(v,m,d){if(!v){const e=Error("native3908 original report binding: "+m);e.detail=d;throw e;}checks++;}
function same(a,b,m){need(J.equal(a,b),m);}
function identity(v,cap=16777216){need(v&&Object.keys(v).sort().join(",")==="bytes,sha256"&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&v.bytes<=cap&&/^[0-9a-f]{64}$/.test(v.sha256),"bounded complete byte identity");return v;}
function pin(raw,expected,label){const id=U.identity(raw);same(id,{bytes:expected.bytes,sha256:expected.sha256},"whole immutable "+label);return id;}
function json(raw,label){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,"whole strict lossless "+label);return p.value;}
function safePath(p){need(typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.split("/").every(x=>x&&x!=="."&&x!==".."),"complete normalized member path");}
function physical(p,bytes,label){same(Object.keys(p).sort(),PHYSICAL,label+" complete seven physical fields");for(const k of PHYSICAL)need(J.integer(p[k])>=0n,label+" exact nonnegative "+k);need(J.integer(p.st_size)===BigInt(bytes)&&(J.integer(p.st_mode)&61440n)===32768n&&J.integer(p.st_nlink)===1n,label+" original ordinary file with exact extent and link count");}
function scope(v,names){for(const key of names)need(v[key]===false,"original false scope "+key);}
function projection(v,keys){return Object.fromEntries(keys.map(k=>[k,v[k]]));}
function prepare(input,sourceRaw,officialRaw){
 const before=checks;
 need(input.schema==="heptatorch.main3908.original85-host.fixed-inputs.v1","one fixed host input schema");
 same(Object.keys(sourceRaw).sort(),Object.keys(input.producer_sources).sort(),"all complete producer inputs present");
 for(const[name,p]of Object.entries(input.producer_sources))pin(sourceRaw[name],p,"producer "+name);
 const lock=json(sourceRaw["source-lock.json"],"source lock"),contract=json(sourceRaw["contract.json"],"source contract");
 need(lock.schema==="heptatorch.main3908.original-native-report-window.source-lock.v1"&&Object.keys(lock.files).length===16,"original seventeen-source lock");
 same(Object.keys(sourceRaw).sort(),Object.keys(lock.files).concat("source-lock.json").sort(),"entire original local source namespace");
 for(const[n,p]of Object.entries(lock.files))pin(sourceRaw[n],p,"whole source-lock item "+n);
 need(contract.schema==="heptatorch.main3908.original-native-report-window.contract.v1"&&contract.repository==="TrillionniumFoundation/HeptaTorch","source-owned receiver contract");
 const limits={whole_ZIP_bytes:136846701,maximum_expanded_ZIP_total_bytes:536870912,maximum_manifest_bytes:16777216,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256,maximum_export_raw_bytes:402653184,maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,chunk_characters:16384,official_metadata_bytes:33554432,metadata_raw_part_bytes:675000,original_report_raw_part_bytes:900000,maximum_original_report_encoded_characters_per_window:3145728,maximum_receiver_metadata_encoded_characters_per_window:1048576,maximum_materialized_TAR_bytes:8589934592};
 same(contract.limits,limits,"all nineteen original receiver limits unchanged");
 need(contract.original.run_id===50541854499&&contract.original.job_id===155951286411&&contract.original.head==="70104e04014a1e7523b84389d7058629495dc709"&&contract.original.attempt===1&&contract.original.failure_step===13&&contract.artifact_id===17330789273,"exact old failed native target");
 scope(contract,["original_failure_reclassified","full_original_qualification","runtime_qualification","archived_code_executed","native_or_Torch_reexecution_permitted"]);
 pin(sourceRaw["original-complete-archive.json"],contract.original_archive_manifest,"whole original archive manifest");
 pin(sourceRaw["original-complete-export-plan.json"],contract.original_export_plan,"whole original export plan");
 pin(sourceRaw["fixed-window-plan.json"],contract.fixed_window_plan,"whole fixed three-window plan");
 const manifest=json(sourceRaw["original-complete-archive.json"],"original archive"),plan=json(sourceRaw["original-complete-export-plan.json"],"original export"),windows=json(sourceRaw["fixed-window-plan.json"],"three-window plan");
 need(manifest.schema==="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"&&manifest.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&manifest.qualification==="HOLD","preserved attempted evidence status");
 scope(manifest,["Torch_executed","application_executed","earlier_failure_conclusions_changed","runtime_qualified"]);
 need(manifest.all_original_payloads_unchanged===true&&manifest.independent_every_payload_readback===true,"original archive provenance");
 same(manifest.archive,contract.gzip,"complete original gzip identity");
 const archived=new Map();let payloadBytes=0;
 need(Array.isArray(manifest.complete_files)&&manifest.complete_files.length===3480,"all original manifest rows");
 for(const row of manifest.complete_files){safePath(row.path);need(!archived.has(row.path),"unique full original archive name");identity(row.identity,contract.limits.maximum_materialized_TAR_bytes);physical(row.physical,row.identity.bytes,"original archive");need(Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=4095&&(J.integer(row.physical.st_mode)&4095n)===BigInt(row.mode),"original mode exact");archived.set(row.path,row);payloadBytes+=row.identity.bytes;}
 need(payloadBytes===586145026&&payloadBytes===contract.complete_original_payload_bytes,"all original unselected and selected payload extents");
 need(plan.schema==="heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"&&plan.original_chunk_characters===16384&&plan.original_global_encoded_character_cap===4194304&&plan.original_raw_stream_cap===1048576&&plan.raw_part_bytes===900000,"original export caps and classification");
 need(plan.all_whole_file_bytes_retained===true&&plan.no_native_execution_in_export===true&&plan.no_qualification_promoted===true,"original export scope");
 same(plan.missing_intended_reports,["admission/wide-source/prepared/source/source.failure.json","admission/wide-source/prepared/failure.json"],"two original absent optional failure reports retained");
 const original=new Map();let totalParts=0,totalBytes=0,totalEncoded=0;const names=[];
 need(plan.complete_files.length===85,"all eighty-five complete original reports");
 for(const row of plan.complete_files){
  safePath(row.path);need(!original.has(row.path)&&archived.has(row.path),"original report appears once in complete archive");identity(row.complete_identity);same(row.complete_identity,archived.get(row.path).identity,"original file whole identity");same(row.complete_original_physical,archived.get(row.path).physical,"original physical exact integers");let at=0;
  need(Array.isArray(row.complete_parts)&&row.complete_parts.length>0,"whole report part list including empty");
  for(let i=0;i<row.complete_parts.length;i++){const p=row.complete_parts[i];identity(p.complete_identity,900000);identity(p.compressed_identity,4194304);need(p.part_index===i&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes&&p.member==="reports/"+row.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3908-call-forwarders-complete-report-part"&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"all original ordered part identities and encoded extents");at=p.end_exclusive;totalEncoded+=p.encoded_characters;totalParts++;}
  need(at===row.complete_identity.bytes,"complete original whole-file EOF");totalBytes+=at;names.push(row.path);original.set(row.path,row);
 }
 same(names,[...names].sort(),"original report plan sorted order");
 need(totalParts===114&&plan.complete_part_streams===114&&totalBytes===33665062&&plan.whole_selected_bytes===totalBytes&&totalBytes<=67108864&&totalEncoded===6714624&&totalEncoded>4194304,"original eighty-five/114/complete total and original encoded failure preserved");
 need(windows.schema==="heptatorch.main3908.original-native-report-windows.v1"&&windows.window_count===3&&windows.complete_windows.length===3,"three complete source-owned windows");
 same(windows.original_export_plan,contract.original_export_plan,"window plan original export identity");same(windows.original_archive_manifest,contract.original_archive_manifest,"window plan original manifest identity");
 same(windows.complete_union,{files:85,parts:114,raw_bytes:33665062,original_encoded_characters:6714624},"entire window union");
 let ordinal=0;
 for(let w=0;w<3;w++){const x=windows.complete_windows[w],slice=plan.complete_files.slice(ordinal,ordinal+x.files);need(x.window===w&&x.first_ordinal===ordinal&&x.last_ordinal===ordinal+x.files-1,"contiguous original window ordinals");same(x.complete_report_names,slice.map(r=>r.path),"window entire original names");need(x.parts===slice.reduce((n,r)=>n+r.complete_parts.length,0)&&x.raw_bytes===slice.reduce((n,r)=>n+r.complete_identity.bytes,0)&&x.original_encoded_characters===slice.reduce((n,r)=>n+r.complete_parts.reduce((m,p)=>m+p.encoded_characters,0),0)&&x.original_encoded_characters<=3145728,"exact original window counts");ordinal+=x.files;}
 need(ordinal===85&&windows.original_inline_global_failure_preserved===true,"all windows cover original failure bytes once");
 const official={};same(Object.keys(officialRaw).sort(),["artifacts","jobs","run"],"three complete official response objects");
 for(const name of ["run","jobs","artifacts"]){pin(officialRaw[name],input.official[name],"official receiving "+name);official[name]=json(officialRaw[name],"official receiving "+name);}
 const f=input.receiving,run=official.run;
 need(f.run_id===50547972043&&f.head==="ee663170e1e036bee5cabbeef0fc295bc97c37cd"&&f.attempt===1&&f.workflow_id===460818872,"one fixed actual receiving run");
 same(projection(run,RUN_KEYS),{id:f.run_id,head_sha:f.head,run_attempt:1,workflow_id:f.workflow_id,path:f.path,event:"push",status:"completed",conclusion:"success"},"whole official receiving run identity/outcome");
 need(run.repository.full_name===contract.repository&&run.head_branch==="hia/continuation-20261215","official receiving repository and branch");
 need(official.jobs.total_count===3&&official.jobs.jobs.length===3&&official.artifacts.total_count===3&&official.artifacts.artifacts.length===3,"complete three-job and artifact populations");
 for(let w=0;w<3;w++){const e=input.logs[w],jobs=official.jobs.jobs.filter(j=>j.id===e.job_id);need(jobs.length===1,"unique fixed window job");const j=jobs[0];need(j.name==="receive ("+w+")"&&j.run_id===f.run_id&&j.head_sha===f.head&&j.run_attempt===1&&j.status==="completed"&&j.conclusion==="success","complete window job outcome");same(j.steps.map(s=>({number:s.number,name:s.name})),input.step_order,"entire original receiving step order");need(j.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"every original job step completed successfully");const a=input.artifacts[w],found=official.artifacts.artifacts.filter(x=>x.id===a.id);need(found.length===1,"one exact output artifact per window");const v=found[0];need(v.name===a.name&&v.size_in_bytes===a.bytes&&v.digest==="sha256:"+a.sha256&&v.expired===false&&v.workflow_run.id===f.run_id&&v.workflow_run.head_sha===f.head,"full output artifact official metadata only");}
 const frozenOfficial={run:json(sourceRaw["original-run.json"],"old original run"),jobs:json(sourceRaw["original-jobs.json"],"old original jobs"),artifacts:json(sourceRaw["original-artifacts.json"],"old original artifacts")};
 return{input,contract,limits,lock,manifest,plan,windows,archived,original,frozenOfficial,proof:{status:"PASS_FIXED_ORIGINAL85_HOST_INPUTS_ONLY",checks:checks-before,source_files:17,archive_rows:3480,original_files:85,original_parts:114,original_bytes:33665062,original_encoded_characters:6714624,old_native_conclusion:"failure",receiving_run:f,compressed_streams_decoded:false,host_original_report_bodies_received:false}};
}
function inventory(ctx,window,raw,scan){
 const before=checks,w=ctx.windows.complete_windows[window],term=scan.complete_terminal.value;
 pin(raw,term.inventory,"whole emitted inventory");const inv=json(raw,"whole emitted inventory");
 need(inv.schema==="heptatorch.main3908.original-native-report-window.inventory.v1","original inventory schema");
 same(inv.original_run,ctx.contract.original,"inventory original failed run");same(inv.original_artifact,{id:ctx.contract.artifact_id,name:ctx.contract.artifact_name,...ctx.contract.zip},"inventory original artifact");
 same(inv.window,w,"entire inventory fixed window");same(inv.whole_original_export_plan,ctx.contract.original_export_plan,"inventory original export plan");same(inv.whole_original_archive_manifest,ctx.contract.original_archive_manifest,"inventory original archive manifest");same(inv.fixed_complete_window_plan,ctx.contract.fixed_window_plan,"inventory source-owned partition");
 need(inv.selected_window_complete===true&&inv.all_current_output_bytes_retained===true,"all current selected and metadata output retained");scope(inv,["original_failure_reclassified","native_reexecuted","archived_code_executed","full_native_qualification"]);
 const expectedPaths=META.concat(w.complete_report_names.map(p=>"selected/"+p)).sort();
 need(inv.complete_files.length===term.complete_file_count&&inv.complete_files.length<=256,"complete current file bound");same(inv.complete_files.map(x=>x.path),expectedPaths,"all sixteen metadata and all selected files exactly once");
 const streamMap=new Map(scan.complete_streams.map(s=>[s.member,s]));const used=new Set(["native3908-window/"+window+"/complete-inventory.json"]);let rawBytes=0,parts=0,originalEncoded=0,metadataEncoded=streamMap.get([...used][0]).encoded_characters,originals=0;
 for(let ordinal=0;ordinal<inv.complete_files.length;ordinal++){
  const r=inv.complete_files[ordinal];same(Object.keys(r).sort(),["admitted_original_report","complete_identity","complete_parts","current_extracted_or_generated_physical","ordinal","original_identity","original_path","original_physical","path"].sort(),"all original inventory file fields");
  need(r.ordinal===ordinal,"complete current file ordinal");safePath(r.path);identity(r.complete_identity);physical(r.current_extracted_or_generated_physical,r.complete_identity.bytes,"current output file");
  const selected=r.path.startsWith("selected/"),name=selected?r.path.slice(9):null,old=selected?ctx.original.get(name):null;
  need(r.admitted_original_report===selected&&r.original_path===name,"no selected original silently demoted to metadata");
  if(selected){need(w.complete_report_names.includes(name)&&old,"fixed original name in this window");same(r.complete_identity,old.complete_identity,"whole original selected identity");same(r.original_identity,old.complete_identity,"original identity retained");same(r.original_physical,old.complete_original_physical,"all historical physical integers retained");originals++;}
  else {need(r.original_identity===null&&r.original_physical===null&&META.includes(r.path),"generated metadata is never historical physical evidence");}
  let at=0;need(Array.isArray(r.complete_parts)&&r.complete_parts.length>0,"complete inventory file part list");
  if(selected)need(r.complete_parts.length===old.complete_parts.length,"original full part population");
  else need(r.complete_parts.length===Math.max(1,Math.ceil(r.complete_identity.bytes/675000)),"complete bounded raw metadata part population");
  for(let i=0;i<r.complete_parts.length;i++){
   const p=r.complete_parts[i];same(Object.keys(p).sort(),["chunk_count","compressed_identity","encoded_characters","end","index","member","raw_identity","role","start"].sort(),"all original inventory part fields");identity(p.raw_identity,selected?900000:675000);identity(p.compressed_identity,4194304);
   need(p.index===i&&p.start===at&&p.end===at+p.raw_identity.bytes&&p.end<=r.complete_identity.bytes,"whole contiguous raw part ranges");need(!used.has(p.member)&&streamMap.has(p.member),"one actual complete encoded stream per file range");const s=streamMap.get(p.member);
   same(s.complete_identity,p.raw_identity,"whole part identity bound to all original chunks");same(s.compressed_identity,p.compressed_identity,"whole compressed part identity");need(s.role===p.role&&s.chunks===p.chunk_count&&s.encoded_characters===p.encoded_characters,"all part role and encoded counts");
   if(selected){const o=old.complete_parts[i];same({part_index:p.index,start:p.start,end_exclusive:p.end,member:p.member,role:p.role,complete_identity:p.raw_identity,compressed_identity:p.compressed_identity,encoded_characters:p.encoded_characters},o,"all original report part fields unchanged");originalEncoded+=p.encoded_characters;}
   else {need(p.member==="native3908-window/"+window+"/"+r.path+".part-"+i&&p.role==="complete-original-native3908-recovery-proof-or-attempted-bytes"&&p.end===Math.min(at+675000,r.complete_identity.bytes),"exact current metadata stream range and name");metadataEncoded+=p.encoded_characters;}
   used.add(p.member);at=p.end;parts++;
  }
  need(at===r.complete_identity.bytes,"whole current file EOF");rawBytes+=at;
 }
 need(originals===w.files&&parts===term.complete_part_count&&rawBytes===inv.complete_current_raw_file_bytes&&inv.complete_current_file_count===inv.complete_files.length,"whole file and part population reconstructed");
 need(rawBytes+U.identity(raw).bytes===term.complete_raw_bytes_including_inventory&&rawBytes+U.identity(raw).bytes<=402653184,"whole raw count including inventory inside unchanged cap");
 need(originalEncoded===w.original_encoded_characters&&originalEncoded===term.complete_original_report_encoded_characters&&metadataEncoded===term.complete_receiver_encoded_characters_including_inventory&&originalEncoded<=3145728&&metadataEncoded<=1048576&&originalEncoded+metadataEncoded===term.complete_encoded_characters_including_inventory&&originalEncoded+metadataEncoded<=4194304,"all metadata and inventory encoded inside whole-window4MiB");
 need(used.size===streamMap.size&&[...streamMap.keys()].every(k=>used.has(k)),"no missing or unclaimed encoded stream");
 return{value:inv,proof:{status:"PASS_COMPLETE_ORIGINAL_WINDOW_INVENTORY_BINDINGS_ONLY",window,checks:checks-before,files:inv.complete_files.length,selected_original_files:originals,metadata_files:META.length,parts,streams:used.size,raw_bytes_including_inventory:rawBytes+U.identity(raw).bytes,encoded_characters_including_inventory:originalEncoded+metadataEncoded,all_historical_physical_integers_preserved:true,missing_original_reports:ctx.plan.missing_intended_reports,original_failure_reclassified:false}};
}
function reviewMetadata(ctx,window,path,raw,record,state){
 const before=checks;pin(raw,record.complete_identity,"complete decoded metadata "+path);const v=json(raw,"complete metadata "+path),w=ctx.windows.complete_windows[window],c=ctx.contract;
 if(path==="before-run.json"||path==="after-run.json"){same(projection(v,RUN_KEYS),projection(ctx.frozenOfficial.run,RUN_KEYS),"old failed run retained before/after");need(v.status==="completed"&&v.conclusion==="failure","old failure remains failure");}
 else if(path==="before-jobs.json"||path==="after-jobs.json")same(v,ctx.frozenOfficial.jobs,"all original jobs unchanged before/after");
 else if(path==="before-artifacts.json"||path==="after-artifacts.json")same(v,ctx.frozenOfficial.artifacts,"all original artifacts unchanged before/after");
 else if(path==="before-binding.json"||path==="after-binding.json")same(v,{run:projection(ctx.frozenOfficial.run,RUN_KEYS),complete_jobs:ctx.frozenOfficial.jobs,complete_artifacts:ctx.frozenOfficial.artifacts},"whole before/after official binding");
 else if(path==="workflow-context.json"){
  need(v.window===window,"workflow context window");const q=v.complete_context,f=ctx.input.receiving;
  same(q,{GITHUB_REPOSITORY:c.repository,GITHUB_SHA:f.head,GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_RUN_ID:String(f.run_id),GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"receive",GITHUB_WORKFLOW_REF:c.repository+"/"+f.path+"@refs/heads/hia/continuation-20261215"},"all exact current workflow context fields");
 }else if(path==="source-before.json"||path==="source-after.json"){
  same(v.complete_source_lock,{bytes:ctx.input.producer_sources["source-lock.json"].bytes,sha256:ctx.input.producer_sources["source-lock.json"].sha256},"entire original source lock");
  same(Object.keys(v.complete_sources).sort(),Object.keys(ctx.lock.files).sort(),"all sixteen source custody records");
  for(const[name,p]of Object.entries(v.complete_sources)){same(p.identity,ctx.lock.files[name],"whole source custody identity");physical(p.physical,p.identity.bytes,"source custody");}
  if(path==="source-before.json"){need(v.original_download_ZIP_controller_unchanged===true&&v.gzip_TAR_algorithms_unchanged===true&&v.exact_archive_schema_derivation===true,"producer original source derivation scope");state.source_before=v.complete_sources;}else{need(v.complete_source_bytes_unchanged===true,"source after explicit complete bytes");state.source_after=v.complete_sources;}
 }else if(path==="download.json"){same(v.complete_original_ZIP,c.zip,"whole downloaded original ZIP");need(v.original_artifact===c.artifact_id&&v.native_reexecuted===false,"download scope");}
 else if(path==="complete-selection.json"){
  same(v.window,w,"selection complete fixed window");same(Object.keys(v.complete_selected_originals).sort(),w.complete_report_names,"all selected current original names");
  for(const[name,row]of Object.entries(v.complete_selected_originals)){same(row.original_manifest_row,ctx.archived.get(name),"entire original archive row");same(row.identity,ctx.original.get(name).complete_identity,"selected complete original identity");const out=state.files.get("selected/"+name);same(row.current_extracted_physical,out.current_extracted_or_generated_physical,"current extracted physical from inventory");}
  same(v.original_archive_manifest,c.original_archive_manifest,"selection original manifest");same(v.original_export_plan,c.original_export_plan,"selection original export plan");need(v.extracted_physical_records_are_new_not_historical===true&&v.both_original_metadata_wholebytes_equal_pinned_inputs===true,"old and current physical provenance kept separate");
 }else if(path==="complete-ZIP-readback.json"){
  need(v.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&v.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&v.member_count===3&&v.public_qualification==="HOLD","whole three-member ZIP proof classification");same(v.ZIP,c.zip,"complete ZIP proof identity");
  same(Object.keys(v.complete_members).sort(),c.ZIP_members.slice().sort(),"all original three ZIP member reports");const known={"complete-archive.json":c.original_archive_manifest,"complete-export-plan.json":c.original_export_plan,"complete-evidence.tar.gz":c.gzip};
  for(const[name,p]of Object.entries(v.complete_members)){same(p.identity,known[name],"whole original ZIP member identity");need(p.complete_compressed_extent===true&&p.complete_uncompressed_extent_CRC32_and_SHA256===true,"complete ZIP member producer extent predicates");const z=p.original_ZIP_metadata;need(z.name===name&&z.expanded===p.identity.bytes&&(z.method===0||z.method===8)&&p.raw_deflate_EOF_verified===(z.method===8)&&p.stored_payload_extent_verified===(z.method===0),"original ZIP method and complete EOF report");}
  for(const k of ["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF"])need(v[k]===true,"complete ZIP producer predicate "+k);
  scope(v,["every_retained_member_rehashed_in_full","archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"]);state.zip_proof_identity=U.identity(raw);
 }
 else if(path==="complete-TAR-readback.json"){
  need(v.schema==="heptatorch.main3908.original-native-report-window.complete-tar-readback.v1"&&v.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&v.qualification==="HOLD","whole producer TAR proof classification");
  need(v.original_file_count===3480&&v.whole_payloads_read===3480&&v.complete_original_files.length===3480&&v.exact_uncompressed_tar_bytes===590919680,"whole producer original TAR population");
  same(v.original_archive_identity,c.gzip,"original TAR proof gzip identity");same(v.complete_gzip_identity,c.gzip,"whole gzip receipt identity");
  identity(v.complete_materialized_TAR_identity,8589934592);need(v.complete_materialized_TAR_identity.bytes===590919680,"actual complete materialized TAR extent");physical(v.complete_materialized_TAR_physical,590919680,"materialized original TAR");
  for(const k of ["all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","complete_selected_independent_readbacks","uncompressed_identity_bound_by_fixed_complete_gzip"])need(v[k]===true,"complete producer TAR predicate "+k);
  scope(v,["compiler_executed","native_executed","original_failure_changed","first_linker_refusal_proven","uncompressed_identity_previously_known"]);
  let at=0;
  for(let i=0;i<3480;i++){const t=v.complete_original_files[i],o=ctx.manifest.complete_files[i];need(t.path===o.path&&t.original_mode===o.mode,"whole original TAR report row order and mode");same(t.original_identity,o.identity,"whole original TAR payload identity");same(t.original_physical,o.physical,"whole original TAR physical row");need(typeof t.complete_header_hex==="string"&&/^(?:[0-9a-f]{2})+$/.test(t.complete_header_hex)&&t.complete_header_hex.length%1024===0,"complete original header/PAX report bytes");const h=t.complete_header_hex.length/2,padding=(-o.identity.bytes%512+512)%512;need(t.archive_header_offset===at&&t.payload_offset===at+h&&t.payload_bytes===o.identity.bytes&&t.alignment_bytes===padding&&t.next_offset===t.payload_offset+o.identity.bytes+padding,"entire reported TAR offset chain");at=t.next_offset;}
  need(v.complete_zero_end_and_record_padding_bytes>=1024&&at+v.complete_zero_end_and_record_padding_bytes===590919680,"complete reported original TAR end");
  same(Object.keys(v.selected_complete_originals).sort(),w.complete_report_names,"all TAR-selected names");for(const[n,p]of Object.entries(v.selected_complete_originals))same(p,ctx.original.get(n).complete_identity,"whole TAR-selected raw identity");state.tar_identity=v.complete_materialized_TAR_identity;state.tar_proof_identity=U.identity(raw);
 }else if(path==="result.json"){
  need(v.schema==="heptatorch.main3908.original-native-report-window.receipt.v1"&&v.status==="PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_WINDOW_BYTES_ONLY"&&v.window===window,"original receiving complete terminal result");
  same(v.original_run,c.original,"original failed tuple in result");same(v.complete_ZIP,c.zip,"original ZIP in result");same(v.complete_original_archive_manifest,c.original_archive_manifest,"whole original archive manifest in result");same(v.complete_original_export_plan,c.original_export_plan,"whole original export plan in result");same(v.complete_original_archive,c.gzip,"original complete gzip in result");const z=v.complete_original_ZIP_final_readback;same(Object.keys(z).sort(),["complete_EOF","identity","physical"],"whole original final ZIP readback fields");same(z.identity,c.zip,"original ZIP final identity");physical(z.physical,c.zip.bytes,"final original ZIP");need(z.complete_EOF===true,"complete final producer ZIP EOF");
  need(v.archive_roster_files===3480&&v.complete_original_payload_bytes===586145026&&v.complete_selected_file_count===w.files&&v.complete_selected_bytes===w.raw_bytes,"entire original receipt population");same(v.complete_original_window,w,"whole original window result");
  scope(v,["original_failure_reclassified","actual_ELF_stack_or_behavior_recomputed","archived_code_executed","native_reexecuted","Torch_reexecuted","full_original_qualification","runtime_qualified"]);need(v.actual_original_report_bytes_received===true,"producer explicit complete selected raw receipt");state.result=v;
 }else need(false,"unknown metadata path");
 return{path,complete_identity:record.complete_identity,checks:checks-before,all_numeric_lexemes_preserved:true};
}
function closeMetadata(ctx,window,state){
 need(state.source_before&&state.source_after&&state.result&&state.tar_identity&&state.tar_proof_identity,"all complete metadata reviews reached");
 same(state.source_before,state.source_after,"all whole source and physical records unchanged");
 same(state.result.complete_materialized_TAR,state.tar_identity,"whole result materialized TAR binding");
 same(state.result.complete_TAR_readback,state.tar_proof_identity,"result points to exact whole original TAR proof");
 return{window,complete_metadata_files:16,complete_materialized_TAR:state.tar_identity,complete_TAR_proof:state.tar_proof_identity,all_3480_original_report_rows_bound:true,original_failure_reclassified:false,host_ZIP_TAR_bytes_received:false,host_native_qualification:false};
}
return Object.freeze({prepare,inventory,reviewMetadata,closeMetadata,checks:()=>checks,metadataNames:()=>META.slice()});
}