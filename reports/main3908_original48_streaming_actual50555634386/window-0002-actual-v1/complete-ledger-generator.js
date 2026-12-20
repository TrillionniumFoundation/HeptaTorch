function deriveWindow2ActualLedger(before,U){
"use strict";
if(U.identity(before).bytes!==11040||U.identity(before).sha256!=="87c11d948dcb6aab28ed3149e1f013ed379d36bd1bea6109bb6b7faa49efb2df")throw Error("entire fixed W1 ledger");
let after=before;const edits=[];
function change(a,b,n=1){const observed=after.split(a).length-1;if(observed!==n)throw Error("W2 ledger derivation count "+observed+" expected "+n+" for "+a.slice(0,100));const offsets=[];for(let p=after.indexOf(a);p>=0;p=after.indexOf(a,p+a.length))offsets.push({before_start:p,after_start:p+offsets.length*(b.length-a.length)});after=after.split(a).join(b);edits.push({ordinal:edits.length,complete_before:a,complete_after:b,occurrences:n,complete_occurrence_offsets:offsets});}
change("Window1Ledger","Window2Ledger");
change("window1","window2",4);change("WINDOW1","WINDOW2");
change("155998393432","155998393565",3);
change('&&t.window===1,"one exact','&&t.window===2,"one exact');
change("&&w.window===1&&w.actual_job","&&w.window===2&&w.actual_job");
change("a.window_input.window===1","a.window_input.window===2");
change("s.window===1","s.window===2");change("window:1","window:2",2);
change('need(s.root_GO_source_commit==="6cf7aff4134fe678c416530ece2b228524139364"&&s.window0_restarted===false&&s.window2_authorized===false,"Root source authorization and adjacent-window isolation");','need(pinEq(s.complete_root_authorization,input.pins.root_GO)&&pinEq(b.complete_root_authorization,input.pins.root_GO)&&data.root_GO.status==="GO_ONE_ORIGINAL_WINDOW2_EXECUTION"&&data.root_GO.authorized_executor==="/root/native_failure_and_env_peer"&&data.root_GO.source_preparation_commit==="fedeff38a9c9c6fd9e770f080eb47aa2792fbcee"&&s.prior_windows_restarted===false&&s.next_window_started===false,"Root source authorization and adjacent-window isolation");');
change('need(t.original_part_count===254&&t.finished_whole_file_count===254&&t.complete_part_indexes.length===254&&t.complete_finished_files.length===254&&w.complete_parts.length===254,"all254 original parts and whole files");','need(t.original_part_count===197&&t.finished_whole_file_count===180&&t.complete_part_indexes.length===197&&t.complete_finished_files.length===180&&w.complete_parts.length===197,"all197 original parts and180 finishing whole files");');
change("p.complete_windows[1]","p.complete_windows[2]");
change('need(pw.parts===254&&pw.files===254&&pw.first_part===254&&pw.last_part===507&&pw.raw===22317228&&pw.encoded_before_delivery===1523780,"original fixed window plan census");','need(pw.parts===197&&pw.files===181&&pw.first_part===508&&pw.last_part===704&&pw.raw===27597167&&pw.encoded_before_delivery===3178380,"original fixed window plan census");');
change("q.window===1","q.window===2");
change('need(events.length===1095&&events.every((e,i)=>e.ordinal===i),"all1095 sequential original IO events");','need(events.length===859&&events.every((e,i)=>e.ordinal===i),"all859 sequential original IO events");');
change('need(publications.length===765&&reads.length===330,"all765 payload publications and330 complete reads");','need(publications.length===577&&reads.length===282,"all577 payload publications and282 complete reads");');
change('need(publications.filter(e=>e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK").length===71&&publications.filter(e=>e.status==="PASS_ENTIRE_REMOTE_READBACK").length===694,"71 full-readback reuse and694 complete publication operations");','need(publications.filter(e=>e.status==="PASS_REUSED_AFTER_ENTIRE_READBACK").length===81&&publications.filter(e=>e.status==="PASS_ENTIRE_REMOTE_READBACK").length===496,"81 full-readback reuse and496 complete publication operations");');
change("window-1/","window-2/",4);
const start=after.indexOf("let bytes=0,caseFiles=0,caseBytes=0;"),end=after.indexOf("need(w.checks===998",start);
if(start<0||end<0)throw Error("complete original ledger loop extent");
const oldBlock=after.slice(start,end);
const newBlock=[
"let bytes=0,caseFiles=0,caseBytes=0,partBytes=0;",
"const originalIndex=data.original_index;",
'need(pinEq(input.pins.original_index,w.complete_index)&&originalIndex.window===2&&originalIndex.complete_parts.length===197&&originalIndex.complete_files.length===181,"entire original181-file/197-part decoded index");',
"const grouped=new Map();",
"for(let i=0;i<197;i++){",
' const ordinal=508+i,r=w.complete_parts[i],index=t.complete_part_indexes[i],expected=originalIndex.complete_parts[i],z=String(ordinal).padStart(4,"0"),planned=p.complete_files[r.file_ordinal];',
' need(r.ordinal===ordinal&&expected.ordinal===ordinal&&index.ordinal===ordinal&&r.window===2&&expected.window===2&&r.file_ordinal===expected.file_ordinal&&r.part_index===expected.part_index&&index.file_ordinal===r.file_ordinal&&index.part_index===r.part_index,"complete exact part coordinates "+ordinal);',
' need(r.start===expected.start&&r.end_exclusive===expected.end_exclusive&&r.end_exclusive-r.start===r.raw_identity.bytes&&eq(r.raw_identity,expected.raw_identity)&&eq(r.complete_original_transport.complete_identity,r.raw_identity),"complete original arbitrary-byte extent and SHA "+ordinal);',
' need(r.member===expected.member&&r.role===expected.role&&r.member==="original1071/"+planned.path+".part-"+String(r.part_index).padStart(4,"0")+".bin"&&r.complete_original_transport.member===r.member&&r.complete_original_transport.role===r.role,"full original member and transport role "+ordinal);',
' need(r.complete_canonical_base64_identity.bytes===4*Math.ceil(r.raw_identity.bytes/3)&&r.raw_identity.bytes<=675000&&r.complete_canonical_base64_identity.bytes<=900000,"fixed canonical base64 and raw bounds "+ordinal);',
' need(pinEq(byLabel.get("raw-parts/"+z+".base64"),r.complete_canonical_base64_blob)&&eq(identity(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity),"entire saved base64 identity "+ordinal);',
' need(pinEq(byLabel.get("window-2/part-index-"+z+".json"),index.complete_index),"entire immutable part index "+ordinal);',
" const tr=r.complete_original_transport;",
' need(eq(tr.compressed_identity,expected.compressed_identity)&&tr.chunks===expected.chunk_count&&tr.producer_chunk_text_hash_and_roundtrip_fields_present===true&&tr.complete_original_chunk_fields_verified===true&&tr.complete_base64_and_deflate_extent_verified===true&&tr.Adler32_verified===true&&tr.whole_compressed_and_raw_SHA256_verified===true,"all original transport predicates retained "+ordinal);',
" if(!grouped.has(r.file_ordinal))grouped.set(r.file_ordinal,[]);",
" grouped.get(r.file_ordinal).push(r);partBytes+=r.raw_identity.bytes;",
"}",
"for(let i=0;i<180;i++){",
' const ordinal=508+i,f=t.complete_finished_files[i],planned=p.complete_files[ordinal],indexFile=originalIndex.complete_files[i],group=grouped.get(ordinal),z=String(ordinal).padStart(4,"0");',
' need(f.ordinal===ordinal&&planned.ordinal===ordinal&&indexFile.ordinal===ordinal&&planned.kind===f.kind&&planned.path===f.path&&eq(planned.complete_identity,f.complete_original_identity)&&eq(indexFile.complete_identity,planned.complete_identity),"whole original plan and decoded index binding "+ordinal);',
' need(group.length===planned.complete_part_count&&group[0].ordinal===planned.first_part_ordinal&&group.at(-1).ordinal===planned.last_part_ordinal&&group.every((r,j)=>r.part_index===j&&r.ordinal===planned.first_part_ordinal+j),"all original whole-file intervals available "+ordinal);',
' let offset=0;for(const r of group){need(r.start===offset,"whole-file contiguous interval "+ordinal+"/"+r.part_index);offset=r.end_exclusive;}',
' need(offset===f.complete_original_identity.bytes,"whole original file exact EOF "+ordinal);',
' need(pinEq(byLabel.get("whole-files/"+z+".json"),f.complete_receipt)&&f.complete_receipt.complete_remote_readback_verified===true,"whole immutable complete-file receipt "+ordinal);',
" bytes+=f.complete_original_identity.bytes;if(planned.case_priority){caseFiles++;caseBytes+=f.complete_original_identity.bytes;}",
"}",
"const deferred=grouped.get(688),prior=data.part704;",
'need(grouped.size===181&&deferred.length===1&&deferred[0].ordinal===704&&p.complete_files[688].first_part_ordinal===704&&p.complete_files[688].last_part_ordinal===711&&p.complete_files[688].complete_part_count===8,"file688 is incomplete and deferred across W2/W3");',
'need(!t.complete_finished_files.some(f=>f.ordinal===688)&&!byLabel.has("whole-files/0688.json"),"no fabricated whole-file688 completion");',
'need(prior.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&prior.original_run===50555634386&&eq(prior.complete_part,deferred[0])&&pinEq(prior.complete_start,input.pins.START)&&pinEq(input.pins.part704,t.complete_part_indexes.at(-1).complete_index),"complete durable prior704 index for W3");',
'need(bytes===26922167&&partBytes===27597167&&partBytes-bytes===675000&&caseFiles===164&&caseBytes===13804103,"all complete and deferred original bytes exactly accounted");',
""
].join("\n");
change(oldBlock,newBlock);
change('need(w.checks===998&&w.complete_checks.length===998&&w.all_parts_persisted===true,"all998 actual window transport checks preserved");','need(w.checks===936&&w.complete_checks.length===936&&w.all_parts_persisted===true,"all936 actual window transport checks preserved");');
change('need(w.complete_encoded_characters===1534816&&w.complete_raw_bytes_including_index_and_proof===22677417&&e.complete_encoded_characters_including_all_indices_and_proof===1534816&&e.complete_raw_bytes_including_index_and_proof===22677417&&e.complete_files_including_index_and_proof===256&&e.complete_chunk_count===295,"actual complete encoded/raw/files/chunks census");','need(w.complete_encoded_characters===3189664&&w.complete_raw_bytes_including_index_and_proof===27884878&&e.complete_encoded_characters_including_all_indices_and_proof===3189664&&e.complete_raw_bytes_including_index_and_proof===27884878&&e.complete_raw_part_bytes===27597167&&e.complete_files_including_index_and_proof===183&&e.complete_chunk_count===347,"actual complete encoded/raw/files/chunks census");');
change("o.original_window0_restarted===false&&o.window2_started===false","o.original_windows0_and1_restarted===false&&o.window3_started===false");
change('actual_cell:"g2:55"','actual_cell:"g2:136"');
change('source_publication:"6cf7aff4134fe678c416530ece2b228524139364"','source_publication:"fedeff38a9c9c6fd9e770f080eb47aa2792fbcee"');
change("first_file:254,last_file:507,original_parts:254,original_files:254,original_bytes:bytes","first_file:508,last_file:687,first_part:508,last_part:704,original_parts:197,original_files:180,original_referenced_files:181,original_bytes:bytes,original_part_bytes:partBytes,deferred_original_file:688,window3_prior_part704:input.pins.part704");
change("complete_payload_reads:330,complete_payload_publications:765,complete_reused_publications_after_whole_readback:71","complete_payload_reads:282,complete_payload_publications:577,complete_reused_publications_after_whole_readback:81");
change("window0_restarted:false,window2_started:false","prior_windows0_and1_restarted:false,window3_started:false");
let inverse=after;for(const e of edits.slice().reverse()){for(const at of e.complete_occurrence_offsets.slice().reverse()){if(inverse.slice(at.after_start,at.after_start+e.complete_after.length)!==e.complete_after)throw Error("inverse coordinate "+e.ordinal);inverse=inverse.slice(0,at.after_start)+e.complete_before+inverse.slice(at.after_start+e.complete_after.length);}}
if(inverse!==before)throw Error("complete W1 ledger inverse mismatch");
new Function(after+";return reviewMain3908Fixed1071Window2Ledger;");
return{schema:"heptatorch.main3908.fixed1071.window2-ledger-source-derivation.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",complete_parent:{blob_sha:"ff1c477b9a49be8af4d686a7040a3650a8206457",...U.identity(before)},complete_before:before,complete_after:after,complete_edits:edits,full_parent_restored:true,current_identity:U.identity(after),original_payload_read_or_decoded:false};
}
