function receiveColdDiagnosticExport41(logRaw,U,T,Git,Z,J,capture){
 "use strict";
 const checks=[],need=(ok,name)=>{checks.push({name,passed:!!ok});if(!ok)throw Error("cold diagnostic export41: "+name);};
 const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const wanted={bytes:1806343,sha256:"7f2df9941e4d651b15e75c7427bac3aafa67a472de5cc8c858e43d81bb211f99"};
 need(same(U.identity(logRaw),wanted)&&Git.gitBlob(T.encode(logRaw))==="6f6dff4ec82bd689324d0dc9f3b440533f881d78","exact previously observed complete job body");
 need(typeof Z.decodeBase64==="function"&&typeof Z.inflateZlib==="function","instantiated unchanged complete codec");
 const groups=new Map(),terminals=[],lines=logRaw.split("\n");let chunkCount=0;
 for(let line=0;line<lines.length;line++){
  const m=lines[line].match(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[^ ]+ (\{.*\})$/);if(!m)continue;
  let p;try{p=J(m[1]);}catch{continue;}const d=p.value;
  if(d.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"){
   need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&d.encoding==="base64-zlib"&&d.complete_zlib_EOF_and_byte_roundtrip===true&&typeof d.original_member==="string","complete strict chunk metadata");
   if(!groups.has(d.original_member))groups.set(d.original_member,[]);groups.get(d.original_member).push({line,data:d});chunkCount++;
  }
  if(d.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1")terminals.push({line,data:d});
 }
 need(terminals.length===1,"one original terminal");const terminal=terminals[0].data;
 need(terminal.status==="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED"&&terminal.complete_chunk_count===149&&terminal.complete_file_count===48&&terminal.complete_part_count===59&&terminal.complete_raw_bytes_including_inventory===10510943&&terminal.complete_encoded_characters_including_inventory===1676564,"fixed complete terminal census");
 need(chunkCount===149&&groups.size===60,"all149 chunks and60 streams including inventory");
 const used=new Set(),streamRows=[];let encodedTotal=0;
 function base64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];for(let i=0;i<bytes.length;i+=3){const x=bytes[i],hb=i+1<bytes.length,hc=i+2<bytes.length,y=hb?bytes[i+1]:0,z=hc?bytes[i+2]:0;out.push(a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(hb?a[((y&15)<<2)|(z>>>6)]:"=")+(hc?a[z&63]:"="));}return out.join("");}
 function stream(name,expected,declared){
  need(!used.has(name)&&groups.has(name),"unique complete declared stream "+name);used.add(name);
  const rows=groups.get(name),first=rows[0].data;let text="",offset=0;
  need(Number.isSafeInteger(expected.bytes)&&expected.bytes>=0&&expected.bytes<=675000&&rows.length===first.chunk_count,"bounded complete stream "+name);
  for(const [index,{line,data:d}]of rows.entries()){
   need(line<terminals[0].line&&d.chunk_index===index&&d.chunk_count===rows.length&&d.text_offset===offset&&d.original_member===name&&d.role===first.role&&same(d.complete_identity,expected)&&same(d.compressed_identity,first.compressed_identity),"entire ordered chunk metadata "+name+"/"+index);
   need(typeof d.encoded==="string"&&d.encoded.length<=16384&&U.identity(d.encoded).sha256===d.chunk_text_sha256,"entire original encoded chunk "+name+"/"+index);text+=d.encoded;offset+=d.encoded.length;
  }
  if(declared)need(declared.chunk_count===rows.length&&declared.encoded_characters===offset&&declared.role===first.role,"complete inventory stream binding "+name);
  const compressed=Z.decodeBase64(text);need(base64(compressed)===text&&same(U.identity(compressed),first.compressed_identity),"canonical full Base64 and compressed identity "+name);
  const bytes=Z.inflateZlib(compressed,expected.bytes);need(same(U.identity(bytes),expected),"whole zlib EOF Adler32 and raw identity "+name);
  streamRows.push({original_member:name,complete_raw_identity:expected,compressed_identity:first.compressed_identity,encoded_characters:offset,chunk_count:rows.length,all_chunks_verified:true,complete_zlib_EOF_verified:true,canonical_Base64_verified:true});encodedTotal+=offset;return bytes;
 }
 const inventoryBytes=stream("tensor-baseline/complete-inventory.json",terminal.inventory,null),inventoryRaw=T.decode(inventoryBytes),ip=J(inventoryRaw),inventory=ip.value;
 need(ip.stats.complete_parse&&ip.stats.duplicate_keys_rejected&&ip.stats.all_unsafe_numeric_lexemes_preserved,"whole lossless original inventory, including physical nanoseconds");
 need(inventory.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&inventory.file_count===48&&inventory.files.length===48&&inventory.complete_raw_file_bytes===10473588&&inventory.raw_part_bytes===675000,"fixed complete inventory population");
 capture({path:"complete-inventory.json",raw:inventoryRaw,encoding:"utf8",pin:{blob_sha:Git.gitBlob(inventoryBytes),...terminal.inventory},kind:"inventory"});
 const files=[],paths=new Set();let wholeBytes=0,partCount=0;
 for(const [ordinal,f]of inventory.files.entries()){
  need(f.ordinal===ordinal&&typeof f.path==="string"&&!paths.has(f.path)&&!f.path.startsWith("/")&&!f.path.split("/").some(x=>x===".."||x==="."||x===""),"unique complete ordered file path");paths.add(f.path);
  need(Number.isSafeInteger(f.complete_identity.bytes)&&f.complete_identity.bytes>=0&&f.complete_identity.bytes<=16777216&&f.current_physical.st_size===f.complete_identity.bytes&&Array.isArray(f.complete_parts)&&f.complete_parts.length>=1,"whole bounded original file extent "+f.path);
  const bytes=new Uint8Array(f.complete_identity.bytes);let at=0;
  for(const [index,p]of f.complete_parts.entries()){
   need(p.index===index&&p.start===at&&Number.isSafeInteger(p.end)&&p.end>=at&&p.end-at===p.raw_identity.bytes&&p.end<=bytes.length,"all contiguous original raw-part extents "+f.path+"/"+index);
   const restored=stream(p.member,p.raw_identity,p);bytes.set(restored,at);at=p.end;partCount++;
  }
  need(at===bytes.length&&same(U.identity(bytes),f.complete_identity),"entire original file through EOF "+f.path);
  let raw,encoding;try{raw=T.decode(bytes);encoding="utf8";}catch{raw=base64(bytes);encoding="canonical-base64";}
  if(encoding==="utf8")need(same(U.identity(raw),f.complete_identity),"whole strict UTF8 original "+f.path);
  const pin={blob_sha:Git.gitBlob(bytes),...f.complete_identity};
  capture({path:f.path,raw,encoding,pin,kind:"original-or-receiver",original_ordinal:ordinal});
  files.push({ordinal,path:f.path,complete_original_identity:pin,storage_encoding:encoding,original_part_count:f.complete_parts.length});wholeBytes+=bytes.length;
 }
 need(used.size===groups.size&&[...groups.keys()].every(k=>used.has(k)),"every complete exported stream consumed exactly once in this new reader");
 need(files.length===48&&partCount===59&&wholeBytes===10473588&&wholeBytes+terminal.inventory.bytes===10510943&&encodedTotal===1676564,"all original EOF file part and encoded/raw byte totals");
 return{schema:"heptatorch.original35.cold50648097523.complete-reception-after-g28.v1",status:"PASS_COMPLETE_ORIGINAL_AND_RECEIVER_BYTES_ONLY",receiver_run:50661558730,receiver_job:156325293918,receiver_source:"f81029b35c6e494aa3cb6ceafaffb2ea66432542",complete_log_identity:wanted,complete_inventory_identity:terminal.inventory,complete_inventory_lossless_parse:ip.stats,complete_original_run:inventory.original_run,complete_original_artifact:inventory.original_artifact,complete_terminal:terminal,complete_files:files,complete_streams:streamRows,checks,check_count:checks.length,original_g28_decoder_completion:"UNKNOWN_AFTER_RUNTIME_REPLACEMENT",original_log_body_recovered_by_exact_identity:true,original_SDK_event_reconstructed:false,actual_original_archive_or_job_reexecuted:false,actual_archived_code_executed:false,actual_native_or_Torch_executed:false,original_cold_failure_reclassified:false,full_runtime_or_rewrite_qualified:false};
}