function recoverOriginal597ProducerSources(input, source, U, G, Codec, Utf8, parseLossless){
 "use strict";
 const checks=[];
 function need(ok,label,detail){checks.push({ordinal:checks.length,label,pass:!!ok,...detail===undefined?{}:{detail}});if(!ok)throw Error(label);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function ident(bytes,p){const q=U.identity(bytes);need(q.bytes===p.bytes&&q.sha256===p.sha256,"complete immutable bytes",{expected:p,actual:q});return q;}
 function read(role,pin){const raw=source[role];need(typeof raw==="string","complete SOURCE input "+role);ident(raw,pin);need(G(raw,U)===pin.blob_sha,"complete Git object "+role);return raw;}
 const leadRaw=read("lead",input.lead),lead=parseLossless(leadRaw).value;
 const indexRaw=read("index",input.index),index=parseLossless(indexRaw).value;
 const originalRestore=read("original_restore",input.original_restore);
 need(index.schema==="heptatorch.f64-shared-vml2475.complete-report-transfer.v1","fixed original complete source transfer schema");
 need(same(index.source_payload,lead.frozen_source_bundle),"whole index/lead SOURCE payload join");
 need(index.source_payload.files===47&&index.source_payload.parts.length===4,"exact original47/four SOURCE parts");
 need(originalRestore.includes('bundle=json.loads(gzip.decompress(source))')&&originalRestore.includes('len(bundle["files"])==index["source_payload"]["files"]==47')&&originalRestore.includes('raw=base64.b64decode(row["base64"],validate=True)')&&originalRestore.includes('identity(raw)=={k:row[k] for k in ("bytes","sha256")}'),"unaltered original SOURCE restoration predicates");
 const gzip=new Uint8Array(index.source_payload.decoded.bytes),parts=[];let offset=0;
 need(gzip.length===646687&&index.source_payload.decoded.sha256==="eadeee132625fcce028e4f1ff1b395038b41045fb25115020afae81261548e9c","fixed original SOURCE gzip identity");
 for(let i=0;i<4;i++){
  const expected=index.source_payload.parts[i],pin=input.parts[i],text=read("part"+i,pin);
  need(pin.path===expected.name&&lead.source_bundle_git_parts[i].blob_sha===pin.blob_sha,"exact original SOURCE part path "+i);
  ident(text,expected.text);
  need(text.endsWith("\n")&&!text.endsWith("\n\n"),"single original Base64 trailing LF "+i);
  const decoded=Codec.decodeBase64(text.slice(0,-1));
  ident(decoded,expected.decoded);
  need(expected.offset===offset&&offset+decoded.length<=gzip.length,"contiguous bounded source gzip part "+i);
  gzip.set(decoded,offset);
  parts.push({ordinal:i,path:pin.path,complete_original_text:pin,decoded:U.identity(decoded),byte_offset:offset});
  offset+=decoded.length;
 }
 need(offset===gzip.length,"complete source gzip parts EOF");ident(gzip,index.source_payload.decoded);
 need(same(Array.from(gzip.subarray(0,10)),[31,139,8,0,0,0,0,0,2,3]),"exact fixed gzip header no variable fields");
 const view=new DataView(gzip.buffer,gzip.byteOffset,gzip.byteLength),crc=view.getUint32(gzip.length-8,true),size=view.getUint32(gzip.length-4,true);
 need(size===1188979,"exact original SOURCE gzip ISIZE bounded before inflate");
 const compressed=gzip.subarray(10,gzip.length-8),inflated=Codec.inflateRawDeflate(compressed,size);
 need(inflated.bytes.length===size&&inflated.consumed_bytes===compressed.length&&Math.ceil(inflated.consumed_bits/8)===compressed.length,"single raw DEFLATE BFINAL complete compressed EOF");
 need(Codec.crc32(inflated.bytes)===crc,"complete original gzip CRC32");
 const json=Utf8.decode(inflated.bytes);
 need(U.digest(Utf8.encode(json))===U.digest(inflated.bytes)&&Utf8.encode(json).length===size,"whole SOURCE JSON UTF8 round trip");
 const parsed=parseLossless(json),bundle=parsed.value;
 need(bundle.schema==="heptatorch.complete-frozen-producer-bundle.v1"&&Array.isArray(bundle.files)&&bundle.files.length===47,"exact complete original47 producer bundle");
 need(same(bundle.files.map(r=>({path:r.path,bytes:r.bytes,sha256:r.sha256})),input.complete_original_member_inventory),"complete fixed original47 metadata in original order");
 const binaryPaths=new Set(input.binary_source_members_exact);
 need(binaryPaths.size===5&&input.binary_source_members_exact.every(p=>p.endsWith(".json.gz")),"five exact original binary SOURCE archives");
 const seen=new Set(),members=[];
 for(let i=0;i<bundle.files.length;i++){
  const row=bundle.files[i],path=row.path;
  need(typeof path==="string"&&path.length>0&&!path.startsWith("/")&&!path.includes("\\")&&!path.split("/").some(x=>x===""||x==="."||x==="..")&&!seen.has(path),"unique bounded original SOURCE path "+i);
  seen.add(path);
  need(typeof row.base64==="string"&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&row.bytes<=size&&/^[a-f0-9]{64}$/.test(row.sha256),"complete member identity "+i);
  const rawBytes=Codec.decodeBase64(row.base64);ident(rawBytes,{bytes:row.bytes,sha256:row.sha256});
  const binary=binaryPaths.has(path);
  const raw=binary?null:Utf8.decode(rawBytes);
  if(!binary)need(same(U.identity(Utf8.encode(raw)),U.identity(rawBytes)),"complete original SOURCE member UTF8 "+i);
  members.push({ordinal:i,path,kind:binary?"BINARY_SOURCE_GZIP":"UTF8_SOURCE",pin:{blob_sha:G(rawBytes,U),bytes:row.bytes,sha256:row.sha256},raw,canonical_base64:binary?row.base64:null});
 }
 return {schema:"heptatorch.original597.source47.complete-recovery.v1",status:"PASS_COMPLETE_FROZEN_SOURCE47_RECOVERY_ONLY",complete_inputs:input,parts,source_gzip:U.identity(gzip),source_json:U.identity(json),gzip_header:Array.from(gzip.subarray(0,10)),gzip_crc32:crc,gzip_isize:size,raw_deflate:{bytes:compressed.length,consumed_bits:inflated.consumed_bits,consumed_bytes:inflated.consumed_bytes},complete_JSON_parse:parsed.stats,complete_source_checks:checks,members,numeric_reports_received:false,original597_numerical_qualified:false,Python_executed:false,Torch_executed:false,native_executed:false,report_archives_read:false,original_logs_read:false,refs_written:false};
}
