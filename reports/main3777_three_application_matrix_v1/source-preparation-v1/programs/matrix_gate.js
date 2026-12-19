function deriveMain3777MatrixGate(active,U){
 const need=(x,m)=>{if(!x)throw Error(m);}, same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const before=active.complete_contract;
 need(before.namespace==="tools/current_runtime/main3777_streamed_linker_native_v1"&&before.candidate.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"&&before.units===63,"exact active current source gate");
 need(before.native_execution_enabled===true&&before.qualified_streamed_linker!==null&&before.linker.sha256==="410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196","fully qualified tool, distinct from unqualified current runtime");
 const ns="tools/current_runtime/main3777_matrix_native_v1",wf=".github/workflows/hia-main3777-three-application-matrix.yml";
 const files={}, originalFiles={};
 for(const name of Object.keys(before.local_inputs)){
   const row=active.complete_files.find(x=>x.path===before.namespace+"/"+name);
   need(row&&same(U.identity(row.content),before.local_inputs[name]),"whole frozen native local file "+name);
   originalFiles[name]=row.content;files[ns+"/"+name]=row.content;
 }
 const after=JSON.parse(JSON.stringify(before));
 after.namespace=ns;after.workflow_path=wf;
 const inverse=JSON.parse(JSON.stringify(after));inverse.namespace=before.namespace;inverse.workflow_path=before.workflow_path;
 need(same(inverse,before),"only namespace and matrix workflow contract binding changes");
 const oldRaw=JSON.stringify(before,null,2)+"\n",newRaw=JSON.stringify(after,null,2)+"\n";
 const edits=[{path:["namespace"],before:before.namespace,after:ns},{path:["workflow_path"],before:before.workflow_path,after:wf}];
 files[ns+"/contract.json"]=newRaw;
 return {schema:"heptatorch.main3777.matrix-native-source-derivation.v1",namespace:ns,workflow_path:wf,
 complete_files:files,complete_original_local_files:originalFiles,complete_original_contract:oldRaw,
 complete_current_contract:newRaw,complete_contract_field_edits:edits,all13_local_files_byte_identical:true,
 all_original_gate_budgets_and_predicates_unchanged:true,historical26_tool_qualification_paths_unchanged:true,
 current_runtime_image_a:null,current_runtime_image_b:null,matrix_workflow_emitted:false,
 compiler_executed:false,native_executed:false,Torch_executed:false,application_qualification:"HOLD"};
}