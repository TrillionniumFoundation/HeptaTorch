function createMain3908Fixed1071CollectionJoin(U,parseJSON,Plan,publication){
"use strict";
async function join(token,windowPins){
 const d=Plan.data(token),eq=Plan.equal,checks=[];const need=(v,s)=>{if(!v)throw Error("fixed1071 complete collection: "+s);checks.push(s);};
 need(Array.isArray(windowPins)&&windowPins.length===16,"all sixteen complete terminal receipts required");
 const terminals=[],fileRows=new Map(),parts=new Map();
 for(let n=0;n<16;n++){
  const t=parseJSON(await publication.read(windowPins[n])).value;
  need(t.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===n&&eq(t.complete_data_plan,d.pins.plan),"entire fixed successful window "+n);
  need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false,"byte-only window scope "+n);
  const w=parseJSON(await publication.read(t.complete_window_result)).value,p=d.plan.complete_windows[n];
  need(w.schema==="heptatorch.main3908.fixed1071.actual-window-host.v1"&&w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===n&&w.all_parts_persisted===true&&eq(w.complete_parts.map(r=>r.ordinal),p.complete_part_ordinals),"whole exact window part population "+n);
  need(eq(t.complete_part_indexes.map(r=>r.ordinal),p.complete_part_ordinals)&&t.original_part_count===p.complete_part_ordinals.length,"all durable per-part indexes "+n);
  for(const row of w.complete_parts){
   const e=d.plan.complete_parts[row.ordinal];
   need(!parts.has(row.ordinal)&&row.file_ordinal===e.file_ordinal&&row.part_index===e.part_index&&row.window===n&&row.start===e.start&&row.end_exclusive===e.end_exclusive&&row.member===e.member&&row.role===e.role&&eq(row.raw_identity,e.raw_identity),"unique exact arbitrary-byte part "+row.ordinal);
   parts.set(row.ordinal,row);
  }
  const expectedFinished=p.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(r=>r.window))===n);
  need(eq(t.complete_finished_files.map(r=>r.ordinal),expectedFinished)&&t.finished_whole_file_count===expectedFinished.length,"exact full-file completion boundary "+n);
  for(const r of t.complete_finished_files){need(!fileRows.has(r.ordinal),"no repeated complete file");fileRows.set(r.ordinal,r);}
  terminals.push({window:n,complete_terminal:windowPins[n],complete_window_result:t.complete_window_result,complete_payload_IO:t.complete_payload_IO,complete_part_indexes:t.complete_part_indexes,original_part_count:t.original_part_count,finished_whole_file_count:t.finished_whole_file_count});
 }
 need(parts.size===1333&&fileRows.size===1086,"all original and recovery proof intervals and files");
 const completeFiles=[];let originalBytes=0,proofBytes=0,caseBytes=0,caseFiles=0,originalParts=0;
 for(let ordinal=0;ordinal<1086;ordinal++){
  const expected=d.plan.complete_files[ordinal],binding=fileRows.get(ordinal);
  need(binding&&binding.path===expected.path&&binding.kind===expected.kind&&eq(binding.complete_original_identity,expected.complete_identity),"complete original file binding "+ordinal);
  const r=parseJSON(await publication.read(binding.complete_receipt)).value;
  need(r.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&r.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&r.ordinal===ordinal&&r.kind===expected.kind&&r.path===expected.path&&eq(r.complete_original_identity,expected.complete_identity)&&eq(r.original_mode,expected.original_mode)&&eq(r.original_physical,expected.original_physical)&&r.case_priority===expected.case_priority,"entire original file identity and exact physical integers "+ordinal);
  need(eq(r.complete_parts,expected.complete_parts.map(p=>parts.get(p.ordinal)))&&r.whole_file_SHA_and_EOF_verified===true&&r.arbitrary_bytes_not_assumed_UTF8===true&&r.all_unsafe_original_integer_lexemes_preserved_in_original_bytes===true&&r.largest_original_part_bytes===675000&&r.whole_file_buffer_allocated===false,"all exact saved intervals and independently completed whole hash "+ordinal);
  need(r.original16MiB_global_predicate_passed===false&&r.numerical_semantics_checked===false&&r.native_or_application_qualified===false,"original refusal and qualification boundary "+ordinal);
  if(ordinal<1071){originalBytes+=expected.complete_identity.bytes;originalParts+=expected.complete_parts.length;}else proofBytes+=expected.complete_identity.bytes;
  if(expected.case_priority){caseFiles++;caseBytes+=expected.complete_identity.bytes;}
  completeFiles.push(binding);
 }
 need(originalBytes===231463063&&proofBytes===12126006&&caseFiles===672&&caseBytes===58477200&&originalParts===1301,"entire fixed original and case byte totals");
 return{schema:"heptatorch.main3908.fixed1071.complete-original-byte-reception.v1",status:"PASS_ALL_1071_ORIGINALS_AND_15_RECOVERY_PROOFS_BYTES_ONLY",complete_plan_admission:token.proof,complete_window_receipts:terminals,complete_file_receipts:completeFiles,original_files:1071,recovery_proof_files:15,original_parts:1301,recovery_proof_parts:32,original_bytes:originalBytes,recovery_proof_bytes:proofBytes,priority_case_files:caseFiles,priority_case_directories:96,priority_case_bytes:caseBytes,checks:checks.length,complete_checks:checks,all_windows_and_full_files_complete:true,no_original231MB_aggregate_allocated:true,original16MiB_global_predicate_passed:false,original64MiB_global_predicate_passed:false,original4MiB_global_predicate_passed:false,original_failure_reclassified:false,numerical_semantics_checked:false,full_native_or_application_qualification:false};
}
return{join};
}
