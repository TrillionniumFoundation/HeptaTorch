async function loadSaved6ManifestActualReady(ready,fetchWholeBlob,U){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("Saved6 ready loader: "+m);},cache=new Map(),reads=[];
 async function get(row){
  need(row&&/^[0-9a-f]{40}$/.test(row.blob_sha),"exact immutable full input locator");
  let raw=cache.get(row.blob_sha);if(raw===undefined){raw=await fetchWholeBlob(row.blob_sha);need(typeof raw==="string","whole immutable input text");cache.set(row.blob_sha,raw);}
  const p=U.identity(raw);need(p.bytes===row.bytes&&p.sha256===row.sha256,"whole input bytes/SHA "+(row.path||row.blob_sha));reads.push({blob_sha:row.blob_sha,identity:p});return raw;
 }
 const packet=JSON.parse(await get(ready.host_source_package)),sources=Object.create(null);
 for(const row of [...packet.complete_profile.source_files,...packet.complete_profile.primitives,{path:"primitives/identity.js",...packet.identity_provider}])sources[row.path]=await get(row);
 const official=Object.create(null);for(const role of ["run","jobs","artifacts"]){const row=ready.official_json[role],raw=await get(row);official[role]={raw,identity:{bytes:row.bytes,sha256:row.sha256}};}
 const index=JSON.parse(await get(ready.complete_log_index));let log="",at=0;
 for(let i=0;i<index.parts.length;i++){const row=index.parts[i];need(row.ordinal===i&&row.offset===at,"all original log parts in exact byte order");const raw=await get(row);log+=raw;at+=row.bytes;}
 const whole=U.identity(log);need(whole.bytes===index.whole_log.bytes&&whole.sha256===index.whole_log.sha256&&at===whole.bytes,"entire original log EOF and identity");
 official.log={raw:log,identity:whole};
 const custody=JSON.parse(await get(ready.complete_custody));
 const receiptRaw=await get(ready.complete_host_receipt);
 need(U.identity(receiptRaw).bytes===custody.complete_host_receipt.identity.bytes&&U.identity(receiptRaw).sha256===custody.complete_host_receipt.identity.sha256,"expected complete actual receipt cross-bound");
 return {input:{host_packet:packet,complete_sources:sources,complete_official_inputs:official,complete_custody:custody},complete_reads:reads,expected_complete_receipt_raw:receiptRaw};
}
