async function deriveF64MeanADNativePrograms(I,B,H) {
  const checks=[], outputs=[], artifacts={};
  function need(v,n,d){checks.push({name:n,passed:!!v,detail:d===undefined?null:d});if(!v)throw Error(n);}
  function copy(v){return JSON.parse(JSON.stringify(v));}
  function id(raw,p,n){const a=H.identity(raw);need(a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256,n,a);return a;}
  const raw={};
  for(const [name,p] of Object.entries(I.before)){raw[name]=await B(p);id(raw[name],p,"whole baseline "+name);}
  const constructionRaw=await B(I.source.construction),componentRaw=await B(I.source.component);
  id(constructionRaw,I.source.construction,"whole fixed4012 complete SOURCE construction");
  id(componentRaw,I.source.component,"whole fixed4012 composed component");
  const S=JSON.parse(constructionRaw),C=JSON.parse(componentRaw);
  need(S.schema==="heptatorch.f64.mean-ad.corrected-source-native-fixture-construction.v1"&&
    C.schema==="heptatorch.f64.mean-ad.complete-composed-functions.v1","fixed SOURCE schemas");
  need(JSON.stringify(S.main)===JSON.stringify({core_functions:4012,native_definitions:4040,
    global_exports:4023,all_calls:45404,external_calls:31835,objects:64}),"fixed complete SOURCE main counts");
  need(S.probe.all_calls===45412&&S.probe.external_calls===31842&&S.source_only===true&&
    S.actual_CPython===false&&S.actual_compiler===false&&S.actual_native===false&&S.actual_Torch===false,
    "fixed separate probe counts and SOURCE-only claims");
  need(C.changed_functions.length===11&&C.added_functions.length===7&&C.moves.length===0&&
    C.candidate_units.length===7,"eleven replacements seven additions seven whole changed units");
  need(S.original_function_bodies_unchanged===3994&&
    JSON.stringify(S.original_function_bodies_changed)===JSON.stringify(C.changed_functions.map(x=>x.name))&&
    JSON.stringify(S.added_functions)===JSON.stringify(C.added_functions.map(x=>x.name)),
    "complete original changed and unchanged population joins");
  for(const [name,p] of Object.entries(I.suite)){const body=await B(p);id(body,p,"whole fixed actual suite role "+name);}
  const suiteRaw=await B(I.suite.suite),plan=JSON.parse(await B(I.suite.plan));
  need(plan.paired_case_count===71&&plan.native_only_case_count===14&&
    plan.empty_owner_proofs_per_native===1&&plan.cases.length===71&&plan.native_only.length===14,
    "fixed actual71/14/1 independent plan");
  need(I.prefix==="continuation/f64_mean_ad_v1/native-qualification-v1/","isolated successor prefix");
  function editor(name,path){
    let value=raw[name]; const edits=[];
    need(!/[^\x00-\x7f]/.test(value),"ASCII baseline offsets "+name);
    function at(offset,before,after,label){
      need(value.slice(offset,offset+before.length)===before,name+": exact literal "+label);
      edits.push({label,offset_in_current_before_bytes:offset,before,after,
        before_identity:H.identity(before),after_identity:H.identity(after)});
      value=value.slice(0,offset)+after+value.slice(offset+before.length);
    }
    function one(before,after,label){
      need(before.length>0&&value.split(before).length===2,name+": unique literal "+label);
      at(value.indexOf(before),before,after,label);
    }
    function all(before,after,label){
      const n=value.split(before).length-1;need(n>0,name+": nonempty fixed literal "+label,n);
      let offset=0;
      for(let j=0;j<n;j++){
        const p=value.indexOf(before,offset);need(p>=0,name+": sequential occurrence "+label);
        at(p,before,after,label+" #"+j);offset=p+after.length;
      }
    }
    function number(before,after,label){
      const re=new RegExp("\\b"+before+"\\b","g"),matches=[...value.matchAll(re)];
      need(matches.length>0,name+": exact numeric population "+label,matches.length);
      let delta=0;
      for(const m of matches){at(m.index+delta,String(before),String(after),label);delta+=String(after).length-String(before).length;}
    }
    function finish(){
      let restored=value;
      for(const e of [...edits].reverse()){
        need(restored.slice(e.offset_in_current_before_bytes,e.offset_in_current_before_bytes+e.after.length)===e.after,
          name+": whole inverse slice "+e.label);
        restored=restored.slice(0,e.offset_in_current_before_bytes)+e.before+
          restored.slice(e.offset_in_current_before_bytes+e.after.length);
      }
      need(restored===raw[name],name+": complete byte-exact inverse");
      const after={path,...H.identity(value)};
      const result={name,before:I.before[name],after,complete_before:raw[name],complete_after:value,
        complete_inverse:restored,edits,whole_inverse:true,actual_CPython:false,actual_native:false,actual_Torch:false};
      outputs.push(result);artifacts[name]={pin:after,raw:value};return result;
    }
    return {one,all,number,finish,get:()=>value};
  }
  function rename(e){
    for(const [a,b] of [["f64.mean-noad.","f64.mean-ad."],["F64_MEAN_NOAD","F64_MEAN_AD"],
        ["f64_mean_noad","f64_mean_ad"],["f64-mean-noad","f64-mean-ad"]])
      if(e.get().includes(a))e.all(a,b,"successor namespace "+a);
  }
  const typed=editor("typed",I.prefix+"typed_calls_4012.py");
  typed.one('    need(len(done) == 4039, "all4011+18+10 complete scoped functions")\n',
            '    need(len(done) == 4040, "all4012+18+10 complete scoped functions")\n',
            "sole complete scoped function population tail");
  typed.finish();
  const prep=editor("prepare",I.prefix+"prepare.py");
  prep.one('"""Prepare the F64 noAD mean composition after the unchanged baseline SOURCE gate."""',
           '"""Prepare the F64 first-order mean AD composition after the unchanged baseline SOURCE gate."""',
           "precise successor preparation description");
  const replacementSet=C.changed_functions.map(x=>JSON.stringify(x.name)).join(",");
  const additionSet=C.added_functions.map(x=>JSON.stringify(x.name)).join(",");
  const oldSet='        C.need(set(replacements) == {"f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor","softmin_protocol_previous_command"}\n'+
    '               and set(additions) == {"f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1","f64mean_noad_reduce_v1"}\n'+
    '               and moves == [],\n'+
    '               "seven exact original replacements, six fixed helpers and no moves")';
  const newSet='        C.need(set(replacements) == {'+replacementSet+'}\n'+
    '               and set(additions) == {'+additionSet+'}\n'+
    '               and moves == [],\n'+
    '               "eleven exact original replacements, seven fixed helpers and no moves")';
  prep.one(oldSet,newSet,"strict complete original replacement and addition name sets");
  const oldTypedLine=prep.get().split("\n").find(x=>x.startsWith("        _typed_candidate_pin = "));
  need(!!oldTypedLine,"original complete literal candidate typed-call pin");
  prep.one(oldTypedLine,"        _typed_candidate_pin = "+JSON.stringify(artifacts.typed.pin),"new whole typed-call pin");
  prep.one("original4033 and candidate4039","original4033 and candidate4040","exact old and successor typed counts");
  prep.one('all4011+18+10 complete scoped functions','all4012+18+10 complete scoped functions',"typed whole-tail inverse label");
  prep.one("complete original function population plus the six fixed helpers","complete original function population plus the seven fixed helpers","whole seven added helpers");
  prep.one("all fifty-eight other whole units remain exact","all fifty-seven other whole units remain exact","seven changed whole units");
  for(const [a,b] of [[4011,4012],[4039,4040],[4022,4023],[45379,45404],[31812,31835],[45387,45412],[31819,31842]])
    prep.number(a,b,"actual SOURCE count "+a);
  rename(prep);prep.finish();
  const build=editor("build",I.prefix+"build.py");
  for(const [a,b] of [[4011,4012],[4022,4023],[45379,45404],[31812,31835],[45387,45412],[31819,31842]])
    build.number(a,b,"actual native admission count "+a);
  rename(build);build.finish();
  const qual=editor("qualifier",I.prefix+"candidate_admission.py");
  const oldFixedMatch=qual.get().match(/FIXED = json\.loads\(r'''([\s\S]*?)'''\)/);
  need(!!oldFixedMatch,"whole source-owned qualifier FIXED object");
  const oldFixed=JSON.parse(oldFixedMatch[1]),newFixed=copy(oldFixed);
  newFixed.candidate_component=I.source.component;newFixed.source_construction=I.source.construction;
  newFixed.prepare=artifacts.prepare.pin;newFixed.build=artifacts.build.pin;
  newFixed.dependencies.candidate_typed_calls=artifacts.typed.pin;
  newFixed.candidate_source=S.candidate_source;newFixed.main=S.main;newFixed.probe=S.probe;
  qual.one(oldFixedMatch[0],"FIXED = json.loads(r'''"+JSON.stringify(newFixed)+"''')","whole fixed original and candidate role object");
  qual.one("whole reconstructed4011/4039 graph and exact counts","whole reconstructed4012/4040 graph and exact counts","actual complete scoped population label");
  for(const [a,b] of [[31819,31842],[31812,31835],[45379,45404]])
    qual.number(a,b,"actual re-read ELF/call count "+a);
  rename(qual);qual.finish();
  const gate=editor("gate",I.prefix+"gate.py");
  gate.number(4011,4012,"actual build definitions");
  rename(gate);gate.finish();
  const oldComponent=JSON.parse(raw.runtime_component);
  need(oldComponent.before.source.includes("class Runtime")&&oldComponent.changed_methods.length===1&&
    oldComponent.changed_methods[0]==="Runtime._load"&&
    oldComponent.after.source===raw.runtime_candidate,"whole baseline Runtime loading component and candidate");
  const loadOld=oldComponent.edit.after;
  let loadNew=loadOld;
  function loadOne(a,b,label){need(loadNew.split(a).length===2,"load exact "+label);loadNew=loadNew.replace(a,b);}
  loadOne(JSON.stringify({bytes:oldFixedMatch?I.before.qualifier.bytes:0,sha256:I.before.qualifier.sha256}),
          JSON.stringify({bytes:artifacts.qualifier.pin.bytes,sha256:artifacts.qualifier.pin.sha256}),
          "whole successor qualifier body identity");
  loadOne(JSON.stringify({bytes:oldFixed.candidate_source.bytes,sha256:oldFixed.candidate_source.sha256}),
          JSON.stringify({bytes:S.candidate_source.bytes,sha256:S.candidate_source.sha256}),
          "whole admitted successor aggregate identity");
  loadOne('== 31812','== 31835',"new actual ELF count");
  loadOne('== 45379','== 45404',"new actual source call count");
  for(const [a,b] of [["f64.mean-noad.","f64.mean-ad."],["f64_mean_noad","f64_mean_ad"],["f64-mean-noad","f64-mean-ad"]])
    loadNew=loadNew.split(a).join(b);
  const rt=editor("runtime_candidate",I.prefix+"candidate-tensors.py");
  rt.one(loadOld,loadNew,"only whole Runtime._load identity layer");
  rt.finish();
  const canonical=oldComponent.before.source,offset=oldComponent.edit.offset,canonicalLoad=oldComponent.edit.before;
  need(canonical.slice(offset,offset+canonicalLoad.length)===canonicalLoad&&
    artifacts.runtime_candidate.raw===canonical.slice(0,offset)+loadNew+canonical.slice(offset+canonicalLoad.length),
    "complete canonical62d forward new Runtime._load only");
  need(artifacts.runtime_candidate.raw.slice(0,offset)+canonicalLoad+
      artifacts.runtime_candidate.raw.slice(offset+loadNew.length)===canonical,
      "complete canonical62d inverse, all Tensor and other Runtime methods unchanged");
  const newComponent=copy(oldComponent);
  newComponent.schema="heptatorch.f64.mean-ad.complete-runtime-loading-component.v1";
  newComponent.after={pin:artifacts.runtime_candidate.pin,source:artifacts.runtime_candidate.raw};
  newComponent.edit.after=loadNew;newComponent.qualifier=artifacts.qualifier.pin;
  newComponent.source_construction=I.source.construction;
  const rc=editor("runtime_component",I.prefix+"runtime-loading-component.json");
  rc.one(raw.runtime_component,JSON.stringify(newComponent,null,2)+"\n","complete Runtime component with same canonical inverse");
  rc.finish();
  const driver=editor("driver",I.prefix+"driver.py");
  rename(driver);
  const popChanges=[
    ['I["paired_cases"]==36','I["paired_cases"]==71'],
    ['I["native_only_controls"]==12','I["native_only_controls"]==14'],
    ['I["full_comparisons_planned"]==72','I["full_comparisons_planned"]==142'],
    ['fixed36 paired,12 native controls,72 exact comparisons','fixed71 paired,14 native controls,142 exact comparisons'],
    ['plan["paired_case_count"]==36','plan["paired_case_count"]==71'],
    ['plan["native_only_case_count"]==12','plan["native_only_case_count"]==14'],
    ['len(plan["cases"])==36','len(plan["cases"])==71'],
    ['len(plan["native_only"])==12','len(plan["native_only"])==14'],
    ['len(paired)==36','len(paired)==71'],
    ['all36 complete original paired observations','all71 complete original paired observations'],
    ['len(local)==(12 if native else 0)','len(local)==(14 if native else 0)'],
    ['actual_Torch=reference,actual_native=not reference,paired_cases=36,','actual_Torch=reference,actual_native=not reference,paired_cases=71,'],
    ['native_only_controls=0 if reference else 12,','native_only_controls=0 if reference else 14,'],
    ['len(rows)==36','len(rows)==71'],
    ['list(range(36))','list(range(71))'],
    ['all36 original full comparisons','all71 original full comparisons'],
    ['report["actual_native_paired_cases"]=72','report["actual_native_paired_cases"]=142'],
    ['report["actual_native_only_controls"]=24','report["actual_native_only_controls"]=28'],
    ['len(report["complete_comparisons"])==72','len(report["complete_comparisons"])==142'],
    ['both complete current fixed36 comparisons were persisted','both complete current fixed71 comparisons were persisted'],
    ['COMPLETE36X2_STRICT_COMPARISON','COMPLETE71X2_STRICT_COMPARISON'],
    ['actual_native_only_controls=24,','actual_native_only_controls=28,']
  ];
  for(const [a,b] of popChanges)driver.one(a,b,"fixed actual population "+a);
  driver.all("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_CASES","PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES","actual new strict suite PASS");
  driver.all("FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_CASES","FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES","actual new strict suite FAIL");
  driver.finish();
  const requiredUnchanged=["need","identity","emit_complete_json","fixed","module","complete_error","fresh",
    "boundary_environment","decode","dtype_inputs","ProgressAPI","TorchAPI","original_prepared","initialize_observer",
    "preserve_child_outputs","verify_process","main"];
  function functions(text){const a=[...text.matchAll(/^(?:def|class) (\w+)[^\n]*\n/gm)],o={};
    a.forEach((m,i)=>o[m[1]]=text.slice(m.index,i+1<a.length?a[i+1].index:text.length));return o;}
  const oldFns=functions(raw.driver),newFns=functions(artifacts.driver.raw);
  for(const name of requiredUnchanged)need(oldFns[name]===newFns[name],"whole original driver helper "+name);
  need(artifacts.driver.raw.includes('mean_application_qualified"] is False')&&
    artifacts.qualifier.raw.includes("mean_application_qualified=False")&&
    artifacts.runtime_candidate.raw.includes('self._proof["mean_application_qualified"] is False'),
    "pending numerical qualification remains false across qualifier Runtime and collector");
  need(artifacts.driver.raw.includes("per_child_timeout_seconds")&&
    artifacts.driver.raw.includes('==600')&&
    artifacts.gate.raw.includes("1800"),"original child and build-only supervisor budgets remain");
  need(artifacts.driver.raw.includes("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES")&&
    suiteRaw.includes("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES")&&
    artifacts.driver.raw.includes('proof["label"]=="f64-mean-ad-after-all-cases"')&&
    suiteRaw.includes('api.assert_empty("f64-mean-ad-after-all-cases")'),"actual suite status and Owner label join");
  return {schema:"heptatorch.f64.mean-ad.complete-native-program-derivation.v1",
    status:"PASS_FINITE_COMPLETE_SOURCE_DERIVATION_ONLY",source:I.source,suite:I.suite,
    outputs,checks,complete_checks:checks.length,
    main:S.main,probe:S.probe,paired_cases_per_cold:71,native_controls_per_cold:14,
    complete_comparisons:142,complete_native_controls:28,complete_empty_Owner_proofs:2,
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false};
}