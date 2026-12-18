async function readTail(limit) {
 const B=eval("("+load("r157_byte_tools_source")+")")(),p=load("r157_tail_plan");
 if(!load("r157_tail_frozen")||!p||p.first_part!==175||p.last_part!==349||p.parts!==175)throw Error("fixed explicit tail scope required");
 const unbox=r=>{if(r.isError)throw Error("original tool returned error");return r.structuredContent||JSON.parse(r.content.find(x=>x.type==="text").text);};
 const prefix="r157_tail_";
 for(let step=0;step<limit;step++){
  const rows=load(prefix+"rows")||[],errors=load(prefix+"errors")||[];
  if(rows.length===p.parts)return {complete:true,parts:rows.length,errors:errors.length};
  if(rows.some((r,j)=>r.part!==p.first_part+j||r.offset!==r.part*p.chunk_bytes))throw Error("exact nonoverlapping suffix prefix");
  const part=p.first_part+rows.length,offset=part*p.chunk_bytes,want=Math.min(p.chunk_bytes,p.size-offset);
  let pending=load(prefix+"pending");
  if(pending&&pending.part!==part)throw Error("pending identity mismatch");
  if(!pending){
   const attempts=load(prefix+"attempts")||{},attempt=attempts[part]||0;
   attempts[part]=attempt+1;store(prefix+"attempts",attempts);
   const request={host:p.host,path:p.path,offset,limit:p.chunk_bytes,expected_version:p.version};
   const response=await tools.mcp__codex_apps__h_binary_read(request);
   const raw=JSON.stringify(response,null,2)+"\n",name="part-"+String(part).padStart(4,"0")+"-attempt-"+String(attempt).padStart(3,"0")+".json";
   pending={part,attempt,offset,want,request,name,raw,response,pin:B.pin(raw)};
   store(prefix+"pending",pending);store(prefix+"original_response:"+name,response);
  }
  if(!pending.local_saved){
   const path=p.local_root+"/responses/"+pending.name,body=pending.raw.slice(0,-1);
   const saved=await tools.apply_patch("*** Begin Patch\n*** Add File: "+path+"\n"+body.split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch");
   store(prefix+"local_write:"+pending.name,saved);pending.local_path=path;pending.local_saved=true;store(prefix+"pending",pending);
  }
  if(!pending.blob){
   const r=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:pending.raw});
   store(prefix+"post:"+pending.name,r);pending.blob=r.structuredContent?.sha;if(!pending.blob)throw Error("Git POST pending response");
   store(prefix+"pending",pending);
  }
  const g=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pending.blob});
  store(prefix+"get:"+pending.name,g);if(g.structuredContent?.content!==pending.raw)throw Error("whole original response readback");
  const rawPin={blob:pending.blob,...pending.pin,path:pending.local_path};
  let q,a;
  try{
   q=unbox(pending.response);a=B.unb64(q.data_base64);
   if(q.path!==p.path||q.size!==p.size||q.version!==p.version||q.offset!==offset||q.next_offset!==offset+want||a.length!==want||q.eof!==(offset+want===p.size)||B.sha256(a)!==q.chunk_sha256)throw Error("complete fixed range/version/size/SHA/EOF mismatch");
  }catch(e){
   errors.push({part,attempt:pending.attempt,offset,request:pending.request,response:rawPin,error:String(e)});
   store(prefix+"errors",errors);store(prefix+"pending",null);
   notify({tail_read_error_preserved:true,part,attempt:pending.attempt,response_blob:pending.blob,completed:rows.length});
   return {complete:false,parts:rows.length,errors:errors.length,error_part:part};
  }
  rows.push({part,offset,bytes:want,next_offset:q.next_offset,chunk_sha256:q.chunk_sha256,eof:q.eof,version:q.version,attempt:pending.attempt,response:rawPin});
  store(prefix+"rows",rows);store(prefix+"pending",null);
  notify({tail_part:part,completed:rows.length,total:p.parts,chunk_bytes:want,response_blob:pending.blob});
 }
 return {complete:false,parts:(load(prefix+"rows")||[]).length,errors:(load(prefix+"errors")||[]).length};
}
