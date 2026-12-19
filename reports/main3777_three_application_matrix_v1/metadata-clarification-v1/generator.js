function clarifyMain3777ApplicationMetadata(input,U){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(x,m)=>{if(!x)throw Error(m);},clone=x=>JSON.parse(JSON.stringify(x)),out=[];
 for(const raw of input.contracts){
  const before=JSON.parse(raw),after=clone(before),edits=[];
  need(before.source.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"&&before.application_execution_enabled===false,"only current pending matrix contract");
  function set(path,value){
   let at=after;for(const k of path.slice(0,-1))at=at[k];const key=path.at(-1),present=Object.prototype.hasOwnProperty.call(at,key),old=present?clone(at[key]):null;
   need(!present||!same(old,value),"nonempty explicit metadata edit");edits.push({path,present,before:old,after:clone(value)});at[key]=clone(value);
  }
  if(before.profile_name==="bool25"){
   need(before.scope.includes("each exact original3435 cold image"),"exact preserved historical description");
   set(["historical_scope_metadata","original_application_scope"],before.scope);
   set(["scope"],"One unchanged25-command Bool/I64 trajectory on each actual current3777 cold image in the shared matrix producer workspace; one new pinned Torch process first reproduces the historical failed observer, then executes the unchanged complete fixture with the published Bool-only byte-observation correction. All original14 fields, resource limits, atomically refused frames, EOF and full evidence remain required. The historical3435 images and qualification are not used.");
  }else if(before.profile_name==="saved6_22"){
   need(before.current_execution.exact_source.sha256==="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"
        &&same(before.historical_scope_metadata.shared_cold_execution,before.shared_cold_execution),"complete previous3445 execution and shared gate retained as history");
   set(["historical_scope_metadata","current_execution"],before.current_execution);
   const execution=clone(before.current_execution);execution.exact_source=clone(before.source);set(["current_execution"],execution);
   const shared=clone(before.shared_cold_execution);
   shared.native_gate_publication=null;shared.complete_fixed_native_gate_contract=clone(before.native_gate.contract);
   shared.actual_combined_source=clone(before.source);
   shared.current_matrix_native_namespace=before.native_gate.namespace;
   shared.shared_runtime_build_children=128;shared.separately_recorded_fresh_linker_children=8;
   set(["shared_cold_execution"],shared);
  }else need(before.profile_name==="original94","only original94 unchanged scope");
  const inverse=clone(after);
  for(const row of [...edits].reverse()){let at=inverse;for(const k of row.path.slice(0,-1))at=at[k];need(same(at[row.path.at(-1)],row.after),"exact metadata target");if(row.present)at[row.path.at(-1)]=clone(row.before);else delete at[row.path.at(-1)];}
  need(same(inverse,before),"whole original metadata contract inverse");
  const next=JSON.stringify(after,null,2)+"\n";
  need(raw===JSON.stringify(before,null,2)+"\n","complete original canonical contract");
  for(const key of ["local_inputs","producer_inputs","original_stage_inputs","planned_population","reference","fixed_reference","archive","budgets","supervision_seconds","source_gate_timeout_seconds","scope"]){
   if(key==="scope"&&before.profile_name==="bool25")continue;
   need(same(before[key],after[key]),"unchanged complete original execution contract "+key);
  }
  out.push({profile:before.profile_name,path:before.namespace+"/contract.json",complete_original:raw,complete_current:next,
    original:U.identity(raw),current:U.identity(next),complete_field_edits:edits,whole_inverse:true,all_executable_files_unchanged:true});
 }
 return{schema:"heptatorch.main3777.application-metadata-clarification.v1",complete_contracts:out,edited_fields:out.reduce((s,x)=>s+x.complete_field_edits.length,0),workflow_emitted:false,application_execution_enabled:false,Python_executed:false,native_executed:false,Torch_executed:false};
}
