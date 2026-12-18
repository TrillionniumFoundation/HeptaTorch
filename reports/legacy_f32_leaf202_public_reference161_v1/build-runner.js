function buildCanonical91Owned141Runner(base, planCode, exerciseCode, identity) {
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), need=(x,m)=>{if(!x)throw Error("canonical91 runner assembly: "+m);}, changes=[];
  const fixed={bytes:22170,sha256:"dc83a305fdcc99cecf1647a79ed69a4297b81f05769a018c61a51091f7eed06c"};
  need(eq(identity(base.complete_runner),fixed),"entire fixed original active122 runner");
  let raw=base.complete_runner;
  function edit(name,before,after,count=1) {
    need(before&&before!==after,"nonempty explicit edit");const positions=[];
    for(let at=0;(at=raw.indexOf(before,at))>=0;at+=before.length)positions.push(at);
    need(positions.length===count,"entire exact count "+name);
    const original=identity(raw),next=raw.split(before).join(after);
    need(next.split(after).length-1===count&&next.split(after).join(before)===raw,"whole global inverse "+name);
    let reverse=next;
    for(let i=positions.length-1;i>=0;i--){const p=positions[i]+i*(after.length-before.length);need(reverse.slice(p,p+after.length)===after,"coordinate interval "+name);reverse=reverse.slice(0,p)+before+reverse.slice(p+after.length);}
    need(reverse===raw,"whole coordinate inverse "+name);
    changes.push({name,before,after,occurrences:count,positions,original,derived:identity(next)});raw=next;
  }
  edit("separately_named_case_driver","function runCurrent3434F32DagLegacyActiveBindingCase(input){","function runCurrent3434Canonical91Owned141Case(input){");
  edit("track_existing_publication_and141_bodies","/^ranknlegacy202_|^ranknf32dag_","/^native_softmin_protocol_|^ranknlegacy202_|^ranknf32dag_");
  edit("retain_partial_new_lifecycle_on_any_failure"," const legacyInlineRoutes={};"," const legacyInlineRoutes={};\n const publicationLifecycle={status:\"NOT_ENTERED_NORMAL_EXTENSION\",steps:[],qualification:\"HOLD\"};");
  edit("add_separate_declarative_plan_and_actual_owner_observer"," function tensor(handle,label,expected){",planCode+"\n"+exerciseCode+"\n function tensor(handle,label,expected){");
  const inserted = [
    "   exerciseCanonical91Owned141({",
    "    leaf:tokens.b,gradient:held.b,identity,owner:()=>session.state,capture:captureTensor,",
    "    call:(words,label,expected)=>call(words,label,expected),",
    "    create:(name,row)=>{create(name,row);return session.history.at(-1);},",
    "    publicCount:()=>session.history.length,",
    "    replaceHeldRoot:(oldHandle,newHandle,capture)=>{",
    "     need(held.b===oldHandle,\"replace only this still-live canonical b.grad root\");",
    "     const at=live.indexOf(oldHandle);need(at>=0&&live.lastIndexOf(oldHandle)===at,\"one canonical root in original live list\");",
    "     live[at]=newHandle;held.b=newHandle;firstGrads.b=capture;",
    "    },",
    "    registerExtraRoot:handle=>{need(!live.includes(handle),\"one new constructor root\");live.push(handle);},",
    "    forgetExtraRoot:handle=>{const at=live.indexOf(handle);need(at>=0&&live.lastIndexOf(handle)===at,\"one extra constructor root\");live.splice(at,1);}",
    "   },makeCanonical91Owned141ExtensionPlan(),publicationLifecycle);",
    "   audit(\"Owner-first-backward-all-gradients\");"
  ].join("\n");
  edit("insert_normal39_after_all_first_gradients_before_original_clear","   audit(\"Owner-first-backward-all-gradients\");",inserted);
  edit("name_new_success_and_failure_schema","heptatorch.current3434-matmul-nonretaining.legacy-inline-active-binding-public-source-case.v1","heptatorch.current3434.canonical91-owned141.normal-public-source-case.v1",2);
  edit("name_new_success_status","PASS_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL","PASS_COMPLETE_FINITE_CURRENT3434_CANONICAL91_OWNED141_PUBLIC_SOURCE_MODEL");
  edit("name_new_failure_status","FAIL_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL","FAIL_COMPLETE_FINITE_CURRENT3434_CANONICAL91_OWNED141_PUBLIC_SOURCE_MODEL");
  edit("declare_complete_new_public_count_without_assuming_growth_trials",
    ' need(session.history.length===122&&entryAttempts.length===123&&observations.length===29,"complete active-binding122 command/123 entry/29 capture profile");',
    ' need(session.history.length===161&&entryAttempts.length>=161&&observations.length===29&&publicationLifecycle.steps.length===39&&publicationLifecycle.status==="PASS_COMPLETE_NORMAL_CANONICAL91_OWNED141_EXTENSION","all122 original plus39 new commands, every actual original bounded entry trial, and29 original captures");\n need(coverage.blocks.includes("native_softmin_protocol_public_acquire.acquire")&&coverage.blocks.includes("ranknmmad3128_drop_tensor.protocol_decrement")&&coverage.blocks.includes("retained_publish_original.b14"),"actual original141 acquire,202 decrement and canonical republication branches");');
  edit("success_preserves_complete_extension_evidence","complete_native_replay_frames:nativeFrames,coverage,scope:","complete_native_replay_frames:nativeFrames,coverage,publication_lifecycle:publicationLifecycle,public_reference_plan:makeCanonical91Owned141ExtensionPlan(),scope:");
  edit("failure_preserves_complete_extension_evidence","actual_committed:committed,last_trial:trial,scope:","actual_committed:committed,last_trial:trial,publication_lifecycle:publicationLifecycle,public_reference_plan:makeCanonical91Owned141ExtensionPlan(),scope:");
  const runner=raw, target=identity(runner), oldGenerator=base.complete_runner_generator;
  let generator=oldGenerator;
  const generatorEdits=[
    ["deriveExact3434LegacyActiveBindingPublicRunner","deriveExact3434Canonical91Owned141PublicRunner"],
    ['{bytes:17663,sha256:"28730a2d2ec41390d9e41499c91ae2d9d6172e0535da22ddde2ada4b4400ed86"}',JSON.stringify(fixed)],
    ['{bytes:22170,sha256:"dc83a305fdcc99cecf1647a79ed69a4297b81f05769a018c61a51091f7eed06c"}',JSON.stringify(target)],
    ["exact entire original3394 runner","exact entire original active122 runner"]
  ];
  const generatorLedger=[];
  for(const [before,after]of generatorEdits){
    need(generator.split(before).length===2,"one complete generator edit");const at=generator.indexOf(before),old=generator;generator=old.replace(before,after);
    need(generator.split(after).length===2&&generator.replace(after,before)===old,"entire generator inverse");
    generatorLedger.push({before,after,position:at,original:identity(old),derived:identity(generator)});
  }
  const regenerated=new Function("return ("+generator+");")()({identityCode:base.complete_identity_utility,complete_original:base.complete_runner,edits:changes});
  need(regenerated===runner,"entire independently callable generator exact runner");
  const code=new Function("return ("+runner+");")();need(typeof code==="function","candidate syntax parsed only, no runtime invocation");
  let recovered=runner;for(const e of [...changes].reverse())recovered=recovered.split(e.after).join(e.before);
  need(recovered===base.complete_runner,"all11 source transactions recover whole original122 runner");
  return {
    schema:"heptatorch.current3434.canonical91-owned141.runner-assembly.v1",
    complete_original_runner:base.complete_runner,
    complete_runner:runner,
    complete_runner_generator:generator,
    complete_runner_derivation:{complete_original:base.complete_runner,original:fixed,derived:target,edits:changes,complete_forward_and_two_inverses:true,original_derivation_metadata:base.complete_runner_derivation,functional_scope:{original122_commands_and16refusals_preserved:true,normal39_extension:true,original_mathematics_unchanged:true,original_engine_session_capture_byte_delta_limits_unchanged:true,HIA_source_changed:false,execution_pending:true}},
    complete_generator_derivation:{complete_original:oldGenerator,complete_derived:generator,edits:generatorLedger},
    code_parsed_as_JavaScript_without_execution:true,
    HIA_executed:false,native_executed:false,Torch_executed:false
  };
}