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

  function relocation(B,X) {
    const S0=JSON.parse(full(B.source,"actual canonical R5 SOURCE before"));
    const S=JSON.parse(full(X.source,"actual Parameter SOURCE after"));
    const R=S.parameter_reply_revision,P=JSON.parse(full(X.parameterComponent,"whole authored Parameter replacement"));
    need(B.source.pin.blob_sha==="6eeb4d48418cc5d1043a6f42c3395ca855c606aa","exact actual R5 SOURCE before");
    need(equal(X.parameterComponent.pin,S.parameter_reply_component)&&equal(R.authored_component,S.parameter_reply_component),"exact authored Parameter component");
    need(P.schema==="heptatorch.parameter-local-reference.complete-function-component.v1"&&
      P.complete_replacements.length===1&&P.complete_additions.length===0&&P.complete_moves.length===0&&
      P.call_delta===1&&P.core_definition_delta===0&&equal(P.new_imports,[]),"one replacement, one call, no definition/import/move");
    const r=P.complete_replacements[0];
    need(r.name==="leaf_requires_grad"&&r.edits.length===1,"only complete leaf_requires_grad replacement");
    need(equal(U.identity(r.complete_before),r.before_identity)&&equal(U.identity(r.complete_after),r.after_identity),"complete original/new Parameter function identities");
    const before=full(X.unit54Before,"whole actual R5 unit54 before"),after=full(X.unit54,"whole actual Parameter unit54 after");
    need(before.split(r.complete_before).length===2&&after.split(r.complete_after).length===2&&
      before.replace(r.complete_before,r.complete_after)===after&&
      after.replace(r.complete_after,r.complete_before)===before,"entire unit54 one-function forward/inverse; all other bytes unchanged");
    const u0=S0.complete_units.find(row=>row.name==="main_callforward_3908_v1_54"),u=S.complete_units.find(row=>row.name==="main_callforward_3908_v1_54");
    for(const k of ["path","blob_sha","bytes","sha256"]){
      need(X.unit54Before.pin[k]===u0[k],"actual R5 unit54 before "+k);
      need(X.unit54.pin[k]===u[k],"actual new unit54 after "+k);
    }
    need(equal(r.source,X.unit54Before.pin)&&equal(P.basis.source_contract,B.source.pin),"component was authored against this exact R5 unit/source");
    const changed=S.complete_units.filter(row=>!equal(row,S0.complete_units.find(old=>old.name===row.name))).map(row=>row.name);
    need(equal(changed,["main_callforward_3908_v1_54"])&&equal(R.changed_current_units,changed)&&
      R.whole_unchanged_current_units===63,"one actual unit change and sixty-three complete unchanged units");
    need(R.schema==="heptatorch.view44.parameter-reply-one-body-revision.v1"&&
      R.appended_replacements===1&&R.appended_exact_edits===1&&R.new_functions===0&&R.new_moves===0&&
      R.unchanged_moves===7&&R.complete_current_parent_unit_and_aggregate_inverse===true&&
      equal(R.replacement_names,["leaf_requires_grad"])&&equal(R.required_external_declarations,[]),"exact bounded Parameter revision");
    need(equal(R.parent_source_contract,B.source.pin)&&equal(R.parent_source,S0.complete_source_identity)&&
      R.parent_source_publication==="c52e2e1a55dc26df7d2c602d773eb749d81df249","complete actual R5 parent and real snapshot");
    need(equal(S.packing_strategy.complete_function_moves,S0.packing_strategy.complete_function_moves)&&
      equal(S.packing_strategy.complete_module_order,S0.packing_strategy.complete_module_order)&&
      equal(S.complete_units.map(row=>row.name),S0.complete_units.map(row=>row.name)),"all seven existing whole moves and complete module order unchanged");
    for(const key of ["authored_component","complete_candidate_functions","owners_probe","owners_probe_storage",
      "probe","original_builder","SSA","structure","corrective_component_sources","corrective_revision",
      "forward_parameter_component_sources","forward_parameter_revision","joint_component_sources","joint_revision",
      "pure_math_component","pure_math_group_revision"])
      need(equal(S[key],S0[key]),"complete original dependency/history unchanged "+key);
    need(equal(S0.complete_inverse_layers.current_to4005_scalar,{replacements:12,additions:0,exact_edits:26,unchanged_body_moves:7})&&
      equal(S.complete_inverse_layers.current_to4005_scalar,{replacements:13,additions:0,exact_edits:27,unchanged_body_moves:7})&&
      equal(S.complete_inverse_layers.original4005_scalar_inverse_layers,S0.complete_inverse_layers.original4005_scalar_inverse_layers),"full cumulative13/27/0/7 with unchanged immutable ancestors");
    need(equal(S.complete_counts,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45256,external_calls:31701,objects:64,changed_units:12,whole_unchanged_units:52})&&
      equal(S.qualification_only_counts,{core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:45264,external_calls:31708,objects:64}),"actual measured separate main/probe populations");
    need(S.complete_counts.all_calls===S0.complete_counts.all_calls+1&&
      S.complete_counts.external_calls===S0.complete_counts.external_calls+1&&
      S.qualification_only_counts.all_calls===S0.qualification_only_counts.all_calls+1&&
      S.qualification_only_counts.external_calls===S0.qualification_only_counts.external_calls+1,"one actual extra resolver call in both populations");
    need(S.scope.F64_opcode116_permute_candidate_included===false&&S.scope.nested_binary_DAG_candidate_included===false,"no R6 permute or unrequested nested candidate");
    const lineage=full(X.lineage,"complete new SOURCE lineage");
    need(equal(X.lineage.pin,S.lineage)&&lineage.includes('def validate_parameter_reply_sources(')&&
      lineage.includes('validate_parameter_reply_inverse(value["complete_parameter_reply_parent_inverse"],binding)')&&
      lineage.includes('complete_parameter_reply_parent_inverse=parameter_reply_proof'),"actual new inverse is retained and validated by unchanged source-admission delegation");
    return {S0,S,R};
  }
  function deriveConsumer(B,X,common) {
    const S=JSON.parse(X.source.raw);
    return textFile(B.files["check_consumers.py"],[
      {label:"exact common SHA256",before:B.files["common.py"].pin.sha256,after:common.pin.sha256,count:1},
      {label:"main calls",before:"all_calls=45255",after:"all_calls="+S.complete_counts.all_calls,count:1},
      {label:"main external calls",before:"external_calls=31700",after:"external_calls="+S.complete_counts.external_calls,count:1},
      {label:"probe calls",before:"all_calls=45263",after:"all_calls="+S.qualification_only_counts.all_calls,count:1},
      {label:"probe external calls",before:"external_calls=31707",after:"external_calls="+S.qualification_only_counts.external_calls,count:1},
      {label:"actual scalar-relative complete changed/unchanged units",before:"changed_units=11,whole_unchanged_units=53",after:"changed_units=12,whole_unchanged_units=52",count:1},
      {label:"complete current inverse with existing seven moves",before:"replacements=12,additions=0,exact_edits=26,unchanged_body_moves=7",after:"replacements=13,additions=0,exact_edits=27,unchanged_body_moves=7",count:1}
    ],"check_consumers.py");
  }
  function deriveCore(B,X) {
    const {S0,S,R}=relocation(B,X),N0=JSON.parse(full(B.native,"old native"));
    full(X.checker,"new source checker");
    const PM=JSON.parse(full(X.planManifest,"new physical plan manifest"));
    need(PM.schema==="heptatorch.mse4005.scalar-view44-complete-physical-parts.v1","exact view44 physical plan schema");
    need(equal(X.planManifest.pin,S.complete_plan_manifest),"SOURCE binds exact physical plan manifest");
    need(equal(S.complete_aggregate_reconstruction_descriptor.plan_manifest,S.complete_plan_manifest)&&equal(S.complete_aggregate_reconstruction_descriptor.plan,S.complete_plan_identity)&&equal(S.complete_aggregate_reconstruction_descriptor.source_interface,S.source_interface),"one exact reconstructed source storage identity");
    need(S.schema===S0.schema&&S.profile===S0.profile&&S.runtime_source_profile===S0.runtime_source_profile,"same canonical SOURCE protocol");
    need(equal(S.limits,S0.limits),"all compiler/image/source/stack limits preserved");
    need(S.status==="SOURCE_ONLY_NO_IMAGE"&&S.native_execution_enabled===false&&S.native_image===null&&Object.values(S.qualification).every(v=>v===false),"new SOURCE without qualification transfer");
    const A=S.complete_counts,Q=S.qualification_only_counts,A0=S0.complete_counts,Q0=S0.qualification_only_counts,census=S.complete_inverse_layers.current_to4005_scalar;
    need(A.external_calls<32768&&Q.external_calls<32768&&S.complete_units.length===64&&new Set(S.complete_units.map(r=>r.name)).size===64,"64 unique complete units and strict external caps");
    const u49=S.complete_units.find(r=>r.name==="main_callforward_3908_v1_49"),u490=S0.complete_units.find(r=>r.name==="main_callforward_3908_v1_49");
    need(equal(u49,u490),"unit49 remains the exact complete R4 source");
    full(X.unit49,"unchanged whole unit49");
    for(const k of ["path","blob_sha","bytes","sha256"])need(X.unit49.pin[k]===u49[k],"whole unit49 SOURCE binding "+k);
    const result=[],out={},emit=o=>{out[o.role]=o;if(o.raw!==B.files[o.role]?.raw)result.push(o);return o;};
    const common=emit(textFile(B.files["common.py"],[
      {label:"exact actual packing strategy",before:JSON.stringify(S0.packing_strategy.name),after:JSON.stringify(S.packing_strategy.name),count:1}],"common.py"));
    const hash={label:"exact unchanged custody-helper semantics with new packing identity",before:B.files["common.py"].pin.sha256,after:common.pin.sha256,count:1};
    const ct=(oldn,newn,count)=>({label:"exact actual source call census",before:String(oldn),after:String(newn),count});
    emit(textFile(B.files["build.py"],[hash,ct(A0.all_calls,A.all_calls,2),ct(A0.external_calls,A.external_calls,3),ct(Q0.all_calls,Q.all_calls,1),ct(Q0.external_calls,Q.external_calls,2)],"build.py"));
    emit(textFile(B.files["prepare.py"],[hash,ct(A0.all_calls,A.all_calls,2),ct(A0.external_calls,A.external_calls,2),ct(Q0.all_calls,Q.all_calls,1),ct(Q0.external_calls,Q.external_calls,1)],"prepare.py"));
    emit(textFile(B.files["owned_entry.py"],[hash,ct(Q0.external_calls,Q.external_calls,1)],"owned_entry.py"));
    for(const role of ["elf.py","native_gate.py","observer.py","run.py","state_copy_join.py","state_copy_reference.py",
      "activate_source.py","activate_source_workspace.py","activation_controls.py","activation_workspace_controls.py","toolchain.py"])
      emit(textFile(B.files[role],[hash],role));
    emit(textFile(B.files["compile_unit49.py"],[hash,
      {label:"exact common byte length",before:"len(common_raw) != "+B.files["common.py"].pin.bytes,after:"len(common_raw) != "+common.pin.bytes,count:1}],"compile_unit49.py"));
    const consumer=emit(deriveConsumer(B,X,common));
    if(X.consumer){full(X.consumer,"new strict consumer");need(X.consumer.raw===consumer.raw&&equal(X.consumer.pin,consumer.pin),"complete exact strict consumer successor");}
    const N=copy(N0);
    N.candidate_source=copy(S.source);N.candidate_manifest=copy(S.manifest);
    N.source_contract=copy(X.source.pin);N.source_checker=copy(X.checker.pin);N.source_interface=copy(S.source_interface);
    N.packing_strategy=copy(S.packing_strategy);N.complete_source_inverse_layers=copy(S.complete_inverse_layers);
    N.view44_placement_component=copy(S.canonical_component);N.view44_profile=copy(S.view44_profile);
    need(equal(X.metadata_fields,["parameter_reply_component","parameter_reply_profile","parameter_reply_revision"]),"only three actual new Parameter metadata fields");
    for(const k of X.metadata_fields){need(k in S&&!(k in N0),"exact newly bound SOURCE metadata "+k);N[k]=copy(S[k]);}
    Object.assign(N.source_population,{all_calls:A.all_calls,candidate_core_functions:A.core_functions,changed_units:A.changed_units,
      external_calls:A.external_calls,global_exports:A.global_exports,native_defined_functions:A.native_definitions,objects:A.objects,whole_unchanged_units:A.whole_unchanged_units,
      qualification_only_all_calls:Q.all_calls,qualification_only_external_calls:Q.external_calls,qualification_only_global_exports:Q.global_exports,qualification_only_native_defined_functions:Q.native_definitions});
    for(const role of Object.keys(N.local_inputs))if(out[role])N.local_inputs[role]=Object.fromEntries(Object.keys(N0.local_inputs[role]).map(k=>[k,copy(out[role].pin[k])]));
    need(N0.required_future_native_evidence[1]==="complete 12-replacement/0-addition/26-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions","exact prior complete inverse evidence obligation");
    N.required_future_native_evidence[1]="complete 13-replacement/0-addition/27-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions";
    for(const [index,oldCount,newCount] of [[4,A0.external_calls,A.external_calls],[6,Q0.external_calls,Q.external_calls]]){
      const before=N0.required_future_native_evidence[index];need(before.split(String(oldCount)).length===2,"exact original actual-ELF evidence count");
      N.required_future_native_evidence[index]=before.replace(String(oldCount),String(newCount));
    }
    N.required_future_native_evidence.push("same-image atomic Parameter opcode19+90 success must preserve public leaf flag return/payload postconditions after exact request-local handle resolution; all original numerical, Owner and reference gates remain required and no previous image result transfers");
    need(N.native_execution_enabled===false&&N.actual_native_image===null&&N.actual_source_qualification===null&&N.source_publication===null&&N.native_qualification===null,"no native activation in producer");
    for(const k of ["regression_population","tools","dependencies","reference_inputs","scope","semantics","qualification","original_source_object_stack_limits","packing_limits"])
      need(equal(N[k],N0[k]),"all original native obligations and limits preserved "+k);
    need(N.strict_external_call_limit===32768,"original strict external call cap");
    const native=jsonFile(B.native,N,"native contract");result.push(native);out[native.role]=native;
    for(const [role,rec] of Object.entries(B.files)){
      if(role==="common.py")continue;
      const occurrences=full(rec,"complete dependency closure "+role).split(B.files["common.py"].pin.sha256).length-1;
      need(occurrences===0||occurrences===1,"bounded whole common import count "+role);
      if(occurrences===1){
        need(out[role],"complete direct common consumer retained "+role);
        if(common.pin.sha256===B.files["common.py"].pin.sha256)
          need(out[role].raw.includes(common.pin.sha256)&&common.raw===B.files["common.py"].raw,"unchanged common and exact consumer binding "+role);
        else need(!out[role].raw.includes(B.files["common.py"].pin.sha256)&&out[role].raw.includes(common.pin.sha256),"all changed direct common pins cascaded "+role);
      }
    }
    return {schema:"heptatorch.parameter-local-return.native-consumer-derivation.v1",files:result,out,native,consumer,
      new_source_contract:X.source.pin,new_source_checker:X.checker.pin,new_consumer_checker:consumer.pin,
      complete_actual_main_counts:copy(A),complete_actual_probe_counts:copy(Q),complete_actual_inverse_census:copy(census),
      metadata_fields:copy(X.metadata_fields),immediate_changed_units:copy(R.changed_current_units),existing_whole_moves:copy(S.packing_strategy.complete_function_moves),
      unit49_source_unchanged:true,unit49_diagnostic_unchanged:out["compile_unit49.py"].raw===B.files["compile_unit49.py"].raw,
      common_unchanged:common.raw===B.files["common.py"].raw,
      actual_native:false,actual_CPython:false,actual_compiler:false,ref_write:false};
  }
  return {relocation,deriveConsumer,deriveCore,textFile,jsonFile,full,encode,copy,equal,delta,apply,pin};
}
