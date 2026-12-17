async function run_and_save_resource_cases(planned) {
 const identity=new Function(load("fast"))().identity,run=new Function(load("resource12ArchiveCode")+";return "+load("resource12ModelDraft"))();
 const defs=JSON.parse(load("sourceModelDefs")),recipes=JSON.parse(load("resource12Recipes")),json=x=>JSON.stringify(x,(_,v)=>typeof v==="bigint"?String(v):v);
 const saved=[];
 for(const item of planned){
  const recipe=recipes[item.recipe],key=item.recipe+":"+item.limitMiB,started=Date.now();
  notify({source_case:recipe.id,address_limit_MiB:item.limitMiB,status:"STARTED_SOURCE_MODEL_NOT_NATIVE"});
  let result,failed=false;
  try{result=run(defs,load("resource12WordEngineCode"),load("resource12SessionCode"),recipe,identity,event=>{
   const {diagnostic_source_state_hex,...small}=event;notify({source_case:recipe.id,address_limit_MiB:item.limitMiB,...small});
  },{address_limit:item.limitMiB<<20});}
  catch(error){failed=true;result=error.source_report||{status:"MODEL_IMPLEMENTATION_FAILED",message:String(error.message),stack:String(error.stack)};}
  const raw=json(result),whole=identity(raw),parts=[];
  store((failed?"resource12Failure:":"resource12Case:")+key,raw);
  for(let offset=0;offset<raw.length;offset+=2800000){
   const content=raw.slice(offset,offset+2800000),made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content,encoding:"utf-8"});
   const blob=made.structuredContent?.sha;if(!blob)throw Error("case part create failed "+key);
   const back=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
   if(back.structuredContent?.content!==content)throw Error("case part full readback failed "+key+" "+offset);
   parts.push({index:parts.length,offset,blob,...identity(content),whole_remote_readback:true});
  }
  const manifest={schema:"heptatorch.complete-source-model-report-parts.v1",status:failed?"COMPLETE_FAILED_SOURCE_MODEL_RESULT_ONLY":"COMPLETE_SOURCE_RESULT_ONLY",recipe:recipe.id,recipe_index:recipe.index,address_limit:item.limitMiB<<20,whole,parts,implementation:load("resource12CurrentImplementationBlob"),source_model_scope:result.scope||{native_execution:false,actual_RLIMIT_observed:false},counts:result.counts,source_frames:(result.complete_requests_and_replies?.length||0)+Number(!!result.complete_original_initialization),allocation_prefixes:result.complete_resource_controls?.length||0,final_owner:result.complete_final_state||result.complete_committed_state,hosted_source_model_wall_ms:Date.now()-started,hosted_time_is_not_a_native_deadline_result:true};
  const manifestRaw=JSON.stringify(manifest,null,2)+"\n",made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:manifestRaw,encoding:"utf-8"}),blob=made.structuredContent?.sha;
  if(!blob)throw Error("case manifest create failed "+key);
  const back=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
  if(back.structuredContent?.content!==manifestRaw)throw Error("case manifest whole readback failed "+key);
  store("resource12CaseManifest:"+key,manifestRaw);store("resource12CaseManifestBlob:"+key,blob);
  const row={key,blob,...identity(manifestRaw),whole,source_status:result.status,source_frames:manifest.source_frames,source_allocation_prefixes:manifest.allocation_prefixes,counts:result.counts,elapsed_ms:manifest.hosted_source_model_wall_ms};
  saved.push(row);notify({durable_complete_resource_case:row});
  if(failed){text({FAILED_MODEL:result.message,manifest:row});break;}
 }
 store("resource12LatestSavedBatch",JSON.stringify(saved));
 return saved;
}