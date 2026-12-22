async function buildMSE20DeclarationR4(params,H,IO,load,store){
 const norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),outputs=[],prefix=params.prefix;
 async function save(path,raw){const p=await IO.put(path,raw);outputs.push(p);return p;}
 async function json(path,value){return save(path,JSON.stringify(value,null,2)+"\n");}
 if(!/^[0-9a-f]{40}$/.test(params.sourceCommit)||!Array.isArray(params.providerUnits))throw Error("actual source commit and whole providers required");
 const builder=load("R4:MSE20Builder"),program=await IO.read(builder.pin),fixed=Function(program+";return FIXED")();
 const input={schema:"heptatorch.mse-binary-queue.diagnostic-builder-input.v1",source_publication_commit:params.sourceCommit,
  roles:Object.fromEntries(["public","source","native","typed","binding"].map(k=>[k,norm(params.roles[k])])),
  units:JSON.parse(JSON.stringify(params.providerUnits))};
 const inputPin=await json(prefix+"complete-original-builder-input.json",input),bodies={};
 const pins=[...Object.values(input.roles),...fixed.production,...fixed.function_components,fixed.population_plan,fixed.reference_profile_parent,...input.units];
 const results=await Promise.allSettled(pins.map(async p=>{const raw=await IO.read(p);if(Object.hasOwn(bodies,p.path)&&bodies[p.path]!==raw)throw Error("conflicting complete path "+p.path);bodies[p.path]=raw;}));
 for(const r of results)if(r.status!=="fulfilled")throw r.reason;
 const run=Function(program+";return buildMSEBinary20Diagnostic")(),result=run(input,bodies,H);
 store("R4:MSE20DiagnosticResult",result);
 const completeReturn=await json(prefix+"complete-original-builder-return.json",result);
 if(result.status!=="GENERATED_BOUND_SOURCE_ONLY"||result.actual_CPython!==false||result.actual_native!==false||result.actual_Torch!==false)throw Error("original SOURCE-only builder return");
 const D=JSON.parse(result.complete_diagnostic_utf8);
 if(D.population!==20||D.comparisons!==40||D.processes!==4||D.source_publication_commit!==params.sourceCommit)throw Error("twenty actual cases and real publication");
 const diagnostic=await save(result.diagnostic.path,result.complete_diagnostic_utf8);
 if(!IO.eq(diagnostic,result.diagnostic))throw Error("complete emitted D identity mismatch");
 const receipt={schema:"heptatorch.mse-binary-queue.actual-declaration-generation.v1",status:"SOURCE_DECLARATION_GENERATED_NOT_EXECUTED",
  code_ready:load("R4:MSE20Ready").pin,program:builder.pin,protocol:load("R4:MSE20Protocol").pin,
  input:inputPin,complete_original_return:completeReturn,diagnostic,
  whole_input_count:result.complete_inputs.length,whole_input_bytes:result.complete_inputs.reduce((n,p)=>n+p.bytes,0),
  original_builder_checks:result.check_count,source_publication_commit:params.sourceCommit,
  actual_CPython:false,actual_Torch:false,actual_native:false,old_image_qualification_transferred:false};
 const receiptPin=await json(prefix+"complete-generation-receipt.json",receipt);
 store("R4:MSE20Diagnostic",{pin:diagnostic,raw:result.complete_diagnostic_utf8,value:D});
 store("R4:MSE20DiagnosticInput",input);store("R4:MSE20DiagnosticPins",outputs);
 return{diagnostic,input:inputPin,complete_return:completeReturn,receipt:receiptPin,checks:result.check_count,outputs};
}
