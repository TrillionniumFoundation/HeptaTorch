function reviewMain3908Fixed1071Window3Ledger(input,U,parseJSON){
"use strict";
const checks=[];function need(v,s){if(!v)throw Error("fixed1071 window3 actual ledger: "+s);checks.push(s);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const identity=p=>({bytes:p.bytes,sha256:p.sha256});
const pinEq=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const data={},parseStats={};for(const [name,pin]of Object.entries(input.pins)){const raw=input.complete_raw[name];need(typeof raw==="string"&&eq(U.identity(raw),identity(pin)),"entire frozen "+name);const parsed=parseJSON(raw);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless original metadata "+name);data[name]=parsed.value;parseStats[name]=parsed.stats;}
const t=data.terminal,w=data.window,q=data.IO,o=data.outer,a=data.actual_input,s=data.START,b=data.bundle;
need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===3,"one exact byte-only window3 terminal");
need(w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===3&&w.actual_job===155998393466,"entire original window3 and actual producer job");
need(o.status===t.status&&o.complete_result.operation==="receive-exact-original-window","one explicit original-window operation");
const inner={...o.complete_result.complete_result};delete inner.complete_terminal;
need(eq(inner,t)&&pinEq(o.complete_result.complete_result.complete_terminal,input.pins.terminal),"entire outer inner result equals frozen terminal");
need(eq(o.complete_bundle,b)&&pinEq(b.complete_START,input.pins.START)&&pinEq(b.complete_actual_input,input.pins.actual_input),"complete pre-execution bundle and actual input");
need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===3&&eq(Object.keys(a.window_input.prior_part_receipt_pins),["704"])&&pinEq(a.window_input.prior_part_receipt_pins["704"],input.pins.prior704),"independent START and exact real previous-part704 dependency");
need(pinEq(s.complete_prior_part704_index,input.pins.prior704)&&pinEq(b.complete_prior_part704_index,input.pins.prior704)&&pinEq(o.complete_prior_part704.complete_index,input.pins.prior704)&&o.complete_prior_part704.complete_raw===input.complete_raw.prior704&&eq(o.complete_prior_part704.complete_identity,identity(input.pins.prior704)),"entire prior704 raw index preserved in START bundle input and outer");
need(s.status==="START"&&s.window===3&&s.actual_run===50555634386&&s.actual_job===155998393466&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false,"exact durable single-attempt START");
need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status==="GO_ONE_ORIGINAL_WINDOW3_EXECUTION"&&data.root_GO.authorized_executor==="/root/native_failure_and_env_peer"&&data.root_GO.source_preparation_commit==="30c767accc62f0ba25684fed63114fa0a1aaa08e"&&s.prior_windows_restarted===false&&s.next_window_started===false,"Root source authorization and adjacent-window isolation");
const bare={window:3,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:a.window_input.prior_part_receipt_pins,complete_host_profile:a.window_input.complete_host_profile};
need(eq(U.identity(JSON.stringify(bare)+"\n"),s.complete_input_identity)&&eq(s.complete_input_identity,t.complete_input_identity),"complete reviewed bare input identity");
need(eq(a.complete_profile,a.window_input.complete_host_profile)&&eq(a.complete_profile,s.complete_host_profile)&&eq(a.complete_profile,b.complete_profile)&&a.complete_profile.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4","same exact reviewed new profile");
need(o.complete_result.complete_source_identities.bounded_publication.blob_sha==="2769415cc0cb6a529419900c54347b204ebb152d"&&b.complete_loader.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909","one approved bounded read-capture change and unchanged loader");
need(eq(t.complete_official_originals,a.window_input.complete_official_pins),"all four complete original official inputs");
for(const name of ["run","jobs","artifacts","log"])need(eq(w.complete_official_input_identities[name],identity(t.complete_official_originals[name])),"whole official identity "+name);
need(pinEq(t.complete_window_result,input.pins.window)&&pinEq(t.complete_payload_IO,input.pins.IO),"frozen window and IO linked from terminal");
need(t.original_part_count===149&&t.finished_whole_file_count===126&&t.complete_part_indexes.length===149&&t.complete_finished_files.length===126&&w.complete_parts.length===149,"all149 original new parts and126 finishing whole files");
const p=o.complete_result.complete_plan_admission;
need(p.status==="PASS_COMPLETE_PREPARED_PLAN_METADATA_ONLY"&&p.checks===18443&&p.original_files===1071&&p.current_proof_files===15,"original complete plan remains metadata-only at admission");
const pw=p.complete_windows[3];
need(pw.parts===149&&pw.files===127&&pw.first_part===705&&pw.last_part===853&&pw.raw===17361068&&pw.encoded_before_delivery===2366768,"original fixed window plan census");
need(q.window===3&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,"complete payload IO with explicit closing-record boundary");
const events=q.complete_events,publications=events.filter(e=>e.operation==="complete_publish"),reads=events.filter(e=>e.operation==="complete_read"),byLabel=new Map();
need(events.length===604&&events.every((e,i)=>e.ordinal===i),"all604 sequential original IO events");
need(publications.length===427&&reads.length===177,"all427 payload publications and177 complete reads");
for(const e of publications){
 need(!byLabel.has(e.label)&&typeof e.label==="string"&&!e.label.startsWith("/")&&!e.label.split("/").some(x=>x===".."||x===""),"unique safe complete publication role "+e.label);
 need(["PASS_ENTIRE_REMOTE_READBACK","PASS_REUSED_AFTER_ENTIRE_READBACK"].includes(e.status)&&e.result.complete_remote_readback_verified===true&&e.expected_git_blob_sha===e.result.blob_sha&&eq(e.identity,identity(e.result)),"whole publication readback "+e.label);
 byLabel.set(e.label,e.result);
}
need(reads.every(e=>e.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"),"every complete payload read passed both identities");
need(publications.filter(e=>e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK").length===22&&publications.filter(e=>e.status==="PASS_ENTIRE_REMOTE_READBACK").length===405,"22 full-readback reuse and405 complete publication operations");
need(pinEq(byLabel.get("window-3/complete-delivery.json"),w.complete_delivery_proof)&&pinEq(byLabel.get("window-3/complete-index.json"),w.complete_index)&&pinEq(byLabel.get("window-3/complete-original-window.json"),input.pins.window),"full delivery/index/window records all preserved");
let bytes=0,caseFiles=0,caseBytes=0,partBytes=0;
const originalIndex=data.original_index;
need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===3&&originalIndex.complete_parts.length===149&&originalIndex.complete_files.length===127,"entire original127-file/149-part decoded index");
const incoming=data.prior704;
need(input.pins.prior704.blob_sha==="f6505928d0f82aedc36d902785a7424a7fe3120a"&&incoming.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&incoming.original_run===50555634386&&incoming.complete_part.ordinal===704&&incoming.complete_part.file_ordinal===688&&incoming.complete_part.part_index===0&&incoming.complete_part.window===2&&incoming.complete_start.blob_sha==="6327822768fabb2eaad5825e0f08a1967ba4a4d3"&&eq(incoming.complete_data_plan,t.complete_data_plan),"exact complete prior W2 index under same original plan");
need(incoming.complete_part.raw_identity.bytes===675000&&incoming.complete_part.raw_identity.sha256==="1bd233245085c88f7793cb391b04bbfd3a25e3cd1eb18508defa23015c3b1e9f"&&incoming.all_original_byte_hashes_and_roundtrip_verified===true&&incoming.native_or_application_qualified===false,"entire previously received prior704 byte identity and scope");
need(reads.filter(e=>pinEq(e.pin,input.pins.prior704)).length===1&&reads.filter(e=>pinEq(e.pin,incoming.complete_part.complete_canonical_base64_blob)).length===1&&!byLabel.has("raw-parts/0704.base64")&&!byLabel.has("window-3/part-index-0704.json"),"one saved prior index and base64 read, no prior byte re-publication or original stream");
const grouped=new Map([[688,[incoming.complete_part]]]);
for(let i=0;i<149;i++){
 const ordinal=705+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,"0"),planned=p.complete_files[r.file_ordinal];
 need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===3&&expected.window===3&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,"complete exact part coordinates "+ordinal);
 need(r.start===expected.start&&r.end_exclusive===expected.end_exclusive&&r.end_exclusive-r.start===r.raw_identity.bytes&&eq(r.raw_identity,expected.raw_identity)&&eq(r.complete_original_transport.complete_identity,r.raw_identity),"complete original arbitrary-byte extent and SHA "+ordinal);
 need(r.member===expected.member&&r.role===expected.role&&r.member==="original1071/"+planned.path+".part-"+String(r.part_index).padStart(4,"0")+".bin"&&r.complete_original_transport.member===r.member&&r.complete_original_transport.role===r.role,"full original member and transport role "+ordinal);
 need(r.complete_canonical_base64_identity.bytes===4*Math.ceil(r.raw_identity.bytes/3)&&r.raw_identity.bytes<=675000&&r.complete_canonical_base64_identity.bytes<=900000,"fixed canonical base64 and raw bounds "+ordinal);
 need(pinEq(byLabel.get("raw-parts/"+z+".base64"),r.complete_canonical_base64_blob)&&eq(identity(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity),"entire saved base64 identity "+ordinal);
 need(pinEq(byLabel.get("window-3/part-index-"+z+".json"),index.complete_index),"entire immutable part index "+ordinal);
 const tr=r.complete_original_transport;
 need(eq(tr.compressed_identity,expected.compressed_identity)&&tr.chunks===expected.chunk_count&&tr.producer_chunk_text_hash_and_roundtrip_fields_present===true&&tr.complete_original_chunk_fields_verified===true&&tr.complete_base64_and_deflate_extent_verified===true&&tr.Adler32_verified===true&&tr.whole_compressed_and_raw_SHA256_verified===true,"all original transport predicates retained "+ordinal);
 if(!grouped.has(r.file_ordinal))grouped.set(r.file_ordinal,[]);
 grouped.get(r.file_ordinal).push(r);partBytes+=r.raw_identity.bytes;
}
for(let i=0;i<126;i++){
 const ordinal=688+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,"0");
 need(f.ordinal===ordinal&&planned.ordinal===ordinal&&indexFile.ordinal===ordinal&&planned.kind===f.kind&&planned.path===f.path&&eq(planned.complete_identity,f.complete_original_identity)&&eq(indexFile.complete_identity,planned.complete_identity),"whole original plan and decoded index binding "+ordinal);
 need(group.length===planned.complete_part_count&&group[0].ordinal===planned.first_part_ordinal&&group.at(-1).ordinal===planned.last_part_ordinal&&group.every((r,j)=>r.part_index===j&&r.ordinal===planned.first_part_ordinal+j),"all original whole-file intervals available "+ordinal);
 let offset=0;for(const r of group){need(r.start===offset,"whole-file contiguous interval "+ordinal+"/"+r.part_index);offset=r.end_exclusive;}
 need(offset===f.complete_original_identity.bytes,"whole original file exact EOF "+ordinal);
 need(pinEq(byLabel.get("whole-files/"+z+".json"),f.complete_receipt)&&f.complete_receipt.complete_remote_readback_verified===true,"whole immutable complete-file receipt "+ordinal);
 bytes+=f.complete_original_identity.bytes;if(planned.case_priority){caseFiles++;caseBytes+=f.complete_original_identity.bytes;}
}
const joined=data.first_whole_receipt;
need(pinEq(input.pins.first_whole_receipt,t.complete_finished_files[0].complete_receipt)&&joined.schema==="heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1"&&joined.status==="PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY"&&joined.ordinal===688&&eq(joined.complete_original_identity,p.complete_files[688].complete_identity)&&eq(joined.complete_parts,grouped.get(688)),"entire actual incoming whole688 receipt combines original704 and new705..711");
need(joined.original_mode===originalIndex.complete_files[0].original_mode&&eq(joined.original_physical,originalIndex.complete_files[0].original_physical)&&joined.whole_file_SHA_and_EOF_verified===true&&joined.arbitrary_bytes_not_assumed_UTF8===true&&joined.whole_file_buffer_allocated===false&&joined.native_or_application_qualified===false,"whole688 complete physical lexemes and original byte-only constraints");
const deferred=grouped.get(814),outgoing=data.part853;
need(grouped.size===127&&deferred.length===1&&deferred[0].ordinal===853&&p.complete_files[814].first_part_ordinal===853&&p.complete_files[814].last_part_ordinal===856&&p.complete_files[814].complete_part_count===4,"file814 is incomplete and deferred across W3/W4");
need(!t.complete_finished_files.some(f=>f.ordinal===814)&&!byLabel.has("whole-files/0814.json"),"no fabricated whole-file814 completion");
need(outgoing.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&outgoing.original_run===50555634386&&eq(outgoing.complete_part,deferred[0])&&pinEq(outgoing.complete_start,input.pins.START)&&pinEq(input.pins.part853,t.complete_part_indexes.at(-1).complete_index),"complete durable prior853 index for W4");
need(bytes===17361068&&partBytes===17361068&&bytes===partBytes+incoming.complete_part.raw_identity.bytes-deferred[0].raw_identity.bytes&&incoming.complete_part.raw_identity.bytes===675000&&deferred[0].raw_identity.bytes===675000&&caseFiles===0&&caseBytes===0,"all new plus incoming minus deferred original bytes exactly accounted");
need(w.checks===765&&w.complete_checks.length===765&&w.all_parts_persisted===true,"all765 actual window transport checks preserved");
const e=w.complete_original_delivery_EOF;
need(w.complete_encoded_characters===2378224&&w.complete_raw_bytes_including_index_and_proof===17589218&&e.complete_encoded_characters_including_all_indices_and_proof===2378224&&e.complete_raw_bytes_including_index_and_proof===17589218&&e.complete_raw_part_bytes===17361068&&e.complete_files_including_index_and_proof===129&&e.complete_chunk_count===272,"actual complete encoded/raw/files/chunks census");
need(w.complete_encoded_characters<=4194304&&w.complete_raw_bytes_including_index_and_proof<=67108864&&e.complete_whole_file_reference_bytes_including_index_and_proof<=67108864&&e.complete_files_including_index_and_proof<=256,"unchanged4MiB/64MiB/256 aggregate limits");
need(o.complete_loader_input_reads.length===25&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status==="PASS_COMPLETE_BYTES_AND_GIT")&&o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins.prior704)).length===1,"all25 complete source, input and wrapper prior-index reads");
need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_and2_restarted===false&&o.window4_started===false,"all original failures and byte-only scope retained");
return{schema:"heptatorch.main3908.fixed1071.window3.complete-ledger.v1",status:"PASS_COMPLETE_ACTUAL_WINDOW3_METADATA_AND_BYTE_RECEIPTS_ONLY",actual_cell:"g2:171",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,complete_lossless_parse_statistics:parseStats,source_publication:"30c767accc62f0ba25684fed63114fa0a1aaa08e",authorization_publication:"1cff210c9302f119cab0373752bea72436b3d882",original_run:50555634386,original_job:155998393466,window:3,first_file:688,last_file:813,first_part:705,last_part:853,original_parts:149,original_files:126,original_referenced_files:127,original_bytes:bytes,original_part_bytes:partBytes,received_previous_part704:input.pins.prior704,complete_joined_whole688:input.pins.first_whole_receipt,deferred_original_file:814,window4_prior_part853:input.pins.part853,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:25,complete_payload_reads:177,complete_payload_publications:427,complete_reused_publications_after_whole_readback:22,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_and2_restarted:false,window4_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};
}
