function createMain3908Window10SavedSources(C,M,IO){
"use strict";
const {U,UTF8,parseJSON,codec,verifySavedChunks,eq,git}=C;
const oldIndexes=new Map(),expectedParts=new Map(),meta=new Map(),checks=[],savedChecks=[],newDecoded=[],publications=[];
let nextPart=992,metadataCalls=0,initialized=false,pendingSaved=null;
function need(v,m){if(!v)throw Error("W10 bounded saved source: "+m);checks.push(m);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function pin(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"whole immutable source pin");return p;}
function decode(raw){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless saved metadata");return p.value;}
function validatePart(r,p){
 need(r.ordinal===p.ordinal&&r.file_ordinal===p.file_ordinal&&r.part_index===p.part_index&&r.window===10&&r.start===p.start&&r.end_exclusive===p.end_exclusive&&r.member===p.member&&r.role===p.role&&eq(r.raw_identity,p.raw_identity),"all original saved part fields "+p.ordinal);
 const expected={member:p.member,role:p.role,complete_identity:p.raw_identity,compressed_identity:p.compressed_identity,chunks:p.chunk_count,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true};
 need(eq(r.complete_original_transport,expected),"entire unchanged prior transport proof "+p.ordinal);
 need(eq(r.complete_canonical_base64_identity,id(pin(r.complete_canonical_base64_blob)))&&r.complete_canonical_base64_blob.complete_remote_readback_verified===true,"entire original saved canonical blob pin "+p.ordinal);
}
need(M&&M.parts.length===31&&eq(M.parts.map(p=>p.ordinal),Array.from({length:31},(_,i)=>992+i)),"exact original31 intervals");
need(M.prior.length===27&&eq(M.prior.map(p=>p.ordinal),Array.from({length:27},(_,i)=>992+i)),"exact prior27 indexes");
need(M.metadata.length===2&&M.metadata[0].member==="recovery/window-0010/complete-delivery.json"&&M.metadata[1].member==="recovery/window-0010/complete-index.json","two saved complete metadata sources");
need(M.metadata[0].role==="complete-main3908-streaming-delivery-proof"&&M.metadata[0].label==="window-10/complete-delivery.json"&&M.metadata[1].role==="complete-main3908-streaming-window-index"&&M.metadata[1].label==="window-10/complete-index.json","exact original metadata roles and publication labels");
for(const p of M.parts){need(p.window===10&&p.raw_identity.bytes<=675000,"unchanged per-part bound");expectedParts.set(p.ordinal,p);}
for(const row of M.prior){pin(row.complete_index);need(row.complete_observed_part_record&&row.complete_observed_part_record.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1","original part-index schema");oldIndexes.set(row.ordinal,row);}
pin(M.original_start);pin(M.first_missing_canonical_pin);
async function initialize(){
 need(!initialized,"metadata initialization once");initialized=true;
 for(const e of M.metadata){
  pin(e.pin);const raw=await IO.read(e.pin,"saved-metadata/"+e.member);
  need(typeof raw==="string"&&eq(U.identity(raw),id(e.pin))&&git(raw)===e.pin.blob_sha,"complete saved metadata body "+e.member);
  meta.set(e.member,{...e,raw,bytes:UTF8.encode(raw),called:false,published:false});
 }
}
function metadata(rows,member,role,expected,format){
 need(initialized&&meta.has(member),"only two admitted saved metadata streams");
 const e=meta.get(member);need(!e.called&&role===e.role&&eq(expected,id(e.pin)),"one exact saved metadata binding");
 const verified=verifySavedChunks(rows,member,role,expected,format,e.bytes);e.called=true;metadataCalls++;
 savedChecks.push({kind:"saved-metadata",member,complete_saved_body:e.pin,complete_current_encoded_and_saved_byte_verification:verified.proof,original_zlib_inflate_called:false});
 return verified;
}
async function part(p,rows,format,base64,transport){
 need(initialized&&p.ordinal===nextPart&&eq(p,expectedParts.get(p.ordinal)),"each exact original interval once and in source order");
 need(pendingSaved===null,"prior saved publication consumed before next interval");nextPart++;
 if(oldIndexes.has(p.ordinal)){
  const binding=oldIndexes.get(p.ordinal),rawIndex=await IO.read(binding.complete_index,"prior-index/"+p.ordinal),record=decode(rawIndex);
  need(eq(record,binding.complete_observed_part_record),"entire prior index equals the fixed read-only recovery record "+p.ordinal);
  need(record.original_run===50555634386&&eq(record.complete_data_plan,M.data_plan)&&eq(record.complete_start,M.original_start)&&record.all_original_byte_hashes_and_roundtrip_verified===true&&record.native_or_application_qualified===false,"original index source/START/scope unchanged "+p.ordinal);
  const receipt=record.complete_part;validatePart(receipt,p);
  const raw=await IO.read(receipt.complete_canonical_base64_blob,"prior-raw/"+p.ordinal);
  need(typeof raw==="string"&&raw.length<=900000&&eq(U.identity(raw),receipt.complete_canonical_base64_identity)&&git(raw)===receipt.complete_canonical_base64_blob.blob_sha,"complete existing canonical raw bytes "+p.ordinal);
  const bytes=codec.decodeBase64(raw);
  need(base64(bytes)===raw&&eq(U.identity(bytes),p.raw_identity),"full existing raw interval and canonical roundtrip "+p.ordinal);
  const verified=verifySavedChunks(rows,p.member,p.role,p.raw_identity,format,bytes);
  need(eq(verified.proof.compressed_identity,p.compressed_identity)&&verified.chunks.length===p.chunk_count&&verified.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===p.encoded_characters,"complete unchanged encoded stream for saved interval "+p.ordinal);
  savedChecks.push({kind:"saved-part",ordinal:p.ordinal,original_index:binding.complete_index,original_raw:receipt.complete_canonical_base64_blob,complete_current_encoded_and_saved_byte_verification:verified.proof,complete_original_transport_proof_retained:receipt.complete_original_transport,original_zlib_inflate_called:false});
  pendingSaved={label:"raw-parts/"+String(p.ordinal).padStart(4,"0")+".base64",raw,pin:receipt.complete_canonical_base64_blob};
  return{bytes,chunks:verified.chunks,proof:receipt.complete_original_transport};
 }
 need(p.ordinal===1019+newDecoded.length&&p.ordinal<=1022,"only four explicitly authorized new compressed streams");
 const audit={ordinal:p.ordinal,member:p.member,raw_identity:p.raw_identity,stage:"ORIGINAL_DECODER_CALL_DISPATCHED"};newDecoded.push(audit);
 const got=transport.decodeChunks(rows,p.member,p.role,p.raw_identity,format);
 audit.stage="ORIGINAL_DECODER_RETURNED";audit.complete_original_transport=got.proof;
 return got;
}
async function publish(raw,label){
 need(typeof raw==="string"&&typeof label==="string","complete publication text");
 for(const e of meta.values()){
  if(label===e.label){need(e.called&&!e.published&&raw===e.raw,"same fully read saved metadata, no recreation");e.published=true;e.raw=null;publications.push({kind:"reused-saved-metadata",label,complete_existing_blob:e.pin});return e.pin;}
 }
 if(pendingSaved){
  need(label===pendingSaved.label&&raw===pendingSaved.raw,"same full saved part bytes under original label");
  const result=pendingSaved.pin;publications.push({kind:"reused-saved-raw",label,complete_existing_blob:result});pendingSaved=null;return result;
 }
 const m=/^raw-parts\/(1019|1020|1021|1022)\.base64$/.exec(label);
 need(m&&Number(m[1])===1019+publications.filter(r=>r.kind==="new-scope-raw-publication").length,"only one ordered publication for each allowed new stream");
 const expected={blob_sha:git(raw),...U.identity(raw)};
 need(expected.bytes<=900000,"unchanged canonical storage bound");
 if(Number(m[1])===1019)need(expected.blob_sha===M.first_missing_canonical_pin.blob_sha&&eq(id(expected),id(M.first_missing_canonical_pin)),"first missing raw exactly matches preserved404 target");
 const result=await IO.publish("remaining4/"+label,raw,expected);
 need(result.blob_sha===expected.blob_sha&&eq(id(result),id(expected))&&result.complete_remote_readback_verified===true,"new-scope bytes actually saved and read back");
 publications.push({kind:"new-scope-raw-publication",ordinal:Number(m[1]),label,complete_blob:result});return result;
}
function priorIndex(receipt){
 const row=oldIndexes.get(receipt.ordinal);if(!row)return null;
 need(eq(receipt,row.complete_observed_part_record.complete_part),"prior complete part returned without any field rewrite");
 return{ordinal:row.ordinal,file_ordinal:row.file_ordinal,part_index:row.part_index,complete_index:row.complete_index};
}
function audit(){return{prior_saved_part_count:savedChecks.filter(x=>x.kind==="saved-part").length,saved_metadata_count:metadataCalls,new_compressed_stream_calls:newDecoded.length,complete_new_stream_calls:newDecoded,complete_saved_byte_reviews:savedChecks,complete_publications:publications,original_prior_inflate_called:false,current_attempt_decoder_scope:"1019..1022 only",complete_checks:checks};}
function complete(){need(nextPart===1023&&pendingSaved===null&&metadataCalls===2&&savedChecks.filter(x=>x.kind==="saved-part").length===27&&newDecoded.length===4&&newDecoded.every(x=>x.stage==="ORIGINAL_DECODER_RETURNED")&&publications.filter(x=>x.kind==="new-scope-raw-publication").length===4&&[...meta.values()].every(x=>x.called&&x.published),"all31 exact intervals and only four new decodes complete");return audit();}
return Object.freeze({initialize,metadata,part,publish,priorIndex,audit,complete});
}
