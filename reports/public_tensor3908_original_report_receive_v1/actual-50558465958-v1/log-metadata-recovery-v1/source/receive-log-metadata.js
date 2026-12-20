async function receiveTensor3908MetadataFromFixedLog(args, deps, io) {
  "use strict";
  const {U, UTF8, parseJSON, Strict, streamingSHA256, codec} = deps;
  const checks=[], checkMap=new Map(); let checkCount=0;
  function need(ok,message) { checkCount++;let row=checkMap.get(message);if(!row){row={check:message,executions:0,passed:0,failed:0};checkMap.set(message,row);checks.push(row);}row.executions++;row[ok?"passed":"failed"]++;if(!ok) throw Error("Tensor3908 fixed metadata: "+message); }
  function equal(a,b) {if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a).sort(),bb=Object.keys(b).sort();return aa.length===bb.length&&aa.every((k,i)=>k===bb[i]&&equal(a[k],b[k]));}
  function identity(bytes,pin,label) {need(equal(U.identity(bytes),{bytes:pin.bytes,sha256:pin.sha256}),label);}
  function safe(n,limit,label) {need(Number.isSafeInteger(n)&&n>=0&&n<=limit,label);}
  function relative(s) {need(typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&!s.includes("\0")&&s.split("/").every(x=>x&&x!=="."&&x!==".."),"safe exact relative original path");return s;}
  function keys(x,want,label){need(x&&typeof x==="object"&&!Array.isArray(x)&&equal(Object.keys(x).sort(),want.slice().sort()),label);}
  function b64(bytes) {const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let output="",block="";for(let at=0;at<bytes.length;at+=3){const a=bytes[at],b=at+1<bytes.length?bytes[at+1]:0,c=at+2<bytes.length?bytes[at+2]:0;block+=alphabet[a>>>2]+alphabet[((a&3)<<4)|(b>>>4)]+(at+1<bytes.length?alphabet[((b&15)<<2)|(c>>>6)]:"=")+(at+2<bytes.length?alphabet[c&63]:"=");if(block.length>=32768){output+=block;block="";}}return output+block;}
  function sameBytes(a,b){return a.length===b.length&&a.every((v,i)=>v===b[i]);}
  const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
  identity(args.log,args.input.log,"complete immutable3330876-byte terminal log");
  identity(args.contractRaw,args.input.contract,"complete unchanged original receiver contract");
  const c=parseJSON(args.contractRaw).value;
  need(c.original.run_id===50553892940&&c.artifact_id===17337097402&&c.zip.bytes===1634123692
    &&c.zip.sha256==="46eba6e4270199d3201589461d6bbf712f57a5057157bddd3a23e01f9a3c1c59","fixed successful original run and whole artifact identities");
  need(c.members===44386&&c.original_regular_payload_bytes===4159221547,"fixed whole original archive population");
  need(c.limits.raw_part_bytes===675000&&c.limits.maximum_stream_bytes===1048576&&c.limits.chunk_characters===16384
    &&c.limits.maximum_encoded_characters===4194304&&c.limits.maximum_export_files===256
    &&c.limits.maximum_export_raw_bytes===402653184,"all original exporter bounds retained");
  const rows=Strict.records(args.log),chunks=rows.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  need(rows.length===212&&chunks.length===209,"all212 JSON records and209 complete chunks");
  const ends=rows.filter(x=>x.value.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1");
  need(ends.length===1&&equal(ends[0],args.input.eof),"one exact original complete export record");
  const eof=ends[0].value;
  need(eof.complete_file_count===11&&eof.complete_part_count===35&&eof.complete_chunk_count===209
    &&eof.complete_raw_bytes_including_inventory===16531289
    &&eof.complete_encoded_characters_including_inventory===3138252
    &&eof.original_failure_reclassified===false&&eof.native_reexecuted===false&&eof.public_tensor_qualified===false,"exact complete export population and unchanged failure scope");
  const publication=[],wholeFiles=[],parts=[];
  async function save(path,raw){const row=await io.save(path,raw);publication.push(row);return row;}
  const invDecoded=Strict.decodeChunks(rows,"tensor-baseline/complete-inventory.json",
    "complete-public-tensor-baseline-inventory",eof.inventory,format);
  const invRaw=UTF8.decode(invDecoded.bytes),invParsed=parseJSON(invRaw),inv=invParsed.value;
  const inventoryPin=await save("original/transport-inventory.json",invRaw);
  const inventoryProof=await save("transport/inventory-proof.json",JSON.stringify(invDecoded.proof,null,2)+"\n");
  need(inv.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&inv.file_count===11
    &&inv.raw_part_bytes===675000&&inv.public_qualification==="HOLD"
    &&inv.all_selected_and_metadata_files_complete===true
    &&inv.original_failure_reclassified===false&&inv.actual_archive_code_executed===false
    &&inv.actual_native_reexecuted===false&&inv.actual_Torch_reexecuted===false,"complete original inventory scope retained");
  need(equal(inv.original_run,c.original)&&equal(inv.original_artifact,{id:c.artifact_id,name:c.artifact_name,...c.zip}),"inventory whole original run and artifact bindings");
  const names=["before-artifacts.json","before-binding.json","before-jobs.json","before-run.json","complete-ZIP-readback.json","download.json","failure.json","original-SHA256SUMS","original-manifest.json","source-before.json","workflow-context.json"];
  need(Array.isArray(inv.files)&&inv.files.length===names.length&&inv.files.every((f,i)=>f.ordinal===i&&f.path===names[i]),"all11 exact original Python-path-sorted metadata files");
  const expectedMembers=["tensor-baseline/complete-inventory.json"];
  let totalRaw=invDecoded.bytes.length,totalEncoded=invDecoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0),partCount=0;
  let manifestRaw=null,manifestPin=null;const small={};
  for(let ordinal=0;ordinal<inv.files.length;ordinal++){
    const f=inv.files[ordinal];relative(f.path);
    keys(f,["ordinal","path","complete_identity","current_physical","complete_parts"],"complete original file inventory fields");
    keys(f.complete_identity,["bytes","sha256"],"exact complete original file identity");
    safe(f.complete_identity.bytes,c.limits.maximum_manifest_bytes,"bounded complete original file bytes");
    need(/^[0-9a-f]{64}$/.test(f.complete_identity.sha256),"complete original whole-file SHA256");
    keys(f.current_physical,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],"all seven original physical fields retained losslessly");
    need(Object.values(f.current_physical).every(x=>Number.isSafeInteger(x)||(x&&typeof x==="object"&&Object.keys(x).length===1&&typeof x.exact_integer==="string"&&/^-?[0-9]+$/.test(x.exact_integer)))&&f.current_physical.st_size===f.complete_identity.bytes&&f.current_physical.st_nlink===1,"original physical exact integers, whole size and independent nlink");
    need(Array.isArray(f.complete_parts)&&f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"complete fixed675000-byte partition including empty file");
    if(f.path==="original-manifest.json")need(f.complete_identity.bytes===16446169&&f.complete_parts.length===25,"exact original manifest16446169 bytes and25 parts");
    else need(f.complete_parts.length===1&&f.complete_identity.bytes<=1048576,"each remaining complete metadata file is one original bounded stream");
    const whole=new Uint8Array(f.complete_identity.bytes),hash=streamingSHA256.create(),fileParts=[];let offset=0;
    for(let index=0;index<f.complete_parts.length;index++){
      const p=f.complete_parts[index];
      keys(p,["index","start","end","member","role","raw_identity","encoded_characters","chunk_count"],"every original part inventory field");
      need(p.index===index&&p.start===offset&&p.end===Math.min(offset+675000,f.complete_identity.bytes)
        &&p.raw_identity.bytes===p.end-p.start&&p.member==="tensor-baseline/"+f.path+".part-"+index
        &&p.role==="complete-public-tensor-baseline-original-and-receiver-bytes","exact original675k boundaries, names and roles");
      expectedMembers.push(p.member);
      const decoded=Strict.decodeChunks(rows,p.member,p.role,p.raw_identity,format);
      const actualEncoded=decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0);
      need(actualEncoded===p.encoded_characters&&decoded.chunks.length===p.chunk_count,"all original per-stream encoded and chunk counts");
      const encoded=b64(decoded.bytes);
      need(encoded.length<=900000&&sameBytes(codec.decodeBase64(encoded),decoded.bytes),"canonical base64 whole original part roundtrip and900000-character bound");
      const stem="parts/"+String(ordinal).padStart(3,"0")+"-"+String(index).padStart(3,"0");
      const rawPin=await save(stem+".base64",encoded);
      const partProof={schema:"heptatorch.tensor3908.fixed-metadata-original-part.v1",
        original_file:f.path,ordinal,index,start:p.start,end:p.end,raw_identity:p.raw_identity,
        original_physical:f.current_physical,base64:rawPin,original_chunk_lines:decoded.chunks.map(x=>x.line),complete_transport:decoded.proof};
      const proofPin=await save(stem+".json",JSON.stringify(partProof,null,2)+"\n");
      fileParts.push({index,start:p.start,end:p.end,raw_identity:p.raw_identity,base64:rawPin,proof:proofPin});
      parts.push({ordinal,...fileParts[fileParts.length-1]});
      hash.update(decoded.bytes);whole.set(decoded.bytes,offset);offset=p.end;partCount++;
      totalRaw+=decoded.bytes.length;totalEncoded+=actualEncoded;
      need(totalRaw<=c.limits.maximum_export_raw_bytes&&totalEncoded<=c.limits.maximum_encoded_characters,"unchanged full export raw and encoded bounds including inventory");
      if(io.checkpoint)await io.checkpoint({ordinal,path:f.path,part:index,complete_parts:partCount,raw_bytes:totalRaw});
    }
    need(offset===f.complete_identity.bytes&&equal(hash.finish(),f.complete_identity),"whole original file SHA256 and exact EOF from all original parts");
    const raw=UTF8.decode(whole);identity(raw,f.complete_identity,"whole original UTF8 roundtrip after complete binary reassembly");
    let plain=null;
    if(f.path==="original-manifest.json"){manifestRaw=raw;manifestPin=f.complete_identity;}
    else {plain=await save("original/"+f.path,raw);small[f.path]=raw;}
    const receipt={schema:"heptatorch.tensor3908.fixed-metadata-whole-file.v1",ordinal,path:f.path,
      complete_identity:f.complete_identity,complete_original_physical:f.current_physical,
      complete_parts:fileParts,complete_plain_original:plain,whole_raw_SHA256_and_EOF_verified:true,
      whole_original_UTF8_roundtrip_verified:true,archive_reopened:false,native_reexecuted:false};
    const receiptPin=await save("whole/"+String(ordinal).padStart(3,"0")+".json",JSON.stringify(receipt,null,2)+"\n");
    wholeFiles.push({ordinal,path:f.path,complete_identity:f.complete_identity,receipt:receiptPin,plain});
  }
  need(partCount===35&&totalRaw===16531289&&totalEncoded===3138252,"complete35 parts and original global export totals");
  need(new Set(expectedMembers).size===36&&new Set(chunks.map(x=>x.value.original_member)).size===36
    &&chunks.every(x=>expectedMembers.includes(x.value.original_member)),"no undeclared or omitted original binary stream");
  for(const r of rows)if(Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member"))
    need(r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&expectedMembers.includes(r.value.original_member),"no malformed binary row is silently filtered");
  need(typeof manifestRaw==="string","one complete original manifest recovered");
  const parsed=parseJSON(manifestRaw),m=parsed.value;
  need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"whole original manifest lossless JSON and unsafe integer lexemes");
  need(m.schema==="heptatorch-evidence-archive-v1"&&m.qualification==="transport-only"
    &&Array.isArray(m.members)&&m.members.length===44386,"exact original whole44386-member manifest");
  need(m.archive.path==="native-evidence.tar"&&m.archive.sha256===c.tar_sha256
    &&Array.isArray(m.requested_inputs)&&Array.isArray(m.missing_inputs),"original whole TAR and include/missing records");
  const checksumLines=small["original-SHA256SUMS"].split("\n");
  need(equal(checksumLines,[c.tar_sha256+"  native-evidence.tar",manifestPin.sha256+"  manifest.json",""]),"entire original checksum file binds whole TAR and manifest");
  const map=new Map();let regularBytes=0,regularFiles=0;
  for(const row of m.members){relative(row.path);need(!map.has(row.path),"each complete manifest path unique");map.set(row.path,row);
    if(row.kind==="file"){safe(row.size,8589934592,"bounded original regular file size");regularBytes+=row.size;regularFiles++;need(/^[0-9a-f]{64}$/.test(row.sha256),"full original regular file identity");}}
  need(regularBytes===4159221547,"all original regular-file bytes equal the original full archive readback");
  const selected=[...map.keys()].filter(name=>map.get(name).kind==="file"&&(c.selected_prefixes.some(prefix=>name.startsWith(prefix))||c.selected_exact_paths.includes(name))).sort();
  const required=c.required_members.map(path=>({path,exists:map.has(path),selected:selected.includes(path),original_row:map.get(path)||null,
    included_by:m.requested_inputs.filter(p=>path===p||path.startsWith(p+"/"))}));
  const missing=required.filter(x=>!x.selected),selectedRows=selected.map(p=>map.get(p));
  const selectedBytes=selectedRows.reduce((n,r)=>n+r.size,0);
  const carriers=m.members.filter(r=>r.kind==="file"&&(r.path.startsWith("runner-temp/hia-public-tensor-main3908-native-artifact/")
    ||r.path.startsWith("runner-temp/hia-public-tensor-main3908-native-launcher/")
    ||r.path.endsWith("/public-cli.json")));
  const originalFailure=parseJSON(small["failure.json"]).value;
  need(originalFailure.status==="FAIL_ORIGINAL_TENSOR3908_RECEIPT"
    &&originalFailure.exception_type==="ValueError"
    &&originalFailure.exception==="Tensor3908 original receiver: complete original reports and all journal, wire, Owner and observation bytes","actual first original selection failure preserved verbatim");
  const selection={schema:"heptatorch.tensor3908.actual-manifest-selection-diagnostic.v1",
    original_manifest:manifestPin,complete_parse_stats:parsed.stats,complete_archive:m.archive,
    complete_source_roots:m.source_roots,complete_requested_inputs:m.requested_inputs,complete_missing_inputs:m.missing_inputs,
    complete_manifest_count:m.members.length,regular_files:regularFiles,regular_bytes:regularBytes,
    original_selected_prefixes:c.selected_prefixes,original_selected_exact_paths:c.selected_exact_paths,
    complete_required_path_findings:required,complete_missing_required:missing,
    complete_selected_original_rows:selectedRows,selected_count:selected.length,selected_bytes:selectedBytes,
    original_selector_predicate:{selected_nonempty:selected.length>0,selected_unique:new Set(selected).size===selected.length,
      all_required_present:missing.length===0},
    complete_existing_carrier_candidates:carriers,original_failure:originalFailure,
    original_failure_reclassified:false,selected_payload_received:false,original_ZIP_reopened:false,
    new_native_or_Torch_execution:false,public_tensor_qualification:"HOLD"};
  const selectionPin=await save("diagnostic/complete-manifest-selection.json",JSON.stringify(selection,null,2)+"\n");
  const report={schema:"heptatorch.tensor3908.fixed-log-metadata-actual-receipt.v1",
    status:"PASS_COMPLETE_LOG_EXPORTED_METADATA_ONLY_ORIGINAL_SELECTION_FAILURE_PRESERVED",
    fixed_receiver:args.input.receiver,original_source_publication:args.input.source_commit,
    original_log:args.input.log,original_inventory:inventoryPin,inventory_transport_proof:inventoryProof,
    complete_original_export_eof:ends[0],complete_files:wholeFiles,complete_parts:parts,
    complete_file_count:11,complete_part_count:35,complete_stream_count:36,complete_chunk_count:209,
    raw_bytes_including_inventory:totalRaw,encoded_characters_including_inventory:totalEncoded,
    complete_selection_diagnostic:selectionPin,missing_required:missing.map(x=>x.path),
    source_compilation_and_disk_controls:rows.filter(r=>r.value.status!=="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&r!==ends[0]),
    complete_check_categories:checks,checks:checkCount,complete_publication:publication,
    original_receiver_conclusion:"failure",original_application_conclusion:"success",
    original_failure_reclassified:false,original_ZIP_reopened:false,selected_original_application_bytes_received:false,
    native_or_Torch_reexecuted:false,numerical_qualification_claimed:false,window2_started:false};
  const reportPin=await save("actual/complete-receipt.json",JSON.stringify(report,null,2)+"\n");
  return {report:reportPin,selection:selectionPin,complete_publication:publication,checks:checkCount,
    missing_required:report.missing_required,selected_count:selected.length,selected_bytes:selectedBytes,
    original_manifest:manifestPin,inventory:inventoryPin,original_receiver_conclusion:"failure"};
}
