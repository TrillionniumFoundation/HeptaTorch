async function replayCurrent3777FinalMatrix(ready,U,readBlobRaw,onProgress){
 const need=(x,m)=>{if(!x)throw Error("current3777 final loader: "+m);};
 const id=raw=>U.identity(raw),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dump=x=>JSON.stringify(x,null,2)+"\n";
 const receipts=[],readbacks=[],cache=new Map();
 const progress=async x=>{if(onProgress)await onProgress(x);};
 async function read(row,label){
   need(row&&/^[0-9a-f]{40}$/.test(row.blob??row.blob_sha),"immutable full Git blob "+label);
   const key=row.blob??row.blob_sha;
   const raw=await readBlobRaw(key);
   need(typeof raw==="string"&&same(id(raw),{bytes:row.bytes,sha256:row.sha256}),"complete byte identity "+label);
   readbacks.push({label,blob:key,...id(raw)});
   return raw;
 }
 async function program(row,label){const raw=await read(row,label);return new Function("return ("+raw+");")();}
 need(ready.schema==="heptatorch.main3777.three-application-final-source-ready.v1","fixed final ready schema");
 need(ready.actual_prior_gate_publication==="fa87975d3cd39e317d376985cd83f69f6a3b852c","independently verified actual prior qualification publication");
 const inputRaw=await read(ready.final_review.input,"complete final source review input"),input=JSON.parse(inputRaw);
 const sourceReadyRaw=await read(ready.complete_source_preparation.ready,"earlier complete73 preparation ready");
 const sourceReady=JSON.parse(sourceReadyRaw);
 const sourceReport=await read(sourceReady.actual_replay_result.report,"earlier complete73 source review output");
 need(same(input.complete_source_replay,sourceReady.actual_replay_result),"whole complete73 preceding source receipt");
 need(same(input.parent_roster,JSON.parse(await read(sourceReady.source_roster,"earlier73 complete source roster"))),"exact preceding73 source identities");
 receipts.push({stage:"previous_complete73_source_review",status:"FULL_ORIGINAL_REPORT_READ_SOURCE_GENERATION_NOT_REPEATED",identity:id(sourceReport)});
 await progress({phase:"previous-source-proof-bound",files:73});
 const metaCode=await program(ready.metadata.generator,"five-field metadata generator"),metaInput=JSON.parse(await read(ready.metadata.input,"five-field metadata input"));
 const meta=metaCode(metaInput,U),metaRaw=await read(ready.metadata.result,"complete metadata result");
 need(dump(meta)===metaRaw&&same(meta,input.metadata),"all five metadata fields and complete source inverses reproduced");
 receipts.push({stage:"metadata",identity:id(metaRaw),edited_fields:5});
 const gateCode=await program(ready.gate.generator,"native namespace generator"),gateInput=JSON.parse(await read(ready.gate.input,"native namespace complete input"));
 const gate=gateCode(gateInput,U);
 need(same(gate,input.gate),"whole14 native namespace sources and two contract edits reproduced");
 receipts.push({stage:"shared_native_namespace",identity:id(dump(gate)),files:14,local_files_unchanged:13});
 const activeCode=await program(ready.activation.generator,"actual qualification activation generator");
 const cfg=JSON.parse(await read(ready.activation.input,"actual qualification complete configuration"));
 const actual={};
 for(const row of cfg.complete_actual_input_roster){
   need(typeof row.name==="string"&&!Object.hasOwn(actual,row.name),"unique actual whole input "+row.name);
   actual[row.name]=await read(row,"actual/"+row.name);
 }
 const activation=activeCode({complete_activation_map:cfg.complete_activation_map,complete_actual_inputs:actual,
   complete_original_gate_contract:cfg.complete_original_gate_contract,complete_current_gate_contract:cfg.complete_current_gate_contract,
   complete_prepared_contracts:cfg.complete_prepared_contracts},U);
 const activationRaw=await read(ready.activation.result,"complete actual qualification activation result");
 need(dump(activation)===activationRaw&&same(activation,input.activation),"complete227 source checks and three actual qualification contracts reproduced");
 receipts.push({stage:"actual_prior_qualification_binding",identity:id(activationRaw),checks:activation.check_count,original_whole_inputs:cfg.complete_actual_input_roster.length,
   original_transport_or_semantics_reexecuted:false});
 await progress({phase:"actual-prerequisite-bound",original_reports:cfg.complete_actual_input_roster.length,checks:activation.check_count});
 const wfCode=await program(ready.workflow.generator,"whole final workflow generator");
 const wfInput=JSON.parse(await read(ready.workflow.input,"whole final workflow input"));
 need(same(wfInput.gate,gate)&&same(wfInput.complete_runtime_activation,activation.complete_runtime_activation),"workflow receives exact generated gate and actual prior qualification");
 for(let i=0;i<3;i++)need(wfInput.applications[i].contract_raw===activation.complete_contracts[i].complete_after,"workflow receives complete actual activated contract "+i);
 const workflow=wfCode(wfInput,U),workflowRaw=await read(ready.workflow.result,"whole final workflow result");
 need(dump(workflow)===workflowRaw&&same(workflow,input.workflow),"all38 steps and467 source pins reproduced byte exactly");
 receipts.push({stage:"workflow",identity:id(workflowRaw),steps:workflow.workflow_steps,source_pins:Object.keys(workflow.complete_source_pin_map).length});
 const reviewCode=await program(ready.final_review.program,"complete finite source interface reviewer");
 const review=reviewCode(input,U),reviewRaw=await read(ready.final_review.result,"complete finite source interface result");
 need(dump(review)===reviewRaw,"all finite source interface checks reproduce the whole original report");
 receipts.push({stage:"final_source_interfaces",identity:id(reviewRaw),checks:review.check_count});
 const rosterRaw=await read(ready.production_roster,"complete88 production roster"),roster=JSON.parse(rosterRaw);
 need(same(roster,input.roster),"entire production roster equals reviewed input");
 const expected=new Map(Object.entries(gate.complete_files));
 for(const row of activation.complete_contracts)expected.set(row.namespace+"/contract.json",row.complete_after);
 expected.set(workflow.workflow_path,workflow.complete_workflow);
 for(const [path,raw]of Object.entries(input.selected_sources))expected.set(path,raw);
 const productions=[];
 for(let i=0;i<roster.files.length;i++){
   const row=roster.files[i],raw=await read(row,"production/"+row.path);
   if(expected.has(row.path))need(raw===expected.get(row.path),"whole generated/imported production bytes "+row.path);
   productions.push(row);
   if((i+1)%16===0)await progress({phase:"whole-production-readback",files:i+1,total:roster.files.length});
 }
 const result={schema:"heptatorch.main3777.three-application-final-source-replay.v1",
   status:"PASS_COMPLETE_FINAL_GENERATORS_ACTUAL_BINDING_WHOLE_SOURCES_ONLY",
   complete_replay_receipts:receipts,complete_final_source_review:review,
   complete_readback_identities:readbacks,production_roster:ready.production_roster,
   production_files:productions.length,production_bytes:productions.reduce((n,x)=>n+x.bytes,0),
   actual_prior_gate_publication:ready.actual_prior_gate_publication,
   prior_complete73_generator_reexecuted:false,prior_actual_native_or_Torch_reexecuted:false,
   current_source:ready.source,current_Owner:ready.Owner,required_fresh_runtime_identity:ready.required_runtime_identity,
   planned_application_native_processes:236,separate_shared_runtime_build_children:128,separate_fresh_linker_children:8,
   actual_matrix_run:null,actual_matrix_job:null,actual_matrix_images:null,
   Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 if(ready.complete_expected_replay){
   const previous=await readBlobRaw(ready.complete_expected_replay.blob);
   need(typeof previous==="string"&&same(id(previous),{bytes:ready.complete_expected_replay.bytes,sha256:ready.complete_expected_replay.sha256}),"complete expected final replay pin");
   need(dump(result)===previous,"whole final replay equals frozen first complete result");
 }
 await progress({phase:"complete",status:result.status,files:result.production_files,interface_checks:review.check_count});
 return result;
}
