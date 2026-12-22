function auditSub12OneSidedBridge(input,readWhole,H){
  const checks=[],reads=[];
  function need(ok,name){if(!ok)throw Error("Sub12 strict bridge review: "+name);checks.push(name);}
  function same(a,b){
    function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
    return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  }
  function triple(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  const raw={};
  for(const [role,pin] of Object.entries(input.roles)){
    const value=readWhole(pin);
    need(typeof value==="string"&&same(H.identity(value),triple(pin)),"whole fixed input "+role);
    raw[role]=value;reads.push({role,...pin});
  }
  const packet=JSON.parse(raw.derivation),component=JSON.parse(raw.component),successor=JSON.parse(raw.successor);
  need(packet.complete_sources.length===4&&packet.actual_D_generated===false,"four unapplied sources and no fabricated declaration");
  const production=[];
  for(const row of packet.complete_sources){
    need(row.complete_before===raw["before_"+row.role]&&row.complete_after===raw["after_"+row.role],
         "complete before and after separately bound "+row.role);
    need(same(H.identity(row.complete_before),triple(row.before))
         &&same(H.identity(row.complete_after),triple(row.after)),"all source identities "+row.role);
    let result=row.complete_before;
    if(row.edit_kind==="unique_ordered_literal_edits"){
      for(const edit of row.edits){
        need(typeof edit.before==="string"&&edit.before.length>0&&result.split(edit.before).length-1===1,"unique forward source edit "+row.role+" "+edit.label);
        result=result.replace(edit.before,()=>edit.after);
      }
      need(result===row.complete_after,"entire forward source "+row.role);
      for(const edit of [...row.edits].reverse()){
        need(typeof edit.after==="string"&&edit.after.length>0&&result.split(edit.after).length-1===1,"unique inverse source edit "+row.role+" "+edit.label);
        result=result.replace(edit.after,()=>edit.before);
      }
    }else{
      need(row.edit_kind==="top_level_JSON_fields","bounded source edit kind");
      const object=JSON.parse(result);
      for(const edit of row.edits){need(same(object[edit.key],edit.before),"exact protocol field before "+edit.key);object[edit.key]=edit.after;}
      need(JSON.stringify(object,null,2)+"\n"===row.complete_after,"entire forward protocol");
      for(const edit of [...row.edits].reverse()){if(Object.prototype.hasOwnProperty.call(edit,"before"))object[edit.key]=edit.before;else delete object[edit.key];}
      result=JSON.stringify(object,null,2)+"\n";
    }
    need(result===row.complete_inverse&&result===row.complete_before,"entire inverse source "+row.role);
    production.push({role:row.role,before:row.before,after:row.after,edits:row.edits.length});
  }
  function pythonFunction(source,name){
    const lines=source.split("\n"),start=lines.findIndex(s=>s.startsWith("def "+name+"("));
    need(start>=0,"actual Python function present "+name);
    let end=start+1,last=start;
    for(;end<lines.length;end++){
      if(lines[end]&&!/^\s/.test(lines[end]))break;
      if(lines[end].trim())last=end;
    }
    return lines.slice(start,last+1).join("\n")+"\n";
  }
  const oldNames=[...raw.before_common.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]);
  const unchangedCommon=oldNames.filter(n=>n!=="sources"&&n!=="declaration");
  for(const name of unchangedCommon)need(pythonFunction(raw.before_common,name)===pythonFunction(raw.after_common,name),"entire original custody/module function unchanged "+name);
  const classStart=raw.before_common.indexOf("class Inputs("),classEnd=raw.before_common.indexOf("\ndef write(",classStart);
  need(raw.after_common.includes(raw.before_common.slice(classStart,classEnd)),"actual original Inputs custody class unchanged");
  need(pythonFunction(raw.before_check_source,"module_controls")===pythonFunction(raw.after_check_source,"module_controls"),"all eighteen original module controls unchanged");
  need(pythonFunction(raw.before_check_source,"main")===pythonFunction(raw.after_check_source,"main"),"actual SOURCE CLI unchanged");
  const originalSix=raw.before_check_source.slice(raw.before_check_source.indexOf("        def refused(label,function):"),raw.before_check_source.indexOf("        report.update(status="));
  need(raw.after_check_source.includes(originalSix),"all six original declaration refusal controls unchanged");
  need(raw.after_check_source.includes("complete_function_successor_controls=[]")
       &&raw.after_check_source.includes("len(rows)==14")
       &&raw.after_check_source.includes("function_successor_controls(env,report)"),"fourteen new controls have a separate report population");
  const api=new Function(raw.after_builder+";return {fixed:FIXED,validate:validateF64Sub12FunctionSuccessor};")();
  const oldFixed=new Function(raw.before_builder+";return FIXED;")();
  const protocol=JSON.parse(raw.after_builder_protocol);
  need(same(api.fixed,protocol.fixed),"actual builder fixed inputs and public protocol exactly agree");
  need(same(api.fixed.component,input.roles.component)&&same(api.fixed.function_successor,input.roles.successor),"two complete component pins are independently fixed");
  const current=api.validate(component,successor,H,(ok,name)=>need(ok,"actual builder helper: "+name));
  need(current.length===4&&current[2].name==="f64binaryad_saved_check"
       &&same(current[2].current_identity,current[2].original_identity),"actual fourth Saved checker is byte-identical");
  need(raw.after_common.includes("ORIGINAL_SUB_COMPONENT="+JSON.stringify(input.roles.component))
       &&raw.after_common.includes("ONE_SIDED_SUB_SUCCESSOR="+JSON.stringify(input.roles.successor)),
       "Python loader fixes the same complete original and successor pins");
  need(raw.after_common.includes('inverse==row["complete_inverse"]==before')
       &&raw.after_common.includes('forward==after')
       &&raw.after_common.includes('inverse.count(edit["after"])==1')
       &&raw.after_common.includes('forward.count(left)==1'),"Python loader enforces whole ordered unique forward and inverse edits");
  need(raw.after_common.includes('function_source_identity(current)==row["function"]==wanted["current_identity"]')
       &&raw.after_common.includes('row["original_function"]==wanted["original_identity"]')
       &&raw.after_common.includes('complete current physical unit binding'),"actual current unit, range, identity and original obligation remain separate");
  need(raw.after_builder.includes("function:H.identity(row.complete_current),original_function:row.original_identity")
       &&raw.after_builder.includes("const required=current_functions.map")
       &&raw.after_builder.includes("FIXED.component,FIXED.function_successor,FIXED.population_plan")
       &&raw.after_builder.includes("function_successor:FIXED.function_successor"),"real builder output and complete immutable SOURCE basis bind the successor");
  for(const role of ["cases","worker","readback","run"]){
    const pin=input.roles["unchanged_"+role];
    const bound={path:pin.path,...triple(pin)};
    need(same(api.fixed.production.find(p=>p.path===pin.path),bound)
         &&same(oldFixed.production.find(p=>p.path===pin.path),bound),"original numerical/process source unchanged "+role);
  }
  need(api.fixed.production.length===6
       &&same(api.fixed.production.map(p=>p.path),oldFixed.production.map(p=>p.path))
       &&same(api.fixed.population_plan,oldFixed.population_plan)
       &&same(api.fixed.original_module_roles,oldFixed.original_module_roles),"same six Python paths, original twelve-case plan and every unchanged custody module");
  need(raw.after_common.includes('d["population"]==12 and d["comparisons"]==24 and d["processes"]==4')
       &&raw.after_common.includes('dict(source=600,native=600,reference=600)')
       &&raw.after_builder.includes('population:12,comparisons:24,processes:4')
       &&raw.after_builder.includes('both_tracked:true'),"original Sub12 numerical scope and process limits stay exact");
  need(raw.after_common.includes('mutable active contract is excluded from immutable SOURCE reads')
       &&raw.after_builder.includes('canonical mutable current native contract excluded from every immutable source set'),"active canonical native contract remains excluded");
  const negative=[];
  function cloned(){return JSON.parse(JSON.stringify(successor));}
  function refusal(name,mutate,expected){
    const value=cloned();mutate(value);
    let captured=null;
    try{api.validate(component,value,H,(ok,label)=>{if(!ok)throw Error(label);});}
    catch(error){captured={type:error.name,message:error.message};}
    need(captured!==null&&captured.message.includes(expected),"actual JS helper refuses "+name);
    negative.push({name,classification:"NON_NATIVE_ACTUAL_JS_SOURCE_HELPER",complete_error:captured});
  }
  refusal("missing-successor",s=>s.complete_replacements.pop(),"complete unique successor order");
  refusal("added-function",s=>s.added_functions.push({name:"not_permitted"}),"only the three fixed");
  refusal("nonoriginal-before",s=>s.complete_replacements[0].complete_before+="\n","whole successor before");
  refusal("changed-current-body",s=>s.complete_replacements[0].complete_after+="\n","complete function and identity");
  refusal("incomplete-inverse",s=>s.complete_replacements[0].complete_inverse+="\n","whole successor before");
  refusal("missing-edit",s=>s.complete_replacements[0].literal_edits.pop(),"exact per-function edit population");
  refusal("nonunique-forward",s=>s.complete_replacements[0].literal_edits[0].before="\n","unique complete forward");
  refusal("nonunique-inverse",s=>{
    const row=s.complete_replacements[0];row.literal_edits[0].after="\n";
    let changed=row.complete_before;
    for(const edit of row.literal_edits)changed=changed.replace(edit.before,()=>edit.after);
    row.complete_after=changed;row.after_identity=H.identity(changed);
  },"unique complete inverse");
  refusal("different-edit",s=>s.complete_replacements[0].literal_edits[0].after+="\n","all complete ordered edits");
  refusal("changed-Saved",s=>s.unchanged_saved_check.complete_body+="\n","fourth Saved checker");
  need(negative.length===10,"ten distinct complete-text rejection controls use the actual builder helper");
  return {schema:"heptatorch.sub12.strict-one-sided-source-bridge.finite-review.v1",
    status:"PASS_FINITE_SOURCE_UNAPPLIED_FINAL_IMAGE_PENDING",complete_inputs:reads,
    production,whole_original_source_inverses:true,unchanged_common_functions:unchangedCommon,
    functions:current.map(({name,current_identity,original_identity})=>({name,current_identity,original_identity})),
    actual_hosted_JS_helper:{positive_passed:true,negative_control_count:negative.length,complete_negative_controls:negative},
    preserved:{cases:12,comparisons:24,processes:4,timeout_seconds:600,original_declaration_controls:6,original_module_controls:18},
    generated_future_CPython_controls:{function_successor:14,executed:false},
    checks,check_count:checks.length,actual_D_generated:false,actual_CPython:false,actual_native:false,actual_Torch:false,
    full_graph_repeated:false,refs_modified:false};
}
