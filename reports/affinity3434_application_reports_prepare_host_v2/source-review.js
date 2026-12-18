function reviewEarlyHostSource(subject, identity) {
 const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push({label});}
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const assembled=subject.complete_assembly.map(x=>x.source).join("\n");need(assembled===subject.complete_source,"every complete source byte reconstructed from assembly");
 need(eq(identity(assembled),subject.source_identity),"whole fixed host source identity");
 let donors=0,news=0;
 for(const row of subject.complete_assembly){
  if(row.kind==="whole_unchanged_function"){
   need(subject.complete_original_donor_host_source.slice(row.original_byte_offset,row.original_byte_offset+row.source.length)===row.source,"whole donor exact coordinate "+row.name);
   need(subject.complete_original_donor_host_source.split(row.source).length===2,"whole donor unique "+row.name);
   need(eq(identity(subject.complete_original_donor_host_source),row.parent),"whole independent donor identity "+row.name);donors++;
  }else if(row.kind==="complete_new_function"){need(row.source.startsWith("function ")&&row.source.endsWith("\n"),"complete new function body "+row.label);news++;}
 }
 need(donors===9&&news===6,"all9 old helpers and6 complete new methods");
 const inputs=subject.complete_source_inputs,index=subject.source_input_index;
 need(index.file_count===31&&index.files.length===31&&Object.keys(inputs).length===31,"every whole31 producer and original-codec input");
 for(const r of index.files)need(eq(identity(inputs[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole received input "+r.path);
 need(index.receiving_run===50404835444&&index.receiving_head==="92c8e9334f58983e8cbb0e1d9d820a61ae5e0f64","only exact real launched prepare run");
 const instance=new Function("return ("+assembled+");")()(identity);
 const admitted=instance.admitSources(inputs);
 need(admitted.status==="PASS_COMPLETE_FIXED_PREPARE_HOST_SOURCE_ONLY"&&admitted.complete_input_count===31,"actual complete source-admission API");
 const missing={...inputs};delete missing["tools/affinity3434_application_reports_prepare_v2/diagnostic.py"];
 let failure=null;try{instance.admitSources(missing);}catch(e){failure={type:e.name,message:e.message};}
 need(failure&&failure.message.includes("all and only complete v2 preparation/codec sources"),"actual missing whole diagnostic source refusal");
 const terms=[
  'run.id===RECEIVING.run_id&&run.head_sha===RECEIVING.head','run.status==="completed"&&run.conclusion==="success"',
  'job.name==="prepare"&&job.status==="completed"&&job.conclusion==="success"','names.length===9',
  'arts.total_count===2&&arts.artifacts.length===2',
  'non.map(r=>r.value.status)','rows.length===population.rows.length+6',
  'const binaryCandidates=rows.filter(r=>!allowed.includes(r.value.status));',
  '2*c.limits.maximum_encoded_characters+c.window_plan.maximum_window_index_encoded_characters',
  'sourceReceipt(s,source,m)','s.transport.decodeChunks(population.rows,name,',
  'fact(er.complete_plan,c.window_plan.maximum_handoff_index_bytes',
  'every exact complete preparing result field','every exact actual upload receipt field',
  'whole actual diagnostic decoded EOF/CRC/hash and complete population',
  'first.at(-1).line<non[3].line','second.at(-1).line<third[0].line',
  'third.at(-1).line<non[4].line','non[4].line<non[5].line',
  'every complete declared file exactly once in original producer order without unknown paths',
  'all ten actual known large originals present in full','pid===allparts.length',
  'p.file_offset===at','p.raw_identity.bytes===Math.min(l.part_bytes,f.identity.bytes-at)',
  'w.part_encoded_characters+chars<=c.window_plan.maximum_window_encoded_characters',
  'result.original_profile_observations,expectedProfiles',
  'row.complete_captured_input.identity,r.complete_original_report_inputs[name]',
  'sourceInteger(p.st_size,"size")',
  'original_full_report_intervals_received_by_host:false',
  'global_first_difference_ordinal_independently_replayed_from_all_original_raw_reports:false',
  'original_ZIPs_received_by_host:false',
  'full_window_host_receipt_pending:true',
  'final_all_application_certification:"UNKNOWN"'
 ];
 for(const term of terms)need(assembled.includes(term),"complete active receipt predicate "+term);
 const ld=subject.complete_loader_derivation;
 need(eq(identity(ld.whole_original_source),ld.input)&&eq(identity(ld.whole_derived_source),ld.output),"complete loader derivation identities");
 need(ld.whole_original_source.indexOf(ld.before)===ld.position&&ld.whole_original_source.split(ld.before).length===2&&ld.whole_original_source.replace(ld.before,ld.after)===ld.whole_derived_source,"complete loader forward");
 need(ld.whole_derived_source.replace(ld.after,ld.before)===ld.whole_original_source&&ld.whole_derived_source.slice(0,ld.position)+ld.before+ld.whole_derived_source.slice(ld.position+ld.after.length)===ld.whole_original_source,"complete loader global and coordinate inverses");
 need(ld.whole_derived_source===subject.complete_loader&&subject.complete_loader.includes(subject.complete_identity_source),"trusted full original identity implementation embedded before fetching code evaluation");
 need(subject.complete_loader.indexOf('exact(identityRaw,FIXED.identity)')<subject.complete_loader.indexOf('const factory=new Function'),"identity and complete factory verified before evaluation");
 need(subject.complete_loader_interface_review.complete_blob_calls===34&&subject.complete_loader_interface_review.local_frozen_full_bytes_reader_used===true&&subject.complete_loader_interface_review.new_network_reads_during_loader_interface_test===false,"complete default-loader interface scope accurately recorded");
 return {schema:"heptatorch.affinity3434.application-report-preparation.host-source-review.v2",
 status:"PASS_COMPLETE_SOURCE_AND_LOADER_INTERFACE_ONLY",complete_source:identity(assembled),
 complete_loader:identity(subject.complete_loader),whole_original_donors:donors,complete_new_functions:news,
 complete_source_inputs:31,complete_source_admission:admitted,complete_missing_source_refusal:failure,
 complete_checks:checks,check_count:checks.length,actual_preparation_receive_called:false,
 old_generic_codec_controls_reexecuted:false,synthetic_actual_receipt_created:false,
 original_qualifier_or_native_or_Torch_executed:false,qualification:"HOLD"};
}
return reviewEarlyHostSource;