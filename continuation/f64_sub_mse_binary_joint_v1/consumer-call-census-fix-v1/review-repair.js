// Finite complete-source regression and literal-generation controls. No Python or native execution.
function createR4CallCensusFiniteReview(U,D,R,MapFactory) {
  "use strict";
  function run(B,proof,extra) {
    const checks=[],controls=[];
    function check(ok,label){if(!ok)throw Error(label);checks.push(label);}
    function rejects(label,fn,contains) {
      let error=null;try{fn();}catch(e){error=String(e);}
      check(error!==null&&(!contains||error.includes(contains)),label);
      controls.push({label,status:"REJECTED_AS_REQUIRED",complete_error:error});
    }
    const same=(a,b)=>D.equal(a,b),S=JSON.parse(B.source.raw),N=JSON.parse(B.native.raw);
    const result=R.derive(B,proof),fixed=result.files.find(f=>f.role==="consumer checker");
    const old=D.consumerPopulation(B.consumer.raw,"complete_counts").value;
    const oldQ=D.consumerPopulation(B.consumer.raw,"qualification_only_counts").value;
    check(same(S.packing_strategy,N.packing_strategy),"entire SOURCE/native packing equal before and after");
    check(!same(old,S.complete_counts)&&!same(oldQ,S.qualification_only_counts),"old main and probe literal dictionaries both reject actual SOURCE");
    const positive=D.validateConsumerCensus(S,fixed.raw);
    check(same(positive.complete_counts,S.complete_counts)&&same(positive.qualification_only_counts,S.qualification_only_counts),"successor complete literal dictionaries both equal actual SOURCE");
    check(fixed.derivation.edits.length===4,"exactly four numerical literal edits");
    let restored=fixed.raw;
    for(const e of fixed.derivation.edits.slice().reverse()){
      check(restored.slice(e.offset,e.offset+e.after.length)===e.after,"unique inverse after "+e.label);
      restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);
    }
    check(restored===B.consumer.raw,"all original strict predicate, AST, failure and report bytes are identical outside four literals");
    const oldSuffix=B.consumer.raw.slice(B.consumer.raw.indexOf('        check(spec["strict_external_call_limit"]'));
    check(fixed.raw.endsWith(oldSuffix),"all later original checks and finally persistence preserved as complete suffix");
    const expectedPopulation={state_copy_cases:50,successful_shared_cases:36,native_protocol_refusals:14,AD_lifetime_cases:5,native_cases_per_cold_image:55,cold_images:2,pinned_reference_cases:41,complete_cross_execution_comparisons:82,owned_entry_processes:17,owned_entry_seed_sessions:2,application_sessions:110,independent_outer_supervised_phases:5,cold_build_processes:130,additional_joint_preparation_processes:2};
    check(same(N.regression_population,expectedPopulation),"all original numerical/session/build populations unchanged");
    check(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"disabled native template predicates remain true");
    check(Object.keys(N.local_inputs).length===14&&!Object.hasOwn(N.local_inputs,"check_consumers.py"),"native local_inputs has no checker binding");
    check(N.strict_external_call_limit===32768&&S.limits.strict_external_calls===32768,"strict external limit unchanged");
    check(same(N.packing_limits,{functions:256,blocks:2560,instructions:8192}),"all compiler packing limits unchanged");
    check(N.original_source_object_stack_limits.blocks_per_function===256&&N.original_source_object_stack_limits.stack_path_bytes===8384512&&N.original_source_object_stack_limits.stack_bytes===8388608,"all function/stack limits unchanged");
    check(same(S.complete_inverse_layers.current_to4005_scalar,{replacements:12,additions:0,exact_edits:26,unchanged_body_moves:1}),"strict cumulative 12/26/0/1 unchanged");
    check(same(N.view44_component,S.authored_component)&&same(N.view44_parent_source_contract,S.immediate_parent_contract),"later component and parent comparisons remain true");
    const sourceCode=D.full(extra.sourceChecker,"complete unchanged SOURCE checker");
    const literal=name=>{
      const m=new RegExp("^"+name+" = (\\{[^\\n]+\\})$","m").exec(sourceCode);
      check(!!m,"whole SOURCE checker constant "+name);
      return JSON.parse(m[1]);
    };
    check(same(literal("SOURCE"),N.candidate_source),"actual checker SOURCE equals native source");
    check(same(literal("CONTRACT"),{bytes:B.source.pin.bytes,sha256:B.source.pin.sha256}),"actual checker CONTRACT equals complete source identity");
    rejects("original complete stale consumer is refused",()=>D.validateConsumerCensus(S,B.consumer.raw),"complete literal consumer census");
    for(const e of fixed.derivation.edits){
      const altered=fixed.raw.slice(0,e.offset)+e.before+fixed.raw.slice(e.offset+e.after.length);
      rejects("one stale count independently refused: "+e.label,()=>D.validateConsumerCensus(S,altered),"complete literal consumer census");
    }
    rejects("removing complete packing equality is refused",()=>D.validateConsumerCensus(S,fixed.raw.replace('source["packing_strategy"] == spec["packing_strategy"]',"True")),"packing equality");
    rejects("missing population field is refused",()=>D.validateConsumerCensus(S,fixed.raw.replace("changed_units=7,","")),"keyset");
    rejects("duplicate population field is refused",()=>D.validateConsumerCensus(S,fixed.raw.replace("changed_units=7,","changed_units=7,changed_units=7,")),"unique integer-only");
    const changed=D.copy(S);changed.complete_counts.core_functions++;
    const syntheticRaw=D.encode(changed),synthetic={raw:syntheticRaw,pin:{path:B.source.pin.path,...U.identity(syntheticRaw)}};
    rejects("non-call population change requires explicit code update",()=>D.refreshConsumerCensus(synthetic,B.consumer),"non-call population change");
    const capped=D.copy(S);capped.complete_counts.external_calls=32768;
    const capRaw=D.encode(capped),cap={raw:capRaw,pin:{path:B.source.pin.path,...U.identity(capRaw)}};
    rejects("generation does not weaken strict external call cap",()=>D.refreshConsumerCensus(cap,B.consumer),"external call cap");
    rejects("mismatched full source identity refuses generation",()=>D.refreshConsumerCensus({raw:B.source.raw+"\n",pin:B.source.pin},B.consumer),"whole fixed actual");
    const again=D.refreshConsumerCensus(B.source,{raw:fixed.raw,pin:fixed.pin});
    check(again.raw===fixed.raw&&again.derivation.edits.length===0,"already-correct full literal population generation is byte-idempotent");
    rejects("deriveCore itself rejects stale checker before native generation",()=>D.deriveCore({source:B.source,native:B.native},{source:B.source,checker:extra.sourceChecker,consumer:B.consumer}),"complete literal consumer census");
    const MD=MapFactory(D);
    rejects("deriveMap itself rejects stale checker before map generation",()=>MD.deriveMap({sourceMap:B.map,source:B.source},{source:B.source,consumer:B.consumer},{}),"complete literal consumer census");
    for(const f of result.files){
      const actual=U.identity(f.raw);
      for(const key of ["blob_sha","bytes","sha256"])check(actual[key]===f.pin[key],"complete after identity "+f.role+":"+key);
      if(f.derivation.kind==="text"){
        let back=f.raw;
        for(const e of f.derivation.edits.slice().reverse()){
          check(back.slice(e.offset,e.offset+e.after.length)===e.after,"complete literal inverse location "+f.role);
          back=back.slice(0,e.offset)+e.before+back.slice(e.offset+e.after.length);
        }
        for(const key of ["blob_sha","bytes","sha256"])check(U.identity(back)[key]===f.derivation.before[key],"entire text inverse "+f.role+":"+key);
      }else{
        const after=JSON.parse(f.raw),before=D.apply(after,f.derivation.edits,true);
        check(same(D.apply(before,f.derivation.edits,false),after),"all JSON fields forward/inverse "+f.role);
        const e=f.derivation.complete_raw_edit;
        check(f.raw.slice(e.offset,e.offset+e.after.length)===e.after,"entire original JSON raw inverse span "+f.role);
        const back=f.raw.slice(0,e.offset)+e.before+f.raw.slice(e.offset+e.after.length);
        for(const key of ["blob_sha","bytes","sha256"])check(U.identity(back)[key]===f.derivation.before[key],"entire JSON byte inverse "+f.role+":"+key);
      }
    }
    const fresh=JSON.parse(result.files.find(f=>f.role==="fresh toolchain contract").raw);
    const work=JSON.parse(result.files.find(f=>f.role==="workspace toolchain contract").raw);
    check(same(fresh.consumer_checker,fixed.pin)&&same(work.consumer_checker,fixed.pin),"both real configurations bind exact new checker");
    const nativeWF=result.files.find(f=>f.role==="standalone14 workflow");
    check(nativeWF.derivation.edits.length===10,"standalone only ten exact identity substitutions");
    check((nativeWF.raw.match(/^      - name:/gm)||[]).length===14,"all fourteen real native steps retained");
    check((nativeWF.raw.match(/^        run: \|/gm)||[]).length===11,"all eleven native scripts retained");
    check((nativeWF.raw.split(B.native.pin.sha256).length-1)===(B.workflow.raw.split(B.native.pin.sha256).length-1),"same native template CLI is not changed");
    const workspaceCode=D.full(extra.workspaceController,"actual workspace binder");
    check(workspaceCode.includes('for name in ("activation_controller", "activation_controls", "active_repository"):')
          &&workspaceCode.includes('C.need(C.encode(restored) == original_raw,'),"actual workspace whole-inverse requirement still enforced");
    check(result.dependency_handoff.atomic_root_publication_required===true&&result.dependency_handoff.no_checker_override_introduced===true,"no stale-map override; atomic canonical dependency cascade explicitly required");
    return {schema:"heptatorch.r4.consumer-call-census-finite-review.v1",
      status:"PASS_FINITE_COMPLETE_SOURCE_AND_GENERATION_CONTROLS_ONLY",
      checks:checks.length,complete_checks:checks,controls:controls.length,complete_controls:controls,
      actual_original_failure:{source_packing_equal:true,old_main:old,old_probe:oldQ,
        actual_main:S.complete_counts,actual_probe:S.qualification_only_counts},
      scope:"Complete source predicates and deterministic literal/identity derivation; not CPython AST execution, HIA graph, compiler, or native execution.",
      complete_result:result,actual_CPython:false,actual_compiler:false,actual_native:false,
      qualification_granted:false,ref_write:false};
  }
  return {run};
}
