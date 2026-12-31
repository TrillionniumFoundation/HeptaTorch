function(codec,sha256,sha1,ledgerRaw,envelopeRaws){
 const need=codec.need,start=Date.now(),pin=x=>sha256(typeof x==="string"?codec.bytes(x):x);
 function git(x){const b=typeof x==="string"?codec.bytes(x):x,h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 function same(p,q){return p.bytes===q.bytes&&p.sha256===q.sha256;}
 function response(x){need(x.isError===false&&x.content.length===1&&x.content[0].type==="text"&&typeof x.content[0].text==="string","original complete success response");return x.content[0].text;}
 need(git(ledgerRaw)==="b201f9d7fa47f8bb74dcdf79bed311f05ec0f489"&&pin(ledgerRaw).bytes===28961,"entire original immutable Owner ledger");
 const ledger=JSON.parse(ledgerRaw),matches=ledger.artifacts.filter(x=>x.id==="prior_e09_owner_source");need(matches.length===1,"one exact original artifact");const a=matches[0];
 need(a.part_count===15&&a.parts.length===15&&envelopeRaws.length===15&&same(a.artifact,{bytes:7661914,sha256:"7961ac593ec726344339caef32fc9cacddf58586d12fdd2eb82a68a64ca3a14c"})&&same(a.declared_decoded,{bytes:34053785,sha256:"b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d"}),"complete original prior19 carrier");
 const compressed=new Uint8Array(a.artifact.bytes),records=[],parts=[];let at=0,beforeRaw=null,afterRaw=null;
 for(let i=0;i<15;i++){
  const p=a.parts[i],raw=envelopeRaws[i];need(same(pin(raw),p.envelope)&&git(raw)===p.envelope.sha,"entire original envelope Git identity");const e=JSON.parse(raw);
  need(e.part_index===i&&e.part_count===15&&e.offset===at&&e.bytes===p.bytes&&e.sha256===p.sha256&&same(e.artifact,a.artifact)&&e.artifact.path===a.artifact.path&&same(e.declared_decoded,a.declared_decoded)&&e.expected_version===a.expected_version,"all original envelope bindings");
  if(e.whole_file_info!==null){const v=response(e.whole_file_info);need(beforeRaw===null||beforeRaw===v,"one complete original before response");beforeRaw=v;}
  if(e.whole_file_info_after!==null){const v=response(e.whole_file_info_after);need(afterRaw===null||afterRaw===v,"one complete original after response");afterRaw=v;}
  const begin=at;
  for(const call of e.raw_complete_read_calls){const request=call.request,rawResponse=response(call.response),r=JSON.parse(rawResponse),b=codec.b64(r.data_base64);
   need(call.offset===at&&request.expected_version===a.expected_version&&request.host==="ai395"&&request.limit===65536&&request.offset===at&&request.path===a.artifact.path&&Object.keys(request).length===5,"entire original read request");
   need(r.offset===at&&r.next_offset===at+b.length&&b.length===Math.min(65536,a.artifact.bytes-at)&&r.chunk_sha256===pin(b).sha256&&r.path===a.artifact.path&&r.size===a.artifact.bytes&&r.version===a.expected_version&&r.eof===(at+b.length===a.artifact.bytes),"all original page predicates");
   compressed.set(b,at);records.push({offset:at,next_offset:r.next_offset,bytes:b.length,sha256:r.chunk_sha256,eof:r.eof,complete_original_response:pin(rawResponse)});at=r.next_offset;
  }
  need(at-begin===p.bytes&&same(pin(compressed.subarray(begin,at)),p),"whole original transported part");parts.push({index:i,envelope:{bytes:p.envelope.bytes,sha256:p.envelope.sha256,git_blob_sha:p.envelope.sha},offset:begin,bytes:p.bytes,sha256:p.sha256});
 }
 need(beforeRaw!==null&&beforeRaw===afterRaw,"whole original before and after response bytes equal");const before=JSON.parse(beforeRaw);
 need(before.version===a.expected_version&&before.path===a.artifact.path&&before.size===a.artifact.bytes&&before.sha256===a.artifact.sha256&&at===a.artifact.bytes&&same(pin(compressed),a.artifact),"entire original compressed body and identity");
 const decoded=codec.inflate(compressed,a.declared_decoded.bytes);need(same(pin(decoded),a.declared_decoded),"single original zlib EOF Adler32 exact cap and full decoded hash");
 const decodedRaw=codec.utf8(decoded),j=JSON.parse(decodedRaw);need(codec.bytes(decodedRaw).length===a.declared_decoded.bytes,"whole UTF8 byte inverse");
 for(const[key,bytes,hash]of[["baseline",15614669,"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"],["complete_current_semantic_runtime",15668588,"e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4"]]){const r=j[key];need(typeof r.whole_utf8==="string"&&same(pin(r.whole_utf8),{bytes,sha256:hash})&&same(r,{bytes,sha256:hash}),"entire original source endpoint");}
 return{schema:"heptatorch.source147.complete-prior19-archive-cloud-inverse.v1",status:"PASS_COMPLETE_ORIGINAL_ARCHIVE_BYTES",ledger:{...pin(ledgerRaw),git_blob_sha:"b201f9d7fa47f8bb74dcdf79bed311f05ec0f489"},artifact:a.artifact,decoded:a.declared_decoded,original_version:a.expected_version,original_before_and_after_response:pin(beforeRaw),before_after_complete_response_equal:true,parts,original_calls:records,original_read_call_count:records.length,decoded_raw_utf8:decodedRaw,observed_cloud_elapsed_ms:Date.now()-start,original_integer_lexemes_preserved:true,original_Python_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false};
}
