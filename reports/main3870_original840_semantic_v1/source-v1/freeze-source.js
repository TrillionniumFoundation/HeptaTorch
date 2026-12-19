async function freezeWide840NewSource(name,raw,U,Git,tools,load,store){
 const key="w840s:freeze:"+name,pin={blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)},old=load(key);
 if(old){if(old.raw!==raw||old.pin.blob_sha!==pin.blob_sha)throw Error("different immutable beforeimage "+name);if(old.state==="COMPLETE_REMOTE_READBACK")return pin;throw Error("unknown prior source IO needs readonly resolution "+name);}
 const row={raw,pin,state:"CAPTURED_BEFORE_CREATE"};store(key,row);
 async function bounded(p,label){return await Promise.race([p,new Promise((_,reject)=>setTimeout(()=>reject(Error("unknown IO after45s "+label)),45000))]);}
 try{
  row.state="CREATE_PENDING";store(key,row);
  const made=await bounded(tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"}),"create "+name);
  row.create_response=made;store(key,row);if(made?.structuredContent?.sha!==pin.blob_sha)throw Error("exact expected Git blob not returned "+name);
  row.state="REMOTE_READBACK_PENDING";store(key,row);
  const back=await bounded(tools.mcp__codex_apps__github_fetch({url:"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+pin.blob_sha}),"readback "+name);
  const got=back?.structuredContent?.content;
  if(typeof got!=="string"||got!==raw||U.identity(got).bytes!==pin.bytes||U.identity(got).sha256!==pin.sha256)throw Error("complete remote source readback differs "+name);
  row.state="COMPLETE_REMOTE_READBACK";row.remote_full_raw_equal=true;store(key,row);return pin;
 }catch(e){row.state="STOPPED_UNKNOWN_IO";row.error={name:e.name,message:e.message,stack:e.stack};store(key,row);throw e;}
}