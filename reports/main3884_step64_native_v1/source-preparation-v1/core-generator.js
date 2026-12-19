function generateMain3884NativeCore(input, U) {
  const need=(ok,m)=>{if(!ok)throw Error(m);};
  const id=s=>U.identity(s), clone=x=>JSON.parse(JSON.stringify(x));
  need(input.schema==="heptatorch.main3884.native-core.source-input.v1","fixed input schema");
  const files={}, ledgers={};
  function start(name,original) {need(typeof original==="string"&&original.length,"complete original "+name);return {name,original,current:original,edits:[]};}
  function edit(t,before,after,reason) {
    need(typeof before==="string"&&before.length&&before!==after,"nonempty changed edit "+reason);
    const offsets=[];let at=t.current.indexOf(before);while(at>=0){offsets.push(at);at=t.current.indexOf(before,at+before.length);}
    need(offsets.length>0,"original occurrence "+t.name+": "+reason);
    const old=t.current,current=old.split(before).join(after);
    const after_offsets=offsets.map((p,i)=>p+i*(after.length-before.length));
    need(current.split(after).join(before)===old,"whole inverse "+reason);
    let inverse="",cursor=0;for(const p of after_offsets){need(current.slice(p,p+after.length)===after,"coordinate inverse "+reason);inverse+=current.slice(cursor,p)+before;cursor=p+after.length;}inverse+=current.slice(cursor);
    need(inverse===old,"coordinate whole inverse "+reason);
    t.edits.push({ordinal:t.edits.length,reason,before,after,count:offsets.length,before_offsets:offsets,after_offsets,before_source:id(old),after_source:id(current),global_inverse:true,coordinate_inverse:true});
    t.current=current; return t;
  }
  function finish(t) {
    let a=t.current,b=t.current;
    for(const e of [...t.edits].reverse()){
      need(id(a).sha256===e.after_source.sha256,"reverse intermediate");
      a=a.split(e.after).join(e.before);
      let out="",cursor=0;for(const p of e.after_offsets){need(b.slice(p,p+e.after.length)===e.after,"reverse coordinate text");out+=b.slice(cursor,p)+e.before;cursor=p+e.after.length;}b=out+b.slice(cursor);
      need(a===b&&id(a).sha256===e.before_source.sha256,"reverse exact old source");
    }
    need(a===t.original&&b===t.original,"complete original restoration");
    files[t.name]=t.current; ledgers[t.name]={original:id(t.original),current:id(t.current),complete_before:t.original,complete_after:t.current,edits:t.edits,global_inverse:true,coordinate_inverse:true};
  }
  const common=start("common.py",input.parent["common.py"]);
  edit(common,'"""Complete physical file custody for the fixed wide Adam3870 streamed-linker build candidate."""','"""Complete physical file custody for the independent step-word3884 streamed-linker candidate."""',"current independent source scope");
  edit(common,'SOURCE = dict(bytes=12638503, sha256="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d")','SOURCE = dict(bytes=12706504, sha256="d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6")',"exact newly admitted source");
  edit(common,'"heptatorch.main3870.wide-adam.complete-native-build-contract.v1"','"heptatorch.main3884.step64.complete-native-build-contract.v1"',"independent native contract schema");
  edit(common,'contract["functions"] == 3870','contract["functions"] == 3884',"all new core functions");
  finish(common);
  const oldCommon=id(input.parent["common.py"]).sha256,newCommon=id(files["common.py"]).sha256;
  const verifier=start("source_preflight.py",input.source["verify.py"]);
  edit(verifier,'return {key: os.environ[key] for key in names}','return {key: os.environ[key] for key in names if key in os.environ}',"same isolated supervisor context bridge as original native source preparation");
  edit(verifier,'source_publication=os.environ["GITHUB_SHA"]','source_publication=os.environ.get("GITHUB_SHA")',"supervised environment absence is recorded as null");
  finish(verifier);
  files["source-preflight-context-edits.json"]=JSON.stringify({schema:"heptatorch.main3884.source-preflight-isolated-context-edits.v1",original_path:input.source_paths["verify.py"],original_publication:input.source_publication,...ledgers["source_preflight.py"],all_other_source_predicates_unchanged:true,no_environment_injection:true,original_main_environment_gate_unchanged:true},null,2)+"\n";
  const compose=start("compose.py",input.parent["compose.py"]);
  edit(compose,oldCommon,newCommon,"entire new common module pin");
  for(const [a,b,why] of [
    ["main3870","main3884","new native module identity"],
    ["wide3870","stepword3884","new original preparer and verifier module names"],
    ["all107","all118","all118 original source inputs"],
    ["PASS_COMPLETE_MAIN3870_PYTHON_SOURCE_PREFLIGHT_ONLY","PASS_COMPLETE_MAIN3884_PYTHON_SOURCE_PREFLIGHT_ONLY","exact actual new source status"],
    ['report["functions"] == 3870','report["functions"] == 3884',"complete core function count"],
    ['report["complete_fixed_inputs"] == 107','report["complete_fixed_inputs"] == 118',"complete original input count"],
    ['report["actual_six_stage_composition_executed"]','report["actual_step_word_composition_executed"]',"actual single stage step-word report field"],
  ])edit(compose,a,b,why);
  finish(compose);
  const source=start("source.py",input.parent["source.py"]);
  edit(source,oldCommon,newCommon,"entire new common module pin");
  const at=source.current.indexOf("def composition_binding("),end=source.current.indexOf("\ndef bind(",at);
  need(at>=0&&end>at,"complete original composition binder");
  let old=source.current.slice(at,end);
  const tail=old.slice(old.indexOf('    domains = {"aggregate": facts["core"]}'));
  let changedTail=tail.replace('"complete_final_replacements", "complete_final_additions"','"complete_replacements", "complete_additions"')
    .replaceAll("3898","3912").replaceAll("all3870","all3884").replaceAll("43366","43559");
  need(changedTail!==tail,"exact scoped-count/body-map adaptation");
  const newBody=input.composition_binding_prefix+changedTail;
  edit(source,old,newBody,"complete single-stage two-dispatcher fourteen-function native source binder");
  // Change only the source portions outside that complete new binder.
  let split=source.current.indexOf(newBody), head=source.current.slice(0,split), foot=source.current.slice(split+newBody.length);
  const pairs=[
    ["main3870","main3884"],["current3777","current3884"],["complete3777","complete3884"],
    ["3870","3884"],["3898","3912"],["3881","3895"],["5842","6040"],
    ["43366","43559"],["39504","40265"],["all107","all118"],
    ['verified["complete_fixed_inputs"] == 107','verified["complete_fixed_inputs"] == 118'],
    ["main3884-wide-adam","main3884-step64"],
    ["PASS_WIDE_ADAM3884_CPYTHON_SOURCE_AND63_CHECK_ONLY","PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"],
    ["actual_six_stage_composition_executed","actual_step_word_composition_executed"],
  ];
  for(const [a,b] of pairs){head=head.split(a).join(b);foot=foot.split(a).join(b);}
  edit(source,source.current,head+newBody+foot,"only current source schemas/counts outside the explicitly replaced composition binder");
  finish(source);
  for(const name of ["cold.py","run.py","stage.py","custody.py","linker.py","native_build.py","archive.py"]) {
    const t=start(name,input.parent[name]);
    edit(t,oldCommon,newCommon,"entire independent common source pin");
    if(t.current.includes("main3870"))edit(t,"main3870","main3884","current native namespace and report schema only");
    if(t.current.includes("MAIN3870"))edit(t,"MAIN3870","MAIN3884","current native phase and archive status only");
    if(name==="cold.py"){edit(t,"functions=3870","functions=3884","complete candidate core count");edit(t,"predicted_external_source_calls=39504","predicted_external_source_calls=40265","preserved exact old-global refusal prediction");}
    finish(t);
  }
  for(const name of ["qualified-linker.json","native-build-edits.json"])files[name]=input.parent[name];
  need(id(files["qualified-linker.json"]).sha256===id(input.parent["qualified-linker.json"]).sha256
    && id(files["native-build-edits.json"]).sha256===id(input.parent["native-build-edits.json"]).sha256,"complete linker qualification and eight native-builder edits unchanged");
  return {schema:"heptatorch.main3884.native-core.complete-source-derivation.v1",
    source:clone(input.source_identity),Owner_source:clone(input.Owner_source),
    files,ledgers,complete_source_edits:Object.values(ledgers).reduce((s,x)=>s+x.edits.length,0),
    untouched_native_builder_ledger:true,untouched_qualified_streamed_linker:true,
    original_limits_changed:false,original_63_units_and_128_runtime_children_retained:true,
    original_eight_fresh_linker_children_separate:true,
    original_48_8_and_Adam16_cases_changed:false,
    source_only:true,Python_executed:false,native_executed:false,Torch_executed:false,
    actual_native_image:null,qualification:"HOLD_FOR_COMPLETE_CONTRACT_AND_WORKFLOW_REVIEW"};
}
