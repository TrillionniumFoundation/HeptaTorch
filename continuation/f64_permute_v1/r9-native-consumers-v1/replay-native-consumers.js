// Finite exact R9 permute native-consumer replay over the actual R8 parent. No HIA graph or native execution.
function createJointNativeConsumerReplay(U) {
  "use strict";
  function requireTrue(v,m){if(!v)throw Error(m);}
  async function run(I,readWhole,capture) {
    const admitted={},observations=[];
    for(const role of Object.keys(I.sources).sort()){
      const pin=I.sources[role];
      const raw=await readWhole(pin);
      requireTrue(typeof raw==="string","whole callback text: "+role);
      const actual=U.identity(raw);
      for(const k of ["blob_sha","bytes","sha256"])requireTrue(actual[k]===pin[k],"complete input "+role+" "+k);
      admitted[role]={pin,raw};
      observations.push({role,path:pin.path,identity:actual,complete_read:true});
    }
    const D=new Function("U",admitted["derive-native"].raw+";return createJointNativeConsumerDeriver(U);")(U);
    const M=new Function("D",admitted["derive-map-ci"].raw+";return createJointNativeMapDeriver(D);")(D);
    const B={source:admitted["before SOURCE"],native:admitted["before native"],
      sourceMap:admitted["before SourceMap"],fresh:admitted["before fresh"],workspace:admitted["before workspace"],
      workflow:admitted["before workflow"],ciMap:admitted["before CIMap"],files:{}};
    for(const role of I.before_python_roles)B.files[role]=admitted["before "+role];
    requireTrue(I.schema==="heptatorch.r9-permute.fixed-native-consumer-input.v1","exact R9 native replay input");
    const X={source:admitted["new SOURCE"],checker:admitted["new SOURCE checker"],
      consumer:admitted["new consumer checker"],consumerEvidence:admitted["consumer evidence"],
      planManifest:admitted["new plan manifest"],unit49:admitted["new unit49"],
      lineage:admitted["new SOURCE lineage"],auditComponent:admitted["audit component"],
      permuteComponent:admitted["permute component"],permuteFiniteReturn:admitted["permute finite return"],
      permutePeerReview:admitted["permute peer review"],
      metadata_fields:I.metadata_fields,current_delta:I.current_delta,
      parent_publication:I.parent_publication,source_publication:I.source_publication,source_tree:I.source_tree,
      composition_input_path:I.composition_input_path};
    const s=JSON.parse(X.source.raw),old=JSON.parse(B.source.raw),ci=JSON.parse(X.consumerEvidence.raw);
    requireTrue(D.equal(ci.before,B.files["check_consumers.py"].pin)&&D.equal(ci.after,X.consumer.pin)&&
      ci.complete_before===B.files["check_consumers.py"].raw&&ci.complete_after===X.consumer.raw,
      "whole strict consumer before and after bytes");
    requireTrue(D.equal(ci.whole_source_contract,X.source.pin)&&D.equal(ci.complete_main_counts,s.complete_counts)&&
      D.equal(ci.complete_probe_counts,s.qualification_only_counts),"exact strict consumer source and two measured populations");
    requireTrue(s.permute_revision.constructor_input.path===I.composition_input_path,"exact current R9 composition trigger");
    for(const key of I.metadata_fields)requireTrue(!(key in old)&&key in s,"three newly bound SOURCE metadata fields");
    const si=JSON.parse(admitted["new SOURCE interface"].raw),finite=JSON.parse(X.permuteFiniteReturn.raw);
    requireTrue(D.equal(si.complete_counts,s.complete_counts)&&D.equal(si.permute_revision,s.permute_revision)&&
      si.source_checks===23765&&finite.metadata_checks===6042&&finite.consumer_checks===133&&finite.checks===12933,
      "whole SOURCE interface and independently replayed producer populations");
    const changed=s.complete_units.filter(r=>!D.equal(r,old.complete_units.find(v=>v.name===r.name)));
    requireTrue(D.equal(changed.map(r=>r.name),I.current_delta.changed_units)&&changed.length===3&&
      D.equal(s.permute_revision.replacement_names,I.current_delta.replacement_names)&&
      I.current_delta.new_call_sites===41&&I.current_delta.new_external_call_sites===37&&
      I.current_delta.new_whole_body_moves===0&&I.current_delta.whole_unchanged_units===61,
      "exact six-function three-unit immediate SOURCE delta");
    const snapshot=JSON.parse(admitted["actual SOURCE snapshot receipt"].raw);
    requireTrue(snapshot.schema==="heptatorch.r9-permute.native-actual-source-snapshot-guard.v1"&&
      snapshot.source_commit.sha===I.source_publication&&snapshot.source_commit.tree.sha===I.source_tree&&
      snapshot.source_commit.parents.length===1&&snapshot.source_commit.parents[0].sha===I.canonical_before_commit&&
      snapshot.canonical_before_commit.sha===I.canonical_before_commit&&snapshot.all_recursive_tree_hashes_verified===true&&
      snapshot.complete_actual_path_checks.length===47&&snapshot.complete_SOURCE_after_paths===19&&
      snapshot.complete_native_before_paths===28,"actual GitHub SOURCE snapshot and every native-before path");
    requireTrue(I.parent_publication==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&I.parent_publication===s.permute_revision.parent_source_publication&&
      I.source_publication==="1ebef4628e0cc59b9d06803c79077cc79edc4188"&&
      D.equal(s.permute_revision.parent_source_contract,B.source.pin),"exact actual R8 canonical before and R9 SOURCE publication");
    const core=D.deriveCore(B,X),map=M.deriveMap(B,X,core),nativeCI=M.deriveCI(B,X,core,map);
    const outputs=[...Object.values(core.out),map,...nativeCI.files];
    for(const role of ["activation_controls.py","activation_workspace_controls.py","common.py","compile_unit49.py","native_gate.py","run.py","state_copy_join.py","state_copy_reference.py"])
      requireTrue(core.out[role].raw===B.files[role].raw,"entire executed R8 baseline body preserved "+role);
    requireTrue(D.equal(JSON.parse(core.native.raw).regression_population,JSON.parse(B.native.raw).regression_population)&&
      D.equal(JSON.parse(core.native.raw).qualification,JSON.parse(B.native.raw).qualification),"original native population and no qualification transfer");
    requireTrue(outputs.length===23&&new Set(outputs.map(o=>o.pin.path)).size===23,"complete twenty-three current consumer roles");
    requireTrue(outputs.length===I.production.length,"exact production roster count");
    const checks=[];
    for(const o of outputs){
      const row=I.production.find(r=>r.path===o.pin.path);
      requireTrue(row&&D.equal(row.after,o.pin),"exact produced identity "+o.role);
      const actual=admitted["after "+o.role].raw;
      requireTrue(actual===o.raw,"entire produced bytes "+o.role);
      requireTrue(D.equal(row.before,o.derivation.before),"exact original before "+o.role);
      checks.push({role:o.role,path:o.pin.path,whole_after_equal:true,complete_inverse_preserved:true,before:row.before,after:row.after});
    }
    const derivation={
      schema:"heptatorch.r9-permute.complete-native-consumer-derivation.v1",
      input_contract:I.schema,
      complete_actual_main_counts:core.complete_actual_main_counts,
      complete_actual_probe_counts:core.complete_actual_probe_counts,
      complete_actual_inverse_census:core.complete_actual_inverse_census,
      files:outputs.map(o=>{
        const d=D.copy(o.derivation);
        if(d.kind==="JSON"){
          requireTrue(d.original_encoding_is_canonical===true,"actual original canonical encoding "+o.role);
          const oldRaw=admitted["before "+o.role]?.raw ||
            ({ "native contract":B.native, "source/native consumer map":B.sourceMap,
               "fresh toolchain contract":B.fresh, "workspace toolchain contract":B.workspace,
               "native CI integration":B.ciMap }[o.role]||{}).raw;
          requireTrue(typeof oldRaw==="string"&&D.encode(D.apply(JSON.parse(o.raw),d.edits,true))===oldRaw,"complete original JSON UTF8 inverse "+o.role);
          delete d.complete_raw_edit;
          d.exact_raw_inverse="canonical original encoding verified from the complete original bytes; inverse all complete JSON field edits then encode";
        }
        return d;
      }),
      actual_CPython:false,actual_native:false,actual_compiler:false,ref_writes:false
    };
    const raw=D.encode(derivation);
    if(capture)await capture("complete_derivation",raw);
    requireTrue(raw===admitted["expected derivation"].raw,"entire expected derivation equality");
    const result={
      schema:"heptatorch.r9-permute.native-consumer-replay.v1",
      status:"PASS_FINITE_COMPLETE_NATIVE_CONSUMER_SOURCE_REPLAY_ONLY",
      complete_input_reads:observations,
      complete_production_checks:checks,
      production_count:outputs.length,
      complete_actual_main_counts:core.complete_actual_main_counts,
      complete_actual_probe_counts:core.complete_actual_probe_counts,
      complete_actual_inverse_census:core.complete_actual_inverse_census,
      complete_derivation_identity:U.identity(raw),
      existing_seven_whole_function_moves:core.existing_whole_moves,
      exact_current_changed_units:core.immediate_changed_units,
      exact_current_changed_functions:s.permute_revision.replacement_names,
      changed_production_count:outputs.filter(o=>o.pin.blob_sha!==o.derivation.before.blob_sha).length,
      whole_unchanged_production_count:outputs.filter(o=>o.pin.blob_sha===o.derivation.before.blob_sha).length,
      unit49_HIA_unchanged:true,unit49_diagnostic_unchanged:core.unit49_diagnostic_unchanged,
      common_unchanged:core.common_unchanged,
      source_publication:I.source_publication,complete_aggregate_before:old.complete_source_identity,
      complete_aggregate_after:s.complete_source_identity,call_delta:41,external_call_delta:37,all_original_call_targets_and_multiplicities_preserved:false,
      whole_expected_derivation_equal:true,
      standalone_step_count:14,
      standalone_run_scalar_count:11,
      preserved:["same-run complete SOURCE","exact three-field activation","prepare before original source_admission","three fresh toolchain phases","exact current unit49 isolated compile","two full cold images","55 native cases per cold","17 owned-entry cases","41 reference cases and 82 comparisons","all original stack/image/source/process limits","full original failure outputs"],
      old_qualification_transferred:false,actual_CPython:false,actual_native:false,actual_compiler:false,actual_Torch:false,ref_writes:false
    };
    if(capture)await capture("complete_replay_return",D.encode(result));
    return result;
  }
  return {run};
}
