function deriveCurrentC55dWideAdamStep(input, factsRaw, identity) {
  const checks=[];
  const need=(ok,label,detail)=>{if(!ok)throw Error("current wide Adam source: "+label);checks.push({label,pass:true,...(detail===undefined?{}:{detail})});};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const id=raw=>identity(raw);
  need(same(id(JSON.stringify(input,null,2)+"\n"),{bytes:1149703,sha256:"2d1695113e74c39a70410880467cadaa84831320c8960c854521ddbe724d4df8"}),"entire immutable donor input");
  need(same(id(factsRaw),{bytes:3744977,sha256:"8149341040db912dfc111f417afc4257e206e6de0ab2df23375f4e66f5d5958a"}),"entire current facts");
  const facts=JSON.parse(factsRaw),currentFacts=Object.fromEntries(facts.core.map(x=>[x.name,x]));
  need(facts.core.length===3777&&Object.keys(currentFacts).length===3777&&same(facts.source,input.parent.source),"all fixed c55d facts");
  const P=new Function(input.original_scoped_parser.raw+"\nreturn createScopedSupportReview;")()(identity);
  const pinOf=x=>({bytes:x.pin.bytes,sha256:x.pin.sha256});
  const bind=(x,label)=>{need(typeof x.raw==="string"&&same(id(x.raw),pinOf(x)),"whole donor "+label);return x.raw;};
  bind(input.original_scoped_parser,"original parser");
  for(const [k,v]of Object.entries(input.donors))bind(v,k);
  for(const [k,v]of Object.entries(input.scalar65_functions))bind(v,"scalar65/"+k);
  for(const [k,v]of Object.entries(input.scalar66_functions))bind(v,"scalar66/"+k);
  for(const [k,v]of Object.entries(input.complete_f64_direct_dependencies))bind(v,"F64 dependency/"+k);
  for(const [k,v]of Object.entries(input.original_checkers))bind(v,"original checker/"+k);
  bind(input.complete_Owner,"current Owner");
  const parseFragment=raw=>P.parse("hia-asm.v1 hepta.hia.program.v8 wide_adam_fragment\n"+raw).definitions;
  const parseModule=raw=>P.parse(raw,raw.split("\n")[1]?.startsWith("exports(")).definitions;
  const declarationRename=(raw,before,after)=>{
    const old="fn "+before+"(",replacement="fn "+after+"(";
    need(raw.startsWith(old)&&raw.split(old).length===2&&!raw.includes(replacement),"one original declaration rename "+before+" -> "+after);
    const out=raw.replace(old,replacement);
    need(out.replace(replacement,old)===raw,"whole declaration inverse "+after);
    return out;
  };
  const working={...input.parent.complete_replaced_originals},initial={...working},stages=[],added=[],stageEdits=[];
  need(Object.keys(working).length===20,"twenty actual current originals");
  for(const [name,raw]of Object.entries(working)){
    const p=parseFragment(raw);need(Object.keys(p).length===1&&p[name]===raw&&same(id(raw),currentFacts[name].body),"current complete original "+name);
  }
  function stage(name,additions,replacements,derivations=[]){
    const entries=[];
    for(const [n,raw]of Object.entries(replacements)){
      need(Object.hasOwn(working,n),"replace existing selected function "+name+"/"+n);
      const one=parseFragment(raw);need(Object.keys(one).length===1&&one[n]===raw,"complete replacement "+n);
      const before=working[n];need(before!==raw,"real complete replacement "+n);
      entries.push({kind:"replace",name:n,before,after:raw,before_identity:id(before),after_identity:id(raw),global_inverse:true,coordinate_inverse:true});
      working[n]=raw;
    }
    for(const [n,raw]of Object.entries(additions)){
      need(!currentFacts[n]&&!Object.hasOwn(working,n),"fresh complete helper "+n);
      const one=parseFragment(raw);need(Object.keys(one).length===1&&one[n]===raw,"complete helper "+n);
      entries.push({kind:"add",name:n,after:raw,after_identity:id(raw)});working[n]=raw;added.push(n);
    }
    const record={name,edits:entries,complete_derivations:derivations};
    stages.push(record);stageEdits.push(...entries);
  }
  const D=input.donors;
  const defaultHelpers=parseFragment(D["default-step-helpers"].raw);
  need(same(Object.keys(defaultHelpers),["adam_default_previous_step_exponent","adam_default_f64_step_exponent","adam_default_increment_step"]),"three default dtype helpers");
  need(defaultHelpers.adam_default_previous_step_exponent===declarationRename(initial.owned_adam_step_exponent,"owned_adam_step_exponent","adam_default_previous_step_exponent"),"old F32 step exponent retained exactly");
  const defaultChanges={owned_adam_new_step:D["default-new-step"].raw,owned_adam_step_exponent:D["default-step-exponent"].raw,owned_adam_apply:D["v65-original-apply"].raw};
  const f32Increment='  v134:u64 = call(v119,v126,v133) {"function":"taddr"}\n  v135:u64 = call(v119,v126,v133) {"function":"tget"}\n  v136:u64 = const() {"value":1065353216}\n  v137:u64 = call(v135,v136) {"function":"addf"}\n  v138:u64 = call(v119,v134,v137) {"function":"put4"}\n';
  const genericIncrement='  v138:u64 = call(v119,v126) {"function":"adam_default_increment_step"}\n';
  need(initial.owned_adam_apply.split(f32Increment).length===2&&initial.owned_adam_apply.replace(f32Increment,genericIncrement)===defaultChanges.owned_adam_apply,"only default-aware step increment in original apply");
  stage("default_dtype_step",defaultHelpers,defaultChanges,[{function:"owned_adam_apply",before:f32Increment,after:genericIncrement,occurrences:1}]);
  const f64=parseModule(D["f64-focused"].raw),f64Old=parseModule(D["f64-originals"].raw),f64Lock=JSON.parse(D["f64-lock"].raw);
  need(Object.keys(f64).length===16&&Object.keys(f64Old).length===12,"complete F64 component populations");
  for(const [n,raw]of Object.entries(f64Old))need(same(id(raw),currentFacts[n].body),"twelve unchanged actual F64 original dependencies "+n);
  for(const [n,x]of Object.entries(input.complete_f64_direct_dependencies)){
    const expected=Object.hasOwn(defaultChanges,n)?id(defaultChanges[n]):currentFacts[n].body;
    need(same(id(x.raw),expected),"all thirty-six F64 dependencies match current or explicit default step "+n);
  }
  stage("real_F64_parameter",Object.fromEntries(f64Lock.new_functions.map(n=>[n,f64[n]])),Object.fromEntries(f64Lock.changed_functions.map(n=>[n,f64[n]])));
  const persist=parseModule(D["persist-focused"].raw),persistChanges={},persistAdds={};
  need(Object.keys(persist).length===39,"complete persistence component thirty-nine definitions");
  for(const[n,r]of Object.entries(persist)){if(currentFacts[n])persistChanges[n]=r;else persistAdds[n]=r;}
  need(Object.keys(persistChanges).length===9&&Object.keys(persistAdds).length===30,"persistence nine changes thirty helpers");
  for(const [n,r]of Object.entries(persistAdds))if(n.startsWith("adam_scalar64_previous_")){
    const target=n.slice("adam_scalar64_previous_".length);
    need(Object.hasOwn(working,target)&&r===declarationRename(working[target],target,n),"whole current persistence fallback "+target);
  }
  stage("wide_option_persistence64",persistAdds,persistChanges);
  const v65=Object.fromEntries(Object.entries(input.scalar65_functions).map(([n,x])=>[n,x.raw]));
  const rebases=[];
  for(const target of ["entry","frame_valid"]){
    const name="adam_scalar65_previous_"+target,original=v65[name],after=declarationRename(working[target],target,name);
    need(original!==after,"actual removal of unrelated prior Storage chain "+name);
    rebases.push({name,donor_complete_before:original,rebased_complete_after:after,source_current_body:working[target],donor_before_identity:id(original),rebased_after_identity:id(after),whole_inverse:true,reason:"Clone current scalar64 dispatcher; do not install unrelated publicstorage protocol"});
    v65[name]=after;
  }
  const v65Adds=Object.fromEntries(Object.entries(v65).filter(([n])=>n!=="entry"&&n!=="frame_valid"));
  need(Object.keys(v65Adds).length===27,"all twenty-seven original scalar65 helper definitions");
  stage("wide_F64_STEP65",v65Adds,{entry:v65.entry,frame_valid:v65.frame_valid},rebases);
  const v66=Object.fromEntries(Object.entries(input.scalar66_functions).map(([n,x])=>[n,x.raw]));
  for(const target of ["entry","frame_valid"]){const name="adam_scalar66_previous_"+target;need(v66[name]===declarationRename(working[target],target,name),"whole scalar66 previous dispatcher "+name);}
  const v66Adds=Object.fromEntries(Object.entries(v66).filter(([n])=>n!=="entry"&&n!=="frame_valid"));
  need(Object.keys(v66Adds).length===16,"all sixteen original scalar66 helper definitions");
  stage("wide_F32_F64_STEP66",v66Adds,{entry:v66.entry,frame_valid:v66.frame_valid});
  const pow=parseModule(D["pow-focused"].raw),names=["powcompat_exp","powcompat_expscale","powcompat_exptail","powcompat_invc","powcompat_log","powcompat_logc","powcompat_logtail","powcompat_power","powcompat_round"];
  const shared=["add64","integer_i64_to_f64","mul64","multiply_high","native_elu_fma64","native_elu_pack128","native_elu_shift128_high","native_elu_shift128_low","pack64","shrjam","sub64"];
  for(const n of shared)need(same(id(pow[n]),currentFacts[n].body),"unchanged complete platform arithmetic "+n);
  for(const n of ["pow192_get","pow192_put"])need(pow[n]===working[n],"platform exact scratch access "+n);
  const beforeConfig=working.adam_scalar65_config,afterConfig=D["v3811-config"].raw;
  need(beforeConfig.split('"function":"pow192_power"').length===3&&beforeConfig.split('"function":"pow192_round"').length===3&&beforeConfig.replaceAll('"function":"pow192_power"','"function":"powcompat_power"').replaceAll('"function":"pow192_round"','"function":"powcompat_round"')===afterConfig,"platform config only four original target substitutions");
  stage("fixed_platform_bias_power",Object.fromEntries(names.map(n=>[n,pow[n]])),{adam_scalar65_config:afterConfig},[{function:"adam_scalar65_config",before_complete:beforeConfig,after_complete:afterConfig,power_call_replacements:2,round_call_replacements:2}]);
  need(added.length===93&&new Set(added).size===93,"exact ninety-three added functions");
  const finalOld=Object.keys(initial).map(n=>[n,working[n]]);
  need(finalOld.every(([n,r])=>r!==initial[n]),"all twenty published original replacements remain explicit");
  const restored={...working};
  for(const s of [...stages].reverse())for(const e of [...s.edits].reverse()){
    need(restored[e.name]===e.after,"exact staged after body before inverse "+s.name+"/"+e.name);
    if(e.kind==="add")delete restored[e.name];else restored[e.name]=e.before;
  }
  need(same(restored,initial),"complete logical source map inverse across six stages");
  const fullParsed=P.parse("hia-asm.v1 hepta.hia.program.v8 current_wide_adam_component\n"+Object.values(working).join(""));
  const signatures=Object.fromEntries(facts.core.map(x=>[x.name,x.ABI]));
  for(const[n,s]of Object.entries(fullParsed.signatures)){
    if(currentFacts[n])need(same(s,currentFacts[n].ABI),"all original public/helper ABIs preserved "+n);
    signatures[n]=s;
  }
  const callProof=[];
  for(const[n,raw]of Object.entries(working)){
    const types=P.signatureTypes(raw),rows=[];
    for(const line of raw.split("\n"))if(line.includes(" = call(")){
      const m=/^  (.+) = call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$/.exec(line);
      need(!!m,"complete new call syntax "+n);
      const args=m[2]?m[2].split(","):[],actual=args.map(x=>types[x]),results=m[1].split(",").map(x=>x.split(":")[1]),target=signatures[m[3]];
      need(!!target&&same(actual,target[0])&&same(results,target[1]),"complete call ABI "+n+" -> "+m[3]);
      rows.push({callee:m[3],signature:target});
    }
    callProof.push({name:n,body:id(raw),calls:rows.length,call_targets:[...new Set(rows.map(x=>x.callee))].sort()});
  }
  const calls=Object.fromEntries(facts.core.map(f=>[f.name,f.calls.map(x=>x[0])]));
  for(const[n,r]of Object.entries(working))calls[n]=[...new Set([...r.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]))];
  const support=new Set(facts.support.find(x=>x.name==="rng03").exports),done=new Set(),active=new Set();
  function visit(n){if(done.has(n)||support.has(n))return;need(Object.hasOwn(calls,n)&&!active.has(n),"current plus new complete call DAG "+n);active.add(n);for(const t of calls[n])visit(t);active.delete(n);done.add(n);}
  for(const n of Object.keys(calls))visit(n);
  need(done.size===3870,"full successor call graph resolved without recursion");
  const component={schema:"heptatorch.current-c55d-wide-adam.component.v1",parent:input.parent.source,parent_functions:3777,
    functions:3870,unchanged_parent_functions:3757,changed_parent_functions:Object.keys(initial),added_functions:added,
    stages,complete_old_originals:initial,complete_final_replacements:Object.fromEntries(finalOld),
    complete_final_additions:Object.fromEntries(added.map(n=>[n,working[n]])),
    Owner_source:pinOf(input.complete_Owner),RNG_source:facts.support.find(x=>x.name==="rng03").source,
    original_native_limits:{source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096},
    original_packing_limits:{functions:65,instructions:3600,blocks:1000},highest_ssa_limit:2047,
    prior_four_platform_math_differences_identity:pinOf(D["pow-four-differences"]),no_old_qualification_transfer:true,
    source_generation_only:true,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
  const report={schema:"heptatorch.current-c55d-wide-adam.preparation-review.v1",status:"PASS_SOURCE_COMPONENT_PREPARATION_ONLY",checks,
    counts:{checks:checks.length,stages:6,changed_parent_functions:20,added_functions:93,functions:3870,unchanged_parent_functions:3757,component_blocks:fullParsed.blocks,component_instructions:fullParsed.instructions},
    complete_component_identity:id(JSON.stringify(component,null,2)+"\n"),complete_direct_calls:callProof,
    complete_all_3870_call_DAG:true,whole_parent_source_received:false,whole_source_composed:false,
    original_Python_checkers_executed:false,original_functions_and_26k_Owner_preserved_by_explicit_composition:true,
    qualified_native_image:null,HIA_executed:false,native_executed:false,Torch_executed:false,
    platform_four_math_differences_retained:true,old_Adam16_and_current3777_gates_unchanged:true,qualification:"HOLD"};
  return {component,report};
}
