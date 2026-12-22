// Exact five-file source correction. No CPython, HIA, native or Torch execution.
function createNestedActivationFieldFix(H) {
  "use strict";
  const roles=["prepare","sub_fixture","sub_workflow","allocation_input","allocation_workflow"];
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n",pretty=x=>JSON.stringify(x,null,2)+"\n";
  const equal=(a,b)=>encode(a)===encode(b);
  async function run(I,readWhole) {
    const checks=[],raw={},after={},inverse={},edits={};
    const need=(v,s)=>{if(!v)throw Error(s);checks.push({label:s,passed:true});};
    need(I.schema==="heptatorch.nested-source-activation.fixed-cascade-input.v1","fixed input schema");
    for(const role of [...roles,"activator","native_template"]){
      raw[role]=await readWhole(I.before[role]);
      need(typeof raw[role]==="string"&&["blob_sha","bytes","sha256"].every(k=>H.identity(raw[role])[k]===I.before[role][k]),"complete input three identities "+role);
    }
    const N=JSON.parse(raw.native_template);
    need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.source_publication===null&&N.status==="SOURCE_TEMPLATE_OWN4005_SCALAR_BROADCAST_IMAGE_REQUIRED","whole original disabled native template");
    for(const literal of [
      'ACTIVE_FIELDS = ("native_execution_enabled", "actual_source_qualification", "status")',
      'active.update(native_execution_enabled=True, actual_source_qualification=qualification,\n                  status=ACTIVE_STATUS)',
      'C.need(set(changed) == set(ACTIVE_FIELDS) and len(changed) == 3\n           and set(active) == set(template), "only the three explicit active contract fields")',
      'C.need(C.encode(restored) == template_raw, "whole native template inverse")'
    ])need(raw.activator.includes(literal),"actual original strict activation statement "+literal);
    function literals(role,rows){
      let value=raw[role];
      for(const row of rows){
        need(value.split(row.before).length-1===row.occurrences,"exact literal count "+role+" "+row.name);
        value=value.split(row.before).join(row.after);
      }
      after[role]=value;edits[role]=rows;
      for(const row of [...rows].reverse()){
        need(value.split(row.after).length-1===row.occurrences,"exact inverse literal count "+role+" "+row.name);
        value=value.split(row.after).join(row.before);
      }
      inverse[role]=value;need(value===raw[role],"whole source inverse "+role);
    }
    literals("prepare",[{name:"strict three activation fields",occurrences:1,
      before:'    changed = {"native_execution_enabled", "source_publication", "actual_source_qualification"}\n',
      after:'    changed = {"native_execution_enabled", "status", "actual_source_qualification"}\n'}]);
    function jsonPin(role,path,oldPin,newPin){
      const before=JSON.parse(raw[role]);need(pretty(before)===raw[role],"whole original JSON encoding "+role);
      const select=x=>path.reduce((a,k)=>a[k],x);
      need(equal(select(before),oldPin),"exact original JSON pin "+role);
      const value=JSON.parse(raw[role]),pin=select(value);
      for(const k of ["blob_sha","bytes","sha256"])pin[k]=newPin[k];
      after[role]=pretty(value);
      const reverted=JSON.parse(after[role]),restore=select(reverted);
      for(const k of ["blob_sha","bytes","sha256"])restore[k]=oldPin[k];
      inverse[role]=pretty(reverted);need(inverse[role]===raw[role],"whole JSON inverse "+role);
      edits[role]=[{JSON_path:path,before:select(before),after:pin}];
    }
    jsonPin("sub_fixture",["programs","prepare"],I.before.prepare,H.identity(after.prepare));
    const F0=H.identity(raw.sub_fixture),F1=H.identity(after.sub_fixture);
    need(F0.bytes===F1.bytes,"same complete main fixture byte count");
    literals("sub_workflow",[
      {name:"fixture blob",before:F0.blob_sha,after:F1.blob_sha,occurrences:1},
      {name:"fixture SHA256",before:F0.sha256,after:F1.sha256,occurrences:6}
    ]);
    jsonPin("allocation_input",["main_fixture"],I.before.sub_fixture,F1);
    const A0=H.identity(raw.allocation_input),A1=H.identity(after.allocation_input);
    need(A0.bytes===A1.bytes,"same complete allocation input byte count");
    literals("allocation_workflow",[
      {name:"fixture blob",before:F0.blob_sha,after:F1.blob_sha,occurrences:1},
      {name:"fixture SHA256",before:F0.sha256,after:F1.sha256,occurrences:3},
      {name:"allocation input SHA256",before:A0.sha256,after:A1.sha256,occurrences:5}
    ]);
    const rows=roles.map(role=>{
      need(["blob_sha","bytes","sha256"].every(k=>H.identity(after[role])[k]===I.expected_after[role][k]),"whole fixed after three identities "+role);
      return{role,path:I.before[role].path,before:I.before[role],after:I.expected_after[role],edits:edits[role],complete_before:raw[role],complete_after:after[role],complete_inverse:inverse[role]};
    });
    const component={schema:"heptatorch.nested-source-activation.complete-five-file-forward-inverse.v1",
      actual_before_tree:I.actual_before_tree,actual_failure:I.actual_failure,rows,
      original_activator:{pin:I.before.activator,complete_source:raw.activator},
      original_native_template:{pin:I.before.native_template,complete_source:raw.native_template},
      original_activation_fields:["native_execution_enabled","actual_source_qualification","status"],
      top_level_source_publication_remains_in_full_equality:true,
      actual_active_contract_full_body_retrieved_from_artifact:false,
      whole_unchanged_source_compiler_numeric_Owner_and_resource_predicates_preserved:true,
      actual_corrected_CPython_HIA_native_Torch_executed:false,ref_writes:false};
    const component_raw=encode(component);
    return {after,component_raw,return_raw:encode({
      schema:"heptatorch.nested-source-activation.complete-cascade-return.v1",
      rows:rows.map(({complete_before,complete_after,complete_inverse,...row})=>row),
      component_identity:H.identity(component_raw),checks,check_count:checks.length,
      whole_five_inverses_verified:true,actual_corrected_CPython_HIA_native_Torch_executed:false,ref_writes:false})};
  }
  return{run,encode};
}
