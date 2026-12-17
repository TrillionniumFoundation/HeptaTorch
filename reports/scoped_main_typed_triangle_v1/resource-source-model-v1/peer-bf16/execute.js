async function executeFrozenResourceSession(recipeArrayIndex,addressLimit,environment){
 const {packet,definitions,identity,notify,saveFull}=environment;
 if(![3,4,5].includes(recipeArrayIndex)||![20971520,134217728].includes(addressLimit))throw Error("exact independently assigned six sessions");
 const recipe=packet.complete_recipes[recipeArrayIndex];
 const expectedIndices=[2857,2869,2875];
 if(recipe.index!==expectedIndices[recipeArrayIndex-3]||recipe.dtype!==6)throw Error("nonoverlapping exact original recipe");
 const run=new Function(packet.complete_archive.source+";return "+packet.complete_model.source)();
 const progressRecords=[];
 function progress(value){
  const small={...value};delete small.diagnostic_source_state_hex;
  progressRecords.push(small);
  notify({scope:"source-model progress only",recipe_index:recipe.index,address_limit:addressLimit,...small});
 }
 let result,errorRecord=null;
 try{
  result=run(definitions,packet.complete_engine.source,packet.complete_session.source,recipe,identity,progress,{address_limit:addressLimit});
 }catch(error){
  result=error.source_report;
  errorRecord={message:String(error.message),stack:String(error.stack),whole_source_report_present:!!result};
  if(!result)result={schema:"heptatorch.resource-source-model.driver-failure.v1",status:"SOURCE_DRIVER_FAILED_WITHOUT_MODEL_REPORT",recipe,address_limit:addressLimit,error:errorRecord,native_executed:false};
 }
 const raw=JSON.stringify(result,(_,value)=>typeof value==="bigint"?String(value):value)+"\n";
 const full=await saveFull(raw,{recipe_array_index:recipeArrayIndex,recipe_index:recipe.index,address_limit:addressLimit,source_model_status:result.status,error:errorRecord,progress_records:progressRecords});
 return {full,result_summary:{status:result.status,counts:result.counts??null,resource_controls:result.complete_resource_controls?.length??null,frames:result.complete_requests_and_replies?.length??null,phases:result.complete_lifetime_phases?.length??null,final_state:result.complete_final_state??result.complete_committed_state??null},error:errorRecord};
}
