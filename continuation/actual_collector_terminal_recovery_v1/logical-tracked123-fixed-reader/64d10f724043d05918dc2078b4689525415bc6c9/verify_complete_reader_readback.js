function verifyOriginal123ReaderReadback(H, D, Source18, Source40, Full, Budget) {
 const checks=[]; const need=(label,ok,details={})=>{if(!ok)throw Error(label);checks.push({label,status:"PASS",details});};
 const eq=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const M=D.manifest;
 need("fixed-original-source-run-job-head",M.source_run_id===51446512745&&M.source_job_id===158976921256&&M.source_head==="3223a65c25a477a7e7369b398bdb614fba6d974b");
 need("fixed-successful-reader-manifest",M.status==="PASS_WHOLE_FIXED_ARCHIVE_TWO_ORIGINAL_REPORTS_AND_ALL_IMMUTABLE_PARTS"&&eq(H.identity(D.raw),D.identity));
 need("fixed-whole-archive",M.archive_identity.bytes===24123176&&M.archive_identity.sha256==="c59c2f3d8a76253bf3dd87ea8168cdf358809d8999be132f77d3fc39035a5334"&&M.artifact.id===17709869160);
 need("one-archive-session",M.API_requests===1&&M.storage_requests===1&&M.retries===0);
 need("eleven-immutable-part-writes-and-whole-readbacks",M.blob_POSTs===11&&M.blob_GETs===11&&M.blob_part_count===11&&M.all_parts_complete_GET_verified===true&&M.immutable_blob_only===true);
 for(const k of ["actual_native","actual_Torch","numerical_qualification","original_reports_JSON_reserialized","old_archives_or_logs_reopened","refs_or_trees_or_commits_written"])need("reader-forbidden-"+k,M[k]===false);
 need("forty-source-controls-before-archive",M.reader_SOURCE.total_control_count===40&&M.reader_SOURCE.all_source_controls_before_archive_API===true&&M.reader_SOURCE.complete_original_UTF8_report_bytes===true&&M.reader_SOURCE.source_report_JSON_reserialized===false);
 need("original18-whole-raw-report",M.reader_SOURCE.original18.utf8===Source18.raw&&eq(H.identity(Source18.raw),M.reader_SOURCE.original18.identity));
 need("combined40-whole-raw-report",M.reader_SOURCE.combined40.utf8===Source40.raw&&eq(H.identity(Source40.raw),M.reader_SOURCE.combined40.identity));
 const A=Source18.object,C=Source40.object;
 need("eighteen-original-offline-controls",A.status==="PASS_18_OFFLINE_READER_SOURCE_CONTROLS"&&A.checks.length===18&&new Set(A.checks.map(r=>r.name)).size===18&&A.checks.every(r=>r.status==="PASS"));
 need("twenty-two-new-offline-controls",C.status==="PASS_18_PLUS_22_OFFLINE_READER_SOURCE_CONTROLS"&&C.total_control_count===40&&C.original18_count===18&&C.new_control_count===22&&C.checks.length===22&&new Set(C.checks.map(r=>r.name)).size===22&&C.checks.every(r=>r.status==="PASS"));
 need("all-original-control-names-and-whole-report-identity",same(C.original18_names,A.checks.map(r=>r.name))&&eq(C.original18.identity,H.identity(Source18.raw))&&C.original18.complete_EOF===true);
 for(const [name,R]of [["original18",A],["combined40",C]]){
  need(name+"-actual-CPython",R.actual_CPython===true);
  for(const key of ["actual_native","actual_Torch","actual_archive_session","actual_network"])need(name+"-offline-"+key,R[key]===false);
  need(name+"-zero-archive-requests",R.API_requests===0&&R.storage_requests===0&&R.production_artifact_bytes_read===0);
 }
 need("two-full-original-reports",Full.length===2&&M.reports.length===2&&same(Full.map(r=>r.role),["main","tracked"]));
 let total=0,partCount=0;
 for(const R of Full){
  const original=M.reports.find(x=>x.role===R.role);
  need(R.role+"-whole-identity",eq(H.identity(R.raw),original.identity)&&eq(R.identity,original.identity)&&R.member===original.member,{identity:R.identity});
  need(R.role+"-whole-original-byte-scope",R.original_raw_not_JSON_reserialized===true&&R.whole_original_bytes_read_by_root===true);
  need(R.role+"-every-part-root-complete-GET",R.complete_parts.length===original.part_count&&R.complete_parts.every(p=>p.complete_root_GET===true));
  let off=0;for(let i=0;i<R.complete_parts.length;i++){const p=R.complete_parts[i];need(R.role+"-part-"+i,p.ordinal===i&&p.offset===off&&p.pin.bytes>0&&p.pin.bytes<=400000);off+=p.pin.bytes;partCount++;}
  need(R.role+"-complete-byte-offset-closure",off===R.identity.bytes);total+=off;
 }
 need("all-4162100-original-bytes",total===4162100&&M.original_report_bytes===4162100&&partCount===11);
 need("closed-session-budget",Budget.status==="CLOSED_SUCCESS_ONE_ARCHIVE_SESSION_BOTH_ORIGINAL_REPORTS_WHOLE_READ"&&Budget.artifact_API_GETs===1&&Budget.artifact_storage_GETs===1&&Budget.root_original_part_GETs===11&&Budget.root_new_log_GETs===1&&Budget.retrigger_permitted===false&&Budget.archive_retry_permitted===false);
 return {schema:"heptatorch.actual127.root-reader-readback-review.v1",status:"PASS_READER_SOURCE40_AND_COMPLETE_ORIGINAL123_REPORT_RECONSTRUCTION",check_count:checks.length,checks,whole_original_report_bytes:total,whole_original_part_reads:partCount,reader_SOURCE_controls:40,full_original_reports_strict_JSON_parsed_separately:true,original123_complete_semantic_readmission_performed_by_this_verifier:false,actual_native:false,actual_Torch:false,native_qualification_granted:false,full_PyTorch_qualification:false};
}
