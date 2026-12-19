function planBool25V3NumericalAdmission(raw,U){
"use strict";
const checks=[],need=(v,m)=>{if(!v)throw Error("Bool25 V3 admission planning: "+m);checks.push(m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const pin=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
const parse=k=>{need(typeof raw[k]==="string","whole UTF8 metadata input "+k);return JSON.parse(raw[k]);};
const ready=parse("v3_ready"),index=parse("v3_result_index"),callbacks=parse("v3_callback"),storage=parse("v3_storage"),scope=parse("v3_scope");
const oldPlan=parse("previous_plan"),sources=parse("original_sources"),binding=parse("original_source_binding"),window1=parse("window1_receipt"),sourceReady=parse("previous_source_ready");
const resultRaw=raw.v3_result_part0+raw.v3_result_part1;
need(pin(U.identity(resultRaw),index.whole),"whole original V3 result reconstructed");
let offset=0;for(let i=0;i<index.parts.length;i++){const p=index.parts[i],s=raw["v3_result_part"+i];need(p.ordinal===i&&p.offset===offset&&pin(U.identity(s),p)&&p.bytes<=675000,"complete result part "+i);offset+=p.bytes;}
need(index.parts.length===2&&offset===index.whole.bytes,"complete result exact EOF");
const result=JSON.parse(resultRaw),memberRows=callbacks.complete_member_callbacks,storedRows=storage.complete_small_originals;
need(ready.status===scope.status&&ready.original_entry_result_status===result.status&&result.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY","original prior receipt status retained");
need(scope.complete_original_member_count===209&&memberRows.length===209&&result.complete_ZIP_member_receipt.complete_member_count===209,"whole209 metadata census");
need(scope.complete_original_raw_ZIP_parts===46&&result.complete_original_raw_ZIP_parts===46&&scope.complete_payloads===61,"exact46 ZIP parts and61 fixed payloads");
const ZIP={bytes:30660103,sha256:"f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e"};
need(pin(scope.whole_original_ZIP,ZIP)&&pin(result.complete_ZIP_member_receipt.whole_original_ZIP,ZIP)&&result.complete_actual_collection.receipt_artifact===17303509514,"whole original receipt ZIP identity");
need(result.Bool_window1_own_metadata_log_and_transport_received===false&&scope.Bool_window1_own_metadata_log_and_transport_received===false,"original window0 packet-scoped false values unchanged");
need(window1.status==="PASS_COMPLETE_ORIGINAL_WINDOW1_LOG_AND_ALL22_METADATA_WITH_FULL_CUSTODY_RECEIVED"&&window1.complete_original_files===41&&window1.complete_original_bytes===56796864,"independent published window1 receipt available");
need(window1.original_application_semantics_recomputed===false&&window1.original187_body_files_received===false,"window1 metadata receipt is not application semantic proof");
need(window1.complete_modes.length===2&&window1.complete_modes[0].kind==="log"&&window1.complete_modes[0].files===9&&window1.complete_modes[1].kind==="metadata"&&window1.complete_modes[1].files===32,"window1 nine log-custody and32 metadata-custody files");
const byName=new Map(),stored=new Map(),required=[],groups={};
for(let i=0;i<memberRows.length;i++){
 const r=memberRows[i],actual=result.complete_ZIP_member_receipt.complete_member_receipts[i];
 need(r.ordinal===i&&r.profile_id==="bool0"&&r.window===0&&!byName.has(r.name),"unique original ZIP member "+i);
 need(typeof r.name==="string"&&!r.name.startsWith("/")&&!r.name.includes("\\")&&!r.name.split("/").some(x=>!x||x==="."||x==="..")&&r.directory===false,"canonical original whole-file path "+i);
 need(r.complete_original_bytes_preserved===true&&r.archived_code_executed===false,"recorded complete original member scope "+i);
 for(const k of ["profile_id","window","ordinal","name","name_hex","directory","method","flags","compressed","expanded","crc32","whole_raw_DEFLATE_consumed_bits","whole_raw_DEFLATE_consumed_bytes","complete_original_bytes_preserved","archived_code_executed"])need(same(r[k],actual[k]),"callback and original entry "+i+" "+k);
 byName.set(r.name,r);
}
need([...byName.values()].reduce((n,x)=>n+x.expanded.bytes,0)===225830476,"complete209 expanded byte census");
for(const s of storedRows){
 const r=byName.get(s.original_name),d=s.complete_document;
 need(r&&!stored.has(s.original_name)&&pin(s.original_identity,r.expanded),"saved complete original identity "+s.original_name);
 need(d.storage==="whole"&&pin(d.whole,r.expanded)&&pin(d.row,r.expanded)&&/^[a-f0-9]{40}$/.test(d.row.blob)&&d.row.whole_readback===true,"full UTF8 blob locator "+s.original_name);
 stored.set(s.original_name,{path:d.row.path,blob:d.row.blob,bytes:d.row.bytes,sha256:d.row.sha256});
}
need(stored.size===96&&storedRows.reduce((n,s)=>n+s.original_identity.bytes,0)===880490,"exact96 prior persisted small UTF8 originals");
for(const r of memberRows){
 const n=r.name;
 const role=n.startsWith("selected/application/native/")?"native_wire_Owner_process_and_report":
 n.startsWith("selected/application/reference/")?"reference_report_and_custody":
 n.startsWith("selected/application/processes/")?"original_stage_process_receipts":
 n.startsWith("selected/application/")?"application_cold_private_and_qualification":
 n.startsWith("selected/")?"original_source_and_archive_binding":"window0_original_receipt_metadata";
 const row={ordinal:r.ordinal,original_name:n,identity:r.expanded,CRC32:r.crc32,role,
  body_availability:stored.has(n)?"complete_UTF8_Git_blob":"whole_verified_original_receipt_ZIP_member_not_copied_to_separate_Git_blob",
  complete_UTF8_blob:stored.get(n)||null,
  future_read_rule:stored.has(n)?"read complete fixed blob and recheck whole identity":"after root coordination only: recover exact46-part ZIP once, inspect full directory, member() full raw-DEFLATE/CRC/SHA check, release member after callback"};
 required.push(row);
 if(!groups[role])groups[role]={files:0,bytes:0,separate_UTF8_blobs:0};
 groups[role].files++;groups[role].bytes+=r.expanded.bytes;groups[role].separate_UTF8_blobs+=Number(stored.has(n));
}
need(required.filter(x=>x.original_name.startsWith("selected/")).length===187,"all187 original selected application files");
need(groups.native_wire_Owner_process_and_report.files===111&&groups.native_wire_Owner_process_and_report.bytes===1133495,"bounded111 native members available in original ZIP");
const sourceRows=[];
need(Object.keys(sources.complete_sources).length===27&&Object.keys(binding.complete_expected_staged_inputs).length===47,"original27 source bodies and47 staged inputs");
for(const [role,r] of Object.entries(sources.complete_sources)){
 need(pin(U.identity(r.complete_source),r.identity),"whole source body "+role);
 const path="staged-repository/"+r.path,e=binding.complete_expected_staged_inputs[path],a=binding.complete_actual_original_staged_rows[path];
 need(pin(e,r.identity)&&pin(a.identity,r.identity),"original received stage/source identity "+role);
 sourceRows.push({role,path:r.path,blob:r.blob,identity:r.identity,original_stage_path:path,whole_source_matches_original_staged_identity:true});
}
const fixture=JSON.parse(sources.complete_sources["fixtures.json"].complete_source),item=fixture.cases[0];
need(fixture.cases.length===1&&item.plan.public_commands===25&&item.plan.public_frames===26&&item.plan.owner_observations===32&&item.plan.refusals===3&&item.plan.tensors===5,"original finite recipe population");
need(item.plan.complete_noninitial_event_templates.length===25&&item.plan.complete_noninitial_event_templates.filter(x=>x.expected_status!==0).every(x=>x.expected_status===7),"all25 exact command objects and three status7 roles");
need(same(item.recipe.planned_refusal_statuses,["7","7","7"])&&item.plan.release_references===5,"original refusals and five releases");
need(sources.complete_sources["reference.py"].complete_source.includes("value.detach().view(torch.uint8).contiguous().reshape(-1).tolist()"),"original noncanonical Bool logical observation preserves raw bytes");
need(sources.complete_sources["torch_case.py"].complete_source.includes("wire_protocol_refusal_not_translated_to_Torch=True"),"wire-only reference distinction retained");
const wanted=oldPlan.required_original_members.map(n=>"selected/"+n);
for(const n of wanted)need(byName.has(n),"whole declared semantic member in original ZIP "+n);
need(oldPlan.code_object_binding.remaining_independent_source_compilation_association.length===4&&sourceReady.actual_semantic_reception_executed===false,"four original code-source oracle associations remain explicit");
const joins=[];
for(const pair of [
 ["original-metadata/complete-original-manifest.json","complete-original-manifest.json"],
 ["original-metadata/complete-original-source-binding.json","complete-original-source-binding.json"],
 ["original-metadata/complete-TAR-readback.json","complete-TAR-readback.json"]]){
 const w=window1.complete_file_receipts.find(x=>x.original_name===pair[0]),z=byName.get(pair[1]);
 need(w&&z&&pin(w.complete_original_identity,z.expanded),"cross-window whole original identity "+pair[1]);
 joins.push({window1_name:pair[0],window1_complete_receipt:w.row,window0_name:pair[1],whole_identity:z.expanded,matched_from_complete_receipts:true,original_bytes_redecoded_here:false});
}
const nativeReplay=required.filter(x=>x.role==="native_wire_Owner_process_and_report"||[
 "selected/application/pure/report.json","selected/application/reference/report.json",
 "selected/source-admission/source-admission.json",
 "selected/reconstructed-source/source-admission.json",
 "selected/reconstructed-source/workflow-source-context.json"
].includes(x.original_name));
const largest=required.filter(x=>x.identity.bytes>100000).sort((a,b)=>b.identity.bytes-a.identity.bytes);
return{
 schema:"heptatorch.bool25.original-v3-numerical-admission-source-and-data-plan.v2",
 status:"PASS_COMPLETE_SOURCE_AND_RECEIPT_METADATA_PLANNING_ONLY",
 original_application:oldPlan.original_application,
 original_V3_receipt:{whole_ZIP:ZIP,original_receipt_artifact:17303509514,whole_ZIP_parts:46,payloads:61,files:209,expanded_bytes:225830476,selected_application_files:187,source_publication:"127a7798d6046cfa85ea4e6e430a7fb105380cbd"},
 separate_window1_receipt:{publication:"b73dfe8e474ccbff8ff4504934720f6e8eb3b568",status:window1.status,files:41,bytes:56796864,complete_modes:window1.complete_modes.map(m=>({kind:m.kind,row:m.row,files:m.files,raw_bytes:m.raw_bytes,checks:m.checks})),complete_cross_window_original_identity_joins:joins,window0_false_flags_are_packet_scoped:true,original_V3_false_flags_modified:false,window1_raw_report_chunks_not_redecoded_here:true},
 complete_original_source_bindings:sourceRows,
 complete_original_member_requirements:required,
 complete_member_groups:groups,
 finite_population:oldPlan.independent_replay.planned_population,
 exact_original_fixture:fixture,
 original14fields:["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"],
 additional_tensor_gates:["graph-history presence","reference CPU device","complete descriptor84 words","complete Storage/Version/Hold and extended geometry","input unchanged","output survives input release","all five releases and final full8-table empty census"],
 first_scheduled_semantic_pass:{status:"PREPARATION_ONLY_NOT_EXECUTED",whole_member_count:nativeReplay.length,whole_member_bytes:nativeReplay.reduce((n,r)=>n+r.identity.bytes,0),complete_required_members:nativeReplay.map(r=>({name:r.original_name,identity:r.identity,complete_UTF8_blob:r.complete_UTF8_blob})),rule:"Once root provides the decoding window, restore source admission and the two complete native trajectories from original request/response/CAS bytes, then compare all14 fields with the actual standalone reference and pure reports. This is a bounded numerical/Owner/protocol result, not the full original private-wheel qualifier."},
 subsequent_complete_report_pass:{status:"PREPARATION_ONLY_NOT_EXECUTED",largest_original_members:largest.map(r=>({name:r.original_name,identity:r.identity})),explicit_array_paths_from_original_plan:oldPlan.array_sink_known_paths,raw_whole_SHA_authoritative:true,duplicate_keys_nonfinite_or_trailing_bytes_rejected:true,unsafe_integer_lexemes_preserved:true,large_object_maps_must_not_be_silently_dropped:true,one_original_member_at_a_time:true,UTF16_offsets_not_raw_byte_offsets:true,unreceived_original_private_environment_files_or_ELF_bytes_not_replaced_by_metadata:true},
 original_protocol_and_Owner:oldPlan.independent_replay,
 independent_numeric_lifetime_rules:oldPlan.independent_numeric_lifetime_rules,
 complete_source_code_association_obligations:oldPlan.code_object_binding,
 original_qualifier_scope:oldPlan.additional_scope_boundaries,
 remaining_before_any_full_qualification:[
 "Receive the original complete report bodies and binary request/response/CAS/process files through fixed member() without rerunning the application.",
 "Reconstruct all52 full wire frames,64 complete Owner observations,32 exact paired states and six actual status7 refusal rollbacks.",
 "Bind all original source and actual code object groups; keep the four independent compilation-association gaps until supported by exact source/path oracles.",
 "Join actual reference11 predicates, AVX2/version/git/thread/mapped-code and retained original failed-observer reproduction.",
 "The selected209 receipt does not itself include the entire private wheel, private file snapshots, reconstructed whole HIA or original ELF images; preserve their prior receipt identities and do not claim those raw predicates rerun from this selection.",
 "Read both large full qualification and outer application reports without dropping nested code/captured-input maps; compare standalone/embedded objects completely.",
 "Keep old global encoded-bound failure and all original receipt/application failures unchanged."
 ],
 check_count:checks.length,complete_checks:checks,
 actual_application_semantics_recomputed:false,new_ZIP_or_member_decoding_executed:false,
 numerical_report_values_parsed_or_compared:false,CPython_code_objects_recompiled:false,
 Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
 archived_code_executed:false,refs_written:false,full_PyTorch_qualified:false,runtime_qualified:false,
 qualification:"HOLD_COMPLETE_APPLICATION_SEMANTIC_REVIEW"
};
}