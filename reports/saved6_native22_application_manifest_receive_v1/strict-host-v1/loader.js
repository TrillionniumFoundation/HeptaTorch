async function loadSaved6ManifestHostSources(packet,fetchWholeBlob,U){
 "use strict";const identity=typeof U==="function"?U:U.identity;
 const rows=[...packet.complete_profile.source_files,...packet.complete_profile.primitives,
  {path:"primitives/identity.js",...packet.identity_provider}];
 const sources=Object.create(null),receipts=[];
 for(const row of rows){
  if(typeof row.blob_sha!=="string"||!/^[0-9a-f]{40}$/.test(row.blob_sha))throw Error("exact immutable source blob locator");
  const raw=await fetchWholeBlob(row.blob_sha),pin=identity(raw);
  if(typeof raw!=="string"||pin.bytes!==row.bytes||pin.sha256!==row.sha256)throw Error("whole fixed host source mismatch: "+row.path);
  sources[row.path]=raw;receipts.push({path:row.path,blob_sha:row.blob_sha,identity:pin});
 }
 return {complete_sources:sources,complete_source_receipt:receipts};
}
