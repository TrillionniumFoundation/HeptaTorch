function createDptrMetadataSourceAndZipReview(S,U,fixed) {
  "use strict";
  function sources(values,bytes,admission,raws) {
    const before=values["source-before.json"],after=values["source-after.json"],lock=admission.source_lock;
    S.keys(before,["complete_sources","complete_source_lock","original_helpers_unchanged"],"whole actual source-before receipt");
    S.keys(after,["complete_sources","complete_source_lock","complete_source_bytes_unchanged"],"whole actual source-after receipt");
    S.same(before.complete_source_lock,U.identity(raws["producer/source-lock.json"]),"whole current source-lock identity before");
    S.same(after.complete_source_lock,before.complete_source_lock,"same source-lock identity after");
    S.need(before.original_helpers_unchanged===true&&after.complete_source_bytes_unchanged===true,"original actual source custody booleans");
    S.same(after.complete_sources,before.complete_sources,"all original before/after source values and seven physical integers");
    S.keys(before.complete_sources,Object.keys(lock.files),"all eleven exact current source inputs");
    for(const[name,pin]of Object.entries(lock.files)) {
      const row=before.complete_sources[name];S.keys(row,["identity","physical"],"whole source row "+name);
      S.same(row.identity,pin,"source row equals original complete locked bytes "+name);
      S.physical(row.physical,pin.bytes,"current independent source physical "+name,true);
    }
    S.same(values["workflow-context.json"],{GITHUB_REPOSITORY:fixed.repository,GITHUB_SHA:fixed.metadata_run.head,GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_RUN_ID:String(fixed.metadata_run.run_id),GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"receive",GITHUB_WORKFLOW_REF:fixed.repository+"/"+fixed.metadata_run.path+"@refs/heads/hia/continuation-20261215"},"all seven original workflow-context fields");
    const runKeys=["id","head_sha","run_attempt","workflow_id","path","event","status","conclusion"];
    const expectedBinding={run:Object.fromEntries(runKeys.map(k=>[k,admission.original_official.run[k]])),complete_jobs:admission.original_official.jobs,complete_artifacts:admission.original_official.artifacts};
    for(const label of ["before","after"]) {
      for(const kind of ["run","jobs","artifacts"]) {
        S.whole(bytes[label+"-"+kind+".json"],U.identity(raws["producer/original-"+kind+".json"]),"complete actual "+label+" original official "+kind+" bytes");
        S.same(values[label+"-"+kind+".json"],admission.original_official[kind],"every original official "+kind+" field "+label);
      }
      S.same(values[label+"-binding.json"],expectedBinding,"entire original official binding "+label);
    }
    S.same(values["before-binding.json"],values["after-binding.json"],"full original official provenance remained identical");
    S.same(values["download.json"],{complete_original_ZIP:admission.contract.zip,original_artifact:admission.contract.artifact_id,native_reexecuted:false},"whole original ZIP download metadata");
    return {current_source_inputs:11,original_official_document_copies:6,complete_before_after_bindings:2,workflow_context_fields:7,all_seven_physical_integer_lexemes_preserved:true,source_bytes_bound_to_frozen_producer:true,actual_source_code_executed_by_host:false};
  }
  function zip(report,known,contract) {
    S.keys(report,["schema","status","ZIP","member_count","geometry","complete_members","complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full","archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred","public_qualification"],"entire original ZIP verification report");
    S.need(report.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&report.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&report.member_count===11&&report.public_qualification==="HOLD","original complete ZIP report schema and scope");
    S.same(report.ZIP,contract.zip,"whole fixed original ZIP identity");
    for(const k of ["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF"])S.need(report[k]===true,"original ZIP report "+k);
    for(const k of ["every_retained_member_rehashed_in_full","archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])S.need(report[k]===false,"original ZIP report "+k+" unchanged false");
    S.keys(report.complete_members,contract.ZIP_members,"all eleven original ZIP member reports");
    const g=report.geometry;
    S.keys(g,["bytes","entries","central_offset","central_bytes","central_end","final_end_record","final_comment_bytes","all_physical_ZIP_bytes_accounted_for"],"whole original ZIP physical geometry");
    for(const k of ["bytes","entries","central_offset","central_bytes","central_end","final_end_record","final_comment_bytes"])S.integer(g[k],0,contract.zip.bytes,"original ZIP geometry "+k);
    S.need(g.bytes===contract.zip.bytes&&g.entries===11&&g.central_offset+g.central_bytes===g.central_end&&g.final_end_record+22+g.final_comment_bytes===g.bytes&&g.final_comment_bytes<=65535&&g.all_physical_ZIP_bytes_accounted_for===true,"entire original directory, end record and comment extent");
    S.need(g.central_end===g.final_end_record||g.final_end_record-g.central_end>=76,"original ordinary or complete ZIP64 end-record metadata");
    const rows=[];let expanded=0;
    for(const name of contract.ZIP_members) {
      const value=report.complete_members[name];
      S.keys(value,["identity","original_ZIP_metadata","complete_compressed_extent","raw_deflate_EOF_verified","stored_payload_extent_verified","complete_uncompressed_extent_CRC32_and_SHA256"],"whole original ZIP member receipt "+name);
      S.same(value.identity,known[name],"whole original ZIP member identity "+name);
      const r=value.original_ZIP_metadata;
      S.keys(r,["name","flags","method","crc32","compressed","expanded","local","mode","external_attributes","internal_attributes","central_index","central_offset","central_bytes","central_extra","central_comment","made","needed","time","date","data_start","data_end","local_extra","complete_local_extent","descriptor_bytes"],"all original central/local metadata "+name);
      S.need(r.name===name&&value.complete_compressed_extent===true&&value.complete_uncompressed_extent_CRC32_and_SHA256===true,"original member name and complete extent claims");
      for(const k of ["flags","method","made","needed","time","date","internal_attributes","mode"])S.integer(r[k],0,65535,"original ZIP uint16 "+k);
      for(const k of ["crc32","external_attributes"])S.integer(r[k],0,4294967295,"original ZIP uint32 "+k);
      for(const k of ["compressed","expanded","local","central_index","central_offset","central_bytes","data_start","data_end","complete_local_extent","descriptor_bytes"])S.integer(r[k],0,contract.limits.maximum_expanded_ZIP_total_bytes,"bounded original ZIP metadata "+k);
      S.need((r.flags&~2062)===0&&(r.flags&1)===0&&(r.method===0||r.method===8),"original unencrypted stored/raw-deflate format");
      S.need((r.mode&61440)===0||(r.mode&61440)===32768,"original ordinary member mode");
      S.need((r.external_attributes&16)===0&&(r.external_attributes>>>16)===r.mode,"original member external mode and directory flag");
      S.need(value.raw_deflate_EOF_verified===(r.method===8)&&value.stored_payload_extent_verified===(r.method===0),"exact original method-specific extent claims");
      for(const k of ["central_extra","central_comment","local_extra"])S.need(typeof r[k]==="string"&&/^(?:[0-9a-f]{2})*$/.test(r[k]),"all original binary header "+k+" preserved as full hex");
      const nameBytes=U.identity(name).bytes;
      S.need(r.expanded===value.identity.bytes&&r.central_bytes===46+nameBytes+r.central_extra.length/2+r.central_comment.length/2,"whole original central member name/extras/comment and expanded size");
      S.need(r.data_start===r.local+30+nameBytes+r.local_extra.length/2&&r.data_end===r.data_start+r.compressed,"whole original local header and compressed range");
      S.need((r.flags&8)?[12,16,20,24].includes(r.descriptor_bytes):r.descriptor_bytes===0,"original complete optional descriptor extent");
      S.need(r.local+r.complete_local_extent===r.data_end+r.descriptor_bytes,"entire local record/header/payload/descriptor accounted for");
      expanded+=r.expanded;rows.push(r);
    }
    S.need(expanded<=contract.limits.maximum_expanded_ZIP_total_bytes,"all eleven declared expanded members within original total bound");
    const central=rows.slice().sort((a,b)=>a.central_index-b.central_index);let at=g.central_offset;
    for(const[i,r]of central.entries()){S.need(r.central_index===i&&r.central_offset===at,"complete original contiguous central-directory rows");at+=r.central_bytes;}
    S.need(at===g.central_end,"whole original central-directory EOF");
    const local=rows.slice().sort((a,b)=>a.local-b.local);at=0;
    for(const r of local){S.need(r.local===at,"no unaccounted bytes or overlapping original local records");at+=r.complete_local_extent;}
    S.need(at===g.central_offset,"whole local area ends at central directory");
    return {whole_original_ZIP:contract.zip,complete_original_member_identities:known,member_count:11,declared_complete_expanded_bytes:expanded,complete_original_geometry:g,producer_report_relationships_verified:true,host_ZIP_bytes_received:false,host_ZIP_CRC_or_deflate_recomputed:false,host_TAR_or_gzip_decoded:false,public_qualification:"HOLD"};
  }
  return Object.freeze({sources,zip});
}
