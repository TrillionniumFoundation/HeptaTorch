function buildCanonical91Owned141Input(originalRaw, assembly, planCode, exerciseCode, sourceInputsLocator, identity) {
  const need=(x,m)=>{if(!x)throw Error("canonical91 input: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const original=JSON.parse(originalRaw),fixed={bytes:253715,sha256:"40f32aab32cc91dddc3a0a706f9fc1e3b1b8ef58f10ecd9477cfa8318659b3c9"};
  need(eq(identity(originalRaw),fixed)&&JSON.stringify(original)===originalRaw,"complete immutable original active122 input");
  need(assembly.complete_original_runner===original.complete_runner,"assembly derives complete original122 runner");
  need(eq(identity(planCode),{bytes:5822,sha256:"45e6d16a2b6db67546f3ac7022a5cae0004ebc3f53b87f76452873c6bbb603ab"}),"whole independent plan");
  need(eq(identity(exerciseCode),{bytes:14585,sha256:"b03898026b7697036d82aabbc7e4c9da84683b073b47da3fd49e1bbd6963bed8"}),"whole actual-state observer");
  const plan=new Function("return ("+planCode+");")()();
  const doc=JSON.parse(originalRaw),ledger=[];let raw=originalRaw;
  function set(key,value) {
    const exists=Object.hasOwn(doc,key),next=JSON.parse(JSON.stringify(doc));next[key]=value;
    const nextRaw=JSON.stringify(next),before=exists?JSON.stringify(key)+":"+JSON.stringify(doc[key]):"}",after=exists?JSON.stringify(key)+":"+JSON.stringify(value):","+JSON.stringify(key)+":"+JSON.stringify(value)+"}";
    const offset=exists?raw.indexOf(before):raw.length-1;
    need(offset>=0&&raw.slice(offset,offset+before.length)===before,"entire source interval "+key);
    if(exists)need(raw.indexOf(before,offset+before.length)===-1,"unique whole field interval "+key);
    const derived=raw.slice(0,offset)+after+raw.slice(offset+before.length);
    need(derived===nextRaw,"whole JSON source regenerated "+key);
    need(derived.slice(0,offset)+before+derived.slice(offset+after.length)===raw,"whole coordinate inverse "+key);
    if(exists)need(derived.indexOf(after)===offset&&derived.indexOf(after,offset+after.length)===-1&&derived.replace(after,before)===raw,"whole global inverse "+key);
    ledger.push({key,operation:exists?"replace-complete-top-level-field":"append-complete-top-level-field",offset,before,after,original:identity(raw),derived:identity(derived),whole_coordinate_inverse:true,whole_unique_field_inverse:exists?true:null});
    doc[key]=value;raw=derived;
  }
  set("schema","heptatorch.current3434.canonical91-owned141.complete-public-input.v1");
  set("status","READY_COMPLETE3434_CANONICAL91_OWNED141_EXECUTION_PENDING");
  set("complete_runner",assembly.complete_runner);
  set("complete_runner_derivation",assembly.complete_runner_derivation);
  set("complete_runner_generator",assembly.complete_runner_generator);
  set("qualification",{
    original_active122_preparation_qualification_preserved:original.qualification,
    complete_original_input:fixed,
    exact3434_HIA_source_and_all_original_runtime_limits_preserved:true,
    all122_original_symbolic_commands_retained_in_original_order:true,
    first47_complete_original_public_frames_expected_unchanged:true,
    later_original_b_gradient_role_uses_actual_new_publication_generation:true,
    original_mathematics_16refusals_29tensor_observations_and_cleanup_preserved:true,
    normal39_additional_commands:39,
    combined_public_commands:161,
    original_refusals:16,
    additional_closed_token_refusals:5,
    combined_refusals:21,
    owned141_payload_references_acquired:2,
    all_original_Session_engine_capture_delta_empty_Owner_code_unchanged:true,
    no_Owner_injection_or_internal_HIA_invocation_added:true,
    source_HIA_modified:false,
    actual_new_public_trace_pending:true,
    actual_HIA_execution:false,
    actual_native:false,
    actual_Torch:false,
    original_failures_and_complete_execution_reports_preserved:true,
    final_qualification:"HOLD"
  });
  set("complete_public_reference_plan_generator",planCode);
  set("complete_public_reference_exercise",exerciseCode);
  const pins=JSON.parse(JSON.stringify(original.fixed_code_identities));
  pins.complete_runner=identity(assembly.complete_runner);
  pins.complete_runner_generator=identity(assembly.complete_runner_generator);
  pins.complete_public_reference_plan_generator=identity(planCode);
  pins.complete_public_reference_exercise=identity(exerciseCode);
  set("fixed_code_identities",pins);
  set("canonical91_owned141_extension",{
    schema:"heptatorch.current3434.canonical91-owned141.source-only-extension.v1",
    complete_fixed_source_evidence:sourceInputsLocator,
    complete_plan:plan,
    insertion:"After all first-round gradient getters and observations, before original ordinal47 Owner-first-backward-all-gradients audit and before original first clear. Extra39 commands are contiguous; the original122 symbolic commands retain their relative order.",
    canonical91:"Repeated low-rank91 publishes the same canonical public root without acquiring a second public reference. Closing the last root leaves the original private gradient binding alive; later91 retires the old Tensor slot and publishes a new complete generation handle.",
    owned141:"Two ordinary same-canonical-Softmax-edge141 requests each return one owned payload reference to the same seed Tensor. The response header owns no extra reference. This bounded identity operation is not a general backward calculation.",
    drop202:"Original202/action4 consumes one public reference. Two acquired references are dropped independently, leaving the canonical root; closing that root retains the private binding. No202/action5 alias request is substituted.",
    slot_generation:"Predict first eligible free Tensor slot from the whole actual pre-state, including the just-retired old row; selected prior generation increments by one. Same slot is not assumed. Compare every Owner byte against the original-writer field delta.",
    original_later_handle_substitution:"The original held b.grad role is updated after each actual successful republication. Original raw frames after the insertion are not claimed identical where they contain the replaced handle generation.",
    source:plan.whole_source,
    complete_original122_input:fixed,
    code_generation_only:true,
    source_model_execution:false,native_execution:false,Torch_execution:false,
    requires_independent_review_before_any_actual_execution:true,
    qualification:"HOLD"
  });
  const preservedKeys=["complete_case","complete_reference","complete_executor","complete_reverse_reference","complete_source_parser","complete_original_engine","complete_original_session","complete_original_byte_delta","complete_tensor_capture","complete_original_final_empty_Owner_reader","complete_legacy_inline_work_reader","complete_source_index","complete_source_composition_report"];
  const preserved=preservedKeys.map(key=>{need(eq(doc[key],original[key]),"whole original input preserved "+key);const serialized=typeof original[key]==="string"?original[key]:JSON.stringify(original[key]);return {key,...identity(serialized),whole_original_equal:true};});
  need(eq(doc.fixture_identity,original.fixture_identity)&&eq(doc.reference_identity,original.reference_identity),"fixture/math identities unchanged");
  for(const[key,pin]of Object.entries(doc.fixed_code_identities))need(eq(identity(doc[key]),pin),"all exact executable-source pins "+key);
  let reversed=raw;
  for(const e of [...ledger].reverse()){
    need(eq(identity(reversed),e.derived)&&reversed.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse current interval "+e.key);
    reversed=reversed.slice(0,e.offset)+e.before+reversed.slice(e.offset+e.after.length);
    need(eq(identity(reversed),e.original),"complete inverse original identity "+e.key);
  }
  need(reversed===originalRaw&&JSON.stringify(doc)===raw,"all complete field edits recover immutable original input");
  return {schema:"heptatorch.current3434.canonical91-owned141.complete-input-assembly.v1",complete_original_input:originalRaw,original:fixed,complete_input:raw,input:identity(raw),whole_source_transactions:ledger,complete_preserved_fields:preserved,all_source_transactions_reversed_to_original:true,code_only:true,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}