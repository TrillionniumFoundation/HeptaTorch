function createMain3870Original840StoredReader(S){
 "use strict";
 const {U,UTF8,need,equal,same,fact,fixed,L}=S;
 function id(v){return {bytes:v.bytes,sha256:v.sha256};}
 function open(resultRaw,resultPin,payloadIndexRaw,payloadIndexPin){
  same(U.identity(resultRaw),resultPin,"complete immutable original840 result");same(U.identity(payloadIndexRaw),payloadIndexPin,"complete immutable lossless payload index");
  const result=S.parse(resultRaw,"complete original840 stored result"),index=S.parse(payloadIndexRaw,"complete original840 payload storage index");
  need(result.schema==="heptatorch.main3870.complete-original840-host-receipt.v1"&&result.status===fixed.expected_actual_receipt_status,"fixed complete original840 result");
  equal(result.receiving_run,fixed.receiving,"stored exact receiving run");equal(result.original_producing_run,fixed.original,"stored exact original producing identity");
  need(result.receiving_run_conclusion==="failure"&&result.original_window2_finalization_failure_preserved===true&&result.host_received_all840_original_file_bytes===true&&result.host_independently_received_original_ZIP===false&&result.host_independently_received_entire_TAR===false&&result.qualification==="HOLD_COMPLETE_ORIGINAL_APPLICATION_SEMANTIC_REVIEW","stored transport and original failure scope");
  need(result.complete_files.length===840&&result.complete_stream_receipts.length===930,"complete original result file/stream census");
  need(index.schema==="heptatorch.main3870.original840.lossless-original-encoded-storage.v1"&&index.receiving_run===fixed.receiving.run_id&&index.original_artifact===fixed.original.artifact_id&&index.original_encoded_characters===10441084&&index.original_encoded_streams===930&&index.storage_part_maximum_bytes===675000,"exact original encoded storage profile");
  need(index.archive_reencoded===false&&index.original_payload_byte_hashes_verified_before_storage===true,"original compressed strings preserved, no regenerated archive");
  same(index.complete_original_result,resultPin,"stored payload/result binding");
  need(index.complete_streams.length===930&&new Set(index.complete_streams.map(x=>x.member)).size===930,"every stored original stream exactly once");
  let at=0;
  for(let n=0;n<index.parts.length;n++){const p=index.parts[n];need(p.index===n&&p.start===at&&p.end_exclusive===Math.min(10441084,at+675000),"all exact stored ASCII payload ranges");fact(id(p),675000,"stored encoded part");need(p.bytes===p.end_exclusive-p.start&&/^[a-f0-9]{40}$/.test(p.blob_sha),"complete immutable stored payload part");at=p.end_exclusive;}
  need(at===10441084,"whole original encoded storage EOF");
  const streams=new Map(),receiptMap=new Map(result.complete_stream_receipts.map(x=>[x.member,x]));
  at=0;
  for(const stream of index.complete_streams){
   const r=receiptMap.get(stream.member);
   need(r&&stream.start===at&&stream.end_exclusive===at+r.encoded_characters,"all exact original compressed stream ranges");
   same(stream.encoded_identity,r.encoded_identity,"complete original stream text pin");same(stream.complete_identity,r.complete_identity,"complete original raw stream identity");same(stream.compressed_identity,r.compressed_identity,"whole original compressed identity");
   need(stream.role===r.role&&stream.chunk_count===r.chunk_count,"stored original stream role/count");
   streams.set(stream.member,stream);at=stream.end_exclusive;
  }
  need(at===10441084,"all stored original stream bytes accounted for");
  const cache={ordinal:-1,raw:null};
  async function readPart(p,readBlobRaw){
   if(cache.ordinal===p.index)return cache.raw;
   const raw=await readBlobRaw(p.blob_sha);
   need(typeof raw==="string"&&/^[A-Za-z0-9+/=]*$/.test(raw),"stored original Base64 text only");
   same(U.identity(raw),p,"whole independent stored payload readback");
   cache.ordinal=p.index;cache.raw=raw;return raw;
  }
  async function encodedFor(stream,readBlobRaw){
   let raw="",at=stream.start;
   for(const p of index.parts){if(p.end_exclusive<=at||p.start>=stream.end_exclusive)continue;
    need(p.start<=at,"stored stream part has no gap");const part=await readPart(p,readBlobRaw),end=Math.min(p.end_exclusive,stream.end_exclusive);
    raw+=part.slice(at-p.start,end-p.start);at=end;
   }
   need(at===stream.end_exclusive,"entire original encoded stream recovered");same(U.identity(raw),stream.encoded_identity,"whole original encoded text readback");return raw;
  }
  async function readFile(ordinal,readBlobRaw,onRange){
   need(Number.isSafeInteger(ordinal)&&ordinal>=0&&ordinal<840&&typeof readBlobRaw==="function"&&(onRange===undefined||typeof onRange==="function"),"one exact immutable original file reader");
   const file=result.complete_files[ordinal],t=file.complete_original_transport_row;
   need(file.ordinal===ordinal&&file.path===S.selectedPaths[ordinal]&&t.ordinal===ordinal&&t.path===file.path,"same fixed whole original path and ordinal");
   same(file.identity,t.identity,"whole original file pin");
   fact(file.identity,L.maximum_member_bytes,"whole selected file");
   const whole=S.SHA.create(),pieces=onRange===undefined?[]:null;let at=0;
   for(let n=0;n<t.parts.length;n++){
    const part=t.parts[n],stream=streams.get(part.member);
    need(stream&&part.index===n&&part.start===at&&part.end_exclusive===Math.min(file.identity.bytes,at+L.maximum_part_bytes)&&stream.role===part.role,"unchanged exact original range and role");
    same(stream.complete_identity,part.complete_identity,"stored range raw identity");same(stream.compressed_identity,part.compressed_identity,"stored range compressed identity");
    const encoded=await encodedFor(stream,readBlobRaw),compressed=S.codec.decodeBase64(encoded);
    same(U.identity(compressed),stream.compressed_identity,"complete stored original zlib bytes");
    const bytes=S.codec.inflateZlib(compressed,stream.complete_identity.bytes);
    same(U.identity(bytes),stream.complete_identity,"complete restored original bytes with zlib EOF and Adler32");
    whole.update(bytes);
    if(onRange!==undefined){const before=id(stream.complete_identity),value=onRange(bytes,S.copy({ordinal,path:file.path,index:n,start:at,end_exclusive:part.end_exclusive,identity:before}));need(value===undefined,"synchronous bounded original byte-range consumer");same(U.identity(bytes),before,"consumer did not mutate restored original range");}
    else pieces.push(bytes);
    at=part.end_exclusive;
   }
   need(at===file.identity.bytes,"complete original selected file EOF");same(whole.finish(),file.identity,"complete original whole-file SHA256");
   const receipt=S.copy({ordinal,path:file.path,identity:file.identity,complete_original_bytes_restored:true,whole_SHA256_and_EOF_verified:true,original_case_semantics_recomputed:false});
   if(onRange!==undefined)return receipt;
   const bytes=new Uint8Array(file.identity.bytes);let offset=0;for(const p of pieces){bytes.set(p,offset);offset+=p.length;}
   need(offset===bytes.length,"whole original file byte materialization");return {bytes,receipt};
  }
  return Object.freeze({readFile,completeFileCount:840,completeOriginalBytes:112578843,originalResult:result});
 }
 return Object.freeze({open});
}