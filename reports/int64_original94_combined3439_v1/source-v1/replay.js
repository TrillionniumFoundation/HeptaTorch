function makeOriginal94PublicationReplay(){
 const fixed={blob:"14b3e4084454e9bd798aba3be6500f2ddb6506bd",bytes:1186727,sha256:"d607f972bc50bd1c6d39aa80d70725020fa381f3f103b70559d306212ce285d9"};
 const need=(ok,message)=>{if(!ok)throw Error(message);};
 const equal=(actual,expected,label)=>need(JSON.stringify(actual)===JSON.stringify(expected),"whole ordered value differs: "+label);
 const fn=raw=>{need(typeof raw==="string","whole function source required");return new Function("return ("+raw+"\n);")();};
 async function replay(packetRaw,readBlobRaw,identity){
  need(typeof identity==="function"&&typeof readBlobRaw==="function","explicit trusted identity and raw-string reader required");
  const fact=identity(packetRaw);need(fact.bytes===fixed.bytes&&fact.sha256===fixed.sha256,"whole fixed publication package");
  const packet=JSON.parse(packetRaw);
  need(packet.schema==="heptatorch.original94-combined3439.complete-native-application-publication.v1","exact publication schema");
  const received={};
  async function dependency(name){
   const pin=packet.dependencies[name],raw=await readBlobRaw(pin.blob);
   need(typeof raw==="string","complete dependency UTF8 string: "+name);
   const observed=identity(raw);
   need(observed.bytes===pin.bytes&&observed.sha256===pin.sha256,"whole immutable dependency: "+name);
   received[name]={blob:pin.blob,...observed};
   return JSON.parse(raw);
  }
  const inputs=await dependency("original_inputs");
  const commonCold=await dependency("common_cold");
  const reference=await dependency("reference");
  const adapter=await dependency("adapter");
  const runtime=await dependency("runtime");
  const whole=fn(commonCold.complete_whole_editor),occurrence=fn(commonCold.complete_occurrence_editor);
  const commonGenerated=fn(commonCold.complete_common_and_cold_generator)({
   original_complete_files:{"tests/rankn_f32_dag22_affinity_native3434_v1/common.py":
    commonCold.complete_common_and_cold_reader_generation.complete_common_derivation.complete_original},
   gate_files:{"cold.py":commonCold.complete_common_and_cold_reader_generation.complete_cold_reader_derivation.complete_original}
  },identity,whole);
  equal(commonGenerated,commonCold.complete_common_and_cold_reader_generation,"common and complete cold reader generation");
  const bindingGenerated=fn(commonCold.complete_cold_binding_generator)(
   commonCold.complete_cold_binding_derivation.complete_original,
   identity(commonGenerated.files["common.py"]),identity,occurrence);
  equal(bindingGenerated,commonCold.complete_cold_binding_derivation,"complete same-workspace cold binder");
  for(const [name,raw]of Object.entries(commonGenerated.files))need(raw===commonCold.complete_files[name],"whole common/cold output: "+name);
  need(bindingGenerated.complete_current===commonCold.complete_files["cold_binding.py"],"whole binding output");
  const referenceGenerated=fn(reference.complete_generator)(
   inputs,reference.complete_template,identity,fn(reference.complete_whole_editor));
  equal(referenceGenerated,reference.complete_result,"full historical reference source derivation");
  const adapterGenerated=fn(adapter.complete_generator)(
   inputs,adapter.complete_templates,commonCold.complete_files["common.py"],identity,fn(adapter.complete_whole_editor));
  equal(adapterGenerated,adapter.complete_result,"complete original94 adapter");
  const runGenerated=fn(runtime.complete_run_generator)(inputs,identity,whole);
  equal(runGenerated,runtime.complete_run_result,"complete original side controller");
  const originalArchive=packet.complete_archive_derivation;
  const archiveGenerated=whole(originalArchive.complete_original,
   originalArchive.edits.map(x=>[x.before,x.after]),identity);
  equal(archiveGenerated,originalArchive,"whole archive six-edit derivation");
  const application=fn(packet.complete_assembly_generator)(
   inputs,commonCold,referenceGenerated,adapterGenerated,runtime,archiveGenerated,
   packet.complete_check_body,packet.complete_readme,packet.complete_native_gate_contract,
   packet.complete_native_gate_workflow,identity);
  equal(application,packet.complete_application,"all17 complete production files and contract");
  const workflow=fn(packet.complete_workflow_generator)(
   packet.complete_native_gate_workflow,application,referenceGenerated.config,identity);
  equal(workflow,packet.complete_workflow,"complete24-step workflow");
  const audit=runtime.complete_original_audit;
  equal(identity(audit),{bytes:568,sha256:"78d05a9ceec01099aff83c541d7191c7b381b0fdf19bfa94186b4b4bbf9b9779"},"complete original strict pure audit hook");
  const lossless=new Function(packet.complete_lossless_json_code)();
  const subject={
   complete_application:application,complete_workflow:workflow,
   complete_native_gate_contract:packet.complete_native_gate_contract,
   complete_native_gate_workflow:packet.complete_native_gate_workflow,
   complete_original_pure_audit:audit
  };
  const review=fn(packet.complete_review_program)(subject,inputs,identity,lossless);
  equal(review,packet.complete_author_review,"entire966-check source review result");
  return{
   schema:"heptatorch.original94-combined3439.complete-publication-replay.v1",
   status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",subject:fixed,complete_dependencies:received,
   application_files:Object.fromEntries(Object.entries(application.files).map(([name,raw])=>[name,identity(raw)])),
   workflow:{path:workflow.path,...identity(workflow.source)},checks:review.checks,
   complete_review:review,complete_production_and_original_derivations_replayed:true,
   Python_executed:false,complete_historical_custody_decompressed_here:false,
   native_executed:false,Torch_executed_this_run:false,qualification:"HOLD"
  };
 }
 return {subject:fixed,replay};
}
