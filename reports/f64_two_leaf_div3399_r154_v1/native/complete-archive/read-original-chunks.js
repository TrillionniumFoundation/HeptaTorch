(async function readDiv48ArchiveBatch(limit=4){
function u(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent||JSON.parse(r.content.find(x=>x.type==="text").text);}
const B=eval(load("byte_helper"))(),info=load("f64div_r154_archive_info");
const done=load("f64div_r154_archive_completed")||[],count=Math.ceil(info.size/65536);
const ids=Array.from({length:count},(_,i)=>i).filter(i=>!done.includes(i)).slice(0,limit);
if(!ids.length)return {done:count,total:count};
const path="/data/heptatorch-ng6-div48-complete-transport-r154-v1/complete-runtime.tar.gz";
const responses=await Promise.allSettled(ids.map(i=>tools.mcp__codex_apps__h_binary_read({host:"desktop",path,offset:i*65536,limit:65536,expected_version:info.version})));
const valid=[],errors=load("f64div_r154_archive_read_errors")||[];
for(let k=0;k<ids.length;k++){
 const i=ids[k],n=String(i).padStart(3,"0"),r=responses[k];
 try{
  if(r.status!=="fulfilled")throw r.reason;
  const q=u(r.value),b=B.unbase64(q.data_base64),offset=i*65536,expected=Math.min(65536,info.size-offset);
  if(q.path!==path||q.version!==info.version||q.size!==info.size||q.offset!==offset||q.next_offset!==offset+b.length||b.length!==expected||B.sha256(b)!==q.chunk_sha256||q.eof!==(q.next_offset===info.size))throw Error("whole immutable chunk identity "+i);
  store("f64div_r154_archive_chunk_"+n,q);valid.push({i,n,q,raw:JSON.stringify(q,null,2)+"\n"});
 }catch(e){errors.push({part:i,error:String(e),response:r.status==="fulfilled"?r.value:null});}
}
store("f64div_r154_archive_read_errors",errors);
const frozen=await Promise.allSettled(valid.map(async row=>({...row,frozen:await eval(load("sub36_freeze_helper"))("f64div-r154-archive-chunk-"+row.n,row.raw)})));
const added=[];
for(let i=0;i<frozen.length;i++){
 const r=frozen[i];
 if(r.status==="fulfilled"){const a=r.value;store("f64div_r154_archive_chunk_"+a.n+"_frozen",a.frozen);added.push(a);}
 else errors.push({part:valid[i].i,error:"Git freeze: "+String(r.reason)});
}
store("f64div_r154_archive_read_errors",errors);
if(added.length){
 const root="/dev/shm/heptatorch-ng6-div48-archive-r154-v1/chunks";
 const patch="*** Begin Patch\n"+added.map(a=>"*** Add File: "+root+"/chunk-"+a.n+".json\n"+a.raw.slice(0,-1).split("\n").map(l=>"+"+l).join("\n")+"\n").join("")+"*** End Patch";
 await tools.apply_patch(patch);
 for(const a of added)if(!done.includes(a.i))done.push(a.i);
 done.sort((a,b)=>a-b);store("f64div_r154_archive_completed",done);
}
return {done:done.length,total:count,added:added.map(a=>a.i),errors:errors.length};
})
