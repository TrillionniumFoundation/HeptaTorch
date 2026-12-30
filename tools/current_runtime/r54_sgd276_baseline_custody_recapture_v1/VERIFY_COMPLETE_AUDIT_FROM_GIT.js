async function verifyCompleteAuditFromGit(){
 const B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),P=eval("("+load("parseMCP")+")"),S=eval("("+load("safeInfo")+")"),E=eval("("+load("encode")+")"),R=eval("("+load("readGitBlob")+")");
 const plan=load("reaudit:plan"),files=load("reaudit:files").filter(x=>x.path.startsWith("receipts/")),source=new Uint8Array(plan.source.bytes),destination=new Uint8Array(plan.destination.bytes),seen={source:new Set(),destination:new Set()},manifest=[],errors=[],infos={before:{},after:{}},duplicates={source:0,destination:0};
 const require=(v,m)=>{if(!v)throw Error(m);};
 for(let i=0;i<files.length;i+=2){
  const rows=files.slice(i,i+2),done=await Promise.allSettled(rows.map(async row=>{const key="reaudit:git-replay:"+row.path;await R(row.sha,key,row);const raw=load(key).raw;store(key,null);const page=JSON.parse(raw);return {row,page};}));
  for(const x of done){
   if(x.status!=="fulfilled")throw x.reason;const {row,page}=x.value;
   require(Array.isArray(page.records)&&page.records.length===2,"two original records per page");
   for(let j=0;j<page.records.length;j++){
    const rec=page.records[j],endpoint=rec.endpoint,e=plan[endpoint],result=rec.result;
    require(endpoint==="source"||endpoint==="destination","known endpoint");
    require(result&&result.original_content_text_preserved===true&&result.structuredContent_omitted===true&&!Object.hasOwn(result,"structuredContent"),"raw-only original MCP custody");
    require(Array.isArray(result.content)&&result.content.length===1&&result.content[0].type==="text"&&typeof result.content[0].text==="string","one whole original content.text");
    const isInfo=page.schema==="r54.sgd276.read-only-audit.raw-file-info-pair.v1",tool=isInfo?"h_file_info":"h_binary_read";
    const expectedArgs=isInfo?{host:e.host,path:e.path}:{host:e.host,path:e.path,offset:page.offset,limit:plan.chunk_bytes,expected_version:e.version};
    require(E(rec.args)===E(expectedArgs),"complete exact recorded request");
    const record={page:{path:row.path,sha:row.sha,bytes:row.bytes,sha256:row.sha256},record_index:j,endpoint,tool,args:rec.args,response_is_error:result.isError,original_content_text:B.pin(result.content[0].text)};
    manifest.push(record);
    if(result.isError){errors.push({...record,original_error_text:result.content[0].text});continue;}
    const n=P(result);
    if(isInfo){
     const s=S(n);require(s.path===e.path&&s.size===e.bytes&&s.sha256===e.sha256&&s.version===e.version&&s.mode===384,"whole immutable file-info");
     require(page.stage==="before"||page.stage==="after","file-info stage");infos[page.stage][endpoint]=s;continue;
    }
    require(page.schema==="r54.sgd276.read-only-audit.raw-byte-pair.v1","known binary page");
    const bytes=D(n.data_base64),offset=page.offset,pin=B.pin(bytes),index=offset/plan.chunk_bytes;
    require(Number.isInteger(index)&&index>=0&&index<112&&n.offset===offset&&n.next_offset===offset+bytes.length&&bytes.length===Math.min(plan.chunk_bytes,e.bytes-offset)&&n.size===e.bytes&&n.path===e.path&&n.version===e.version&&n.eof===(n.next_offset===n.size),"whole original version-pinned interval");
    require(pin.sha256===n.chunk_sha256,"whole original chunk hash");
    const target=endpoint==="source"?source:destination;
    if(seen[endpoint].has(offset)){duplicates[endpoint]++;for(let k=0;k<bytes.length;k++)require(target[offset+k]===bytes[k],"duplicate read byte equality");}
    target.set(bytes,offset);seen[endpoint].add(offset);
   }
  }
  if((i+2)%16===0||i+2>=files.length)notify({Git_receipt_pages_replayed:Math.min(i+2,files.length),total:files.length});
 }
 require(seen.source.size===112&&seen.destination.size===112,"complete unique source and target coverage");
 for(const stage of ["before","after"])for(const endpoint of ["source","destination"])require(!!infos[stage][endpoint],"before/after original metadata");
 for(let i=0;i<source.length;i++)require(source[i]===destination[i],"whole byte equality from independent Git replay");
 const sp=B.pin(source),dp=B.pin(destination);require(sp.sha256===plan.source.sha256&&dp.sha256===plan.destination.sha256,"whole reassembled original SHA256");
 for(const err of errors){const recovered=manifest.filter(r=>r.endpoint===err.endpoint&&!r.response_is_error&&r.tool===err.tool&&E(r.args)===E(err.args));require(recovered.length>=1,"every error has exact request success");err.exact_request_successes=recovered.map(r=>({page:r.page,record_index:r.record_index}));}
 const report={schema:"r54.sgd276.read-only-audit.complete-Git-replay.v1",status:"PASS_FULL7316948_SOURCE_TARGET_BYTE_EQUALITY_FROM_DURABLE_ORIGINAL_MCP",complete_receipt_pages:files.length,original_H_call_attempts:manifest.length,successful_H_call_attempts:manifest.length-errors.length,failed_H_call_attempts:errors.length,unique_complete_source_chunks:seen.source.size,unique_complete_destination_chunks:seen.destination.size,duplicate_successful_chunk_reads:duplicates,source_whole:sp,destination_whole:dp,all7316948_bytes_equal:true,infos,all_errors_recovered_by_exact_request:true,original_content_text_preserved:true,all_listed_Git_blob_SHA1_SHA256_and_full_bytes_verified:true,H_process_calls:0,H_upload_calls:0,H_commit_calls:0,main_ref_changes:0};
 store("reaudit:git_replay_report",report);store("reaudit:all_H_attempts",manifest);store("reaudit:all_H_errors",errors);text(report);return report;
}
