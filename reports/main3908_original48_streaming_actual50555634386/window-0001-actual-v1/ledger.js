function reviewMain3908Fixed1071Window1Ledger(input,U,parseJSON){
"use strict";
const checks=[];function need(v,s){if(!v)throw Error("fixed1071 window1 actual ledger: "+s);checks.push(s);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const identity=p=>({bytes:p.bytes,sha256:p.sha256});
const pinEq=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const data={};for(const [name,pin]of Object.entries(input.pins)){const raw=input.complete_raw[name];need(typeof raw==="string"&&eq(U.identity(raw),identity(pin)),"entire frozen "+name);data[name]=parseJSON(raw).value;}
const t=data.terminal,w=data.window,q=data.IO,o=data.outer,a=data.actual_input,s=data.START,b=data.bundle;
need(t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===1,"one exact byte-only window1 terminal");
need(w.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&w.window===1&&w.actual_job===155998393432,"entire original window1 and actual producer job");
need(o.status===t.status&&o.complete_result.operation==="receive-exact-original-window","one explicit original-window operation");
const inner={...o.complete_result.complete_result};delete inner.complete_terminal;
need(eq(inner,t)&&pinEq(o.complete_result.complete_result.complete_terminal,input.pins.terminal),"entire outer inner result equals frozen terminal");
need(eq(o.complete_bundle,b)&&pinEq(b.complete_START,input.pins.START)&&pinEq(b.complete_actual_input,input.pins.actual_input),"complete pre-execution bundle and actual input");
need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===1&&Object.keys(a.window_input.prior_part_receipt_pins).length===0,"independent START and no previous-part dependency");
need(s.status==="START"&&s.window===1&&s.actual_run===50555634386&&s.actual_job===155998393432&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false,"exact durable single-attempt START");
need(s.root_GO_source_commit==="6cf7aff4134fe678c416530ece2b228524139364"&&s.window0_restarted===false&&s.window2_authorized===false,"Root source authorization and adjacent-window isolation");
const bare={window:1,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:{},complete_host_profile:a.window_input.complete_host_profile};
need(eq(U.identity(JSON.stringify(bare)+"\n"),s.complete_input_identity)&&eq(s.complete_input_identity,t.complete_input_identity),"complete reviewed bare input identity");
need(eq(a.complete_profile,a.window_input.complete_host_profile)&&eq(a.complete_profile,s.complete_host_profile)&&eq(a.complete_profile,b.complete_profile)&&a.complete_profile.blob_sha==="a636b0411235bbf580bd80773c77b1f3bfa35af4","same exact reviewed new profile");
need(o.complete_result.complete_source_identities.bounded_publication.blob_sha==="2769415cc0cb6a529419900c54347b204ebb152d"&&b.complete_loader.blob_sha==="62cd382bc8ecc14f78ff9cefc76409fb210bf909","one approved bounded read-capture change and unchanged loader");
need(eq(t.complete_official_originals,a.window_input.complete_official_pins),"all four complete original official inputs");
for(const name of ["run","jobs","artifacts","log"])need(eq(w.complete_official_input_identities[name],identity(t.complete_official_originals[name])),"whole official identity "+name);
need(pinEq(t.complete_window_result,input.pins.window)&&pinEq(t.complete_payload_IO,input.pins.IO),"frozen window and IO linked from terminal");
need(t.original_part_count===254&&t.finished_whole_file_count===254&&t.complete_part_indexes.length===254&&t.complete_finished_files.length===254&&w.complete_parts.length===254,"all254 original parts and whole files");
const p=o.complete_result.complete_plan_admission;
need(p.status==="PASS_COMPLETE_PREPARED_PLAN_METADATA_ONLY"&&p.checks===18443&&p.original_files===1071&&p.current_proof_files===15,"original complete plan remains metadata-only at admission");
const pw=p.complete_windows[1];
need(pw.parts===254&&pw.files===254&&pw.first_part===254&&pw.last_part===507&&pw.raw===22317228&&pw.encoded_before_delivery===1523780,"original fixed window plan census");
need(q.window===1&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,"complete payload IO with explicit closing-record boundary");
const events=q.complete_events,publications=events.filter(e=>e.operation==="complete_publish"),reads=events.filter(e=>e.operation==="complete_read"),byLabel=new Map();
need(events.length===1095&&events.every((e,i)=>e.ordinal===i),"all1095 sequential original IO events");
need(publications.length===765&&reads.length===330,"all765 payload publications and330 complete reads");
for(const e of publications){
 need(!byLabel.has(e.label)&&typeof e.label==="string"&&!e.label.startsWith("/")&&!e.label.split("/").some(x=>x===".."||x===""),"unique safe complete publication role "+e.label);
 need(["PASS_ENTIRE_REMOTE_READBACK","PASS_REUSED_AFTER_ENTIRE_READBACK"].includes(e.status)&&e.result.complete_remote_readback_verified===true&&e.expected_git_blob_sha===e.result.blob_sha&&eq(e.identity,identity(e.result)),"whole publication readback "+e.label);
 byLabel.set(e.label,e.result);
}
need(reads.every(e=>e.status==="PASS_ENTIRE_BYTES_AND_BOTH_IDENTITIES"),"every complete payload read passed both identities");
need(publications.filter(e=>e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK").length===71&&publications.filter(e=>e.status==="PASS_ENTIRE_REMOTE_READBACK").length===694,"71 full-readback reuse and694 complete publication operations");
need(pinEq(byLabel.get("window-1/complete-delivery.json"),w.complete_delivery_proof)&&pinEq(byLabel.get("window-1/complete-index.json"),w.complete_index)&&pinEq(byLabel.get("window-1/complete-original-window.json"),input.pins.window),"full delivery/index/window records all preserved");
let bytes=0,caseFiles=0,caseBytes=0;
for(let i=0;i<254;i++){
 const ordinal=i+254,f=t.complete_finished_files[i],r=w.complete_parts[i],index=t.complete_part_indexes[i],planned=p.complete_files[ordinal],z=String(ordinal).padStart(4,"0");
 need(f.ordinal===ordinal&&r.ordinal===ordinal&&r.file_ordinal===ordinal&&r.part_index===0&&r.window===1&&index.ordinal===ordinal&&index.file_ordinal===ordinal&&index.part_index===0,"complete exact part/file ordinal "+ordinal);
 need(planned.ordinal===ordinal&&planned.kind===f.kind&&planned.path===f.path&&planned.complete_part_count===1&&planned.first_part_ordinal===ordinal&&planned.last_part_ordinal===ordinal&&eq(planned.complete_identity,f.complete_original_identity),"whole original plan binding "+ordinal);
 need(r.start===0&&r.end_exclusive===f.complete_original_identity.bytes&&eq(r.raw_identity,f.complete_original_identity)&&eq(r.complete_original_transport.complete_identity,r.raw_identity),"one complete original byte extent and SHA "+ordinal);
 need(r.member==="original1071/"+f.path+".part-0000.bin"&&r.role==="complete-fixed-main3908-original-byte-part"&&r.complete_original_transport.member===r.member&&r.complete_original_transport.role===r.role,"full original member and transport role "+ordinal);
 need(r.complete_canonical_base64_identity.bytes===4*Math.ceil(r.raw_identity.bytes/3)&&r.raw_identity.bytes<=675000&&r.complete_canonical_base64_identity.bytes<=900000,"fixed canonical base64 and raw bounds "+ordinal);
 need(pinEq(byLabel.get("raw-parts/"+z+".base64"),r.complete_canonical_base64_blob)&&eq(identity(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity),"entire saved base64 identity "+ordinal);
 need(pinEq(byLabel.get("window-1/part-index-"+z+".json"),index.complete_index)&&pinEq(byLabel.get("whole-files/"+z+".json"),f.complete_receipt),"entire immutable index and whole-file receipts "+ordinal);
 const transport=r.complete_original_transport;
 need(transport.producer_chunk_text_hash_and_roundtrip_fields_present===true&&transport.complete_original_chunk_fields_verified===true&&transport.complete_base64_and_deflate_extent_verified===true&&transport.Adler32_verified===true&&transport.whole_compressed_and_raw_SHA256_verified===true,"all original transport predicates retained "+ordinal);
 bytes+=f.complete_original_identity.bytes;if(planned.case_priority){caseFiles++;caseBytes+=f.complete_original_identity.bytes;}
}
need(bytes===22317228&&w.complete_parts.reduce((s,r)=>s+r.raw_identity.bytes,0)===bytes,"all22317228 original bytes are exactly represented");
need(w.checks===998&&w.complete_checks.length===998&&w.all_parts_persisted===true,"all998 actual window transport checks preserved");
const e=w.complete_original_delivery_EOF;
need(w.complete_encoded_characters===1534816&&w.complete_raw_bytes_including_index_and_proof===22677417&&e.complete_encoded_characters_including_all_indices_and_proof===1534816&&e.complete_raw_bytes_including_index_and_proof===22677417&&e.complete_files_including_index_and_proof===256&&e.complete_chunk_count===295,"actual complete encoded/raw/files/chunks census");
need(w.complete_encoded_characters<=4194304&&w.complete_raw_bytes_including_index_and_proof<=67108864&&e.complete_whole_file_reference_bytes_including_index_and_proof<=67108864&&e.complete_files_including_index_and_proof<=256,"unchanged4MiB/64MiB/256 aggregate limits");
need(o.complete_loader_input_reads.length===24&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status==="PASS_COMPLETE_BYTES_AND_GIT"),"all24 complete source and wrapper input reads");
need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_window0_restarted===false&&o.window2_started===false,"all original failures and byte-only scope retained");
return{schema:"heptatorch.main3908.fixed1071.window1.complete-ledger.v1",status:"PASS_COMPLETE_ACTUAL_WINDOW1_METADATA_AND_BYTE_RECEIPTS_ONLY",actual_cell:"g2:55",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,source_publication:"6cf7aff4134fe678c416530ece2b228524139364",original_run:50555634386,original_job:155998393432,window:1,first_file:254,last_file:507,original_parts:254,original_files:254,original_bytes:bytes,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:24,complete_payload_reads:330,complete_payload_publications:765,complete_reused_publications_after_whole_readback:71,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,window0_restarted:false,window2_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};
}
