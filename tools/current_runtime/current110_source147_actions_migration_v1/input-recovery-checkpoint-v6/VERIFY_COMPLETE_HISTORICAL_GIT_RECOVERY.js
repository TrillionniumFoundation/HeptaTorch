function(codec,sha256,sha1,specRaw,knownRaw,inputs){
 const need=codec.need;
 function pin(raw){const b=codec.bytes(raw),p=sha256(b),h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return{...p,git_blob_sha:sha1(v)};}
 const sp=pin(specRaw);need(sp.bytes===1175961&&sp.sha256==="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"&&sp.git_blob_sha==="09be5082637612411e6461d6d2c94d5802f18652","complete original v14 spec");
 const kp=pin(knownRaw);need(kp.bytes===48303&&kp.sha256==="b903f44a9fe84cf34cb96e3b9d1dc7aa82c8c90180ee35e401883cddbe4298f0","complete prior690 set");
 const spec=JSON.parse(specRaw),prior=JSON.parse(knownRaw),targets=new Map(),known=new Set(prior);
 need(prior.length===690&&known.size===690&&spec.fixed_inputs.length===2564,"original fixed/prior populations");
 for(const r of spec.fixed_inputs){need(typeof r.path==="string"&&Number.isSafeInteger(r.bytes)&&r.bytes>=0&&/^[0-9a-f]{64}$/.test(r.sha256),"fixed body row");const old=targets.get(r.sha256);if(old){need(old.bytes===r.bytes,"one whole fixed body");old.paths.push(r.path);}else targets.set(r.sha256,{bytes:r.bytes,sha256:r.sha256,paths:[r.path]});}
 need(targets.size===1215&&[...targets.values()].reduce((n,x)=>n+x.bytes,0)===429365878&&[...known].every(h=>targets.has(h)),"complete1215 and prior690 identities");
 const reads=[],matches=[],seen=new Set();let total=0;
 for(const row of inputs){
  need(typeof row.raw==="string"&&!seen.has(row.git_blob_sha)&&row.paths.length>0,"complete unique immutable Git donor");seen.add(row.git_blob_sha);
  const p=pin(row.raw);need(p.git_blob_sha===row.git_blob_sha&&p.bytes===row.bytes,"complete Git donor identity");total+=p.bytes;
  const input={...p,repository_paths:row.paths,whole_Git_readback_verified:true};reads.push(input);const target=targets.get(p.sha256);
  if(target&&target.bytes===p.bytes&&!known.has(p.sha256)){matches.push({target,donor:input,operation:"complete original UTF8 blob bytes copied without JSON reserialization"});known.add(p.sha256);}
 }
 need(reads.length===82&&total===7652803,"complete two current history candidate batches with unique Git bodies");
 need(matches.length===40&&matches.reduce((n,x)=>n+x.target.bytes,0)===3738468,"actual complete40 original bodies");
 const missing=[...targets.values()].filter(x=>!known.has(x.sha256));need(known.size===730&&missing.length===485,"full resulting input census");
 return{schema:"heptatorch.source147.complete-historical-Git-original-byte-recovery.v1",status:"PASS_EXACT_ORIGINAL_BYTES",surface:"functions V8; complete Git fetch text",spec:sp,prior_known:kp,read_count:reads.length,read_bytes:total,reads,matches,new_unique_bodies:matches.length,new_unique_bytes:3738468,current:{recovered:known.size,recovered_bytes:[...targets.values()].filter(x=>known.has(x.sha256)).reduce((n,x)=>n+x.bytes,0),missing:missing.length,missing_bytes:missing.reduce((n,x)=>n+x.bytes,0),missing_paths:missing.reduce((n,x)=>n+x.paths.length,0)},complete_target_population:1215,complete_logical_paths:2564,original_raw_integer_lexemes_preserved:true,JSON_numeric_objects_reserialized:false,SOURCE_executed:false,models_executed:false,native_executed:false,H_workload_started:false,Python_resource_gate_executed:false,historical_entities_recreated:false,full_SOURCE_admission:false,original32_admission:false};
}
