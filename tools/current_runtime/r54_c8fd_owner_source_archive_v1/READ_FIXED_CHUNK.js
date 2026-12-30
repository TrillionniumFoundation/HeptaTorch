async function readOwnerSourceChunk(index, offset) {
 const B=eval("("+load("byteTools")+")")(),normal=eval("("+load("hnorm")+")"),decode=eval("("+load("decodeBase64")+")");
 const need=(v,m)=>{if(!v)throw Error(m);};
 const planRaw=load("r54OwnerTransportFixedPlan"),q=JSON.parse(planRaw),item=q.artifacts[index];
 need(Number.isSafeInteger(index)&&index>=0&&index<2&&item,"one of two fixed source relations");
 need(Number.isSafeInteger(offset)&&offset>=0&&offset<item.artifact.bytes&&offset%65536===0,"exact bounded chunk offset");
 const key="r54OwnerChunk:"+index+":"+offset,request={host:"ai395",path:item.artifact.path,offset,limit:65536,expected_version:item.expected_version};
 let saved=load(key);
 if(!saved){const response=await tools.mcp__codex_apps__h_binary_read(request);saved={offset,request,response};store(key,saved);}
 need(saved.response.isError!==true,"original binary tool error");
 need(JSON.stringify(saved.request)===JSON.stringify(request),"complete unchanged binary request");
 const x=normal(saved.response),part=decode(x.data_base64);
 need(x.path===item.artifact.path&&x.size===item.artifact.bytes&&x.version===item.expected_version&&x.offset===offset,"fixed file chunk location");
 need(part.length===Math.min(65536,item.artifact.bytes-offset)&&x.next_offset===offset+part.length&&B.sha256(part)===x.chunk_sha256,"full exact chunk bytes");
 need(x.eof===(x.next_offset===item.artifact.bytes),"exact file EOF");
 const summary={offset,bytes:part.length,next_offset:x.next_offset,eof:x.eof,chunk_sha256:x.chunk_sha256};
 store(key+":verified",summary);
 return summary;
}