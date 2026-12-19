async function receiveNative3908Original85Continuation(input, ctx, U, UTF8, J, parseJSON, scan, B, decoder, streamingSHA256, prior, io) {
"use strict";
function need(v,m){if(!v)throw Error("native3908 complete original host: "+m);}
function same(a,b,m){need(J.equal(a,b),m);}
const files=[],inventories=[],windows=[],observedOriginals=new Set();
let decodedStreams=0,decodedRaw=0,decodedChunks=0;
let newlyDecodedStreams=0,newlyDecodedRaw=0,newlyDecodedChunks=0,restoredStreams=0,restoredRaw=0,restoredChunks=0,restoredFiles=0;
const fmt={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
need(typeof io.readOriginal==="function"&&typeof io.persistFile==="function"&&typeof io.event==="function"&&typeof io.captureResult==="function","all explicit bounded host callbacks");
function decode(rows,member,role,pin){
 const r=decoder.decodeChunks(rows,member,role,pin,fmt);
 need(r.bytes instanceof Uint8Array&&r.bytes.length===pin.bytes,"whole raw stream returned within its exact bound");
 decodedStreams++;decodedRaw+=r.bytes.length;decodedChunks+=r.proof.chunks;
 newlyDecodedStreams++;newlyDecodedRaw+=r.bytes.length;newlyDecodedChunks+=r.proof.chunks;
 return r;
}
function restoreProof(parsed, proof, member, role, pin, compressed){
 const rows=parsed.byMember.get(member);need(rows&&rows.length>0,"whole unchanged old stream records remain in complete original log");
 const actual=parsed.summary.complete_streams.filter(x=>x.member===member);need(actual.length===1,"unique original old stream census");
 const a=actual[0];same(a.complete_identity,pin,"old stream whole raw pin");same(a.role,role,"old stream complete role");
 if(compressed)same(a.compressed_identity,compressed,"old stream complete compressed pin");
 same(proof,{member,role,complete_identity:pin,compressed_identity:a.compressed_identity,chunks:a.chunks,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true},"entire previously captured strict twelve-field transport proof");
 decodedStreams++;decodedRaw+=pin.bytes;decodedChunks+=a.chunks;restoredStreams++;restoredRaw+=pin.bytes;restoredChunks+=a.chunks;
}
need(prior&&prior.byPath instanceof Map&&typeof io.readPrior==="function"&&typeof io.finishPrior==="function","exact reviewed prior capture reader");
for(let w=0;w<3;w++){
 io.event({phase:"READ_WHOLE_FIXED_LOG",window:w,streams_verified:decodedStreams,streams_decoded_this_continuation:newlyDecodedStreams,previously_decoded_streams_reused:restoredStreams});
 const p=input.logs[w];let log=await io.readOriginal(p);
 need(typeof log==="string","entire original log raw text");const parsed=scan(log,p,U,parseJSON);
 same(U.identity(J.write(parsed.summary)+"\n"),{bytes:p.source_log_census.bytes,sha256:p.source_log_census.sha256},"all actual original log census fields unchanged");
 same(parsed.summary.complete_BOM_prefix_rows,p.expected_BOM_prefix_rows,"only actual fixed original optional BOM logging prefixes");
 log=null;
 const invName="native3908-window/"+w+"/complete-inventory.json",terminal=parsed.summary.complete_terminal.value;
 const invPath="windows/"+w+"/transport-inventory.json";let invRaw,invSaved;
 if(prior.byPath.has(invPath)){
  const old=await io.readPrior(invPath);invRaw=old.raw;invSaved=old.storage;
  same(old.metadata.window,w,"old inventory window");same(old.metadata.kind,"complete_original_window_inventory","old inventory kind");
  same(old.metadata.original_member,invName,"old inventory member");same(old.metadata.source_log,p,"old inventory whole original log");same(old.metadata.complete_identity,terminal.inventory,"old inventory whole identity");
  restoreProof(parsed,old.metadata.transport_proof,invName,"complete-original-native3908-window-inventory",terminal.inventory,null);restoredFiles++;
 }else{
  const invDecoded=decode(parsed.byMember.get(invName),invName,"complete-original-native3908-window-inventory",terminal.inventory);
  invRaw=UTF8.decode(invDecoded.bytes);
  const invMeta=J.frozenCopy({window:w,kind:"complete_original_window_inventory",original_member:invName,complete_identity:terminal.inventory,source_log:p,transport_proof:invDecoded.proof});
  invSaved=await io.persistFile(invPath,invRaw,invMeta);
 }
 same(invSaved.complete_identity,terminal.inventory,"full inventory persistence return identity");
 const admitted=B.inventory(ctx,w,invRaw,parsed.summary);
 inventories.push({window:w,complete_identity:terminal.inventory,storage:invSaved,proof:admitted.proof});
 invRaw=null;
 const state={files:new Map(admitted.value.complete_files.map(x=>[x.path,x]))};
 const windowFiles=[];
 for(const row of admitted.value.complete_files){
  need(row.complete_identity.bytes<=16777216,"one full current file within original16MiB");
  const target="windows/"+w+"/"+row.path;let raw,saved;const proofs=[];
  const kind=row.admitted_original_report?"original_native_report":"complete_original_receiving_metadata";
  if(prior.byPath.has(target)){
   const old=await io.readPrior(target);raw=old.raw;saved=old.storage;
   same(old.metadata.window,w,"old captured file window");same(old.metadata.kind,kind,"old captured file kind");
   same(old.metadata.complete_original_inventory_row,row,"entire old captured file original inventory row");
   need(old.metadata.complete_transport_proofs.length===row.complete_parts.length,"all old captured strict transport proofs");
   const bytes=U.utf8(raw);let at=0;
   for(let k=0;k<row.complete_parts.length;k++){
    const part=row.complete_parts[k];need(part.start===at&&part.end<=bytes.length,"complete old transport byte range");
    const piece=bytes.subarray(part.start,part.end);same(U.identity(piece),part.raw_identity,"whole old transport raw range rehashed");
    if(row.admitted_original_report)UTF8.decode(piece);
    const proof=old.metadata.complete_transport_proofs[k];restoreProof(parsed,proof,part.member,part.role,part.raw_identity,part.compressed_identity);
    proofs.push(proof);at=part.end;parsed.byMember.delete(part.member);
   }
   need(at===bytes.length&&at===row.complete_identity.bytes,"whole old captured original EOF");same(U.identity(raw),row.complete_identity,"complete old reconstructed raw identity");restoredFiles++;
  }else{
   let bytes=new Uint8Array(row.complete_identity.bytes);const digest=streamingSHA256.create();let at=0;
   for(const part of row.complete_parts){
    const group=parsed.byMember.get(part.member);need(group,"one whole original part group");
    const got=decode(group,part.member,part.role,part.raw_identity);
    same(got.proof.compressed_identity,part.compressed_identity,"whole original compressed part identity");
    need(part.start===at&&part.end===at+got.bytes.length,"contiguous whole file part reconstruction");
    if(row.admitted_original_report)UTF8.decode(got.bytes);
    bytes.set(got.bytes,at);digest.update(got.bytes);at=part.end;
    proofs.push(got.proof);parsed.byMember.delete(part.member);
   }
   need(at===row.complete_identity.bytes,"whole original file EOF");
   same(digest.finish(),row.complete_identity,"incremental complete whole-file SHA and extent");
   same(U.identity(bytes),row.complete_identity,"independent whole reconstructed file identity");
   raw=UTF8.decode(bytes);bytes=null;
   const descriptor=J.frozenCopy({window:w,kind,complete_original_inventory_row:row,complete_transport_proofs:proofs});
   saved=await io.persistFile(target,raw,descriptor);
  }
  same(saved.complete_identity,row.complete_identity,"whole persisted original file identity");
  const receipt={window:w,path:row.path,kind,complete_identity:row.complete_identity,original_path:row.original_path,storage:saved,stream_count:proofs.length};
  if(row.admitted_original_report){need(!observedOriginals.has(row.original_path),"no duplicate old original report across windows");observedOriginals.add(row.original_path);}
  else receipt.metadata_binding=B.reviewMetadata(ctx,w,row.path,raw,row,state);
  files.push(receipt);windowFiles.push(receipt);raw=null;
  io.event({phase:"COMPLETE_FILE_PERSISTED_AND_BOUND",window:w,current_window_files:windowFiles.length,complete_files:files.length,complete_original_reports:observedOriginals.size,streams_verified:decodedStreams,streams_decoded_this_continuation:newlyDecodedStreams,previously_decoded_streams_reused:restoredStreams,raw_stream_bytes_verified:decodedRaw,chunks_verified:decodedChunks,chunks_decoded_this_continuation:newlyDecodedChunks,path:row.path,identity:row.complete_identity});
 }
 parsed.byMember.delete(invName);
 need(parsed.byMember.size===0,"every admitted member stream consumed exactly once");
 const metadata=B.closeMetadata(ctx,w,state);
 const terminalRaw=parsed.summary.complete_terminal.raw;
 const terminalPath="windows/"+w+"/export.json",terminalMeta=J.frozenCopy({window:w,kind:"complete_original_plaintext_export_terminal",complete_identity:U.identity(terminalRaw),original_log:p,original_line:parsed.summary.complete_terminal.line});let terminalSaved;
 if(prior.byPath.has(terminalPath)){const old=await io.readPrior(terminalPath);need(old.raw===terminalRaw,"whole old plaintext terminal exactly equals original log");same(old.metadata,terminalMeta,"complete old plaintext terminal source metadata");terminalSaved=old.storage;restoredFiles++;}
 else terminalSaved=await io.persistFile(terminalPath,terminalRaw,terminalMeta);
 windows.push({window:w,complete_current_files:windowFiles.length,complete_selected_originals:ctx.windows.complete_windows[w].files,complete_raw_bytes_including_inventory:terminal.complete_raw_bytes_including_inventory,complete_encoded_characters_including_inventory:terminal.complete_encoded_characters_including_inventory,original_log:p,original_inventory:invSaved,original_terminal:terminalSaved,metadata_binding:metadata,source_log_census:p.source_log_census});
 io.event({phase:"COMPLETE_WINDOW_BOUND",window:w,complete_files:files.length,complete_original_reports:observedOriginals.size,streams_verified:decodedStreams,streams_decoded_this_continuation:newlyDecodedStreams,previously_decoded_streams_reused:restoredStreams,chunks_verified:decodedChunks,chunks_decoded_this_continuation:newlyDecodedChunks});
}
same([...observedOriginals].sort(),ctx.plan.complete_files.map(r=>r.path),"all eighty-five original reports received once");
need(files.length===133&&inventories.length===3&&decodedStreams===210&&decodedChunks===687&&decodedRaw===65935972,"whole exact actual three-window current-file/raw/chunk/stream population");
const original=files.filter(x=>x.kind==="original_native_report");
need(original.length===85&&original.reduce((n,r)=>n+r.complete_identity.bytes,0)===33665062&&original.reduce((n,r)=>n+r.stream_count,0)===114,"all eighty-five whole reports and114original streams");
need(restoredFiles===75&&restoredStreams===131&&restoredChunks===542&&restoredRaw===51745495,"every previously decoded and captured stream recovered without decoder");
need(newlyDecodedStreams===79&&newlyDecodedChunks===145&&newlyDecodedRaw===14190477,"only all previously unprocessed original streams decoded");
const completePrior=io.finishPrior();
const result={schema:"heptatorch.main3908.original85-host.complete-continuation-receipt.v1",status:"PASS_COMPLETE_ORIGINAL85_REPORTS_FROM_PRIOR_CAPTURES_AND_REMAINING_STREAMS_BYTES_ONLY",complete_original_failed_actual_preserved:completePrior,continuation_counts:{prior_files_re_read:restoredFiles,prior_streams_not_redecoded:restoredStreams,prior_chunks_not_redecoded:restoredChunks,prior_raw_bytes_not_redecoded:restoredRaw,newly_decoded_streams:newlyDecodedStreams,newly_decoded_chunks:newlyDecodedChunks,newly_decoded_raw_bytes:newlyDecodedRaw},receiving_run:input.receiving,original_failed_native_run:ctx.contract.original,original_artifact:{id:ctx.contract.artifact_id,...ctx.contract.zip},complete_source_admission:ctx.proof,complete_windows:windows,complete_inventory_files:inventories,complete_files:files,complete_original_reports:original,counts:{original_reports:85,original_report_parts:114,original_report_bytes:33665062,current_files:133,inventory_files:3,plaintext_terminal_files:3,decoded_streams:decodedStreams,decoded_chunks:decodedChunks,decoded_raw_bytes_including_inventories:decodedRaw,encoded_characters_including_inventories:8980016},all_original_raw_bytes_UTF8_and_SHA_verified:true,all_report_ranges_contiguous_and_complete:true,all_current_receiving_metadata_preserved:true,all_historical_physical_integers_lossless:true,all_per_window_original_caps_retained:true,all_complete_raw_files_captured_before_storage:true,complete_source_and_metadata_binding_checks:B.checks(),original_missing_intended_reports:ctx.plan.missing_intended_reports,original_inline_global_failure_preserved:true,original_native_failure_reclassified:false,host_original_ZIP_received:false,host_original_gzip_or_TAR_received:false,host_ELF_or_stack_recomputed:false,new_native_execution:false,new_Torch_execution:false,full_native_qualification:false,numeric_semantics_qualification:"HOLD"};
const raw=J.write(result)+"\n";
io.captureResult(raw);
return{result,raw,identity:U.identity(raw)};
}