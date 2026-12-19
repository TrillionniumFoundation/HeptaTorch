function assembleJournalAutogradPackage(input,U) {
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("journal/autograd package: "+label);checks.push(label);};
const pretty=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const root="tools/public_tensor_autograd_frontend_v1",test="tests/public_tensor_autograd_frontend_v1",ref="tests/public_tensor_autograd_reference_v1";
const tensor=root+"/package/heptatorch/tensors.py",profile=root+"/package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json";
const modulePath=root+"/package/heptatorch/_tensor_journal.py",contractPath=root+"/contract.json",dpath=root+"/source-derivations.json",wfpath=".github/workflows/hia-public-tensor-autograd-frontend.yml";
const old=input.complete_autograd_files,files={...old},edits=[];
need(Object.keys(old).length===31,"all31 complete published autograd sources");
const oldC=JSON.parse(old[contractPath]),oldD=JSON.parse(old[dpath]),core=input.complete_core_result;
need(core.status==="PASS_COMPLETE_TWO_ORDER_SOURCE_COMPOSITION_ONLY"&&core.same_complete_final_source===true&&core.both_complete_parent_inverses===true,"complete two-order source core proof");
for(const [path,pin] of Object.entries(oldC.production_files))need(same(U.identity(old[path]),pin),"complete published autograd input "+path);
need(core.complete_journal_module===input.complete_journal_module&&same(core.journal_module_identity,U.identity(input.complete_journal_module)),"complete published journal module");
need(same(U.identity(input.complete_journal_reader),input.journal_reader_identity),"whole published journal pure reader");
const jstart=input.complete_journal_reader.indexOf("def read_request_journal("),jend=input.complete_journal_reader.indexOf("def read_session(",jstart+1);
need(jstart>=0&&jend>jstart&&input.complete_journal_reader.slice(jstart,jend)===input.complete_independent_reader,"entire inherited pure journal function without alterations");
function edit(path,before,after,label) {
 const raw=files[path],at=raw.indexOf(before);
 need(before&&before!==after&&at>=0&&raw.indexOf(before,at+before.length)<0,"one complete edit context "+label);
 const next=raw.slice(0,at)+after+raw.slice(at+before.length);
 const row={path,label,offset:at,before,after,input:U.identity(raw),output:U.identity(next)};
 need(next.slice(at,at+after.length)===after&&next.slice(0,at)+before+next.slice(at+after.length)===raw,"full coordinate inverse "+label);
 edits.push(row);files[path]=next;
}
for(const e of core.complete_composition_ledgers.autograd_then_journal){
 need(same(U.identity(files[tensor]),e.input)&&files[tensor].indexOf(e.before)===e.character_offset,"complete core edit input "+e.label);
 edit(tensor,e.before,e.after,e.label);
 need(same(U.identity(files[tensor]),e.output),"complete core edit output "+e.label);
}
need(files[tensor]===core.complete_runtime,"whole composed Runtime");
edit(profile,old[profile],core.complete_profile,"same autograd profile plus exact journal");
need(!Object.hasOwn(old,modulePath),"journal is one source addition inside existing autograd namespace");
files[modulePath]=input.complete_journal_module;
for(const [name,entry] of [["baseline_readback.py","read_session"],["readback.py","load_session"]]){
 const path=test+"/"+name;
 edit(path,"import argparse\n","import argparse\nimport hashlib\n","independent hash import "+name);
 const marker="def "+entry+"(row, c, contract, build_proof):\n";
 edit(path,marker,input.complete_independent_reader+marker,"whole original journal reader "+name);
 edit(path,"    runtime = c.decode(runtime_raw)\n","    runtime = c.decode(runtime_raw)\n    journal_proof, journal_files = read_request_journal(root, runtime, c)\n","join all append records before native predicates "+name);
 edit(path,"facts = [runtime_file, transport_file, request_file, response_file, lifetime_file, object_file, argument_file]","facts = [runtime_file, transport_file, request_file, response_file, lifetime_file, object_file, argument_file] + journal_files","retain all four journal files "+name);
 edit(path,"        complete_input_files=facts, native_exit_code=0, public_handles_remaining=0,","        complete_input_files=facts, complete_request_journal=journal_proof,\n        native_exit_code=0, public_handles_remaining=0,","complete independently replayed journal proof "+name);
}
edit(root+"/install.py",'c.need(len(installed) == 6 and not set(installed) & set(before),\n           "six explicit new files; no original package replacement")','c.need(len(installed) == 7 and not set(installed) & set(before),\n           "seven explicit new files; no original package replacement")',"exact seventh installed source and four unchanged dtype files");
edit(test+"/check.py",'and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 4,\n           "one fixed runtime catalogue with unchanged original wire helpers")','and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 5\n           and set(spec["helper_sources"]) == {"current", "catalog", "client", "protocol", "journal"}\n           and spec["helper_sources"]["journal"]["identity"] == contract["request_journal"]["source"],\n           "four original helpers and one complete source-bound journal")',"exact source-owned journal module admission");
const referenceMarker='    reference_path = ROOT / "tests/public_tensor_autograd_reference_v1/source-contract.json"\n';
edit(test+"/check.py",referenceMarker,input.complete_extra_source_check+referenceMarker,"verify both complete Runtime composition orders in actual source gate");
const oldDoc="The initial draft still uses the first Tensor journal implementation. Its\ncumulative write-cost issue remains recorded. The independent linear journal\nwork is a separate source layer and is not silently incorporated here.\n";
edit(root+"/README.md",oldDoc,input.complete_journal_documentation,"explicit current journal composition and unchanged native scope");
const D=clone(oldD);
D.complete_current_profile=core.complete_profile;
const recordEdits=edits.slice();
for(const path of [...new Set(recordEdits.map(e=>e.path))]) {
 const entries=recordEdits.filter(e=>e.path===path).map(e=>({label:e.label,offset:e.offset,before:e.before,after:e.after}));
 if(Object.hasOwn(D.complete_file_derivations,path)) {
  const row=D.complete_file_derivations[path];need(row.complete_current===old[path],"original derivation current whole "+path);
  row.complete_edits.push(...entries);row.complete_current=files[path];row.current_identity=U.identity(files[path]);row.whole_inverse_equal=true;
 } else {
  D.complete_file_derivations[path]={complete_parent:old[path],complete_current:files[path],complete_edits:entries,
   parent_identity:U.identity(old[path]),current_identity:U.identity(files[path]),whole_inverse_equal:true};
 }
}
const branches={};
for(const name of ["journal_then_autograd","autograd_then_journal"]) {
 const ledger=core.complete_composition_ledgers[name];
 branches[name]={complete_parent:name==="journal_then_autograd"?input.complete_published_journal_runtime:old[tensor],
  parent_identity:ledger[0].input,
  complete_edits:ledger.map(e=>({label:e.label,offset:e.character_offset,before:e.before,after:e.after}))};
}
D.complete_journal_composition={autograd_publication:"678e71afb9641dcda514ef0b2adf306ca6833583",
 journal_publication:"9b6224e9fe448fe688b19701ba008fab74f8db56",
 current_runtime:core.runtime_identity,current_profile:core.profile_identity,
 complete_journal_module:input.complete_journal_module,complete_runtime_branches:branches,
 complete_profile_branches:core.complete_profile_ledgers,
 original_Session_unchanged:true,original_HIA_and_Owner_unchanged:true,actual_execution:false};
edit(dpath,old[dpath],pretty(D),"all old derivations plus complete two-order composition and full inverses");
const C=clone(oldC);
for(const path of Object.keys(C.production_files))C.production_files[path]=U.identity(files[path]);
C.production_files[modulePath]=U.identity(files[modulePath]);
for(const name of Object.keys(C.installed_package))C.installed_package[name]=U.identity(files[root+"/package/"+name]);
C.installed_package["heptatorch/_tensor_journal.py"]=U.identity(files[modulePath]);
C.source_derivations=U.identity(files[dpath]);
C.journal={historical_autograd_parent:clone(oldC.journal),journal_integration_publication:"9b6224e9fe448fe688b19701ba008fab74f8db56",
 complete_two_order_Runtime_composition:true,both_complete_parent_inverses:true,
 independent_linear_journal_composed:true,terminal_complete_request_events_preserved:true,
 complete_original_Session_unchanged:true,original_Session_rows_storage_unchanged:true,
 constant_memory_entire_Runtime_claimed:false,actual_combined_execution:false};
C.request_journal={...clone(input.complete_published_journal_contract.request_journal),
 source_only_integration:true,original_fifty_two_workflow_steps_retained:true,entire_fifty_seven_autograd_workflow_steps_retained:true,
 both_independent_pure_readers_replay_the_complete_log:true,actual_combined_workflow_outcome:"PENDING",
 no_native_or_numerical_qualification_transferred:true};
edit(contractPath,old[contractPath],pretty(C),"bind exact installed profile journal readers and retained original gates");
const pinLines=old[wfpath].split("\n").filter(x=>x.startsWith("          pins = {")&&x.includes('"'+tensor+'"'));
need(pinLines.length===1,"one exact complete autograd workflow pin dictionary");
const originalPins=JSON.parse(pinLines[0].slice("          pins = ".length)),newPins=clone(originalPins);
need(Object.keys(originalPins).length===30,"complete old30 source and contract workflow inputs");
for(const p of Object.keys(newPins)){need(files[p]!==undefined,"whole workflow source "+p);newPins[p]=U.identity(files[p]);}
newPins[modulePath]=U.identity(files[modulePath]);
edit(wfpath,pinLines[0],"          pins = "+JSON.stringify(newPins),"all31 complete source and contract workflow pins");
const steps=raw=>[...raw.matchAll(/^      -(?: name: (.+)|\n        name: (.+))$/gm)].map((m,i,a)=>({name:m[1]||m[2],raw:raw.slice(m.index,i+1<a.length?a[i+1].index:raw.length)}));
const oldSteps=steps(old[wfpath]),newSteps=steps(files[wfpath]);
need(oldSteps.length===57&&newSteps.length===57,"original57 complete workflow steps");
const changed=[];
for(let i=0;i<57;i++){need(oldSteps[i].name===newSteps[i].name,"unchanged step name and order "+(i+1));if(oldSteps[i].raw!==newSteps[i].raw)changed.push(i+1);}
need(same(changed,[14]),"only complete source pin step14 changes");
const unchanged=Object.keys(old).filter(p=>files[p]===old[p]);
for(const p of Object.keys(old))if(p.startsWith(ref+"/")||p.endsWith("/current-ABI.json")||p.endsWith("/observe.py")||p.endsWith("/baseline_observe.py")||p.endsWith("/baseline-fixtures.json")||p.endsWith("/autograd-fixtures.json")||p.endsWith("/original-first-fixtures.json")||p.endsWith("/run.py")||p.endsWith("/baseline_run.py")||p.endsWith("/reference_stage.py")||p.endsWith("/qualify.py")||p.includes("/_tensor_sources/"))need(files[p]===old[p],"complete original execution/math/protocol input retained "+p);
for(const key of Object.keys(oldC))if(!["production_files","installed_package","source_derivations","journal"].includes(key))need(same(C[key],oldC[key]),"every other original contract field "+key);
for(const [path,row] of Object.entries(D.complete_file_derivations)) {
 let forward=row.complete_parent,inverse=row.complete_current;
 for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"all stored forward contexts "+path);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
 for(const e of row.complete_edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"all stored inverse contexts "+path);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(forward===row.complete_current&&inverse===row.complete_parent&&files[path]===forward,"whole stored derivation and actual production "+path);
 need(same(U.identity(inverse),row.parent_identity)&&same(U.identity(forward),row.current_identity),"whole stored identities "+path);
}
const restored={...files};
for(const e of edits.slice().reverse()) {
 const raw=restored[e.path];
 need(same(U.identity(raw),e.output)&&raw.slice(e.offset,e.offset+e.after.length)===e.after,"complete package inverse output "+e.label);
 const at=raw.indexOf(e.after);need(at===e.offset&&raw.indexOf(e.after,at+e.after.length)<0,"unique whole package inverse "+e.label);
 restored[e.path]=raw.slice(0,at)+e.before+raw.slice(at+e.after.length);
 need(same(U.identity(restored[e.path]),e.input),"complete package inverse input "+e.label);
}
delete restored[modulePath];
need(Object.keys(restored).length===31&&Object.keys(old).every(p=>restored[p]===old[p]),"all31 original published autograd files fully recovered");
need(Object.keys(files).length===32&&Object.keys(C.production_files).length===30&&Object.keys(C.installed_package).length===7,"complete current production and installed population");
return {schema:"heptatorch.public.tensor-autograd-journal.complete-source-package.v1",status:"PASS_COMPLETE_EXISTING_AUTOGRAD_NAMESPACE_SOURCE_COMPOSITION_ONLY",
 complete_files:files,complete_file_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)])),complete_edits:edits,
 complete_additions:[{path:modulePath,source:U.identity(files[modulePath])}],complete_unchanged_original_files:unchanged,
 all31_original_files_recovered:true,workflow_steps:57,changed_workflow_steps:changed,installed_files:7,
 all_original_case_objects_unchanged:true,complete_original_Session_and_Owner_unchanged:true,
 checks:checks.length,complete_check_labels:checks,actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,full_frontend_qualified:false};
}