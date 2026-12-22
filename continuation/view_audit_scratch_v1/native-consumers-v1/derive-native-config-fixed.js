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
    const checked=verifyViewAuditComponent(B,{
      component:X.auditComponent,afterFunction:X.auditAfterFunction,beforeUnit53:X.unit53Before},U);
    const S0=checked.source,S=JSON.parse(full(X.source,"actual R8 audit SOURCE after"));
    const R=S.view_audit_scratch_revision;
    need(X.source.pin.blob_sha==="3f590e93b667c47751d19983aad122422598276c","exact actual R8 SOURCE after");
    need(B.native.pin.blob_sha==="b5fca0b5d5335d27917e2082a13d2385892e234b"&&
      B.sourceMap.pin.blob_sha==="8a0a5dff5e9d8ec325b12cee896a42f1305a4d53","exact published R7 native/map before");
    need(equal(X.auditComponent.pin,S.view_audit_scratch_component)&&
      equal(R.authored_component,S.view_audit_scratch_component),"actual authored audit component");
    const after=full(X.unit53,"whole actual R8 unit53 after");
    need(after===checked.unit_after,"entire actual R8 unit equals the two-edit original unit reconstruction");
    const u=S.complete_units.find(row=>row.name==="main_callforward_3908_v1_53");
    for(const k of ["path","blob_sha","bytes","sha256"])need(X.unit53.pin[k]===u[k],"actual new unit53 "+k);
    need(u.path==="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_53.hepta"&&
      X.unit53Before.pin.path==="tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","new canonical path preserves immutable scalar ancestor");
    const changed=S.complete_units.filter(row=>!equal(row,S0.complete_units.find(old=>old.name===row.name))).map(row=>row.name);
    need(equal(changed,["main_callforward_3908_v1_53"])&&equal(R.changed_current_units,changed)&&
      R.whole_unchanged_current_units===63,"one actual changed unit and sixty-three identical complete unit pins");
    need(R.schema==="heptatorch.view44.view-audit-scratch-one-body-revision.v1"&&
      R.appended_replacements===1&&R.appended_exact_edits===2&&R.new_functions===0&&R.new_moves===0&&
      R.unchanged_moves===7&&R.complete_current_parent_unit_and_aggregate_inverse===true&&
      equal(R.replacement_names,["halfclone2806_global_dtype_audit"])&&
      equal(R.required_external_declarations,[])&&R.already_declared_audit==="to_view_audit","exact bounded audit-order revision");
    need(equal(R.parent_source_contract,B.source.pin)&&equal(R.parent_source,S0.complete_source_identity)&&
      R.parent_source_publication==="e590952e139abec7f0665c1de0a725b7e412bd52"&&
      R.authored_publication==="5db88c2d76ae668dad9d7999ff5268e6b433301f","whole R7 source/snapshot and published authored component");
    need(equal(S.packing_strategy.complete_function_moves,S0.packing_strategy.complete_function_moves)&&
      equal(S.packing_strategy.complete_module_order,S0.packing_strategy.complete_module_order)&&
      equal(S.complete_units.map(row=>row.name),S0.complete_units.map(row=>row.name)),"all seven whole moves and complete module order unchanged");
    for(const key of ["authored_component","complete_candidate_functions","owners_probe","owners_probe_storage",
      "probe","original_builder","SSA","structure","corrective_component_sources","corrective_revision",
      "forward_parameter_component_sources","forward_parameter_revision","joint_component_sources","joint_revision",
      "pure_math_component","pure_math_group_revision","parameter_reply_component","parameter_reply_profile","parameter_reply_revision"])
      need(equal(S[key],S0[key]),"complete original dependency/history unchanged "+key);
    need(equal(S0.complete_inverse_layers.current_to4005_scalar,{replacements:13,additions:0,exact_edits:27,unchanged_body_moves:7})&&
      equal(S.complete_inverse_layers.current_to4005_scalar,{replacements:14,additions:0,exact_edits:29,unchanged_body_moves:7})&&
      equal(S.complete_inverse_layers.original4005_scalar_inverse_layers,S0.complete_inverse_layers.original4005_scalar_inverse_layers),"complete cumulative14/29/0/7, immutable ancestors preserved");
    need(equal(S.complete_counts,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45256,external_calls:31701,objects:64,changed_units:13,whole_unchanged_units:51})&&
      equal(S.qualification_only_counts,{core_functions:4005,native_definitions:4034,global_exports:4017,all_calls:45264,external_calls:31708,objects:64}),"actual measured separate main/probe populations");
    for(const k of ["all_calls","external_calls","core_functions","native_definitions","global_exports","objects"])
      need(S.complete_counts[k]===S0.complete_counts[k]&&S.qualification_only_counts[k]===S0.qualification_only_counts[k],"unchanged actual population "+k);
    need(S.scope.F64_opcode116_permute_candidate_included===false&&S.scope.nested_binary_DAG_candidate_included===false,"no R6 permute or separate nested candidate");
    const lineage=full(X.lineage,"complete new SOURCE lineage"),checker=full(X.checker,"complete new SOURCE checker");
    need(equal(X.lineage.pin,S.lineage)&&X.lineage.pin.blob_sha==="6957cf716ae48ccb2bfd2088b3bc9ca680b1742e"&&
      X.checker.pin.blob_sha==="c1534570f07bcd6117e8b68b57545d3fffc2a0d9","exact complete new reader identities");
    need(lineage.includes('def validate_view_audit_scratch_sources(')&&
      lineage.includes('validate_view_audit_scratch_inverse(value["complete_view_audit_scratch_parent_inverse"],binding)')&&
      lineage.includes('validate_parameter_reply_inverse(value["complete_parameter_reply_parent_inverse"],VIEW_AUDIT_SCRATCH_PARENT_BINDING)')&&
      lineage.includes('complete_view_audit_scratch_parent_inverse=view_audit_scratch_proof')&&
      lineage.includes('component,r7_current,r7_plan,r7_units,builder)')&&
      checker.includes('L.validate_view_audit_scratch_sources(component,bind(C["view_audit_scratch_component"]))'),
      "new whole inverse retained and validated before the preserved Parameter inverse");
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
      {label:"actual scalar-relative complete changed/unchanged units",before:"changed_units=12,whole_unchanged_units=52",after:"changed_units=13,whole_unchanged_units=51",count:1},
      {label:"complete current inverse with existing seven moves",before:"replacements=13,additions=0,exact_edits=27,unchanged_body_moves=7",after:"replacements=14,additions=0,exact_edits=29,unchanged_body_moves=7",count:1}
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
    // Repair the observed R7 failure before any activation or compiler execution.
    // These remain exact bytes and SHA256 guards against the current SOURCE after.
    for(const role of ["activate_source.py","activate_source_workspace.py"]){
      const rec=out[role],existing=result.indexOf(rec);
      if(existing>=0)result.splice(existing,1);
      out[role]=textFile(B.files[role],[hash,
        {label:"actual R8 complete source byte guard",before:'config["candidate_source"]["bytes"] == 13317010',after:'config["candidate_source"]["bytes"] == '+S.complete_source_identity.bytes,count:1},
        {label:"actual R8 complete source digest guard",before:"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb",after:S.complete_source_identity.sha256,count:1}
      ],role);
      result.push(out[role]);
    }
    const completeConfigControls="\ndef run_config_controls(config_raw, A, output_parent, config_name):\n    \"\"\"Exercise the actual binder with whole config files and the existing identity reader.\"\"\"\n    original = C.decode(config_raw)\n    C.need(C.encode(original) == config_raw, \"complete canonical configuration control basis\")\n    root = output_parent / (\"config-controls-\" + Path(config_name).stem)\n    C.need(not root.exists() and not root.is_symlink(), \"fresh complete configuration control scope\")\n    root.mkdir(parents=True, exist_ok=False)\n    actual_path = (A.HERE / config_name).resolve(strict=True)\n    rows = []\n\n    def execute(name, changed, expected_error=None, wrong_bound_hash=False):\n        raw = C.encode(changed)\n        path = root / (name + \".json\")\n        C.write_bytes(path, raw)\n        case_inputs = C.Inputs()\n        class RoutedInputs:\n            def __init__(self):\n                self.configuration_reads = 0\n            def bind(self, candidate, expected=None):\n                if Path(candidate).resolve(strict=True) == actual_path:\n                    self.configuration_reads += 1\n                    return case_inputs.bind(path, expected)\n                return case_inputs.bind(candidate, expected)\n        routed = RoutedInputs()\n        digest = C.identity(raw)[\"sha256\"]\n        if wrong_bound_hash:\n            digest = (\"0\" if digest[0] != \"0\" else \"1\") + digest[1:]\n        args = types.SimpleNamespace(toolchain_contract_sha256=digest)\n        row = dict(name=name, classification=\"NON_NATIVE_ACTUAL_CONFIG_BINDER_FILE_IO_CONTROL\",\n            complete_input=full_identity(raw), actual_function=\"bind_config\")\n        try:\n            returned, returned_raw = A.bind_config(args, routed)\n        except ValueError as error:\n            C.need(expected_error is not None and str(error) == expected_error,\n                   \"configuration control rejected at the intended complete predicate\")\n            row.update(rejected=True, expected_error=expected_error,\n                complete_error=dict(module=type(error).__module__, name=type(error).__qualname__,\n                    representation=repr(error), complete_traceback=traceback.format_exc()))\n        else:\n            C.need(expected_error is None, \"configuration control unexpectedly admitted: \" + name)\n            C.need(returned == changed and returned_raw == raw,\n                   \"entire actual current configuration binder return\")\n            row.update(passed=True, complete_return_identity=full_identity(returned_raw))\n        C.need(routed.configuration_reads == 1, \"one complete actual configuration read\")\n        row[\"complete_inputs\"] = case_inputs.rows\n        row[\"complete_inputs_after\"] = case_inputs.recheck()\n        rows.append(row)\n\n    guard = \"complete own4005 job/toolchain configuration\"\n    execute(\"current-complete-configuration\", copy.deepcopy(original))\n    changed = copy.deepcopy(original)\n    changed[\"candidate_source\"][\"bytes\"] += 1\n    execute(\"wrong-source-byte-count\", changed, guard)\n    changed = copy.deepcopy(original)\n    digest = changed[\"candidate_source\"][\"sha256\"]\n    changed[\"candidate_source\"][\"sha256\"] = (\"0\" if digest[0] != \"0\" else \"1\") + digest[1:]\n    execute(\"wrong-source-digest\", changed, guard)\n    for name, pair in (\n        (\"old-R5-source-pair\", dict(bytes=13317010,\n            sha256=\"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb\")),\n        (\"old-R7-source-pair\", dict(bytes=13317100,\n            sha256=\"be4e137f02607c316b6b38cf9beda9d53a08656d416e997639a3e35c0c98490c\"))):\n        changed = copy.deepcopy(original)\n        changed[\"candidate_source\"] = pair\n        execute(name, changed, guard)\n    changed = copy.deepcopy(original)\n    changed[\"schema\"] = \"heptatorch.unrelated-configuration.v1\"\n    execute(\"wrong-configuration-schema\", changed, guard)\n    changed = copy.deepcopy(original)\n    changed[\"native_image_qualification_transferred\"] = True\n    execute(\"transferred-native-qualification\", changed, guard)\n    changed = copy.deepcopy(original)\n    changed[\"activation_controller\"][\"bytes\"] += 1\n    execute(\"wrong-controller-whole-identity\", changed, \"complete expected byte identity\")\n    execute(\"wrong-bound-configuration-hash\", copy.deepcopy(original), \"exact expected SHA-256\", True)\n    C.need(len(rows) == 9, \"fixed nine actual configuration binder file IO controls\")\n    C.need(sum(row.get(\"passed\", False) for row in rows) == 1\n           and sum(row.get(\"rejected\", False) for row in rows) == 8,\n           \"one actual current configuration and eight complete refusals\")\n    return dict(schema=\"heptatorch.view-audit-scratch.actual-config-binder-controls.v1\",\n        status=\"PASS_ACTUAL_CONFIG_BINDER_FILE_IO_CONTROLS_ONLY\",\n        complete_original_configuration=full_identity(config_raw), configuration_name=config_name,\n        controls=len(rows), complete_cases=rows, actual_configuration_binder_executed=True,\n        actual_SOURCE_report_received=False, actual_active_contract_written=False,\n        actual_compiler=False, actual_native=False, actual_Torch=False,\n        native_qualification_granted=False)\n\n";
    for(const role of ["activation_controls.py","activation_workspace_controls.py"]){
      const rec=out[role],existing=result.indexOf(rec);
      if(existing>=0)result.splice(existing,1);
      const workspace=role==="activation_workspace_controls.py";
      const changes=[hash,
        {label:"actual configuration binder file IO controls",before:"\n\ndef main():\n",after:"\n"+completeConfigControls+"\ndef main():\n",count:1}
      ];
      if(!workspace){
        changes.push({label:"retain whole original configuration bytes",before:'        config = C.decode(inputs.bind(HERE/"toolchain-contract.json", a.toolchain_contract_sha256))',after:'        config_raw = inputs.bind(HERE/"toolchain-contract.json", a.toolchain_contract_sha256)\n        config = C.decode(config_raw)',count:1});
        changes.push({label:"execute complete current configuration binder before finite transition",before:'        report["complete_original_return"] = run(config, template_raw, A)',after:'        checked, checked_raw = A.bind_config(a, inputs)\n        C.need(checked == config and checked_raw == config_raw, "actual complete job/config binding")\n        report["complete_original_return"] = run(config, template_raw, A)',count:1});
      }
      changes.push({label:"execute all nine configuration file controls",before:'        report["complete_inputs_after"] = inputs.recheck()',after:'        report["complete_configuration_control_return"] = run_config_controls(\n            config_raw, A, output.parent, "'+(workspace?"toolchain-workspace-contract.json":"toolchain-contract.json")+'")\n        report["complete_inputs_after"] = inputs.recheck()',count:1});
      changes.push({label:"report supplemental actual configuration controls",before:'        controls=report["complete_original_return"]["controls"],',after:'        controls=report["complete_original_return"]["controls"],\n        configuration_controls=report["complete_configuration_control_return"]["controls"],',count:1});
      out[role]=textFile(B.files[role],changes,role);
      result.push(out[role]);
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
    need(equal(X.metadata_fields,["view_audit_scratch_component","view_audit_scratch_profile","view_audit_scratch_revision"]),"only three actual new audit metadata fields");
    for(const k of X.metadata_fields){need(k in S&&!(k in N0),"exact newly bound SOURCE metadata "+k);N[k]=copy(S[k]);}
    Object.assign(N.source_population,{all_calls:A.all_calls,candidate_core_functions:A.core_functions,changed_units:A.changed_units,
      external_calls:A.external_calls,global_exports:A.global_exports,native_defined_functions:A.native_definitions,objects:A.objects,whole_unchanged_units:A.whole_unchanged_units,
      qualification_only_all_calls:Q.all_calls,qualification_only_external_calls:Q.external_calls,qualification_only_global_exports:Q.global_exports,qualification_only_native_defined_functions:Q.native_definitions});
    for(const role of Object.keys(N.local_inputs))if(out[role])N.local_inputs[role]=Object.fromEntries(Object.keys(N0.local_inputs[role]).map(k=>[k,copy(out[role].pin[k])]));
    need(N0.required_future_native_evidence[1]==="complete 13-replacement/0-addition/27-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions","exact prior complete inverse evidence obligation");
    N.required_future_native_evidence[1]="complete 14-replacement/0-addition/29-edit inverse with seven intact body moves (the original view move and six pure mathematical functions) to immutable4005 scalar, followed by all unchanged ancestor SOURCE executions";
    for(const [index,oldCount,newCount] of [[4,A0.external_calls,A.external_calls],[6,Q0.external_calls,Q.external_calls]]){
      const before=N0.required_future_native_evidence[index];need(before.split(String(oldCount)).length===2,"exact original actual-ELF evidence count");
      N.required_future_native_evidence[index]=before.replace(String(oldCount),String(newCount));
    }
    N.required_future_native_evidence.push("same-image tracked F64 view backward must pass complete strict node validation before view-reference tally, preserve all final reference totals and scratch cleanup, and retain the unchanged Parameter/Saved/Owner/numerical/reference gates; SOURCE ordering evidence transfers no earlier image qualification");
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
    return {schema:"heptatorch.view-audit-scratch.native-consumer-derivation.v1",files:result,out,native,consumer,
      new_source_contract:X.source.pin,new_source_checker:X.checker.pin,new_consumer_checker:consumer.pin,
      complete_actual_main_counts:copy(A),complete_actual_probe_counts:copy(Q),complete_actual_inverse_census:copy(census),
      metadata_fields:copy(X.metadata_fields),immediate_changed_units:copy(R.changed_current_units),existing_whole_moves:copy(S.packing_strategy.complete_function_moves),
      unit49_source_unchanged:true,unit49_diagnostic_unchanged:out["compile_unit49.py"].raw===B.files["compile_unit49.py"].raw,
      common_unchanged:common.raw===B.files["common.py"].raw,
      actual_native:false,actual_CPython:false,actual_compiler:false,ref_write:false};
  }
  return {relocation,deriveConsumer,deriveCore,textFile,jsonFile,full,encode,copy,equal,delta,apply,pin};
}
