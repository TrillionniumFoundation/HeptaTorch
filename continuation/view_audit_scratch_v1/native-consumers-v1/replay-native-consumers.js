// Finite exact R8 view-audit-scratch native-consumer replay. No HIA graph or native execution.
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
    const X={source:admitted["new SOURCE"],checker:admitted["new SOURCE checker"],
      consumer:admitted["new consumer checker"],consumerEvidence:admitted["consumer evidence"],
      planManifest:admitted["new plan manifest"],unit49:admitted["new unit49"],
      lineage:admitted["new SOURCE lineage"],auditComponent:admitted["audit component"],
      auditAfterFunction:admitted["audit after function"],
      unit53Before:admitted["before unit53"],unit53:admitted["new unit53"],
      metadata_fields:I.metadata_fields,current_delta:I.current_delta,
      parent_publication:I.parent_publication,source_publication:I.source_publication,composition_input_path:I.composition_input_path};
    const s=JSON.parse(X.source.raw),old=JSON.parse(B.source.raw),ci=JSON.parse(X.consumerEvidence.raw);
    requireTrue(D.equal(ci.actual_counts,s.complete_inverse_layers.current_to4005_scalar),"strict consumer census is actual SOURCE census");
    requireTrue(ci.checker_after.blob_sha===X.consumer.pin.blob_sha,"strict consumer proof identity");
    requireTrue(s.source_composition.constructor_input.path===I.composition_input_path,"actual composition input trigger path");
    for(const key of I.metadata_fields)requireTrue(!(key in old)&&key in s,"new actual joint metadata field");
    const sm=JSON.parse(admitted["new SOURCE interface map"].raw),si=JSON.parse(admitted["new SOURCE interface"].raw);
    requireTrue(D.equal(sm.source,X.source.pin)&&D.equal(sm.checker,X.checker.pin),"actual final SOURCE interface map");
    requireTrue(D.equal(sm.complete_counts,s.complete_counts)&&D.equal(si.complete_counts,s.complete_counts),"measured main counts agree across complete SOURCE inputs");
    requireTrue(si.source_checks===I.current_delta.full_source_composition_checks,"actual author composition assertion count");
    requireTrue(D.equal(Object.fromEntries(["path","blob_sha","bytes","sha256"].map(k=>[k,sm.required_new_authored_dependency[k]])),X.auditComponent.pin)&&
      sm.required_new_authored_dependency.publication==="5db88c2d76ae668dad9d7999ff5268e6b433301f","new complete authored view-audit component and actual publication");
    requireTrue(sm.finite_source_evidence.composition_checks===si.source_checks&&
      D.equal(sm.relative_current_R7,{changed_units:["main_callforward_3908_v1_53"],whole_unchanged_units:63,replacements:1,exact_edits:2,additions:0,moves:0,complete_parent_plan_unit_aggregate_inverse:true,full_earlier_inverse_chain_preserved:true,parameter_reply_unit54:s.complete_units.find(r=>r.name==="main_callforward_3908_v1_54"),old_unit53:old.complete_units.find(r=>r.name==="main_callforward_3908_v1_53"),new_unit53:s.complete_units.find(r=>r.name==="main_callforward_3908_v1_53")}),"whole source-core map agrees with immediate single-function revision");
    const cv=s.complete_inverse_layers.current_to4005_scalar;
    requireTrue(D.equal(sm.cumulative_inverse,{replacements:cv.replacements,exact_edits:cv.exact_edits,additions:cv.additions,moves:cv.unchanged_body_moves}),"exact seven-move SOURCE interface census");
    const changed=s.complete_units.filter(r=>!D.equal(r,old.complete_units.find(v=>v.name===r.name)));
    const exactChanged=changed.map(r=>({...r,before:old.complete_units.find(v=>v.name===r.name)}));
    requireTrue(D.equal(exactChanged,I.current_delta.changed_units),"complete physical current changed units");
    const pr=s.view_audit_scratch_revision;
    requireTrue(I.current_delta.replacements===1&&I.current_delta.exact_edits===pr.appended_exact_edits&&
      I.current_delta.additions===pr.new_functions&&I.current_delta.new_cross_unit_moves===pr.new_moves&&
      I.current_delta.whole_unchanged_units===63&&changed.length===1&&
      I.current_delta.complete_unchanged_functions===4032&&I.current_delta.existing_whole_moves===7&&
      D.equal(I.current_delta.changed_functions,["halfclone2806_global_dtype_audit"])&&
      I.current_delta.call_delta===0&&I.current_delta.exact_edits===2,"actual immediate one replacement/two edits/no call or move delta/sixty-three whole unchanged");
    const snapshot=JSON.parse(admitted["actual SOURCE snapshot receipt"].raw);
    requireTrue(snapshot.schema==="heptatorch.view-audit-scratch.actual-source-snapshot-readback.v1"&&
      snapshot.actual_GitHub_commit_and_tree_readback===true&&
      snapshot.source_publication===I.source_publication&&snapshot.source_tree===I.source_tree&&
      /^[0-9a-f]{40}$/.test(I.source_publication)&&/^[0-9a-f]{40}$/.test(I.source_tree)&&
      D.equal(snapshot.source_contract,X.source.pin)&&snapshot.all_required_paths_verified===true,
      "actual Root-created SOURCE snapshot and complete required-path readback");
    requireTrue(I.parent_publication==="e590952e139abec7f0665c1de0a725b7e412bd52"&&
      D.equal(pr.parent_source_contract,B.source.pin),"exact whole R7 canonical SOURCE before");
    requireTrue(ci.complete_before===B.files["check_consumers.py"].raw&&ci.complete_after===X.consumer.raw&&
      D.equal(ci.source_contract,X.source.pin)&&ci.source_publication===I.source_publication,"complete strict consumer before/after proof is this actual candidate");

    const core=D.deriveCore(B,X),map=M.deriveMap(B,X,core),nativeCI=M.deriveCI(B,X,core,map);
    const outputs=[...Object.values(core.out),map,...nativeCI.files];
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
      schema:"heptatorch.view-audit-scratch.complete-native-consumer-derivation.v1",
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
      schema:"heptatorch.view-audit-scratch.native-consumer-replay.v1",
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
      exact_current_changed_functions:["halfclone2806_global_dtype_audit"],
      changed_production_count:outputs.filter(o=>o.pin.blob_sha!==o.derivation.before.blob_sha).length,
      whole_unchanged_production_count:outputs.filter(o=>o.pin.blob_sha===o.derivation.before.blob_sha).length,
      unit49_HIA_unchanged:true,unit49_diagnostic_unchanged:core.unit49_diagnostic_unchanged,
      common_unchanged:core.common_unchanged,
      source_publication:I.source_publication,complete_aggregate_before:old.complete_source_identity,
      complete_aggregate_after:s.complete_source_identity,call_delta:0,all_original_call_targets_and_multiplicities_preserved:true,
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
