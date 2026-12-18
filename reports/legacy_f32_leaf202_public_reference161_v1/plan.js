function makeCanonical91Owned141ExtensionPlan() {
  const role = name => "$" + "{" + name + "}";
  const events = [], add = (label, words, extra={}) => events.push({
    ordinal:events.length, label:"public-reference:"+label, complete_words:words.map(String),
    expected_status:0, ...extra
  });
  const observe = (stem,name,opcode=202,kind="gradient") => {
    add(stem+":query",[opcode,1,2,role(name),0,0,0,0],{kind:"query",tensor_role:name,capture_kind:kind,readonly:true});
    add(stem+":read",[opcode,1,3,role(name),0,0,0,0],{kind:"read",tensor_role:name,capture_kind:kind,readonly:true});
  };
  add("canonical-duplicate91",[91,role("leaf"),0,0,0,0,0,0],{kind:"canonical_duplicate",bind_result:"duplicate",readonly:true});
  observe("canonical-original","original");
  observe("canonical-duplicate","duplicate");
  add("canonical-last-drop",[202,1,4,role("gradient"),0,0,0,0],{kind:"drop_bound",before_count:1,after_count:0});
  add("closed-canonical-query",[202,1,2,role("original"),0,0,0,0],{kind:"closed_refusal",expected_status:1,readonly:true});
  add("closed-canonical-read",[202,1,3,role("duplicate"),0,0,0,0],{kind:"closed_refusal",expected_status:1,readonly:true});
  add("republish-after-canonical-close",[91,role("leaf"),0,0,0,0,0,0],{kind:"republish",bind_result:"gradient",replace_original_held:true});
  observe("republished","gradient");
  add("old-generation-query",[202,1,2,role("original"),0,0,0,0],{kind:"closed_refusal",expected_status:1,readonly:true});
  add("republished-duplicate91",[91,role("leaf"),0,0,0,0,0,0],{kind:"canonical_duplicate",bind_result:"renewed_duplicate",readonly:true});
  events.push({ordinal:events.length,label:"create:owned141-edge-input",complete_words:null,expected_status:0,kind:"constructor",constructor_role:"owned141-edge-input",bind_result:"edge_input"});
  add("edge-input-enable",[202,1,1,role("edge_input"),0,0,0,0],{kind:"enable",expected_value_role:"edge_input"});
  add("same-edge-softmax",[21,20,role("edge_input"),1,0,0,0,0],{kind:"softmax",bind_result:"edge",register_result:true});
  observe("same-edge","edge",147,"softmax");
  add("owned141-acquire-first",[141,role("edge"),role("gradient"),role("edge"),0,1,0,0],{kind:"owned_acquire",bind_result:"owned_first",before_count:1,after_count:2,expected_payload_references:1,header_owns_reference:false});
  observe("owned-first","owned_first");
  add("owned141-acquire-second",[141,role("edge"),role("gradient"),role("edge"),0,1,0,0],{kind:"owned_acquire",bind_result:"owned_second",before_count:2,after_count:3,expected_payload_references:1,header_owns_reference:false});
  observe("owned-second","owned_second");
  add("drop-first-owned141-reference",[202,1,4,role("owned_first"),0,0,0,0],{kind:"drop_bound",before_count:3,after_count:2,consume_owned_reference:"owned_first"});
  observe("remaining-owned-second","owned_second");
  add("drop-second-owned141-reference",[202,1,4,role("owned_second"),0,0,0,0],{kind:"drop_bound",before_count:2,after_count:1,consume_owned_reference:"owned_second"});
  observe("remaining-canonical","gradient");
  add("last-canonical-drop-after-owned",[202,1,4,role("gradient"),0,0,0,0],{kind:"drop_bound",before_count:1,after_count:0});
  add("closed-owned-query",[202,1,2,role("owned_second"),0,0,0,0],{kind:"closed_refusal",expected_status:1,readonly:true});
  add("closed-owned-read",[202,1,3,role("renewed_duplicate"),0,0,0,0],{kind:"closed_refusal",expected_status:1,readonly:true});
  add("restore-canonical-for-original-lifecycle",[91,role("leaf"),0,0,0,0,0,0],{kind:"republish",bind_result:"gradient",replace_original_held:true});
  observe("restored-canonical","gradient");
  add("release-same-edge",[147,1,5,role("edge"),0,0,0,0],{kind:"cleanup_extra",tensor_role:"edge"});
  add("release-edge-input",[147,1,5,role("edge_input"),0,0,0,0],{kind:"cleanup_extra",tensor_role:"edge_input"});
  add("complete-Owner-after-extra-lifecycle",[53,0,0,0,0,0,0,0],{kind:"audit",expected_value:"1",readonly:true});
  if(events.length!==39)throw Error("declared39 extra complete public commands");
  const constructor={dtype:0,shape:[3,2],strides:[2,1],offset:0,storage_elements:6,physical_hex:"00000000".repeat(6),logical_values:[0,0,0,0,0,0],requires:0};
  return {
    schema:"heptatorch.current3434.canonical91-owned141.normal-public-extension-plan.v1",
    status:"SOURCE_PLAN_EXECUTION_PENDING",
    whole_source:{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},
    base_profile:"original-active122",
    insertion_before_original_ordinal:47,
    original_commands_retained_in_original_order:122,
    original_refusals_preserved:16,
    original_tensor_observations_preserved:29,
    additional_public_commands:39,
    combined_public_commands:161,
    additional_closed_token_refusals:5,
    combined_refusals:21,
    extra_tensor_query_read_pairs:9,
    initial_roles:{leaf:"b",gradient:"first-gradient:b",original:"first-gradient:b"},
    constructor,
    expected_gradient:{dtype:0,shape:[3,2],strides:[2,1],logical_hex:"0080183f0080c5bf008013bf0080ae3f0080093f008080bf",requires_grad:"0"},
    expected_softmax:{dtype:0,shape:[3,2],strides:[2,1],logical_hex:"0000003f".repeat(6),requires_grad:"1",graph_operation:20},
    events,
    expected_public_count_trace:[1,1,0,1,1,2,3,2,1,0,1],
    owned141_payload_references_acquired:2,
    owned141_payload_references_released:2,
    canonical_publications_closed:2,
    canonical_republications:2,
    HIA_source_modified:false,
    source_model_executed:false,
    native_executed:false,
    Torch_executed:false,
    final_qualification:"HOLD",
    limits:"All original per-entry VM, native transport, process, memory and source-admission limits are inherited unchanged. Actual new entry-trial count must be recorded; no assumed one-growth count is transferred."
  };
}