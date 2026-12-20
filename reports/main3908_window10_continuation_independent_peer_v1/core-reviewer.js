function reviewWindow10ContinuationCore(input,U,git){
"use strict";
const checks=[];function need(v,m){if(!v)throw Error("W10 independent SOURCE core: "+m);checks.push(m);}
function id(p,raw,label){need(typeof raw==="string","whole text "+label);const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256&&git(raw)===p.blob_sha,"whole immutable identity "+label);}
function one(raw,s,label){const p=raw.indexOf(s);need(p>=0&&raw.indexOf(s,p+1)<0,"unique complete source interval "+label);return p;}
const roles=["generator","input","derivation","window","saved","saved_sources","collection","corrected_io"];
for(const r of roles)id(input.pins[r],input.sources[r],r);
const before=JSON.parse(input.sources.input),proof=JSON.parse(input.sources.derivation);
const window=input.sources.window,saved=input.sources.saved,sources=input.sources.saved_sources;
need(Object.keys(before).join(",")==="complete_original_window,complete_original_strict12","two complete original inputs");
need(proof.complete_original_window===before.complete_original_window&&proof.complete_original_strict12===before.complete_original_strict12,"complete original producer source bytes");
need(proof.complete_window===window&&proof.complete_saved_verifier===saved,"whole candidate equality");
function applyAll(original,edits,expected,output,label){need(edits.length===expected.length,"exact edit count "+label);let raw=original;
for(let i=0;i<expected.length;i++){const[b,a]=expected[i],e=edits[i],p=one(raw,b,label+i);need(e.before===b&&e.after===a&&e.character_offset===p,"full edit coordinate "+label+i);need(JSON.stringify(U.identity(raw))===JSON.stringify(e.before_identity),"whole intermediate before "+label+i);raw=raw.slice(0,p)+a+raw.slice(p+b.length);need(JSON.stringify(U.identity(raw))===JSON.stringify(e.after_identity),"whole intermediate after "+label+i);}
need(raw===output,"complete forward "+label);for(const e of edits.slice().reverse()){need(raw.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact inverse coordinate "+label+e.character_offset);raw=raw.slice(0,e.character_offset)+e.before+raw.slice(e.character_offset+e.after.length);}need(raw===original,"whole exact reverse "+label);}
applyAll(before.complete_original_window,proof.window_edits,[
["function createMain3908Fixed1071WindowReceiver(U,UTF8,parseJSON,codec,transport,Plan,streamSHA){","function createMain3908Window10ContinuationReceiver(U,UTF8,parseJSON,codec,transport,Plan,streamSHA,Saved){"],
['const pd=transport.decodeChunks(all,proofName,"complete-main3908-streaming-delivery-proof",end.complete_delivery_proof,fmt);','const pd=Saved.metadata(all,proofName,"complete-main3908-streaming-delivery-proof",end.complete_delivery_proof,fmt);'],
['const id=transport.decodeChunks(all,indexName,"complete-main3908-streaming-window-index",cw.complete_index,fmt);','const id=Saved.metadata(all,indexName,"complete-main3908-streaming-window-index",cw.complete_index,fmt);'],
["const got=transport.decodeChunks(all,p.member,p.role,p.raw_identity,fmt);","const got=await Saved.part(p,all,fmt,base64,transport);"]
],window,"Window");
const marker="async function finalizeFile(token,ordinal,receipts,io){",a=one(before.complete_original_window,marker,"old finalizer"),b=one(window,marker,"new finalizer");
need(before.complete_original_window.slice(a)===window.slice(b),"whole finalizer and exports unchanged");
const strict=before.complete_original_strict12,ds=one(strict,"function decodeChunks(rows, member, role, expected, format) {","original decoder"),de=one(strict,"\n  function equal(left,right) {","decoder following helper");
const decode=strict.slice(ds,de).trimEnd();need(decode===proof.complete_original_decode_body,"complete actual original decoder body");
const vs=one(saved,"function verifySavedChunks(","new saved verifier"),ve=one(saved,"\nreturn Object.freeze({verifySavedChunks});","new verifier exports");
applyAll(decode,proof.saved_verifier_edits,[
["function decodeChunks(rows, member, role, expected, format) {","function verifySavedChunks(rows, member, role, expected, format, savedBytes) {"],
["const bytes = codec.inflateZlib(compressed, expected.bytes);",'need(savedBytes instanceof Uint8Array, "whole verified saved arbitrary bytes");\n    const bytes = savedBytes;'],
["complete_base64_and_deflate_extent_verified: true, Adler32_verified: true,\n      whole_compressed_and_raw_SHA256_verified: true","complete_base64_extent_verified: true, saved_raw_SHA256_verified: true,\n      zlib_inflate_called: false, original_prior_deflate_proof_not_reissued: true,\n      whole_compressed_and_raw_SHA256_verified: true"]
],saved.slice(vs,ve).trimEnd(),"saved verifier");
need(proof.complete_original_helpers.length===4,"four exact original support helpers");for(const h of proof.complete_original_helpers){one(strict,h,"original support");one(saved,h,"unchanged copied support");}

need(!saved.includes("inflateZlib(")&&!sources.includes("inflateZlib("),"saved verifier and adapter have no inflater");
need((sources.match(/transport\.decodeChunks\(/g)||[]).length===1,"one original decoder callsite");
const oldRoute=one(sources,"if(oldIndexes.has(p.ordinal)){","prior branch"),newGuard=one(sources,'need(p.ordinal===1019+newDecoded.length&&p.ordinal<=1022,"only four explicitly authorized new compressed streams");',"new-only guard"),newCall=one(sources,"const got=transport.decodeChunks(rows,p.member,p.role,p.raw_identity,format);","new-only call");
need(oldRoute<newGuard&&newGuard<newCall,"old saved route returns before exact new-only guard");
const invariants=[
["saved_sources","M.parts.length===31&&eq(M.parts.map(p=>p.ordinal),Array.from({length:31},(_,i)=>992+i))"],
["saved_sources","M.prior.length===27&&eq(M.prior.map(p=>p.ordinal),Array.from({length:27},(_,i)=>992+i))"],
["saved_sources",'M.metadata.length===2&&M.metadata[0].member==="recovery/window-0010/complete-delivery.json"&&M.metadata[1].member==="recovery/window-0010/complete-index.json"'],
["saved_sources","p.window===10&&p.raw_identity.bytes<=675000"],
["saved_sources","p.ordinal===nextPart&&eq(p,expectedParts.get(p.ordinal))"],
["saved_sources","pendingSaved===null"],
["saved_sources","eq(record,binding.complete_observed_part_record)"],
["saved_sources","record.original_run===50555634386&&eq(record.complete_data_plan,M.data_plan)&&eq(record.complete_start,M.original_start)"],
["saved_sources","record.all_original_byte_hashes_and_roundtrip_verified===true&&record.native_or_application_qualified===false"],
["saved_sources","raw.length<=900000&&eq(U.identity(raw),receipt.complete_canonical_base64_identity)&&git(raw)===receipt.complete_canonical_base64_blob.blob_sha"],
["saved_sources","base64(bytes)===raw&&eq(U.identity(bytes),p.raw_identity)"],
["saved_sources","return{bytes,chunks:verified.chunks,proof:receipt.complete_original_transport};"],
["saved_sources","eq(receipt,row.complete_observed_part_record.complete_part)"],
["saved_sources","raw===e.raw"],
["saved_sources","raw===pendingSaved.raw"],
["saved_sources","expected.bytes<=900000"],
["saved_sources","expected.blob_sha===M.first_missing_canonical_pin.blob_sha&&eq(id(expected),id(M.first_missing_canonical_pin))"],
["saved_sources","result.complete_remote_readback_verified===true"],
["saved_sources","nextPart===1023&&pendingSaved===null&&metadataCalls===2"],
["saved_sources",'newDecoded.length===4&&newDecoded.every(x=>x.stage==="ORIGINAL_DECODER_RETURNED")'],
["saved_sources","original_prior_inflate_called:false"],
["saved_sources",'current_attempt_decoder_scope:"1019..1022 only"'],
["saved_sources","r.ordinal===p.ordinal&&r.file_ordinal===p.file_ordinal&&r.part_index===p.part_index&&r.window===10"],
["saved_sources","r.start===p.start&&r.end_exclusive===p.end_exclusive&&r.member===p.member&&r.role===p.role&&eq(r.raw_identity,p.raw_identity)"],
["saved_sources","compressed_identity:p.compressed_identity,chunks:p.chunk_count"],
["saved_sources","complete_base64_and_deflate_extent_verified:true,Adler32_verified:true"],
["saved_sources","eq(r.complete_original_transport,expected)"],
["saved_sources","complete_current_encoded_and_saved_byte_verification:verified.proof"],
["saved_sources","complete_original_transport_proof_retained:receipt.complete_original_transport"],
["saved","Object.keys(row).sort().join(\",\") === exactFields"],
["saved","row.chunk_index === index && row.chunk_count === chunks.length"],
["saved","same(row.complete_identity, expected"],
["saved","same(row.compressed_identity, first.compressed_identity"],
["saved","row.chunk_text_sha256 === identity(row.encoded).sha256"],
["saved","row.complete_zlib_EOF_and_byte_roundtrip === true"],
["saved","same(identity(compressed), first.compressed_identity"],
["saved","same(identity(bytes), expected"],
["saved","zlib_inflate_called: false, original_prior_deflate_proof_not_reissued: true"],
["window","proofEncoded<=524288&&indexEncoded<=524288&&dataEncoded<=3145728&&proofEncoded+indexEncoded+dataEncoded<=4194304"],
["window","rawTotal<=67108864&&referenceTotal<=67108864&&fileRows.length+2<=256"],
["window","eq(preparedEnds[0].value,cw.complete_EOF)"],
["window","eq(U.identity(preparedRaw),cw.complete_log)"],
["window","eq(order,allowed)"],
["window","all_parts_persisted:true"],
["window","whole_original_file_completion_still_requires_all_parts_and_hash:true"],
["collection","windowPins.length===16"],
["collection","complete_part_indexes.map(r=>r.ordinal),p.complete_part_ordinals"],
["collection","expectedFinished=p.file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(r=>r.window))===n)"]
];
for(let i=0;i<invariants.length;i++){const[r,s]=invariants[i];need(input.sources[r].includes(s),"complete preserved interface invariant "+i+" "+r+" "+s);}
return {schema:"heptatorch.main3908.window10-continuation-independent-core-peer.v1",status:"PASS_SOURCE_CORE_ONLY_RUNNER_AND_FIXED_BINDING_PENDING",checks:checks.length,complete_checks:checks,complete_source_read_roster:roles.map(role=>({role,...input.pins[role]})),whole_original_Window_restored:true,whole_original_strict_decoder_restored:true,unchanged_finalizeFile:true,only_new_decoder_ordinals:[1019,1020,1021,1022],old_execution_outcome:"UNKNOWN",runner_and_GO_and_current_terminal_not_yet_reviewed:true,actual_original_log_read:false,actual_part_read:false,actual_codec_called:false,START_created:false,native_or_Torch_executed:false,refs_written:false};
}
