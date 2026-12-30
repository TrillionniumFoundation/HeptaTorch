async function runReadOnlyAudit(stage,maximumPairs=8){
 const plan=load("reaudit:plan"),B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),C=eval("("+load("originalMCP")+")"),P=eval("("+load("parseMCP")+")"),S=eval("("+load("safeInfo")+")"),F=eval("("+load("freezeAuditPage")+")"),CP=eval("("+load("auditCheckpoint")+")");
 const endpoints=[["source",plan.source],["destination",plan.destination]];
 const require=(v,m)=>{if(!v)throw Error(m);};
 async function twoCalls(args,tool){const out=await Promise.allSettled(args.map(x=>tool(x)));return out.map((r,i)=>r.status==="fulfilled"?{endpoint:endpoints[i][0],args:args[i],result:C(r.value)}:{endpoint:endpoints[i][0],args:args[i],tool_exception:String(r.reason),original_MCP_response_absent:true});}
 try{
  if(stage==="before"||stage==="after"){
   if(stage==="after")require(load("reaudit:next")===Math.ceil(plan.source.bytes/plan.chunk_bytes),"all chunks first");
   const records=await twoCalls(endpoints.map(([name,x])=>({host:x.host,path:x.path})),tools.mcp__codex_apps__h_file_info);
   const attempt=(load("reaudit:info:"+stage+":attempt")||0)+1;store("reaudit:info:"+stage+":attempt",attempt);
   const path="receipts/FILE_INFO_"+stage.toUpperCase()+".attempt_"+attempt+".json";
   const row=await F(path,{schema:"r54.sgd276.read-only-audit.raw-file-info-pair.v1",stage,attempt,records});
   const infos=records.map((r,i)=>{require(!!r.result,"H tool exception retained");const x=S(P(r.result)),e=endpoints[i][1];require(x.path===e.path&&x.size===e.bytes&&x.sha256===e.sha256&&x.version===e.version&&x.mode===384,"exact original full-file identity");return x;});
   store("reaudit:info:"+stage,{path,row,infos});await CP(stage+"-"+attempt);return {stage,verified:true};
  }
  require(stage==="chunks"&&!!load("reaudit:info:before"),"file-info preflight required");
  const total=Math.ceil(plan.source.bytes/plan.chunk_bytes),start=load("reaudit:next")||0,end=Math.min(total,start+maximumPairs);
  for(let i=start;i<end;i++){
   const offset=i*plan.chunk_bytes,attempt=(load("reaudit:chunk:"+i+":attempt")||0)+1;store("reaudit:chunk:"+i+":attempt",attempt);
   const args=endpoints.map(([name,e])=>({host:e.host,path:e.path,offset,limit:plan.chunk_bytes,expected_version:e.version}));
   const records=await twoCalls(args,tools.mcp__codex_apps__h_binary_read),path="receipts/CHUNK_"+String(i+1).padStart(3,"0")+".attempt_"+attempt+".json";
   const row=await F(path,{schema:"r54.sgd276.read-only-audit.raw-byte-pair.v1",chunk_index:i,offset,attempt,records});
   const values=records.map((r,j)=>{require(!!r.result,"H tool exception retained");const x=P(r.result),e=endpoints[j][1],bytes=D(x.data_base64),pin=B.pin(bytes);require(x.offset===offset&&x.next_offset===offset+bytes.length&&bytes.length===Math.min(plan.chunk_bytes,e.bytes-offset)&&x.size===e.bytes&&x.path===e.path&&x.version===e.version&&x.eof===(x.next_offset===x.size),"exact whole pinned chunk interval");require(pin.sha256===x.chunk_sha256,"original chunk checksum");return {bytes,pin,meta:{offset:x.offset,next_offset:x.next_offset,eof:x.eof,version:x.version,chunk_sha256:x.chunk_sha256}};});
   require(values[0].bytes.length===values[1].bytes.length,"pair byte lengths");
   for(let j=0;j<values[0].bytes.length;j++)require(values[0].bytes[j]===values[1].bytes[j],"source/destination exact byte equality");
   const comparisons=load("reaudit:comparisons")||[];comparisons.push({chunk_index:i,offset,bytes:values[0].bytes.length,source_sha256:values[0].pin.sha256,destination_sha256:values[1].pin.sha256,all_bytes_equal:true,original_receipt_page:{path,...row}});store("reaudit:comparisons",comparisons);store("reaudit:next",i+1);
  }
  await CP("chunks-"+end);return {stage,completed:end,total};
 }catch(error){store("reaudit:last_error",String(error));await CP("error-"+stage+"-"+(load("reaudit:next")||0));throw error;}
}
