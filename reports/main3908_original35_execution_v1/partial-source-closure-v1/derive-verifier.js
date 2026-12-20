function deriveOriginal35PartialActivationVerifier(input,U,gitBlob) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error("partial activation verifier: "+label);checks.push(label);};
 const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const read=(row,label)=>{need(row&&typeof row.raw==="string"&&same(id(row.raw),row.pin),label+" entire bytes/SHA/Git");return row.raw;};
 const before=read(input.original,"original activation verifier"),helper=read(input.helper,"complete alignment helper");
 need(input.original.pin.blob_sha==="b7ed0689e2ab481e5ea2299adbe93678675106fb","fixed reviewed active17 verifier beforeimage");
 const edits=[];let current=before;
 function replace(label,left,right){
  const at=current.indexOf(left);need(left&&left!==right&&at>=0&&current.indexOf(left,at+left.length)<0,"one complete exact edit "+label);
  const inPin=U.identity(current),after=current.slice(0,at)+right+current.slice(at+left.length);
  edits.push({label,byte_offset:at,character_offset:at,before:left,after:right,complete_input:inPin,complete_output:U.identity(after)});current=after;
 }
 replace("state the explicit source-only successor boundary",
 '"""Verify two complete activation contracts, one F64 proof repair, and fresh402 source results."""',
 '"""Verify original receipt activation, exact partial-source alignment, and fresh402 source results."""');
 replace("insert the complete strict four-file alignment verifier",
 "def activate(C, repository, spec, inputs):",helper+"def activate(C, repository, spec, inputs):");
 replace("require the complete source alignment before using current workspace files",
 '    for row in result["complete_derivations"]:\n',
 '    alignment = partial_source_alignment(C, repository, spec, inputs, result)\n    for row in result["complete_derivations"]:\n');
 replace("bind the actual final coordinator while preserving every original derivation",
 '        actual = inputs.bind(C.relative(repository, row["path"]), row["after"])\n        C.need(actual == after == result["complete_active_files"][row["path"]].encode("ascii")\n               and row["after"] == result["complete_active_identities"][row["path"]],\n               "actual current contracts equal the fully reviewed generated files")',
 '        current_pin = alignment["coordinator_identity"] if row["path"] == COORDINATOR else row["after"]\n        current_raw = alignment["coordinator_raw"] if row["path"] == COORDINATOR else after\n        actual = inputs.bind(C.relative(repository, row["path"]), current_pin)\n        C.need(actual == current_raw\n               and after == result["complete_active_files"][row["path"]].encode("ascii")\n               and row["after"] == result["complete_active_identities"][row["path"]],\n               "actual final coordinator or unchanged Generator/F64 equals its complete reviewed source")');
 replace("return the fully verified final manifest to all later source and native phases",
 '    return {"complete_activation":result, "parent_coordinator":parent,\n            "active_coordinator":active, "active_Generator":new_generator,\n            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),\n            "active_Generator_raw":rows[GENERATOR]["complete_after"].encode("ascii"),\n            "active_coordinator_identity":rows[COORDINATOR]["after"]}',
 '    return {"complete_activation":result, "parent_coordinator":parent,\n            "active_coordinator":alignment["coordinator"], "active_Generator":new_generator,\n            "parent_coordinator_raw":rows[COORDINATOR]["complete_before"].encode("ascii"),\n            "active_Generator_raw":rows[GENERATOR]["complete_after"].encode("ascii"),\n            "active_coordinator_identity":alignment["coordinator_identity"],\n            "complete_source_alignment":alignment["complete_proof"]}');
 const after=current;let reverse=after;
 for(const edit of [...edits].reverse()){
  need(reverse.slice(edit.byte_offset,edit.byte_offset+edit.after.length)===edit.after&&same(U.identity(reverse),edit.complete_output),"entire inverse output "+edit.label);
  reverse=reverse.slice(0,edit.byte_offset)+edit.before+reverse.slice(edit.byte_offset+edit.after.length);
  need(same(U.identity(reverse),edit.complete_input),"entire inverse input "+edit.label);
 }
 need(reverse===before,"complete original activation verifier recovered");
 let second=reverse;for(const e of edits)second=second.slice(0,e.byte_offset)+e.after+second.slice(e.byte_offset+e.before.length);
 need(second===after,"complete second forward verifier");
 const def=(raw,name)=>{
  const at=raw.indexOf("\ndef "+name+"(");need(at>=0,"whole Python definition "+name);
  const start=at+1,next=raw.slice(start+1).search(/\ndef /);
  return raw.slice(start,next<0?raw.length:start+1+next+1);
 };
 const preserved={};
 for(const name of ["F64_complete_proof_controls","admit_fresh_active402"]){
  const old=def(before,name),now=def(after,name);need(old===now,"entire existing function unchanged "+name);preserved[name]=id(old);
 }
 need(after.includes(helper)&&after.split("def partial_source_alignment(").length===2,"one complete new helper");
 need(edits.length===5&&after.includes('and all(row == parent["package_files"][name]')&&after.includes('active["complete_source_activation"]["complete_other400_inputs_unchanged"] is True'),"original three-file activation retains its full400 parent-scoped check");
 need(after.includes('inputs.bind(C.relative(repository, name), row["after"]) == after')&&after.includes('spec["active402_package_inputs"] == current["package_files"]'),"new helper binds every final physical afterimage and the final manifest");
 need(after.includes('current == expected and proof["manifest_alignment"] == metadata'),"complete final coordinator comparison rejects any unlisted mutation");
 need(def(after,"admit_fresh_active402").includes('for name, pin in expected.items():')&&def(after,"admit_fresh_active402").includes('custody["contract"]["identity"] ==')&&def(after,"admit_fresh_active402").includes('active["active_coordinator_identity"]'),"fresh402 checks every final source and final coordinator identity");
 for(const token of ["subprocess.","os.system","compile(","exec(","eval("])need(!helper.includes(token),"new metadata helper cannot execute code or a process: "+token);
 const result={
  schema:"heptatorch.main3908.original35.partial-activation-verifier-derivation.v1",
  status:"SOURCE_ONLY_EXPLICIT_METADATA_ALIGNMENT",
  path:"tools/current_runtime/main3908_original35_execution_v1/activation.py",
  before:input.original.pin,after:id(after),complete_before:before,complete_after:after,
  complete_edits:edits,whole_forward:true,whole_reverse:true,whole_second_forward:true,
  complete_new_helper:input.helper.pin,complete_unchanged_functions:preserved,
  parent_three_file_activation_unchanged:true,
  parent400_unchanged_assertion_kept_in_original_parent_scope:true,
  final399_active_parent_inputs_and_final397_original402_inputs_required:true,
  all_final402_source_inputs_and_coordinator_rechecked_by_existing_fresh_gate:true,
  original_F64_controls_unchanged:true,original_fresh402_controls_unchanged:true,
  complete_checks:checks,check_count:checks.length,
  Python_executed:false,native_executed:false,Torch_executed:false,
  old402_receipt_used_as_active402:false,refs_changed:false,numeric_qualified:false
 };
 return result;
}