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
    const S0=JSON.parse(full(B.source,"old SOURCE")), S=JSON.parse(full(X.source,"new SOURCE"));
    const R=S.pure_math_group_revision, P=JSON.parse(full(X.pureComponent,"six whole mathematical functions"));
    need(equal(X.pureComponent.pin,S.pure_math_component)&&equal(R.authored_component,S.pure_math_component),"exact authored mathematical relocation component");
    const wantedMoves=[{"name":"native_elu_fma64","from_unit":"main_callforward_3908_v1_15","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"941297993a00ddf1bafaaed5ba3feef65531e9e3","bytes":7494,"sha256":"2fadda32a5b1439382e8fda6ad5c59fffa0894e708f74fa7d33c0dc0bb2b80ba"},"ABI":{"parameters":["u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]}},{"name":"f64tanh3136_previous_avx512_word","from_unit":"main_callforward_3908_v1_19","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"ceee0b176ccde4342c09fde5758ee3e9b280691d","bytes":45691,"sha256":"3cec26c588a70f44ae8dc168c6472ce5c59672dc9ac6be18d74f6bd966c80f4a"},"ABI":{"parameters":["u64"],"results":["u64"],"effects":["read","trap","write"]}},{"name":"f64tanh3136_avx2_q0","from_unit":"main_callforward_3908_v1_27","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"17cf1c6375b606ef1be9a878729a57326d6722ef","bytes":34036,"sha256":"ea3d1fe2bb97cb0c743d63d2b7872e36992b1cf675a588c68ec4e374ad946f2a"},"ABI":{"parameters":["u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]}},{"name":"f64tanh3136_avx2_q1","from_unit":"main_callforward_3908_v1_27","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"1073d3e8af07631313a1ba9de21254503db37bae","bytes":34613,"sha256":"81927f1e14fb1aa98881d83cc39725a39269dd876dca63c59094e9b76ace67bf"},"ABI":{"parameters":["u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]}},{"name":"f64tanh3136_avx2_q2","from_unit":"main_callforward_3908_v1_27","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"13f3eab96835afd9ccbad83b1999b84063c3400b","bytes":35600,"sha256":"e86051ed58b9e56ba1f89b1f45841ae35ced958bfd56712955698962819ecab7"},"ABI":{"parameters":["u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]}},{"name":"f64tanh3136_avx2_q3","from_unit":"main_callforward_3908_v1_27","to_unit":"main_callforward_3908_v1_61","identity":{"blob_sha":"9ec71fe4a9a061267afaed00df850796a945e8c3","bytes":35469,"sha256":"2861053861e56c763d2aab587f41ae4922f41d70558d2effd41a0b1d0f3a9737"},"ABI":{"parameters":["u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]}}];
    need(P.schema==="heptatorch.pure-math-six-function-relocation.v1"&&P.replacements.length===0&&P.additions.length===0&&P.moves.length===6,"six moves, zero replacements, zero additions");
    need(equal(P.moves.map(({body,...m})=>m),wantedMoves),"six exact names, homes, ABIs and whole body identities");
    for(const m of P.moves)need(equal(U.identity(m.body),m.identity),"whole unchanged mathematical body "+m.name);
    need(equal(S.packing_strategy.complete_function_moves,S0.packing_strategy.complete_function_moves.concat(wantedMoves)),"original view move plus six exact unchanged bodies");
    need(equal(S0.complete_inverse_layers.current_to4005_scalar,{replacements:12,additions:0,exact_edits:26,unchanged_body_moves:1})&&
      equal(S.complete_inverse_layers.current_to4005_scalar,{replacements:12,additions:0,exact_edits:26,unchanged_body_moves:7}),"exact cumulative12/26/0/7 inverse");
    need(R.schema==="heptatorch.mse4005.pure-math-six-move-canonical-revision.v1"&&R.new_whole_body_moves===6&&R.new_functions===0&&R.body_edits===0&&
      R.whole_unchanged_current_units===60&&R.complete_current_functions_unchanged===4033&&R.complete_current_call_targets_unchanged===45255&&
      R.complete_current_parent_unit_and_aggregate_inverse===true,"exact current six-move relocation scope");
    const changed=S.complete_units.filter(r=>!equal(r,S0.complete_units.find(v=>v.name===r.name))).map(r=>r.name).sort();
    const wantedUnits=["main_callforward_3908_v1_15","main_callforward_3908_v1_19","main_callforward_3908_v1_27","main_callforward_3908_v1_61"];
    need(equal(changed,wantedUnits)&&equal([...R.changed_current_units].sort(),wantedUnits),"exact four changed units and sixty complete unchanged units");
    need(equal(S.source,S0.source)&&equal(S.complete_source_identity,S0.complete_source_identity),"complete aggregate unchanged");
    need(equal(R.parent_source_contract,B.source.pin)&&equal(R.parent_source,S0.complete_source_identity),"complete actual immutable R4 parent");
    const order=S0.complete_units.map(r=>r.name).filter(n=>n!=="main_callforward_3908_v1_61");
    const at=order.indexOf("main_callforward_3908_v1_17");need(at===18,"fixed parent module-order boundary");
    order.splice(at,0,"main_callforward_3908_v1_61");
    need(equal(S.packing_strategy.complete_module_order,order)&&equal(R.complete_module_order,order)&&equal(S.complete_units.map(r=>r.name),order),"exact dependency-first64 module-order successor");
    need(S.source_composition.optional_FMA_relocation_applied===true&&
      equal(S.source_composition.FMA_relocation_provenance,{name:"native_elu_fma64",from_unit:"main_callforward_3908_v1_15",to_unit:"main_callforward_3908_v1_61",
        group:"six unchanged mathematical functions",whole_body:wantedMoves[0].identity,historical_single_FMA15_to27_applied:false,historical_joint_revision_unchanged:true}),"current15-to61 provenance distinguished from historical failed15-to27");
    for(const key of ["authored_component","complete_candidate_functions","owners_probe","owners_probe_storage","probe","original_builder","SSA","structure","corrective_component_sources","corrective_revision","forward_parameter_component_sources","forward_parameter_revision","joint_component_sources","joint_revision"])
      need(equal(S[key],S0[key]),"complete original dependency unchanged "+key);
    need(equal(S.complete_counts,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45255,external_calls:31700,objects:64,changed_units:11,whole_unchanged_units:53})&&
      equal(S.qualification_only_counts,{core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:45263,external_calls:31707,objects:64}),"strict actual separate main/probe counts");
    return {S0,S,R};
  }
  function deriveConsumer(B,X,common) {
    const S0=JSON.parse(B.source.raw),S=JSON.parse(X.source.raw);
    return textFile(B.files["check_consumers.py"],[
      {label:"exact common SHA256",before:B.files["common.py"].pin.sha256,after:common.pin.sha256,count:1},
      {label:"main external calls",before:"external_calls=32570",after:"external_calls="+S.complete_counts.external_calls,count:1},
      {label:"probe external calls",before:"external_calls=32577",after:"external_calls="+S.qualification_only_counts.external_calls,count:1},
      {label:"actual relative-scalar changed and unchanged complete units",before:"changed_units=7,whole_unchanged_units=57",after:"changed_units=11,whole_unchanged_units=53",count:1},
      {label:"exact seven whole body moves",before:"replacements=12,additions=0,exact_edits=26,unchanged_body_moves=1",after:"replacements=12,additions=0,exact_edits=26,unchanged_body_moves=7",count:1}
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
    need(equal(X.metadata_fields,["pure_math_component","pure_math_group_revision"]),"only two new mathematical relocation metadata fields");
    for(const k of X.metadata_fields){need(k in S&&!(k in N0),"exact newly bound SOURCE metadata "+k);N[k]=copy(S[k]);}
    Object.assign(N.source_population,{all_calls:A.all_calls,candidate_core_functions:A.core_functions,changed_units:A.changed_units,
      external_calls:A.external_calls,global_exports:A.global_exports,native_defined_functions:A.native_definitions,objects:A.objects,whole_unchanged_units:A.whole_unchanged_units,
      qualification_only_all_calls:Q.all_calls,qualification_only_external_calls:Q.external_calls,qualification_only_global_exports:Q.global_exports,qualification_only_native_defined_functions:Q.native_definitions});
    for(const role of Object.keys(N.local_inputs))if(out[role])N.local_inputs[role]=Object.fromEntries(Object.keys(N0.local_inputs[role]).map(k=>[k,copy(out[role].pin[k])]));
    need(N0.required_future_native_evidence[1]==="complete 12-replacement/0-addition/26-edit inverse with the original 1-body view move to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions","exact prior complete inverse evidence obligation");
    N.required_future_native_evidence[1]="complete 12-replacement/0-addition/26-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions";
    for(const [index,oldCount,newCount] of [[4,A0.external_calls,A.external_calls],[6,Q0.external_calls,Q.external_calls]]){
      const before=N0.required_future_native_evidence[index];need(before.split(String(oldCount)).length===2,"exact original actual-ELF evidence count");
      N.required_future_native_evidence[index]=before.replace(String(oldCount),String(newCount));
    }
    N.required_future_native_evidence.push("fresh exact R5 layout SOURCE replay, two complete cold images, all unchanged original native/Owner/reference gates and separately bound public populations; six byte-identical mathematical function moves grant no qualification");
    need(N.native_execution_enabled===false&&N.actual_native_image===null&&N.actual_source_qualification===null&&N.source_publication===null&&N.native_qualification===null,"no native activation in producer");
    for(const k of ["regression_population","tools","dependencies","reference_inputs","scope","semantics","qualification","original_source_object_stack_limits","packing_limits"])
      need(equal(N[k],N0[k]),"all original native obligations and limits preserved "+k);
    need(N.strict_external_call_limit===32768,"original strict external call cap");
    const native=jsonFile(B.native,N,"native contract");result.push(native);out[native.role]=native;
    for(const [role,rec] of Object.entries(B.files)){
      if(role==="common.py")continue;
      const occurrences=full(rec,"complete dependency closure "+role).split(B.files["common.py"].pin.sha256).length-1;
      need(occurrences===0||occurrences===1,"bounded whole common import count "+role);
      if(occurrences===1)need(out[role]&&!out[role].raw.includes(B.files["common.py"].pin.sha256)&&out[role].raw.includes(common.pin.sha256),"all direct common pins cascaded "+role);
    }
    return {schema:"heptatorch.pure-math-r5.native-consumer-derivation.v1",files:result,out,native,consumer,
      new_source_contract:X.source.pin,new_source_checker:X.checker.pin,new_consumer_checker:consumer.pin,
      complete_actual_main_counts:copy(A),complete_actual_probe_counts:copy(Q),complete_actual_inverse_census:copy(census),
      metadata_fields:copy(X.metadata_fields),immediate_changed_units:copy(R.changed_current_units),six_whole_moves:copy(S.packing_strategy.complete_function_moves.slice(1)),
      unit49_source_unchanged:true,unit49_diagnostic_changes_only_common_identity:true,
      actual_native:false,actual_CPython:false,actual_compiler:false,ref_write:false};
  }
  return {relocation,deriveConsumer,deriveCore,textFile,jsonFile,full,encode,copy,equal,delta,apply,pin};
}
