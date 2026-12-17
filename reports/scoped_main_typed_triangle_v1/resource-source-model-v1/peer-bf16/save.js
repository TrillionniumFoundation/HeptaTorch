async function saveCompleteResourceReport(raw,metadata,environment){
 const {identity,createBlob,fetchBlob,store,notify}=environment;
 if(/[^\x00-\x7f]/.test(raw))throw Error("resource report must preserve complete ASCII JSON through exact part byte offsets");
 const key=metadata.recipe_index+"-"+metadata.address_limit;
 store("RES12.pending_raw."+key,raw);
 const whole=identity(raw),parts=[],limit=2800000;
 for(let offset=0,index=0;offset<raw.length;offset+=limit,index++){
  const body=raw.slice(offset,Math.min(offset+limit,raw.length)),fact=identity(body);
  const blob=await createBlob(body);
  const read=await fetchBlob(blob);
  if(read!==body||identity(read).sha256!==fact.sha256)throw Error("complete resource part readback "+index);
  parts.push({index,offset,end:offset+body.length,blob,...fact,complete_remote_readback:true});
  store("RES12.partial_manifest."+key,{whole,metadata,parts});
  notify({scope:"complete resource model evidence saved",recipe_index:metadata.recipe_index,address_limit:metadata.address_limit,part:index,bytes:fact.bytes});
 }
 if(parts.reduce((s,r)=>s+r.bytes,0)!==whole.bytes)throw Error("complete source report EOF");
 const manifest={schema:"heptatorch.resource-source-model.complete-report-parts.v1",scope:"Complete unchanged source interpreter result; no native, actual RLIMIT or Torch qualification.",encoding:"ASCII/UTF-8 identical",join:"Concatenate all parts in index order without separators or truncation.",whole,parts,...metadata};
 const text=JSON.stringify(manifest,null,2)+"\n",blob=await createBlob(text),back=await fetchBlob(blob);
 if(back!==text)throw Error("complete resource manifest readback");
 const result={blob,...identity(text),whole,parts,recipe_index:metadata.recipe_index,address_limit:metadata.address_limit,source_model_status:metadata.source_model_status};
 store("RES12.completed."+key,result);store("RES12.manifest_raw."+key,text);store("RES12.pending_raw."+key,null);
 return result;
}
