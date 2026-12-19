async function replayMain3884StepWordApplicationSources(packet,readBlobRawString,onProgress){
 if(packet.schema!=="heptatorch.main3884.step32.complete-source-replay-packet.v1"||typeof readBlobRawString!=="function")throw Error("exact source packet and whole immutable text reader required");
 const identityRaw=await readBlobRawString(packet.identity.blob_sha);
 if(typeof identityRaw!=="string")throw Error("identity reader must return complete raw string");
 const U=new Function(identityRaw)(),id=x=>U.identity(x),json=x=>JSON.stringify(x,null,2)+"\n";
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("3884 final source replay: "+m);};
 need(eq(id(identityRaw),{bytes:packet.identity.bytes,sha256:packet.identity.sha256}),"complete identity implementation");
 const cache=new Map([[packet.identity.blob_sha,identityRaw]]),receipts=new Map();
 receipts.set(packet.identity.blob_sha,{blob_sha:packet.identity.blob_sha,...id(identityRaw)});
 const expectPin=p=>({bytes:p.bytes,sha256:p.sha256});
 async function read(p){
  need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable input locator");
  let raw=cache.get(p.blob_sha);
  if(raw===undefined){raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string","reader returns whole text");cache.set(p.blob_sha,raw);}
  need(eq(id(raw),expectPin(p)),"whole immutable bytes "+(p.path||p.name||p.blob_sha));
  receipts.set(p.blob_sha,{blob_sha:p.blob_sha,...expectPin(p)});return raw;
 }
 const progress=async(stage,details)=>{if(onProgress)await onProgress({stage,...details});};
 const production=JSON.parse(await read(packet.production_roster));
 need(production.length===46&&new Set(production.map(x=>x.path)).size===46,"complete unique final production");
 const productionText={};
 for(let i=0;i<production.length;i+=8){
  const batch=production.slice(i,i+8);
  const results=await Promise.allSettled(batch.map(async p=>({path:p.path,raw:await read(p)})));
  for(const r of results){if(r.status!=="fulfilled")throw r.reason;productionText[r.value.path]=r.value.raw;}
 }
 await progress("complete46-production-bytes",{files:46});
 const historical=JSON.parse(await read(packet.historical_source_readback));
 need(historical.publication===packet.historical_publication&&historical.unique_blobs===100&&historical.path_count===135&&historical.complete_rows.length===100,"entire historical source index");
 const historicalByPath={};
 for(let i=0;i<historical.complete_rows.length;i+=8){
  const batch=historical.complete_rows.slice(i,i+8);
  const results=await Promise.allSettled(batch.map(async p=>({p,raw:await read(p)})));
  for(const r of results){
   if(r.status!=="fulfilled")throw r.reason;
   for(const path of r.value.p.paths){need(!(path in historicalByPath),"unique historical path");historicalByPath[path]=r.value.raw;}
  }
 }
 need(Object.keys(historicalByPath).length===135,"all historical source and encoded transport files");
 await progress("complete135-historical-source-bytes",{unique_blobs:100,paths:135,archives_decoded:false});
 const stages={};
 for(const key of ["core","publication","workflow"]){
  const spec=packet.programs[key],source=await read(spec.source),inputRaw=await read(spec.input),expectedRaw=await read(spec.expected);
  const input=JSON.parse(inputRaw),execute=new Function(source+"\nreturn "+spec.entry+";")();
  const result=execute(input,U),actual=json(result);
  need(actual===expectedRaw,"complete "+key+" generator output byte equality");
  stages[key]={input,result,output:id(actual),program:id(source)};
  await progress("complete-"+key+"-source-replay",{output:id(actual),Python_executed:false});
 }
 need(json(stages.publication.input.core)===json(stages.core.result),"publication consumes exact full core output");
 need(json(stages.workflow.input.application)===json(stages.publication.result),"workflow consumes exact full application output");
 const pub=stages.publication.result,native=JSON.parse(pub.complete_native_contract_derivation.complete_after),ns=native.namespace;
 const expectedFiles={...Object.fromEntries(Object.entries(stages.publication.input.native_controller.files).map(([name,raw])=>[ns+"/"+name,raw])),
  ...Object.fromEntries(Object.entries(pub.files).map(([name,raw])=>[pub.namespace+"/"+name,raw]))};
 expectedFiles[pub.complete_native_contract_derivation.path]=pub.complete_native_contract_derivation.complete_after;
 expectedFiles[stages.workflow.result.workflow_path]=stages.workflow.result.complete_current_workflow;
 need(Object.keys(expectedFiles).length===46,"all generated final production");
 for(const p of production)need(expectedFiles[p.path]===productionText[p.path],"complete generated/frozen production "+p.path);
 const roots=stages.core.input.history.roots;
 const selected=[
  roots.f32step16.reference+"/reassemble.py",roots.f32step16.reference+"/verify.py",
  roots.f64step16.reference+"/restore.py",roots.f64step16.reference+"/collect-complete-originals.py"];
 for(const profile of ["f32step16","f64step16"])for(const name of ["public_wire.py","reader.py","compare_component.py"])selected.push(roots[profile].package+"/"+name);
 const historical_sources=Object.fromEntries(selected.map(path=>{need(typeof historicalByPath[path]==="string","complete source interface original "+path);return[path,historicalByPath[path]];}));
 const workflowRepair=JSON.parse(await read(packet.workflow_draft_repair)),reviewerRepair=JSON.parse(await read(packet.reviewer_draft_repair));
 need(workflowRepair.complete_after===await read(packet.programs.workflow.source),"fixed workflow generator equals preserved correction");
 need(workflowRepair.complete_after.replace(workflowRepair.after,workflowRepair.before)===workflowRepair.complete_before,"whole workflow generator correction inverse");
 const reviewSource=await read(packet.programs.review.source);
 need(reviewerRepair.complete_after===reviewSource&&reviewerRepair.complete_after.replace(reviewerRepair.after,reviewerRepair.before)===reviewerRepair.complete_before,"whole reviewer correction inverse");
 const reviewInput={schema:"heptatorch.main3884.step32.final-source-review-input.v1",
  core_input:stages.core.input,core_result:stages.core.result,
  publication_input:stages.publication.input,publication_result:stages.publication.result,
  workflow_input:stages.workflow.input,workflow_result:stages.workflow.result,
  historical_readback:historical,historical_sources,
  original_reference_sources:{f32_reassemble:historical_sources[selected[0]],f32_verify:historical_sources[selected[1]],f64_restore:historical_sources[selected[2]],f64_collector:historical_sources[selected[3]]},
  production_roster:production,workflow_repair:workflowRepair};
 const report=new Function(reviewSource+"\nreturn "+packet.programs.review.entry+";")()(reviewInput,U),reportRaw=json(report);
 need(reportRaw===await read(packet.programs.review.expected)&&report.check_count===991,"entire finite991 source review output");
 const parentReady=JSON.parse(await read(packet.native_parent_preparation.ready));
 const parentPacket=JSON.parse(await read(packet.native_parent_preparation.packet));
 const parentReplayRaw=await read(packet.native_parent_preparation.fresh_replay);
 need(parentReady.source_checks===583&&parentReady.production_files===19&&parentReady.workflow_steps===15,"exact preserved native-only parent preparation");
 need(packet.native_parent_preparation.executed_in_this_application_replay===false,"prior native source controls not rerun as new application controls");
 await progress("complete991-finite-source-review",{checks:991,result:id(reportRaw),actual_native_image:null});
 const all=[...receipts.values()].sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha));
 return{schema:"heptatorch.main3884.step32.complete-final-source-replay.v1",status:"PASS_COMPLETE_FINAL46_SOURCE_REPLAY_ONLY",
  complete_source:pub.contract.source,Owner_source:pub.contract.Owner_source,
  complete_program_outputs:Object.fromEntries(Object.entries(stages).map(([k,v])=>[k,{program:v.program,result:v.output,complete_byte_equal:true}])),
  complete_source_review:report,complete_source_review_identity:id(reportRaw),source_checks:991,
  complete_production_files:production,production_files:46,workflow_steps:18,current_workflow_pins:228,historical_workflow_pins:135,
  complete_immutable_inputs:all,unique_immutable_blobs:all.length,complete_immutable_bytes:all.reduce((s,x)=>s+x.bytes,0),
  preserved_native_parent:{ready:packet.native_parent_preparation.ready,packet:packet.native_parent_preparation.packet,
   complete_prior_replay:packet.native_parent_preparation.fresh_replay,prior_replay_identity:id(parentReplayRaw),
   original_source_checks:583,reexecuted_here:false},
  complete_reference_originals_materialized:false,complete_reference_archives_decoded:false,
  actual_application_counts:null,actual_native_image:null,Python_executed:false,native_executed:false,Torch_executed:false,
  workflow_dispatched:false,qualification:"SOURCE_ONLY_NEW3884_DOUBLE_COLD_AND_ORIGINAL_STEP16X2_RUNTIME_PENDING"};
}