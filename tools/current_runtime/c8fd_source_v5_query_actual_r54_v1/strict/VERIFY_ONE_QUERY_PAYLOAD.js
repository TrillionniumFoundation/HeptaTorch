function verifyQueryDecodedPayloadOne(ordinal, requestRaw, helpers, blobs) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const B=eval("("+helpers.byteTools.whole_utf8+")")();
 const EXPECTED_HELPERS={"byteTools":{"bytes":2706,"sha256":"d0598c39f0cb9c7b4626213f5f281ebf83a637cad341ab98215f02c5ef9c23ab"},"decodeBase64":{"bytes":634,"sha256":"5d9c9d4dc814634db1acdba459b90f343be4021c5ba01edec1250702ce750038"},"inflateZlibExact":{"bytes":3814,"sha256":"ce7d97af03eafd240712451691ed772624d09f22c95dbfaaa7026b90f35e453e"},"strictUTF8":{"bytes":587,"sha256":"4b17d1842d04b54db0561f75620e1a162005a18812264f9be5825f3ef3eacb45"},"normalizeH":{"bytes":349,"sha256":"1eff057b3992024702edef435b584da420653d4099e30d7fe166376e6625541e"}};
 need(Object.keys(helpers).sort().join("\n")===Object.keys(EXPECTED_HELPERS).sort().join("\n"),"complete frozen helper namespace");
 for(const [name,pin] of Object.entries(EXPECTED_HELPERS))need(same(B.pin(helpers[name].whole_utf8),pin)&&same(helpers[name],pin),"whole frozen helper "+name);
 need(same(B.pin(requestRaw),{"bytes":11774,"sha256":"96604a2ecdb29059c7c36b6cf948df3fc85fd01c9ad4ce7b48d3bb517d8adad5"}),"whole fixed seven-artifact request");
 const q=JSON.parse(requestRaw);need(q.artifacts.length===7&&q.required_compressed_bytes===3001819&&q.required_decoded_bytes===55346629,"fixed complete Query population");
 need(Number.isSafeInteger(ordinal)&&ordinal>=0&&ordinal<7,"one bounded artifact ordinal");
 const db=eval("("+helpers.decodeBase64.whole_utf8+")"),inflate=eval("("+helpers.inflateZlibExact.whole_utf8+")"),normal=eval("("+helpers.normalizeH.whole_utf8+")"),utf8=eval("("+helpers.strictUTF8.whole_utf8+")");
 const valid=[[],[0],[65],[194,128],[223,191],[224,160,128],[237,159,191],[238,128,128],[239,191,191],[240,144,128,128],[244,143,191,191]];
 const invalid=[[128],[191],[192,128],[193,191],[194],[194,65],[224],[224,160],[224,128,128],[237,160,128],[237,191,191],[239,65,128],[240],[240,144,128],[240,128,128,128],[244,144,128,128],[245,128,128,128],[248,128,128,128,128],[255],[65,128],[194,194],[226,130,65]];
 for(const a of valid)utf8(Uint8Array.from(a));
 for(const a of invalid){let rejected=false;try{utf8(Uint8Array.from(a));}catch{rejected=true;}need(rejected,"original strict UTF8 negative control");}
 const item=q.artifacts[ordinal],a=item.artifact;
 need(a.bytes>0&&item.declared_decoded.bytes>0&&item.declared_decoded.bytes<=q.maximum_one_decoded_buffer_bytes,"one exact bounded output allocation");
 need(item.parts.length===Math.ceil(a.bytes/524288),"complete parts for selected artifact");
 let compressed=new Uint8Array(a.bytes),offset=0,chunks=0,eofs=0,version=null;
 const checked=[];
 for(let n=0;n<item.parts.length;n++){
  const ref=item.parts[n],raw=blobs[ref.envelope.sha];need(typeof raw==="string","full supplied Git envelope");
  need(B.gitsha(raw)===ref.envelope.sha&&same(B.pin(raw),ref.envelope),"whole exact envelope Git/SHA identity");
  const p=JSON.parse(raw);
  need(p.schema==="r54.c8fd.source-v5.exact-compressed-payload-readback-part.v1"&&p.artifact.path===a.path&&same(p.artifact,a)&&same(p.declared_decoded,item.declared_decoded),"artifact and decoded identities");
  need(p.part_index===n&&p.part_count===item.parts.length&&p.offset===offset&&p.bytes===Math.min(524288,a.bytes-offset),"ordered complete part extent");
  if(version===null)version=p.expected_version;need(p.expected_version===version,"one file version");
  if(n===0){const info=normal(p.whole_file_info);need(info.size===a.bytes&&info.sha256===a.sha256&&info.version===version,"complete original file info");}else need(p.whole_file_info===null,"no substituted file info");
  if(n===item.parts.length-1){const finalInfo=normal(p.whole_file_info_after);need(finalInfo.path===a.path&&finalInfo.size===a.bytes&&finalInfo.sha256===a.sha256&&finalInfo.version===version,"complete original final file info");}else need(p.whole_file_info_after===null,"final file info only in final part");
  const start=offset;
  for(const c of p.raw_complete_read_calls){
   need(c.request.host==="ai395"&&c.request.path===a.path&&c.request.expected_version===version&&c.request.offset===offset&&c.request.limit===65536,"original version-pinned binary request");
   const x=normal(c.response),b=db(x.data_base64);
   need(c.offset===offset&&x.offset===offset&&x.path===a.path&&x.size===a.bytes&&x.version===version,"exact original binary read location");
   need(b.length===Math.min(65536,a.bytes-offset)&&x.next_offset===offset+b.length&&B.sha256(b)===x.chunk_sha256,"whole original chunk bytes");
   need(x.eof===(x.next_offset===a.bytes),"actual exact EOF");
   compressed.set(b,offset);offset=x.next_offset;chunks++;if(x.eof)eofs++;
  }
  need(offset-start===p.bytes&&ref.offset===start&&ref.bytes===p.bytes&&B.sha256(compressed.subarray(start,offset))===p.sha256&&p.sha256===ref.sha256,"whole complete part bytes");
  checked.push({ordinal:n,offset:start,bytes:p.bytes,envelope:ref.envelope,compressed_part_sha256:p.sha256});
 }
 need(offset===a.bytes&&eofs===1&&B.sha256(compressed)===a.sha256,"complete original compressed pin");
 const compressedPin=B.pin(compressed);
 let decoded=inflate(compressed,item.declared_decoded.bytes);
 compressed=null;
 const decodedPin=B.pin(decoded);need(same(decodedPin,item.declared_decoded),"complete exact decoded length and SHA256");
 const scalarCount=utf8(decoded),decodedLength=decoded.length;
 decoded=null;
 return {schema:"r54.c8fd.source-v5.one-query-payload-strict-decoded-review.v1",status:"PASS_EXACT_ZLIB_ADLER32_SHA256_AND_COMPLETE_UTF8",ordinal,artifact:a,compressed:compressedPin,decoded:decodedPin,version,parts:checked,binary_read_calls:chunks,one_exact_EOF:true,
  zlib_header_exact_extent_and_Adler32_checked:true,complete_UTF8_valid:true,unicode_scalar_count:scalarCount,
  strict_UTF8_controls:{positive:valid.length,negative:invalid.length,all_passed:true},
  maximum_decoded_buffer_this_call:decodedLength,no_decoded_buffer_saved:true,one_artifact_per_invocation:true,
  decoded_JSON_tree_parsed:false,decoded_JSON_syntax_revalidated:false,result_reserialized:false,original_unsigned_integer_lexemes_preserved:true,
  new_H_process_started:false,model_SOURCE_native_compiler_execution:false,full_SOURCE_admission:null};
}