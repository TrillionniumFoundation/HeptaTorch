function verifyAdjointDecodedSourceRelation(requestRaw, helpers, blobs) {
 "use strict";
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const B=eval("("+helpers.byteTools.whole_utf8+")")();
 const EXPECTED_HELPERS={"byteTools":{"bytes":2706,"sha256":"d0598c39f0cb9c7b4626213f5f281ebf83a637cad341ab98215f02c5ef9c23ab"},"decodeBase64":{"bytes":634,"sha256":"5d9c9d4dc814634db1acdba459b90f343be4021c5ba01edec1250702ce750038"},"inflateZlibExact":{"bytes":3814,"sha256":"ce7d97af03eafd240712451691ed772624d09f22c95dbfaaa7026b90f35e453e"},"strictUTF8":{"bytes":587,"sha256":"4b17d1842d04b54db0561f75620e1a162005a18812264f9be5825f3ef3eacb45"},"normalizeH":{"bytes":349,"sha256":"1eff057b3992024702edef435b584da420653d4099e30d7fe166376e6625541e"}};
 need(Object.keys(helpers).sort().join("\n")===Object.keys(EXPECTED_HELPERS).sort().join("\n"),"complete frozen helper namespace");
 for(const [name,pin] of Object.entries(EXPECTED_HELPERS))need(same(B.pin(helpers[name].whole_utf8),pin)&&same(helpers[name],pin),"whole frozen helper "+name);
 need(same(B.pin(requestRaw),{"bytes":9061,"sha256":"fb4d33e0983f42c48dfeee552b27762c960c87c64ef36e1c19f8ca83f1ba21bd"}),"complete fixed Adjoint request");
 const q=JSON.parse(requestRaw);
 need(q.schema==="r54.c8fd.adjoint-source-relation-strict-readback-inputs.v1"&&q.part_count===15&&q.parts.length===15&&q.original_binary_read_calls===114&&q.original_file_info_calls===1&&q.exact_EOF_count===1&&q.chunk_limit===65536&&q.part_limit===524288,"fixed original population");
 need(q.compressed.bytes===7447116&&q.decoded.bytes===32857353&&q.maximum_decoded_buffer_bytes===32857353,"exact original compressed and decoded extents");
 const db=eval("("+helpers.decodeBase64.whole_utf8+")"),inflate=eval("("+helpers.inflateZlibExact.whole_utf8+")"),normal=eval("("+helpers.normalizeH.whole_utf8+")"),utf8=eval("("+helpers.strictUTF8.whole_utf8+")");
 function whole(ref) {
  const raw=blobs[ref.sha];need(typeof raw==="string"&&B.gitsha(raw)===ref.sha&&same(B.pin(raw),ref),"whole exact Git input "+ref.sha);
  return raw;
 }
 const originalReport=JSON.parse(whole(q.original_model_report)),meta=JSON.parse(whole(q.original_transport_metadata)),oldLedger=JSON.parse(whole(q.original_transport_ledger)),manifest=JSON.parse(whole(q.original_transport_manifest));
 need(originalReport.schema==="r47.current-adjoint-complete-diagnostic-report.v1"&&originalReport.status==="PASS_CURRENT_ADJOINT_ORIGINAL1115_LEGACY745_DIAGNOSTIC_ONLY","original diagnostic report");
 need(originalReport.actual_adjoint_model_reexecuted===true&&originalReport.original_population_retained===true&&originalReport.original_controls===1115&&originalReport.original_legacy_complete_trace_matches===745&&originalReport.original_mutants===5&&originalReport.independent_relation_negatives===17,"original actual population provenance");
 const expected=originalReport.complete_outputs["COMPLETE_CURRENT_SOURCE_RELATION.json.zlib"];
 need(expected.compressed.path===q.source.path&&same(expected.compressed,q.compressed)&&same(expected.decoded,q.decoded),"actual report complete payload identity");
 need(meta.schema==="r47.adjoint.compressed-transport.metadata.v1"&&meta.source.host===q.source.host&&meta.source.path===q.source.path&&meta.source.version===q.source.version&&meta.source.size===q.compressed.bytes&&meta.source.sha256===q.compressed.sha256&&same(meta.expected_compressed,q.compressed)&&same(meta.report_declared_decoded,q.decoded),"original metadata provenance");
 const fi=meta.original_file_info_call;
 need(fi.tool==="mcp__codex_apps__h_file_info"&&fi.request.host===q.source.host&&fi.request.path===q.source.path&&same(B.pin(JSON.stringify(fi.result)),fi.result_pin),"whole original file-info MCP receipt");
 const info=normal(fi.result);
 need(info.path===q.source.path&&info.size===q.compressed.bytes&&info.sha256===q.compressed.sha256&&info.version===q.source.version,"whole original file-info identity");
 need(oldLedger.parts.length===15&&same(oldLedger.compressed,q.compressed)&&same(oldLedger.report_declared_decoded,q.decoded)&&oldLedger.source.path===q.source.path&&oldLedger.source.version===q.source.version,"whole original ledger population");
 const published=manifest.files;
 need(Array.isArray(published),"original manifest files");
 for(const ref of [q.original_transport_metadata,...q.parts.map(p=>p.envelope)])need(published.some(f=>f.git_blob===ref.sha&&same(f,ref)),"original published envelope identity");
 const valid=[[],[0],[65],[194,128],[223,191],[224,160,128],[237,159,191],[238,128,128],[239,191,191],[240,144,128,128],[244,143,191,191]];
 const invalid=[[128],[191],[192,128],[193,191],[194],[194,65],[224],[224,160],[224,128,128],[237,160,128],[237,191,191],[239,65,128],[240],[240,144,128],[240,128,128,128],[244,144,128,128],[245,128,128,128],[248,128,128,128,128],[255],[65,128],[194,194],[226,130,65]];
 for(const a of valid)utf8(Uint8Array.from(a));
 for(const a of invalid){let rejected=false;try{utf8(Uint8Array.from(a));}catch{rejected=true;}need(rejected,"original strict UTF8 negative control");}
 let compressed=new Uint8Array(q.compressed.bytes),offset=0,chunks=0,eofs=0;
 const checked=[];
 for(let n=0;n<q.parts.length;n++){
  const ref=q.parts[n],p=JSON.parse(whole(ref.envelope)),old=oldLedger.parts[n];
  need(p.schema==="r47.adjoint.compressed-transport.exact-part.v1"&&p.part_index===n+1&&ref.part_index===n+1&&old.part_index===n+1,"complete ordered exact part");
  need(p.source.host===q.source.host&&p.source.path===q.source.path&&p.source.version===q.source.version&&p.source.total_bytes===q.compressed.bytes&&p.source.full_compressed_sha256===q.compressed.sha256&&p.metadata_blob===q.original_transport_metadata.sha,"fixed one-version part source");
  need(old.git_blob===ref.envelope.sha&&same(old,ref.envelope)&&p.range.start_offset===offset&&p.range.end_offset_exclusive===offset+Math.min(524288,q.compressed.bytes-offset)&&same(p.range,ref.range)&&same(p.range,old.range),"original complete part reference");
  need(p.h_calls.length===ref.chunk_count&&p.h_calls.length===old.chunks.length,"original complete part call population");
  const start=offset;
  for(let i=0;i<p.h_calls.length;i++){
   const c=p.h_calls[i],prior=old.chunks[i];
   need(c.tool==="mcp__codex_apps__h_binary_read"&&c.request.host===q.source.host&&c.request.path===q.source.path&&c.request.expected_version===q.source.version&&c.request.offset===offset&&c.request.limit===65536,"fixed original binary-read request");
   need(same(B.pin(JSON.stringify(c.result)),c.result_pin)&&same(c.result_pin,prior.receipt_pin),"whole original MCP result pin");
   const content=c.result.content,ts=[];
   need(Array.isArray(content)&&c.result.isError===false,"successful original MCP content");
   for(let j=0;j<content.length;j++)if(content[j].type==="text")ts.push({index:j,...B.pin(content[j].text)});
   need(ts.length===c.text_content_pins.length&&ts.length===prior.text_content_pins.length,"whole original MCP text population");
   for(let j=0;j<ts.length;j++)need(ts[j].index===c.text_content_pins[j].index&&same(ts[j],c.text_content_pins[j])&&ts[j].index===prior.text_content_pins[j].index&&same(ts[j],prior.text_content_pins[j]),"whole original MCP text pin");
   const x=normal(c.result),b=db(x.data_base64);
   need(x.path===q.source.path&&x.size===q.compressed.bytes&&x.version===q.source.version&&x.offset===offset&&x.next_offset===offset+b.length,"exact original binary-read location");
   need(b.length===Math.min(65536,q.compressed.bytes-offset)&&B.sha256(b)===x.chunk_sha256,"complete original chunk bytes");
   need(c.verified.offset===offset&&c.verified.next_offset===x.next_offset&&c.verified.bytes===b.length&&c.verified.sha256===x.chunk_sha256&&c.verified.eof===x.eof,"full original envelope chunk assertion");
   need(prior.offset===offset&&prior.next_offset===x.next_offset&&prior.bytes===b.length&&prior.sha256===x.chunk_sha256&&prior.eof===x.eof,"full original ledger chunk assertion");
   need(x.eof===(x.next_offset===q.compressed.bytes),"exact original final EOF");
   compressed.set(b,offset);offset=x.next_offset;chunks++;if(x.eof)eofs++;
  }
  const partPin=B.pin(compressed.subarray(start,offset));
  need(offset===p.range.end_offset_exclusive&&same(partPin,p.range)&&ref.range.start_offset===start&&ref.range.end_offset_exclusive===offset&&old.range.start_offset===start&&old.range.end_offset_exclusive===offset,"complete original part byte hash");
  need(p.eof_observed===(offset===q.compressed.bytes)&&old.eof_observed===p.eof_observed,"complete part EOF binding");
  checked.push({part_index:n+1,envelope:ref.envelope,range:{start_offset:start,end_offset_exclusive:offset,...partPin},binary_read_calls:p.h_calls.length,eof_observed:p.eof_observed});
 }
 need(offset===q.compressed.bytes&&chunks===114&&eofs===1&&same(B.pin(compressed),q.compressed),"entire original compressed payload");
 const compressedPin=B.pin(compressed);
 let decoded=inflate(compressed,q.decoded.bytes);compressed=null;
 const decodedPin=B.pin(decoded);need(same(decodedPin,q.decoded),"entire original decoded length and SHA256");
 const scalarCount=utf8(decoded),decodedLength=decoded.length;decoded=null;
 return {schema:"r54.c8fd.adjoint-source-relation-strict-decoded-review.v1",status:"PASS_EXACT_ZLIB_ADLER32_SHA256_AND_COMPLETE_UTF8",original_model_report:q.original_model_report,original_transport_metadata:q.original_transport_metadata,original_transport_ledger:q.original_transport_ledger,original_transport_manifest:q.original_transport_manifest,source:q.source,compressed:compressedPin,decoded:decodedPin,parts:checked,binary_read_calls:chunks,original_file_info_calls:1,one_exact_EOF:true,
  zlib_header_exact_extent_and_Adler32_checked:true,complete_UTF8_valid:true,unicode_scalar_count:scalarCount,strict_UTF8_controls:{positive:valid.length,negative:invalid.length,all_passed:true},maximum_decoded_buffer_this_call:decodedLength,no_decoded_buffer_saved:true,
  decoded_JSON_tree_parsed:false,decoded_JSON_syntax_revalidated:false,result_reserialized:false,original_unsigned_integer_lexemes_preserved:true,new_H_process_started:false,model_SOURCE_native_compiler_execution:false,full_SOURCE_admission:null};
}