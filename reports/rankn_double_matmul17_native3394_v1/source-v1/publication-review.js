function reviewNative17Publication(packet,parents,identity){
 const need=(ok,m)=>{if(!ok)throw new Error(m);},equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const NS="tests/rankn_double_matmul17_native3394_v1/";
 const component={original13_packet:packet.original13_packet,original17_packet:packet.original17_packet,
  original_native_gate_packet:packet.original_native_gate_packet,
  complete_files:packet.complete_files.filter(f=>f.path.startsWith(NS))};
 const all={};for(const row of packet.complete_files){need(!all[row.path],"unique publication path");need(equal(identity(row.content),{bytes:row.bytes,sha256:row.sha256}),"entire publication file "+row.path);all[row.path]=row.content;}
 const reviewComponent=new Function("return ("+packet.complete_component_review_program+")")();
 const componentReport=reviewComponent(component,parents,identity);
 need(equal(componentReport,packet.complete_component_review_report),"entire previously frozen component review result");
 const reviewWorkflow=new Function("return ("+packet.complete_workflow_review_program+")")();
 const workflowReport=reviewWorkflow({...packet,complete_files:component.complete_files},identity);
 need(equal(workflowReport,packet.complete_workflow_review_report),"entire previously frozen workflow review result");
 const generation=new Function("return ("+packet.complete_workflow_generator+")")()(
  packet.complete_original_native_gate_workflow,all[NS+"contract.json"],all[NS+"common.py"],identity);
 need(generation.workflow===packet.complete_workflow,"entire original workflow generator reproduced exactly");
 const prefix="reports/rankn_double_matmul17_native3394_v1/source-v1/";
 need(all[prefix+"component-review.js"]===packet.complete_component_review_program+"\n"&&
      all[prefix+"component-review.json"]===JSON.stringify(componentReport,null,2)+"\n"&&
      all[prefix+"workflow-generator.js"]===packet.complete_workflow_generator+"\n"&&
      all[prefix+"workflow-review.js"]===packet.complete_workflow_review_program+"\n"&&
      all[prefix+"workflow-review.json"]===JSON.stringify(workflowReport,null,2)+"\n"&&
      all[prefix+"workflow-edits.json"]===JSON.stringify(packet.complete_workflow_ledger,null,2)+"\n"&&
      all[prefix+"publication-review.js"]===packet.complete_publication_review_program+"\n",
      "every published review/program/whole ledger equals the complete actually executed value");
 const report={
  schema:"heptatorch.current3394.original17-native-application.complete-publication-source-review.v1",
  status:"PASS_COMPLETE_HOSTED_SOURCE_PUBLICATION_CLOSURE_ONLY",qualification:"HOLD",
  complete_files:packet.complete_files.map(({path,bytes,sha256})=>({path,bytes,sha256})),
  component_review:identity(JSON.stringify(componentReport,null,2)+"\n"),
  workflow_review:identity(JSON.stringify(workflowReport,null,2)+"\n"),
  workflow_generated_byte_equal:true,component_originals_and_both_inverses_verified:true,
  original17_fixtures_and_independent_references_preserved:true,
  original_native_protocol_process_private_reference_14fields_and_EOF_preserved:true,
  original_case15_expected_status7_preserved:true,
  planned_native_processes:34,planned_native_wire_frames:3088,planned_complete_Owner_observations:3896,
  planned_complete_tensor_comparisons:662,planned_Torch_trajectories:17,
  plans_are_not_actual_execution:true,Python_executed:false,HIA_executed:false,
  native_executed:false,Torch_executed:false,full_PyTorch_qualified:false
 };
 return report;
}
