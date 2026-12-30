async function runCompressedProofRead(stage,id=null,maximumPairs=4){
 const config=load("proof:config"),state=load("proof:state"),B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),C=eval("("+load("originalMCP")+")"),P=eval("("+load("parseMCP")+")"),S=eval("("+load("safeInfo")+")"),E=eval("("+load("encode")+")"),F=eval("("+load("freezeProofFile")+")"),CP=eval("("+load("proofCheckpoint")+")");
 const require=(v,m)=>{if(!v)throw Error(m);};
 async function capture(requests,tool){const all=await Promise.allSettled(requests.map(x=>tool(x.args)));return all.map((r,i)=>r.status==="fulfilled"?{...requests[i],result:C(r.value)}:{...requests[i],tool_exception:String(r.reason),original_MCP_response_absent:true});}
 try{
  if(stage==="before"||stage==="after"){
   if(stage==="after")for(const f of config.files)require(state.next[f.id]===Math.ceil(f.bytes/config.chunk_bytes),"whole compressed read required before final metadata");
   const attempt=(state.attempts[stage]||0)+1;state.attempts[stage]=attempt;store("proof:state",state);
   const records=await capture(config.files.map(f=>({id:f.id,args:{host:config.host,path:f.path}})),tools.mcp__codex_apps__h_file_info);
   const path="receipts/FILE_INFO_"+stage.toUpperCase()+".attempt_"+attempt+".json",row=await F(path,E({schema:"r54.c8fd.compressed-proof.original-file-info-MCP.v1",stage,attempt,records}));
   for(const record of records){require(!!record.result,"H tool exception retained");const f=config.files.find(x=>x.id===record.id),info=S(P(record.result));require(info.path===f.path&&info.size===f.bytes&&info.sha256===f.sha256,"whole expected compressed identity");if(stage==="after")require(info.version===state.before[f.id].info.version&&info.mode===state.before[f.id].info.mode,"before/after unchanged version and mode");state[stage][f.id]={info,receipt_page:{path,...row}};}
   store("proof:state",state);await CP(stage+"-"+attempt);return {stage,verified:true};
  }
  require(stage==="chunks","known proof read stage");const f=config.files.find(x=>x.id===id);require(!!f&&!!state.before[id],"file-info precondition");
  const total=Math.ceil(f.bytes/config.chunk_bytes);let pairs=0;
  while(state.next[id]<total&&pairs<maximumPairs){
   const first=state.next[id],indices=[first,first+1].filter(x=>x<total),attemptKey=id+":"+first,attempt=(state.attempts[attemptKey]||0)+1;state.attempts[attemptKey]=attempt;store("proof:state",state);
   const records=await capture(indices.map(i=>({id,chunk_index:i,args:{host:config.host,path:f.path,offset:i*config.chunk_bytes,limit:config.chunk_bytes,expected_version:state.before[id].info.version}})),tools.mcp__codex_apps__h_binary_read);
   const path="receipts/"+id+"_CHUNKS_"+String(first+1).padStart(3,"0")+"_TO_"+String(indices[indices.length-1]+1).padStart(3,"0")+".attempt_"+attempt+".json",row=await F(path,E({schema:"r54.c8fd.compressed-proof.original-binary-MCP.v1",id,first_chunk_index:first,attempt,records}));
   const verified=records.map(record=>{require(!!record.result,"H tool exception retained");const n=P(record.result),bytes=D(n.data_base64),offset=record.args.offset,pin=B.pin(bytes);require(n.offset===offset&&n.next_offset===offset+bytes.length&&bytes.length===Math.min(config.chunk_bytes,f.bytes-offset)&&n.size===f.bytes&&n.path===f.path&&n.version===state.before[id].info.version&&n.eof===(n.next_offset===n.size),"whole original compressed chunk interval");require(pin.sha256===n.chunk_sha256,"whole compressed chunk SHA256");return {id,chunk_index:record.chunk_index,offset,bytes:pin.bytes,sha256:pin.sha256,version:n.version,original_receipt_page:{path,...row},record_index:record.chunk_index-first};});
   const coverage=load("proof:coverage")||[];coverage.push(...verified);store("proof:coverage",coverage);state.next[id]=indices[indices.length-1]+1;store("proof:state",state);pairs++;
  }
  await CP(id+"-chunks-"+state.next[id]);return {stage,id,completed:state.next[id],total};
 }catch(error){store("proof:last_error",String(error));store("proof:state",state);await CP("error-"+stage+"-"+(id||"both")+"-"+(state.next[id]||0));throw error;}
}
