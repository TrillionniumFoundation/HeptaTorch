function deriveMain3908Window5ActualLedger(parent,U){
"use strict";
if(JSON.stringify(U.identity(parent))!==JSON.stringify({bytes:18499,sha256:"88ddce39ef98c464d5582794e07831faabbf7eeeceb66d3b5c929ff54d1e5569"}))throw Error("exact full published W4 ledger required");
const requests=[
  {
    "label": "entry",
    "before": "reviewMain3908Fixed1071Window4Ledger",
    "after": "reviewMain3908Fixed1071Window5Ledger"
  },
  {
    "label": "error",
    "before": "fixed1071 window4 actual ledger: ",
    "after": "fixed1071 window5 actual ledger: "
  },
  {
    "label": "terminal",
    "before": "need(t.status===\"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY\"&&t.window===4,\"one exact byte-only window4 terminal\");",
    "after": "need(t.status===\"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY\"&&t.window===5,\"one exact byte-only window5 terminal\");"
  },
  {
    "label": "producer",
    "before": "need(w.status===\"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY\"&&w.window===4&&w.actual_job===155998393560,\"entire original window4 and actual producer job\");",
    "after": "need(w.status===\"PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY\"&&w.window===5&&w.actual_job===155998393434,\"entire original window5 and actual producer job\");"
  },
  {
    "label": "six actual input dependencies",
    "before": "need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===4&&eq(Object.keys(a.window_input.prior_part_receipt_pins),[\"853\"])&&pinEq(a.window_input.prior_part_receipt_pins[\"853\"],input.pins.prior853),\"independent START and exact real previous-part853 dependency\");",
    "after": "need(pinEq(a.window_input.execution_start,input.pins.START)&&a.window_input.window===5&&eq(Object.keys(a.window_input.prior_part_receipt_pins),[\"862\",\"863\",\"864\",\"865\",\"866\",\"867\"]),\"independent START and exact six previous-part dependencies\");"
  },
  {
    "label": "all six captured indexes and previous terminal",
    "before": "need(pinEq(s.complete_prior_part853_index,input.pins.prior853)&&pinEq(b.complete_prior_part853_index,input.pins.prior853)&&pinEq(o.complete_prior_part853.complete_index,input.pins.prior853)&&o.complete_prior_part853.complete_raw===input.complete_raw.prior853&&eq(o.complete_prior_part853.complete_identity,identity(input.pins.prior853)),\"entire prior853 raw index preserved in START bundle input and outer\");",
    "after": "need(pinEq(s.complete_previous_window_terminal,input.pins.previous_terminal)&&pinEq(b.complete_previous_window_terminal,input.pins.previous_terminal)&&pinEq(o.complete_previous_window_terminal.complete_terminal,input.pins.previous_terminal)&&o.complete_previous_window_terminal.complete_raw===input.complete_raw.previous_terminal&&eq(o.complete_previous_window_terminal.complete_identity,identity(input.pins.previous_terminal))&&eq(o.complete_prior_part_indexes.map(r=>r.ordinal),[862,863,864,865,866,867]),\"entire actual W4 terminal and six prior captures retained\");\nfor(let ordinal=862;ordinal<=867;ordinal++){const k=String(ordinal),key=\"prior\"+ordinal,pin=input.pins[key],capture=o.complete_prior_part_indexes.find(r=>r.ordinal===ordinal);need(pinEq(s.complete_prior_part_index_pins[k],pin)&&pinEq(b.complete_prior_part_indexes[k],pin)&&pinEq(a.window_input.prior_part_receipt_pins[k],pin)&&pinEq(capture.complete_index,pin)&&capture.complete_raw===input.complete_raw[key]&&eq(capture.complete_identity,identity(pin)),\"complete prior\"+ordinal+\" in START bundle input and outer\");}"
  },
  {
    "label": "START",
    "before": "need(s.status===\"START\"&&s.window===4&&s.actual_run===50555634386&&s.actual_job===155998393560&&s.actual_attempt===1&&s.actual_head===\"a7453c6b8938297a9565c2a8e888c967635c18e2\"&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false&&s.no_original_log_reacquisition===true,\"exact durable single-attempt START\");",
    "after": "need(s.status===\"START\"&&s.window===5&&s.actual_run===50555634386&&s.actual_job===155998393434&&s.actual_attempt===1&&s.actual_head===\"a7453c6b8938297a9565c2a8e888c967635c18e2\"&&s.one_original_decoding_attempt_only===true&&s.originalZIP_received_again===false&&s.native_or_Torch_executed===false&&s.no_original_log_reacquisition===true,\"exact durable single-attempt START\");"
  },
  {
    "label": "genuine W5 Root GO",
    "before": "need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status===\"GO_ONE_ORIGINAL_WINDOW4_EXECUTION\"&&data.root_GO.executing_agent===\"/root/aux_cascade_review\"&&data.root_GO.W4_preparation_publication===\"6f6bb7336162bb0780ab9c98ad28741ae61576ed\"&&data.root_GO.previous_window_complete_publication===\"945ab586b2bca634e1797bc73a44e71f1b7cbd53\"&&s.source_preparation_publication===data.root_GO.W4_preparation_publication&&s.authorization_publication===\"ef20cc9ab7e1d0a05ccb881dd2601b669a52c2d2\"&&eq(data.root_GO.required_prior_parts,[853])&&eq(data.root_GO.new_part_range,[854,867])&&data.root_GO.new_part_count===14&&eq(data.root_GO.finishing_files,[814,815,816])&&data.root_GO.finishing_whole_bytes===4532732&&eq(data.root_GO.deferred_file_ordinals,[817])&&eq(data.root_GO.next_window_required_prior_parts,[862,863,864,865,866,867])&&s.prior_windows_restarted===false&&s.next_window_started===false,\"Root source authorization and adjacent-window isolation\");",
    "after": "need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status===\"GO_ONE_ORIGINAL_WINDOW5_EXECUTION\"&&data.root_GO.executing_agent===\"/root/aux_cascade_review\"&&data.root_GO.W5_pending_source_publication===\"b646680cb56dda3dd4b8f220d045f77a1bf68549\"&&data.root_GO.previous_window_complete_publication===\"2bb814707a0035268af60b2195f31382ef025c9b\"&&s.previous_window_complete_publication===data.root_GO.previous_window_complete_publication&&b.previous_window_complete_publication===data.root_GO.previous_window_complete_publication&&s.source_preparation_publication===data.root_GO.W5_pending_source_publication&&s.authorization_publication===\"90645c8c21efda1618231e20651c21fcb4e7b678\"&&b.authorization_publication===s.authorization_publication&&pinEq(data.root_GO.complete_previous_actual_terminal,input.pins.previous_terminal)&&eq(data.root_GO.complete_prior_part_index_pins,s.complete_prior_part_index_pins)&&eq(data.root_GO.required_prior_parts,[862,863,864,865,866,867])&&eq(data.root_GO.new_part_range,[868,892])&&data.root_GO.new_part_count===25&&eq(data.root_GO.finishing_files,[817])&&data.root_GO.finishing_whole_bytes===13179663&&eq(data.root_GO.deferred_file_ordinals,[818])&&eq(data.root_GO.next_window_required_prior_parts,[882,883,884,885,886,887,888,889,890,891,892])&&s.prior_windows_restarted===false&&s.next_window_started===false,\"Root source authorization and adjacent-window isolation\");"
  },
  {
    "label": "W5 bare",
    "before": "const bare={window:4,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:a.window_input.prior_part_receipt_pins,complete_host_profile:a.window_input.complete_host_profile};",
    "after": "const bare={window:5,complete_official_pins:a.window_input.complete_official_pins,prior_part_receipt_pins:a.window_input.prior_part_receipt_pins,complete_host_profile:a.window_input.complete_host_profile};"
  },
  {
    "label": "actual populations",
    "before": "need(t.original_part_count===14&&t.finished_whole_file_count===3&&t.complete_part_indexes.length===14&&t.complete_finished_files.length===3&&w.complete_parts.length===14,\"all14 original new parts and3 finishing whole files\");",
    "after": "need(t.original_part_count===25&&t.finished_whole_file_count===1&&t.complete_part_indexes.length===25&&t.complete_finished_files.length===1&&w.complete_parts.length===25,\"all25 original new parts and one finishing whole file\");"
  },
  {
    "label": "window5 plan",
    "before": "const pw=p.complete_windows[4];",
    "after": "const pw=p.complete_windows[5];"
  },
  {
    "label": "original plan census",
    "before": "need(pw.parts===14&&pw.files===4&&pw.first_part===854&&pw.last_part===867&&pw.raw===7907732&&pw.encoded_before_delivery===3045000,\"original fixed window plan census\");",
    "after": "need(pw.parts===25&&pw.files===2&&pw.first_part===868&&pw.last_part===892&&pw.raw===16554663&&pw.encoded_before_delivery===3138108,\"original fixed window plan census\");"
  },
  {
    "label": "W5 IO boundary",
    "before": "need(q.window===4&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,\"complete payload IO with explicit closing-record boundary\");",
    "after": "need(q.window===5&&q.all_payload_reads_and_publications_included===true&&q.closing_metadata_publications_follow_this_capture===true,\"complete payload IO with explicit closing-record boundary\");"
  },
  {
    "label": "96 complete IO",
    "before": "need(events.length===49&&events.every((e,i)=>e.ordinal===i),\"all49 sequential original IO events\");",
    "after": "need(events.length===96&&events.every((e,i)=>e.ordinal===i),\"all96 sequential original IO events\");"
  },
  {
    "label": "54pub42reads",
    "before": "need(publications.length===34&&reads.length===15,\"all34 payload publications and15 complete reads\");",
    "after": "need(publications.length===54&&reads.length===42,\"all54 payload publications and42 complete reads\");"
  },
  {
    "label": "11 actual reuses",
    "before": "need(publications.filter(e=>e.status===\"PASS_REUSED_AFTER_ENTIRE_READBACK\").length===0&&publications.filter(e=>e.status===\"PASS_ENTIRE_REMOTE_READBACK\").length===34,\"0 reused and34 complete publication operations\");",
    "after": "need(publications.filter(e=>e.status===\"PASS_REUSED_AFTER_ENTIRE_READBACK\").length===11&&publications.filter(e=>e.status===\"PASS_ENTIRE_REMOTE_READBACK\").length===43,\"11 full-readback reuse and43 complete publication operations\");"
  },
  {
    "label": "current metadata roles",
    "before": "need(pinEq(byLabel.get(\"window-4/complete-delivery.json\"),w.complete_delivery_proof)&&pinEq(byLabel.get(\"window-4/complete-index.json\"),w.complete_index)&&pinEq(byLabel.get(\"window-4/complete-original-window.json\"),input.pins.window),\"full delivery/index/window records all preserved\");",
    "after": "need(pinEq(byLabel.get(\"window-5/complete-delivery.json\"),w.complete_delivery_proof)&&pinEq(byLabel.get(\"window-5/complete-index.json\"),w.complete_index)&&pinEq(byLabel.get(\"window-5/complete-original-window.json\"),input.pins.window),\"full delivery/index/window records all preserved\");"
  },
  {
    "label": "current original index",
    "before": "need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===4&&originalIndex.complete_parts.length===14&&originalIndex.complete_files.length===4,\"entire original4-file/14-part decoded index\");",
    "after": "need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===5&&originalIndex.complete_parts.length===25&&originalIndex.complete_files.length===2,\"entire original2-file/25-part decoded index\");"
  },
  {
    "label": "six prior intervals and real read accounting",
    "before": "const incoming=data.prior853;\nneed(input.pins.prior853.blob_sha===\"2146b42244c2086a0ac8e19eec35125b08e6ab19\"&&incoming.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&incoming.original_run===50555634386&&incoming.complete_part.ordinal===853&&incoming.complete_part.file_ordinal===814&&incoming.complete_part.part_index===0&&incoming.complete_part.window===3&&incoming.complete_start.blob_sha===\"f2d7054664fd9ec38a3b33c926a32d3759e7c736\"&&eq(incoming.complete_data_plan,t.complete_data_plan),\"exact complete prior W3 index under same original plan\");\nneed(incoming.complete_part.raw_identity.bytes===675000&&incoming.complete_part.raw_identity.sha256===\"328bdc9b119249b9708f67d0cc153b4330ca7a1e7211d8d50e7657e271c87e96\"&&incoming.all_original_byte_hashes_and_roundtrip_verified===true&&incoming.native_or_application_qualified===false,\"entire previously received prior853 byte identity and scope\");\nneed(reads.filter(e=>pinEq(e.pin,input.pins.prior853)).length===1&&reads.filter(e=>pinEq(e.pin,incoming.complete_part.complete_canonical_base64_blob)).length===1&&!byLabel.has(\"raw-parts/0853.base64\")&&!byLabel.has(\"window-4/part-index-0853.json\"),\"one saved prior index and base64 read, no prior byte re-publication or original stream\");\nconst grouped=new Map([[814,[incoming.complete_part]]]);\n",
    "after": "const previous=data.previous_terminal,incoming=[],grouped=new Map([[817,[]]]);\nneed(input.pins.previous_terminal.blob_sha===\"1fd833355b7d4489b3883fc6d5e658b077ff365c\"&&previous.status===\"PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY\"&&previous.window===4&&previous.original_part_count===14&&previous.finished_whole_file_count===3&&previous.full_application_qualified===false&&eq(previous.complete_data_plan,t.complete_data_plan),\"entire actual W4 terminal under the same original plan\");\nfor(let ordinal=862;ordinal<=867;ordinal++){\n const key=\"prior\"+ordinal,row=data[key],old=previous.complete_part_indexes.filter(r=>r.ordinal===ordinal),rawPin=row.complete_part.complete_canonical_base64_blob;\n need(old.length===1&&pinEq(old[0].complete_index,input.pins[key])&&old[0].file_ordinal===817&&old[0].part_index===ordinal-862&&row.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&row.original_run===50555634386&&row.complete_part.ordinal===ordinal&&row.complete_part.file_ordinal===817&&row.complete_part.part_index===ordinal-862&&row.complete_part.window===4&&pinEq(row.complete_start,previous.complete_start)&&eq(row.complete_data_plan,t.complete_data_plan),\"exact complete prior W4 index \"+ordinal);\n need(row.complete_part.start===675000*(ordinal-862)&&row.complete_part.end_exclusive===675000*(ordinal-861)&&row.complete_part.raw_identity.bytes===675000&&row.all_original_byte_hashes_and_roundtrip_verified===true&&row.native_or_application_qualified===false,\"complete prior byte interval and scope \"+ordinal);\n const reuseCount=publications.filter(e=>e.status===\"PASS_REUSED_AFTER_ENTIRE_READBACK\"&&pinEq(e.result,rawPin)).length;\n need(reads.filter(e=>pinEq(e.pin,input.pins[key])).length===1&&reads.filter(e=>pinEq(e.pin,rawPin)).length===1+reuseCount&&!byLabel.has(\"raw-parts/\"+String(ordinal).padStart(4,\"0\")+\".base64\")&&!byLabel.has(\"window-5/part-index-\"+String(ordinal).padStart(4,\"0\")+\".json\"),\"one prior-index read and whole-file plus declared same-byte reuse reads \"+ordinal);\n incoming.push(row.complete_part);grouped.get(817).push(row.complete_part);\n}\n"
  },
  {
    "label": "25part loop",
    "before": "for(let i=0;i<14;i++){",
    "after": "for(let i=0;i<25;i++){"
  },
  {
    "label": "part starts868",
    "before": " const ordinal=854+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,\"0\"),planned=p.complete_files[r.file_ordinal];",
    "after": " const ordinal=868+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,\"0\"),planned=p.complete_files[r.file_ordinal];"
  },
  {
    "label": "window5 coordinates",
    "before": " need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===4&&expected.window===4&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,\"complete exact part coordinates \"+ordinal);",
    "after": " need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===5&&expected.window===5&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,\"complete exact part coordinates \"+ordinal);"
  },
  {
    "label": "index role",
    "before": " need(pinEq(byLabel.get(\"window-4/part-index-\"+z+\".json\"),index.complete_index),\"entire immutable part index \"+ordinal);",
    "after": " need(pinEq(byLabel.get(\"window-5/part-index-\"+z+\".json\"),index.complete_index),\"entire immutable part index \"+ordinal);"
  },
  {
    "label": "sole whole loop",
    "before": "for(let i=0;i<3;i++){",
    "after": "for(let i=0;i<1;i++){"
  },
  {
    "label": "whole817",
    "before": " const ordinal=814+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,\"0\");",
    "after": " const ordinal=817+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,\"0\");"
  },
  {
    "label": "whole81720parts",
    "before": "need(pinEq(input.pins.first_whole_receipt,t.complete_finished_files[0].complete_receipt)&&joined.schema===\"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1\"&&joined.status===\"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY\"&&joined.ordinal===814&&eq(joined.complete_original_identity,p.complete_files[814].complete_identity)&&eq(joined.complete_parts,grouped.get(814)),\"entire actual incoming whole814 receipt combines original853 and new854..856\");",
    "after": "need(pinEq(input.pins.first_whole_receipt,t.complete_finished_files[0].complete_receipt)&&joined.schema===\"heptatorch.main3908.fixed1071.complete-file-byte-receipt.v1\"&&joined.status===\"PASS_COMPLETE_ORIGINAL_FILE_BYTES_ONLY\"&&joined.ordinal===817&&eq(joined.complete_original_identity,p.complete_files[817].complete_identity)&&eq(joined.complete_parts,grouped.get(817))&&joined.complete_parts.length===20,\"entire actual whole817 combines six original862..867 and fourteen new868..881\");"
  },
  {
    "label": "whole817physical",
    "before": "need(joined.original_mode===originalIndex.complete_files[0].original_mode&&eq(joined.original_physical,originalIndex.complete_files[0].original_physical)&&joined.whole_file_SHA_and_EOF_verified===true&&joined.arbitrary_bytes_not_assumed_UTF8===true&&joined.whole_file_buffer_allocated===false&&joined.native_or_application_qualified===false,\"whole814 complete physical lexemes and original byte-only constraints\");",
    "after": "need(joined.original_mode===originalIndex.complete_files[0].original_mode&&eq(joined.original_physical,originalIndex.complete_files[0].original_physical)&&joined.whole_file_SHA_and_EOF_verified===true&&joined.arbitrary_bytes_not_assumed_UTF8===true&&joined.whole_file_buffer_allocated===false&&joined.native_or_application_qualified===false,\"whole817 complete physical lexemes and original byte-only constraints\");"
  },
  {
    "label": "deferred818",
    "before": "const deferred=grouped.get(817),outgoing=[];",
    "after": "const deferred=grouped.get(818),outgoing=[];"
  },
  {
    "label": "eleven of20 outgoing",
    "before": "need(grouped.size===4&&deferred.length===6&&deferred.every((r,j)=>r.ordinal===862+j&&r.part_index===j)&&p.complete_files[817].first_part_ordinal===862&&p.complete_files[817].last_part_ordinal===881&&p.complete_files[817].complete_part_count===20&&p.complete_files[817].complete_identity.bytes===13179663&&p.complete_files[817].complete_identity.sha256===\"e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea\",\"file817 is incomplete and deferred across W4/W5\");",
    "after": "need(grouped.size===2&&deferred.length===11&&deferred.every((r,j)=>r.ordinal===882+j&&r.part_index===j)&&p.complete_files[818].first_part_ordinal===882&&p.complete_files[818].last_part_ordinal===901&&p.complete_files[818].complete_part_count===20&&p.complete_files[818].complete_identity.bytes===13179663&&p.complete_files[818].complete_identity.sha256===\"e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea\"&&p.complete_files[817].path!==p.complete_files[818].path,\"distinct file818 is incomplete and deferred across W5/W6\");"
  },
  {
    "label": "no whole818",
    "before": "need(!t.complete_finished_files.some(f=>f.ordinal===817)&&!byLabel.has(\"whole-files/0817.json\"),\"no fabricated whole-file817 completion\");",
    "after": "need(!t.complete_finished_files.some(f=>f.ordinal===818)&&!byLabel.has(\"whole-files/0818.json\"),\"no fabricated whole-file818 completion\");"
  },
  {
    "label": "eleven complete outgoing indexes",
    "before": "for(let j=0;j<6;j++){const ordinal=862+j,key=\"part\"+ordinal,index=data[key],pin=input.pins[key],terminalIndex=t.complete_part_indexes.find(r=>r.ordinal===ordinal);need(index.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&index.original_run===50555634386&&eq(index.complete_part,deferred[j])&&pinEq(index.complete_start,input.pins.START)&&eq(index.complete_data_plan,t.complete_data_plan)&&index.all_original_byte_hashes_and_roundtrip_verified===true&&index.native_or_application_qualified===false&&pinEq(pin,terminalIndex.complete_index),\"complete durable prior\"+ordinal+\" index for W5\");outgoing.push({ordinal,complete_index:pin});}",
    "after": "for(let j=0;j<11;j++){const ordinal=882+j,key=\"part\"+ordinal,index=data[key],pin=input.pins[key],terminalIndex=t.complete_part_indexes.find(r=>r.ordinal===ordinal);need(index.schema===\"heptatorch.main3908.fixed1071.complete-part-index.v1\"&&index.original_run===50555634386&&eq(index.complete_part,deferred[j])&&pinEq(index.complete_start,input.pins.START)&&eq(index.complete_data_plan,t.complete_data_plan)&&index.all_original_byte_hashes_and_roundtrip_verified===true&&index.native_or_application_qualified===false&&pinEq(pin,terminalIndex.complete_index),\"complete durable prior\"+ordinal+\" index for W6\");outgoing.push({ordinal,complete_index:pin});}"
  },
  {
    "label": "full exact bytes",
    "before": "need(bytes===4532732&&partBytes===7907732&&bytes===partBytes+incoming.complete_part.raw_identity.bytes-deferred.reduce((n,r)=>n+r.raw_identity.bytes,0)&&incoming.complete_part.raw_identity.bytes===675000&&deferred.every(r=>r.raw_identity.bytes===675000)&&caseFiles===0&&caseBytes===0,\"all new plus incoming minus six deferred original bytes exactly accounted\");",
    "after": "need(bytes===13179663&&partBytes===16554663&&bytes===partBytes+incoming.reduce((n,r)=>n+r.raw_identity.bytes,0)-deferred.reduce((n,r)=>n+r.raw_identity.bytes,0)&&incoming.length===6&&incoming.every(r=>r.raw_identity.bytes===675000)&&deferred.every(r=>r.raw_identity.bytes===675000)&&caseFiles===0&&caseBytes===0,\"all new plus six incoming minus eleven deferred original bytes exactly accounted\");"
  },
  {
    "label": "actual454checks",
    "before": "need(w.checks===418&&w.complete_checks.length===418&&w.all_parts_persisted===true,\"all418 actual window transport checks preserved\");",
    "after": "need(w.checks===454&&w.complete_checks.length===454&&w.all_parts_persisted===true,\"all454 actual window transport checks preserved\");"
  },
  {
    "label": "actual complete budgets",
    "before": "need(w.complete_encoded_characters===3056632&&w.complete_raw_bytes_including_index_and_proof===7990264&&e.complete_encoded_characters_including_all_indices_and_proof===3056632&&e.complete_raw_bytes_including_index_and_proof===7990264&&e.complete_raw_part_bytes===7907732&&e.complete_files_including_index_and_proof===6&&e.complete_chunk_count===195,\"actual complete encoded/raw/files/chunks census\");",
    "after": "need(w.complete_encoded_characters===3149864&&w.complete_raw_bytes_including_index_and_proof===16643438&&e.complete_encoded_characters_including_all_indices_and_proof===3149864&&e.complete_raw_bytes_including_index_and_proof===16643438&&e.complete_raw_part_bytes===16554663&&e.complete_files_including_index_and_proof===4&&e.complete_chunk_count===209,\"actual complete encoded/raw/files/chunks census\");"
  },
  {
    "label": "source and prior31reads",
    "before": "need(o.complete_loader_input_reads.length===25&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status===\"PASS_COMPLETE_BYTES_AND_GIT\")&&o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins.prior853)).length===1,\"all25 complete source, input and wrapper prior-index reads\");",
    "after": "need(o.complete_loader_input_reads.length===31&&o.complete_loader_input_reads.every((r,i)=>r.ordinal===i&&r.status===\"PASS_COMPLETE_BYTES_AND_GIT\")&&o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins.previous_terminal)).length===1&&[862,863,864,865,866,867].every(n=>o.complete_loader_input_reads.filter(r=>pinEq(r.pin,input.pins[\"prior\"+n])).length===1),\"all31 complete source, input, previous-terminal and prior-index reads\");"
  },
  {
    "label": "scope",
    "before": "need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_and2_and3_restarted===false&&o.window5_started===false,\"all original failures and byte-only scope retained\");",
    "after": "need(t.originalZIP_or_TAR_redecoded===false&&t.native_or_Torch_executed===false&&t.numerical_semantics_checked===false&&t.full_application_qualified===false&&w.original16MiB_global_predicate_passed===false&&w.original_failure_reclassified===false&&w.application_qualified===false&&o.original_windows0_and1_and2_and3_and4_restarted===false&&o.window6_started===false,\"all original failures and byte-only scope retained\");"
  },
  {
    "label": "result",
    "before": "return{schema:\"heptatorch.main3908.fixed1071.window4.complete-ledger.v1\",status:\"PASS_COMPLETE_ACTUAL_WINDOW4_METADATA_AND_BYTE_RECEIPTS_ONLY\",actual_cell:\"g4:368\",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,complete_lossless_parse_statistics:parseStats,source_publication:\"6f6bb7336162bb0780ab9c98ad28741ae61576ed\",authorization_publication:\"ef20cc9ab7e1d0a05ccb881dd2601b669a52c2d2\",original_run:50555634386,original_job:155998393560,window:4,first_file:814,last_file:816,first_part:854,last_part:867,original_parts:14,original_files:3,original_referenced_files:4,original_bytes:bytes,original_part_bytes:partBytes,received_previous_part853:input.pins.prior853,complete_joined_whole814:input.pins.first_whole_receipt,deferred_original_file:817,window5_prior_part_indexes:outgoing,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:25,complete_payload_reads:15,complete_payload_publications:34,complete_reused_publications_after_whole_readback:0,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_and2_and3_restarted:false,window5_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};",
    "after": "return{schema:\"heptatorch.main3908.fixed1071.window5.complete-ledger.v1\",status:\"PASS_COMPLETE_ACTUAL_WINDOW5_METADATA_AND_BYTE_RECEIPTS_ONLY\",actual_cell:\"g4:398\",checks:checks.length,complete_checks:checks,complete_original_inputs:input.pins,complete_lossless_parse_statistics:parseStats,source_publication:\"b646680cb56dda3dd4b8f220d045f77a1bf68549\",authorization_publication:\"90645c8c21efda1618231e20651c21fcb4e7b678\",previous_window_complete_publication:\"2bb814707a0035268af60b2195f31382ef025c9b\",original_run:50555634386,original_job:155998393434,window:5,first_file:817,last_file:817,first_part:868,last_part:892,original_parts:25,original_files:1,original_referenced_files:2,original_bytes:bytes,original_part_bytes:partBytes,received_previous_part_indexes:[862,863,864,865,866,867].map(ordinal=>({ordinal,complete_index:input.pins[\"prior\"+ordinal]})),complete_previous_window_terminal:input.pins.previous_terminal,complete_joined_whole817:input.pins.first_whole_receipt,deferred_original_file:818,window6_prior_part_indexes:outgoing,case_priority_files:caseFiles,case_priority_bytes:caseBytes,actual_transport_checks:w.checks,complete_encoded_characters:w.complete_encoded_characters,complete_raw_bytes_including_metadata:w.complete_raw_bytes_including_index_and_proof,complete_source_reads:31,complete_payload_reads:42,complete_payload_publications:54,complete_reused_publications_after_whole_readback:11,unknown_create_outcomes:0,publication_metadata_only_review:true,no_raw_part_reread_or_reinflation_in_this_review:true,original16MiB_global_predicate_passed:false,original_failure_reclassified:false,prior_windows0_and1_and2_and3_and4_restarted:false,window6_started:false,full1071_received:false,native_or_application_or_numerical_qualified:false};"
  }
];let raw=parent;const edits=[];
for(const e of requests){if(!e.before.length||raw.split(e.before).length!==2)throw Error("exact ledger edit count "+e.label);const offset=raw.indexOf(e.before);edits.push({ordinal:edits.length,label:e.label,offset,before:e.before,after:e.after});raw=raw.slice(0,offset)+e.after+raw.slice(offset+e.before.length);}
let coordinate=raw,search=raw;for(const e of edits.slice().reverse()){if(coordinate.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("coordinate inverse "+e.label);coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);if(search.split(e.after).length!==2)throw Error("search inverse "+e.label);search=search.replace(e.after,e.before);}
if(coordinate!==parent||search!==parent)throw Error("full W4 parent inverse");
new Function(raw+"\nreturn reviewMain3908Fixed1071Window5Ledger;");
return{schema:"heptatorch.main3908.fixed1071.window5-ledger-source-derivation.v1",status:"PASS_COMPLETE_RECORDED_SOURCE_EDITS_AND_TWO_FULL_INVERSES_ONLY",complete_before:parent,complete_after:raw,complete_original_identity:U.identity(parent),complete_candidate_identity:U.identity(raw),complete_edits:edits,complete_coordinate_inverse:coordinate,complete_search_inverse:search,exact_original_parent_restored:true,candidate_function_compiled_without_invocation:true,original_transport_or_payload_executed:false};
}
