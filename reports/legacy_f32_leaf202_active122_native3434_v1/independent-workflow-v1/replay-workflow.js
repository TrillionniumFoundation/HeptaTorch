async function replayIndependentActive122Workflow(packet, readBlobRawString) {
  const identity=new Function(packet.complete_identity_utility)().identity;
  const H=new Function("return ("+packet.complete_edit_helper+");")()(identity);
  const values={},readbacks=[];
  for(const row of packet.complete_immutable_dependencies) {
    const raw=await readBlobRawString(row.blob);
    if(typeof raw!=="string" || JSON.stringify(identity(raw))!==JSON.stringify({bytes:row.bytes,sha256:row.sha256}))
      throw Error("complete immutable workflow dependency "+row.role);
    values[row.role]=row.json?JSON.parse(raw):raw;
    readbacks.push({role:row.role,blob:row.blob,...identity(raw),complete_read:true});
  }
  const input={parent_workflow:values.parent_workflow,
    native_workflow:values.native_producer.complete_files[".github/workflows/hia-legacy-f32-leaf202-affinity3434-native.yml"],
    profile:values.profile,producer:values.native_producer,production_publication:packet.production_publication};
  if(input.parent_workflow!==packet.complete_original_parent_workflow
     || input.native_workflow!==packet.complete_original_native_workflow)
    throw Error("whole original workflow byte bindings");
  const build=new Function("return ("+packet.complete_generator+");")()(input,identity,H);
  if(JSON.stringify(build)!==JSON.stringify(packet.complete_build))
    throw Error("whole deterministic workflow generator result differs");
  const result=new Function("return ("+packet.complete_source_reviewer+");")()(input,build,identity,H);
  const raw=JSON.stringify(result,null,2)+"\n";
  if(JSON.stringify(identity(raw))!==JSON.stringify(packet.complete_author_review_identity))
    throw Error("whole source review report identity");
  if(JSON.stringify(result)!==JSON.stringify(packet.complete_author_review))
    throw Error("whole source review object differs");
  const d=packet.complete_reviewer_source_derivation;
  const preserved=H.replay(d.complete_original,d.ledger,packet.complete_source_reviewer);
  return {schema:"heptatorch.active122.independent-workflow-replay.v1",
    status:"PASS_COMPLETE_SOURCE_ONLY_INDEPENDENT_WORKFLOW_REPLAY",
    complete_dependency_readbacks:readbacks,
    entire_generator_output_equal:true,complete_source_review:result,
    complete_author_review_identity:identity(raw),original_reviewer_failure_preserved:true,
    corrected_reviewer_whole_inverse:preserved,
    original23_profile_files_unchanged:true,original36_step_workflow_unchanged:true,
    new_workflow_executed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
    qualification:"HOLD"};
}