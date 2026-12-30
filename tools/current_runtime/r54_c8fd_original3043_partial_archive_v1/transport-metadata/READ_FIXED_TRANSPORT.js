async function readFixedFailedNativeTransport(indices) {
  const B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),C=eval("("+load("encodeBase64")+")"),N=eval("("+load("hnorm")+")"),up=eval("("+load("gitUploadVerified")+")"),E=eval("("+load("pythonStyleJSON")+")");
  const path="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-matching-timeout-complete-archive-v1/PAYLOAD_TRANSPORT.json",size=1043567,version="66306:102706398:1043567:1798612892544292431:1798612892544292431";
  const progress=load("failed_native_transport_progress");
  if(!Array.isArray(indices)||indices.length<1||indices.length>2||new Set(indices).size!==indices.length||indices.some(i=>!Number.isInteger(i)||i<0||i>15||progress.complete_chunks.includes(i)))throw Error("one or two new fixed metadata chunks only");
  const settled=await Promise.allSettled(indices.map(async i=>{
    const r=await tools.mcp__codex_apps__h_binary_read({host:"ai395",path,offset:i*65536,limit:65536,expected_version:version});
    store("failed_native_transport_chunk_"+i+"_response",r);
    return {i,r};
  }));
  const errors=[],rows=[];
  for(let k=0;k<settled.length;k++){
    const result=settled[k],i=indices[k];
    if(result.status!=="fulfilled"){errors.push({index:i,error:String(result.reason)});continue;}
    const r=result.value.r;
    if(!r||r.content?.length!==1||r.content[0].type!=="text"){errors.push({index:i,error:"not one original MCP text block"});continue;}
    const receipt=await up(r.content[0].text,"failed_native_transport_chunk_"+i+"_raw");
    store("failed_native_transport_chunk_"+i+"_row",receipt);
    try{
      const q=N(r),b=D(q.data_base64),expectedLength=Math.min(65536,size-i*65536);
      if(r.isError||q.path!==path||q.version!==version||q.size!==size||q.offset!==i*65536||q.next_offset!==q.offset+b.length||b.length!==expectedLength||B.sha256(b)!==q.chunk_sha256||q.eof!==(i===15)||C(b)!==q.data_base64)throw Error("fixed chunk identity, whole base64, offset, SHA or EOF");
      store("failed_native_transport_chunk_"+i,q);
      progress.complete_chunks.push(i);progress.raw_rows.push({index:i,...receipt});rows.push({index:i,...receipt});
    }catch(error){errors.push({index:i,error:String(error),original_MCP:receipt});}
  }
  progress.complete_chunks.sort((a,b)=>a-b);progress.raw_rows.sort((a,b)=>a.index-b.index);
  progress.path=path;progress.bytes=size;progress.sha256="4f4a91936f8483eecb01c12993da595d41c7aa91abd81df86418c7e83b66820e";progress.version=version;
  progress.previous_checkpoint=load("failed_native_transport_latest_checkpoint")||null;progress.last_batch_errors=errors;
  const raw=E(progress),row=await up(raw,"failed_native_transport_checkpoint_"+progress.complete_chunks.length);
  store("failed_native_transport_latest_checkpoint",row);store("failed_native_transport_progress",progress);
  return {complete_chunks:progress.complete_chunks.length,rows,checkpoint:row,errors};
}