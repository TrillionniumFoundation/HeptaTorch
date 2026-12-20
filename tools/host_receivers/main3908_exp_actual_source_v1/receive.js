function createExp3908SourcePreflightLogReceiverV3(U,T,Codec,J,G,profile){
"use strict";
const limits={chunk_characters:16384,part_bytes:900000,single_report_bytes:8388608,total_encoded_characters:16777216,total_report_bytes:33554432};
const expectedNames=["input-custody-before.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json","prepared/partition/manifest.json","prepared/partition/partition.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/report.json","prepared/report.json.parts/index.json","input-custody-after.json","result.json","workflow-context.json","prepared/parent-preparation/report.json","prepared/parent-preparation/source/composition.json","prepared/parent-preparation/source/source-admission.json","prepared/parent-preparation/source/source-admission.json.parts/index.json"];
const events=[],parts=[],files=new Map(),checks=[],transportMarkers=[];let used=false,terminal=null,manifestOriginal=null,manifestCompleteRaw=null,originalThrowPresent=false,originalThrow;
function need(value,label){if(!value)throw Error("Exp3908 complete original SOURCE receipt: "+label);checks.push(label);}
function id(raw){return {blob_sha:G(raw),...U.identity(raw)};}
function equal(a,b){return a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);}
function whole(raw,pin,label){need(typeof raw==="string"&&equal(id(raw),pin),"whole "+label);}
function plain(value){return value&&typeof value==="object"&&!Array.isArray(value);}
function int(value,min,max){return Number.isSafeInteger(value)&&value>=min&&value<=max;}
need(profile&&profile.schema==="heptatorch.main3908.exp.original-source-log-receiver-profile.v1","exact profile");
need(profile.mode==="ACTUAL_ORIGINAL_SOURCE_BYTES"||profile.mode==="EXPLICIT_NON_NATIVE_CONTROL","declared scope mode");
need(typeof profile.execution_id==="string"&&profile.execution_id.length>0&&profile.execution_id.length<=160,"bounded independent scope");
need(profile.expected_files.length===17&&profile.expected_files.every((r,i)=>r.path===expectedNames[i]),"all17 fixed report paths");
need(JSON.stringify(profile.limits)===JSON.stringify(limits),"unchanged exporter hard bounds");
need(profile.expected_missing.length===1&&profile.expected_missing[0]==="prepared/failure.json","original optional failure absence declared");
const wantedPreserved=profile.preserved_parts??[],wantedMarkers=profile.original_transport_prefix_markers??[];
need(Array.isArray(wantedPreserved)&&wantedPreserved.length<=26&&wantedPreserved.every((r,i)=>r.ordinal===i),"bounded exact preserved original prefix");
need(Array.isArray(wantedMarkers)&&wantedMarkers.length<=16,"bounded declared original transport markers");
function receive(raw,authorization,onPart,preservedParts=[]){
 need(!used,"one receive from retained instance");used=true;
 try{
  need(authorization==="ROOT_RECEIVE_COMPLETE_EXP_SOURCE_REPORTS_ONCE_V1","explicit Root original-byte receipt authorization");
  whole(raw,profile.original_log,"complete original job log");
  need(Array.isArray(preservedParts)&&preservedParts.length===wantedPreserved.length&&preservedParts.every((r,i)=>r.ordinal===i&&typeof r.complete_raw==="string"),"all declared original preserved parts supplied");
  let manifest=null,eof=null,manifestLine=null,eofLine=null;const chunks=[];
  const lines=raw.split("\n");
  for(let ordinal=0;ordinal<lines.length;ordinal++){
   const hasBOM=lines[ordinal].charCodeAt(0)===0xfeff;
   const transportLine=hasBOM?lines[ordinal].slice(1):lines[ordinal];
   const match=/^\d{4}-\d{2}-\d{2}T[\d:.]+Z (\{.*\})$/.exec(transportLine);
   if(hasBOM){const expected=wantedMarkers[transportMarkers.length];need(/^\d{4}-\d{2}-\d{2}T[\d:.]+Z /.test(transportLine)&&expected&&expected.line===ordinal&&equal(id(lines[ordinal]),expected.complete_original_line),"exact declared BOM before original timestamp");transportMarkers.push({line:ordinal,JSON_record:!!match,prefix_codepoint:"U+FEFF",prefix_UTF8_hex:"efbbbf",complete_original_line:id(lines[ordinal]),removed_only_for_timestamp_framing:true,JSON_payload_changed:false});}
   if(!match)continue;
   const parsed=J(match[1]),row=parsed.value;
   need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"complete original JSON line "+ordinal);
   if(row.schema==="heptatorch.main3908.exp.source-preflight.complete-export.v1"){
    need(manifest===null,"single complete export manifest");manifest=row;manifestOriginal=match[1];manifestLine=ordinal;
    need(parsed.stats.exact_unsafe_integer_tokens===0&&parsed.stats.exact_nonfinite_number_tokens===0,"manifest structural integers exactly represented");
    manifestCompleteRaw=JSON.stringify(row,null,2)+"\n";
   }else if(row.schema==="heptatorch.main3908.exp.source-preflight.complete-chunk.v1"){
    need(chunks.length<16384,"bounded complete original chunks");chunks.push({line:ordinal,row});
   }else if(row.status==="COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_EXPORT_EOF"){
    need(eof===null,"single original EOF");eof=row;eofLine=ordinal;
   }
  }
  need(manifest&&eof&&manifestLine<eofLine,"complete original manifest and EOF order");
  need(transportMarkers.length===wantedMarkers.length,"all and only declared original transport markers");
  whole(manifestCompleteRaw,profile.complete_manifest,"complete exact original exporter manifest bytes");
  need(equal(U.identity(manifestCompleteRaw),eof.manifest)&&eof.files===17&&eof.all_exported_bytes_unchanged===true,"original EOF binds complete unchanged manifest");
  need(manifest.status==="COMPLETE_MAIN3908_EXP_SOURCE_PREFLIGHT_REPORT_EXPORT"&&manifest.native_executed===false&&manifest.result_exists===true,"actual source export terminal fields");
  need(manifest.files.length===17&&JSON.stringify(manifest.missing)===JSON.stringify(profile.expected_missing),"all expected originals and exact missing list");
  need(Object.keys(manifest.limits).length===5&&Object.entries(limits).every(([k,v])=>manifest.limits[k]===v),"all original exporter bounds unchanged");
  need(int(manifest.total_report_bytes,1,limits.total_report_bytes)&&int(manifest.total_encoded_characters,1,limits.total_encoded_characters),"declared complete totals bounded");
  let chunkAt=0,totalBytes=0,totalEncoded=0;
  for(let fileOrdinal=0;fileOrdinal<17;fileOrdinal++){
   const row=manifest.files[fileOrdinal],wanted=profile.expected_files[fileOrdinal];
   need(row.path===wanted.path&&equal(row.identity,wanted.identity),"exact whole original file roster "+fileOrdinal);
   need(plain(row.physical)&&Object.values(row.physical).every(x=>typeof x==="string"),"complete original physical metadata remains exact strings");
   need(int(row.identity.bytes,1,limits.single_report_bytes)&&Array.isArray(row.parts)&&row.parts.length>0&&row.parts.length<=10,"bounded original report parts");
   const textParts=[];let offset=0;
   for(let partOrdinal=0;partOrdinal<row.parts.length;partOrdinal++){
    const meta=row.parts[partOrdinal];
    need(meta.index===partOrdinal&&meta.start===offset&&int(meta.end,offset+1,Math.min(offset+limits.part_bytes,row.identity.bytes))&&meta.identity.bytes===meta.end-offset,"contiguous bounded original part coordinates");
    need(int(meta.encoded_characters,4,limits.total_encoded_characters)&&meta.encoded_characters%4===0&&int(meta.chunk_count,1,16384),"bounded canonical encoded extent");
    const data=[];
    for(let chunkOrdinal=0;chunkOrdinal<meta.chunk_count;chunkOrdinal++){
     const item=chunks[chunkAt++];need(item&&item.line>manifestLine&&item.line<eofLine,"chunk occurs inside original export");
     const c=item.row;
     need(Object.keys(c).sort().join(",")==="count,data,encoding,index,part,path,schema","complete original chunk shape");
     need(c.path===row.path&&c.part===partOrdinal&&c.index===chunkOrdinal&&c.count===meta.chunk_count&&c.encoding==="base64-zlib","exact original ordered chunk coordinates");
     need(typeof c.data==="string"&&c.data.length>0&&c.data.length<=limits.chunk_characters&&(chunkOrdinal===meta.chunk_count-1||c.data.length===limits.chunk_characters),"complete bounded chunk text");
     data.push(c.data);
    }
    const encoded=data.join("");need(encoded.length===meta.encoded_characters,"whole original encoded part");
    totalEncoded+=encoded.length;need(totalEncoded<=limits.total_encoded_characters,"cumulative encoded bound");
    const compressed=Codec.decodeBase64(encoded);
    need(compressed.length===meta.compressed_identity.bytes&&U.digest(compressed)===meta.compressed_identity.sha256,"whole compressed original part");
    const preserved=wantedPreserved[parts.length],event={ordinal:events.length,path:row.path,part:partOrdinal,original_compressed_identity:meta.compressed_identity,expected_original_identity:meta.identity,decoder_entered:!preserved,decoder_returned:false,decoder_thrown:false,reused_complete_original_part:!!preserved};
    events.push(event);
    let bytes,text;
    if(preserved){
     need(preserved.original_path===row.path&&preserved.original_part===partOrdinal&&preserved.start===meta.start&&preserved.end===meta.end,"preserved original part exact coordinates");
     text=preservedParts[parts.length].complete_raw;whole(text,preserved,"complete prior original decoded part");
     bytes=T.encode(text);event.complete_preserved_original=preserved;
    }else{
     try{bytes=Codec.inflateZlib(compressed,meta.identity.bytes);event.decoder_returned=true;}catch(e){event.decoder_thrown=true;originalThrowPresent=true;originalThrow=e;throw e;}
     text=T.decode(bytes);
    }
    const record={ordinal:parts.length,path:row.path,part:partOrdinal,start:meta.start,end:meta.end,complete_raw:text,complete_pin:id(text),reused_complete_original_part:!!preserved};
    parts.push(record);
    if(typeof onPart==="function"){const returned=onPart(record);need(returned===undefined,"synchronous complete original part persistence");}
    need(bytes.length===meta.identity.bytes&&U.digest(bytes)===meta.identity.sha256&&equal(record.complete_pin,meta.identity),"complete decoded original part bytes");
    textParts.push(text);offset=meta.end;
   }
   const text=textParts.join("");whole(text,row.identity,"original whole report "+row.path);
   const parsed=J(text);need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless original report JSON "+row.path);
   files.set(row.path,{path:row.path,complete_raw:text,complete_pin:id(text),complete_lossless_value:parsed.value,parse_stats:parsed.stats,original_physical:row.physical});
   totalBytes+=row.identity.bytes;need(totalBytes<=limits.total_report_bytes,"cumulative original report byte bound");
  }
  need(chunkAt===chunks.length,"all original chunks consumed exactly once");
  need(totalBytes===manifest.total_report_bytes&&totalEncoded===manifest.total_encoded_characters,"exact whole original export totals");
  terminal={schema:"heptatorch.main3908.exp.original-source-log-receipt.v1",status:"PASS_COMPLETE17_ORIGINAL_SOURCE_REPORT_BYTES",execution_id:profile.execution_id,mode:profile.mode,original_log:profile.original_log,complete_manifest:id(manifestCompleteRaw),files:[...files.values()].map(({path,complete_pin,parse_stats,original_physical})=>({path,complete_pin,parse_stats,original_physical})),whole_files:files.size,whole_bytes:totalBytes,original_parts:parts.length,original_chunks:chunks.length,encoded_characters:totalEncoded,decoder_calls:events.filter(e=>e.decoder_entered).length,reused_complete_original_parts:events.filter(e=>e.reused_complete_original_part).length,complete_original_transport_prefix_markers:transportMarkers,checks:checks.length,complete_checks:checks,missing:manifest.missing,original_report_strings_untouched:true,original_log_api_calls:0,Git_CREATES:0,ref_writes:0,native_executed:false,Torch_executed:false,numerical_qualified:false,source_semantic_qualification:false,qualification:"ORIGINAL_SOURCE_REPORT_BYTES_ONLY"};
  return terminal;
 }catch(e){originalThrowPresent=true;originalThrow=e;terminal={schema:"heptatorch.main3908.exp.original-source-log-receipt.v1",status:"ORIGINAL_SOURCE_REPORT_RECEIVE_FAILED",execution_id:profile.execution_id,mode:profile.mode,completed_files:files.size,completed_parts:parts.length,decoder_calls:events.filter(e=>e.decoder_entered).length,reused_complete_original_parts:events.filter(e=>e.reused_complete_original_part).length,checks:checks.length,automatic_retry:false};throw e;}
}
return Object.freeze({receive,snapshot:()=>({terminal,events:events.map(e=>({...e})),parts:parts.map(({complete_raw,...r})=>r),complete_original_transport_prefix_markers:transportMarkers.map(r=>({...r})),original_manifest_line:manifestOriginal,complete_manifest_raw:manifestCompleteRaw,original_throw_present:originalThrowPresent}),completeFile:path=>files.get(path),completePart:ordinal=>parts[ordinal],originalThrown:()=>({present:originalThrowPresent,value:originalThrow})});
}
