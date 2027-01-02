async function transferHOriginalIntervals(limit){
 const C=eval(load("source:codec:raw")),up=eval("("+load("source:upload")+")"),info=load("rel8ci:HcontinuationInfo");
 const rows=load("rel8ci:zipAllCompleted")||load("rel8ci:zipParts"),by=new Map(rows.map(x=>[x.index,x]));
 const missing=Array.from({length:543},(_,i)=>i).filter(i=>!by.has(i)).slice(0,limit);
 for(let base=0;base<missing.length;base+=2){
  const ids=missing.slice(base,base+2);
  const read=await Promise.allSettled(ids.map(async i=>{
   const offset=i*196608,want=Math.min(196608,106689933-offset),out=new Uint8Array(want),responses=[],pages=[];let used=0;
   while(used<want){
    const r=await tools.mcp__codex_apps__h_binary_read({host:"ai395",path:info.path,offset:offset+used,limit:Math.min(65536,want-used),expected_version:info.version});
    if(r.isError)throw Error("H original interval "+i+": "+JSON.stringify(r));
    const raw=r.content.find(x=>x.type==="text").text,j=JSON.parse(raw),b=C.b64(j.data_base64);
    if(j.path!==info.path||j.version!==info.version||j.size!==106689933||j.offset!==offset+used||j.next_offset!==offset+used+b.length||b.length!==Math.min(65536,want-used)||C.sha256(b)!==j.chunk_sha256||j.eof!==(j.next_offset===106689933))throw Error("whole immutable H page "+i);
    out.set(b,used);used+=b.length;responses.push(raw);pages.push({offset:j.offset,bytes:b.length,sha256:j.chunk_sha256,raw:C.pin(C.bytes(raw))});
   }
   const value={schema:"heptatorch.rel8-ci53261004416.original-ZIP-H-pages.v2",run_id:53261004416,artifact_id:18450713747,archive:{bytes:106689933,sha256:info.sha256},part_index:i,part_count:543,offset,chunk:C.pin(out),source_file_info:load("rel8ci:HcontinuationInfoPin"),source_host:"ai395",source_path:info.path,source_immutable_version:info.version,pages,original_h_binary_read_responses:responses,EOF:offset+want===106689933};
   return {i,value,raw:JSON.stringify(value)+"\n"};
  }));
  const saved=await Promise.allSettled(read.map(async q=>{
   if(q.status!=="fulfilled")throw q.reason;const {i,value,raw}=q.value,p=await up(raw);
   const row={path:"zip-transport/parts/part"+String(i).padStart(4,"0")+".json",...p,index:i,offset:value.offset,chunk:value.chunk,EOF:value.EOF,transport_variant:"original_H_page_responses.v2",source_file_info:value.source_file_info,source_immutable_version:value.source_immutable_version};
   store("rel8ci:zipPartCreated:"+i,row);return row;
  }));
  for(let i=0;i<saved.length;i++){if(saved[i].status!=="fulfilled"){store("rel8ci:HcontinuationFailure",{index:ids[i],error:String(saved[i].reason)});throw saved[i].reason;}by.set(saved[i].value.index,saved[i].value);}
  store("rel8ci:zipAllCompleted",[...by.values()].sort((a,b)=>a.index-b.index));
  notify({parts:by.size,total:543,completed_indices:ids});
  if((base+2)%8===0||base+2>=missing.length){
   const progress={schema:"heptatorch.rel8-original-ZIP.transport-progress.v1",run_id:53261004416,artifact_id:18450713747,archive:{bytes:106689933,sha256:info.sha256,git_blob_sha:"622728b3e4c70b29787daab3ae1c5cefe936023a"},parts:load("rel8ci:zipAllCompleted"),part_count:543,full_join_complete:false};
   const pp=await up(JSON.stringify(progress,null,2)+"\n");store("rel8ci:zipProgressPin",pp);notify({progress:pp,parts:by.size});
  }
 }
 const done=load("rel8ci:zipAllCompleted");
 return {parts:done.length,total:543,original_bytes_frozen:done.reduce((s,x)=>s+x.chunk.bytes,0),new_H_intervals:missing.length};
}