function reviewMain3908Original48Metadata(input,U,parseJSON){
 const checks=[],need=(ok,why)=>{if(!ok)throw Error("new3908 metadata: "+why);checks.push(why);};
 function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
 const eq=(a,b)=>canonical(a)===canonical(b),parse=s=>parseJSON(s).value;
 const raw=input.complete_original_files,official=input.complete_official,files=input.complete_file_roster,byPath=new Map(files.map(f=>[f.path,f]));
 need(files.length===22&&byPath.size===22&&eq(Object.keys(raw).sort(),files.map(f=>f.path).sort()),"exact complete22 metadata bodies");
 for(const f of files)need(eq(U.identity(raw[f.path]),f.complete_original_identity),"whole received file "+f.path);
 for(const [key,value] of Object.entries(official))need(eq(U.identity(value),input.complete_official_identities[key]),"whole official "+key);
 const run=parse(official.run),jobs=parse(official.jobs),artifacts=parse(official.artifacts),C=parse(input.complete_receiver_contract),lock=parse(input.complete_source_lock);
 need(run.id===50549696293&&run.head_sha==="0e140413a32c4e7b28e2caa855d0f230ba1db8c5"&&run.run_attempt===1&&run.workflow_id===460830386&&run.status==="completed"&&run.conclusion==="success"&&run.event==="push"&&run.path===".github/workflows/hia-main3908-original48-report-metadata-receive.yml","exact terminal current metadata run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"whole current job population");
 const job=jobs.jobs[0];need(job.id===155975780674&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","exact terminal metadata job");
 need(eq(job.steps.map(s=>s.number),[1,2,3,4,5,6,12,13])&&job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all eight current actual steps");
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole current artifact population");
 const art=artifacts.artifacts[0];need(art.id===17334048509&&art.name==="hia-main3908-original48-report-metadata-50549696293-1"&&art.size_in_bytes===174960234&&art.digest==="sha256:3690621f29ef9d8dfbe0e4b480982c3853e7d36203fe521b05f7a985d67feceb"&&art.expired===false&&art.workflow_run.id===run.id&&art.workflow_run.head_sha===run.head_sha,"fixed current metadata artifact identity");
 const sourceBefore=parse(raw["source-before.json"]),sourceAfter=parse(raw["source-after.json"]),context=parse(raw["workflow-context.json"]);
 need(eq(sourceBefore.complete_sources,sourceAfter.complete_sources)&&sourceBefore.original_helpers_unchanged===true&&sourceAfter.complete_source_bytes_unchanged===true,"entire actual before/after source physical custody");
 need(eq(sourceBefore.complete_source_lock,U.identity(input.complete_source_lock))&&eq(sourceAfter.complete_source_lock,sourceBefore.complete_source_lock),"actual entire source lock identity");
 need(eq(Object.keys(sourceBefore.complete_sources).sort(),Object.keys(lock.files).sort())&&Object.keys(lock.files).length===11,"all eleven fixed receiver inputs");
 for(const [name,pin] of Object.entries(lock.files))need(eq(U.identity(input.complete_receiver_sources[name]),pin)&&eq(sourceBefore.complete_sources[name].identity,pin),"complete actual source bytes "+name);
 need(context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch"&&context.GITHUB_SHA===run.head_sha&&context.GITHUB_RUN_ID===String(run.id)&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_JOB==="receive"&&context.GITHUB_REF==="refs/heads/hia/continuation-20261215"&&context.GITHUB_WORKFLOW_REF==="TrillionniumFoundation/HeptaTorch/.github/workflows/hia-main3908-original48-report-metadata-receive.yml@refs/heads/hia/continuation-20261215","complete actual current official context");
 for(const name of ["run","jobs","artifacts"])need(raw["before-"+name+".json"]===raw["after-"+name+".json"]&&raw["before-"+name+".json"]===input.complete_receiver_sources["original-"+name+".json"],"complete immutable original official "+name);
 need(raw["before-binding.json"]===raw["after-binding.json"],"complete original official binding unchanged");
 const oldRun=parse(raw["before-run.json"]),oldJobs=parse(raw["before-jobs.json"]),oldArts=parse(raw["before-artifacts.json"]),binding=parse(raw["before-binding.json"]);
 need(oldRun.id===C.original.run_id&&oldRun.head_sha===C.original.head&&oldRun.run_attempt===1&&oldRun.workflow_id===C.original.workflow_id&&oldRun.status==="completed"&&oldRun.conclusion==="success","exact original successful producer");
 need(oldJobs.total_count===1&&oldJobs.jobs.length===1&&oldJobs.jobs[0].id===C.original.job_id&&eq(oldJobs.jobs[0].steps.map(s=>s.number),C.original.complete_step_numbers)&&oldJobs.jobs[0].steps.every(s=>s.status==="completed"&&s.conclusion===(s.number===18?"skipped":"success")),"all complete original producer steps including skipped18");
 need(eq(binding.complete_jobs,oldJobs)&&eq(binding.complete_artifacts,oldArts)&&binding.run.id===oldRun.id&&binding.run.conclusion==="success","entire original binding joins actual original official rows");
 need(oldArts.total_count===1&&oldArts.artifacts.length===1&&oldArts.artifacts[0].id===C.artifact_id&&oldArts.artifacts[0].size_in_bytes===C.zip.bytes&&oldArts.artifacts[0].digest==="sha256:"+C.zip.sha256,"original whole artifact identity");
 const result=parse(raw["result.json"]),manifestParsed=parseJSON(raw["original-complete-archive.json"]),manifest=manifestParsed.value,plan=parse(raw["original-complete-export-plan.json"]),collection=parse(raw["original-complete-window-collection.json"]),attempt=parse(raw["original-original-inline-attempt.json"]),zip=parse(raw["complete-ZIP-readback.json"]);
 need(result.status==="PASS_COMPLETE_ORIGINAL_ZIP_AND_REPORT_METADATA_ONLY"&&result.schema==="heptatorch.main3908.original48.complete-report-metadata-receipt.v1","actual metadata-only result schema");
 for(const key of ["original_failure_reclassified","actual_TAR_payload_reports_received","actual_application_case_files_received","actual_ELF_stack_or_behavior_recomputed","archived_code_executed","native_reexecuted","Torch_reexecuted","full_original_qualification","runtime_qualified"])need(result[key]===false,"actual receipt boundary "+key);
 need(eq(result.complete_ZIP,C.zip)&&eq(result.complete_original_archive,C.original_gzip)&&eq(manifest.archive,C.original_gzip),"whole original ZIP and gzip identities");
 need(eq(result.complete_original_archive_manifest,U.identity(raw["original-complete-archive.json"]))&&eq(result.complete_original_export_plan,U.identity(raw["original-complete-export-plan.json"])),"whole manifest and report-plan identities");
 need(result.complete_original_ZIP_final_readback.complete_EOF===true&&eq(result.complete_original_ZIP_final_readback.identity,C.zip),"actual CI reread whole ZIP through EOF");
 need(zip.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&zip.member_count===11&&zip.complete_ZIP_received===true&&eq(zip.ZIP,C.zip)&&eq(Object.keys(zip.complete_members).sort(),C.ZIP_members.slice().sort()),"complete original11-member ZIP receipt");
 need(zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.archived_code_executed===false&&zip.native_executed===false,"actual CI whole ZIP receipt preserves exact scope");
 const metadataNames=Object.keys(C.metadata_members),metadataRows=[];
 for(const name of metadataNames){const saved="original-"+name.replaceAll("/","__");need(typeof raw[saved]==="string"&&U.identity(raw[saved]).bytes<=C.metadata_members[name],"complete selected metadata bound "+name);need(eq(zip.complete_members[name].identity,U.identity(raw[saved])),"selected metadata agrees with original whole ZIP member "+name);metadataRows.push({name,identity:U.identity(raw[saved])});}
 need(eq(zip.complete_members["complete-evidence.tar.gz"].identity,C.original_gzip),"complete original gzip wrapper identity declared by original ZIP readback");
 for(const win of C.original_window_logs)need(eq(zip.complete_members[win.path].identity,win.identity),"complete original native window identity "+win.window);
 need(result.complete_selected_file_count===8&&result.complete_selected_bytes===metadataRows.reduce((n,r)=>n+r.identity.bytes,0),"all eight selected original metadata bodies");
 need(eq(result.complete_original_window_metadata.complete_original_metadata,metadataRows),"whole original metadata list exactly retained");
 need(manifest.schema==="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1"&&manifest.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&manifest.independent_every_payload_readback===true&&manifest.all_original_payloads_unchanged===true&&manifest.earlier_failure_conclusions_changed===false&&manifest.runtime_qualified===false,"whole original manifest and producer-side complete readback scope");
 const names=new Map(),physicalKeys="st_ctime_ns,st_dev,st_ino,st_mode,st_mtime_ns,st_nlink,st_size";let tarBytes=0;
 const integer=x=>Number.isSafeInteger(x)&&x>=0||x&&typeof x==="object"&&Object.keys(x).join(",")==="exact_integer"&&/^(?:0|[1-9][0-9]*)$/.test(x.exact_integer);
 for(let i=0;i<manifest.complete_files.length;i++){
  const row=manifest.complete_files[i];need(typeof row.path==="string"&&row.path&&row.path.split("/").every(s=>s&&s!=="."&&s!=="..")&&!row.path.includes("\\")&&!row.path.includes("\0")&&!names.has(row.path),"unique safe entire manifest member "+i);
  need(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&/^[0-9a-f]{64}$/.test(row.identity.sha256)&&Object.keys(row.identity).sort().join(",")==="bytes,sha256","complete manifest whole identity "+i);
  need(Object.keys(row.physical).sort().join(",")===physicalKeys&&Object.values(row.physical).every(integer)&&row.physical.st_size===row.identity.bytes&&row.physical.st_nlink===1&&(row.physical.st_mode&61440)===32768&&row.mode===(row.physical.st_mode&4095),"lossless complete original seven-field physical "+i);
  names.set(row.path,row);tarBytes+=row.identity.bytes;
 }
 need(names.size===4467&&result.archive_roster_files===4467&&tarBytes===784003268&&tarBytes===result.original_TAR_payload_bytes_declared,"complete original4467 member census");

 need(plan.schema==="heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"&&plan.qualification==="TRANSPORT_ONLY"&&plan.raw_part_bytes===900000&&plan.original_raw_stream_cap===1048576&&plan.original_global_encoded_character_cap===4194304&&plan.original_chunk_characters===16384&&plan.all_whole_file_bytes_retained===true&&plan.no_qualification_promoted===true,"original complete native report plan with unchanged limits");
 const nativeNames=new Set(),flat=[];let nativeBytes=0,encoded=0;
 for(let fi=0;fi<plan.complete_files.length;fi++){
  const f=plan.complete_files[fi],original=names.get(f.path);
  need(original&&!nativeNames.has(f.path)&&eq(f.complete_identity,original.identity)&&eq(f.complete_original_physical,original.physical),"complete native report against full manifest "+fi);nativeNames.add(f.path);
  let offset=0;need(f.complete_parts.length>0,"at least one original native report part "+fi);
  for(let i=0;i<f.complete_parts.length;i++){
   const p=f.complete_parts[i];need(p.part_index===i&&p.start===offset&&p.end_exclusive===offset+p.complete_identity.bytes&&p.complete_identity.bytes<=900000&&p.member==="reports/"+f.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3908-call-forwarders-complete-report-part","full original part interval/name/role "+fi+"/"+i);
   need(Number.isSafeInteger(p.encoded_characters)&&p.encoded_characters>0&&Number.isSafeInteger(p.compressed_identity.bytes)&&p.compressed_identity.bytes>0&&/^[0-9a-f]{64}$/.test(p.compressed_identity.sha256),"original compressed part census "+fi+"/"+i);
   flat.push({ordinal:flat.length,file_index:fi,complete_part:p});offset=p.end_exclusive;encoded+=p.encoded_characters;
  }
  need(offset===f.complete_identity.bytes&&offset<=16777216,"whole original native report EOF and old16MiB bound "+fi);nativeBytes+=offset;
 }
 need(nativeNames.size===85&&flat.length===114&&nativeBytes===33653863&&encoded===6714876&&nativeBytes===plan.whole_selected_bytes&&flat.length===plan.complete_part_streams,"entire actual native report plan census");
 need(result.proposed_report_files===85&&result.proposed_report_parts===114&&result.proposed_report_raw_bytes===nativeBytes&&result.proposed_report_encoded_characters_without_plan===encoded,"actual metadata receipt and native plan agree");
 const projected=plan.complete_files.map(f=>({identity:f.complete_identity,path:f.path,physical:f.complete_original_physical}));
 need(eq(projected,collection.complete_original_files)&&eq(projected,result.complete_original_window_metadata.complete_original_native_files),"all85 complete native metadata rows across three original reports");
 need(collection.schema==="heptatorch.main3908.original48.complete-window-collection.v1"&&collection.status==="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS"&&collection.window_count===2&&collection.complete_windows.length===2&&collection.all_original_parts_covered_once===true&&collection.all_window_metadata_counted===true&&collection.all_application_bytes_in_complete_TAR===true&&collection.host_received_complete_reports===false&&collection.runtime_qualified===false,"entire original native-only window collection scope");
 need(eq(collection.complete_original_archive_report,U.identity(raw["original-complete-archive.json"]))&&eq(collection.original_complete_plan,U.identity(raw["original-complete-export-plan.json"]))&&eq(collection.preserved_original_inline_attempt,U.identity(raw["original-original-inline-attempt.json"]))&&eq(U.identity(raw["original-complete-window-collection.json"]),C.original_collection),"whole original metadata cross-bindings");
 need(collection.original_global_encoded_characters===6732888&&collection.original_global_encoded_cap===4194304&&collection.original_global_predicate_passed===false&&collection.original_global_refusal_preserved===true&&collection.original_failure_reclassified===false,"original native global inline refusal preserved");
 need(attempt.outcome==="FAIL"&&attempt.exception_type==="ValueError"&&attempt.exception_message==="unchanged complete global inline encoded cap; full archive remains"&&attempt.original_function_unchanged===true&&attempt.original_failure_reclassified===false&&attempt.original_global_encoded_cap===4194304&&typeof attempt.complete_traceback==="string"&&attempt.complete_traceback.includes("total_encoded <= MAX_ENCODED"),"complete original inline failure remains a failure");
 need(eq(attempt.complete_stdout,U.identity(raw["original-original-inline.stdout"]))&&eq(attempt.complete_stderr,U.identity(raw["original-original-inline.stderr"]))&&raw["original-original-inline.stdout"]===""&&raw["original-original-inline.stderr"]==="","both original empty streams retained through one complete zlib stream each");
 let ordinal=0;const windowSummaries=[];
 for(let w=0;w<2;w++){
  const j=parse(raw["original-windows__window-"+String(w).padStart(4,"0")+"-index.json"]),cw=collection.complete_windows[w],wp=C.original_window_logs[w];
  need(j.window===w&&j.windows===2&&cw.window===w&&eq(cw.identity,wp.identity)&&cw.path===wp.path&&eq(cw.index_identity,U.identity(raw["original-windows__window-"+String(w).padStart(4,"0")+"-index.json"])),"complete native window and exact original metadata "+w);
  need(j.schema==="heptatorch.main3908.original48.complete-report-window.v1"&&j.original_selected_file_count===85&&j.original_part_stream_count===114&&j.original_whole_selected_bytes===nativeBytes&&j.original_global_encoded_characters===6732888&&j.original_global_encoded_predicate_passed===false&&j.application_bytes_remain_in_original_complete_TAR===true&&j.host_received_complete_reports===false,"original native window scope and complete counts "+w);
  need(eq(j.original_complete_plan,collection.original_complete_plan)&&eq(j.complete_original_archive_report,collection.complete_original_archive_report)&&eq(j.preserved_original_inline_attempt,collection.preserved_original_inline_attempt),"whole window metadata inputs "+w);
  need(eq(j.unchanged_original_limits,C.original_report_limits)&&eq(j.explicit_window_limits,C.original_window_limits)&&eq(j.data_stream_ordinals,cw.data_stream_ordinals)&&j.complete_streams.length===j.data_stream_ordinals.length,"original window limits and complete ordinal census "+w);
  for(const row of j.complete_streams){need(row.ordinal===ordinal&&eq(row,flat[ordinal]),"complete ordered native part in exactly one window "+ordinal);ordinal++;}
  const eof=cw.complete_EOF;need(eof.window===w&&eof.windows===2&&eof.status==="COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF"&&eof.encoded_cap===4194304&&eof.encoded_characters<=4194304&&eof.streams===j.complete_streams.length+2&&eof.all_indices_counted===true&&eq(eof.data_stream_ordinals,j.data_stream_ordinals)&&eq(eof.complete_window_index,cw.index_identity),"full original window EOF budget declaration "+w);
  windowSummaries.push({window:w,original_log:wp.identity,index:cw.index_identity,native_part_count:j.complete_streams.length,reported_encoded_including_indices:eof.encoded_characters,complete_original_window_log_received_here:false});
 }
 need(ordinal===flat.length,"all114 native parts exactly once in two original windows");
 const app=manifest.complete_files.filter(r=>r.path.startsWith("applications/step16x2/")),groups={};
 for(const r of app){const key=r.path.slice("applications/step16x2/".length).split("/")[0];groups[key]??={declared_bytes:0,files:0};groups[key].declared_bytes+=r.identity.bytes;groups[key].files++;}
 need(app.length===986&&app.reduce((n,r)=>n+r.identity.bytes,0)===197809200&&eq(groups,result.application_manifest_groups)&&result.application_manifest_count===986,"all986 application original entries and exact full metadata grouping");
 const caseNames=["frames.json","report.json","requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json"],cases={},caseRows=[];
 for(const r of app){const hit=/^(applications\/step16x2\/(?:[ab]\/(?:f32step16|f64step16)|original-adam16\/[ab])\/observed\/native\/[0-9]{2})\/([^/]+)$/.exec(r.path);if(hit){(cases[hit[1]]??=[]).push(r);caseRows.push(r);}}
 const expectedCases=[];for(const side of ["a","b"])for(const profile of ["f32step16","f64step16","original-adam16"])for(let c=0;c<16;c++)expectedCases.push("applications/step16x2/"+(profile==="original-adam16"?profile+"/"+side:side+"/"+profile)+"/observed/native/"+String(c).padStart(2,"0"));
 need(eq(Object.keys(cases).sort(),expectedCases.sort()),"all exact96 actual case directories in full manifest");
 for(const [path,rows] of Object.entries(cases))need(eq(rows.map(r=>r.path.split("/").pop()).sort(),caseNames),"all seven complete original case members "+path);
 need(caseRows.length===672&&caseRows.reduce((n,r)=>n+r.identity.bytes,0)===58477200,"complete declared96x7 case population");
 const union=manifest.complete_files.filter(r=>nativeNames.has(r.path)||r.path.startsWith("applications/step16x2/")),large=union.filter(r=>r.identity.bytes>16777216);
 need(union.length===1071&&union.reduce((n,r)=>n+r.identity.bytes,0)===231463063&&large.length===2,"whole required native/application union with exact two old16MiB blockers");
 need(large[0].path==="applications/step16x2/historical-reference/f64step16/restored/complete-originals.json"&&large[0].identity.bytes===16940568&&large[0].identity.sha256==="6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b"&&large[1].path==="applications/step16x2/image-admission/report.json"&&large[1].identity.bytes===25578109&&large[1].identity.sha256==="8b7f45123d8bd60a2c2d2cb6e5879b7dbf7f0856fb34504d437c8c086aba9453","exact entire identities of both oversized metadata members");
 return {schema:"heptatorch.main3908.original48.complete-hosted-metadata-review.v1",status:"PASS_COMPLETE_TWENTYTWO_METADATA_AND_FULL_MANIFEST_ONLY",
 checks:checks.length,complete_checks:checks,metadata_run:run.id,metadata_job:job.id,original_run:oldRun.id,original_job:oldJobs.jobs[0].id,original_artifact:C.artifact_id,complete_original_ZIP:C.zip,complete_original_gzip:C.original_gzip,
 complete_metadata_files:files.map(f=>({path:f.path,identity:f.complete_original_identity,whole_blob:f.whole_original_UTF8_blob})),
 manifest_identity:U.identity(raw["original-complete-archive.json"]),manifest_JSON_stats:manifestParsed.stats,complete_manifest_files:4467,complete_manifest_payload_bytes:tarBytes,
 native_plan:{files:85,parts:114,raw_bytes:nativeBytes,encoded_without_plan:encoded,original_global_encoded_characters:6732888,original_global_predicate_passed:false,complete_two_window_metadata:windowSummaries},
 complete_application_manifest_groups:groups,application_files:986,application_declared_bytes:197809200,exact_case_directories:96,exact_case_files:672,case_declared_bytes:58477200,
 complete_case_directory_roster:Object.keys(cases).sort().map(path=>({path,complete_members:cases[path]})),
 required_union_files:1071,required_union_declared_bytes:231463063,complete_required_union_manifest_rows:union,
 old16MiB_whole_file_gate_satisfied:false,complete_fixed_oversized_members:large,oversized_members_received:false,
 original_inline_refusal_preserved:true,complete_original_metadata_received:true,whole_ZIP_received_in_this_host:false,TAR_payload_decoded_in_this_host:false,
 any_native_or_application_body_received_here:false,actual_native_or_Torch_executed:false,archived_code_executed:false,numeric_qualification:false,source_or_runtime_qualification_transferred:false,
 next_step:"Separately named fixed whole-identity streaming profile; original16MiB refusal stays false, every675k part and whole hash/EOF independently bound. No231MB aggregate allocation."};
}
