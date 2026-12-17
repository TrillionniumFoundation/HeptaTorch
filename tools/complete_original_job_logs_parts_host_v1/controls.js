async function runCompleteOriginalLogPartControls(transport, identity, codec, parseJSON, utf8, join, contractRaw) {
  "use strict";
  const checks=[], positive=[], profile=transport.profiles.originalLogsV1, MiB=1048576;
  const need=(ok,message)=>{if(!ok)throw Error(message);};
  const copy=value=>JSON.parse(JSON.stringify(value));
  async function rejected(name,action){
    try{await action();}catch(error){checks.push({name,rejected:true,message:String(error.message)});return;}
    throw Error("accepted invalid control: "+name);
  }
  function stored(raw){
    const blocks=Math.max(1,Math.ceil(raw.length/65535)),bytes=new Uint8Array(2+blocks*5+raw.length+4);
    bytes[0]=0x78;bytes[1]=0x01;let at=2,cursor=0,a=1,b=0;
    for(let i=0;i<blocks;i++){
      const count=Math.min(65535,raw.length-cursor),last=i===blocks-1;
      bytes[at++]=last?1:0;bytes[at++]=count&255;bytes[at++]=count>>>8;
      const inverse=(~count)&65535;bytes[at++]=inverse&255;bytes[at++]=inverse>>>8;
      bytes.set(raw.subarray(cursor,cursor+count),at);at+=count;cursor+=count;
    }
    for(const x of raw){a=(a+x)%65521;b=(b+a)%65521;}
    const adler=((b<<16)|a)>>>0;
    for(let i=3;i>=0;i--)bytes[at++]=(adler>>>(i*8))&255;
    need(at===bytes.length&&cursor===raw.length,"complete synthetic stored zlib EOF");
    return bytes;
  }
  function base64(bytes){
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let text="";
    for(let i=0;i<bytes.length;i+=3){
      const a=bytes[i],b=bytes[i+1],c=bytes[i+2],word=(a<<16)|((b||0)<<8)|(c||0);
      text+=alphabet[word>>>18]+alphabet[(word>>>12)&63]+(i+1<bytes.length?alphabet[(word>>>6)&63]:"=")+(i+2<bytes.length?alphabet[word&63]:"=");
    }
    return text;
  }
  function chunkRows(raw,member,role,extra={}){
    const compressed=stored(raw),encoded=base64(compressed),count=Math.ceil(encoded.length/16384),rows=[];
    for(let i=0;i<count;i++){
      const text=encoded.slice(i*16384,(i+1)*16384);
      rows.push({line:i+1,value:{status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,
        complete_identity:identity(raw),compressed_identity:identity(compressed),encoding:"base64-zlib",
        chunk_index:i,chunk_count:count,text_offset:i*16384,encoded:text,
        chunk_text_sha256:identity(text).sha256,complete_zlib_EOF_and_byte_roundtrip:true,...extra}});
    }
    return rows;
  }
  const raw=new Uint8Array(MiB);
  for(let i=0;i<raw.length;i++)raw[i]=(i*17+31)&255;
  const rows=chunkRows(raw,"payload-plan.json",profile.manifestRole),expected=identity(raw);
  const decoded=transport.decodeChunks(rows,"payload-plan.json",profile.manifestRole,expected,profile);
  need(decoded.bytes.length===raw.length&&decoded.bytes.every((x,i)=>x===raw[i]),"complete exact1MiB codec positive");
  positive.push({name:"complete-oneMiB-stored-zlib-with-all16384chunks",identity:expected,
    compressed:rows[0].value.compressed_identity,chunks:rows.length,
    encoded_characters:rows.reduce((sum,row)=>sum+row.value.encoded.length,0)});
  need(positive[0].encoded_characters<2097152,"unchanged original encoded stdout ceiling");
  for(const [name,alter]of [
    ["missing-chunk",x=>x.pop()],
    ["duplicate-chunk",x=>x.push(copy(x[0]))],
    ["out-of-order-chunks",x=>[x[0],x[1]]=[x[1],x[0]]],
    ["wrong-member",x=>x[0].value.original_member="not-the-whole-member"],
    ["wrong-role",x=>x[0].value.role="other"],
    ["wrong-chunk-offset",x=>x[1].value.text_offset++],
    ["wrong-chunk-text-sha",x=>x[0].value.chunk_text_sha256="0".repeat(64)],
    ["missing-chunk-text-sha",x=>delete x[0].value.chunk_text_sha256],
    ["missing-roundtrip",x=>delete x[0].value.complete_zlib_EOF_and_byte_roundtrip],
    ["false-roundtrip",x=>x[0].value.complete_zlib_EOF_and_byte_roundtrip=false],
    ["extra-field",x=>x[0].value.extra=true],
    ["wrong-compressed-sha",x=>x.forEach(r=>r.value.compressed_identity.sha256="1".repeat(64))],
    ["wrong-complete-sha",x=>x.forEach(r=>r.value.complete_identity.sha256="2".repeat(64))],
    ["short-chunk",x=>x[0].value.encoded=x[0].value.encoded.slice(0,-4)]
  ]){const altered=copy(rows);alter(altered);await rejected(name,()=>transport.decodeChunks(altered,"payload-plan.json",profile.manifestRole,expected,profile));}
  await rejected("unsafe-or-fractional-chunk-index",()=>{
    const x=copy(rows);x[0].value.chunk_index=parseJSON("0.0").value;
    return transport.decodeChunks(x,"payload-plan.json",profile.manifestRole,expected,profile);
  });
  const c=JSON.parse(contractRaw),sourceNames=c.original_members;
  const facts={},roles={},scopeMetadata={};
  for(const [name,fact]of Object.entries(c.complete_capture_source_pins))facts["complete-current-sources/"+name]=fact;
  facts[c.original_manifest.path]={bytes:c.original_manifest.bytes,sha256:c.original_manifest.sha256};
  for(let i=0;i<c.original_capture_contract_data.targets.length;i++){
    const target=c.original_capture_contract_data.targets[i],name=target.name;
    const meta={};
    for(const suffix of ["run.before.json","job.before.json","run.after.json","job.after.json"]){
      facts[name+"/"+suffix]=identity(utf8.encode("synthetic "+name+"/"+suffix+"\n"));meta[name+"/"+suffix]=facts[name+"/"+suffix];
    }
    facts[name+"/original-job.log"]={bytes:i?c.original_log_bytes-20000000:20000000,sha256:(i?"b":"a").repeat(64)};
    const run={id:target.run,run_attempt:target.attempt,head_sha:target.head,path:target.workflow,status:"completed",
      conclusion:"failure",repository:{full_name:c.repository}},job=target.expected_job;
    scopeMetadata[name]={complete_before_run:run,complete_before_job:job,complete_after_run:run,complete_after_job:job,
      complete_raw_metadata_identities:meta,complete_raw_log:facts[name+"/original-job.log"]};
  }
  let total=0;
  const files=sourceNames.map(name=>{
    const role=name.endsWith("/original-job.log")?"complete-original-failed-job-log":name==="complete-original-logs.json"?
      "complete-original-failed-job-log-manifest":name.startsWith("complete-current-sources/")?
      "complete-original-capture-source":"complete-original-before-after-API";
    roles[role]=(roles[role]||0)+1;
    const row={path:"original-artifact/"+name,role,bundle_offset:total,identity:facts[name]};total+=row.identity.bytes;return row;
  });
  const parts=[];
  for(let offset=0;offset<total;offset+=MiB)parts.push({index:parts.length,offset,bundle_index:0,bundle_part_index:parts.length,bundle_offset:offset,
    bytes:Math.min(MiB,total-offset),sha256:"c".repeat(64)});
  const whole={bytes:total,sha256:"d".repeat(64)},bundle={member:c.bundle_members[0],offset:0,identity:whole,parts,part_count:parts.length};
  const inventory=Object.fromEntries(files.map(row=>[row.path,row.identity]));inventory[bundle.member]=whole;
  const scope={original_capture_run:c.source_run,original_capture_job:c.source_job,original_capture_head:c.source_head,
    original_capture_remains:"failure",original_ZIP:c.zip,complete_original_manifest:facts[c.original_manifest.path],
    complete_original_members:17,complete_original_sources:6,complete_original_API_files:8,complete_original_logs:2,
    complete_original_log_bytes:c.original_log_bytes,complete_original_metadata:scopeMetadata,
    complete_original_recorded_encoded_characters:c.original_encoded_characters,
    original_encoded_stdout_limit:c.maximum_encoded_stdout_characters,original_encoded_stdout_bound_was_exceeded:true,
    all_original_raw_files_retained:true,source_full_ZIP_and_every_member_CRC_read:true,archived_source_executed:false,
    original_failure_reclassified:false,original_workflows_reexecuted:false,native_or_Torch_executed:false,
    application_qualified:false,full_PyTorch_rewrite_complete:false};
  const declaration={schema:profile.manifestSchema,source_run:c.source_run,source_job:c.source_job,source_head:c.source_head,
    source_artifact:c.artifact_id,source_zip:c.zip,
    complete_payload:{layout:"ordered-complete-file-stream-in-bounded-bundles.v2",identity:whole,files,bundles:[bundle],parts,
      part_count:parts.length,part_bytes:MiB},complete_artifact_payloads:inventory,
    expected_complete_population:{files:17,bytes:total,complete_paths:files.map(row=>row.path),roles,
      selected_file_bytes_omitted:false,selected_files_summarized:false,original_failure_reclassified:false},
    whole_original_failure_scope:scope,complete_original_capture_manifest:c.original_manifest,
    original_failure_reclassified:false,failed_poststate_inferred:false,native_or_Torch_executed:false};
  const manifestRaw=JSON.stringify(declaration);
  const admitted=transport.validateManifest({profile:"originalLogsV1",contractRaw,manifestRaw});
  need(admitted.census.files===17&&admitted.census.parts===parts.length,"complete synthetic declaration checks only structure");
  positive.push({name:"synthetic17-file-declaration-only",manifest:identity(manifestRaw),files:17,parts:parts.length,
    payload_bytes_received:false,actual_original_payload_or_capture_manifest_not_supplied:true});
  for(const [name,change]of [
    ["missing-declared-file",x=>x.complete_payload.files.pop()],
    ["duplicate-declared-file",x=>x.complete_payload.files[1]=copy(x.complete_payload.files[0])],
    ["changed-original-manifest-pin",x=>x.complete_original_capture_manifest.sha256="0".repeat(64)],
    ["missing-original-after-metadata",x=>delete x.whole_original_failure_scope.complete_original_metadata.native8.complete_after_job],
    ["changed-recorded-failure",x=>x.whole_original_failure_scope.original_capture_remains="success"],
    ["omitted-source",x=>x.complete_payload.files[0].role="other"],
    ["part-interval-gap",x=>x.complete_payload.parts[0].offset=1],
    ["false-native-scope",x=>x.native_or_Torch_executed=true],
    ["wrong-original-run",x=>x.source_run++],
    ["wrong-original-ZIP",x=>x.source_zip.sha256="e".repeat(64)]
  ]){const x=copy(declaration);change(x);await rejected(name,()=>transport.validateManifest({profile:"originalLogsV1",contractRaw,manifestRaw:JSON.stringify(x)}));}
  const binding={run:70000001,attempt:1,head:"9".repeat(40)},run={id:binding.run,run_attempt:1,head_sha:binding.head,path:profile.workflow,
    status:"completed",conclusion:"failure"},job={id:70000002,run_id:binding.run,run_attempt:1,head_sha:binding.head,
    name:profile.prepareJob,status:"completed",conclusion:"success"};
  const artifact={id:70000003,name:profile.artifactPreparePrefix+binding.run+"-1",expired:false,
    digest:"sha256:"+"f".repeat(64),size_in_bytes:1000,workflow_run:{id:binding.run,head_sha:binding.head}};
  const records=[{status:profile.pinStatus,complete_files:18,native_executed:false},
    ...chunkRows(utf8.encode(manifestRaw),"payload-plan.json",profile.manifestRole).map(row=>row.value),
    {status:profile.manifestStatus,manifest_identity:identity(manifestRaw),whole_payload:whole,part_count:parts.length,bundle_count:1},
    {status:profile.preparationStatus,whole_payload:whole,part_count:parts.length,bundle_count:1,complete_files:17,
      original_failure_reclassified:false,native_or_Torch_executed:false},
    {status:"COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED",artifact_id:artifact.id,sha256:"f".repeat(64),original_failure_reclassified:false}];
  const preparation={profile:"originalLogsV1",contractRaw,binding,run,job,artifact,log:records.map(x=>JSON.stringify(x)).join("\n")+"\n"};
  const prep=transport.receivePreparation(preparation);
  need(prep.proof.actual_payload_bytes_received===false,"synthetic successful prepare never claims original payload bytes");
  positive.push({name:"synthetic-successful-prepare-under-failed-overall-run",actual_data:false,
    manifest:prep.manifest.identity,preparation_log:identity(preparation.log)});
  const base={profile:"originalLogsV1",contractRaw,binding,manifestRaw,preparation};
  await rejected("cached-proof-is-not-original-part-input",()=>transport.assembleStream({...base,getPart:async()=>({hex:"",proof:{}})}));
  await rejected("absent-original-preparation",()=>transport.assembleStream({...base,preparation:null,getPart:async()=>({})}));
  await rejected("cross-run-preparation",()=>transport.assembleStream({...base,binding:{...binding,run:binding.run+1},getPart:async()=>({})}));
  await rejected("different-entire-prepared-manifest",()=>transport.assembleStream({...base,manifestRaw:manifestRaw+" ",getPart:async()=>({})}));
  await rejected("join-cannot-return-partial-declared-logs",()=>join.receive({...base,getPart:async()=>({hex:"",proof:{}})}));
  for(const [name,change]of [
    ["missing-prepare-job-id",x=>delete x.job.id],["failed-prepare-job",x=>x.job.conclusion="failure"],
    ["wrong-prepare-attempt",x=>x.job.run_attempt=2],["wrong-prepared-artifact",x=>x.artifact.workflow_run.id++],
    ["missing-source-pin",x=>x.log=records.slice(1).map(r=>JSON.stringify(r)).join("\n")+"\n"]
  ]){const x=copy(preparation);change(x);await rejected(name,()=>transport.receivePreparation(x));}
  const unicode="\uFEFFwhole\u0000line\n\u4e2d\ud83d\ude42";
  need(utf8.decode(utf8.encode(unicode))===unicode,"whole Unicode BOM/NUL/newline roundtrip");
  for(const [name,bytes]of [["overlong",[0xc0,0xaf]],["surrogate",[0xed,0xa0,0x80]],["truncated",[0xf0,0x9f]],["outside",[0xf4,0x90,0x80,0x80]]])
    await rejected("strict-UTF8-"+name,()=>utf8.decode(new Uint8Array(bytes)));
  await rejected("duplicate-JSON-fields",()=>parseJSON('{"a":1,"a":2}'));
  need(parseJSON("1.0").value.exact_decimal==="1.0"&&parseJSON("1").value===1,"integer and finite-decimal tokens remain distinct");
  const carrierStamp="2026-12-17T21:39:36.1079236Z ";
  function carrierViewInput(rawText,critical=1,kind="valid",crlf=false) {
    const lines=rawText.split("\n");need(lines.pop()==="","complete fixture terminal LF");
    return lines.map((line,index)=>{
      if(index!==critical)return (index===0?"\uFEFF":"")+carrierStamp+line;
      if(kind==="valid")return "\uFEFF"+carrierStamp+line;
      if(kind==="double")return "\uFEFF\uFEFF"+carrierStamp+line;
      if(kind==="no-timestamp")return "\uFEFF"+line;
      if(kind==="after-timestamp")return carrierStamp+"\uFEFF"+line;
      if(kind==="space-before-BOM")return " \uFEFF"+carrierStamp+line;
      if(kind==="malformed-date")return "\uFEFF2026/12/17T21:39:36.1079236Z "+line;
      if(kind==="missing-timestamp-space")return "\uFEFF"+carrierStamp.slice(0,-1)+line;
      if(kind==="BOM-inside-timestamp")return "2026-\uFEFF12-17T21:39:36.1079236Z "+line;
      throw Error("one declared carrier control");
    }).join(crlf?"\r\n":"\n")+(crlf?"\r\n":"\n");
  }
  const carriedPreparation={...preparation,log:carrierViewInput(preparation.log)};
  const carriedPrep=transport.receivePreparation(carriedPreparation);
  need(carriedPrep.manifest.raw===prep.manifest.raw
    &&JSON.stringify({...carriedPrep.proof,log:prep.proof.log})===JSON.stringify(prep.proof)
    &&JSON.stringify(carriedPrep.proof.log)===JSON.stringify(identity(carriedPreparation.log)),
    "both timestamp-boundary BOMs are parsing-only and preparation raw identity is unchanged");
  positive.push({name:"synthetic-prepare-first-and-internal-timestamp-BOM",actual_data:false,
    raw_log:identity(carriedPreparation.log),manifest:carriedPrep.manifest.identity,
    raw_log_identity_not_normalized:true,complete_original_record_values_and_lines_preserved:true});
  const crlfPreparation={...preparation,log:carrierViewInput(preparation.log,1,"valid",true)};
  const crlfPrep=transport.receivePreparation(crlfPreparation);
  need(crlfPrep.manifest.raw===prep.manifest.raw
    &&JSON.stringify(crlfPrep.proof.log)===JSON.stringify(identity(crlfPreparation.log)),
    "complete CRLF carrier input is retained rather than reencoded");
  positive.push({name:"synthetic-prepare-timestamp-BOM-CRLF",actual_data:false,
    raw_log:identity(crlfPreparation.log),manifest:crlfPrep.manifest.identity,raw_CRLF_retained:true});
  const partDeclaration=copy(declaration);
  partDeclaration.complete_payload.parts[0].sha256=expected.sha256;
  partDeclaration.complete_payload.bundles[0].parts[0].sha256=expected.sha256;
  const partManifestRaw=JSON.stringify(partDeclaration),partManifest=identity(partManifestRaw);
  const partPreparationRecords=[records[0],
    ...chunkRows(utf8.encode(partManifestRaw),"payload-plan.json",profile.manifestRole).map(row=>row.value),
    {...records[records.length-3],manifest_identity:partManifest},
    records[records.length-2],records[records.length-1]];
  const partPreparation={...preparation,log:partPreparationRecords.map(row=>JSON.stringify(row)).join("\n")+"\n"};
  const carriedPartPreparation={...partPreparation,log:carrierViewInput(partPreparation.log)};
  const selectedPart=partDeclaration.complete_payload.parts[0],partName="payload-bytes.bin.part-000";
  const partJob={...job,id:70000004,name:profile.partPrefix+"0"};
  const partArtifact={...artifact,id:70000005,name:profile.artifactPartPrefix+"0-"+binding.run+"-1"};
  const partRecords=[records[0],...chunkRows(raw,partName,profile.partRole,{
    whole_payload_identity:whole,manifest_identity:partManifest,part_index:0,part_count:parts.length,
    part_offset:0,part_identity:expected,bundle_index:0,bundle_count:1,bundle_member:bundle.member,
    bundle_identity:whole,bundle_part_index:0,bundle_offset:0}).map(row=>row.value),
    {status:profile.partStatus,index:0,part:selectedPart,bundle_count:1,complete_files:17,
      whole_payload:whole,manifest_identity:partManifest,original_failure_reclassified:false,native_or_Torch_executed:false},
    {status:"COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED",artifact_id:partArtifact.id,
      sha256:"f".repeat(64),original_failure_reclassified:false}];
  const partPlainLog=partRecords.map(row=>JSON.stringify(row)).join("\n")+"\n";
  const partInput={profile:"originalLogsV1",contractRaw,binding,run,job:partJob,artifact:partArtifact,
    index:0,manifestRaw:partManifestRaw,preparation:carriedPartPreparation,
    log:carrierViewInput(partPlainLog,43)};
  const receivedPart=transport.receivePart(partInput);
  need(receivedPart.hex===transport.toHex(raw)
    &&JSON.stringify(receivedPart.proof.log)===JSON.stringify(identity(partInput.log))
    &&receivedPart.proof.raw_part_received_but_complete_payload_not_yet_claimed===true,
    "whole synthetic1MiB part survives internal carrier BOM without changing any raw identity or payload byte");
  positive.push({name:"synthetic-full-part-internal-timestamp-BOM",actual_data:false,
    raw_log:identity(partInput.log),part:receivedPart.proof.part,decoded:receivedPart.proof.decoded,
    synthetic_partial_transport_only:true,whole_original_payload_not_supplied:true,
    raw_log_identity_not_normalized:true,raw_part_received_but_complete_payload_not_yet_claimed:true});
  for(const kind of ["double","no-timestamp","after-timestamp","space-before-BOM",
                     "malformed-date","missing-timestamp-space","BOM-inside-timestamp"]) {
    await rejected("prepare-carrier-"+kind,()=>transport.receivePreparation({
      ...preparation,log:carrierViewInput(preparation.log,1,kind)}));
    await rejected("part-carrier-"+kind,()=>transport.receivePart({
      ...partInput,log:carrierViewInput(partPlainLog,43,kind)}));
  }
  const literalBOM={status:"CARRIER_VALUE_ONLY",value:"\uFEFFinside-value",
    escaped:"\\uFEFF",text:"2026-12-17T21:39:36.1079236Z \uFEFFdata"};
  const literalRaw="\uFEFF"+carrierStamp+JSON.stringify(literalBOM)+"\n";
  const literalRows=transport.records(literalRaw);
  need(literalRows.length===1&&literalRows[0].line===1
    &&JSON.stringify(literalRows[0].value)===JSON.stringify(literalBOM),
    "BOM and timestamp text inside JSON payload values remain unchanged");
  positive.push({name:"BOM-in-JSON-values-is-data",raw_log:identity(literalRaw),
    exact_record_value:identity(JSON.stringify(literalRows[0].value)),line:1});
  await rejected("carrier-does-not-relax-duplicate-JSON",()=>transport.records(
    "\uFEFF"+carrierStamp+'{"status":"x","status":"y"}'+"\n"));
  await rejected("carrier-does-not-relax-malformed-JSON",()=>transport.records(
    "\uFEFF"+carrierStamp+'{"status":'+"\n"));
  return{schema:"heptatorch.complete-original-job-logs.parts-host-controls.v1",
    status:"PASS_COMPLETE_HOSTED_SOURCE_TRANSPORT_CONTROLS_ONLY",positive_controls:positive,negative_controls:checks,
    strict_unicode_and_numeric_controls:true,actual_capture_parts_received:false,
    complete_original_manifest_raw_received:false,original_native_logs_received:false,
    native_or_Torch_executed:false,original_failure_reclassified:false};
}
