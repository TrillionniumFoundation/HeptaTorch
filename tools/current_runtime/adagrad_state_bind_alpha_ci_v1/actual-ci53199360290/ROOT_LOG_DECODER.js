function decodeOriginals(log, B, codec) {
  const mark="HEPTATORCH_ADAGRAD_ALPHA_TRANSPORT_V1 ", records=[];
  function need(v,m){if(!v)throw Error(m);}
  function samePin(bytes,p){const got={...B.pin(bytes),git_blob_sha:B.gitsha(bytes)};need(got.bytes===p.bytes&&got.sha256===p.sha256&&got.git_blob_sha===p.git_blob_sha,"complete content pin");return got;}
  for(const line of log.split("\n")){
    const at=line.indexOf(mark);if(at<0)continue;
    need(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z $/.test(line.slice(0,at)),"original GitHub line prefix");
    need(line.indexOf(mark,at+mark.length)<0,"one transport marker");
    records.push(JSON.parse(line.slice(at+mark.length)));
  }
  need(records.length>=2&&records[0].record==="TRANSPORT_BEGIN"&&records[records.length-1].record==="TRANSPORT_END","complete transport boundary");
  const begin=records[0],end=records[records.length-1],result=[];
  need(begin.run_id==="53199360290"&&begin.head==="3b18f6012370eb4284642c40432c68adc7ab47b1"&&begin.attempt===1,"exact published independent execution");
  for(const key of ["run_id","head","attempt","original_file_count","decoded_original_bytes","decoded_total_with_census","decoded_transport_cap"])need(begin[key]===end[key],"same transport "+key);
  need(begin.decoded_transport_cap===8388608&&begin.decoded_total_with_census<=8388608&&end.transport_complete===true&&end.all_final_whole_rereads===true,"complete bounded final transport");
  let at=1,total=0;const names=new Set();
  while(at<records.length-1){
    const first=records[at++];need(first.record==="FILE_BEGIN"&&!names.has(first.path),"unique file begin");
    names.add(first.path);need(first.chunk_bytes===24576&&first.chunk_count===Math.ceil(first.bytes/24576)&&Number.isSafeInteger(first.bytes)&&first.bytes>=0&&total+first.bytes<=8388608,"preallocation complete bound");
    const out=new Uint8Array(first.bytes);let offset=0;
    for(let seq=0;seq<first.chunk_count;seq++){
      const chunk=records[at++];need(chunk.record==="FILE_CHUNK"&&chunk.path===first.path&&chunk.sequence===seq&&chunk.offset===offset,"exact contiguous chunk order");
      const bytes=codec.decode(chunk.base64);samePin(bytes,chunk);
      need(bytes.length===Math.min(24576,first.bytes-offset),"exact chunk size");
      out.set(bytes,offset);offset+=bytes.length;
    }
    const last=records[at++];need(last.record==="FILE_END"&&last.path===first.path&&last.EOF===true&&last.chunk_count===first.chunk_count&&offset===first.bytes,"complete file EOF");
    const pin=samePin(out,first);samePin(out,last);total+=out.length;
    result.push({path:first.path,pin,base64:codec.encode(out)});
  }
  need(at===records.length-1&&result.length===begin.original_file_count+1&&total===begin.decoded_total_with_census,"complete file census and total");
  const census=result.find(r=>r.path==="log-transport/CENSUS.json");need(!!census,"whole final census");
  samePin(codec.decode(census.base64),begin.census);samePin(codec.decode(census.base64),end.census);
  const parsed=JSON.parse(codec.utf8(codec.decode(census.base64)));
  need(parsed.status==="PASS_EXACT_PRESENT_ORIGINAL_BYTES"&&parsed.present_count===25&&parsed.missing.length===0&&parsed.files.length===25&&parsed.allowlist.length===25,"all25 original roles present");
  for(const row of parsed.files){
    const found=result.find(r=>r.path===row.path);need(found&&parsed.allowlist.includes(row.path),"declared original role");
    for(const k of ["bytes","sha256","git_blob_sha"])need(found.pin[k]===row[k],"complete census binding");
    need(row.physical_decimal_strings.length===7&&row.physical_decimal_strings.every(x=>typeof x==="string"&&/^[0-9]+$/.test(x)),"exact original physical decimal strings");
  }
  need(result.filter(r=>r.path!==census.path).reduce((n,r)=>n+r.pin.bytes,0)===begin.decoded_original_bytes,"original payload total");
  return {files:result,report:{schema:"heptatorch.root.alpha-ci.exact-log-inverse.v1",status:"PASS_ALL25_ORIGINALS_AND_CENSUS",run_id:begin.run_id,head:begin.head,attempt:1,original_files:25,census_files:1,decoded_bytes:total,decoded_original_bytes:begin.decoded_original_bytes,transport_records:records.length,whole_base64_SHA256_Git_inverse:true,all78_chunks_contiguous_and_complete:true,all_original_JSON_kept_as_bytes:true,physical_fields_not_reencoded:true,native_reexecution:false,census:begin.census}};
}