async function readOriginal32FailureChunk(name,offset){
 const B=eval("("+load("byteTools")+")")(),normal=eval("("+load("hnorm")+")"),decode=eval("("+load("decodeBase64")+")"),E=eval("("+load("pythonStyleJSON")+")"),up=eval("("+load("gitUploadVerified")+")");
 const need=(v,m)=>{if(!v)throw Error(m);},plan=load("r54Original32FailureArchivePlan"),r=plan.files.find(x=>x.name===name);
 need(r&&Number.isSafeInteger(offset)&&offset>=0&&offset<Math.max(1,r.bytes)&&offset%65536===0,"fixed artifact bounded offset");
 const version=load("r54Original32FailureArchiveVersion:"+name),key="r54Original32FailureArchiveChunk:"+name+":"+offset;
 need(offset===0||typeof version==="string","version required after first chunk");
 let saved=load(key);
 if(!saved){
  const request={host:"ai395",path:plan.root+"/"+name,offset,limit:65536};if(version)request.expected_version=version;
  const response=await tools.mcp__codex_apps__h_binary_read(request);saved={request,response};store(key,saved);
 }
 need(saved.response.isError!==true,"original MCP error");
 const x=normal(saved.response),data=decode(x.data_base64);
 need(x.path===plan.root+"/"+name&&x.size===r.bytes&&x.offset===offset&&data.length===Math.min(65536,r.bytes-offset),"whole original chunk extent");
 need(x.next_offset===offset+data.length&&x.chunk_sha256===B.sha256(data)&&x.eof===(x.next_offset===r.bytes),"full original chunk checksum and EOF");
 if(version)need(x.version===version,"fixed complete file version");else store("r54Original32FailureArchiveVersion:"+name,x.version);
 const original={schema:"r54.c8fd.original32-failure-exact-read-chunk.v1",artifact:{path:x.path,bytes:r.bytes,sha256:r.sha256},version:x.version,offset,bytes:data.length,next_offset:x.next_offset,eof:x.eof,chunk_sha256:x.chunk_sha256,request:saved.request,original_MCP_response:saved.response};
 const recordRaw=E(original),record=await up(recordRaw,key+":Git");
 const result={name,version:x.version,offset,bytes:data.length,next_offset:x.next_offset,eof:x.eof,chunk_sha256:x.chunk_sha256,original_receipt:record};
 store(key+":verified",result);
 return result;
}
