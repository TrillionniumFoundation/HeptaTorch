async function runRootOptimizerSourcePhase64(input,phase,readWhole,U,G,C,createCapture){
 if(input.schema!=="heptatorch.optimizer.Root64.source-input.v1"||!["generator","model","gate"].includes(phase))throw Error("explicit finite SOURCE phase");
 const cap=createCapture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
 let snapshot,value;
 const read=p=>cap.tool("whole-fixed-source",p,readWhole);
 try{
  value=await cap.run(async()=>{
   cap.required("complete-fixed-phase-input",{input,phase});
   const selected=input.phases[phase],program=await read(selected.program),fixed=JSON.parse(await read(selected.input));
   if(phase==="generator")return new Function(program+";return buildOptimizerImport60202;")()(fixed,U);
   if(phase==="model")return new Function(program+";return reviewOptimizerImport60202;")()(fixed,U);
   const sourceTools=await read(input.source_tools);
   const S=new Function(sourceTools+";return createStateCopySourceTools;")()(U);
   return await new Function(program+";return reviewOptimizer3924Gate;")()(fixed,read,U,G,S);
  },saved=>{snapshot=saved;});
 }catch(error){
  throw Object.assign(new Error("Root optimizer phase stopped; original throw fully captured"),{complete_capture_raw:C.render(C.pack(snapshot||cap.snapshot()))});
 }
 const raw=JSON.stringify(value,null,2)+"\n",capture=C.render(C.pack(snapshot));
 const count=value.complete_checks.length;
 const valid=phase==="generator"?value.status==="SOURCE_NOT_EXECUTED"&&count===15&&value.actual_native===false:
 phase==="model"?value.status==="PASS_SOURCE_AND_EXPLICIT_NON_NATIVE"&&count===6991&&value.case_count===43&&value.actual_native===false&&value.actual_Owner_transaction===false:
 value.status==="PASS_SOURCE_INTERFACE_ONLY"&&count===361&&value.complete_descriptor_controls.length===8&&value.actual.native===false&&value.actual.image===null;
 if(!valid)throw Object.assign(new Error("complete finite SOURCE result scope mismatch"),{complete_original_raw:raw,complete_capture_raw:capture});
 return{phase,complete_original_raw:raw,complete_capture_raw:capture,checks:count,classification:phase==="model"?"EXPLICIT_NON_NATIVE_MODEL":"SOURCE_ONLY",native_qualified:false};
}
