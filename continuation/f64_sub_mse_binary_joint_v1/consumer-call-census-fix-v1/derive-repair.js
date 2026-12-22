// Four stale call-count literals only. No HIA, SOURCE/native contract, or acceptance changes.
// All input records are complete raw text with fixed path/Git/bytes/SHA-256 identities.
function createR4ConsumerCallCensusRepair(D) {
  "use strict";
  const {copy,equal,encode,full,jsonFile,textFile}=D;
  function need(ok,message){if(!ok)throw Error(message);}
  function derive(B,proof) {
    const S=JSON.parse(full(B.source,"frozen R4 SOURCE"));
    const N=JSON.parse(full(B.native,"frozen R4 native"));
    const oldMap=JSON.parse(full(B.map,"current canonical SourceMap"));
    const delta=JSON.parse(full(proof,"whole four-literal inverse"));
    const consumer=D.refreshConsumerCensus(B.source,B.consumer);
    need(consumer.derivation.edits.length===4,"exactly four stale numeric literals");
    need(equal(delta.after.pin,consumer.pin)&&delta.after.complete_body===consumer.raw
         &&equal(delta.before.pin,B.consumer.pin)&&delta.before.complete_body===B.consumer.raw,
         "complete checker inverse binds both bodies");
    need(equal(S.packing_strategy,N.packing_strategy),"whole SOURCE/native packing strategy already equal");
    need(equal(S.complete_inverse_layers.current_to4005_scalar,
          {replacements:12,additions:0,exact_edits:26,unchanged_body_moves:1}),
         "unchanged complete current inverse census");
    need(!("check_consumers.py" in N.local_inputs)&&Object.keys(N.local_inputs).length===14,
         "native template has no consumer-checker body dependency");
    need(N.strict_external_call_limit===32768&&S.limits.strict_external_calls===32768
         &&equal(N.packing_limits,{functions:256,blocks:2560,instructions:8192})
         &&N.original_source_object_stack_limits.blocks_per_function===256
         &&N.original_source_object_stack_limits.stack_path_bytes===8384512
         &&N.original_source_object_stack_limits.stack_bytes===8388608,
         "all original hard compiler and stack bounds");
    const m=copy(oldMap);
    need(equal(m.consumer_checker,B.consumer.pin),"old map consumer");
    m.consumer_checker=copy(consumer.pin);
    const row=m.canonical_before_after_bindings.filter(x=>x.role==="consumer checker");
    need(row.length===1&&equal(row[0].after,B.consumer.pin),"one canonical checker after row");
    row[0].after=copy(consumer.pin);
    need(equal(m.consumer_inverse_census_correction.strict_consumer,B.consumer.pin),
         "original cumulative-census checker bound");
    m.consumer_inverse_census_correction.strict_consumer=copy(consumer.pin);
    m.consumer_call_census_correction={
      fixed_actual_source:copy(B.source.pin),before_map:copy(B.map.pin),
      before_consumer:copy(B.consumer.pin),strict_consumer:copy(consumer.pin),
      complete_literal_inverse:copy(proof.pin),
      exact_actual_main:copy(S.complete_counts),exact_actual_probe:copy(S.qualification_only_counts),
      unchanged_complete_inverse_census:copy(S.complete_inverse_layers.current_to4005_scalar),
      source_and_native_contracts_unchanged:true,all_other_consumer_bytes_preserved:true,
      full_packing_equality_and_hard_limits_unchanged:true,
      actual_CPython:false,actual_native:false,qualification_granted:false
    };
    const map=jsonFile(B.map,m,"source/native consumer map");
    const fresh0=JSON.parse(full(B.fresh,"current fresh configuration"));
    const work0=JSON.parse(full(B.workspace,"current workspace configuration"));
    function update(config) {
      need(equal(config.consumer_checker,B.consumer.pin)&&equal(config.consumer_map,B.map.pin),
           "complete current config bindings");
      config.consumer_checker=copy(consumer.pin);config.consumer_map=copy(map.pin);
    }
    const fresh=copy(fresh0);update(fresh);
    const F=jsonFile(B.fresh,fresh,"fresh toolchain contract");
    const work=copy(work0);update(work);
    need(equal(work.original_fresh_toolchain_contract,B.fresh.pin),"workspace bound original fresh config");
    work.original_fresh_toolchain_contract=copy(F.pin);
    const W=jsonFile(B.workspace,work,"workspace toolchain contract");
    const restored=copy(work);
    for(const k of ["activation_controller","activation_controls","active_repository"])
      restored[k]=copy(fresh[k]);
    delete restored.original_fresh_toolchain_contract;delete restored.checkout_layout;
    need(encode(restored)===F.raw,"actual workspace bind_config whole inverse preserved");
    const workflow=textFile(B.workflow,[
      {label:"fixed strict consumer",before:B.consumer.pin.sha256,after:consumer.pin.sha256,count:1},
      {label:"complete canonical SourceMap",before:B.map.pin.sha256,after:map.pin.sha256,count:1},
      {label:"same-run fresh toolchain config",before:B.fresh.pin.sha256,after:F.pin.sha256,count:8}
    ],"standalone14 workflow");
    need((workflow.raw.match(/^      - name:/gm)||[]).length===14
      &&(workflow.raw.match(/^        run: \|/gm)||[]).length===11,
      "all original fourteen steps and eleven scripts remain");
    const ci0=JSON.parse(full(B.ci,"current CIMap")),ci=copy(ci0);
    need(equal(ci.source_native_map,B.map.pin)&&equal(ci.standalone_workflow,B.workflow.pin),"whole old CI bindings");
    ci.source_native_map=copy(map.pin);ci.standalone_workflow=copy(workflow.pin);
    ci.combined_workflow.activation_config=copy(W.pin);
    ci.combined_workflow.toolchain_phases_config=copy(F.pin);
    ci.files["toolchain-contract.json"]=copy(F.pin);
    ci.files["toolchain-workspace-contract.json"]=copy(W.pin);
    const CI=jsonFile(B.ci,ci,"native CI integration");
    const p=JSON.parse(full(B.public,"current public contract")),down=JSON.parse(full(B.downstream,"current combined inputs"));
    need(equal(p.source_native_consumer_map,B.map.pin)
       &&equal(p.basis_files[B.map.pin.path],B.map.pin),"public whole SOURCE basis requires canonical map cascade");
    need(equal(down.source_native_consumer_map,B.map.pin)
      &&equal(down.original_toolchain_configuration,B.fresh.pin)
      &&equal(down.workspace_configuration,B.workspace.pin),"combined map/config bindings need same atomic cascade");
    const sourceRows=down.source_files.filter(r=>r.path===B.map.pin.path);
    need(sourceRows.length===1&&equal(sourceRows[0],B.map.pin),"exact combined SOURCE row");
    const replacementRows=[
      {role:"consumer checker",before:B.consumer.pin,after:consumer.pin,sha256_occurrences:1},
      {role:"SourceMap",before:B.map.pin,after:map.pin,sha256_occurrences:1},
      {role:"fresh config",before:B.fresh.pin,after:F.pin,sha256_occurrences:3},
      {role:"workspace config",before:B.workspace.pin,after:W.pin,sha256_occurrences:5}
    ];
    for(const r of replacementRows)
      need(B.combined.raw.split(r.before.sha256).length-1===r.sha256_occurrences,
           "whole combined workflow exact native dependency count: "+r.role);
    for(const r of replacementRows)
      need(!B.publicSource.raw.includes(r.before.sha256),"public SOURCE has no direct native checker/config pin");
    const changed=[consumer,map,F,W,workflow,CI];
    return {
      schema:"heptatorch.r4.consumer-call-census-complete-repair.v1",
      status:"SOURCE_ONLY_READY_FOR_ATOMIC_PUBLIC_DEPENDENCY_CASCADE",
      files:changed,
      unchanged_source:B.source.pin,unchanged_native:B.native.pin,
      exact_actual_main:copy(S.complete_counts),exact_actual_probe:copy(S.qualification_only_counts),
      unchanged_inverse_census:copy(S.complete_inverse_layers.current_to4005_scalar),
      dependency_handoff:{
        public_before:B.public.pin,combined_before:B.combined.pin,
        downstream_inputs_before:B.downstream.pin,public_source_workflow_before:B.publicSource.pin,
        combined_native_identity_replacements:replacementRows,
        public_fields_requiring_root_cascade:["source_native_consumer_map","basis_files["+B.map.pin.path+"]"],
        downstream_fields_requiring_root_cascade:["source_native_consumer_map","source_files[path="+B.map.pin.path+"]","original_toolchain_configuration","workspace_configuration"],
        current_public_E_and_diagnostic_pins_are_not_assumed_unchanged:true,
        atomic_root_publication_required:true,no_checker_override_introduced:true
      },
      actual_CPython:false,actual_native:false,actual_compiler:false,qualification_granted:false,ref_write:false
    };
  }
  return {derive};
}
