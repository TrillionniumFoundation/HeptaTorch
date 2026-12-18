async function loadRetainedNativeReviewInputs(subject, readBlob, identity, suppliedByBlob) {
  const need=(ok,m)=>{if(!ok)throw Error("retained input receiver: "+m)};
  const cache=new Map(Object.entries(suppliedByBlob||{})),origin=new Map([...cache.keys()].map(k=>[k,"caller supplied complete bytes, rehashed here"])),receipts=[];
  const rows=[...subject.complete_parent_input_roster.map(r=>({...r,role:"parent"})),...subject.complete_production_roster.map(r=>({...r,role:"current"}))];
  const distinct=new Map();for(const row of rows){need(/^[0-9a-f]{40}$/.test(row.blob),"exact immutable Git blob");const old=distinct.get(row.blob);need(!old||old.bytes===row.bytes&&old.sha256===row.sha256,"one full identity per blob");distinct.set(row.blob,row);}
  const tasks=[...distinct.values()];
  for(let at=0;at<tasks.length;at+=4){
    const batch=tasks.slice(at,at+4);
    const results=await Promise.allSettled(batch.map(async row=>{
      if(!cache.has(row.blob)){const raw=await readBlob(row.blob);need(typeof raw==="string","full UTF8 Git blob return");cache.set(row.blob,raw);origin.set(row.blob,"fresh immutable Git blob read by supplied readBlob");}
      const raw=cache.get(row.blob),got=identity(raw);need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole input identity "+row.path);return row.blob;
    }));
    for(let i=0;i<results.length;i++)if(results[i].status!=="fulfilled")throw Error("complete input batch failed "+batch[i].path+": "+String(results[i].reason));
  }
  const parents={},current={};
  for(const row of rows){const raw=cache.get(row.blob);(row.role==="parent"?parents:current)[row.path]=raw;receipts.push({role:row.role,path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256,whole_bytes_hashed:true,origin:origin.get(row.blob)});}
  need(Object.keys(parents).length===25&&Object.keys(current).length===24,"complete25 old and24 current source populations");
  const input=current["tests/rankn_explicit_retain_native3424_v1/retained-source-input.json"],pin=identity(input);
  need(pin.bytes===subject.original_retained_input.bytes&&pin.sha256===subject.original_retained_input.sha256,"entire original retained input203392");
  return{completeParents:parents,completeCurrent:current,retainedInputRaw:input,complete_input_receipts:receipts,distinct_whole_blobs:distinct.size,Python_executed:false,native_executed:false,Torch_executed:false};
}