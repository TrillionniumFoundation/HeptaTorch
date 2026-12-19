async function replaySaved6ManifestActual(input,U){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("Saved6 whole actual replay: "+m);};
 const identity=x=>typeof x==="string"?U.identity(x):{bytes:x.length,sha256:U.digest(x)};
 const packet=input.host_packet,sources=input.complete_sources,official=input.complete_official_inputs,custody=input.complete_custody;
 const parse=new Function(sources["primitives/strict-json.js"])(),codec=new Function(sources["primitives/codec.js"])();
 const utf8=new Function(sources["primitives/strict-utf8.js"]+"\nreturn createStrictUtf8;")()();
 const chunks=new Function(sources["primitives/original-chunk-receiver.js"]+"\nreturn createShort32FailureReceiver;")()(identity,codec,parse,null);
 const host=new Function(packet.complete_transport_source+"\nreturn createSaved6ManifestTransport;")()(identity,chunks,parse,utf8,packet.complete_profile);
 const audit=new Function(packet.complete_metadata_audit_source+"\nreturn auditSaved6ManifestMetadata;")();
 const files={...sources};delete files["primitives/identity.js"];
 const source=host.admitSources(files);
 function b64(bytes){
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];let text="";
  for(let n=0;n<bytes.length;n+=3){const left=bytes.length-n,a=bytes[n],b=left>1?bytes[n+1]:0,c=left>2?bytes[n+2]:0;
   text+=alphabet[a>>>2]+alphabet[((a&3)<<4)|(b>>>4)]+(left>1?alphabet[((b&15)<<2)|(c>>>6)]:"=")+(left>2?alphabet[c&63]:"=");
   if(text.length>=16384){out.push(text);text="";}
  }if(text)out.push(text);return out.join("");
 }
 need(custody.status==="PASS_COMPLETE_ORIGINAL_MANIFEST_METADATA_ONLY"&&custody.complete_original_file_count===17,"actual complete metadata custody only");
 need(custody.complete_original_part_count===54&&custody.reused_original_parts_with_prior_complete_remote_readback===37,"complete saved part and storage-resumption census");
 const prior=new Map(),seen=new Set();
 for(const row of custody.complete_raw_parts)if(row.ordinal<17){
  const key=row.ordinal+":"+row.index;need(!prior.has(key)&&row.whole_remote_readback_equal===true&&row.envelope.whole_remote_readback_equal===true,"unique earlier complete whole-readback envelope");prior.set(key,row);
 }
 need(prior.size===55,"54 original file parts plus complete original inventory");
 const result=await host.receive(official,async(meta,bytes)=>{
  const key=meta.ordinal+":"+meta.index,row=prior.get(key);
  need(row&&!seen.has(key)&&row.file===meta.file&&row.start===meta.start&&row.end===meta.end,"same complete immutable original part interval");
  const actual=identity(bytes);
  need(actual.bytes===row.identity.bytes&&actual.sha256===row.identity.sha256&&actual.bytes===meta.identity.bytes&&actual.sha256===meta.identity.sha256,"reconstructed original whole raw bytes identity");
  const encoded=b64(bytes),back=codec.decodeBase64(encoded);need(back.length===bytes.length&&U.digest(back)===actual.sha256,"complete base64 custody rederivation");
  const envelope={schema:"heptatorch.saved6.complete-original-metadata-byte-envelope.v1",original_file:meta.file,original_file_ordinal:meta.ordinal,original_part_index:meta.index,original_start:meta.start,original_end:meta.end,complete_identity:meta.identity,encoding:"base64",base64:encoded};
  const pin=identity(JSON.stringify(envelope,null,2)+"\n");
  need(pin.bytes===row.envelope.bytes&&pin.sha256===row.envelope.sha256,"entire original envelope equals already-readback Git blob");
  seen.add(key);return row;
 },audit);
 need(seen.size===prior.size,"all prior original byte receipts consumed exactly once");
 const raw=JSON.stringify(result,null,2)+"\n",got=identity(raw),expected=custody.complete_host_receipt.identity;
 need(got.bytes===expected.bytes&&got.sha256===expected.sha256,"entire strict host receipt byte-for-byte identical");
 return {schema:"heptatorch.saved6.manifest-actual-root-replay.v1",status:"PASS_COMPLETE_ORIGINAL_METADATA_REPLAY_ONLY",complete_host_receipt_identity:got,complete_original_files:result.file_count,complete_original_bytes:result.complete_original_bytes,complete_original_parts:result.complete_part_count,complete_original_chunks:result.original_chunk_count,complete_original_encoded_characters:result.original_encoded_characters,complete_actual_audit:result.complete_metadata_audit,reconstructed_custody_envelopes:seen.size,whole_remote_blobs_read_here:false,immutable_remote_readback_receipts_verified:true,original_XZ_decoded:false,original_application_report_bodies_received:false,archived_code_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
