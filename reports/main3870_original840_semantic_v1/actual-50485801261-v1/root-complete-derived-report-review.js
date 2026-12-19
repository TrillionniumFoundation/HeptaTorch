async function receiveCompleteDerivedWide840ReportSet(options){
 const {I,parse,readBlob,terminal,roster,result,start,saveProgress}=options;
 const equal=(a,b)=>{if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return a===b;if(Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return JSON.stringify(ak)===JSON.stringify(bk)&&ak.every(k=>equal(a[k],b[k]));};
 const state=start||{cursor:0,verified_rows:[],complete_report_summaries:[],root_checks:0,numeric:{cases:0,cycles:0,snapshots:0,fields:0,frames:0,words:{"0":0,"4":0}},strict_unsafe_integer_lexemes:0};
 const need=(ok,label)=>{state.root_checks++;if(!ok)throw Error("root derived report receipt: "+label);};
 const paths=new Map(roster.files.map(x=>[x.path,x]));
 const publicFields=result.original_public12_fields,referenceFields=result.complete_archived14_fields;
 need(publicFields.length===12&&referenceFields.length===14,"full12 and14 field definitions");
 async function get(pin,path){
  const declared=paths.get(path);need(!!declared&&declared.blob_sha===pin.blob_sha&&declared.bytes===pin.bytes&&declared.sha256===pin.sha256,"roster binding "+path);
  const raw=await readBlob(pin.blob_sha),ident=I.identity(raw);need(equal(ident,{bytes:pin.bytes,sha256:pin.sha256}),"complete remote blob "+path);
  return {raw,row:{path,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}};
 }
 while(state.cursor<terminal.complete_semantic_reports.length){
  const batch=terminal.complete_semantic_reports.slice(state.cursor,state.cursor+6);
  const values=await Promise.allSettled(batch.map(async entry=>{
   need(entry.storage.parts.length===1,"entire reports were each bounded to one stored part");
   const [a,b]=await Promise.all([get(entry.storage.index,entry.storage.index_path),get(entry.storage.parts[0],entry.storage.parts[0].path)]);
   const index=JSON.parse(a.raw),part=entry.storage.parts[0];
   need(index.schema==="heptatorch.main3870.original840.complete-semantic-UTF8-parts.v1"&&index.maximum_part_bytes===675000&&index.all_complete_parts_real_remotely_read_back===true&&index.original_report_fields_not_truncated===true,"complete report index contract");
   need(equal(index.parts,entry.storage.parts)&&equal(index.whole,entry.identity)&&equal(entry.storage.whole,entry.identity),"complete index cross-binding");
   need(part.index===0&&part.start===0&&part.end_exclusive===entry.identity.bytes&&part.bytes===entry.identity.bytes&&part.bytes<=675000&&part.blob_sha===entry.expected_git_blob_sha&&equal(I.identity(b.raw),entry.identity),"all complete report bytes and exact contiguous ranges");
   const parsed=parse(b.raw),v=parsed.value;
   const summary={ordinal:entry.ordinal,path:entry.path,identity:entry.identity,blob_sha:part.blob_sha,status:v.status,checks:v.checks??null,strict_unsafe_integer_lexemes:parsed.stats.exact_unsafe_integer_tokens};
   if(entry.path.startsWith("cases/")){
    const outcome=result.complete_case_outcomes.find(x=>x.report.ordinal===entry.ordinal);
    need(!!outcome&&equal(outcome.report.identity,entry.identity)&&outcome.report.path===entry.path&&outcome.report.expected_git_blob_sha===part.blob_sha,"case result bound to full report");
    need(v.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY"&&v.status===outcome.status&&v.side===outcome.side&&v.profile===outcome.profile&&v.index===outcome.index&&v.name===outcome.name&&v.checks===outcome.checks,"case status and identity");
    need(v.complete_errors.length===0&&v.original_case_cleanup_errors===null&&v.original_case_finish_error===null&&v.original_case_report_error===null,"complete empty case errors");
    need(v.complete_original_files.length===7&&v.all_seven_original_files_rehashed_after_review===true&&v.native_executed===false&&v.Torch_executed===false&&v.Owner_memory_bytes_received===false&&v.original14_qualified===false&&v.original_qualifier_reexecuted===false,"original seven-file and execution scope");
    need(equal(v.original_source,result.original_source)&&equal(v.Owner_source,result.Owner_source),"source and Owner identities");
    const e=v.exact_public_comparison,w=v.wire_and_public_lifecycle,exit=v.exit_and_streams;
    need(e.status==="PASS_EXACT_ORIGINAL_PUBLIC12_FIELDS"&&e.difference_count===0&&e.complete_differences.length===0&&e.zero_tolerance_unchanged===true&&e.comparison.field_count===12&&e.comparison.archived_reference_field_count===14&&e.comparison.f32_tolerance===0&&e.comparison.f64_tolerance===0&&e.comparison.signed_zero_exact===true,"exact full12 zero-tolerance comparison contract");
    need(e.snapshots===e.complete_snapshot_checks.length&&e.fields===e.snapshots*12&&e.original14_qualified===false&&e.is_view_and_storage_hex_qualification===false&&e.original_reference_is_view_and_storage_hex_preserved===true,"full snapshot census and preserved14 scope");
    for(const s of e.complete_snapshot_checks){
     need(s.status==="PASS"&&s.fields===12&&s.different_fields.length===0&&s.different_word_indexes.length===0&&!s.native_is_view_and_storage_hex_compared,"snapshot scope and result");
     need(equal(Object.keys(s.complete_native_public12).sort(),[...publicFields].sort())&&equal(Object.keys(s.complete_archived_reference14).sort(),[...referenceFields].sort())&&equal(Object.keys(s.complete_public_field_equality).sort(),[...publicFields].sort()),"exact full snapshot field populations");
     for(const field of publicFields)need(equal(s.complete_native_public12[field],s.complete_archived_reference14[field])&&s.complete_public_field_equality[field]===true,"independent derived snapshot equality "+entry.path+" "+s.path+" "+field);
    }
    need(w.status==="PASS_COMPLETE_SAVED_PUBLIC_WIRE_AND_IDENTITY_LIFECYCLE"&&w.all_commands_consumed&&w.all_native_observer_assertions_replayed&&w.all_normal_releases_complete&&w.complete_literal_requests_exact&&w.every_snapshot_bound_to_actual_handle&&w.public_Owner_envelopes_verified&&!w.Owner_internal_memory_audit_recomputed&&!w.Owner_memory_bytes_received&&w.snapshots===e.snapshots,"whole public wire and lifecycle scope");
    need(exit.status==="PASS_COMPLETE_ORIGINAL_EXIT_AND_STREAMS"&&exit.exit_code===0&&exit.frames===w.frames&&exit.all_four_stream_identities_equal&&exit.stderr_EOF&&exit.stdout_EOF&&exit.stdin_closed_normally&&exit.stderr_bytes===0&&exit.stdout_after_final_response_bytes===0,"whole original exit and streams");
    summary.case={side:v.side,profile:v.profile,index:v.index,name:v.name,cycles:v.original_full_case_spec.cycles.length,snapshots:e.snapshots,fields:e.fields,frames:w.frames,words:e.words};
   }else if(entry.path.startsWith("profiles/")){
    need(v.status==="PASS_COMPLETE_ORIGINAL_PROFILE_PUBLIC12_AND_SAVED_WIRE_ONLY","complete profile passes its fixed scope");summary.profile={side:v.side,profile:v.profile,status:v.status};
   }
   return {rows:[a.row,b.row],summary};
  }));
  for(let i=0;i<values.length;i++){if(values[i].status!=="fulfilled"){state.error={report:batch[i].path,message:String(values[i].reason),cursor:state.cursor};saveProgress(state);throw values[i].reason;}}
  for(let i=0;i<values.length;i++){
   const v=values[i];
   state.verified_rows.push(...v.value.rows);state.complete_report_summaries.push(v.value.summary);state.strict_unsafe_integer_lexemes+=v.value.summary.strict_unsafe_integer_lexemes;
   const c=v.value.summary.case;if(c){state.numeric.cases++;for(const k of ["cycles","snapshots","fields","frames"])state.numeric[k]+=c[k];for(const [k,n]of Object.entries(c.words))state.numeric.words[k]=(state.numeric.words[k]||0)+n;}
  }
  state.cursor+=batch.length;saveProgress(state);
 }
 need(state.verified_rows.length===262&&state.complete_report_summaries.length===131,"all131 original derived outputs and full indices received");
 const expected=result.complete_recomputed_population;
 for(const k of ["cases","cycles","snapshots","fields","frames","words"])need(equal(state.numeric[k],expected[k]),"independently summed complete population "+k);
 need(state.numeric.cases===112&&expected.failed_cases===0&&expected.difference_count===0,"all112 finite numerical cases only");
 state.status="PASS_COMPLETE131_DERIVED_REPORT_RECEIPT_AND_PUBLIC12_RECOMPARISON_ORIGINAL_OVERALL_FAIL_PRESERVED";
 saveProgress(state);return state;
}