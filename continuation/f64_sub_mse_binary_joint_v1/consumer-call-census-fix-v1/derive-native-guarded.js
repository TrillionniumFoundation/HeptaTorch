// Deterministic native consumer successor: inputs are complete, already-frozen source contracts and files.
// Does not compose HIA, run Python, execute tools, or assign actual native qualification.
function createJointNativeConsumerDeriver(U) {
  "use strict";
  const copy=x=>JSON.parse(JSON.stringify(x));
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n";
  const equal=(a,b)=>encode(a)===encode(b);
  function need(ok,message){if(!ok)throw Error(message);}
  function full(rec,label) {
    need(rec&&typeof rec.raw==="string"&&rec.pin&&typeof rec.pin.path==="string","complete record: "+label);
    const got=U.identity(rec.raw);
    for(const k of ["blob_sha","bytes","sha256"])need(got[k]===rec.pin[k],"whole "+label+" "+k);
    return rec.raw;
  }
  function pin(path,raw){return {path,...U.identity(raw)};}
  function textFile(rec,changes,label) {
    const original=full(rec,label);let raw=original;const edits=[];
    for(const c of changes){
      if(c.before===c.after)continue;
      let seen=0,pos=0;
      while(true){const at=raw.indexOf(c.before,pos);if(at<0)break;
        need(c.before.length>0,"nonempty literal");
        edits.push({label:c.label,offset:at,before:c.before,after:c.after});
        raw=raw.slice(0,at)+c.after+raw.slice(at+c.before.length);
        pos=at+c.after.length;seen++;
      }
      need(seen===c.count,"literal count "+label+" "+c.label+": "+seen+" vs "+c.count);
    }
    let restored=raw;
    for(const e of [...edits].reverse()){
      need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse after "+label);
      restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);
    }
    need(restored===original,"complete text inverse "+label);
    return {role:label,raw,pin:pin(rec.pin.path,raw),derivation:{kind:"text",role:label,before:rec.pin,after:pin(rec.pin.path,raw),edits}};
  }
  function delta(a,b,path=[],out=[]){
    if(equal(a,b))return out;
    if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){
      for(const k of [...new Set([...Object.keys(a),...Object.keys(b)])].sort()){
        if(!(k in a)||!(k in b))out.push({path:[...path,k],before_present:k in a,after_present:k in b,...(k in a?{before:copy(a[k])}:{}),...(k in b?{after:copy(b[k])}:{})});
        else delta(a[k],b[k],[...path,k],out);
      }
    } else out.push({path,before_present:true,after_present:true,before:copy(a),after:copy(b)});
    return out;
  }
  function apply(root,edits,reverse){
    let out=copy(root);
    for(const e of reverse?[...edits].reverse():edits){
      const a=reverse?"after":"before",b=reverse?"before":"after";
      let parent=out;for(const k of e.path.slice(0,-1))parent=parent[k];
      const k=e.path[e.path.length-1];
      need((k in parent)===e[a+"_present"],"JSON presence inverse");
      if(e[a+"_present"])need(equal(parent[k],e[a]),"JSON value inverse");
      if(e[b+"_present"])parent[k]=copy(e[b]);else delete parent[k];
    }return out;
  }
  function jsonFile(rec,body,label){
    const beforeRaw=full(rec,label),old=JSON.parse(beforeRaw),edits=delta(old,body);
    need(equal(apply(old,edits,false),body)&&equal(apply(body,edits,true),old),"complete JSON forward/inverse "+label);
    const raw=encode(body);
    // Preserve the exact original raw separately; JSON inverse is also checked against its full original identity.
    const restored=apply(body,edits,true);
    need(U.identity(beforeRaw).sha256===rec.pin.sha256&&equal(restored,old),"whole original JSON "+label);
    let start=0;while(start<beforeRaw.length&&start<raw.length&&beforeRaw[start]===raw[start])start++;
    let suffix=0;while(suffix<beforeRaw.length-start&&suffix<raw.length-start&&beforeRaw[beforeRaw.length-1-suffix]===raw[raw.length-1-suffix])suffix++;
    const raw_edit={offset:start,before:beforeRaw.slice(start,beforeRaw.length-suffix),after:raw.slice(start,raw.length-suffix)};
    need(beforeRaw.slice(0,start)+raw_edit.after+beforeRaw.slice(start+raw_edit.before.length)===raw,"whole UTF8 JSON forward "+label);
    need(raw.slice(0,start)+raw_edit.before+raw.slice(start+raw_edit.after.length)===beforeRaw,"whole UTF8 JSON inverse "+label);
    return {role:label,raw,pin:pin(rec.pin.path,raw),derivation:{kind:"JSON",role:label,before:rec.pin,after:pin(rec.pin.path,raw),original_encoding_is_canonical:encode(old)===beforeRaw,edits,complete_raw_edit:raw_edit}};
  }
  function consumerPopulation(raw,field) {
    const anchor='source["'+field+'"] == dict(';
    need(raw.split(anchor).length===2,"one literal consumer population: "+field);
    const start=raw.indexOf(anchor)+anchor.length,end=raw.indexOf(")",start);
    need(end>start,"complete literal consumer population: "+field);
    const text=raw.slice(start,end),value={};
    for(const piece of text.split(",")){
      const m=/^\s*([a-z][a-z0-9_]*)\s*=\s*([0-9]+)\s*$/.exec(piece);
      need(m&&!Object.prototype.hasOwnProperty.call(value,m[1]),"unique integer-only consumer population: "+field);
      const number=Number(m[2]);
      need(Number.isSafeInteger(number)&&number>=0,"safe actual count "+field+":"+m[1]);
      value[m[1]]=number;
    }
    const keys=field==="complete_counts"
      ?["all_calls","changed_units","core_functions","external_calls","global_exports","native_definitions","objects","whole_unchanged_units"]
      :["all_calls","core_functions","external_calls","global_exports","native_definitions","objects"];
    need(equal(Object.keys(value).sort(),keys),"complete original consumer population keyset: "+field);
    return {start,end,text,value};
  }
  function validateConsumerCensus(source,raw) {
    need(raw.split('source["packing_strategy"] == spec["packing_strategy"]').length===2,
         "original complete packing equality remains explicit");
    const result={};
    for(const field of ["complete_counts","qualification_only_counts"]){
      const found=consumerPopulation(raw,field);
      need(equal(found.value,source[field]),"complete literal consumer census equals fixed actual SOURCE: "+field);
      need(found.value.external_calls<32768,"unchanged strict external call limit");
      result[field]=copy(found.value);
    }
    return result;
  }
  function refreshConsumerCensus(sourceRecord,consumerRecord) {
    const source=JSON.parse(full(sourceRecord,"fixed actual consumer census SOURCE"));
    let raw=full(consumerRecord,"strict consumer to refresh");
    const fields=["complete_counts","qualification_only_counts"],changes=[];
    for(const field of fields){
      const found=consumerPopulation(raw,field);
      need(equal(Object.keys(found.value).sort(),Object.keys(source[field]).sort()),
           "SOURCE and consumer have complete identical count fields");
      for(const key of Object.keys(found.value)){
        need(Number.isSafeInteger(source[field][key])&&source[field][key]>=0,
             "actual SOURCE integer: "+field+":"+key);
        if(key!=="all_calls"&&key!=="external_calls")
          need(found.value[key]===source[field][key],"non-call population change requires explicit implementation: "+field+":"+key);
      }
      need(source[field].external_calls<32768,"original external call cap");
      for(const key of ["all_calls","external_calls"]){
        const before=found.value[key],after=source[field][key];
        if(before===after)continue;
        const needle=key+"="+before;
        need(found.text.split(needle).length===2,"one actual numeric literal "+field+":"+key);
        changes.push({label:field+"."+key+" from complete fixed SOURCE",before:needle,after:key+"="+after,count:1});
      }
    }
    const result=textFile(consumerRecord,changes,"consumer checker");
    result.complete_actual_census=validateConsumerCensus(source,result.raw);
    result.complete_fixed_SOURCE=copy(sourceRecord.pin);
    return result;
  }
  function deriveCore(B,X){
    const S0=JSON.parse(full(B.source,"old SOURCE")),N0=JSON.parse(full(B.native,"old native"));
    const S=JSON.parse(full(X.source,"new SOURCE"));
    full(X.checker,"new source checker");
    validateConsumerCensus(S,full(X.consumer,"new strict consumer"));
    const PM=JSON.parse(full(X.planManifest,"new physical plan manifest"));
    need(PM.schema==="heptatorch.mse4005.scalar-view44-complete-physical-parts.v1","exact view44 physical plan schema");
    need(equal(X.planManifest.pin,S.complete_plan_manifest),"SOURCE binds exact physical plan manifest");
    need(equal(S.complete_aggregate_reconstruction_descriptor.plan_manifest,S.complete_plan_manifest)&&equal(S.complete_aggregate_reconstruction_descriptor.plan,S.complete_plan_identity)&&equal(S.complete_aggregate_reconstruction_descriptor.source_interface,S.source_interface),"one exact reconstructed source storage identity");
    need(S.schema===S0.schema&&S.profile===S0.profile&&S.runtime_source_profile===S0.runtime_source_profile,"same canonical SOURCE protocol");
    need(equal(S.limits,S0.limits),"all compiler/image/source/stack limits preserved");
    need(S.status==="SOURCE_ONLY_NO_IMAGE"&&S.native_execution_enabled===false&&S.native_image===null,"new SOURCE unqualified");
    need(Object.values(S.qualification).every(v=>v===false),"no SOURCE qualification transfer");
    const A=S.complete_counts,Q=S.qualification_only_counts,A0=S0.complete_counts,Q0=S0.qualification_only_counts;
    need(A.core_functions===4005&&A.native_definitions===4033&&A.global_exports===4016&&A.objects===64,"exact current main population");
    need(Q.core_functions===4005&&Q.native_definitions===4034&&Q.global_exports===4017&&Q.objects===64,"exact current probe population");
    need(Number.isSafeInteger(A.all_calls)&&Number.isSafeInteger(A.external_calls)&&A.external_calls<32768&&
         Number.isSafeInteger(Q.all_calls)&&Number.isSafeInteger(Q.external_calls)&&Q.external_calls<32768,"strict exact actual SOURCE census");
    need(S.complete_units.length===64&&new Set(S.complete_units.map(r=>r.name)).size===64,"64 unique complete units");
    need(equal(S.authored_component,S0.authored_component)&&equal(S.complete_candidate_functions,S0.complete_candidate_functions),"fixed view44 authored body unchanged");
    for(const k of ["owners_probe","owners_probe_storage","probe","original_builder","SSA","structure"])need(equal(S[k],S0[k]),"original native dependency "+k);
    const u49=S.complete_units.find(r=>r.name==="main_callforward_3908_v1_49"),u490=S0.complete_units.find(r=>r.name==="main_callforward_3908_v1_49");
    need(u49&&u490&&u49.path===u490.path,"canonical new unit49 path");
    full(X.unit49,"new whole unit49");
    for(const k of ["path","blob_sha","bytes","sha256"])need(X.unit49.pin[k]===u49[k],"whole unit49 SOURCE binding "+k);
    const census=S.complete_inverse_layers.current_to4005_scalar;
    need(census.additions===0&&census.unchanged_body_moves===1,"no new functions or optional FMA move");
    for(const name of ["main_callforward_3908_v1_15","main_callforward_3908_v1_27"])need(equal(S.complete_units.find(r=>r.name===name),S0.complete_units.find(r=>r.name===name)),"optional FMA units remain exact: "+name);
    const result=[],out={};
    const emit=x=>{result.push(x);out[x.role]=x;return x;};
    const ct=(oldn,newn,count)=>({label:"exact actual source call census",before:String(oldn),after:String(newn),count});
    emit(textFile(B.files["build.py"],[
      ct(A0.all_calls,A.all_calls,2),ct(A0.external_calls,A.external_calls,3),
      ct(Q0.all_calls,Q.all_calls,1),ct(Q0.external_calls,Q.external_calls,2)],"build.py"));
    emit(textFile(B.files["prepare.py"],[
      ct(A0.all_calls,A.all_calls,2),ct(A0.external_calls,A.external_calls,2),
      ct(Q0.all_calls,Q.all_calls,1),ct(Q0.external_calls,Q.external_calls,1)],"prepare.py"));
    emit(textFile(B.files["owned_entry.py"],[ct(Q0.external_calls,Q.external_calls,1)],"owned_entry.py"));
    for(const role of ["activate_source.py","activate_source_workspace.py"])emit(textFile(B.files[role],[
      {label:"exact current complete source byte count",before:String(S0.source.bytes),after:String(S.source.bytes),count:1},
      {label:"exact current complete source SHA256",before:S0.source.sha256,after:S.source.sha256,count:1}],role));
    emit(textFile(B.files["compile_unit49.py"],[
      {label:"accurate diagnostic scope",before:"Compile only the repaired forward-admission unit49 under the unchanged fixed compiler.",after:"Compile only the current MSE binary-composition unit49 under the unchanged fixed compiler.",count:1},
      {label:"exact current unit49 bytes and SHA256",before:"UNIT = dict(bytes="+u490.bytes+", sha256="+JSON.stringify(u490.sha256)+")",after:"UNIT = dict(bytes="+u49.bytes+", sha256="+JSON.stringify(u49.sha256)+")",count:1},
      {label:"exact current unit49 Git identity",before:"UNIT_BLOB = "+JSON.stringify(u490.blob_sha),after:"UNIT_BLOB = "+JSON.stringify(u49.blob_sha),count:1}],"compile_unit49.py"));
    const common=textFile(B.files["common.py"],[
      {label:"exact actual packing strategy",before:JSON.stringify(S0.packing_strategy.name),after:JSON.stringify(S.packing_strategy.name),count:1}],"common.py");
    if(common.raw!==B.files["common.py"].raw)emit(common);else out["common.py"]=common;
    const N=copy(N0);
    N.candidate_source=copy(S.source);N.candidate_manifest=copy(S.manifest);
    N.source_contract=copy(X.source.pin);N.source_checker=copy(X.checker.pin);N.source_interface=copy(S.source_interface);
    N.packing_strategy=copy(S.packing_strategy);N.complete_source_inverse_layers=copy(S.complete_inverse_layers);
    N.view44_placement_component=copy(S.canonical_component);N.view44_profile=copy(S.view44_profile);
    for(const k of X.metadata_fields||[]){need(k in S,"actual new SOURCE metadata "+k);N[k]=copy(S[k]);}
    Object.assign(N.source_population,{
      all_calls:A.all_calls,candidate_core_functions:A.core_functions,changed_units:A.changed_units,
      external_calls:A.external_calls,global_exports:A.global_exports,native_defined_functions:A.native_definitions,
      objects:A.objects,whole_unchanged_units:A.whole_unchanged_units,
      qualification_only_all_calls:Q.all_calls,qualification_only_external_calls:Q.external_calls,
      qualification_only_global_exports:Q.global_exports,qualification_only_native_defined_functions:Q.native_definitions
    });
    for(const role of Object.keys(N.local_inputs))if(out[role])N.local_inputs[role]=Object.fromEntries(Object.keys(N0.local_inputs[role]).map(k=>[k,copy(out[role].pin[k])]));
    N.scope.F64_one_sided_subtraction_application_qualification=false;
    N.scope.F64_MSE_binary_composition_application_qualification=false;
    const oldInverse=N0.required_future_native_evidence[1];
    need(oldInverse==="complete eight-replacement/zero-addition/twelve-edit inverse with the original one-body view move to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions","original complete inverse evidence requirement");
    N.required_future_native_evidence[1]="complete "+census.replacements+"-replacement/"+census.additions+"-addition/"+census.exact_edits+"-edit inverse with the original "+census.unchanged_body_moves+"-body view move to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions";
    for(const [index,oldCount,newCount] of [[4,A0.external_calls,A.external_calls],[6,Q0.external_calls,Q.external_calls]]){
      const before=N0.required_future_native_evidence[index];
      need(before.split(String(oldCount)).length===2,"exact original actual-ELF evidence count");
      N.required_future_native_evidence[index]=before.replace(String(oldCount),String(newCount));
    }
    N.required_future_native_evidence.push("same-image one-sided F64 subtraction and leaf/view binary add/sub/multiply composed into MSE mean, sum and none with explicit seeds, including shared parents, retained second backward and original Saved rejection order; no numerical qualification from SOURCE alone");
    need(N.native_execution_enabled===false&&N.actual_native_image===null&&N.actual_source_qualification===null&&N.source_publication===null&&N.native_qualification===null,"no native activation in producer");
    need(equal(N.regression_population,N0.regression_population)&&equal(N.tools,N0.tools)&&equal(N.dependencies,N0.dependencies)&&equal(N.reference_inputs,N0.reference_inputs),"all original tools and gates retained");
    need(equal(N.original_source_object_stack_limits,N0.original_source_object_stack_limits)&&equal(N.packing_limits,N0.packing_limits)&&N.strict_external_call_limit===32768,"native limits unchanged");
    const native=emit(jsonFile(B.native,N,"native contract"));
    return {schema:"heptatorch.sub-mse-joint.native-consumer-derivation.v1",files:result,out,native,
      new_source_contract:X.source.pin,new_source_checker:X.checker.pin,new_consumer_checker:X.consumer.pin,
      complete_actual_main_counts:copy(A),complete_actual_probe_counts:copy(Q),
      complete_actual_inverse_census:copy(census),metadata_fields:copy(X.metadata_fields||[]),
      actual_native:false,actual_CPython:false,actual_compiler:false,ref_write:false};
  }
  return {deriveCore,textFile,jsonFile,full,encode,copy,equal,delta,apply,pin,consumerPopulation,validateConsumerCensus,refreshConsumerCensus};
}
