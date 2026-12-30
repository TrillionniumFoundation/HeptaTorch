async function(path,key,expected=null,maxBytes=4194304){
 const B=eval("("+load("byteTools")+")")(),E=eval("("+load("pythonStyleJSON")+")"),N=eval("("+load("hnorm")+")"),D=eval("("+load("decodeBase64")+")"),U=eval("("+load("decodeStrictUTF8")+")"),up=eval("("+load("gitUploadVerified")+")");
 const receipts=[];
 async function call(tool,args,suffix){
  const response=await tools[tool](args),raw={tool,arguments:args,original_response:response};
  store(key+"_"+suffix+"_receipt",raw);
  const row=await up(E(raw),key+"_"+suffix+"_raw");receipts.push({stage:suffix,...row});store(key+"_receipts",receipts);
  const data=N(response);if(response.isError||data.error_code)throw Error(key+" "+suffix+" original tool rejection");
  if(suffix.startsWith("page_")&&(data.eof||Number(suffix.slice(5))%4===3)){
   const checkpoint={schema:"complete-h-binary-read-progress.v1",path,initial_file_info:load(key+"_info"),next_offset:data.next_offset,eof:data.eof,original_receipts:receipts};
   const saved=await up(E(checkpoint),key+"_progress_"+data.next_offset);store(key+"_last_checkpoint",saved);notify({file:key,offset:data.next_offset,total:data.size,checkpoint:saved});
  }
  return data;
 }
 const before=await call("mcp__codex_apps__h_file_info",{host:"ai395",path},"before");store(key+"_info",before);
 if(before.path!==path||!Number.isSafeInteger(before.size)||before.size<0||before.size>maxBytes)throw Error(key+" whole size");
 if(expected&&(before.size!==expected.bytes||before.sha256!==expected.sha256))throw Error(key+" expected identity");
 const bytes=new Uint8Array(before.size);let off=0,index=0;
 do{
  const x=await call("mcp__codex_apps__h_binary_read",{host:"ai395",path,offset:off,limit:65536,expected_version:before.version},"page_"+index++);
  const b=D(x.data_base64);
  if(x.path!==path||x.version!==before.version||x.size!==before.size||x.offset!==off||x.next_offset!==off+b.length||B.sha256(b)!==x.chunk_sha256||x.eof!==(off+b.length===before.size))throw Error(key+" exact chunk "+off);
  bytes.set(b,off);off=x.next_offset;if(x.eof)break;if(!b.length)throw Error(key+" no progress");
 }while(true);
 if(off!==before.size||B.sha256(bytes)!==before.sha256)throw Error(key+" whole SHA");
 const raw=U(bytes);store(key+"_text",raw);
 const file=await up(raw,key+"_blob");
 const after=await call("mcp__codex_apps__h_file_info",{host:"ai395",path},"after");
 if(E(after)!==E(before))throw Error(key+" changed terminal file");
 const result={path,...file,version:before.version,before,after,receipts};store(key+"_result",result);
 return result;
}
