function runGuardedBinaryDiagnosticHostControls(identity,receiverFactory,kit,sources,censusRaw) {
  "use strict";
  const deps=JSON.parse(kit.dependenciesRaw),codec=new Function(deps.codec.source)();
  const parseJSON=new Function(kit.strictJsonRaw)(),receiver=receiverFactory(identity,codec,kit.strictJsonRaw);
  const c=receiver.contract(kit.contractRaw),census=JSON.parse(censusRaw);
  function need(ok,message){if(!ok)throw Error(message);}
  function b64(bytes){const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let text="";
    for(let i=0;i<bytes.length;i+=3){const a=bytes[i],b=bytes[i+1]||0,d=bytes[i+2]||0;
      text+=chars[a>>2]+chars[((a&3)<<4)|(b>>4)]+(i+1<bytes.length?chars[((b&15)<<2)|(d>>6)]:"=")+(i+2<bytes.length?chars[d&63]:"=");}
    return text;}
  function zlibStored(raw){const bytes=Uint8Array.from(raw,ch=>ch.charCodeAt(0)),out=[120,1];let a=1,b=0;
    for(let offset=0;offset<bytes.length||offset===0;offset+=65535){const block=bytes.subarray(offset,offset+65535),n=block.length;
      out.push(offset+n===bytes.length?1:0,n&255,n>>8,(n^65535)&255,(n^65535)>>8);
      for(const x of block)out.push(x);if(bytes.length===0)break;}
    for(const x of bytes){a=(a+x)%65521;b=(b+a)%65521;}
    const sum=((b<<16)|a)>>>0;out.push(sum>>>24,(sum>>>16)&255,(sum>>>8)&255,sum&255);return Uint8Array.from(out);}
  function chunks(member,raw,role){const compressed=zlibStored(raw),encoded=b64(compressed),count=Math.ceil(encoded.length/16384),rows=[];
    for(let index=0;index<count;index++){const offset=index*16384,text=encoded.slice(offset,offset+16384);
      rows.push({status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,
        complete_identity:identity(raw),compressed_identity:identity(compressed),encoding:"base64-zlib",
        chunk_index:index,chunk_count:count,text_offset:offset,encoded:text,chunk_text_sha256:identity(text).sha256,
        complete_zlib_EOF_and_byte_roundtrip:true});}return rows;}
  const selected={};
  for(const row of census.complete_files)if(row.path.startsWith("original-files/"))
    selected[row.path.slice("original-files/".length)]=row.identity;
  const fakeFact={bytes:7,sha256:"a".repeat(64)},families={};
  for(const dtype of ["int32","i64"])families[dtype]={
    original_selected_parent_source:fakeFact,parent_candidate_declared_source:fakeFact,
    current_candidate_declared_original_source:fakeFact,original_compared_files:138,
    failed_original_admission_field_observations:["SOURCE_ONLY_CONTROL"],
    unchanged_original_expected_compared_files:138,original_join_failure_reclassified:false,join_qualified:false,
    original_correct_parent_source_manifest_record:{mtime_ns:"UNSAFE_INTEGER_CONTROL_LITERAL",
      source_only_control_padding:"P".repeat(18000)}};
  const d={schema:c.diagnostic_schema,original_run_conclusion:"failure",original_job_conclusion:"failure",
    original_source_run:c.original_run,original_source_job:c.original_job,original_join_compared_files:138,
    original_missing_inputs:["SOURCE_ONLY_CONTROL_NOT_AN_ACTUAL_RUN"],
    complete_manifest_members:c.original_manifest_members,complete_selected_files:c.diagnostic_selected_files,
    complete_selected_file_identities:selected,
    raw_complete_report_observations:Object.fromEntries(c.original_report_paths.map(path=>[path,{
      identity:selected[path],top_level_fields:[],original_schema:"SOURCE_ONLY_CONTROL",original_status:"SOURCE_ONLY_CONTROL"}])),
    complete_family_observations:families,complete_raw_reports_are_exported_in_full:true,
    parse_projection_replaces_raw_reports:false,observation_mismatches_reclassify_original_failure:false,
    other_image_qualification_transferred:false,full_native_or_pure_numerical_population_replayed:false,
    original_failure_reclassified:false,archived_source_executed:false,native_or_Torch_executed:false,application_qualified:false};
  const diagnosticRaw=(JSON.stringify(d,null,2)+"\n").replaceAll('"UNSAFE_INTEGER_CONTROL_LITERAL"',"9007199254740993");
  const fields=["original_selected_parent_source","parent_candidate_declared_source","current_candidate_declared_original_source",
    "original_compared_files","failed_original_admission_field_observations"];
  const summary={schema:"heptatorch.guarded2487.original-join-diagnostic-observation-summary.v1",
    original_run:c.original_run,original_job:c.original_job,complete_diagnostic_report:identity(diagnosticRaw),
    original_failure_unchanged:true,transport_preparation_complete:false,
    families:Object.fromEntries(Object.entries(families).map(([dtype,row])=>[dtype,Object.fromEntries(fields.map(k=>[k,row[k]]))])),
    archived_source_executed:false,native_or_Torch_executed:false};
  const timestamp="2000-01-01T00:00:00.000Z ";
  const logRows=[c.source_gate,...chunks(c.diagnostic_member,diagnosticRaw,c.diagnostic_role),
    summary,...chunks(c.census_member,censusRaw,c.census_role)];
  const logRaw="\uFEFF"+logRows.map(row=>timestamp+JSON.stringify(row)).join("\n")+"\n"+timestamp+c.expected_failure_line+"\n";
  const names=["Set up job",...c.workflow_steps,"Post "+c.workflow_steps[0],"Complete job"];
  const job={id:c.receiving_job,run_id:c.receiving_run,run_attempt:c.receiving_attempt,head_sha:c.receiving_head,
    name:c.receiving_job_name,status:"completed",conclusion:"failure",
    steps:names.map((name,index)=>({name,number:index+1,status:"completed",
      conclusion:name===c.capture_step?"failure":name===c.workflow_steps[4]?"skipped":"success"})),
    source_only_control:true};
  const run={id:c.receiving_run,run_attempt:c.receiving_attempt,head_sha:c.receiving_head,path:c.receiving_workflow,
    workflow_id:c.receiving_workflow_id,event:c.receiving_event,repository:{full_name:c.repository},
    status:"completed",conclusion:"failure",source_only_control:true};
  const runRaw=JSON.stringify(run)+"\n",jobsRaw=[JSON.stringify({total_count:1,jobs:[job]})+"\n"];
  const base=()=>({contractRaw:kit.contractRaw,sources,runBeforeRaw:runRaw,jobsBeforeRaw:jobsRaw,
    logRaw,runAfterRaw:runRaw,jobsAfterRaw:jobsRaw});
  const positive=receiver.receive(base());
  need(positive.diagnosticRaw===diagnosticRaw&&positive.censusRaw===censusRaw
    &&positive.proof.complete_lossless_parse.exact_unsafe_integer_tokens===2
    &&positive.diagnosticRaw.includes("9007199254740993")
    &&positive.proof.current_raw_equals_previous_actual_diagnostic===false
    &&positive.proof.identity_change_is_preserved_not_rewritten===true,
    "complete source-only positive fixture preserves all original bytes and unsafe integer lexemes");
  const results=[{name:"complete_two_stream_failed_job_and_exact_unsafe_integer_bytes",accepted:true,
    actual_GitHub_job_used:false,diagnostic:identity(diagnosticRaw),census:identity(censusRaw),
    exact_unsafe_integer_tokens:2}];
  function reject(name,call){let error=null;try{call();}catch(caught){error=String(caught.message||caught);}
    need(error!==null,"negative control unexpectedly accepted: "+name);results.push({name,rejected:true,error});}
  function metaChange(label,kind,change){reject(label,()=>{const a=base();
    if(kind==="run"){const v=JSON.parse(a.runBeforeRaw);change(v);a.runBeforeRaw=JSON.stringify(v);}
    else{const v=JSON.parse(a.jobsBeforeRaw[0]);change(v.jobs[0],v);a.jobsBeforeRaw=[JSON.stringify(v)];}
    return receiver.receive(a);});}
  metaChange("wrong_run","run",v=>v.id++);
  metaChange("wrong_attempt","run",v=>v.run_attempt++);
  metaChange("wrong_head","run",v=>v.head_sha="0".repeat(40));
  metaChange("wrong_workflow","run",v=>v.path+=".other");
  metaChange("wrong_workflow_id","run",v=>v.workflow_id++);
  metaChange("wrong_repository","run",v=>v.repository.full_name="other/repo");
  metaChange("success_not_original_failure","run",v=>v.conclusion="success");
  metaChange("wrong_job","job",v=>v.id++);
  metaChange("missing_actual_job_head","job",v=>delete v.head_sha);
  metaChange("missing_actual_job_attempt","job",v=>delete v.run_attempt);
  metaChange("wrong_job_name","job",v=>v.name+=" altered");
  metaChange("actual_job_not_completed","job",v=>v.status="in_progress");
  metaChange("source_gate_step_failed","job",v=>v.steps.find(x=>x.name===c.source_step).conclusion="failure");
  metaChange("capture_step_promoted","job",v=>v.steps.find(x=>x.name===c.capture_step).conclusion="success");
  metaChange("missing_complete_step","job",v=>v.steps.splice(2,1));
  metaChange("duplicate_complete_step","job",v=>v.steps[1].name=v.steps[0].name);
  metaChange("unknown_extra_step","job",v=>v.steps[0].name="invented step");
  metaChange("noncontiguous_step_numbers","job",v=>v.steps[2].number++);
  metaChange("incomplete_jobs_page_count","job",(v,p)=>p.total_count=101);
  reject("after_metadata_changed",()=>{const a=base(),v=JSON.parse(a.runAfterRaw);v.unexplained_new_value=1;
    a.runAfterRaw=JSON.stringify(v);return receiver.receive(a);});
  reject("one_source_byte_changed",()=>{const a=base(),path=Object.keys(sources)[0];a.sources={...sources,[path]:sources[path]+" "};return receiver.receive(a);});
  reject("one_source_omitted",()=>{const a=base();a.sources={...sources};delete a.sources[Object.keys(sources)[0]];return receiver.receive(a);});
  function changedLog(mutate){const rows=JSON.parse(JSON.stringify(logRows));mutate(rows);
    return "\uFEFF"+rows.map(row=>timestamp+JSON.stringify(row)).join("\n")+"\n"+timestamp+c.expected_failure_line+"\n";}
  function badLog(name,mutate){reject(name,()=>receiver.receive({...base(),logRaw:changedLog(mutate)}));}
  const isDiag=row=>row.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&row.original_member===c.diagnostic_member;
  badLog("wrong_actual_source_pin_census",rows=>rows[0].complete_literal_pins--);
  badLog("duplicate_source_gate_receipt",rows=>rows.unshift({...rows[0]}));
  badLog("missing_diagnostic_chunk",rows=>rows.splice(rows.findIndex(isDiag),1));
  badLog("duplicate_diagnostic_chunk",rows=>rows.splice(1,0,{...rows.find(isDiag)}));
  badLog("swapped_diagnostic_chunks",rows=>{const positions=rows.map((r,i)=>isDiag(r)?i:-1).filter(i=>i>=0);
    [rows[positions[0]],rows[positions[1]]]=[rows[positions[1]],rows[positions[0]]];});
  badLog("wrong_diagnostic_role",rows=>rows.find(isDiag).role="other-role");
  badLog("wrong_chunk_offset",rows=>rows.find(isDiag).text_offset++);
  badLog("wrong_chunk_count",rows=>rows.find(isDiag).chunk_count++);
  badLog("wrong_chunk_text_hash",rows=>rows.find(isDiag).chunk_text_sha256="0".repeat(64));
  badLog("producer_roundtrip_not_true",rows=>rows.find(isDiag).complete_zlib_EOF_and_byte_roundtrip=false);
  badLog("extra_chunk_field",rows=>rows.find(isDiag).extra=true);
  badLog("inconsistent_whole_raw_identity",rows=>rows.find(isDiag).complete_identity.bytes++);
  badLog("inconsistent_compressed_identity",rows=>rows.find(isDiag).compressed_identity.sha256="0".repeat(64));
  badLog("encoded_chunk_missing_tail",rows=>{const r=rows.find(isDiag);r.encoded=r.encoded.slice(0,-4);r.chunk_text_sha256=identity(r.encoded).sha256;});
  badLog("summary_full_raw_identity_changed",rows=>rows.find(r=>r.schema===summary.schema).complete_diagnostic_report.sha256="0".repeat(64));
  badLog("summary_before_whole_diagnostic",rows=>{const i=rows.findIndex(r=>r.schema===summary.schema),r=rows.splice(i,1)[0];rows.splice(1,0,r);});
  badLog("unknown_extra_binary_member",rows=>{const r=JSON.parse(JSON.stringify(rows.find(isDiag)));r.original_member="unknown.bin";rows.push(r);});
  reject("source_gate_after_diagnostic",()=>receiver.receive({...base(),logRaw:changedLog(rows=>rows.push(rows.shift()))}));
  reject("missing_actual_budget_failure",()=>receiver.receive({...base(),logRaw:logRaw.replace(c.expected_failure_line,"different failure")}));
  reject("duplicate_JSON_log_key",()=>receiver.receive({...base(),logRaw:logRaw.replace(
    '"complete_literal_pins":16','"complete_literal_pins":16,"complete_literal_pins":16')}));
  reject("trailing_raw_JSON_data",()=>{const mutated=diagnosticRaw+"{}";const rows=[c.source_gate,
    ...chunks(c.diagnostic_member,mutated,c.diagnostic_role),{...summary,complete_diagnostic_report:identity(mutated)},
    ...chunks(c.census_member,censusRaw,c.census_role)];return receiver.receive({...base(),
      logRaw:rows.map(r=>timestamp+JSON.stringify(r)).join("\n")+"\n"+timestamp+c.expected_failure_line+"\n"});});
  const compressed=zlibStored(diagnosticRaw),badAdler=compressed.slice();badAdler[badAdler.length-1]^=1;
  reject("original_codec_Adler32_rejection",()=>codec.inflateZlib(badAdler,diagnosticRaw.length));
  const trailing=new Uint8Array(compressed.length+1);trailing.set(compressed);trailing[trailing.length-1]=0;
  reject("original_codec_extra_compressed_byte",()=>codec.inflateZlib(trailing,diagnosticRaw.length));
  reject("original_codec_truncated_deflate_EOF",()=>codec.inflateZlib(compressed.slice(0,-2),diagnosticRaw.length));
  reject("original_codec_uncompressed_extent",()=>codec.inflateZlib(compressed,diagnosticRaw.length-1));
  reject("original_base64_noncanonical_padding_bits",()=>codec.decodeBase64("YR=="));
  reject("original_member_allowlist",()=>receiver.decodeMember(logRaw,kit.contractRaw,"other"));
  return {report:{schema:"heptatorch.guarded2487.binary-diagnostics-host.finite-source-controls.v1",
    status:"PASS_FINITE_HOSTED_JAVASCRIPT_SOURCE_CONTROLS",positive_controls:1,
    rejected_controls:results.filter(x=>x.rejected).length,controls:results,
    complete_receiver:identity(kit.receiverRaw),complete_contract:identity(kit.contractRaw),
    complete_dependencies:identity(kit.dependenciesRaw),complete_source_inputs:Object.fromEntries(
      Object.entries(sources).map(([path,raw])=>[path,identity(raw)])),
    actual_original_job_log_received:false,actual_original_diagnostic_received:false,
    Python_executed:false,Node_executed:false,native_or_Torch_executed:false,application_qualified:false,
    source_only:true,public_qualification:"HOLD"},
    fixture:{diagnosticRaw,censusRaw,logRaw,runRaw,jobsRaw,arguments:base()}};
}
