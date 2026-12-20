async function reviewFiniteF32CompleteSavedResults(packet, readRaw, U, gitBlob, parseLossless) {
 "use strict";
 const checks=[],reads=[], need=(ok,label)=>{if(!ok)throw Error("finite result publication: "+label);checks.push(label);};
 const stable=v=>Array.isArray(v)?v.map(stable):v!==null&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 async function full(pin,label){const raw=await readRaw(pin.blob_sha),id=U.identity(raw);need(typeof raw==="string"&&id.bytes===pin.bytes&&id.sha256===pin.sha256&&gitBlob(raw,U)===pin.blob_sha,"whole output "+label);reads.push({label,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return parseLossless(raw).value;}
 const wrapper=await full(packet.complete_wrapper,"complete wrapper"),t=wrapper.complete_result.complete_terminal,pubs=wrapper.complete_result.complete_publication_roster;
 const order=[...Array(16).keys(),...Array.from({length:16},(_,i)=>32+i)];
 need(wrapper.status==="PASS_COMPLETE32_FINITE_PUBLIC12_WIRE_AND_LIFECYCLE_GLOBAL_HOLD"&&t.status===wrapper.status,"complete actual result status");
 need(t.complete_failure===null&&wrapper.complete_result.complete_terminal_publication_failure===null,"no hidden terminal or publication failure");
 need(pubs.length===35&&new Set(pubs.map(p=>p.label)).size===35,"35 distinct full actual publications");
 need(eq(pubs.map(p=>p.label),["START","complete-actual-input",...order.map(n=>"case-"+String(n).padStart(4,"0")),"complete-terminal"]),"exact ordered publication roster");
 const outputs={};
 const results=await Promise.allSettled(pubs.map(async p=>({label:p.label,value:await full(p,p.label)})));
 for(const x of results){if(x.status!=="fulfilled")throw x.reason;outputs[x.value.label]=x.value.value;}
 need(eq(outputs["complete-terminal"],t),"complete terminal matches wrapper");
 const start=outputs.START,actualInput=outputs["complete-actual-input"];
 need(start.status==="STARTED"&&start.actual_original_reads_before_START===0&&eq(start.complete_case_order,order)&&eq(start.remaining_case_ordinals,order),"START before actual originals and exact cases");
 need(start.complete_prior_case_results.length===0&&actualInput.complete_prior_case_results.length===0&&actualInput.prior_execution===null,"first actual invocation has no reused case prefix");
 need(actualInput.execution_start.blob_sha===t.START.blob_sha&&actualInput.execution_id===t.execution_id&&start.execution_id===t.execution_id,"complete input START execution binding");
 need(eq(t.complete_passed_case_results.map(x=>x.ordinal),order),"all32 complete passed-result references in exact order");
 const expectedStages={source_and_aggregate_binding:"PASS_COMPLETE_ARCHIVED_ROW_AND_IDENTITY_ASSOCIATION_ONLY",exit_and_streams:"PASS_COMPLETE_ORIGINAL_EXIT_AND_STREAMS",wire_and_public_lifecycle:"PASS_COMPLETE_SAVED_PUBLIC_WIRE_AND_IDENTITY_LIFECYCLE",exact_public_comparison:"PASS_EXACT_ORIGINAL_PUBLIC12_FIELDS"};
 const total={cases:0,cycles:0,snapshots:0,fields:0,frames:0,negative_controls:0},caseLedger=[];
 for(let i=0;i<order.length;i++){
  const ordinal=order[i],label="case-"+String(ordinal).padStart(4,"0"),c=outputs[label],r=c.complete_case_review,pin=pubs[i+2],ref=t.complete_passed_case_results[i];
  need(c.ordinal===ordinal&&c.side===(ordinal<16?"a":"b")&&c.case_index===ordinal%32&&c.profile==="f32step16","case identity "+ordinal);
  need(c.status==="PASS_FINITE_ORIGINAL_CASE_ONLY_GLOBAL_HOLD"&&r.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY","case PASS scope "+ordinal);
  need(ref.result.blob_sha===pin.blob_sha&&ref.result.bytes===pin.bytes&&ref.result.sha256===pin.sha256&&ref.already_complete_reused_without_original_read===false,"case full publication binding "+ordinal);
  need(c.START.blob_sha===t.START.blob_sha&&c.execution_id===t.execution_id,"case exact START "+ordinal);
  need(c.complete_original_control_failure===null&&r.complete_errors.length===0&&r.original_case_cleanup_errors===null&&r.original_case_finish_error===null&&r.original_case_report_error===null,"case complete error fields "+ordinal);
  for(const[name,status]of Object.entries(expectedStages))need(r[name].status===status,"complete stage "+ordinal+"/"+name);
  need(r.source_and_aggregate_binding.actual_native_source_and_image_bound===false&&r.source_and_aggregate_binding.archived_native_source_and_image_identity_cross_equal===true,"archived association scope "+ordinal);
  need(r.exact_public_comparison.difference_count===0&&r.exact_public_comparison.complete_differences.length===0&&r.exact_public_comparison.zero_tolerance_unchanged===true,"whole exact public comparison "+ordinal);
  need(r.wire_and_public_lifecycle.all_commands_consumed===true&&r.wire_and_public_lifecycle.all_normal_releases_complete===true&&r.wire_and_public_lifecycle.Owner_memory_bytes_received===false,"public wire/lifetime scope "+ordinal);
  need(eq(c.complete_original_file_ordinals,Array.from({length:7},(_,j)=>ordinal*7+j))&&Object.keys(c.complete_saved_original_receipts).length===7&&r.all_seven_original_files_rehashed_after_review===true,"all seven original members retained "+ordinal);
  need(c.global_qualification==="HOLD"&&c.actual_native_source_and_image_bound===false&&c.full_resource_or_private_environment_revalidated===false&&c.original14_qualified===false&&c.native_or_Torch_reexecuted===false&&c.original_log_ZIP_or_TAR_read===false,"case full qualification boundary "+ordinal);
  need(r.global_qualification==="HOLD"&&r.complete_global_context_revalidated===false&&r.Owner_memory_bytes_received===false&&r.Torch_executed===false&&r.native_executed===false&&r.original_qualifier_reexecuted===false,"inner qualification boundary "+ordinal);
  const pop=c.population;need(pop.cases===1&&pop.cycles===8&&pop.fields===pop.snapshots*12&&pop.snapshots===r.exact_public_comparison.snapshots&&pop.fields===r.exact_public_comparison.fields&&pop.frames===r.wire_and_public_lifecycle.frames,"case population recomputed joins "+ordinal);
  if(ordinal===0||ordinal===32){const controls=c.complete_original_controls;need(pop.negative_controls===5&&controls.status==="PASS_FIVE_ORIGINAL_REJECTIONS_ONLY"&&controls.complete_original_negative_controls.length===5&&controls.complete_original_negative_controls.every(x=>x.status==="PASS_ORIGINAL_SPECIFIC_REJECTION"&&x.native_or_Torch_executed===false),"complete five original refusals "+ordinal);}
  else need(pop.negative_controls===0&&c.complete_original_controls===null,"no fabricated additional original controls "+ordinal);
  for(const k of Object.keys(total)){need(Number.isSafeInteger(pop[k])&&pop[k]>=0,"population safe count "+ordinal+"/"+k);total[k]+=pop[k];}
  caseLedger.push({ordinal,side:c.side,case_index:c.case_index,result:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},population:pop,complete_stage_statuses:Object.fromEntries(Object.keys(expectedStages).map(k=>[k,r[k].status])),source_image_bound:false,global_qualification:"HOLD"});
 }
 const expected={cases:32,cycles:256,snapshots:6336,fields:76032,frames:25456,negative_controls:10};
 need(eq(total,expected)&&eq(total,t.complete_combined_population)&&eq(total,t.complete_new_population),"complete32 population conservation");
 const originalOrder=[815,713,...Array.from({length:112},(_,i)=>i),775,...Array.from({length:112},(_,i)=>224+i)];
 need(eq(t.complete_original_ordinals_restored,originalOrder)&&new Set(originalOrder).size===227&&wrapper.actual_complete_original_files_restored===227&&wrapper.actual_original_part_reads===236,"exact227 complete restored originals");
 need(t.complete_original_read_roster.length===687&&t.complete_original_read_roster.every(x=>x.whole_byte_identity_verified===true),"687 complete immutable original reads");
 const io=wrapper.complete_IO.complete_IO,dist={};
 need(io.length===792&&io.every((x,i)=>x.ordinal===i),"all792 exact actual IO events");
 for(const e of io)dist[e.operation+"|"+e.status]=(dist[e.operation+"|"+e.status]||0)+1;
 need(eq(dist,{"GET_GIT_BLOB|EXPLICIT404":35,"CREATE_GIT_BLOB|CREATED":35,"GET_GIT_BLOB|WHOLE_PUBLICATION_VERIFIED":35,"GET_GIT_BLOB|WHOLE_VERIFIED":687}),"all actual creates and complete readbacks");
 need(wrapper.complete_IO.unknown_creates.length===0&&wrapper.complete_IO.quarantined===false,"no unresolved create outcome");
 need(io[2].label==="complete-readback/START"&&io[5].label==="complete-readback/complete-actual-input"&&io.findIndex(x=>x.status==="WHOLE_VERIFIED")===6,"durable START and input precede first actual original");
 for(let i=0;i<order.length-1;i++){const label="case-"+String(order[i]).padStart(4,"0"),at=io.findIndex(x=>x.label==="complete-readback/"+label);const nextWhole=io.findIndex(x=>x.label==="whole-receipt/"+String(order[i+1]*7));need(at>=0&&nextWhole>at,"complete case persisted before next original case "+order[i]);}
 need(t.global_qualification==="HOLD"&&wrapper.global_qualification==="HOLD"&&t.actual_native_source_and_image_bound===false&&wrapper.actual_native_source_and_image_bound===false&&t.complete_global_context_revalidated===false&&t.original14_qualified===false&&t.whole_PyTorch_rewrite_complete===false,"terminal full global qualification remains HOLD");
 need(t.original_log_ZIP_or_TAR_read===false&&t.original_compressed_streams_redecoded===false&&t.native_or_Torch_reexecuted===false&&wrapper.original_log_ZIP_or_TAR_read===false&&wrapper.native_or_Torch_reexecuted===false,"no original transport or native rerun");
 return{schema:"heptatorch.main3908.finite-F32.root-saved-result-publication-review.v1",status:"PASS_COMPLETE32_SAVED_RESULT_PUBLICATION_REVIEW_ONLY_GLOBAL_HOLD",complete_wrapper:packet.complete_wrapper,complete_terminal:wrapper.complete_result.terminal,complete_actual_publications:pubs,complete_whole_output_reads:reads,complete_case_ledger:caseLedger,complete_IO_status_counts:dist,complete_population:total,complete_checks:checks,checks:checks.length,original_payload_reads_by_this_review:0,actual_execution_repeated:false,full_global_qualification:"HOLD",actual_native_source_and_image_bound:false,whole_PyTorch_rewrite_complete:false};
}