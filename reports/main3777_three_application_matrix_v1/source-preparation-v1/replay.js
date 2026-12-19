async function replayMain3777ApplicationPreparation(recipe,U,readBlobRaw,onProgress){
 const need=(x,m)=>{if(!x)throw Error(m);}, cache=new Map(),pins=[];
 async function raw(pin){
   need(pin&&typeof pin.blob==="string","immutable blob locator");
   if(!cache.has(pin.blob)){
     const text=await readBlobRaw(pin.blob);
     need(typeof text==="string"&&JSON.stringify(U.identity(text))===JSON.stringify({bytes:pin.bytes,sha256:pin.sha256}),"complete source identity "+pin.blob);
     cache.set(pin.blob,text);pins.push({blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256});
   }return cache.get(pin.blob);
 }
 const json=async p=>JSON.parse(await raw(p));
 const run=(code,...args)=>new Function("return ("+code+");")()(...args);
 need(recipe.schema==="heptatorch.main3777.three-application-source-replay-inputs.v1","fixed preparation");
 const idx=await json(recipe.inputs.core_index);
 let joined="",cursor=0;
 for(const [n,row]of idx.parts.entries()){
   need(row.ordinal===n&&row.offset===cursor,"all ordered original input intervals");
   const piece=await raw(row);joined+=piece;cursor+=row.bytes;
 }
 need(JSON.stringify(U.identity(joined))===JSON.stringify(idx.whole),"whole complete core input");
 const core=run(await raw(recipe.programs.core),JSON.parse(joined),U);
 const runtime=run(await raw(recipe.programs.runtime),core,await json(recipe.inputs.runtime),U);
 const original94=run(await raw(recipe.programs.original94),await json(recipe.inputs.original94),U);
 const sharedPacket=await json(recipe.inputs.shared);
 const shared=run(sharedPacket.complete_generator,sharedPacket.complete_input,U);
 need(JSON.stringify(shared)===JSON.stringify(sharedPacket.complete_result),"complete shared generator result");
 const originalGate=await json(recipe.inputs.matrix_gate);
 const gate=run(await raw(recipe.programs.matrix_gate),originalGate,U);
 const cold=run(await raw(recipe.programs.matrix_cold),shared,gate,U);
 const profiles=[];
 for(const p of recipe.original_profiles){
   const files={};
   for(const[name,row]of Object.entries(p.files))files[name]={...row,raw:await raw(row)};
   profiles.push({...p,contract:{...p.contract,raw:await raw(p.contract)},files});
   if(onProgress)await onProgress({phase:"complete-original-profile",namespace:p.namespace,files:Object.keys(files).length});
 }
 const sourceInputRaw=await raw(recipe.inputs.source_bridge_input),sourceInput=JSON.parse(sourceInputRaw);
 const originalCold=originalGate.complete_files.find(r=>r.path===recipe.original_gate_cold.path);
 need(originalCold&&JSON.stringify(U.identity(originalCold.content))===JSON.stringify(recipe.original_gate_cold.identity),"entire original current cold implementation");
 const input={schema:"heptatorch.main3777.three-application-assembly-input.v1",source:recipe.source,Owner:recipe.Owner,matrix_gate:gate,
 original_profiles:profiles,original94,core,runtime,shared:{...shared,source_binding_input_raw:sourceInputRaw},
 matrix_cold:cold,source_check_template:await raw(recipe.inputs.source_check_template),
 saved6_unchanged_evidence:Object.fromEntries(["legacy-protocol-evidence.json","created-leaf-protocol-evidence.json"].map(n=>[n,profiles[2].files[n]])),
 original_gate_cold:{raw:originalCold.content,path:originalCold.path,head:recipe.original_gate_cold.head,...U.identity(originalCold.content)},
 donor_parts:sourceInput.donor_source_parts.parts};
 const result=run(await raw(recipe.programs.assemble),input,U);
 const expected=await json(recipe.expected_application_roster);
 need(Object.keys(result.complete_files).length===expected.files.length,"all frozen current application files");
 for(const row of expected.files)need(result.complete_files[row.path]===await raw(row),"full produced and received file equality "+row.path);
 return {schema:"heptatorch.main3777.three-application-preparation-replay.v1",result,gate,
   complete_received_inputs:pins,complete_output_roster:expected.files,
   summary:result.complete_summary,complete_files_replayed_and_read_back:true,
   Python_executed:false,native_executed:false,Torch_executed:false,application_execution_enabled:false,
   current_runtime_a:null,current_runtime_b:null,workflow_emitted:false,qualification:"HOLD"};
}