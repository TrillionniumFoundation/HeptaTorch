return async function recoverOriginalRead(part) {
 const H=Function(load("g157.hash_source"))(),D=Function(load("g157.base64_source"))();
 const spec=load("c160t.spec"),plan=load("c160t.async.plan");
 const item=plan.requests.find(x=>x.part===part);
 if(!item)throw Error("part outside frozen remaining range");
 if(load("c160t.rows").some(r=>r.part===part&&r.status==="COMPLETE_VERIFIED_CHUNK"))throw Error("already complete");
 const prefix="c160t.async."+part,folder=spec.local_root+"/async-original-reads/";
 const journal=load(prefix+".journal")||[];
 function data(r){if(r.structuredContent!==null&&r.structuredContent!==undefined)return r.structuredContent;const a=r.content.filter(x=>x.type==="text");if(a.length!==1)throw Error("one full native text");return JSON.parse(a[0].text);}
 async function keep(name,r){
  const raw=typeof r==="string"?r:JSON.stringify(r,null,2)+"\n";
  store(prefix+"."+name,raw);
  await tools.apply_patch("*** Begin Patch\n*** Add File: "+folder+"part-"+part+"-"+name+".json\n"+raw.replace(/\n$/,"").split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch\n");
  if(!raw.endsWith("\n")){const p=H.pin(raw),target=folder+"part-"+part+"-"+name+".json";const py="from pathlib import Path;import hashlib;p=Path("+JSON.stringify(target)+");b=p.read_bytes();assert b.endswith(bytes([10]));b=b[:-1];assert len(b)=="+p.bytes+" and hashlib.sha256(b).hexdigest()=="+JSON.stringify(p.sha256)+";p.write_bytes(b)";const q=x=>"\x27"+x.replaceAll("\x27","\x27\\\x27\x27")+"\x27";const fixed=await tools.exec_command({cmd:"python3 -I -S -B -c "+q(py),workdir:"/tmp",max_output_tokens:1000,yield_time_ms:1000});if(fixed.exit_code!==0)throw Error("exact non-LF original payload materialization");}
  const row={name,path:"async-original-reads/part-"+part+"-"+name+".json",...H.pin(raw)};
  const old=journal.find(x=>x.name===name);if(old&&old.sha256!==row.sha256)throw Error("immutable saved operation artifact changed");if(!old)journal.push(row);store(prefix+".journal",journal);return raw;
 }
 let launchRaw=load(prefix+".launch");
 if(!launchRaw){const launch=await tools.mcp__codex_apps__h_operation_start(item.request);launchRaw=await keep("launch",launch);}
 else if(!journal.some(x=>x.name==="launch"))await keep("launch",launchRaw);
 const launch=JSON.parse(launchRaw);if(launch.isError)throw Error("preserved uncertain or failed operation admission");
 const ld=data(launch),operation=ld.operation_id;if(typeof operation!=="string"||ld.tool_name!=="binary_read")throw Error("actual original binary_read operation identity");
 store(prefix+".operation_id",operation);
 let statusRaw=load(prefix+".terminal_status")||load(prefix+".completed_status");
 if(!statusRaw){
  const status=await tools.mcp__codex_apps__h_operation_status({operation_id:operation});
  const serial=1+journal.filter(x=>x.name.startsWith("status-")).length;
  statusRaw=await keep("status-"+String(serial).padStart(2,"0"),status);
  const sd=status.isError?null:data(status);
  if(!sd||sd.operation_id!==operation||sd.tool_name!=="binary_read"||!["completed","failed"].includes(sd.async_state)||sd.owned_future_active!==false||sd.payload_available!==true)throw Error("original operation pending/unknown; preserve key and never launch replacement");
  store(prefix+".terminal_status",statusRaw);
 }
 const tr=JSON.parse(statusRaw),td=tr.isError?null:data(tr);if(!td||td.operation_id!==operation||td.tool_name!=="binary_read"||!["completed","failed"].includes(td.async_state)||td.owned_future_active!==false||td.payload_available!==true)throw Error("whole saved terminal operation status must be complete and immutable");
 let offset=0,total=null,resultSha=null,chunks=[];
 for(let count=0;count<64;count++){
  const key="result-"+String(offset).padStart(6,"0");let raw=load(prefix+"."+key);
  if(!raw&&offset===0&&load(prefix+".page0"))raw=load(prefix+".page0");
  if(!raw){const r=await tools.mcp__codex_apps__h_operation_result({operation_id:operation,offset,limit:16384});raw=await keep(key,r);}
  else if(!journal.some(x=>x.name===key))await keep(key,raw);
  const r=JSON.parse(raw);if(r.isError)throw Error("preserved result page error; resume original operation only");
  const d=data(r),b=D(d.data_base64);
  if(d.operation_id!==operation||d.offset!==offset||d.next_offset!==offset+b.length||b.length<=0||b.length>16384||d.immutable_snapshot!==true||d.format!=="serialized_original_native_sdk_payload_before_operation_metadata_and_transport_normalization"||d.payload_kind!=="native_result"||d.total_bytes<=0||d.total_bytes>1048576||d.eof!==(d.next_offset===d.total_bytes))throw Error("exact immutable original SDK page identity");
  if(total===null){total=d.total_bytes;resultSha=d.result_sha256;}
  if(total!==d.total_bytes||resultSha!==d.result_sha256)throw Error("same complete original SDK payload");
  if(offset===0&&!d.eof){
   const pending=[];
   for(let at=d.next_offset;at<total;at+=16384){const name="result-"+String(at).padStart(6,"0");if(!load(prefix+"."+name))pending.push({at,name});}
   for(let start=0;start<pending.length;start+=3){
    const batch=pending.slice(start,start+3);
    const settled=await Promise.allSettled(batch.map(x=>tools.mcp__codex_apps__h_operation_result({operation_id:operation,offset:x.at,limit:16384})));
    const failures=[];
    for(let k=0;k<settled.length;k++){
     const result=settled[k],target=batch[k];
     if(result.status==="fulfilled")await keep(target.name,result.value);
     else {await keep("result-call-error-"+String(target.at).padStart(6,"0"),{status:"PRESERVED_CONTROLLER_PAGE_RETRIEVAL_EXCEPTION",operation_id:operation,offset:target.at,error:String(result.reason),original_binary_read_dispatched:false});failures.push(target.at);}
    }
    if(failures.length)throw Error("immutable controller result page retrieval failed; original read is not repeated");
   }
  }
  chunks.push(b);offset=d.next_offset;
  if(d.eof)break;
 }
 if(offset!==total)throw Error("complete immutable original payload EOF");
 const bytes=new Uint8Array(total);let start=0;for(const b of chunks){bytes.set(b,start);start+=b.length;}
 if(H.sha256(bytes)!==resultSha)throw Error("whole SDK payload independent SHA256");
 if(bytes.some(x=>x>127))throw Error("closed ASCII JSON/base64 original payload");
 let original="";for(let p=0;p<bytes.length;p+=8192)original+=String.fromCharCode(...bytes.slice(p,p+8192));
 await keep("original-sdk-payload",original);
 const originalResult=JSON.parse(original);
 const responseRaw=JSON.stringify(originalResult,null,2)+"\n";
 const rows=load("c160t.rows"),attempt=item.attempt;
 if(rows.some(r=>r.part===part&&r.attempt===attempt))throw Error("frozen original-read attempt already occupied");
 const responsePath="transport/tar/part-"+String(part).padStart(3,"0")+"-attempt-"+String(attempt).padStart(2,"0")+".json";
 store("c160t.response.tar."+part+"."+attempt,responseRaw);
 await tools.apply_patch("*** Begin Patch\n*** Add File: "+spec.local_root+"/"+responsePath+"\n"+responseRaw.slice(0,-1).split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch\n");
 const made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:responseRaw,encoding:"utf-8"}),blob=made.structuredContent?.sha;
 if(!blob)throw Error("complete original SDK result POST");
 const got=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
 if(got.structuredContent?.content!==responseRaw)throw Error("complete original SDK result GET");
 const row={name:"tar",part,attempt,path:responsePath,blob,...H.pin(responseRaw),status:originalResult.isError?"PRESERVED_FAILED_READ":"PENDING_VERIFICATION",async_original_read:{operation_id:operation,idempotency_key:item.request.idempotency_key,complete_original_sdk_payload:{bytes:total,sha256:resultSha},journal:journal.map(x=>({...x}))}};
 rows.push(row);store("c160t.rows",rows);
 if(originalResult.isError){text({part,status:row.status,operation_id:operation});return row;}
 const d=data(originalResult),b=D(d.data_base64);
 if(d.path!==spec.files.tar.path||d.size!==spec.files.tar.gzip.bytes||d.offset!==part*65536||d.next_offset!==(part+1)*65536||d.next_offset-d.offset!==b.length||d.eof!==false||H.sha256(b)!==d.chunk_sha256||d.version!==spec.fixed_version)throw Error("complete original fixed-version middle chunk identity");
 row.status="COMPLETE_VERIFIED_CHUNK";row.chunk={offset:d.offset,next_offset:d.next_offset,bytes:b.length,sha256:d.chunk_sha256,eof:d.eof,version:d.version};
 store("c160t.rows",rows);store("c160t.chunk.tar."+part,d.data_base64);
 text({part,status:row.status,operation_id:operation,SDK_payload:{bytes:total,sha256:resultSha},complete_middle_parts:rows.filter(x=>x.status==="COMPLETE_VERIFIED_CHUNK").length});
 return row;
};
