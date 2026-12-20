function deriveMain3908Window4ActualLedger(parent,U){
"use strict";
const expectedParent={bytes:17299,sha256:"5d6cacc038203a84b3ea576eb72551b09d86fbca76f816ff3f54cb466655ae6a"};
if(JSON.stringify(U.identity(parent))!==JSON.stringify(expectedParent))throw Error("exact full published W3 ledger required");
const requests=[
  {
    "label": "entry",
    "before": "reviewMain3908Fixed1071Window3Ledger",
    "after": "reviewMain3908Fixed1071Window4Ledger"
  },
  {
    "label": "error context",
    "before": "fixed1071 window3 actual ledger: ",
    "after": "fixed1071 window4 actual ledger: "
  },
  {
    "label": "terminal",
    "before": "need(t.status===\"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY\"&&t.window===3,\"one exact byte-only window3 terminal\");",
    "after": "need(t.status===\"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY\"&&t.window===4,\"one exact byte-only window4 terminal\");"
  },
  {
    "label": "producer job",
    "before": "need(w.status===\"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY\"&&w.window===3&&w.actual_job===155998393466,\"entire original window3 and actual producer job\");",
    "after": "need(w.status===\"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY\"&&w.window===4&&w.actual_job===155998393560,\"entire original window4 and actual producer job\");"
  },
  {
    "label": "actual input with sole prior853",
    "before": "need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===3&&eq(Object.keys(a.window_input.prior_part_receipt_pins),[\"704\"])&&pinEq(a.window_input.prior_part_receipt_pins[\"704\"],input.pins.prior704),\"independent START and exact real previous-part704 dependency\");",
    "after": "need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===4&&eq(Object.keys(a.window_input.prior_part_receipt_pins),[\"853\"])&&pinEq(a.window_input.prior_part_receipt_pins[\"853\"],input.pins.prior853),\"independent START and exact real previous-part853 dependency\");"
  },
  {
    "label": "prior853 whole metadata capture",
    "before": "need(pinEq(s.complete_prior_part704_index,input.pins.prior704)&&pinEq(b.complete_prior_part704_index,input.pins.prior704)&&pinEq(o.complete_prior_part704.complete_index,input.pins.prior704)&&o.complete_prior_part704.complete_raw===input.complete_raw.prior704&&eq(o.complete_prior_part704.complete_identity,identity(input.pins.prior704)),\"entire prior704 raw index preserved in START bundle input and outer\");",
    "after": "need(pinEq(s.complete_prior_part853_index,input.pins.prior853)&&pinEq(b.complete_prior_part853_index,input.pins.prior853)&&pinEq(o.complete_prior_part853.complete_index,input.pins.prior853)&&o.complete_prior_part853.complete_raw===input.complete_raw.prior853&&eq(o.complete_prior_part853.complete_identity,identity(input.pins.prior853)),\"entire prior853 raw index preserved in START bundle input and outer\");"
  },
  {
    "label": "durable START",
    "before": "need(s.status===\"START\"&&s.window===3&&s.actual_run===50555634386&&s.actual_job===155998393466&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false,\"exact durable single-attempt START\");",
    "after": "need(s.status===\"START\"&&s.window===4&&s.actual_run===50555634386&&s.actual_job===155998393560&&s.actual_attempt===1&&s.actual_head===\"a7453c6b8938297a9565c2a8e888c967635c18e2\"&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false&&s.no_original_log_reacquisition===true,\"exact durable single-attempt START\");"
  },
  {
    "label": "actual Root authorization shape",
    "before": "need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status===\"GO_ONE_ORIGINAL_WINDOW3_EXECUTION\"&&data.root_GO.authorized_executor===\"/root/native_failure_and_env_peer\"&&data.root_GO.source_preparation_commit===\"30c767accc62f0ba25684fed63114fa0a1aaa08e\"&&s.prior_windows_restarted===false&&s.next_window_started===false,\"Root source authorization and adjacent-window isolation\");",
    "after": "need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status===\"GO_ONE_ORIGINAL_WINDOW4_EXECUTION\"&&data.root_GO.executing_agent===\"/root/aux_cascade_review\"&&data.root_GO.W4_preparation_publication===\"6f6bb7336162bb0780ab9c98ad28741ae61576ed\"&&data.root_GO.previous_window_complete_publication===\"945ab586b2bca634e1797bc73a44e71f1b7cbd53\"&&s.source_preparation_publication===data.root_GO.W4_preparation_publication&&s.authorization_publication===\"ef20cc9ab7e1d0a05ccb881dd2601b669a52c2d2\"&&eq(data.root_GO.required_prior_parts,[853])&&eq(data.root_GO.new_part_range,[854,867])&&data.root_GO.new_part_count===14&&eq(data.root_GO.finishing_files,[814,815,816])&&data.root_GO.finishing_whole_bytes===4532732&&eq(data.root_GO.deferred_file_ordinals,[817])&&eq(data.root_GO.next_window_required_prior_parts,[862,863,864,865,866,867])&&s.prior_windows_restarted===false&&s.next_window_started===false,\"Root source authorization and adjacent-window isolation\");"
  },
  {
    "label": "bare identity",
    "before": "const bare={window:3,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:a.window_input.prior_part_receipt_pins,complete_host_profile:a.window_input.complete_host_profile};",
    "after": "const bare={window:4,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:a.window_input.prior_part_receipt_pins,complete_host_profile:a.window_input.complete_host_profile};"
  },
  {
    "label": "14 parts three finishes",
    "before": "need(t.original_part_count===149&&t.finished_whole_file_count===126&&t.complete_part_indexes.length===149&&t.complete_finished_files.length===126&&w.complete_parts.length===149,\"all149 original new parts and126 finishing whole files\");",
    "after": "need(t.original_part_count===14&&t.finished_whole_file_count===3&&t.complete_part_indexes.length===14&&t.complete_finished_files.length===3&&w.complete_parts.length===14,\"all14 original new parts and3 finishing whole files\");"
  },
  {
    "label": "plan window",
    "before": "const pw=p.complete_windows[3];",
    "after": "const pw=p.complete_windows[4];"
  },
  {
    "label": "fixed plan census",
    "before": "need(pw.parts===149&&pw.files===127&&pw.first_part===705&&pw.last_part===853&&pw.raw===17361068&&pw.encoded_before_delivery===2366768,\"original fixed window plan census\");",
    "after": "need(pw.parts===14&&pw.files===4&&pw.first_part===854&&pw.last_part===867&&pw.raw===7907732&&pw.encoded_before_delivery===3045000,\"original fixed window plan census\");"
  },
  {
    "label": "payload IO boundary",
    "before": "need(q.window===3&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,\"complete payload IO with explicit closing-record boundary\");",
    "after": "need(q.window===4&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,\"complete payload IO with explicit closing-record boundary\");"
  },
  {
    "label": "49 IO events",
    "before": "need(events.length===604&&events.every((e,i)=>e.ordinal===i),\"all604 sequential original IO events\");",
    "after": "need(events.length===49&&events.every((e,i)=>e.ordinal===i),\"all49 sequential original IO events\");"
  },
  {
    "label": "34 publications 15 reads",
    "before": "need(publications.length===427&&reads.length===177,\"all427 payload publications and177 complete reads\");",
    "after": "need(publications.length===34&&reads.length===15,\"all34 payload publications and15 complete reads\");"
  },
  {
    "label": "actual reuse census",
    "before": "need(publications.filter(e=>e.status===\"PASS_REUSED_AFTER_ENTIRE_READBACK\").length===22&&publications.filter(e=>e.status===\"PASS_ENTIRE_REMOTE_READBACK\").length===405,\"22 full-readback reuse and405 complete publication operations\");",
    "after": "need(publications.filter(e=>e.status===\"PASS_REUSED_AFTER_ENTIRE_READBACK\").length===0&&publications.filter(e=>e.status===\"PASS_ENTIRE_REMOTE_READBACK\").length===34,\"0 reused and34 complete publication operations\");"
  },
  {
    "label": "full current metadata preserved",
    "before": "need(pinEq(byLabel.get(\"window-3/complete-delivery.json\"),w.complete_delivery_proof)&&pinEq(byLabel.get(\"window-3/complete-index.json\"),w.complete_index)&&pinEq(byLabel.get(\"window-3/complete-original-window.json\"),input.pins.window),\"full delivery/index/window records all preserved\");",
    "after": "need(pinEq(byLabel.get(\"window-4/complete-delivery.json\"),w.complete_delivery_proof)&&pinEq(byLabel.get(\"window-4/complete-index.json\"),w.complete_index)&&pinEq(byLabel.get(\"window-4/complete-original-window.json\"),input.pins.window),\"full delivery/index/window records all preserved\");"
  },
  {
    "label": "original index population",
    "before": "need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===3&&originalIndex.complete_parts.length===149&&originalIndex.complete_files.length===127,\"entire original127-file/149-part decoded index\");",
    "after": "need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===4&&originalIndex.complete_parts.length===14&&originalIndex.complete_files.length===4,\"entire original4-file/14-part decoded index\");"
  },
  {
    "label": "incoming variable",
    "before": "const incoming=data.prior704;",
    "after": "const incoming=data.prior853;"
  },
  {
    "label": "exact incoming853 W3",
    "before": "need(input.pins.prior704.blob_sha===\"f6505928d0f82aedc36d902785a7424a7fe3120a\"&&incoming.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&incoming.original_run===50555634386&&incoming.complete_part.ordinal===704&&incoming.complete_part.file_ordinal===688&&incoming.complete_part.part_index===0&&incoming.complete_part.window===2&&incoming.complete_start.blob_sha===\"6327822768fabb2eaad5825e0f08a1967ba4a4d3\"&&eq(incoming.complete_data_plan,t.complete_data_plan),\"exact complete prior W2 index under same original plan\");",
    "after": "need(input.pins.prior853.blob_sha===\"2146b42244c2086a0ac8e19eec35125b08e6ab19\"&&incoming.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&incoming.original_run===50555634386&&incoming.complete_part.ordinal===853&&incoming.complete_part.file_ordinal===814&&incoming.complete_part.part_index===0&&incoming.complete_part.window===3&&incoming.complete_start.blob_sha===\"f2d7054664fd9ec38a3b33c926a32d3759e7c736\"&&eq(incoming.complete_data_plan,t.complete_data_plan),\"exact complete prior W3 index under same original plan\");"
  },
  {
    "label": "incoming byte identity",
    "before": "need(incoming.complete_part.raw_identity.bytes===675000&&incoming.complete_part.raw_identity.sha256===\"1bd233245085c88f7793cb391b04bbfd3a25e3cd1eb18508defa23015c3b1e9f\"&&incoming.all_original_byte_hashes_and_roundtrip_verified===true&&incoming.native_or_application_qualified===false,\"entire previously received prior704 byte identity and scope\");",
    "after": "need(incoming.complete_part.raw_identity.bytes===675000&&incoming.complete_part.raw_identity.sha256===\"328bdc9b119249b9708f67d0cc153b4330ca7a1e7211d8d50e7657e271c87e96\"&&incoming.all_original_byte_hashes_and_roundtrip_verified===true&&incoming.native_or_application_qualified===false,\"entire previously received prior853 byte identity and scope\");"
  },
  {
    "label": "one prior read only",
    "before": "need(reads.filter(e=>pinEq(e.pin,input.pins.prior704)).length===1&&reads.filter(e=>pinEq(e.pin,incoming.complete_part.complete_canonical_base64_blob)).length===1&&!byLabel.has(\"raw-parts/0704.base64\")&&!byLabel.has(\"window-3/part-index-0704.json\"),\"one saved prior index and base64 read, no prior byte re-publication or original stream\");",
    "after": "need(reads.filter(e=>pinEq(e.pin,input.pins.prior853)).length===1&&reads.filter(e=>pinEq(e.pin,incoming.complete_part.complete_canonical_base64_blob)).length===1&&!byLabel.has(\"raw-parts/0853.base64\")&&!byLabel.has(\"window-4/part-index-0853.json\"),\"one saved prior index and base64 read, no prior byte re-publication or original stream\");"
  },
  {
    "label": "group first whole814",
    "before": "const grouped=new Map([[688,[incoming.complete_part]]]);",
    "after": "const grouped=new Map([[814,[incoming.complete_part]]]);"
  },
  {
    "label": "14 iterations",
    "before": "for(let i=0;i<149;i++){",
    "after": "for(let i=0;i<14;i++){"
  },
  {
    "label": "new ordinal854",
    "before": " const ordinal=705+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,\"0\"),planned=p.complete_files[r.file_ordinal];",
    "after": " const ordinal=854+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,\"0\"),planned=p.complete_files[r.file_ordinal];"
  },
  {
    "label": "window4 part coordinates",
    "before": " need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===3&&expected.window===3&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,\"complete exact part coordinates \"+ordinal);",
    "after": " need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===4&&expected.window===4&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,\"complete exact part coordinates \"+ordinal);"
  },
  {
    "label": "current part index role",
    "before": " need(pinEq(byLabel.get(\"window-3/part-index-\"+z+\".json\"),index.complete_index),\"entire immutable part index \"+ordinal);",
    "after": " need(pinEq(byLabel.get(\"window-4/part-index-\"+z+\".json\"),index.complete_index),\"entire immutable part index \"+ordinal);"
  },
  {
    "label": "three whole files",
    "before": "for(let i=0;i<126;i++){",
    "after": "for(let i=0;i<3;i++){"
  },
  {
    "label": "whole ordinal814",
    "before": " const ordinal=688+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,\"0\");",
    "after": " const ordinal=814+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,\"0\");"
  },
  {
    "label": "joined complete814",
    "before": "need(pinEq(input.pins.first_whole_receipt,t.complete_finished_files[0].complete_receipt)&&joined.schema===\"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1\"&&joined.status===\"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY\"&&joined.ordinal===688&&eq(joined.complete_original_identity,p.complete_files[688].complete_identity)&&eq(joined.complete_parts,grouped.get(688)),\"entire actual incoming whole688 receipt combines original704 and new705..711\");",
    "after": "need(pinEq(input.pins.first_whole_receipt,t.complete_finished_files[0].complete_receipt)&&joined.schema===\"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1\"&&joined.status===\"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY\"&&joined.ordinal===814&&eq(joined.complete_original_identity,p.complete_files[814].complete_identity)&&eq(joined.complete_parts,grouped.get(814)),\"entire actual incoming whole814 receipt combines original853 and new854..856\");"
  },
  {
    "label": "joined physical lexemes",
    "before": "need(joined.original_mode===originalIndex.complete_files[0].original_mode&&eq(joined.original_physical,originalIndex.complete_files[0].original_physical)&&joined.whole_file_SHA_and_EOF_verified===true&&joined.arbitrary_bytes_not_assumed_UTF8===true&&joined.whole_file_buffer_allocated===false&&joined.native_or_application_qualified===false,\"whole688 complete physical lexemes and original byte-only constraints\");",
    "after": "need(joined.original_mode===originalIndex.complete_files[0].original_mode&&eq(joined.original_physical,originalIndex.complete_files[0].original_physical)&&joined.whole_file_SHA_and_EOF_verified===true&&joined.arbitrary_bytes_not_assumed_UTF8===true&&joined.whole_file_buffer_allocated===false&&joined.native_or_application_qualified===false,\"whole814 complete physical lexemes and original byte-only constraints\");"
  },
  {
    "label": "six outgoing metadata objects",
    "before": "const deferred=grouped.get(814),outgoing=data.part853;",
    "after": "const deferred=grouped.get(817),outgoing=[];"
  },
  {
    "label": "deferral817 not completed",
    "before": "need(grouped.size===127&&deferred.length===1&&deferred[0].ordinal===853&&p.complete_files[814].first_part_ordinal===853&&p.complete_files[814].last_part_ordinal===856&&p.complete_files[814].complete_part_count===4,\"file814 is incomplete and deferred across W3/W4\");",
    "after": "need(grouped.size===4&&deferred.length===6&&deferred.every((r,j)=>r.ordinal===862+j&&r.part_index===j)&&p.complete_files[817].first_part_ordinal===862&&p.complete_files[817].last_part_ordinal===881&&p.complete_files[817].complete_part_count===20&&p.complete_files[817].complete_identity.bytes===13179663&&p.complete_files[817].complete_identity.sha256===\"e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea\",\"file817 is incomplete and deferred across W4/W5\");"
  },
  {
    "label": "no fabricated whole817",
    "before": "need(!t.complete_finished_files.some(f=>f.ordinal===814)&&!byLabel.has(\"whole-files/0814.json\"),\"no fabricated whole-file814 completion\");",
    "after": "need(!t.complete_finished_files.some(f=>f.ordinal===817)&&!byLabel.has(\"whole-files/0817.json\"),\"no fabricated whole-file817 completion\");"
  },
  {
    "label": "six complete outgoing index bodies",
    "before": "need(outgoing.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&outgoing.original_run===50555634386&&eq(outgoing.complete_part,deferred[0])&&pinEq(outgoing.complete_start,input.pins.START)&&pinEq(input.pins.part853,t.complete_part_indexes.at(-1).complete_index),\"complete durable prior853 index for W4\");",
    "after": "for(let j=0;j<6;j++){const ordinal=862+j,key=\"part\"+ordinal,index=data[key],pin=input.pins[key],terminalIndex=t.complete_part_indexes.find(r=>r.ordinal===ordinal);need(index.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&index.original_run===50555634386&&eq(index.complete_part,deferred[j])&&pinEq(index.complete_start,input.pins.START)&&eq(index.complete_data_plan,t.complete_data_plan)&&index.all_original_byte_hashes_and_roundtrip_verified===true&&index.native_or_application_qualified===false&&pinEq(pin,terminalIndex.complete_index),\"complete durable prior\"+ordinal+\" index for W5\");outgoing.push({ordinal,complete_index:pin});}"
  },
  {
    "label": "whole byte accounting",
    "before": "need(bytes===17361068&&partBytes===17361068&&bytes===partBytes+incoming.complete_part.raw_identity.bytes-deferred[0].raw_identity.bytes&&incoming.complete_part.raw_identity.bytes===675000&&deferred[0].raw_identity.bytes===675000&&caseFiles===0&&caseBytes===0,\"all new plus incoming minus deferred original bytes exactly accounted\");",
    "after": "need(bytes===4532732&&partBytes===7907732&&bytes===partBytes+incoming.complete_part.raw_identity.bytes-deferred.reduce((n,r)=>n+r.raw_identity.bytes,0)&&incoming.complete_part.raw_identity.bytes===675000&&deferred.every(r=>r.raw_identity.bytes===675000)&&caseFiles===0&&caseBytes===0,\"all new plus incoming minus six deferred original bytes exactly accounted\");"
  },
  {
    "label": "actual418 checks",
    "before": "need(w.checks===765&&w.complete_checks.length===765&&w.all_parts_persisted===true,\"all765 actual window transport checks preserved\");",
    "after": "need(w.checks===418&&w.complete_checks.length===418&&w.all_parts_persisted===true,\"all418 actual window transport checks preserved\");"
  },
  {
    "label": "complete actual budget census",
    "before": "need(w.complete_encoded_characters===2378224&&w.complete_raw_bytes_including_index_and_proof===17589218&&e.complete_encoded_characters_including_all_indices_and_proof===2378224&&e.complete_raw_bytes_including_index_and_proof===17589218&&e.complete_raw_part_bytes===17361068&&e.complete_files_including_index_and_proof===129&&e.complete_chunk_count===272,\"actual complete encoded/raw/files/chunks census\");",
    "after": "need(w.complete_encoded_characters===3056632&&w.complete_raw_bytes_including_index_and_proof===7990264&&e.complete_encoded_characters_including_all_indices_and_proof===3056632&&e.complete_raw_bytes_including_index_and_proof===7990264&&e.complete_raw_part_bytes===7907732&&e.complete_files_including_index_and_proof===6&&e.complete_chunk_count===195,\"actual complete encoded/raw/files/chunks census\");"
  },
  {
    "label": "same25 complete source reads",
    "before": "need(o.complete_loader_input_reads.length===25&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status===\"PASS_COMPLETE_BYTES_AND_GIT\")&&o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins.prior704)).length===1,\"all25 complete source, input and wrapper prior-index reads\");",
    "after": "need(o.complete_loader_input_reads.length===25&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status===\"PASS_COMPLETE_BYTES_AND_GIT\")&&o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins.prior853)).length===1,\"all25 complete source, input and wrapper prior-index reads\");"
  },
  {
    "label": "unchanged failure scope",
    "before": "need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_and2_restarted===false&&o.window4_started===false,\"all original failures and byte-only scope retained\");",
    "after": "need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_and2_and3_restarted===false&&o.window5_started===false,\"all original failures and byte-only scope retained\");"
  },
  {
    "label": "complete W4 ledger result",
    "before": "return{schema:\"heptatorch.main3908.fixed1071.window3.complete-ledger.v1\",status:\"PASS_COMPLETE_ACTUAL_WINDOW3_METADATA_AND_BYTE_RECEIPTS_ONLY\",actual_cell:\"g2:171\",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,complete_lossless_parse_statistics:parseStats,source_publication:\"30c767accc62f0ba25684fed63114fa0a1aaa08e\",authorization_publication:\"1cff210c9302f119cab0373752bea72436b3d882\",original_run:50555634386,original_job:155998393466,window:3,first_file:688,last_file:813,first_part:705,last_part:853,original_parts:149,original_files:126,original_referenced_files:127,original_bytes:bytes,original_part_bytes:partBytes,received_previous_part704:input.pins.prior704,complete_joined_whole688:input.pins.first_whole_receipt,deferred_original_file:814,window4_prior_part853:input.pins.part853,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:25,complete_payload_reads:177,complete_payload_publications:427,complete_reused_publications_after_whole_readback:22,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_and2_restarted:false,window4_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};",
    "after": "return{schema:\"heptatorch.main3908.fixed1071.window4.complete-ledger.v1\",status:\"PASS_COMPLETE_ACTUAL_WINDOW4_METADATA_AND_BYTE_RECEIPTS_ONLY\",actual_cell:\"g4:368\",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,complete_lossless_parse_statistics:parseStats,source_publication:\"6f6bb7336162bb0780ab9c98ad28741ae61576ed\",authorization_publication:\"ef20cc9ab7e1d0a05ccb881dd2601b669a52c2d2\",original_run:50555634386,original_job:155998393560,window:4,first_file:814,last_file:816,first_part:854,last_part:867,original_parts:14,original_files:3,original_referenced_files:4,original_bytes:bytes,original_part_bytes:partBytes,received_previous_part853:input.pins.prior853,complete_joined_whole814:input.pins.first_whole_receipt,deferred_original_file:817,window5_prior_part_indexes:outgoing,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:25,complete_payload_reads:15,complete_payload_publications:34,complete_reused_publications_after_whole_readback:0,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_and2_and3_restarted:false,window5_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};"
  }
];
let raw=parent;const edits=[];
for(const e of requests){if(!e.before.length||raw.split(e.before).length!==2)throw Error("exact ledger edit count "+e.label);const offset=raw.indexOf(e.before);edits.push({ordinal:edits.length,label:e.label,offset,before:e.before,after:e.after});raw=raw.slice(0,offset)+e.after+raw.slice(offset+e.before.length);}
let coordinate=raw,search=raw;for(let i=edits.length-1;i>=0;i--){const e=edits[i];if(coordinate.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("coordinate inverse "+e.label);coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);if(search.split(e.after).length!==2)throw Error("whole inverse unique "+e.label);search=search.replace(e.after,e.before);}
if(coordinate!==parent||search!==parent)throw Error("whole parent inverse mismatch");
new Function(raw+"\nreturn reviewMain3908Fixed1071Window4Ledger;");
return{schema:"heptatorch.main3908.fixed1071.window4-ledger-source-derivation.v1",status:"PASS_COMPLETE_RECORDED_SOURCE_EDITS_AND_TWO_FULL_INVERSES_ONLY",complete_before:parent,complete_after:raw,complete_original_identity:U.identity(parent),complete_candidate_identity:U.identity(raw),complete_edits:edits,complete_coordinate_inverse:coordinate,complete_search_inverse:search,exact_original_parent_restored:true,candidate_function_compiled_without_invocation:true,original_transport_or_payload_executed:false};
}
