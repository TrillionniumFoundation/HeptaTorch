function receiveF64Unknown233(input,h){
 const need=(ok,m)=>{if(!ok)throw Error(m)};
 const pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const api=JSON.parse(input.api),s=api.original_sdks,run=JSON.parse(s.run.sdk.structuredContent.content),jobs=s.jobs.sdk.structuredContent.jobs,artifacts=s.artifacts.sdk.structuredContent.artifacts,log=input.log;
 need(run.id===49520215406&&run.run_attempt===1&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","original terminal run");
 need(run.head_sha==="118b4651060630d3369852977fda26500062dd3a"&&run.path===".github/workflows/f64-view2077-original1124-unknown-v2.yml","exact published successor");
 need(jobs.length===1&&jobs[0].id===152457421206&&jobs[0].run_id===run.id&&jobs[0].status==="completed"&&jobs[0].conclusion==="success","original terminal job");
 need(jobs[0].steps.length===21,"all steps");
 for(const x of jobs[0].steps)need(x.status==="completed"&&x.conclusion===(x.number===17?"skipped":"success"),"step "+x.number);
 need(log===s.logs.sdk.structuredContent.content,"whole SDK log");
 need(pin(log).bytes===154532&&pin(log).sha256==="e69c6c889f27b572c2a5336b7155bcd1b8a69497c5690dd9152ce80b5dcc3852","whole log pin");
 const rows=[];
 for(const[index,line]of log.split("\n").entries()){
  const m=line.match(/^(\d{4}-\d\d-\d\dT[0-9:.]+Z) (\{.*\})\r?$/);if(!m)continue;
  try{rows.push({line:index+1,timestamp:m[1],text:m[2],value:h.losslessJson(m[2])});}catch{}
 }
 const all=t=>rows.filter(x=>x.value.status===t),one=t=>{const a=all(t);need(a.length===1,"one "+t);return a[0].value};
 need(one("PASS_COMPLETE_SOURCE_BOOTSTRAP").files===86,"source bootstrap");
 const staged=all("PASS_SOURCE_ONLY_STAGING");need(staged.length===2&&staged[0].value.verify_only===false&&staged[1].value.verify_only===true&&eq(staged[0].value.files,staged[1].value.files),"whole sources unchanged");
 const SOURCE="faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8",ELF="93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56";
 const formal=one("PASS_FORMAL_SOURCE_ONLY");
 need(formal.functions===2077&&formal.blocks===22721&&formal.instructions===89254&&formal.units===38&&formal.source.sha256===SOURCE&&formal.predicted_units_fully_matched===true,"formal SOURCE");
 const cold=all("PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY");need(cold.length===2,"two fresh cold");
 for(const r of cold){const v=r.value;need(v.native_bytes===7999488&&v.native_sha256===ELF&&v.source_sha256===SOURCE&&v.tool_processes===39&&v.units===38&&v.result_executable_executed===false,"cold identity");}
 const pair=one("PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY"),p=pair.original_complete_pair_result;
 need(pair.functions===2077&&pair.units_per_build===38&&pair.compile_link_processes===78&&pair.equal_complete_artifacts===120&&pair.complete_external_build_input_custody_rechecked===true,"same-run pair");
 need(pair.native.bytes===7999488&&pair.native.sha256===ELF&&pair.source.sha256===SOURCE,"pair image");
 need(p.compared_files===120&&Object.keys(p.compared_artifacts).length===120&&p.actual_artifacts_compared_byte_for_byte===true&&p.shared_artifact_inodes_rejected===true&&p.receipts_independently_bound===true,"original 120 predicates");
 const native=one("PASS_NATIVE_F64_VIEW"),physical=one("PASS_PHYSICAL_F64_VIEW"),integrated=one("PASS_ORIGINAL1124_F64_AND_EXPLICIT_WIRE111_SUCCESSORS");
 need(native.cases===1124&&native.native_sessions===1175&&native.frames===55560&&native.checks===391993&&native.failures.length===0&&native.error===null,"complete actual native");
 for(const k of["cases","native_sessions","frames","checks"])need(physical[k]===native[k]&&integrated[k]===native[k],"actual result "+k);
 const counts={original_cases:188,empty_cases:841,wide_cases:20,offset_cases:75,alias_chains:3,protocol_controls:19,allocation_families:3,owner_controls:44,protocol_refusals:17,protocol_view_successors:2,owner_reads:30198,mapping_reads:10,actual_Torch_acceptances:852,actual_Torch_geometry_errors:272,rank_capacity:4};
 for(const[k,v]of Object.entries(counts))need(physical[k]===v&&integrated[k]===v,"denominator "+k);
 for(const k of["all84_live_descriptor_words_checked","all8_live_owner_table_inventories_checked","raw_metadata13_preserved","original_root_Storage_Version_lifetime_checked","public_root_release_and_nonempty_child_recreation_checked","strict_reference_qualified","original_eleven_provenance_checks_recomputed","complete_raw_physical_replay","all_inputs_unchanged","no_AD_only"])need(physical[k]===true,"physical predicate "+k);
 need(physical.known_native_capacity_gaps.length===0&&physical.actual_allocation_refusals===3&&physical.identical_request_recoveries===3&&physical.recovered_aliases_per_family===256,"allocation recovery");
 for(const k of["actual_current_source_and_double_cold","complete_raw_physical_reader_passed","strict_original_eleven_checks"])need(integrated[k]===true,"integrated predicate "+k);
 need(integrated.source.sha256===SOURCE&&integrated.elf.sha256===ELF&&integrated.elf.bytes===7999488&&physical.source_sha256===SOURCE&&physical.native_sha256===ELF,"same actual image");
 need(integrated.actual_build_report.sha256===physical.actual_build_sha256&&integrated.reference_sha256===physical.reference_sha256&&integrated.families_reference_sha256===physical.families_reference_sha256,"whole report/reference pins");
 need(integrated.explicit_Half_BF16_successors.length===2,"two capability successors");
 for(const[dtype,r]of [[5,integrated.explicit_Half_BF16_successors[0]],[6,integrated.explicit_Half_BF16_successors[1]]]){
  need(r.dtype===dtype&&r.actual_status===0&&r.historical_status===7&&r.complete_metadata_fields===15,"explicit successor");
  for(const k of["all84_live_descriptor_words_checked","all8_live_owner_tables_checked","fresh_Tensor_shared_Storage_shared_Version","last_view_releases_original_family","no_new_Torch_case_claimed","original_request_unchanged","original_root_retained_after_public_release"])need(r[k]===true,"successor predicate "+k);
 }
 need(integrated.historical_qualification_transferred===false&&integrated.original35_groups_executed_here===false&&integrated.full_pytorch_rewrite_complete===false&&integrated.full_project_status==="HOLD","scope boundary");
 const archives=all("EVIDENCE_ARCHIVED");need(archives.length===2,"both archives");
 for(const a of archives)need(a.value.missing_inputs.length===0&&a.value.qualification==="transport-only","archive receipt");
 need(artifacts.length===2,"artifact population");
 for(const[id,size,sha]of [[16874470455,789068457,"d59f5527aac4bf049a48f73ab419407cc6bbc2f0e2a30b6c2e3c163915b17c4d"],[16874301188,11001042,"5c50156f01862041ebd5cd44159c202f1f4e9d175e14773057db78c7756dd391"]]){
  const a=artifacts.find(x=>x.id===id);need(a&&a.size_in_bytes===size&&a.digest==="sha256:"+sha&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"artifact exact metadata");
  need(log.includes("Artifact ID "+id)&&log.includes("Final size is "+size+" bytes. Artifact ID is "+id),"original complete upload");
 }
 return {schema:"heptatorch.f64-original1124-unknown-v2.original-log-reception.v1",status:"PASS_EXACT_ORIGINAL_RUN_JOB_AND_COMPLETE_LOG",run_id:run.id,job_id:jobs[0].id,attempt:1,head:run.head_sha,workflow:run.path,original_run:pin(s.run.sdk.structuredContent.content),original_log:pin(log),
 original_JSON_rows:rows.map(r=>({line:r.line,timestamp:r.timestamp,identity:pin(r.text),status:r.value.status??null,schema:r.value.schema??null})),
 source:formal,cold:cold.map(x=>x.value),pair,native,physical,integrated,archive_receipts:archives.map(x=>x.value),artifacts,
 boundaries:{source_count:2077,no_AD_only:true,rank_capacity:4,historical_qualification_transferred:false,original35_executed:false,local_product_reexecution:false,local_native_physical_main:false,artifact_body_verification:"separate compact transport; primary download UNKNOWN preserved"}};
}