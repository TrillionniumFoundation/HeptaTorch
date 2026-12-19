function createMain3870Original840Receiver(S){
 "use strict";
 const {U,UTF8,need,equal,same,fact,integer,copy,canonical,parse,physical,contained,fixed,L,contract,gate}=S;
 const PREFIX="main3870-actual48-8/",PART_ROLE="main3870-complete-original-byte-range",WINDOW_ROLE="main3870-complete-window-index",META_ROLE="main3870-complete-archive-receipt-metadata";
 const META_NAMES=["source-admission/source-proof.json","complete-ZIP-readback.json","complete-original-archive.json","selection-diagnostic.json","complete-selection.json","complete-TAR-readback.json","complete-original-input-binding.json","original-inline-plan.json","original-inline-export-result.json","complete-inline-archive-binding.json","actual-full-report-links.json","complete-official-custody.json","complete-transport-plan.json","result.json",...["before","after"].flatMap(phase=>["run","jobs","artifacts","artifact"].map(name=>"official/"+phase+"/"+name+".json"))];
 let received=false;
 const id=x=>({bytes:x.bytes,sha256:x.sha256}),number=x=>String(x).padStart(4,"0"),two=x=>String(x).padStart(2,"0");
 function keys(value,names,label){need(value&&typeof value==="object"&&!Array.isArray(value),label+" object");equal(Object.keys(value).sort(),names.slice().sort(),label+" exact fields");}
 function flags(value,yes,no,label){for(const k of yes)need(value[k]===true,label+" true "+k);for(const k of no)need(value[k]===false,label+" false "+k);}
 function emit(capture,event){const value=copy(event),returned=capture(value);need(returned===undefined,"synchronous capture before storage; no asynchronous callback");}
 function jsonBytes(bytes,label){const raw=UTF8.decode(bytes);same(U.identity(raw),U.identity(bytes),label+" strict reversible UTF8");return {raw,value:parse(raw,label)};}
 function rowOne(rows,predicate,label){const selected=rows.filter(x=>predicate(x.value));need(selected.length===1,label+" one complete row");return selected[0].value;}
 function chunkGroup(log,member){const rows=log.chunks.filter(x=>x.value.original_member===member);need(rows.length>0,"declared stream exists "+member);return rows;}
 function decodeStream(log,descriptor,capture,used,maximum){
  const member=descriptor.member,role=descriptor.role,expected=descriptor.complete_identity||descriptor.identity;
  need(typeof member==="string"&&member.startsWith(PREFIX)&&!used.has(member),"one exact source-bound stream "+member);
  fact(expected,maximum,"stream "+member);used.add(member);
  const decoded=S.strict.decodeChunks(log.chunks,member,role,expected,{chunkCharacters:L.chunk_characters,chunkMetadata:true,maximumPayloadBytes:maximum,maximumEncodedCharacters:L.maximum_encoded_characters});
  const rows=decoded.chunks,encoded=rows.map(x=>x.value.encoded).join("");
  if(descriptor.compressed_identity)same(decoded.proof.compressed_identity,descriptor.compressed_identity,"original descriptor compressed identity "+member);
  if(descriptor.encoded_characters!==undefined)need(encoded.length===descriptor.encoded_characters,"whole encoded extent "+member);
  if(descriptor.chunk_count!==undefined)need(rows.length===descriptor.chunk_count,"whole original chunk count "+member);
  if(descriptor.complete_stream_file){
   const rendered=rows.map(x=>canonical(x.value)+"\n").join("");
   need(/^[\x00-\x7f]*$/.test(rendered),"exact original ASCII stored stream representation");
   same(U.identity(rendered),descriptor.complete_stream_file,"whole original JSONL stream bytes "+member);
  }
  const receipt={member,role,complete_identity:id(expected),compressed_identity:id(decoded.proof.compressed_identity),encoded_identity:U.identity(encoded),encoded_characters:encoded.length,chunk_count:rows.length,original_chunk_lines:rows.map(x=>x.line),source_log:id(log.complete_log),complete_original_descriptor:copy(descriptor),complete_decoder_proof:copy(decoded.proof)};
  emit(capture,{kind:"original_stream",member,encoded,receipt});
  return {bytes:decoded.bytes,receipt};
 }
 function join(parts,total,label){const out=new Uint8Array(total);let at=0;for(const part of parts){out.set(part,at);at+=part.length;}need(at===total,label+" whole reconstructed byte extent");return out;}
 function checkRange(part,index,at,total,meta){
  const expectedKeys=meta?["index","start","end_exclusive","member","role","identity","compressed_identity","encoded_characters","chunk_count"]:["member","role","complete_identity","compressed_identity","encoded_characters","chunk_count","stream_file","complete_stream_file","index","start","end_exclusive"];
  keys(part,expectedKeys,"complete original range");
  need(part.index===index&&part.start===at,"exact original range ordinal/start");
  integer(part.end_exclusive,at,total,"range end");
  need(part.end_exclusive===Math.min(total,at+L.maximum_part_bytes),"complete deterministic900000-byte range");
  need(part.end_exclusive>at||total===0&&index===0,"only empty whole file permits zero range");
  const pin=meta?part.identity:part.complete_identity;fact(pin,L.maximum_part_bytes,"original range");need(pin.bytes===part.end_exclusive-at,"identity equals full interval extent");
  fact(part.compressed_identity,L.maximum_encoded_characters,"original compressed range");
  need(part.encoded_characters===4*Math.ceil(part.compressed_identity.bytes/3)&&part.chunk_count===Math.ceil(part.encoded_characters/L.chunk_characters),"full range Base64 and chunk extents");
  return part.end_exclusive;
 }
 function expectedOriginalObservation(values){
  S.originalMetadata(values.run,values.jobs,values.artifacts,values.artifact);
  return {original_run:values.run.id,original_job:values.jobs.jobs[0].id,run_attempt:1,head:values.run.head_sha,original_run_conclusion:"success",original_job_conclusion:"success",complete_original_steps:values.jobs.jobs[0].steps,complete_fixed_artifact:values.artifacts.artifacts[0],metadata_substituted_for_inner_reports:false};
 }
 function bindMetadata(metadata,log){
  const values=Object.fromEntries(META_NAMES.map(name=>[name,metadata[name].value]));
  const archive=values["complete-original-archive.json"],z=values["complete-ZIP-readback.json"],tar=values["complete-TAR-readback.json"];
  need(archive.schema==="heptatorch.main3870.streamed-linker.complete-attempted-native-evidence-archive.v1"&&archive.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE","exact original archive manifest schema/status");
  flags(archive,["independent_every_payload_readback","all_original_payloads_unchanged"],["earlier_failure_conclusions_changed","application_executed","Torch_executed","runtime_qualified"],"original archive scope");
  need(archive.qualification==="HOLD","original archive semantic HOLD preserved");same(archive.archive,fixed.original.gzip,"whole original gzip identity");
  need(Array.isArray(archive.complete_files)&&archive.complete_files.length===4385&&4385<=L.maximum_original_file_count,"all4385 complete archive records");
  const table=new Map();
  for(const row of archive.complete_files){
   keys(row,["path","identity","mode","physical"],"original archive file");contained(row.path,"whole original archive");
   need(!table.has(row.path),"unique original archive path");fact(row.identity,L.maximum_tar_bytes,"whole archive member");integer(row.mode,0,4095,"original permission word");
   physical(row.physical,row.identity.bytes,"complete original physical file",false);need((row.physical.st_mode&4095)===row.mode,"original permission/physical mode agreement");
   table.set(row.path,row);
  }
  equal([...table.keys()],[...table.keys()].sort(),"complete archive path order");
  const selected=S.selectedPaths.map(path=>{const row=table.get(path);need(!!row,"every exact case/context original exists "+path);fact(row.identity,L.maximum_member_bytes,"whole selected member");return row;});
  need(selected.reduce((n,x)=>n+x.identity.bytes,0)===112578843&&112578843<=L.maximum_all_window_original_bytes,"all112578843 selected bytes within unchanged cumulative bound");
  need(z.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&z.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY","whole original ZIP producer receipt");
  same(z.ZIP,fixed.original.ZIP,"ZIP producer full identity");need(z.member_count===4,"exact four ZIP members");
  equal(Object.keys(z.complete_members).sort(),contract.zip_members.slice().sort(),"complete original ZIP names");
  flags(z,["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full"],["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_failure_reclassified"],"producer ZIP receipt claims");
  same(z.complete_members["complete-evidence.tar.gz"].identity,fixed.original.gzip,"whole gzip ZIP member");
  for(const [member,path]of [["complete-archive.json","complete-original-archive.json"],["complete-export-plan.json","original-inline-plan.json"],["export-result.json","original-inline-export-result.json"]])same(z.complete_members[member].identity,metadata[path].identity,"independently recovered complete ZIP metadata member "+member);
  need(tar.schema==="heptatorch.main3870.actual48-8.complete-tar-readback.v1"&&tar.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&tar.original_file_count===4385&&tar.whole_payloads_read===4385,"whole original TAR producer receipt");
  same(tar.original_archive_identity,fixed.original.gzip,"TAR receipt input gzip");same(tar.complete_gzip_identity,fixed.original.gzip,"complete gzip readback identity");
  same(tar.complete_materialized_TAR_identity,fixed.original.TAR,"entire610703360-byte materialized TAR identity");
  need(tar.exact_uncompressed_tar_bytes===fixed.original.TAR.bytes&&tar.exact_uncompressed_tar_bytes<=L.maximum_tar_bytes,"unchanged whole TAR byte boundary");
  physical(tar.complete_materialized_TAR_physical,fixed.original.TAR.bytes,"producer materialized TAR physical",true);
  flags(tar,["all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","complete_selected_independent_readbacks","uncompressed_identity_bound_by_fixed_complete_gzip"],["compiler_executed","native_executed","original_failure_changed","uncompressed_identity_previously_known"],"whole original TAR receipt");
  need(Array.isArray(tar.complete_original_files)&&tar.complete_original_files.length===4385,"all4385 original TAR readback records");
  let cursor=0;
  for(let n=0;n<4385;n++){
   const original=archive.complete_files[n],r=tar.complete_original_files[n];
   equal({path:r.path,identity:r.original_identity,mode:r.original_mode,physical:r.original_physical},original,"whole original TAR row binds original manifest");
   need(r.archive_header_offset===cursor&&typeof r.complete_header_hex==="string"&&/^(?:[a-f0-9]{2})+$/.test(r.complete_header_hex)&&r.complete_header_hex.length%1024===0,"whole declared TAR header span");
   need(r.payload_offset===cursor+r.complete_header_hex.length/2&&r.payload_bytes===original.identity.bytes&&r.alignment_bytes===(512-original.identity.bytes%512)%512&&r.next_offset===r.payload_offset+r.payload_bytes+r.alignment_bytes,"complete original TAR contiguous payload and padding intervals");
   cursor=r.next_offset;
  }
  need(tar.complete_zero_end_and_record_padding_bytes===fixed.original.TAR.bytes-cursor&&tar.complete_zero_end_and_record_padding_bytes>=1024,"whole reported TAR ending and EOF extent");
  equal(tar.selected_complete_originals,Object.fromEntries(selected.map(x=>[x.path,x.identity])),"every complete selected TAR payload identity");
  const selection=values["complete-selection.json"],expectedGroups=S.exactGroups().map(g=>{
   const rows=g.required.map(path=>table.get(path)),total=rows.reduce((n,r)=>n+r.identity.bytes,0);
   need(rows.length<=L.maximum_selected_file_count,"logical group original count bound");
   return {...g,complete_original_rows:rows,whole_original_bytes:total,logical_group_may_span_transport_windows:total>L.maximum_selected_original_bytes};
  });
  equal(selection,{schema:"heptatorch.main3870.complete-application-window-selection.v1",complete_archive_file_count:4385,complete_windows:expectedGroups,complete_selected_original_file_count:840,complete_native_cases:112,complete_case_wire_original_files:784,complete_context_and_reference_files:56,cumulative_whole_original_bytes:112578843,all_original_paths_once:true,logical_selection_groups:9,transport_windows_are_derived_from_complete_actual_bytes:true,original_single_receipt_window_limits_preserved:true,original_inline79_receiver_unchanged:true,native_reexecuted:false,Torch_reexecuted:false,qualifier_reexecuted:false,archived_code_executed:false,qualification:"TRANSPORT_PLAN_ONLY"},"entire independently rebuilt original logical selection");
  const diag=values["selection-diagnostic.json"],dg=S.exactGroups().map(g=>({logical_group:g,complete_present_original_rows:g.required.map(path=>table.get(path)),missing_original_paths:[],actual_complete_present_bytes:g.required.reduce((n,path)=>n+table.get(path).identity.bytes,0),complete_over_member_bound:[]}));
  equal(diag,{schema:"heptatorch.main3870.original-selection-diagnostic.v1",complete_original_archive_file_count:4385,complete_logical_groups:dg,exact_required_original_file_count:840,actual_present_original_files:840,complete_missing_original_paths:[],actual_present_original_bytes:112578843,complete_limits:L,cumulative_byte_bound_pass:true,all_original_file_bytes_known_from_full_manifest:true,original_payloads_received:false,native_reexecuted:false,qualification:"MANIFEST_ONLY"},"whole original selection diagnostic, without recasting manifest as payload");
  const inputs=archive.complete_fixed_inputs,suffix="/"+contract.original_namespace+"/contract.json",matches=Object.keys(inputs).filter(x=>x.endsWith(suffix));
  need(matches.length===1,"one original producer contract physical source");const root=matches[0].slice(0,-suffix.length);
  need(root.startsWith("/")&&!root.endsWith("/")&&!root.includes("\\")&&root.slice(1).split("/").every(x=>x&&x!=="."&&x!==".."),"canonical original producer workspace");
  const expectedInputs={};
  for(const [prefix,field]of [[root+"/"+contract.original_base_relative_path,"base_inputs"],[root+"/"+contract.original_namespace,"local_inputs"],[root,"repository_inputs"]]){
   for(const [name,pin]of Object.entries(gate[field])){const path=prefix+"/"+name;if(expectedInputs[path])equal(expectedInputs[path],pin,"one original fixed input identity");expectedInputs[path]=pin;}
  }
  expectedInputs[matches[0]]=U.identity(S.sources["original_gate_contract.json"]);
  equal(Object.keys(inputs).sort(),Object.keys(expectedInputs).sort(),"all and only complete original producer inputs");
  for(const [path,pin]of Object.entries(expectedInputs)){const row=inputs[path];keys(row,["bytes","sha256","mode","stat"],"whole original input custody");same(row,pin,"whole original fixed input");physical(row.stat,pin.bytes,"original fixed input physical",false);integer(row.mode,0,4095,"original input mode");need((row.stat.st_mode&4095)===row.mode,"original input permissions");}
  equal(values["complete-original-input-binding.json"],{complete_original_input_count:Object.keys(expectedInputs).length,original_workspace:root,original_base_input_count:Object.keys(gate.base_inputs).length,original_local_input_count:Object.keys(gate.local_inputs).length,original_repository_input_count:Object.keys(gate.repository_inputs).length,every_original_input_identity_matches_fixed_contract:true,original_physical_records_preserved:true,extracted_files_claimed_as_original_physical_files:false},"whole independent original input binding");
  const inline=values["original-inline-plan.json"],exported=values["original-inline-export-result.json"];
  same(metadata["original-inline-plan.json"].identity,contract.original_export_plan,"entire original79 inline export plan");equal(exported,contract.original_export_result,"complete original inline export result");
  need(inline.schema==="heptatorch.main3870.streamed-linker.complete-report-export-plan.v1"&&inline.complete_files.length===79,"whole original79 inline plan");
  for(const file of inline.complete_files){const row=table.get(file.path);need(!!row,"original inline path exists");same(row.identity,file.complete_identity,"whole native inline original");equal(row.physical,file.complete_original_physical,"same original inline physical record");}
  for(const side of ["a","b"])same(table.get("cold/"+side+"/native/build.json").identity,contract.complete_original_build_report_identities[side],"original actual build report source pin "+side);
  equal(values["complete-inline-archive-binding.json"],{status:"PASS_ORIGINAL79_INLINE_TO_COMPLETE_ARCHIVE_IDENTITY",original_plan:metadata["original-inline-plan.json"].identity,original_export_result:metadata["original-inline-export-result.json"].identity,complete_matched_original_files:79,original_full_reports_truncated:false,native_reexecuted:false,qualification:"TRANSPORT_ONLY"},"whole original79-to-archive report");
  const phases={};
  for(const phase of ["before","after"]){phases[phase]=Object.fromEntries(["run","jobs","artifacts","artifact"].map(name=>[name,values["official/"+phase+"/"+name+".json"]]));expectedOriginalObservation(phases[phase]);}
  equal(phases.before,phases.after,"every complete original official value before/after");
  const observation=expectedOriginalObservation(phases.before),custody=values["complete-official-custody.json"];
  equal(custody,{schema:"heptatorch.main3870.original-archive-receipt-official-custody.v1",before:phases.before,after:phases.after,before_observation:observation,after_observation:observation,whole_terminal_metadata_unchanged:true,original_outcomes_unchanged:true,current_receiving_context:S.context("prepare"),native_reexecuted:false,qualification:"TRANSPORT_ONLY"},"whole original official custody report");
  const sp=values["source-admission/source-proof.json"];
  equal(sp,rowOne(log.records,x=>x.status==="PASS_COMPLETE_MAIN3870_ARCHIVE_RECEIVER_SOURCE_ONLY","logged source report"),"complete original source report is exactly the logged value");equal(sp.complete_original_metadata,observation,"all source-proof original official fields");
  flags(sp,["original_download_and_ZIP_code_unchanged","original_gzip_TAR_only_schema_edits"],["original_generic_controls_reexecuted","archive_received","native_reexecuted","Torch_reexecuted","qualifier_reexecuted"],"source-only producer proof");
  need(sp.exact_case_files===784&&sp.exact_context_files===56&&sp.qualification==="SOURCE_ONLY","original source-only scope");
  const plan=values["complete-transport-plan.json"];same(metadata["complete-transport-plan.json"].identity,fixed.expected_plan,"complete original plan");
  need(plan.schema==="heptatorch.main3870.complete-original-window-plan.v1"&&plan.qualification==="TRANSPORT_ONLY","exact original transport plan schema/scope");
  same(plan.source_contract,fixed.source_contract,"whole source contract binding");equal(plan.prepare_context,S.context("prepare"),"complete original prepare context");
  need(plan.original_run===fixed.original.run_id&&plan.original_head===fixed.original.head&&plan.original_artifact===fixed.original.artifact_id,"plan original execution");
  same(plan.original_ZIP,fixed.original.ZIP,"plan originalZIP");same(plan.original_gzip,fixed.original.gzip,"plan originalgzip");equal(plan.per_window_limits,L,"every original window bound retained");
  need(plan.complete_original_file_count===4385&&plan.complete_selected_original_file_count===840&&plan.complete_actual_native_cases===112&&plan.complete_case_original_files===784&&plan.complete_context_original_files===56&&plan.complete_selected_original_bytes===112578843,"whole actual plan population");
  flags(plan,["no_original_bytes_truncated","no_archived_code_executed"],["native_reexecuted","Torch_reexecuted","qualifier_reexecuted"],"transport plan");
  need(plan.complete_windows.length===8&&plan.complete_windows.length<=L.maximum_windows,"eight fixed original windows");equal(plan.complete_windows.flatMap(x=>x.complete_original_file_ordinals),Array.from({length:840},(_,i)=>i),"all840 original file ordinals exactly once");
  let plannedChunks=0,plannedChars=0,plannedStreams=0,plannedBytes=0;
  for(let n=0;n<8;n++){
   const w=plan.complete_windows[n],observed=S.index.complete_window_stdout[n].result;
   need(w.index===n&&w.path==="windows/window-"+two(n)+".json"&&w.index_stream.member===PREFIX+"window-"+two(n)+"/index.json"&&w.index_stream.role===WINDOW_ROLE,"exact original window index paths/order");
   same(w.identity,observed.complete_window,"actual stdout window identity");same(w.index_stream.complete_identity,w.identity,"index stream whole identity");fact(w.identity,L.maximum_original_stream_bytes,"whole window index");
   need(w.complete_original_file_count===w.complete_original_file_ordinals.length&&w.complete_original_file_count===observed.complete_original_files&&w.complete_original_file_count>0&&w.complete_original_file_count<=L.maximum_selected_file_count,"full original window file count");
   need(w.complete_original_bytes===observed.complete_original_bytes&&w.complete_original_bytes<=L.maximum_selected_original_bytes&&w.complete_original_bytes+w.identity.bytes<=L.maximum_total_export_bytes,"all original raw window byte caps");
   need(w.complete_stream_count===observed.complete_streams&&w.complete_chunk_count===observed.complete_chunks&&w.complete_encoded_characters===observed.complete_encoded_characters&&w.complete_encoded_characters<=L.maximum_encoded_characters,"full actual window transport census");
   plannedChunks+=w.complete_chunk_count;plannedChars+=w.complete_encoded_characters;plannedStreams+=w.complete_stream_count;plannedBytes+=w.complete_original_bytes;
  }
  need(plannedChunks===1227&&plannedChars===9012272&&plannedStreams===892&&plannedBytes===112578843,"complete eight-window totals");
  const result=values["result.json"],links=values["actual-full-report-links.json"];
  need(result.schema==="heptatorch.main3870.complete-original-application-archive-receipt.v1"&&result.status==="PASS_COMPLETE_ORIGINAL3870_ARCHIVE_AND_APPLICATION_BYTES_PREPARED","complete original prepare report");
  need(result.original_run===fixed.original.run_id&&result.original_job===fixed.original.job_id&&result.original_head===fixed.original.head&&result.original_artifact===fixed.original.artifact_id,"original prepare execution identity");
  same(result.original_ZIP,fixed.original.ZIP,"prepare originalZIP");same(result.original_gzip,fixed.original.gzip,"prepare originalgzip");same(result.complete_original_TAR,fixed.original.TAR,"prepare completeTAR");
  need(result.complete_original_file_count===4385&&result.complete_selected_original_file_count===840&&result.complete_case_wire_original_files===784&&result.complete_context_original_files===56&&result.complete_original_selected_bytes===112578843&&result.actual_window_count===8,"whole prepared populations");
  same(result.complete_window_plan,fixed.expected_plan,"prepare whole window plan");same(result.original_full_report_links,metadata["actual-full-report-links.json"].identity,"complete original relationship report, including any failure");
  const originalRelationshipState=Object.prototype.hasOwnProperty.call(links,"status")?links.status:"COMPLETE_ORIGINAL_REPORT_RELATIONSHIPS_ONLY";
  need(result.original_report_relationships_state===originalRelationshipState,"preserve original relationship status without promoting UNKNOWN");
  equal(result.original_report_actual_counts,links.complete_actual_counts===undefined?null:links.complete_actual_counts,"preserve exact original relationship counts");
  equal(result.current_context,S.context("prepare"),"prepare current context");
  flags(result,["whole_ZIP_and_every_TAR_payload_received_by_producer","all_original_files_unchanged"],["host_received_entire_ZIP","host_received_application_payloads","archived_code_executed","original_qualifier_reexecuted","compiler_reexecuted","linker_reexecuted","native_reexecuted","Torch_reexecuted","application_qualification_recomputed"],"prepare full scope");
  need(result.qualification==="TRANSPORT_ONLY","original preparation not numeric qualification");
  return {plan,selected,originalRelationshipState,sourceInputCount:Object.keys(expectedInputs).length,originalPreparedResult:result,originalRelationshipReport:links};
 }
 async function receive(readLog,capture){
  need(!received,"one actual receiver call per fresh instance");received=true;
  need(typeof readLog==="function"&&typeof capture==="function","complete fixed input reader and synchronous capture");
  emit(capture,{kind:"start",source_admission:S.sourceAdmission,expected_census:fixed.expected_census,decoder_executed:false});
  const prepareRow=fixed.logs.find(x=>x.job_name==="prepare");let prepare=S.parseLog(await readLog(copy(prepareRow.whole_log)),prepareRow);
  let used=new Set(),streamReceipts=[],metadata={};
  const metaDecoded=decodeStream(prepare,{member:PREFIX+"metadata-index.json",role:"main3870-complete-metadata-index",complete_identity:fixed.expected_metadata_index},capture,used,L.maximum_original_stream_bytes);
  streamReceipts.push(metaDecoded.receipt);
  const metaJSON=jsonBytes(metaDecoded.bytes,"entire metadata index"),metaIndex=metaJSON.value;
  emit(capture,{kind:"complete_metadata_index",path:"metadata-index.json",raw:metaJSON.raw,identity:id(fixed.expected_metadata_index)});
  need(metaIndex.schema==="heptatorch.main3870.complete-archive-receipt-metadata-index.v1"&&metaIndex.original_artifact===fixed.original.artifact_id&&metaIndex.qualification==="TRANSPORT_ONLY","exact original metadata index");
  same(metaIndex.original_ZIP,fixed.original.ZIP,"metadata whole originalZIP");equal(metaIndex.complete_files.map(x=>x.path),META_NAMES,"all22 original metadata names and order");
  let metadataBytes=0;
  for(let ordinal=0;ordinal<META_NAMES.length;ordinal++){
   const file=metaIndex.complete_files[ordinal];keys(file,["path","identity","extracted_physical","complete_parts"],"complete metadata file");
   fact(file.identity,L.maximum_new_proof_bytes,"whole metadata file");physical(file.extracted_physical,file.identity.bytes,"metadata extracted physical",true);
   need(Array.isArray(file.complete_parts)&&file.complete_parts.length===Math.max(1,Math.ceil(file.identity.bytes/L.maximum_part_bytes)),"whole metadata interval population");
   let at=0;const bytes=[],hash=S.SHA.create();
   for(let i=0;i<file.complete_parts.length;i++){
    const part=file.complete_parts[i];at=checkRange(part,i,at,file.identity.bytes,true);
    need(part.member===PREFIX+"metadata/"+number(ordinal)+"/part-"+number(i)+".bin"&&part.role===META_ROLE,"exact original metadata member path/role");
    const d=decodeStream(prepare,part,capture,used,L.maximum_part_bytes);streamReceipts.push(d.receipt);hash.update(d.bytes);bytes.push(d.bytes);
   }
   need(at===file.identity.bytes,"complete original metadata EOF");same(hash.finish(),file.identity,"incremental whole metadata SHA256");
   const restored=jsonBytes(join(bytes,file.identity.bytes,"metadata"),"whole metadata "+file.path);
   metadata[file.path]={raw:restored.raw,value:restored.value,identity:id(file.identity)};
   emit(capture,{kind:"complete_metadata_file",ordinal,path:file.path,raw:restored.raw,identity:id(file.identity),complete_original_file:copy(file)});
   metadataBytes+=file.identity.bytes;need(metadataBytes<=L.maximum_selected_original_bytes,"whole original64MiB metadata set bound");
  }
  need(metadataBytes===metaIndex.complete_original_bytes&&used.size===38&&streamReceipts.reduce((n,r)=>n+r.chunk_count,0)===109&&streamReceipts.reduce((n,r)=>n+r.encoded_characters,0)===1428812,"all exact prepare metadata bytes/streams/chunks/encoded extent");
  equal([...new Set(prepare.chunks.map(x=>x.value.original_member))].sort(),[...used].sort(),"no missing or unconsumed prepare stream");
  const preparedExport=rowOne(prepare.records,x=>x.status==="PASS_COMPLETE_MAIN3870_ARCHIVE_PREPARE_METADATA_EXPORT","metadata export result");
  equal(preparedExport,S.index.prepare.result.complete_metadata_export,"complete original metadata export stdout");
  equal(rowOne(prepare.records,x=>x.status==="PASS_COMPLETE_ORIGINAL3870_ARCHIVE_AND_APPLICATION_BYTES_PREPARED","whole prepare stdout"),S.index.prepare.result,"whole original prepare stdout");
  const bound=bindMetadata(metadata,prepare),plan=bound.plan,selected=bound.selected;
  const originalRelationship=copy(bound.originalRelationshipReport),originalPrepared=copy(bound.originalPreparedResult),metadataWhole=Object.fromEntries(META_NAMES.map(n=>[n,metadata[n].identity]));
  emit(capture,{kind:"prepared_metadata_admission",complete_metadata_files:metadataWhole,complete_metadata_bytes:metadataBytes,complete_plan:id(fixed.expected_plan),complete_original_selected_rows:selected,producer_whole_ZIP_TAR_report_bound:true,host_independently_read_original_ZIP_TAR:false,original_relationship_state:bound.originalRelationshipState});
  metadata=null;prepare=null;
  const completeFiles=[],windows=[];
  for(let index=0;index<8;index++){
   const logRow=fixed.logs.find(x=>x.job_name==="window ("+index+")"),log=S.parseLog(await readLog(copy(logRow.whole_log)),logRow),planRow=plan.complete_windows[index],windowUsed=new Set();
   const decodedIndex=decodeStream(log,planRow.index_stream,capture,windowUsed,L.maximum_original_stream_bytes);streamReceipts.push(decodedIndex.receipt);
   const parsedIndex=jsonBytes(decodedIndex.bytes,"whole original window index"),document=parsedIndex.value,files=document.complete_files;
   need(Array.isArray(files),"whole window file list");
   const expected={schema:"heptatorch.main3870.complete-original-window.v1",index,original_run:fixed.original.run_id,original_job:fixed.original.job_id,original_head:fixed.original.head,original_artifact:fixed.original.artifact_id,original_ZIP:fixed.original.ZIP,original_gzip:fixed.original.gzip,complete_receiver_contract:id(fixed.source_contract),prepare_context:S.context("prepare"),complete_files:files,complete_original_file_count:files.length,complete_original_bytes:files.reduce((n,x)=>n+x.identity.bytes,0),all_original_file_fields_preserved:true,native_reexecuted:false,qualifier_reexecuted:false,Torch_reexecuted:false,qualification:"TRANSPORT_ONLY"};
   equal(document,expected,"entire original window document, every field retained");equal(files.map(x=>x.ordinal),planRow.complete_original_file_ordinals,"whole ordered original file window");
   need(files.length===planRow.complete_original_file_count&&document.complete_original_bytes===planRow.complete_original_bytes,"original window byte/file population");
   emit(capture,{kind:"complete_window_index",index,raw:parsedIndex.raw,identity:id(planRow.identity)});
   const firstStream=streamReceipts.length-1;
   for(const file of files){
    keys(file,["ordinal","path","identity","original_mode","complete_original_physical","extracted_physical","extracted_path","parts","bytes_are_original","extracted_physical_is_original"],"complete original application file");
    need(file.ordinal===completeFiles.length&&file.path===S.selectedPaths[file.ordinal],"all840 original file ordinals/paths with no gaps or duplicate");
    const original=selected[file.ordinal];same(file.identity,original.identity,"whole original selected file identity");
    equal({path:file.path,identity:file.identity,mode:file.original_mode,physical:file.complete_original_physical},original,"every complete original manifest field retained");
    physical(file.extracted_physical,file.identity.bytes,"independent extracted file",true);
    need(file.extracted_path==="originals/"+file.path&&file.bytes_are_original===true&&file.extracted_physical_is_original===false,"exact extraction source and physical provenance distinction");
    need(Array.isArray(file.parts)&&file.parts.length===Math.max(1,Math.ceil(file.identity.bytes/L.maximum_part_bytes)),"every complete original file interval");
    let at=0;const hash=S.SHA.create(),parts=[];
    for(let i=0;i<file.parts.length;i++){
     const part=file.parts[i];at=checkRange(part,i,at,file.identity.bytes,false);
     need(part.member===PREFIX+"files/"+number(file.ordinal)+"/part-"+number(i)+".bin"&&part.role===PART_ROLE&&part.stream_file==="streams/file-"+number(file.ordinal)+"-part-"+number(i)+".jsonl","exact original byte-range path/role and complete stored JSONL name");
     const d=decodeStream(log,part,capture,windowUsed,L.maximum_part_bytes);streamReceipts.push(d.receipt);hash.update(d.bytes);parts.push(d.receipt.member);
    }
    need(at===file.identity.bytes,"entire original application file EOF");same(hash.finish(),file.identity,"every actual whole original application file SHA256");
    const receipt={ordinal:file.ordinal,path:file.path,identity:id(file.identity),complete_original_manifest_row:copy(original),complete_original_transport_row:copy(file),receiving_window:index,source_log:id(logRow.whole_log),complete_original_stream_members:parts,complete_original_bytes_received:true,whole_original_SHA256_and_EOF_verified:true,original_case_semantics_recomputed:false};
    completeFiles.push(receipt);emit(capture,{kind:"complete_original_file",receipt});
   }
   const here=streamReceipts.slice(firstStream);
   need(windowUsed.size===planRow.complete_stream_count&&here.length===planRow.complete_stream_count&&here.reduce((n,x)=>n+x.chunk_count,0)===planRow.complete_chunk_count&&here.reduce((n,x)=>n+x.encoded_characters,0)===planRow.complete_encoded_characters,"all exact window stream/chunk/encoded counts");
   equal([...new Set(log.chunks.map(x=>x.value.original_member))].sort(),[...windowUsed].sort(),"no missing or unconsumed original window stream");
   const originalResult=rowOne(log.records,x=>x.schema==="heptatorch.main3870.complete-original-window-result.v1","whole original window result");
   equal(originalResult,S.index.complete_window_stdout[index].result,"entire original window result");
   equal(originalResult.current_context,S.context("window"),"exact same receiving run/head/attempt workflow");
   const receipt={index,job:logRow.job_id,original_job_conclusion:logRow.job_conclusion,source_log:logRow.whole_log,complete_window:id(planRow.identity),complete_result:originalResult,complete_finalization:log.original_finalization,exact_BOM_prefix_observations:log.BOM_prefix_observations,whole_original_files:files.length,whole_original_bytes:document.complete_original_bytes,all_original_window_streams_received:true,original_finalization_changed:false};
   windows.push(receipt);emit(capture,{kind:"complete_window",receipt});
  }
  need(completeFiles.length===840&&completeFiles.reduce((n,x)=>n+x.identity.bytes,0)===112578843,"entire840-file original population and byte extent");
  need(streamReceipts.length===930&&new Set(streamReceipts.map(x=>x.member)).size===930&&streamReceipts.reduce((n,x)=>n+x.chunk_count,0)===1336&&streamReceipts.reduce((n,x)=>n+x.encoded_characters,0)===10441084,"all930 complete original streams and1336 actual chunks");
  const result={schema:"heptatorch.main3870.complete-original840-host-receipt.v1",status:fixed.expected_actual_receipt_status,source_admission:S.sourceAdmission,receiving_run:fixed.receiving,receiving_run_conclusion:"failure",original_window2_finalization_failure_preserved:true,original_window2_finalization:copy(S.index.complete_window_stdout[2].original_finalization),complete_official_sources:fixed.official_sources,complete_original_logs:fixed.logs,original_producing_run:fixed.original,complete_original_metadata_index:id(fixed.expected_metadata_index),complete_metadata_files:metadataWhole,complete_metadata_original_bytes:metadataBytes,complete_transport_plan:id(fixed.expected_plan),complete_actual_file_count:840,complete_actual_original_bytes:112578843,complete_native_case_count:112,complete_case_file_count:784,complete_context_file_count:56,complete_files:completeFiles,complete_windows:windows,complete_stream_receipts:streamReceipts,complete_stream_count:930,complete_chunk_count:1336,complete_encoded_characters:10441084,original_prepared_result:originalPrepared,original_full_report_links:originalRelationship,host_received_all840_original_file_bytes:true,producer_whole_ZIP_and_all4385_TAR_members_report_bound:true,host_independently_received_original_ZIP:false,host_independently_received_entire_TAR:false,all_original_failure_records_preserved:true,original_application_semantics_recomputed:false,original_qualifier_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,archive_reencoded:false,qualification:"HOLD_COMPLETE_ORIGINAL_APPLICATION_SEMANTIC_REVIEW",checks:S.getChecks()};
  emit(capture,{kind:"complete_result",result});
  return copy(result);
 }
 return Object.freeze({receive,bindMetadata,checkRange,metadataNames:META_NAMES.slice()});
}