function reviewMain3908Fixed1071Window2Ledger(input,U,parseJSON){
"use strict";
const checks=[];function need(v,s){if(!v)throw Error("fixed1071 window2 actual ledger: "+s);checks.push(s);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const identity=p=>({bytes:p.bytes,sha256:p.sha256});
const pinEq=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const data={};for(const [name,pin]of Object.entries(input.pins)){const raw=input.complete_raw[name];need(typeof raw==="string"&&eq(U.identity(raw),identity(pin)),"entire frozen "+name);data[name]=parseJSON(raw).value;}
const t=data.terminal,w=data.window,q=data.IO,o=data.outer,a=data.actual_input,s=data.START,b=data.bundle;
need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===2,"one exact byte-only window2 terminal");
need(w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===2&&w.actual_job===155998393565,"entire original window2 and actual producer job");
need(o.status===t.status&&o.complete_result.operation==="receive-exact-original-window","one explicit original-window operation");
const inner={...o.complete_result.complete_result};delete inner.complete_terminal;
need(eq(inner,t)&&pinEq(o.complete_result.complete_result.complete_terminal,input.pins.terminal),"entire outer inner result equals frozen terminal");
need(eq(o.complete_bundle,b)&&pinEq(b.complete_START,input.pins.START)&&pinEq(b.complete_actual_input,input.pins.actual_input),"complete pre-execution bundle and actual input");
need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===2&&Object.keys(a.window_input.prior_part_receipt_pins).length===0,"independent START and no previous-part dependency");
need(s.status==="START"&&s.window===2&&s.actual_run===50555634386&&s.actual_job===155998393565&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false,"exact durable single-attempt START");
need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status==="GO_ONE_ORIGINAL_WINDOW2_EXECUTION"&&data.root_GO.authorized_executor==="/root/native_failure_and_env_peer"&&data.root_GO.source_preparation_commit==="fedeff38a9c9c6fd9e770f080eb47aa2792fbcee"&&s.prior_windows_restarted===false&&s.next_window_started===false,"Root source authorization and adjacent-window isolation");
const bare={window:2,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:{},complete_host_profile:a.window_input.complete_host_profile};
need(eq(U.identity(JSON.stringify(bare)+"\n"),s.complete_input_identity)&&eq(s.complete_input_identity,t.complete_input_identity),"complete reviewed bare input identity");
need(eq(a.complete_profile,a.window_input.complete_host_profile)&&eq(a.complete_profile,s.complete_host_profile)&&eq(a.complete_profile,b.complete_profile)&&a.complete_profile.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4","same exact reviewed new profile");
need(o.complete_result.complete_source_identities.bounded_publication.blob_sha==="2769415cc0cb6a529419900c54347b204ebb152d"&&b.complete_loader.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909","one approved bounded read-capture change and unchanged loader");
need(eq(t.complete_official_originals,a.window_input.complete_official_pins),"all four complete original official inputs");
for(const name of ["run","jobs","artifacts","log"])need(eq(w.complete_official_input_identities[name],identity(t.complete_official_originals[name])),"whole official identity "+name);
need(pinEq(t.complete_window_result,input.pins.window)&&pinEq(t.complete_payload_IO,input.pins.IO),"frozen window and IO linked from terminal");
need(t.original_part_count===197&&t.finished_whole_file_count===180&&t.complete_part_indexes.length===197&&t.complete_finished_files.length===180&&w.complete_parts.length===197,"all197 original parts and180 finishing whole files");
const p=o.complete_result.complete_plan_admission;
need(p.status==="PASS_COMPLETE_PREPARED_PLAN_METADATA_ONLY"&&p.checks===18443&&p.original_files===1071&&p.current_proof_files===15,"original complete plan remains metadata-only at admission");
const pw=p.complete_windows[2];
need(pw.parts===197&&pw.files===181&&pw.first_part===508&&pw.last_part===704&&pw.raw===27597167&&pw.encoded_before_delivery===3178380,"original fixed window plan census");
need(q.window===2&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,"complete payload IO with explicit closing-record boundary");
const events=q.complete_events,publications=events.filter(e=>e.operation==="complete_publish"),reads=events.filter(e=>e.operation==="complete_read"),byLabel=new Map();
need(events.length===859&&events.every((e,i)=>e.ordinal===i),"all859 sequential original IO events");
need(publications.length===577&&reads.length===282,"all577 payload publications and282 complete reads");
for(const e of publications){
 need(!byLabel.has(e.label)&&typeof e.label==="string"&&!e.label.startsWith("/")&&!e.label.split("/").some(x=>x===".."||x===""),"unique safe complete publication role "+e.label);
 need(["PASS_ENTIRE_REMOTE_READBACK","PASS_REUSED_AFTER_ENTIRE_READBACK"].includes(e.status)&&e.result.complete_remote_readback_verified===true&&e.expected_git_blob_sha===e.result.blob_sha&&eq(e.identity,identity(e.result)),"whole publication readback "+e.label);
 byLabel.set(e.label,e.result);
}
need(reads.every(e=>e.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"),"every complete payload read passed both identities");
need(publications.filter(e=>e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK").length===81&&publications.filter(e=>e.status==="PASS_ENTIRE_REMOTE_READBACK").length===496,"81 full-readback reuse and496 complete publication operations");
need(pinEq(byLabel.get("window-2/complete-delivery.json"),w.complete_delivery_proof)&&pinEq(byLabel.get("window-2/complete-index.json"),w.complete_index)&&pinEq(byLabel.get("window-2/complete-original-window.json"),input.pins.window),"full delivery/index/window records all preserved");
let bytes=0,caseFiles=0,caseBytes=0,partBytes=0;
const originalIndex=data.original_index;
need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===2&&originalIndex.complete_parts.length===197&&originalIndex.complete_files.length===181,"entire original181-file/197-part decoded index");
const grouped=new Map();
for(let i=0;i<197;i++){
 const ordinal=508+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,"0"),planned=p.complete_files[r.file_ordinal];
 need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===2&&expected.window===2&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,"complete exact part coordinates "+ordinal);
 need(r.start===expected.start&&r.end_exclusive===expected.end_exclusive&&r.end_exclusive-r.start===r.raw_identity.bytes&&eq(r.raw_identity,expected.raw_identity)&&eq(r.complete_original_transport.complete_identity,r.raw_identity),"complete original arbitrary-byte extent and SHA "+ordinal);
 need(r.member===expected.member&&r.role===expected.role&&r.member==="original1071/"+planned.path+".part-"+String(r.part_index).padStart(4,"0")+".bin"&&r.complete_original_transport.member===r.member&&r.complete_original_transport.role===r.role,"full original member and transport role "+ordinal);
 need(r.complete_canonical_base64_identity.bytes===4*Math.ceil(r.raw_identity.bytes/3)&&r.raw_identity.bytes<=675000&&r.complete_canonical_base64_identity.bytes<=900000,"fixed canonical base64 and raw bounds "+ordinal);
 need(pinEq(byLabel.get("raw-parts/"+z+".base64"),r.complete_canonical_base64_blob)&&eq(identity(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity),"entire saved base64 identity "+ordinal);
 need(pinEq(byLabel.get("window-2/part-index-"+z+".json"),index.complete_index),"entire immutable part index "+ordinal);
 const tr=r.complete_original_transport;
 need(eq(tr.compressed_identity,expected.compressed_identity)&&tr.chunks===expected.chunk_count&&tr.producer_chunk_text_hash_and_roundtrip_fields_present===true&&tr.complete_original_chunk_fields_verified===true&&tr.complete_base64_and_deflate_extent_verified===true&&tr.Adler32_verified===true&&tr.whole_compressed_and_raw_SHA256_verified===true,"all original transport predicates retained "+ordinal);
 if(!grouped.has(r.file_ordinal))grouped.set(r.file_ordinal,[]);
 grouped.get(r.file_ordinal).push(r);partBytes+=r.raw_identity.bytes;
}
for(let i=0;i<180;i++){
 const ordinal=508+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,"0");
 need(f.ordinal===ordinal&&planned.ordinal===ordinal&&indexFile.ordinal===ordinal&&planned.kind===f.kind&&planned.path===f.path&&eq(planned.complete_identity,f.complete_original_identity)&&eq(indexFile.complete_identity,planned.complete_identity),"whole original plan and decoded index binding "+ordinal);
 need(group.length===planned.complete_part_count&&group[0].ordinal===planned.first_part_ordinal&&group.at(-1).ordinal===planned.last_part_ordinal&&group.every((r,j)=>r.part_index===j&&r.ordinal===planned.first_part_ordinal+j),"all original whole-file intervals available "+ordinal);
 let offset=0;for(const r of group){need(r.start===offset,"whole-file contiguous interval "+ordinal+"/"+r.part_index);offset=r.end_exclusive;}
 need(offset===f.complete_original_identity.bytes,"whole original file exact EOF "+ordinal);
 need(pinEq(byLabel.get("whole-files/"+z+".json"),f.complete_receipt)&&f.complete_receipt.complete_remote_readback_verified===true,"whole immutable complete-file receipt "+ordinal);
 bytes+=f.complete_original_identity.bytes;if(planned.case_priority){caseFiles++;caseBytes+=f.complete_original_identity.bytes;}
}
const deferred=grouped.get(688),prior=data.part704;
need(grouped.size===181&&deferred.length===1&&deferred[0].ordinal===704&&p.complete_files[688].first_part_ordinal===704&&p.complete_files[688].last_part_ordinal===711&&p.complete_files[688].complete_part_count===8,"file688 is incomplete and deferred across W2/W3");
need(!t.complete_finished_files.some(f=>f.ordinal===688)&&!byLabel.has("whole-files/0688.json"),"no fabricated whole-file688 completion");
need(prior.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&prior.original_run===50555634386&&eq(prior.complete_part,deferred[0])&&pinEq(prior.complete_start,input.pins.START)&&pinEq(input.pins.part704,t.complete_part_indexes.at(-1).complete_index),"complete durable prior704 index for W3");
need(bytes===26922167&&partBytes===27597167&&partBytes-bytes===675000&&caseFiles===164&&caseBytes===13804103,"all complete and deferred original bytes exactly accounted");
need(w.checks===936&&w.complete_checks.length===936&&w.all_parts_persisted===true,"all936 actual window transport checks preserved");
const e=w.complete_original_delivery_EOF;
need(w.complete_encoded_characters===3189664&&w.complete_raw_bytes_including_index_and_proof===27884878&&e.complete_encoded_characters_including_all_indices_and_proof===3189664&&e.complete_raw_bytes_including_index_and_proof===27884878&&e.complete_raw_part_bytes===27597167&&e.complete_files_including_index_and_proof===183&&e.complete_chunk_count===347,"actual complete encoded/raw/files/chunks census");
need(w.complete_encoded_characters<=4194304&&w.complete_raw_bytes_including_index_and_proof<=67108864&&e.complete_whole_file_reference_bytes_including_index_and_proof<=67108864&&e.complete_files_including_index_and_proof<=256,"unchanged4MiB/64MiB/256 aggregate limits");
need(o.complete_loader_input_reads.length===24&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status==="PASS_COMPLETE_BYTES_AND_GIT"),"all24 complete source and wrapper input reads");
need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_restarted===false&&o.window3_started===false,"all original failures and byte-only scope retained");
return{schema:"heptatorch.main3908.fixed1071.window2.complete-ledger.v1",status:"PASS_COMPLETE_ACTUAL_WINDOW2_METADATA_AND_BYTE_RECEIPTS_ONLY",actual_cell:"g2:136",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,source_publication:"fedeff38a9c9c6fd9e770f080eb47aa2792fbcee",original_run:50555634386,original_job:155998393565,window:2,first_file:508,last_file:687,first_part:508,last_part:704,original_parts:197,original_files:180,original_referenced_files:181,original_bytes:bytes,original_part_bytes:partBytes,deferred_original_file:688,window3_prior_part704:input.pins.part704,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:24,complete_payload_reads:282,complete_payload_publications:577,complete_reused_publications_after_whole_readback:81,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_restarted:false,window3_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};
}
