async function buildSub18DeclarationsR4(params,H,IO,load,store){
 const norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),outputs=[],prefix=params.prefix;
 async function save(path,raw){const p=await IO.put(path,raw);outputs.push(p);return p;}
 async function json(path,value){return save(path,JSON.stringify(value,null,2)+"\n");}
 if(!/^[0-9a-f]{40}$/.test(params.sourceCommit)||!Array.isArray(params.providerUnits))throw Error("actual source publication and whole providers required");
 const ready=load("R4:Sub18ProducerReady"),builderPin=ready.value.program,program=await IO.read(builderPin);
 const fixed=Function(program+";return FIXED")(),run=Function(program+";return buildF64Sub18OneSidedDiagnostic")();
 const input={schema:"heptatorch.f64-sub-one-sided.diagnostic-builder-input.v1",source_publication_commit:params.sourceCommit,
  roles:Object.fromEntries(["public","source","native","typed","binding"].map(k=>[k,norm(params.roles[k])])),
  units:JSON.parse(JSON.stringify(params.providerUnits))};
 const inputPin=await json(prefix+"complete-original-builder-input.json",input),bodies={};
 const pins=[...Object.values(input.roles),...fixed.production,fixed.component,fixed.population_plan,...input.units];
 const results=await Promise.allSettled(pins.map(async p=>{const raw=await IO.read(p);if(Object.hasOwn(bodies,p.path)&&bodies[p.path]!==raw)throw Error("conflicting input "+p.path);bodies[p.path]=raw;}));
 for(const r of results)if(r.status!=="fulfilled")throw r.reason;
 const result=run(input,bodies,H);store("R4:Sub18DiagnosticResult",result);
 const completeReturn=await json(prefix+"complete-original-builder-return.json",result);
 if(result.status!=="GENERATED_BOUND_SOURCE_ONLY"||result.actual_CPython!==false||result.actual_native!==false||result.actual_Torch!==false)throw Error("SOURCE-only original return required");
 const D=JSON.parse(result.complete_diagnostic_utf8);
 if(D.source_publication_commit!==params.sourceCommit||D.population!==18||D.comparisons!==36||D.processes!==4)throw Error("frozen diagnostic population and real source required");
 const pin=await save(result.diagnostic.path,result.complete_diagnostic_utf8);
 if(!IO.eq(pin,result.diagnostic))throw Error("whole emitted D identity mismatch");
 const receipt={schema:"heptatorch.f64-sub-one-sided.actual-declaration-generation.v1",status:"SOURCE_DECLARATION_GENERATED_NOT_EXECUTED",
  code_ready:norm(ready.pin),program:norm(builderPin),input:inputPin,complete_original_return:completeReturn,diagnostic:pin,
  whole_input_count:result.complete_inputs.length,whole_input_bytes:result.complete_inputs.reduce((n,p)=>n+p.bytes,0),
  original_builder_checks:result.check_count,source_publication_commit:params.sourceCommit,
  actual_CPython:false,actual_Torch:false,actual_native:false,old_image_qualification_transferred:false};
 const receiptPin=await json(prefix+"complete-generation-receipt.json",receipt);
 store("R4:Sub18Diagnostic",{pin,raw:result.complete_diagnostic_utf8,value:D});
 store("R4:Sub18DiagnosticInput",input);store("R4:Sub18DiagnosticPins",outputs);
 return{diagnostic:pin,input:inputPin,complete_return:completeReturn,receipt:receiptPin,checks:result.check_count,outputs};
}
async function extendSub18WorkflowR4(params,H,IO,load,store){
 const norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),outputs=[],prefix=params.prefix;
 async function save(path,raw){const p=await IO.put(path,raw);outputs.push(p);return p;}
 async function json(path,value){return save(path,JSON.stringify(value,null,2)+"\n");}
 const builder=load("R4:Sub18WorkflowBuilder"),program=await IO.read(builder.pin);
 const protocol=JSON.parse(await IO.read(load("R4:Sub18WorkflowProtocol").pin));
 const input={schema:protocol.input_schema,roles:Object.fromEntries(["base_workflow","base_downstream","diagnostic","public","typed","binding"].map(k=>[k,norm(params.roles[k])]))};
 const inputPin=await json(prefix+"complete-original-builder-input.json",input),bodies={};
 const pins=[...Object.values(input.roles),...protocol.fixed_inputs];
 const results=await Promise.allSettled(pins.map(async p=>{const raw=await IO.read(p);if(Object.hasOwn(bodies,p.path)&&bodies[p.path]!==raw)throw Error("conflicting input "+p.path);bodies[p.path]=raw;}));
 for(const r of results)if(r.status!=="fulfilled")throw r.reason;
 const run=Function(program+";return buildSub18WorkflowExtension")(),result=run(input,bodies,H);
 store("R4:Sub18WorkflowResult",result);
 const completeReturn=await json(prefix+"complete-original-builder-return.json",result);
 if(result.status!=="GENERATED_SOURCE_BOUND_WORKFLOW_ONLY"||result.actual_CPython!==false||result.actual_Actions!==false||result.actual_native!==false||result.actual_Torch!==false)throw Error("SOURCE-only workflow return");
 if(result.preserved_original_steps!==60||result.new_steps!==2||result.inverse.whole_workflow_equal!==true||result.inverse.whole_downstream_equal!==true||result.maximum_run_bytes>21000)throw Error("complete original inverse and scalar limits");
 const workflow=await save(result.workflow.path,result.complete_workflow_utf8),downstream=await save(result.downstream.path,result.complete_downstream_utf8);
 if(!IO.eq(workflow,result.workflow)||!IO.eq(downstream,result.downstream))throw Error("whole workflow/map output identity mismatch");
 const receipt={schema:"heptatorch.f64-sub-one-sided.actual-workflow-generation.v1",status:"SOURCE_BOUND_WORKFLOW_NOT_EXECUTED",
  program:norm(builder.pin),protocol:norm(load("R4:Sub18WorkflowProtocol").pin),input:inputPin,complete_original_return:completeReturn,
  workflow,downstream,original_builder_checks:result.check_count,whole_input_count:result.complete_input_reads.length,
  original_steps:60,final_steps:62,source_files_count:result.source_files_count,archive_requested_roots:result.archive_requested_roots,
  maximum_run_bytes:result.maximum_run_bytes,complete_original_workflow_inverse:true,complete_original_map_inverse:true,
  actual_CPython:false,actual_Actions:false,actual_Torch:false,actual_native:false,old_image_qualification_transferred:false};
 const receiptPin=await json(prefix+"complete-generation-receipt.json",receipt);
 store("R4:Sub18Workflow",{pin:workflow,raw:result.complete_workflow_utf8});
 store("R4:Sub18WorkflowMap",{pin:downstream,raw:result.complete_downstream_utf8,value:JSON.parse(result.complete_downstream_utf8)});
 store("R4:Sub18WorkflowInput",input);store("R4:Sub18WorkflowPins",outputs);
 return{workflow,downstream,input:inputPin,complete_return:completeReturn,receipt:receiptPin,checks:result.check_count,outputs};
}
