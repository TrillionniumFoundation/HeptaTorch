function derive3908DptrArchiveProfile(input,U){
"use strict";
const id=x=>U.identity(x),clone=x=>JSON.parse(JSON.stringify(x)),dump=x=>JSON.stringify(x,null,2)+"\n",need=(v,m)=>{if(!v)throw Error(m);};
const ns=input.namespaces,N=JSON.parse(input.complete_native_contract),A=JSON.parse(input.complete_application_contract),
 old=JSON.parse(input.complete_parent_contract),original=input.complete_current_native_archive;
let raw=original;const edits=[];
function one(before,after,reason){need(before&&before!==after&&raw.split(before).length===2,"one complete driver context "+reason);const at=raw.indexOf(before),prior=id(raw);raw=raw.replace(before,after);edits.push({reason,at,before,after,before_source:prior,after_source:id(raw)});}
for(const row of input.original_window_derivation.edits)one(row.before,row.after,"unchanged original window delta: "+row.reason);
one('HERE = Path(__file__).resolve().parents[3] / "tools/current_runtime/main3884_call_forwarders_native_v1"',
    'HERE = Path(__file__).resolve().parents[3] / "'+ns.native+'"',"independent native directory");
one('gate == producer / "tools/current_runtime/main3908_original48_application_gate_v1"',
    'gate == producer / "'+ns.archive+'"',"independent archive directory");
one('"heptatorch.main3908.original48.same-job-window-contract.v1"',
    '"heptatorch.main3908.dptr-inline.original48.same-job-window-contract.v1"',"independent transport contract");
one('dict(bytes=180629,\n             sha256="311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206")',
    'dict(bytes='+id(input.complete_native_contract).bytes+',\n             sha256="'+id(input.complete_native_contract).sha256+'")',"entire current native contract");
one('"tools/current_runtime/main3884_call_forwarders_native_v1/archive.py"]',
    '"'+ns.native+'/archive.py"]',"whole separately retained current archive source");
one('dict(bytes=13852,\n             sha256="d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270")',
    'dict(bytes='+id(original).bytes+',\n             sha256="'+id(original).sha256+'")',"entire current archive common binding");
one('"heptatorch.main3908.original48.complete-report-window.v1"',
    '"heptatorch.main3908.dptr-inline.original48.complete-report-window.v1"',"independent explicit window schema");
one('"heptatorch.main3908.original48.preserved-original-inline-attempt.v1"',
    '"heptatorch.main3908.dptr-inline.original48.preserved-original-inline-attempt.v1"',"independent original-attempt schema");
one('"heptatorch.main3908.original48.complete-window-collection.v1"',
    '"heptatorch.main3908.dptr-inline.original48.complete-window-collection.v1"',"independent entire collection schema");
const current=raw;let coord=raw,global=raw;
for(const e of [...edits].reverse()){
 need(coord.slice(e.at,e.at+e.after.length)===e.after&&global.split(e.after).length===2,"entire inverse contexts "+e.reason);
 coord=coord.slice(0,e.at)+e.before+coord.slice(e.at+e.after.length);global=global.replace(e.after,e.before);
}
need(coord===global&&coord===original,"full driver coordinate and global inverses");
const derivation={schema:"heptatorch.main3908.dptr-inline.original48.archive-derivation.v1",
 original:id(original),current:id(current),complete_before:original,complete_after:current,edits,
 complete_global_inverse_matched:true,complete_coordinate_inverse_matched:true,
 original_all_limits_unchanged:true,original_export_function_unchanged:true,original_archive_body_unchanged:true,Python_executed:false,
 complete_parent_window_derivation_identity:id(input.complete_parent_window_derivation)};
let check=input.complete_parent_source_check;const checkEdits=[];
function checkAll(before,after,label){const positions=[];let at=0;while((at=check.indexOf(before,at))>=0){positions.push(at);at+=before.length;}need(positions.length>0&&before!==after,"source check exact "+label);const prior=id(check);check=check.split(before).join(after);checkEdits.push({before,after,positions,occurrences:positions.length,whole_before:prior,whole_after:id(check),label});}
checkAll("tools/current_runtime/main3884_call_forwarders_native_v1",ns.native,"whole current native source path");
checkAll('dict(bytes=6306, sha256="39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8")',
'dict(bytes='+N.local_inputs["common.py"].bytes+', sha256="'+N.local_inputs["common.py"].sha256+'")',"whole native helper");
checkAll("heptatorch.main3908.original48.same-job-source-controls.v1","heptatorch.main3908.dptr-inline.original48.same-job-source-controls.v1","independent source-control result");
checkAll('"all five complete source edits and both whole inverses"','"all complete source edits and both whole inverses"',"accurate derived edit population");
const c=clone(old);
c.schema="heptatorch.main3908.dptr-inline.original48.same-job-window-contract.v1";
c.namespace=ns.archive;c.profile="main3908-dptr-inline-original48-explicit-complete-report-windows-v1";
c.source=N.candidate;c.workflow_path=ns.workflow;c.core_application_publication=input.application_publication;
c.native_baseline_publication=input.native_publication;c.native_contract=id(input.complete_native_contract);
c.original_archive=id(original);c.preserved_parent_archive=old.original_archive;
c.preserved_parent_window_profile={namespace:old.namespace,publication:input.parent_publication,
 contract:id(input.complete_parent_contract),driver:id(input.complete_parent_driver)};
c.current_archive_only_local_common_pin_changed=true;
c.original_native_workflow=input.parent_workflow;c.original_application_workflow=input.parent_workflow;
c.application_contract={path:ns.app+"/contract.json",identity:id(input.complete_application_contract)};
c.complete_repository_inputs=clone(old.complete_repository_inputs);
for(const [name,text]of Object.entries(input.complete_application_files))c.complete_repository_inputs[ns.app+"/"+name]=id(text);
c.complete_repository_inputs[ns.native+"/common.py"]=N.local_inputs["common.py"];
c.complete_repository_inputs[ns.native+"/archive.py"]=id(original);
c.complete_repository_inputs[ns.native+"/contract.json"]=id(input.complete_native_contract);
c.native_HIA_source_changed=false;c.original_native_archive_changed=false;
c.original_global_limit_changed=false;c.original_global_refusal_reclassified=false;
c.runtime_qualification_inherited=false;c.actual_archive_export_pending=true;
const files={"archive_windows.py":current,"source_check.py":check,"archive-derivation.json":dump(derivation),"README.md":input.complete_readme};
c.local_inputs=Object.fromEntries(Object.entries(files).map(([n,s])=>[n,id(s)]));
files["contract.json"]=dump(c);
let rev=check;for(const e of [...checkEdits].reverse()){const d=e.after.length-e.before.length;for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*d;need(rev.slice(at,at+e.after.length)===e.after,"source-check inverse");rev=rev.slice(0,at)+e.before+rev.slice(at+e.after.length);}}need(rev===input.complete_parent_source_check,"entire old archive source-check");
const originalControls=input.complete_parent_source_check.slice(input.complete_parent_source_check.indexOf("def run_controls("),input.complete_parent_source_check.indexOf("\ndef main("));
need(check.slice(check.indexOf("def run_controls("),check.indexOf("\ndef main("))===originalControls,"entire original32 protocol controls");
function functionBody(s,name){const needle="def "+name+"(",lines=s.split("\n"),start=lines.findIndex(x=>x.startsWith(needle));need(start>=0,"whole function exists "+name);let end=start+1;while(end<lines.length&&(!lines[end].trim()||/^\s/.test(lines[end])))end++;return lines.slice(start,end).join("\n").trimEnd();}
for(const name of ["files_below","bounded_read","ranges","encode","chunks","export_reports"])
 need(functionBody(original,name)===functionBody(current,name),"six entire original export functions "+name);
need(JSON.stringify(c.original_limits)===JSON.stringify(old.original_limits)
 &&JSON.stringify(c.window_limits)===JSON.stringify(old.window_limits),"all original numeric transport caps");
return {schema:"heptatorch.main3908.dptr-inline.original48.archive-profile-derivation.v1",complete_files:files,
 complete_driver_derivation:derivation,complete_source_check_derivation:{complete_before:input.complete_parent_source_check,complete_after:check,edits:checkEdits,whole_inverse:true},
 complete_parent_contract:input.complete_parent_contract,complete_current_contract:files["contract.json"],
 actual_Python_executed:false,actual_archive_executed:false,qualification:"SOURCE_ONLY"};
}