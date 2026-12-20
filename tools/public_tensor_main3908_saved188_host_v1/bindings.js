function createTensor3908Saved188Bindings(U,UTF8,parseJSON,gitBlobSha,priorBindings){
"use strict";
const profilePin={blob_sha:"8d4cae61ac6caec001817405a41422e9def7800d",bytes:11644,sha256:"56c72fb25b354ae9e415b44175d82ba531e9585f20f8f8627efb4b9f79abe0f9"},tokens=new WeakMap(),equal=priorBindings.equal;
function need(v,s){if(!v)throw Error("Tensor3908 saved188: "+s);}
function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}
function identity(p){return{bytes:p.bytes,sha256:p.sha256};}
function pin(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function exact(raw,p,label){need(typeof raw==="string"&&equal(U.identity(raw),identity(p))&&gitBlobSha(raw)===p.blob_sha,"whole pinned raw "+label);}
function parse(raw,label){const x=parseJSON(raw);need(x.stats.complete_parse&&x.stats.duplicate_keys_rejected&&x.stats.all_unsafe_numeric_lexemes_preserved,"lossless complete JSON "+label);return x.value;}
function bytesIdentity(x){return x&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[0-9a-f]{64}$/.test(x.sha256);}
function hex(bytes){let out="";for(const b of bytes)out+=b.toString(16).padStart(2,"0");return out;}
function scope(value,check,label){
 for(const k of ["original_failure_reclassified","public_tensor_qualified"])check(value[k]===false,label+" retains false "+k);
}
function prepare(profileRaw,raws){
 exact(profileRaw,profilePin,"fixed profile");const p=parse(profileRaw,"profile"),checks=[];
 const check=(v,s)=>{need(v,s);checks.push({label:s,pass:true});};
 check(p.schema==="heptatorch.public.tensor3908.saved188-original-byte-profile.v1"&&p.status==="SOURCE_ONLY_SAVED_BYTES_AWAIT_ROOT_GO","fixed source-only profile schema");
 check(equal(p.fixed_publications,{two_windows:"180ea0bd7fdbeead31a3bc9c7365d4726710c7bc",eight_part_join:"7dd4ade3634bd265e437dacc4d7ccd58bd0d3839"}),"two actual published byte prerequisites");
 check(equal(p.bounds,{maximum_entries:188,maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,raw_storage_part_bytes:675000,maximum_base64_text_bytes:900000,maximum_member_index_bytes:1048576,maximum_metadata_text_bytes:16777216}),"explicit unchanged raw/member bounds and bounded Git pieces");
 check(equal(Object.keys(raws).sort(),p.required_input_order.slice().sort())&&equal(p.required_input_order,Object.keys(p.required_inputs))&&p.required_input_order.length===30,"all thirty complete fixed inputs, no payload input");
 for(const name of p.required_input_order){exact(raws[name],p.required_inputs[name],name);check(true,"entire input "+name);}
 const producer={};for(const name of p.required_input_order.filter(n=>n.startsWith("producer/")))producer[name.slice(9)]=raws[name];
 const priorToken=priorBindings.admit(raws.prior_profile,producer),prior=priorBindings.data(priorToken),c=prior.contract,parent=prior.parent;
 check(equal(p.original_producer_limits,c.limits)&&equal(c.limits,parent.limits)&&equal(p.fixed_original_receiver,c.original)&&p.fixed_original_receiver.run_conclusion==="failure"&&p.fixed_original_artifact_id===c.artifact_id,"complete original limits and failed receiver retained");
 check(equal(p.fixed_original_ZIP,c.zip)&&equal(c.zip,{bytes:4757234,sha256:"4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"}),"fixed original complete receipt ZIP");
 const jr=parse(raws["saved/join_ready"],"published join Ready"),j=parse(raws["saved/join_result"],"published complete join"),z=parse(raws["saved/directory"],"entire original directory");
 check(jr.schema==="heptatorch.public.tensor3908.saved-ZIP-complete-ready.v1"&&jr.status==="PASS_COMPLETE_ORIGINAL_ZIP_BYTES_FROM_TWO_WINDOWS_ONLY"&&equal(pin(jr.complete_result),p.required_inputs["saved/join_result"])&&jr.single_actual_join_invocation===true,"saved complete join Ready binds original result");
 check(j.schema==="heptatorch.public.tensor3908.saved-ZIP-join.v1"&&j.status===jr.status&&j.producer_run===50582945112&&j.producer_head==="82683624aa7a56ddc1a3e6b73cb0437d64e15f7c"&&equal(j.whole_ZIP,c.zip)&&equal(jr.whole_ZIP,c.zip),"saved join exact producer and whole ZIP");
 for(const v of [jr,j]){scope(v,check,"saved join");check(v.ZIP_members_decoded===false&&v.actual_native_or_Torch_executed===false&&v.original_streams_reinflated===false,"saved join did not decode members or execute application");}
 check(j.original_global_export_passed===false&&j.original175_inventory_retained===true&&j.original158_bodies_inside_ZIP_only===true&&j.each_window_preserved_original4MiB_limit===true,"old limits and byte-only prerequisite boundary");
 check(jr.complete_parts===8&&j.complete_parts.length===8&&equal(jr.complete_terminals,j.terminals)&&equal(jr.complete_window_receipts,j.complete_window_receipts),"full saved Ready and result associations");
 check(z.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&z.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&equal(z.ZIP,c.zip)&&z.member_count===188,"complete producer directory and original ZIP identity");
 for(const k of ["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full"])check(z[k]===true,"original directory complete "+k);
 for(const k of ["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])check(z[k]===false,"original directory remains false "+k);
 check(z.public_qualification==="HOLD"&&equal(Object.keys(z.complete_members).sort(),c.complete_expected_ZIP_names.slice().sort()),"all188 exact fixed names and no numerical qualification");
 const windows=[];
 for(let w=0;w<2;w++){
  const t=parse(raws["saved/window"+w+"_terminal"],"terminal"+w),r=parse(raws["saved/window"+w+"_receipt"],"receipt"+w),b=parse(raws["saved/window"+w+"_binding"],"binding"+w);
  check(equal(pin(j.terminals[w]),p.required_inputs["saved/window"+w+"_terminal"])&&equal(pin(j.complete_window_receipts[w]),p.required_inputs["saved/window"+w+"_receipt"])&&equal(pin(t.complete_window_receipt),p.required_inputs["saved/window"+w+"_receipt"]),"whole terminal and receipt associations "+w);
  check(t.schema==="heptatorch.public.tensor3908.two-window-host-execution.v1"&&t.status==="PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY"&&t.window===w&&t.producer_run===j.producer_run&&t.producer_head===j.producer_head&&equal(t.complete_host_source_pins,j.complete_host_source_pins),"original complete terminal source and window "+w);
  check(r.schema==="heptatorch.public.tensor3908.two-window-byte-receipt.v1"&&r.status===t.status&&r.window===w&&r.producer_run===j.producer_run&&r.producer_attempt===1&&r.producer_head===j.producer_head&&r.producer_job===prior.profile.jobs[w].id&&equal(r.fixed_profile,priorBindings.fixedProfile),"complete original window receipt "+w);
  check(r.complete_file_count===19&&r.complete_whole_files.length===19&&r.complete_ZIP_binary_parts.length===4&&r.all_nineteen_original_files_received===true&&r.original_175_inventory_retained===true&&r.original_158_bodies_inside_ZIP_only===true,"all19 files and4 complete ZIP parts "+w);
  check(r.complete_encoded_characters_including_inventory<=4194304&&r.complete_raw_bytes_including_inventory<=67108864&&r.original_global_export_passed===false,"original per-window complete budgets "+w);
  for(const v of [t,r]){scope(v,check,"window"+w);check(v.host_ZIP_members_decoded===false,"prior window did not decode members "+w);}
  check(t.native_or_Torch_executed===false&&r.actual_native_or_Torch_executed===false,"prior execution boundary "+w);
  check(equal(pin(r.complete_original_bindings),p.required_inputs["saved/window"+w+"_binding"])&&equal(b.complete_ZIP_readback,z)&&b.selected_original_files===158&&b.selected_original_bytes===33880354&&b.producer_ZIP_member_receipts===188&&b.host_ZIP_members_decoded===false,"entire saved bindings and common complete directory "+w);
  check(equal(b.complete_window.whole_ZIP,c.zip)&&b.complete_window.window===w&&b.complete_window.windows===2&&equal(b.complete_window.original_run,c.original)&&b.complete_window.original_artifact_id===c.artifact_id,"window binds original failed receiver "+w);
  check(equal(b.all_ZIP_part_identities,r.complete_all_ZIP_interval_identities)&&equal(b.complete_window.complete_all_ZIP_byte_parts,b.all_ZIP_part_identities)&&equal(b.complete_window.complete_this_window_parts,b.all_ZIP_part_identities.slice(w*4,w*4+4)),"all eight intervals and exact four-window subset "+w);
  check(equal(b.complete_source_custody.complete_source_lock,identity(prior.profile.complete_sources["source-lock.json"]))&&equal(Object.keys(b.complete_source_custody.complete_sources).sort(),Object.keys(prior.lock.files).sort()),"entire original source physical ledger "+w);
  for(const[name,expected]of Object.entries(prior.lock.files)){const actual=b.complete_source_custody.complete_sources[name];check(equal(actual.identity,expected),"historical source whole identity "+w+"/"+name);priorBindings.physical(actual.physical,expected.bytes,check,"historical source "+w+"/"+name);}
  const context=b.complete_workflow_context;
  check(context.GITHUB_REPOSITORY===p.repository&&context.GITHUB_SHA===j.producer_head&&context.GITHUB_RUN_ID===String(j.producer_run)&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_JOB==="receive"&&context.GITHUB_REF==="refs/heads/"+prior.profile.producer_branch,"original workflow context "+w);
  const control=priorBindings.controls(priorToken,r.complete_control_validation.complete_control_result,check);
  check(equal(control,r.complete_control_validation),"entire saved13 actual producer controls retained "+w);
  windows.push({terminal:t,receipt:r,binding:b});
 }
 const b=windows[0].binding,old=b.complete_original_inventory,bind=b.complete_original_bindings;
 for(const field of ["complete_original_bindings","complete_original_inventory","complete_ZIP_readback","all_ZIP_part_identities","complete_old_inventory_recheck"])check(equal(windows[0].binding[field],windows[1].binding[field]),"whole equal prior windows "+field);
 check(old.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&old.file_count===175&&old.files.length===175&&old.raw_part_bytes===675000&&old.public_qualification==="HOLD"&&old.all_selected_and_metadata_files_complete===true,"complete original175-file inventory");
 for(const k of ["actual_Torch_reexecuted","actual_archive_code_executed","actual_native_reexecuted","original_failure_reclassified"])check(old[k]===false,"old inventory retains false "+k);
 check(equal(old.original_run,parent.original)&&equal(old.original_artifact,{id:parent.artifact_id,name:parent.artifact_name,...parent.zip}),"complete old original application/artifact lineage");
 check(bind.schema==="heptatorch.public.tensor3908.receipt-original-bindings.v1"&&bind.status==="PASS_COMPLETE_ORIGINAL_RECEIPT_BYTES_ONLY"&&bind.complete_original_selected_files===158&&bind.complete_original_selected_bytes===33880354&&bind.original_proposed_file_count===175,"complete original selected binding");
 check(equal(bind.original_inventory,z.complete_members[c.receipt_prefix+"transport-inventory.json"].identity)&&equal(bind.original_complete_receipt,z.complete_members[c.receipt_prefix+"result.json"].identity),"complete original inventory and result bytes");
 const originalNames=c.complete_expected_ZIP_names.filter(n=>n.startsWith(c.receipt_prefix)&&n!==c.receipt_prefix+"transport-inventory.json").map(n=>n.slice(c.receipt_prefix.length)).sort(priorBindings.pathOrder);
 check(equal(old.files.map(f=>f.path),originalNames)&&new Set(originalNames).size===175,"entire original Path-component-sorted inventory");
 const originalByName=new Map(),selectedByName=new Map();let oldRaw=0,oldParts=0,oldEncoded=0;
 old.files.forEach((f,i)=>{
  priorBindings.relative(f.path,check);check(f.ordinal===i&&equal(f.complete_identity,z.complete_members[c.receipt_prefix+f.path].identity),"complete original inventory identity "+i);
  priorBindings.physical(f.current_physical,f.complete_identity.bytes,check,"original file"+i);
  check(f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"all original raw intervals "+i);let offset=0;
  f.complete_parts.forEach((q,k)=>{
   check(q.index===k&&q.start===offset&&q.end===Math.min(offset+675000,f.complete_identity.bytes)&&bytesIdentity(q.raw_identity)&&q.raw_identity.bytes===q.end-q.start&&q.member==="tensor-baseline/"+f.path+".part-"+k&&q.role==="complete-public-tensor-baseline-original-and-receiver-bytes","exact old part and full identity "+i+"/"+k);
   check(Number.isSafeInteger(q.encoded_characters)&&q.encoded_characters>0&&q.encoded_characters%4===0&&q.chunk_count===Math.ceil(q.encoded_characters/16384),"old encoded census "+i+"/"+k);offset=q.end;oldEncoded+=q.encoded_characters;oldParts++;
  });
  check(offset===f.complete_identity.bytes,"old whole EOF "+i);oldRaw+=f.complete_identity.bytes;originalByName.set(c.receipt_prefix+f.path,f);
 });
 check(oldRaw===old.complete_raw_file_bytes&&oldRaw===50683895&&oldParts===228&&bind.original_proposed_part_count===oldParts&&bind.original_complete_raw_including_inventory===oldRaw+bind.original_inventory.bytes,"complete original raw and part totals");
 check(bind.original_complete_encoded_including_inventory===6276384&&equal(bind.original_global_limit_predicates,{encoded:false,raw:true})&&bind.original_global_export_passed===false&&bind.original_failure_reclassified===false&&bind.original_physical_records_are_historical_data===true&&bind.current_native_or_Torch_execution===false&&bind.public_tensor_qualified===false,"original6276384 greater than4194304 failure remains unchanged");
 check(equal(b.complete_old_inventory_recheck.complete_old_inventory,old)&&equal(b.complete_old_inventory_recheck.complete_original_selected_rows,bind.complete_original_selected_rows)&&b.complete_old_inventory_recheck.old_proposed_raw_file_bytes===oldRaw&&b.complete_old_inventory_recheck.old_proposed_parts===oldParts&&b.complete_old_inventory_recheck.old_file_encoded_characters===oldEncoded&&b.complete_old_inventory_recheck.old_inventory_encoded_characters===6276384-oldEncoded&&b.complete_old_inventory_recheck.original_global_failure_preserved===true,"complete old inventory replay association");
 check(bind.complete_original_selected_rows.length===158&&parent.original_public_cli_copy.complete_selected_identities.length===158,"all158 selected source identities");
 let selectedBytes=0;
 bind.complete_original_selected_rows.forEach((r,i)=>{
  const q=parent.original_public_cli_copy.complete_selected_identities[i],name=c.receipt_prefix+"selected/"+String(i).padStart(4,"0")+".bin";
  check(r.original_path===q.path&&r.stored_path===name.slice(c.receipt_prefix.length)&&equal(r.identity,identity(q))&&equal(r.identity,z.complete_members[name].identity)&&r.every_original_payload_byte_received===true,"entire selected original path and bytes "+i);
  const m=r.complete_original_manifest_row;check(m.path===q.path&&m.kind==="file"&&m.size===q.bytes&&m.sha256===q.sha256,"original manifest complete selected row "+i);
  priorBindings.physical(r.new_extracted_physical,q.bytes,check,"historical extracted selected"+i);selectedByName.set(name,r);selectedBytes+=q.bytes;
 });
 check(selectedBytes===33880354&&equal(z.complete_members[c.receipt_prefix+"original-manifest.json"].identity,parent.original_public_cli_copy.original_manifest),"whole original158 bytes and complete16MB manifest");
 const ordered=Object.entries(z.complete_members).sort((a,b)=>a[1].original_ZIP_metadata.central_index-b[1].original_ZIP_metadata.central_index),members=[];let expanded=0,partReferences=0,base64Bytes=0,central=z.geometry.central_offset,largest=0,empties=0;
 ordered.forEach(([name,m],i)=>{
  priorBindings.relative(name,check);const q=m.original_ZIP_metadata,nb=UTF8.encode(name);
  check(q.central_index===i&&q.name===name&&bytesIdentity(m.identity)&&q.expanded===m.identity.bytes&&m.identity.bytes<=p.bounds.maximum_member_bytes&&m.complete_compressed_extent===true&&m.complete_uncompressed_extent_CRC32_and_SHA256===true,"complete original member "+i);
  check(q.method===8&&q.flags===8&&q.made===813&&q.needed===20&&q.mode===33188&&q.internal_attributes===0&&(q.external_attributes>>>16)===q.mode&&q.central_extra===""&&q.local_extra===""&&q.central_comment==="","exact existing bounded reader format "+i);
  check(q.descriptor_bytes===16&&q.data_start===q.local+30+nb.length&&q.data_end===q.data_start+q.compressed&&q.complete_local_extent===q.data_end+16-q.local&&q.central_offset===central&&q.central_bytes===46+nb.length,"whole local/central and descriptor coordinates "+i);
  check(Number.isSafeInteger(q.crc32)&&q.crc32>=0&&q.crc32<=4294967295&&Number.isSafeInteger(q.compressed)&&q.compressed>0&&m.raw_deflate_EOF_verified===true&&m.stored_payload_extent_verified===false,"old entire member CRC and raw deflate EOF "+i);
  const original=originalByName.get(name)??null,selected=selectedByName.get(name)??null,partCount=Math.max(1,Math.ceil(m.identity.bytes/675000));
  const parts=Array.from({length:partCount},(_,k)=>{const start=k*675000,end=Math.min(start+675000,m.identity.bytes);return{index:k,start,end,raw_identity:original?original.complete_parts[k].raw_identity:(partCount===1?m.identity:null),canonical_base64_bytes:4*Math.ceil((end-start)/3)};});
  members.push({ordinal:i,name,name_hex:hex(nb),expected_identity:m.identity,complete_producer_ZIP_metadata:q,complete_original_inventory_row:original,complete_selected_original_row:selected,storage_parts:parts,role:selected?"selected-original":name.startsWith(c.receipt_prefix)?"receipt-metadata":"opaque-control-file"});
  expanded+=m.identity.bytes;partReferences+=partCount;base64Bytes+=parts.reduce((n,r)=>n+r.canonical_base64_bytes,0);central+=q.central_bytes;largest=Math.max(largest,m.identity.bytes);if(m.identity.bytes===0)empties++;
 });
 const geometry=z.geometry,local=members.slice().sort((a,b)=>a.complete_producer_ZIP_metadata.local-b.complete_producer_ZIP_metadata.local);let localEnd=0;
 local.forEach(r=>{check(r.complete_producer_ZIP_metadata.local===localEnd,"original contiguous local member "+r.ordinal);localEnd+=r.complete_producer_ZIP_metadata.complete_local_extent;});
 check(geometry.bytes===4757234&&geometry.entries===188&&geometry.central_offset===localEnd&&geometry.central_bytes===central-geometry.central_offset&&geometry.central_end===central&&geometry.final_end_record===central&&geometry.final_comment_bytes===0&&central+22===4757234&&geometry.all_physical_ZIP_bytes_accounted_for===true,"whole fixed geometry through original EOF");
 const census={member_count:members.length,total_bytes:expanded,storage_part_references:partReferences,empty_members:empties,original_inventory:old.files.length,selected_files:selectedByName.size,selected_bytes:selectedBytes,canonical_base64_bytes:base64Bytes,largest_member_bytes:largest};
 check(equal(census,p.expected_census)&&expanded<=67108864&&members.length<=256,"all188 original members/242 parts within raw member and total bounds");
 check(equal(Object.fromEntries(["selected-original","receipt-metadata","opaque-control-file"].map(k=>[k,members.filter(r=>r.role===k).length])),{"selected-original":158,"receipt-metadata":18,"opaque-control-file":12}),"selected/metadata/control populations remain distinct");
 const parts=windows.flatMap(w=>w.receipt.complete_ZIP_binary_parts);check(parts.length===8&&j.complete_parts.length===8,"eight already published ZIP parts only");
 let zipOffset=0;
 parts.forEach((q,i)=>{
  const x=j.complete_parts[i],r=b.all_ZIP_part_identities[i];
  check(q.index===i&&q.start===zipOffset&&q.end===Math.min(zipOffset+675000,4757234)&&equal(q.raw_identity,r.raw_identity)&&r.start===q.start&&r.end===q.end&&r.index===i,"saved ZIP raw interval "+i);
  check(equal(pin(q.canonical_base64),pin(x.canonical_base64))&&equal(pin(q.whole_receipt),pin(x.whole_receipt))&&equal(q.raw_identity,x.raw_identity)&&x.index===i&&x.start===q.start&&x.end===q.end&&q.canonical_base64.bytes===4*Math.ceil(q.raw_identity.bytes/3)&&q.canonical_base64.bytes<=900000,"whole published base64 and file receipt "+i);zipOffset=q.end;
 });
 check(zipOffset===4757234,"eight parts cover one original ZIP EOF");
 const plan={schema:"heptatorch.public.tensor3908.saved188-member-plan.v1",status:"SOURCE_ONLY_NO_MEMBERS_DECODED",fixed_profile:profilePin,fixed_publications:p.fixed_publications,complete_input_order:p.required_input_order,complete_input_pins:p.required_inputs,whole_ZIP:c.zip,ZIP_profile:{whole:c.zip,expected_entry_count:188,limits:{maximum_entries:188,maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,allowed_opaque_extra_ids:[],allow_directory_entries:false}},original_geometry:geometry,census,complete_saved_ZIP_parts:j.complete_parts,complete_original_members:members,original_global_failure:{run:c.original,artifact_id:c.artifact_id,encoded_characters:6276384,maximum_encoded_characters:4194304,predicates:bind.original_global_limit_predicates,original_failure_reclassified:false},original_inventory_identity:bind.original_inventory,original_selected_complete_bytes:33880354,nested_archives_opaque:true,original_physical_records_historical:true,actual_member_payloads_read:0,actual_members_decoded:0,actual_native_or_Torch_executed:false,public_tensor_qualified:false,qualification:"HOLD_BYTE_RECEPTION_PENDING_AND_NUMERICAL_GATE_SEPARATE"};
 const planRaw=JSON.stringify(plan,null,2)+"\n",planPin={blob_sha:gitBlobSha(planRaw),...U.identity(planRaw)};
 check(planPin.bytes<=p.bounds.maximum_metadata_text_bytes,"entire source plan fits original text pin cap");
 const token=Object.freeze({schema:"heptatorch.public.tensor3908.saved188-admitted-source-token.v1",fixed_profile:profilePin,complete_plan:planPin});
 tokens.set(token,freeze({profile:p,plan,planRaw,planPin,checks,join:j,windows,original_directory:z}));return token;
}
function data(token){need(tokens.has(token),"complete fixed source token required");return tokens.get(token);}
function structure(token,s){
 const d=data(token),p=d.profile,plan=d.plan,g=plan.original_geometry;
 need(s.schema==="heptatorch.saved6-receipt-zip.complete-structure.v1"&&s.status==="PASS_FIXED_WHOLE_ZIP_STRUCTURE_ONLY"&&equal(s.whole,plan.whole_ZIP)&&equal(s.limits,plan.ZIP_profile.limits)&&s.entry_count===188&&s.entries.length===188&&s.total_uncompressed_bytes===51917423&&s.regular_files===188&&s.directories===0,"actual original ZIP complete bounded structure");
 need(s.zip64===null&&s.central.offset===g.central_offset&&s.central.bytes===g.central_bytes&&s.EOCD.offset===g.final_end_record&&s.EOCD.bytes===22&&s.EOCD.disk===0&&s.EOCD.central_disk===0&&s.EOCD.disk_entries===188&&s.EOCD.entries===188&&s.EOCD.central_bytes===g.central_bytes&&s.EOCD.central_offset===g.central_offset&&s.EOCD.comment_hex==="","exact fixed original directory/EOCD");
 need(s.all_ranges_contiguous===true&&s.all_original_name_bytes_preserved===true&&s.all_member_bodies_decoded===false&&s.archived_code_executed===false,"ZIP-only byte boundary");
 for(let i=0;i<188;i++){
  const r=s.entries[i],m=plan.complete_original_members[i],q=m.complete_producer_ZIP_metadata;
  const actual={ordinal:r.ordinal,name:r.name,name_hex:r.name_hex,directory:r.directory,version_made_by:r.version_made_by,version_needed:r.version_needed,flags:r.flags,method:r.method,dos_time:r.dos_time,dos_date:r.dos_date,crc32:r.crc32,compressed_bytes:r.compressed_bytes,uncompressed_bytes:r.uncompressed_bytes,internal_attributes:r.internal_attributes,external_attributes:r.external_attributes,local_offset:r.local_offset,central_zip64:r.central_zip64,central_zip64_sizes:r.central_zip64_sizes};
  const expected={ordinal:i,name:m.name,name_hex:m.name_hex,directory:false,version_made_by:q.made,version_needed:q.needed,flags:q.flags,method:q.method,dos_time:q.time,dos_date:q.date,crc32:q.crc32,compressed_bytes:q.compressed,uncompressed_bytes:q.expanded,internal_attributes:q.internal_attributes,external_attributes:q.external_attributes,local_offset:q.local,central_zip64:false,central_zip64_sizes:false};
  need(equal(actual,expected),"every original central field "+i);
  need(r.central.offset===q.central_offset&&r.central.bytes===q.central_bytes&&r.central.comment_hex===""&&r.central.extra_fields.length===0&&r.local.extra_fields.length===0&&r.local.offset===q.local&&r.local.bytes===q.data_start-q.local&&r.local.zip64===false&&r.data.offset===q.data_start&&r.data.bytes===q.compressed&&r.complete_local_range.offset===q.local&&r.complete_local_range.bytes===q.complete_local_extent,"every original central/local/compressed extent "+i);
  const dd=r.descriptor;need(dd&&dd.offset===q.data_end&&dd.bytes===16&&dd.signature===true&&dd.zip64===false&&dd.crc32===q.crc32&&dd.compressed_bytes===q.compressed&&dd.uncompressed_bytes===q.expanded&&typeof dd.complete_hex==="string"&&dd.complete_hex.length===32,"whole original signed16-byte descriptor "+i);
 }
 need(equal(s.complete_local_order,plan.complete_original_members.slice().sort((a,b)=>a.complete_producer_ZIP_metadata.local-b.complete_producer_ZIP_metadata.local).map(r=>r.ordinal)),"complete original local order");
 return true;
}
function member(token,index,r,bytes){
 const d=data(token),m=d.plan.complete_original_members[index],q=m?.complete_producer_ZIP_metadata;
 need(m&&bytes instanceof Uint8Array&&equal(U.identity(bytes),m.expected_identity)&&equal(r.expanded,m.expected_identity),"full original expanded bytes and expected SHA "+index);
 need(r.ordinal===index&&r.name===m.name&&r.name_hex===m.name_hex&&r.directory===false&&r.method===8&&r.flags===8&&r.crc32===q.crc32&&r.compressed.bytes===q.compressed&&r.whole_raw_DEFLATE_consumed_bytes===q.compressed&&Number.isSafeInteger(r.whole_raw_DEFLATE_consumed_bits)&&Math.ceil(r.whole_raw_DEFLATE_consumed_bits/8)===q.compressed&&r.complete_original_bytes_preserved===true&&r.archived_code_executed===false,"entire original member receipt "+index);
 return freeze(JSON.parse(JSON.stringify(r)));
}
function pending(token){
 const d=data(token);return{schema:"heptatorch.public.tensor3908.saved188-source-pending.v1",status:"HOLD_ROOT_DURABLE_START_REQUIRED_NO_MEMBERS_DECODED",fixed_profile:profilePin,complete_plan:d.planPin,census:d.plan.census,complete_saved_prerequisites:d.profile.fixed_publications,complete_input_pins:d.profile.required_inputs,complete_source_checks:d.checks,source_check_count:d.checks.length,actual_ZIP_parts_read:0,actual_members_decoded:0,Root_GO:null,Root_START:null,original_failure_reclassified:false,actual_native_or_Torch_executed:false,public_tensor_qualified:false};
}
return Object.freeze({prepare,data,structure,member,pending,equal,identity,pin,exact,parse,freeze,profilePin});
}
