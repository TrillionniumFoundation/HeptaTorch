function reviewSqrtComponentCore(input,U,T,G) {
  "use strict";
  const checks=[],need=(ok,label,detail)=>{checks.push({label,pass:!!ok,...(detail===undefined?{}:{detail})});if(!ok)throw Error("sqrt component peer: "+label);};
  const id=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)});
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const raw=input.raw,source=JSON.parse(raw.source),composition=JSON.parse(raw.composition),ready=JSON.parse(raw.ready);
  const parentProfile=JSON.parse(raw["parent-profile"]),profile=JSON.parse(raw["candidate-profile"]);
  const parentFixture=JSON.parse(raw["parent-fixture"]),fixture=JSON.parse(raw["candidate-fixture"]),additions=JSON.parse(raw.additions);
  const baseline=JSON.parse(raw.baseline);
  for(const row of input.complete_input_identities)need(same(id(raw[row.key]),row.identity),"whole input "+row.key);
  need(ready.parent.publication==="60f9b939a655307a00fe84bac2ac17e4fd583602"||JSON.stringify(ready.parent).includes("60f9b939a655307a00fe84bac2ac17e4fd583602"),"fixed real Square parent");
  need(composition.complete_edits.length===8,"exact eight complete author edits");
  const key={API:"parent-api",profile:"parent-profile",fixture:"parent-fixture",baseline:"baseline"};
  const afterKey={API:"candidate-api",profile:"candidate-profile",fixture:"candidate-fixture",baseline:"baseline"};
  const current={};for(const k of Object.keys(key)){need(composition.complete_before[k]===raw[key[k]],"complete before "+k);current[k]=raw[key[k]];}
  const inverses=[];
  for(const [i,e] of composition.complete_edits.entries()){
    need(["API","profile","fixture"].includes(e.file)&&Number.isSafeInteger(e.offset),"bounded explicit edit "+i);
    need(current[e.file].slice(e.offset,e.offset+e.before.length)===e.before,"exact before segment "+i);
    need(same(U.identity(current[e.file]),e.before_whole),"full before identity "+i);
    current[e.file]=current[e.file].slice(0,e.offset)+e.after+current[e.file].slice(e.offset+e.before.length);
    need(same(U.identity(current[e.file]),e.after_whole),"full after identity "+i);
    inverses.push({index:i,file:e.file,label:e.label,before:e.before_whole,after:e.after_whole});
  }
  for(const k of Object.keys(key))need(current[k]===raw[afterKey[k]]&&current[k]===composition.complete_after[k],"complete candidate equals only listed edits "+k);
  for(const [ri,e] of composition.complete_edits.slice().reverse().entries()){
    need(current[e.file].slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse segment "+ri);
    current[e.file]=current[e.file].slice(0,e.offset)+e.before+current[e.file].slice(e.offset+e.after.length);
  }
  for(const k of Object.keys(key))need(current[k]===raw[key[k]],"full inverse restored "+k);
  function methods(text){
    const lines=text.match(/[^\n]*\n|[^\n]+$/g)||[];let cls=null,offset=0;const result=[];
    for(let i=0;i<lines.length;i++){
      const line=lines[i],c=/^class (\w+)\b/.exec(line);
      if(c)cls=c[1];else if(/^\S/.test(line))cls=null;
      const m=/^    def (\w+)\(/.exec(line);
      if(m&&cls){let end=i+1;while(end<lines.length&&!/^\S|^    (?:def |@)/.test(lines[end]))end++;
        result.push({class:cls,name:m[1],body:lines.slice(i,end).join(""),offset});}
      offset+=line.length;
    }
    return result;
  }
  const oldMethods=methods(raw["parent-api"]),newMethods=methods(raw["candidate-api"]);
  const onlyNew=newMethods.filter(m=>(m.class==="Tensor"&&m.name==="sqrt")||(m.class==="Runtime"&&m.name==="_sqrt"));
  need(oldMethods.length===79&&newMethods.length===81&&onlyNew.length===2,"79 original direct class definitions plus only two new methods");
  const kept=newMethods.filter(m=>!onlyNew.includes(m));
  for(let i=0;i<oldMethods.length;i++)need(oldMethods[i].class===kept[i].class&&oldMethods[i].name===kept[i].name&&oldMethods[i].body===kept[i].body,"unchanged original complete direct method "+i+" "+oldMethods[i].class+"."+oldMethods[i].name);
  need(raw["parent-api"].includes("def _decode(raw):\n    def pairs(items):")&&raw["candidate-api"].includes("def _decode(raw):\n    def pairs(items):"),"nested JSON pairs retained separately from class method census");
  const tensorSqrt=onlyNew.find(m=>m.class==="Tensor").body,runtimeSqrt=onlyNew.find(m=>m.class==="Runtime").body;
  need(tensorSqrt.includes("return self._live()._sqrt(self)"),"public sqrt delegates the same live Runtime");
  const order=["with self._lock:","self._check_open()","self._drain_locked()","self._require_tensor(value)","self._exchange_locked([(3, 11, value._handle)])","self._adopt_locked(record)","self._metadata_locked(result)","return result","except BaseException as primary:","result.close()","primary.add_note(","raise"];
  let last=-1;for(const t of order){const pos=runtimeSqrt.indexOf(t,last+1);need(pos>last,"new runtime call/cleanup order "+t);last=pos;}
  need(!/math\.|numpy|torch|struct\.|_matmul_operand\s*=|_grad_acquires\s*=|sqrtf|Python_gradient/.test(runtimeSqrt),"no numerical fallback or ownership provenance widening in new method");
  const constructor=kept.find(m=>m.class==="Tensor"&&m.name==="__init__").body;
  need(constructor.includes("self._matmul_operand, self._grad_acquires = False, False"),"new sqrt wrapper keeps original false provenance defaults");
  const projection=JSON.parse(raw["candidate-profile"]);delete projection.sqrt_extension;delete projection.domain.sqrt;
  need(profile.autograd_contract.metadata_dtype_origin===parentProfile.autograd_contract.metadata_dtype_origin.replace("/square/gradient","/square/sqrt/gradient"),"profile exact F32 metadata scope wording extension");
  need(same(profile.autograd_contract.ordinary_operations,parentProfile.autograd_contract.ordinary_operations.concat(["sqrt"])),"profile only appends ordinary sqrt operation");
  need(same(profile.autograd_contract.created_node_operations,parentProfile.autograd_contract.created_node_operations.concat([11])),"profile only appends graph kind11");
  projection.autograd_contract.metadata_dtype_origin=parentProfile.autograd_contract.metadata_dtype_origin;
  projection.autograd_contract.ordinary_operations=projection.autograd_contract.ordinary_operations.slice(0,-1);
  projection.autograd_contract.created_node_operations=projection.autograd_contract.created_node_operations.slice(0,-1);
  need(same(projection,parentProfile),"complete profile parent projection unchanged after exact declared extension");
  need(same(profile.sqrt_extension.request,[3,11])&&profile.sqrt_extension.created_graph_kind===11,"profile exact public3 operation11 kind11");
  need(profile.sqrt_extension.sqrt_results_not_matmul_operands===true&&profile.sqrt_extension.sqrt_results_not_new_retain_grad_targets===true,"profile does not widen matmul or retain-grad domain");
  for(const field of ["actual_native_executed","actual_reference_executed","actual_lifecycle_qualified","nonfinite_runtime_or_Torch_equivalence_qualified","zero_input_backward_qualified","Python_gradient_math","new_owner_or_session_implementation"])need(profile.sqrt_extension[field]===false,"profile HOLD/unchanged boundary "+field);
  need(raw["candidate-api"].includes('_SPEC = {"bytes":'+U.identity(raw["candidate-profile"]).bytes+',"sha256":"'+U.identity(raw["candidate-profile"]).sha256+'"}'),"API exact complete profile identity");
  function caseTexts(text) {
    const marker=text.indexOf('"cases"'),start=text.indexOf("[",marker);let i=start+1,values=[];
    while(i<text.length){while(/\s|,/.test(text[i]))i++;if(text[i]==="]")break;
      need(text[i]==="{","case is a complete object");const at=i;let depth=0,quoted=false,escaped=false;
      for(;i<text.length;i++){const ch=text[i];if(quoted){if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch==='"')quoted=false;continue;}
        if(ch==='"'){quoted=true;continue;}if(ch==="{"||ch==="[")depth++;else if(ch==="}"||ch==="]"){depth--;if(depth===0){i++;break;}}}
      need(depth===0&&!quoted,"complete case lexical extent");values.push(text.slice(at,i));
    }
    return values;
  }
  const oldCaseTexts=caseTexts(raw["parent-fixture"]),newCaseTexts=caseTexts(raw["candidate-fixture"]);
  need(oldCaseTexts.length===72&&newCaseTexts.length===80,"original 72 and complete 80 cases");
  for(let i=0;i<72;i++)need(oldCaseTexts[i]===newCaseTexts[i],"old case complete lexical bytes "+i);
  need(same(fixture.cases.slice(72),additions.cases),"complete eight additions appended in fixed order");
  need(same(fixture.host_rejections.slice(0,35),parentFixture.host_rejections)&&same(fixture.host_rejections.slice(35),additions.host_rejections),"all old35 and only new3 host refusals");
  const projectFixture=JSON.parse(raw["candidate-fixture"]);projectFixture.cases=projectFixture.cases.slice(0,72);projectFixture.host_rejections=projectFixture.host_rejections.slice(0,35);delete projectFixture.sqrt_extension;
  need(same(projectFixture,parentFixture),"all other complete fixture fields remain parent values");
  need(baseline.cases.length===8&&raw.baseline===composition.complete_before.baseline&&raw.baseline===composition.complete_after.baseline,"baseline eight exact whole source retained");
  const all=fixture.cases.flatMap(c=>c.actions),old=parentFixture.cases.flatMap(c=>c.actions),fresh=additions.cases.flatMap(c=>c.actions);
  const pop={cases:fixture.cases.length,actions:all.length,captures:all.filter(a=>a.expected!==undefined&&a.expected!==null).length+2,grad_actions:all.filter(a=>a.op==="grad").length,same_grad_actions:all.filter(a=>a.op==="same_grad").length,backward_actions:all.filter(a=>a.op==="backward").length,native_refusals:all.filter(a=>a.native_status!==undefined).length,host_refusals:fixture.host_rejections.length};
  need(same(pop,{cases:80,actions:1036,captures:558,grad_actions:191,same_grad_actions:83,backward_actions:91,native_refusals:8,host_refusals:38}),"complete population independently counted with two inherited lifecycle captures");
  need(same(pop,fixture.sqrt_extension.complete_population),"fixture census agrees with actual appended actions");
  need(same(all.filter(a=>a.native_status!==undefined),old.filter(a=>a.native_status!==undefined)),"all eight original native status refusals unchanged");
  need(fresh.filter(a=>a.op==="sqrt").length===9&&fresh.filter(a=>a.op==="backward").length===9,"new sqrt and backward actions have exact counts");
  need(fresh.filter(a=>a.op==="grad").length===15&&fresh.filter(a=>a.expected!==undefined&&a.expected!==null).length===46,"new grad and capture counts");
  need(!fresh.some(a=>a.op==="matmul"||a.op==="retain_grad"||a.native_status!==undefined),"new eight cases do not claim new retain/matmul/refusal admission");
  function negativeZeroTokens(text){const out=[];for(const m of text.matchAll(/"(?:[^"\\]|\\.)*"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/g)){if(m[0][0]!=='"'&&m[0][0]==="-"&&Number(m[0])===0)out.push({offset:m.index,token:m[0]});}return out;}
  const oldZeros=negativeZeroTokens(raw["parent-fixture"]),newZeros=negativeZeroTokens(raw["candidate-fixture"]),addedZeros=negativeZeroTokens(raw.additions);
  need(oldZeros.length===102&&newZeros.length===114&&addedZeros.length===12,"numeric negative-zero lexemes 102 plus12, quoted strings excluded");
  need(source.complete_selected_functions.length===279&&source.complete_module_origins.length===42,"complete fixed source-cut population, not a transitive closure");
  need(source.scope.whole_transitive_closure_claimed===false&&source.scope.HIA_modified===false,"source cut keeps limited closure and unchanged HIA");
  need(same(U.identity(source.complete_support_module),source.Owner),"whole original Owner body identity");
  need(same(source.request,[3,11])&&source.created_kind===11,"source-cut request/kind");
  const originalBodies=[];
  const modules=new Map(input.complete_modules.map(m=>[m.pin.path,m]));
  for(const m of input.complete_modules){
    need(same(id(m.raw),{blob_sha:m.pin.blob_sha,bytes:m.pin.bytes,sha256:m.pin.sha256}),"entire original source module "+m.pin.name);
    need(source.complete_module_origins.some(p=>p.blob_sha===m.pin.blob_sha&&p.path===m.pin.path&&p.sha256===m.pin.sha256&&p.bytes===m.pin.bytes),"module is exact frozen source-cut origin "+m.pin.name);
  }
  for(const f of source.complete_selected_functions){
    need(same(U.identity(f.body),{bytes:f.bytes,sha256:f.sha256})&&f.body.startsWith(f.header+"\n")&&f.header.includes(" entry(")&&f.body.endsWith("end\n"),"complete executable function body "+f.name);
    const m=Array.from(modules.values()).find(m=>f.module.endsWith("/"+m.pin.path));
    if(m){const complete=T.encode(m.raw);need(T.decode(complete.slice(f.offset,f.offset+f.bytes))===f.body,"whole module byte-offset function binding "+f.name);originalBodies.push({name:f.name,module:m.pin.blob_sha,offset:f.offset,bytes:f.bytes,sha256:f.sha256});}
  }
  need(input.complete_modules.length===17,"focused original source module population");
  return {schema:"heptatorch.sqrt-component.independent-core-source-review.v1",status:"PASS_FOCUSED_SOURCE_ONLY",check_count:checks.length,complete_checks:checks,complete_candidate_identities:{API:id(raw["candidate-api"]),profile:id(raw["candidate-profile"]),fixture:id(raw["candidate-fixture"])},complete_inverse_edit_results:inverses,method_census:{parent_direct_class_methods:79,current_direct_class_methods:81,parent:{NativeError:1,Tensor:35,Runtime:43},current:{NativeError:1,Tensor:36,Runtime:44},decode_pairs_separate:true,Python_AST_executed:false},complete_old_method_identities:oldMethods.map(m=>({class:m.class,name:m.name,...U.identity(m.body)})),population:pop,new_population:{cases:8,actions:91,captures:46,grad_actions:15},negative_zero_lexemes:{parent:102,additional:12,current:114},complete_independently_bound_body_origins:originalBodies,scope:{SOURCE_only:true,whole_source_modules_read:17,whole_source_module_bytes:input.complete_modules.reduce((n,m)=>n+m.pin.bytes,0),selected_function_body_identities_checked:279,all42_modules_independently_read:false,actual_native:false,actual_Torch:false,actual_Owner_lifecycle:false,full_consumer_integration:false,original_cases_executed:false}};
}