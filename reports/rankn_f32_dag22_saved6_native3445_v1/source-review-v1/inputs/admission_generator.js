return function deriveSaved6Admission(input,core,extra,U){
const files=JSON.parse(JSON.stringify(core.files)),ledgers=[];
const need=(v,m)=>{if(!v)throw Error(m)},id=U.identity;
function edit(file,before,after,label,count=1){
 const old=files[file],a=[];need(typeof old==="string"&&before!==after,label);
 for(let p=old.indexOf(before);p!==-1;p=old.indexOf(before,p+before.length))a.push(p);
 need(a.length===count,label+":population "+a.length);
 const now=old.split(before).join(after);need(now.split(after).join(before)===old,label+":global inverse");
 let v=now,d=0;const b=a.map(p=>{const q=p+d;d+=after.length-before.length;return q});
 for(const p of [...b].reverse()){need(v.slice(p,p+after.length)===after,label+":coordinate");v=v.slice(0,p)+before+v.slice(p+after.length)}
 need(v===old,label+":whole coordinate inverse");
 files[file]=now;ledgers.push({file,label,before,after,count,source_offsets:a,target_offsets:b,before_whole:id(old),after_whole:id(now),global_inverse:true,coordinate_inverse:true});
}
files["source_binding.py"]=extra.source_binding;
files["source-binding.json"]=extra.source_binding_raw;
files["fixture_lineage.py"]=extra.lineage;
const oldcommon=id(input.original_files["common.py"]).sha256,newcommon=id(files["common.py"]).sha256;
const oldns="rankn_f32_dag22_bool_ordinary57_native3435_v1",newns="rankn_f32_dag22_saved6_native3445_v1";
const oldschema="rankn-f32-dag22-bool-ordinary57-affinity3435",newschema="rankn-f32-dag22-saved6-native3445";
edit("check.py",'\ndef main():\n',extra.check_replay+'\ndef main():\n',"additional exact new-source replay; original helpers unchanged");
edit("check.py",'    adaptation = G.parse(reads.bind(HERE / "source-provenance.json"))\n','    current_adaptation = G.parse(reads.bind(HERE / "source-provenance.json"))\n    G.need(current_adaptation["schema"] == "heptatorch.saved6-prefix3445.complete22-source-provenance.v1"\n           and current_adaptation["source"] == value["source"]\n           and current_adaptation["original_application_commit"] == "665af54df3d146bd48b41fa6cb0774b9f5b0d05e",\n           "complete new source provenance and unchanged old22 origin")\n    previous_contract = G.parse(current_adaptation["complete_previous_contract"].encode("ascii"))\n    adaptation = G.parse(current_adaptation["complete_previous_source_provenance"].encode("ascii"))\n    def current_file(name):\n        if name == "source-provenance.json":\n            raw = current_adaptation["complete_previous_source_provenance"].encode("ascii")\n        elif name == "contract.json":\n            raw = current_adaptation["complete_previous_contract"].encode("ascii")\n        elif name in current_adaptation["complete_previous_files"]:\n            raw = current_adaptation["complete_previous_files"][name].encode("ascii")\n        else:\n            raw = reads.bind(HERE / name)\n        pin = (current_adaptation["previous_contract_identity"] if name == "contract.json"\n               else previous_contract["local_inputs"][name])\n        G.need(G.identity(raw) == pin, "entire actual immutable previous22 file: " + name)\n        return raw\n    G.need(G.identity(current_file("source-provenance.json")) == previous_contract["local_inputs"]["source-provenance.json"],\n           "whole original3435 source provenance")\n    saved6_inverses = [replay_saved6_source(row, current_file(row["file"]), reads.bind(HERE / row["file"]))\n                      for row in current_adaptation["complete_source_derivations"]]\n    saved6_protected = []\n    for row in current_adaptation["complete_unchanged_definitions"]:\n        old, new = qualified(current_file(row["file"])), qualified(reads.bind(HERE / row["file"]))\n        for name in row["names"]:\n            G.need(old[name] == new[name], "entire original application definition: " + row["file"] + ":" + name)\n            saved6_protected.append(dict(file=row["file"], name=name, identity=G.identity(old[name])))\n    for name, pin in current_adaptation["complete_authored_file_pins"].items():\n        G.need(G.identity(reads.bind(HERE / name)) == pin == value["local_inputs"][name],\n               "complete separately authored current binder/contract source")\n',"restore entire old22 source before all old checks");
edit("check.py",'and adaptation["source"] == value["source"]','and adaptation["source"] == previous_contract["source"]',"old adaptation retains its own actual source");
edit("check.py",'        G.need(value[key] == historical_contract[key], "unchanged entire application predicate: " + key)','        G.need(previous_contract[key] == historical_contract[key], "unchanged entire historical application predicate: " + key)\n        if key != "planned_population":\n            G.need(value[key] == previous_contract[key], "entire current original application predicate: " + key)',"original budgets unchanged and new full counts separately checked");
edit("check.py",'        G.need(value["native_gate"][key] == historical_contract["native_gate"][key],\n               "unchanged original native budget or census: " + key)','        G.need(previous_contract["native_gate"][key] == historical_contract["native_gate"][key],\n               "unchanged original native budget or census: " + key)\n        if key not in ("units", "compiler_linker_children"):\n            G.need(value["native_gate"][key] == previous_contract["native_gate"][key],\n                   "all original current native budgets preserved: " + key)\n    G.need(value["native_gate"]["units"] == 63 and value["native_gate"]["compiler_linker_children"] == 128\n           and value["native_gate"]["cold_builds"] == 2, "exact new actual build source plan population")',"real63 objects preserve all original limits");
edit("check.py",'            raw = reads.bind(HERE / name)\n        G.need(G.identity(raw) == adaptation["previous_file_pins"][name],','            raw = current_file(name)\n        G.need(G.identity(raw) == adaptation["previous_file_pins"][name],',"prior source chain else uses exact restored3435 file");
edit("check.py",'current_inverses.append(replay_derivation(row, reads.bind(HERE / row["file"])))','current_inverses.append(replay_derivation(row, current_file(row["file"])))',"all prior complete source derivations really replay");
edit("check.py",'        new = qualified(reads.bind(HERE / row["file"]))','        new = qualified(current_file(row["file"]))',"all original3435 protected bodies remain checked");
edit("check.py",'        G.need(reads.bind(HERE / name) == previous_file(name), "whole unchanged preceding application file")','        G.need(current_file(name) == previous_file(name), "whole unchanged preceding application file")',"old unchanged-file list rechecked");
edit("check.py",'        G.need(G.identity(reads.bind(HERE / name)) == pin == value["local_inputs"][name],\n               "complete separately authored source binder or source map")','        G.need(G.identity(current_file(name)) == pin == previous_contract["local_inputs"][name],\n               "complete separately authored original source binder or source map")',"original binder/map exact bytes independently retained");
edit("check.py",'        reads.bind(HERE / "fixtures.json", value["local_inputs"]["fixtures.json"])))','        current_file("fixtures.json"))) ', "original created-leaf fixture inverse uses exact old whole literal");
edit("check.py",'    G.need(fixture["native_target"] == value["historical_fixture_source"]','    previous_fixture = G.parse(current_file("fixtures.json"))\n    G.need(previous_fixture["native_target"] == value["historical_fixture_source"]',"historical fixture source scope remains explicit");
edit("check.py",'fixture["source_case_constructor"]','previous_fixture["source_case_constructor"]',"whole original constructor remains checked",3);
edit("check.py",'    fixture_review = lineage.verify(fixture_raw, fixture, provenance, plan)','    fixture_review = lineage.verify_saved6(fixture_raw, fixture, current_file("fixtures.json"), provenance, plan, cases.P)',"all original lineage then exact two named policy changes");
edit("check.py",'                  complete_current_source_inverses=current_inverses,','                  complete_current_source_inverses=current_inverses,\n                  complete_Saved6_source_inverses=saved6_inverses,\n                  complete_Saved6_unchanged_definitions=saved6_protected,',"all new source proof results persisted");
edit("check.py",'whole_combined3435_ABI_checked_only_by_future_cold_binding=True','whole_current3445_ABI_checked_only_by_future_cold_binding=True',"no old qualification transfer");
edit("check.py",'tools/current_runtime/bool_ordinary57_affinity_native3435_v1/cold.py','tools/current_runtime/saved6_prefix_native3445_v1/cold.py',"exact real new native cold source derivative");
edit("check.py",oldschema+".native-source-check",newschema+".native-source-check","source checker result scope");
for(const file of ["check.py","cold_binding.py","run.py","stage.py"]){
 edit(file,'COMMON_SHA = "'+oldcommon+'"','COMMON_SHA = "'+newcommon+'"',"exact new common pin "+file);
}

const gate=extra.gate_files,gateNS="tools/current_runtime/saved6_prefix_native3445_v1",gateContract=JSON.parse(gate[gateNS+"/contract.json"]);
need(gateContract.candidate.bytes===11342766&&gateContract.candidate.sha256===input.new_source.sha256
     &&gateContract.functions===3445&&gateContract.units===63&&gateContract.cold_builds===2
     &&gateContract.expected_application_compiler_linker_children===128
     &&JSON.stringify(gateContract.Owner_source)===JSON.stringify(input.new_Owner),"complete actual fixed3445 gate source interface");
const oldColdLedger=JSON.parse(extra.old_cold_reader_edits);
let cold=gate[gateNS+"/cold.py"],originalCold=cold;
const coldEdits=[];
for(const [index,row]of oldColdLedger.edits.entries()){
  const at=cold.indexOf(row.before),beforeWhole=id(cold);
  need(at>=0&&cold.split(row.before).length===2,"only original readonly cold edit "+index);
  const next=cold.replace(row.before,row.after);
  need(next.split(row.after).length===2&&next.replace(row.after,row.before)===cold
       &&next.slice(0,at)+row.before+next.slice(at+row.after.length)===cold,"whole two readonly cold inverses");
  coldEdits.push({at,before:row.before,after:row.after,before_source:beforeWhole,after_source:id(next)});
  cold=next;
}
files["complete-cold-reader.py"]=cold;
files["cold-reader-edits.json"]=JSON.stringify({original:id(originalCold),current:id(cold),edits:coldEdits,whole_global_inverse_equal:true,whole_positional_inverse_equal:true},null,2)+"\n";
edit("cold_binding.py","tools/current_runtime/bool_ordinary57_affinity_native3435_v1",gateNS,"entire new native producer namespace");
edit("cold_binding.py",'dict(bytes=11275912, sha256="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a")','dict(bytes=11342766, sha256="'+input.new_source.sha256+'")',"new actual source whole guard");
edit("cold_binding.py",'and contract["functions"] == 3435 and contract["units"] == 62','and contract["functions"] == 3445 and contract["units"] == 63\n           and contract["Owner_source"] == value["required_Owner"] == '+JSON.stringify(input.new_Owner),"fixed complete current Owner and units");
edit("cold_binding.py",'contract["expected_application_compiler_linker_children"] == 126','contract["expected_application_compiler_linker_children"] == 128',"two63 compilers plus two linkers");
edit("cold_binding.py","heptatorch.boolordinary57_3435_affinity.actual-native-build-run.v1","heptatorch.saved6_prefix3445.actual-native-build-run.v1","actual new full registry");
edit("cold_binding.py","PASS_COMPLETE_BOOL_ORDINARY57_3435_AFFINITY_DOUBLE_COLD_BUILD_ONLY","PASS_COMPLETE_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY","whole same actual new run status");
edit("cold_binding.py","PASS_EXACT_BOOL_ORDINARY57_3435_AFFINITY_DOUBLE_COLD_BUILD_ONLY","PASS_EXACT_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY","whole same actual new cold status");
edit("cold_binding.py",'original["functions"] == 3435','original["functions"] == 3445',"actual new cold current function population");
edit("cold_binding.py",'original["units_per_cold"] == 62 and original["independently_produced_objects"] == 124','original["units_per_cold"] == 63 and original["independently_produced_objects"] == 126',"actual complete126 objects");
edit("cold_binding.py",'original["application_compiler_linker_children"] == 126','original["application_compiler_linker_children"] == 128',"actual complete128 compiler linker children");
edit("cold_binding.py",'    candidate = source_root / "complete-source/composed.hepta"\n','    G.need(proof["Owner_source"] == value["required_Owner"]\n           and proof["complete_strict_source_result"]["Owner_source"] == value["required_Owner"]\n           and proof["complete_strict_source_result"]["source"] == FIXED_SOURCE\n           and len(proof["complete_strict_source_result"]["complete_Owner_import_ABIs"]) == 21,\n           "whole actual3445 original checkers and every new Owner import ABI")\n    actual_owner = reads.bind(source_root / "saved6-composition/owners.hepta", value["required_Owner"])\n    owner_files = {"admission/saved6-composition/owners.hepta": G.identity(actual_owner)}\n    candidate = source_root / "complete-source/composed.hepta"\n',"entire actual admitted current Owner bytes");
edit("cold_binding.py",'    historical_parent, current_source_binding = source_binding.bind(core, source_binding_raw)\n','    historical_parent, current_source_binding = source_binding.bind(core, source_binding_raw)\n    G.need(source_binding.OWNER == value["required_Owner"]\n           and source_binding.parse(source_binding_raw)["complete_current_Owner"].encode("ascii") == actual_owner,\n           "actual Owner is the complete exact26483 source required by this application")\n',"actual Owner byte equality with independent new bridge");
edit("cold_binding.py",'        directory = cold_root / side / "native"\n','        directory = cold_root / side / "native"\n        for relative in ("source/units/owners.hepta", "native/owners.hepta"):\n            actual_path = cold_root / side / relative\n            G.need(reads.bind(actual_path, value["required_Owner"]) == actual_owner,\n                   "same full actual Owner in partition and native build for each cold")\n            owner_files["cold/" + side + "/" + relative] = G.identity(actual_owner)\n',"all four actual independent cold Owner copies");
edit("cold_binding.py",'source=FIXED_SOURCE, complete_source_admission=admitted, complete_cold_admission=original,','source=FIXED_SOURCE, Owner_source=value["required_Owner"],\n                complete_actual_Owner_files=owner_files,\n                complete_source_admission=admitted, complete_cold_admission=original,',"all five actual Owner source records persisted");
edit("cold_binding.py",oldschema,newschema,"independent current actual cold binding scope",files["cold_binding.py"].split(oldschema).length-1);
edit("check.py",'and source_binding.PARENT == value["historical_fixture_source"]','and source_binding.PARENT == value["historical_fixture_source"]\n           and source_binding.OWNER == value["required_Owner"] == source_binding_data["Owner"]',"new source admission exact Owner contract");
for(const file of ["native.py","replay.py"]){
 if(file==="native.py")edit(file,'and binding["native_application_qualified"] is False,','and binding["native_application_qualified"] is False\n           and binding["Owner_source"] == G.contract()["required_Owner"]\n           and len(binding["complete_actual_Owner_files"]) == 5,',"native execution requires complete actual new Owner binding");
 else edit(file,'    report = G.parse(reads.bind(native_root / "report.json"))\n','    G.need(binding["Owner_source"] == G.contract()["required_Owner"]\n           and len(binding["complete_actual_Owner_files"]) == 5, "same complete actual Owner contract in pure replay")\n    report = G.parse(reads.bind(native_root / "report.json"))\n',"pure preserves actual complete new Owner binding");
}
for(const file of ["run.py","stage.py"]){
 if(files[file].includes(oldns))edit(file,oldns,newns,"independent staged application namespace "+file,files[file].split(oldns).length-1);
 if(files[file].includes(oldschema))edit(file,oldschema,newschema,"independent application status schema "+file,files[file].split(oldschema).length-1);
}
for(const [oldStatus,newStatus]of [
["PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES","PASS_ALL_TWENTYTWO_SAVED6_3445_DOUBLE_COLD_NATIVE_TRAJECTORIES"],
["PASS_ACTUAL_DECLARED22_BOOL_ORDINARY57_3435_NATIVE_AND_REFERENCE","PASS_ACTUAL_DECLARED22_SAVED6_3445_NATIVE_AND_REFERENCE"],
["PASS_BOUNDED_DECLARED22_BOOL_ORDINARY57_3435_ONLY","PASS_BOUNDED_DECLARED22_SAVED6_3445_ONLY"]]){
 edit("run.py",oldStatus,newStatus,"whole actual new qualification "+oldStatus,files["run.py"].split(oldStatus).length-1);
}
return {schema:"heptatorch.saved6-prefix.complete22-admission-source-draft.v1",files,ledgers,scope:{Python_executed:false,native_executed:false,Torch_executed:false}};
};