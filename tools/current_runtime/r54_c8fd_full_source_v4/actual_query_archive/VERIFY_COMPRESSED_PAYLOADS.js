function verifyCompleteQueryPayloadTransport(published, envelopeText, B, base64, normalize) {
 "use strict";
 const need=(v,s)=>{if(!v)throw Error(s);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(Array.isArray(published)&&published.length===7,"all seven payloads");
 const seen=new Set(),verified=[];
 for(const item of published){
  const a=item.artifact;
  need(!seen.has(a.path)&&Number.isSafeInteger(a.bytes)&&a.bytes>0,"unique bounded artifact");seen.add(a.path);
  need(item.parts.length===Math.ceil(a.bytes/524288),"all artifact parts");
  const full=new Uint8Array(a.bytes);let at=0,chunks=0,eofs=0,version=null;
  for(let pi=0;pi<item.parts.length;pi++){
   const entry=item.parts[pi],text=envelopeText[entry.envelope.sha];
   need(typeof text==="string"&&B.gitsha(text)===entry.envelope.sha,"whole envelope Git identity");
   const tp=B.pin(text);need(tp.bytes===entry.envelope.bytes&&tp.sha256===entry.envelope.sha256,"whole envelope content pin");
   const p=JSON.parse(text);
   need(p.schema==="r54.c8fd.source-v4.exact-compressed-payload-readback-part.v1"&&same(p.artifact,a)&&same(p.declared_decoded,item.declared_decoded),"complete artifact/declared decoded identity");
   need(p.part_index===pi&&p.part_count===item.parts.length&&p.offset===at&&p.bytes===Math.min(524288,a.bytes-at),"ordered full part range");
   need(p.whole_compressed_sha256_verified===true&&p.decoded_independently_verified===false,"honest exact compressed-only scope");
   if(version===null)version=p.expected_version;need(p.expected_version===version,"all chunks one fixed file version");
   if(pi===0){const i=normalize(p.whole_file_info);need(i.size===a.bytes&&i.sha256===a.sha256&&i.version===version,"whole file_info identity");}
   else need(p.whole_file_info===null,"single original file_info receipt");
   const start=at;
   for(const c of p.raw_complete_read_calls){
    const r=normalize(c.response),bytes=base64(r.data_base64);
    need(r.path===a.path&&r.size===a.bytes&&r.version===version&&c.offset===at&&r.offset===at,"complete original chunk location");
    need(bytes.length===Math.min(65536,a.bytes-at)&&r.next_offset===at+bytes.length&&B.sha256(bytes)===r.chunk_sha256,"actual complete chunk extent and hash");
    need(r.eof===(r.next_offset===a.bytes),"EOF exactly at complete file end");
    full.set(bytes,at);at=r.next_offset;chunks++;if(r.eof)eofs++;
   }
   const pp=B.pin(full.subarray(start,at));
   need(at-start===p.bytes&&pp.sha256===p.sha256&&p.sha256===entry.sha256&&entry.offset===start&&entry.bytes===p.bytes,"independent part byte hash");
  }
  need(at===a.bytes&&eofs===1&&B.sha256(full)===a.sha256,"complete compressed bytes reconstructed and hashed");
  verified.push({artifact:a,version,parts:item.parts.length,chunks,one_exact_EOF:true,whole_compressed_bytes_verified:true,declared_decoded:item.declared_decoded,decoded_independently_verified:false});
 }
 return {schema:"r54.c8fd.source-v4.query-seven-payload-transport-verification.v1",status:"PASS_ALL_SEVEN_COMPLETE_COMPRESSED_PAYLOADS_ONLY",artifacts:verified,compressed_bytes:verified.reduce((s,x)=>s+x.artifact.bytes,0),declared_decoded_bytes:verified.reduce((s,x)=>s+x.declared_decoded.bytes,0),all_raw_H_receipts_preserved:true,all_Git_envelopes_full_readback:true,models_reexecuted:false,new_host_processes:0,full_SOURCE_admission:null,decoded_independently_verified:false};
}