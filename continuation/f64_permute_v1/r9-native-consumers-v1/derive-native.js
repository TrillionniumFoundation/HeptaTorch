// Exact R7 component admission, reused by the later R8 native deriver.
// This function does not construct a SOURCE contract, assign native qualification, or execute HIA.
function verifyViewAuditComponent(B,X,U) {
  "use strict";
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x));
  const equal=(a,b)=>encode(a)===encode(b);
  const checks=[];
  function check(v,m){if(!v)throw Error(m);checks.push(m);}
  function whole(r,m){
    check(r&&r.pin&&typeof r.raw==="string","complete record "+m);
    const got=U.identity(r.raw);
    for(const k of ["blob_sha","bytes","sha256"])check(got[k]===r.pin[k],"whole "+m+" "+k);
    return r.raw;
  }
  const S=JSON.parse(whole(B.source,"R7 SOURCE"));
  check(B.source.pin.blob_sha==="a96dd60571a3268da488fbe5b09017e8da5ef4db","exact published R7 SOURCE");
  const P=JSON.parse(whole(X.component,"audit component"));
  check(X.component.pin.blob_sha==="ff77ea1ee169340370c210c6611c774d08a0dac5","exact authored audit component");
  check(P.schema==="heptatorch.view-audit-scratch-order.function-component.v1"&&P.status==="SOURCE_CANDIDATE_UNQUALIFIED","bounded unqualified schema/status");
  check(P.basis.public_publication==="684aaa489ec34d82a9616b59a304c99faaca85f5"&&P.basis.source_publication==="e590952e139abec7f0665c1de0a725b7e412bd52"&&equal(P.basis.source_contract,B.source.pin),"exact R7 publication, source snapshot and contract");
  check(P.complete_replacements.length===1&&equal(P.complete_additions,[])&&equal(P.complete_moves,[])&&P.call_delta===0&&P.core_definition_delta===0&&equal(P.new_imports,[]),"one replacement, no call/addition/import/move delta");
  const r=P.complete_replacements[0],unit=S.complete_units.find(x=>x.name==="main_callforward_3908_v1_53");
  const before=whole(X.beforeUnit53,"whole original unit53"),afterFunction=whole(X.afterFunction,"whole after function");
  check(r.name==="halfclone2806_global_dtype_audit"&&r.edits.length===2,"one exact audit function, two edits");
  check(equal(r.source,unit)&&equal(X.beforeUnit53.pin,unit),"actual complete original unit53");
  check(equal(X.afterFunction.pin,P.physical_after)&&equal(U.identity(afterFunction),r.after_identity)&&afterFunction===r.complete_after,"separate physical body equals entire declared after");
  check(equal(U.identity(r.complete_before),r.before_identity)&&equal(U.identity(r.complete_after),r.after_identity),"full function identities");
  check(r.range.start===23925&&r.range.end===34192&&before.slice(r.range.start,r.range.end)===r.complete_before,"exact complete original range");
  check(before.split(r.complete_before).length===2,"unique complete original function");
  let value=r.complete_before;
  for(const e of r.edits){check(e.before.length>0&&value.split(e.before).length===2,"unique forward literal");value=value.replace(e.before,e.after);}
  check(value===r.complete_after,"complete two-edit forward equality");
  for(const e of [...r.edits].reverse()){check(e.after.length>0&&value.split(e.after).length===2,"unique inverse literal");value=value.replace(e.after,e.before);}
  check(value===r.complete_before,"complete two-edit inverse equality");
  const unitAfter=before.replace(r.complete_before,r.complete_after);
  check(unitAfter.replace(r.complete_after,r.complete_before)===before,"full unit inverse preserves every other byte");
  check(equal(U.identity(unitAfter),P.local_source_metrics.after_identity),"actual local whole-unit identity");
  check(r.complete_before.split("\n")[0]===r.complete_after.split("\n")[0]&&equal(r.ABI,{parameters:["mutbuf"],results:["u64"],effects:["read","trap","write"]}),"complete original function ABI");
  const calls=s=>[...s.matchAll(/call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(m=>m[1]).sort();
  check(equal(calls(r.complete_before),calls(r.complete_after)),"all original call targets and multiplicities");
  return {checks,component:P,source:S,replacement:r,unit_after:unitAfter,
    actual_CPython:false,actual_native:false,actual_compiler:false,ref_writes:false};
}

// Deterministic R8 audit-order native-consumer successor. SOURCE-only; no qualification or ref writes.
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
 const S0=JSON.parse(full(B.source,"actual R8 SOURCE before")),S=JSON.parse(full(X.source,"actual R9 permute SOURCE")),R=S.permute_revision;
 need(B.source.pin.blob_sha==="3f590e93b667c47751d19983aad122422598276c"&&X.source.pin.blob_sha==="7f8e2e77406cd0925cc71ea0693cbb59f61d9331","exact complete R8 and R9 SOURCE pair");
 need(B.native.pin.blob_sha==="2397e799ce135f62ae2166dab68a5bc3975e94e3"&&B.sourceMap.pin.blob_sha==="984fa41cce04142e49859010b7b31d3d5dc50b14","actual published R8 native and map");
 need(X.source_publication==="1ebef4628e0cc59b9d06803c79077cc79edc4188"&&X.source_tree==="3066307b75dedd0e2131e470cb7dca6aae06e018","actual immutable R9 SOURCE snapshot");
 const authored=JSON.parse(full(X.permuteComponent,"whole rebased six-function component")),F=JSON.parse(full(X.permuteFiniteReturn,"whole original finite SOURCE derivation")),peer=JSON.parse(full(X.permutePeerReview,"complete independent SOURCE peer receipt"));
 need(equal(X.permuteComponent.pin,S.permute_component)&&equal(R.authored_component,S.permute_component),"whole actual authored permute binding");
 need(F.checks===12933&&F.metadata_checks===6042&&F.consumer_checks===133&&equal(F.source,X.source.pin)&&equal(F.main,S.complete_counts)&&equal(F.probe,S.qualification_only_counts),"entire completed finite SOURCE producer and exact populations");
 need(F.all_original_R8_JSON_and_Python_bytes_restored===true&&F.all_R7_Parameter_and_R8_audit_layers_preserved===true&&F.actual_native===false&&F.complete_graph_rerun===false,"all source ancestor inverses and no native qualification transfer");
 need(peer.entire_author_return_GET_and_1022180_byte_equality===true&&peer.all19_actual_physical_afterimages_read_and_replayed_equal===true&&peer.qualification_transferred===false,"independently executed complete finite SOURCE replay");
 need(R.schema==="heptatorch.view44.permute-six-body-revision.v1"&&R.appended_replacements===6&&R.appended_exact_edits===13&&R.new_functions===0&&R.new_moves===0&&R.unchanged_moves===7&&R.complete_current_parent_unit_and_aggregate_inverse===true,"bounded six replacement and thirteen edit SOURCE revision");
 need(equal(R.parent_source_contract,B.source.pin)&&equal(R.parent_source,S0.complete_source_identity)&&R.parent_source_publication==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80","exact immutable R8 source ancestry");
 const changed=S.complete_units.filter(row=>!equal(row,S0.complete_units.find(old=>old.name===row.name))).map(row=>row.name);
 need(equal(changed,["main_callforward_3908_v1_41","main_callforward_3908_v1_54","main_callforward_3908_v1_55"])&&equal(R.changed_current_units,changed)&&R.whole_unchanged_current_units===61,"three complete changed units and sixty-one preserved current units");
 for(const key of ["authored_component","complete_candidate_functions","owners_probe","owners_probe_storage","probe","original_builder","SSA","structure","corrective_component_sources","corrective_revision","forward_parameter_component_sources","forward_parameter_revision","joint_component_sources","joint_revision","pure_math_component","pure_math_group_revision","parameter_reply_component","parameter_reply_profile","parameter_reply_revision","view_audit_scratch_component","view_audit_scratch_profile","view_audit_scratch_revision"])need(equal(S[key],S0[key]),"whole original history preserved "+key);
 need(equal(S.packing_strategy.complete_function_moves,S0.packing_strategy.complete_function_moves)&&equal(S.packing_strategy.complete_module_order,S0.packing_strategy.complete_module_order)&&equal(S.complete_units.map(x=>x.name),S0.complete_units.map(x=>x.name)),"all existing seven moves and64 unit order unchanged");
 need(equal(S0.complete_inverse_layers.current_to4005_scalar,{replacements:14,additions:0,exact_edits:29,unchanged_body_moves:7})&&equal(S.complete_inverse_layers.current_to4005_scalar,{replacements:20,additions:0,exact_edits:42,unchanged_body_moves:7})&&equal(S.complete_inverse_layers.original4005_scalar_inverse_layers,S0.complete_inverse_layers.original4005_scalar_inverse_layers),"whole20/42/0/7 inverse and unchanged ancestors");
 need(equal(S.complete_counts,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45297,external_calls:31738,objects:64,changed_units:15,whole_unchanged_units:49})&&equal(S.qualification_only_counts,{core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:45305,external_calls:31745,objects:64}),"actual separate main and probe populations");
 need(S.complete_counts.all_calls-S0.complete_counts.all_calls===41&&S.complete_counts.external_calls-S0.complete_counts.external_calls===37&&S.qualification_only_counts.all_calls-S0.qualification_only_counts.all_calls===41&&S.qualification_only_counts.external_calls-S0.qualification_only_counts.external_calls===37,"exact actual main/probe call deltas");
 const lineage=full(X.lineage,"whole R9 SOURCE lineage"),checker=full(X.checker,"whole R9 SOURCE checker");
 need(equal(X.lineage.pin,S.lineage)&&X.lineage.pin.blob_sha==="a07eae7c5690cb9ca9c763f3ee4cf5de0f4b1268"&&X.checker.pin.blob_sha==="b4a8697dc08130e5858a453478cef7f27b40993e","exact whole new SOURCE readers");
 for(const text of ['validate_permute_inverse(value["complete_permute_parent_inverse"],binding)','validate_view_audit_scratch_inverse(value["complete_view_audit_scratch_parent_inverse"],PERMUTE_PARENT_BINDING)','complete_permute_parent_inverse=permute_proof','component,r8_current,r8_plan,r8_units,builder)'])need(lineage.includes(text),"complete new inverse precedes unchanged R8 audit ancestry "+text);
 need(checker.includes('L.validate_permute_sources(component,bind(C["permute_component"]))')&&checker.includes('L.validate_view_audit_scratch_sources(component,bind(C["view_audit_scratch_component"]))'),"both complete permute and existing audit dependencies retained");
 need(S.scope.F64_opcode116_permute_candidate_included===true&&S.scope.F64_opcode116_permute_qualified===false&&S.scope.nested_binary_DAG_candidate_included===false,"permutation SOURCE inclusion without application qualification");
 return {S0,S,R};
}
  function deriveConsumer(B,X,common) {
    const S=JSON.parse(X.source.raw);
    return textFile(B.files["check_consumers.py"],[
      {label:"exact common SHA256",before:B.files["common.py"].pin.sha256,after:common.pin.sha256,count:1},
      {label:"main calls",before:"all_calls=45256",after:"all_calls="+S.complete_counts.all_calls,count:1},
      {label:"main external calls",before:"external_calls=31701",after:"external_calls="+S.complete_counts.external_calls,count:1},
      {label:"probe calls",before:"all_calls=45264",after:"all_calls="+S.qualification_only_counts.all_calls,count:1},
      {label:"probe external calls",before:"external_calls=31708",after:"external_calls="+S.qualification_only_counts.external_calls,count:1},
      {label:"actual scalar-relative complete changed/unchanged units",before:"changed_units=13,whole_unchanged_units=51",after:"changed_units=15,whole_unchanged_units=49",count:1},
      {label:"complete current inverse with existing seven moves",before:"replacements=14,additions=0,exact_edits=29,unchanged_body_moves=7",after:"replacements=20,additions=0,exact_edits=42,unchanged_body_moves=7",count:1}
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
    // Preserve every actual R8 configuration control and update only the strict current source pair.
    for(const role of ["activate_source.py","activate_source_workspace.py"]){
      const old=out[role],index=result.indexOf(old);if(index>=0)result.splice(index,1);
      out[role]=textFile(B.files[role],[hash,
        {label:"actual complete R9 source byte guard",before:'config["candidate_source"]["bytes"] == '+S0.complete_source_identity.bytes,after:'config["candidate_source"]["bytes"] == '+S.complete_source_identity.bytes,count:1},
        {label:"actual complete R9 source digest guard",before:S0.complete_source_identity.sha256,after:S.complete_source_identity.sha256,count:1}
      ],role);result.push(out[role]);
    }
    emit(textFile(B.files["compile_unit49.py"],[hash,
      {label:"exact common byte length",before:"len(common_raw) != "+B.files["common.py"].pin.bytes,after:"len(common_raw) != "+common.pin.bytes,count:1}],"compile_unit49.py"));
    const consumer=emit(deriveConsumer(B,X,common));
    if(X.consumer){full(X.consumer,"new strict consumer");need(X.consumer.raw===consumer.raw&&equal(X.consumer.pin,consumer.pin),"complete exact strict consumer successor");}
    const N=copy(N0);
    N.candidate_source=copy(S.source);N.candidate_manifest=copy(S.manifest);
    N.source_contract=copy(X.source.pin);N.source_checker=copy(X.checker.pin);N.source_interface=copy(S.source_interface);
    N.packing_strategy=copy(S.packing_strategy);N.complete_source_inverse_layers=copy(S.complete_inverse_layers);
    N.view44_placement_component=copy(S.canonical_component);N.view44_profile=copy(S.view44_profile);
    need(equal(X.metadata_fields,["permute_component","permute_profile","permute_revision"]),"only three actual new permute metadata fields");
    for(const k of X.metadata_fields){need(k in S&&!(k in N0),"exact newly bound SOURCE metadata "+k);N[k]=copy(S[k]);}
    Object.assign(N.source_population,{all_calls:A.all_calls,candidate_core_functions:A.core_functions,changed_units:A.changed_units,
      external_calls:A.external_calls,global_exports:A.global_exports,native_defined_functions:A.native_definitions,objects:A.objects,whole_unchanged_units:A.whole_unchanged_units,
      qualification_only_all_calls:Q.all_calls,qualification_only_external_calls:Q.external_calls,qualification_only_global_exports:Q.global_exports,qualification_only_native_defined_functions:Q.native_definitions});
    for(const role of Object.keys(N.local_inputs))if(out[role])N.local_inputs[role]=Object.fromEntries(Object.keys(N0.local_inputs[role]).map(k=>[k,copy(out[role].pin[k])]));
    need(N0.required_future_native_evidence[1]==="complete 14-replacement/0-addition/29-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions","exact prior complete inverse evidence obligation");
    N.required_future_native_evidence[1]="complete 20-replacement/0-addition/42-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions";
    for(const [index,oldCount,newCount] of [[4,A0.external_calls,A.external_calls],[6,Q0.external_calls,Q.external_calls]]){
      const before=N0.required_future_native_evidence[index];need(before.split(String(oldCount)).length===2,"exact original actual-ELF evidence count");
      N.required_future_native_evidence[index]=before.replace(String(oldCount),String(newCount));
    }
    N.required_future_native_evidence.push("same-image opcode116 F64 permutation and nested valid nonoverlapping kind44 chains must pass the complete original SOURCE, native Owner, Parameter, retained-Saved, numerical and fixed-reference gates; original F32 paths and all existing R8 baseline controls remain required; SOURCE permutation evidence transfers no earlier image qualification");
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
    return {schema:"heptatorch.permute-r8-parent.native-consumer-derivation.v1",files:result,out,native,consumer,
      new_source_contract:X.source.pin,new_source_checker:X.checker.pin,new_consumer_checker:consumer.pin,
      complete_actual_main_counts:copy(A),complete_actual_probe_counts:copy(Q),complete_actual_inverse_census:copy(census),
      metadata_fields:copy(X.metadata_fields),immediate_changed_units:copy(R.changed_current_units),existing_whole_moves:copy(S.packing_strategy.complete_function_moves),
      unit49_source_unchanged:true,unit49_diagnostic_unchanged:out["compile_unit49.py"].raw===B.files["compile_unit49.py"].raw,
      common_unchanged:common.raw===B.files["common.py"].raw,
      actual_native:false,actual_CPython:false,actual_compiler:false,ref_write:false};
  }
  return {relocation,deriveConsumer,deriveCore,textFile,jsonFile,full,encode,copy,equal,delta,apply,pin};
}
