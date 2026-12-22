async function buildJointSub12R4(params,H,IO,load,store){
 const clone=x=>JSON.parse(JSON.stringify(x)),norm=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const outputs=[],prefix=params.prefix,ready=load("R4:Sub12BridgeReady").value;
 async function save(path,raw){const p=await IO.put(path,raw);outputs.push(p);return p;}
 async function json(path,x){return save(path,JSON.stringify(x,null,2)+"\n");}
 if(!/^[0-9a-f]{40}$/.test(params.sourceCommit)||!Array.isArray(params.providerUnits))throw Error("real source commit and actual complete providers required");
 const builderPin=ready.production.builder,raw=await IO.read(builderPin);
 const FIXED=Function(raw+";return FIXED")(),run=Function(raw+";return buildF64Sub12Diagnostic")();
 const input={schema:"heptatorch.f64-sub.diagnostic-builder-input.v1",source_publication_commit:params.sourceCommit,
  roles:Object.fromEntries(["public","source","native","typed","binding"].map(k=>[k,norm(params.roles[k])])),units:clone(params.providerUnits)};
 const inputPin=await json(prefix+"complete-original-builder-input.json",input),bodies={};
 const wanted=[...Object.values(input.roles),...FIXED.production,FIXED.component,FIXED.function_successor,FIXED.population_plan,...input.units];
 const reads=await Promise.allSettled(wanted.map(async p=>{const raw=await IO.read(p);if(Object.hasOwn(bodies,p.path)&&bodies[p.path]!==raw)throw Error("conflicting complete path "+p.path);bodies[p.path]=raw;}));
 for(const r of reads)if(r.status!=="fulfilled")throw r.reason;
 const result=run(input,bodies,H);store("R4:SubResult",result);
 const originalReturn=await json(prefix+"complete-original-builder-return.json",result);
 const D=JSON.parse(result.complete_diagnostic_utf8),diagnostic=await save(result.diagnostic.path,result.complete_diagnostic_utf8);
 if(!IO.eq(diagnostic,result.diagnostic))throw Error("complete diagnostic output mismatch");
 const previous=load("R3:subInterface"),I=JSON.parse(previous.raw);
 I.production=I.production.map(p=>{if(p.path===diagnostic.path)return norm(diagnostic);const q=Object.values(ready.production).find(x=>x.path===p.path);return q?norm(q):p;});
 I.frozen_HIA_successor=norm(ready.one_sided_successor);
 I.builder.input_protocol=norm(ready.production.builder_protocol);
 I.builder.current_units="Complete actual provider units in the final Source roster; three current whole bodies reverse all seven unique edits to the fixed original component, while the fourth Saved function remains unchanged.";
 I.cli.check_source.checks="Original six declaration refusals and eighteen module controls; fourteen separate complete function-successor controls; both actual worker SOURCE contexts.";
 I.diagnostic=norm(diagnostic);I.source_publication_commit=params.sourceCommit;
 I.actual_fixed_image_contracts=clone(input.roles);
 I.exact_source_inputs={production_files:clone(D.production_files),basis_files:clone(D.basis_files),diagnostic:norm(diagnostic),
  inherited_typed_files:{contract:norm(params.roles.typed),fields:["production_files","basis_files"]},
  current_active_native_contract_excluded:true,immutable_native_template:clone(D.native_template)};
 I.actual_provider_rows=clone(D.required_functions);
 const inputs=result.complete_inputs;
 const bytes=inputs.reduce((n,x)=>n+(x.bytes||x.pin?.bytes||x.identity?.bytes||0),0);
 I.complete_generation={builder:norm(builderPin),identity_helper:I.complete_generation.identity_helper,input:inputPin,
  complete_original_return:originalReturn,check_count:result.check_count,complete_inputs:inputs.length,complete_input_bytes:bytes,
  original_return_captured_before_validation:true,
  whole_source_recovery:"The exact strict successor builder reads complete final five contracts, fixed six Python sources, original component, separate successor, original plan and all actual provider units. Original function obligations and current bodies are independently bound.",
  actual_CPython:false,actual_native:false,actual_Torch:false};
 I.parent_final_interface=norm(previous.pin);
 if(I.consumer_counter_identity_refresh){I.historical_consumer_counter_identity_refresh=I.consumer_counter_identity_refresh;delete I.consumer_counter_identity_refresh;}
 I.function_successor_bridge={schema:D.function_bridge.schema,proof:clone(D.function_bridge),original:clone(D.component),
  successor:clone(D.function_successor),complete_derivation:ready.complete_derivation,
  source_review:ready.review.result,root_review:load("R4:Sub12BridgePublicationPins").find(x=>x.path.endsWith("/complete-root-review.json")),
  original_declaration_controls:6,original_module_controls:18,new_separate_function_controls:14,actual_CPython:false};
 I.remaining_execution=["Actual CPython: original six declaration and eighteen module controls plus fourteen separately counted function-successor controls",
  "Actual unchanged Sub12 four supervised processes on the exact new admitted image",
  "Twenty-four comparisons against the fixed private reference and complete original Owner/readback custody"];
 I.evidence.function_successor_bridge=clone(I.function_successor_bridge);
 const interfacePin=await json(prefix+"integration-interface.json",I);
 store("R4:subD",{pin:diagnostic,raw:result.complete_diagnostic_utf8});
 store("R4:subInterface",{pin:interfacePin,raw:JSON.stringify(I,null,2)+"\n"});
 store("R4:SubInput",input);store("R4:SubPins",outputs);
 return {diagnostic,interface:interfacePin,outputs,checks:result.check_count,complete_inputs:inputs.length,complete_input_bytes:bytes};
}
