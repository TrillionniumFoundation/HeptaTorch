function createDptrMetadataTransport(S,U,UTF8,Strict,fixed) {
  "use strict";
  const fields=["status","original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","encoded","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"];
  function inspect(logRaw) {
    S.whole(logRaw,fixed.whole_log,"fixed complete original job log");
    const marks=[];
    for(const[i,line]of logRaw.split("\n").entries()) if(line.includes("\ufeff")) marks.push({line:i+1,position:line.indexOf("\ufeff"),prefix:line.slice(0,65)});
    S.same(marks,fixed.expected_byte_order_marks,"all exact original line-start BOM positions");
    const rows=Strict.records(logRaw), chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
    S.need(rows.length===fixed.expected_records&&chunks.length===fixed.expected_chunks,"all original complete log JSON/chunk rows");
    S.same(rows.filter(r=>r.value.status!=="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),fixed.expected_ordinary_records,"all original source, metadata and terminal records");
    let at=0,totalEncoded=0,totalRaw=0;
    const headers=[];
    for(const expected of fixed.expected_header_streams) {
      let encoded=0;
      for(let i=0;i<expected.chunk_count;i++) {
        const row=chunks[at++];S.need(row!==undefined,"complete sequential original chunk");
        const v=row.value;S.keys(v,fields,"strict twelve-field original chunk");
        S.same([v.original_member,v.role,v.complete_identity,v.compressed_identity,v.encoding,v.chunk_index,v.chunk_count,v.text_offset,v.complete_zlib_EOF_and_byte_roundtrip],
          [expected.member,expected.role,expected.raw,expected.compressed,"base64-zlib",i,expected.chunk_count,encoded,true],"full original chunk header and order");
        const n=Math.min(16384,expected.encoded_characters-encoded);
        S.need(typeof v.encoded==="string"&&v.encoded.length===n&&n>0&&n<=16384&&/^[A-Za-z0-9+/]*={0,2}$/.test(v.encoded),"bounded original ASCII base64 chunk text");
        S.need(i===expected.chunk_count-1||!v.encoded.includes("="),"base64 padding only in final original chunk");
        S.need(v.chunk_text_sha256===U.identity(v.encoded).sha256,"entire original chunk-text SHA256");
        if(i===0) S.need(row.line===expected.first_line,"original stream first line");
        if(i===expected.chunk_count-1) S.need(row.line===expected.last_line,"original stream last line");
        encoded+=v.encoded.length;
      }
      S.fact(expected.raw,1048576,"complete original raw stream");
      S.fact(expected.compressed,4194304,"complete original compressed stream");
      S.need(expected.compressed.bytes>=6&&encoded===expected.encoded_characters&&encoded===4*Math.ceil(expected.compressed.bytes/3)&&expected.chunk_count===Math.ceil(encoded/16384),"whole declared zlib/base64/chunk extent without decoding");
      headers.push(S.clone(expected));totalEncoded+=encoded;totalRaw+=expected.raw.bytes;
    }
    S.need(at===chunks.length&&headers.length===26,"no unlisted original stream or chunk");
    S.need(totalEncoded===522628&&totalEncoded<=4194304&&totalRaw===3172533&&totalRaw<=402653184,"complete original global raw/encoded bounds including inventory");
    return {rows,proof:{schema:"heptatorch.main3908.dptr-inline.metadata-log-header-inspection.v1",status:"PASS_COMPLETE_FIXED_LOG_HEADERS_ONLY",whole_log:U.identity(logRaw),complete_streams:headers,complete_record_count:rows.length,complete_chunk_count:chunks.length,complete_encoded_characters_including_inventory:totalEncoded,complete_declared_raw_bytes_including_inventory:totalRaw,original_terminal:S.clone(fixed.terminal),original_byte_order_marks:S.clone(marks),inventory_or_payload_decoded:false}};
  }
  function inventory(bytes,contract) {
    S.whole(bytes,fixed.terminal.inventory,"whole original inventory");
    const raw=UTF8.decode(bytes),parsed=S.parse(raw,"complete original metadata inventory"),v=parsed.value;
    S.need(S.canonical(v)+"\n"===raw,"complete original Python sorted compact ASCII inventory bytes");
    S.keys(v,["schema","original_run","original_artifact","files","file_count","complete_raw_file_bytes","raw_part_bytes","original_failure_reclassified","all_selected_and_metadata_files_complete","actual_archive_code_executed","actual_native_reexecuted","actual_Torch_reexecuted","public_qualification"],"entire original inventory");
    S.need(v.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&v.file_count===22&&Array.isArray(v.files)&&v.files.length===22&&v.file_count<=256&&v.raw_part_bytes===675000,"whole exact22 file inventory with unchanged caps");
    S.same(v.original_run,contract.original,"original native run in inventory");
    S.same(v.original_artifact,{id:contract.artifact_id,name:contract.artifact_name,...contract.zip},"original native artifact in inventory");
    S.need(v.original_failure_reclassified===false&&v.all_selected_and_metadata_files_complete===true&&v.actual_archive_code_executed===false&&v.actual_native_reexecuted===false&&v.actual_Torch_reexecuted===false&&v.public_qualification==="HOLD","entire original inventory qualification boundary");
    let total=0,partCount=0,chunkCount=1,encoded=3760,previous=null;
    for(const[rowIndex,row]of v.files.entries()) {
      const expected=fixed.expected_files[rowIndex];
      S.keys(row,["ordinal","path","complete_identity","current_physical","complete_parts"],"whole inventory file row");
      S.relative(row.path,"inventory path");
      S.need(row.ordinal===rowIndex&&row.path===expected.path&&(previous===null||S.compareStrings(previous,row.path)<0),"exact sorted unique producer whole-file order");previous=row.path;
      S.fact(row.complete_identity,67108864,"complete exported file");
      S.need(row.complete_identity.bytes===expected.bytes&&row.complete_identity.bytes<=fixed.quotas.host_maximum_complete_file_bytes,"fixed whole-file length");
      S.physical(row.current_physical,row.complete_identity.bytes,"current exported file physical",true);
      S.need(Array.isArray(row.complete_parts)&&row.complete_parts.length===expected.parts.length,"complete fixed file-part count");
      let offset=0;
      for(const[i,p]of row.complete_parts.entries()) {
        const e=expected.parts[i];
        S.keys(p,["index","start","end","member","role","raw_identity","encoded_characters","chunk_count"],"entire original file-part row");
        S.same(p,{index:i,start:e.start,end:e.end,member:e.member,role:e.role,raw_identity:e.raw_identity,encoded_characters:e.encoded_characters,chunk_count:e.chunk_count},"every original part joined to fixed unmodified log headers");
        S.need(p.start===offset&&p.end===p.start+p.raw_identity.bytes&&p.raw_identity.bytes<=675000&&p.raw_identity.bytes<=1048576,"continuous unchanged bounded raw parts");
        S.need(i===row.complete_parts.length-1||p.raw_identity.bytes===675000,"every nonfinal raw part complete");
        offset=p.end;partCount++;chunkCount+=p.chunk_count;encoded+=p.encoded_characters;
      }
      S.need(offset===row.complete_identity.bytes,"every declared whole file through EOF");
      if(row.complete_parts.length===1)S.same(row.complete_identity,row.complete_parts[0].raw_identity,"single-part whole identity");
      total+=row.complete_identity.bytes;
    }
    S.need(total===3156234&&total===v.complete_raw_file_bytes&&total+bytes.length===3172533&&partCount===25&&chunkCount===53&&encoded===522628&&encoded<=4194304,"all original whole file/part/chunk/byte totals including inventory");
    return {value:v,parse_stats:parsed.stats};
  }
  function decodePart(rows,member,role,expected) {
    return Strict.decodeChunks(rows,member,role,expected,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
  }
  async function receive(logRaw,contract,persist) {
    S.need(typeof persist==="function","complete-byte durable sink required");
    const inspected=inspect(logRaw), first=fixed.expected_header_streams[0],proofs=[];
    const item=decodePart(inspected.rows,first.member,first.role,first.raw);
    const originalInventoryReceipt=await persist("complete-inventory.json",item.bytes,{kind:"complete-original-inventory",transport:item.proof});
    const checked=inventory(item.bytes,contract), fileBytes=Object.create(null),fileReceipts=[],partReceipts=[];
    proofs.push(item.proof);
    for(const row of checked.value.files) {
      const bytes=new Uint8Array(row.complete_identity.bytes),parts=[],storedParts=[];
      for(const part of row.complete_parts) {
        const got=decodePart(inspected.rows,part.member,part.role,part.raw_identity);
        S.need(got.bytes.length===part.end-part.start,"entire decoded original part length");
        const saved=await persist("parts/"+String(row.ordinal).padStart(5,"0")+"/"+String(part.index).padStart(4,"0")+".bin",got.bytes,{kind:"complete-original-raw-part",file_ordinal:row.ordinal,file_path:row.path,part:S.clone(part),transport:got.proof});
        const stored={file_ordinal:row.ordinal,file_path:row.path,index:part.index,start:part.start,end:part.end,identity:S.clone(part.raw_identity),receipt:saved};
        storedParts.push(stored);partReceipts.push(stored);
        bytes.set(got.bytes,part.start);parts.push(got.proof);proofs.push(got.proof);
      }
      S.whole(bytes,row.complete_identity,"complete original file "+row.path);
      const receipt=await persist(row.path,bytes,{kind:"complete-original-file",original_inventory_file:S.clone(row),complete_transport_parts:parts,complete_saved_parts:storedParts});
      fileBytes[row.path]=bytes;
      fileReceipts.push({ordinal:row.ordinal,path:row.path,identity:S.clone(row.complete_identity),original_current_physical:S.clone(row.current_physical),receipt,complete_transport_parts:parts,complete_saved_parts:storedParts});
    }
    S.need(Object.keys(fileBytes).length===22&&proofs.length===26,"all22 original complete files and26 streams received");
    return {fileBytes,inventory:checked.value,inventory_parse_stats:checked.parse_stats,inventory_receipt:originalInventoryReceipt,complete_file_receipts:fileReceipts,complete_part_receipts:partReceipts,complete_transport_proofs:proofs,header_inspection:inspected.proof,terminal:S.clone(fixed.terminal)};
  }
  return Object.freeze({inspect,inventory,receive});
}
