function reviewInt643439NativeGate(packet,identity){
"use strict";
const checks=[],must=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);},eq=(a,b,label)=>must(JSON.stringify(a)===JSON.stringify(b),label);
const ev=raw=>new Function("return ("+raw+");")();
const input=packet.complete_contract_assembly_inputs;
const built=ev(packet.complete_contract_assembler)(input,identity);
const byName=Object.fromEntries(packet.complete_files.map(row=>[row.path.slice(built.namespace.length+1),row.content]));
must(packet.complete_files.length===13&&Object.keys(byName).length===13,"all thirteen unique complete native receiving files");
for(const row of packet.complete_files){must(row.path.startsWith(built.namespace+"/")&&typeof row.content==="string","full namespaced file");eq(identity(row.content),{bytes:row.bytes,sha256:row.sha256},"whole file identity "+row.path);}
for(const [name,raw]of Object.entries(built.files))must(raw===byName[name],"entire contract assembly "+name);
const current=JSON.parse(byName["contract.json"]),old=JSON.parse(input.complete_original_contract),lock=JSON.parse(byName["retained-source-lock.json"]);
const moduleProofs=[];
for(const [name,d]of Object.entries(input.complete_controller_derivations)){
 must(input.complete_original_files[name]===d.complete_original&&byName[name]===d.complete_current,"whole fixed endpoints "+name);
 eq(identity(d.complete_original),d.original,"whole original module "+name);
 let f=d.complete_original;
 for(const [i,row]of d.edits.entries()){
  eq(identity(f),row.before_source,"entire forward state "+name+"/"+i);
  must(f.split(row.before).length===2&&f.indexOf(row.before)===row.at,"unique original coordinate "+name+"/"+i);
  f=f.slice(0,row.at)+row.after+f.slice(row.at+row.before.length);
  eq(identity(f),row.after_source,"entire forward result "+name+"/"+i);
 }
 must(f===d.complete_current,"complete reconstructed current module "+name);
 eq(identity(f),d.current,"complete current identity "+name);
 let a=f,b=f;
 for(const [i,row]of d.edits.slice().reverse().entries()){
  must(a.split(row.after).length===2&&b.slice(row.at,row.at+row.after.length)===row.after,"both whole inverse contexts "+name+"/"+i);
  a=a.replace(row.after,row.before);b=b.slice(0,row.at)+row.before+b.slice(row.at+row.after.length);
  eq(identity(a),row.before_source,"global inverse source "+name+"/"+i);eq(identity(b),row.before_source,"coordinate inverse source "+name+"/"+i);
 }
 must(a===b&&a===d.complete_original,"complete original recovered twice "+name);
 moduleProofs.push({name,original:d.original,current:d.current,edits:d.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});
}
must(moduleProofs.length===8&&moduleProofs.reduce((n,r)=>n+r.edits,0)===60,"eight complete modules and all sixty exact edits");
const makeEditor=ev(input.complete_editor);
for(const [name,key]of [["compose.py","complete_composer_stages"],["source.py","complete_source_stages"]]){
 const editor=makeEditor(input.complete_original_files[name],identity);
 const beforeCommon=identity(input.complete_original_files["common.py"]).sha256,afterCommon=identity(byName["common.py"]).sha256;
 for(const stage of input[key])ev(stage)(editor);
 editor.all(beforeCommon,afterCommon);
 const derived=editor.finish();
 eq(derived,input.complete_controller_derivations[name],"independent full two-stage generator and exact ledger "+name);
}
must(byName["native-build-edits.json"]===input.complete_original_files["native-build-edits.json"],"whole native image16 recording and Owner support ledger unchanged");
const rawFunctions=raw=>{
 const lines=raw.split("\n"),out={};
 for(let i=0;i<lines.length;i++){
  const m=/^def ([A-Za-z_][A-Za-z0-9_]*)\(/.exec(lines[i]);if(!m)continue;
  let j=i+1;while(j<lines.length&&(!lines[j]||/^[ \t]/.test(lines[j])))j++;
  let end=j;while(end>i&&lines[end-1]==="")end--;
  out[m[1]]=lines.slice(i,end).join("\n");i=j-1;
 }
 return out;
};
const unchanged={};
for(const name of ["common.py","native_build.py","cold.py","stage.py","run.py","archive.py","compose.py"]){
 const a=rawFunctions(input.complete_original_files[name]),b=rawFunctions(byName[name]);unchanged[name]=[];
 for(const fn of Object.keys(a))if(a[fn]===b[fn])unchanged[name].push({name:fn,...identity(a[fn])});
}
for(const [file,names]of Object.entries({"common.py":["need","identity","unique","decode","canonical","state","read","relative","save","write_new","environment","apply_edits"],"native_build.py":["main"],"cold.py":["check_native_arguments","execute"],"run.py":["command","workflow_context","main"],"archive.py":["files_below"],"compose.py":["owner_inverse","main"]})){
 const a=rawFunctions(input.complete_original_files[file]),b=rawFunctions(byName[file]);
 for(const fn of names)must(a[fn]===b[fn]&&typeof a[fn]==="string","whole original critical function "+file+":"+fn);
}
for(const key of ["base_inputs","baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","recorded_builder","functions","units","cold_builds","expected_application_compiler_linker_children","partition_prefix","rng_path","Owner_source","original_Owner_source","basis_checker_paths","original_owners_path","retained_helpers_path"])
 eq(current[key],old[key],"whole original contract bound "+key);
must(Object.keys(current.base_inputs).length===215&&Object.keys(current.repository_inputs).length===99&&Object.keys(current.local_inputs).length===12,"full215/99/12 immutable input census");
for(const [path,pin]of Object.entries(old.repository_inputs))eq(current.repository_inputs[path],pin,"entire prior repository pin preserved "+path);
for(const [name,pin]of Object.entries(old.local_inputs))eq(current.repository_inputs[current.original3439_gate_namespace+"/"+name],pin,"entire prior native module admitted "+name);
eq(current.repository_inputs[current.original3439_gate_namespace+"/contract.json"],identity(input.complete_original_contract),"complete original receiving contract included");
for(const [name,pin]of Object.entries(current.local_inputs))eq(pin,identity(byName[name]),"full current local pin "+name);
must(!Object.hasOwn(current.local_inputs,"contract.json")&&!Object.hasOwn(current.repository_inputs,packet.workflow_path),"no circular contract/workflow identity");
eq(lock.source,current.candidate,"lock candidate exact");
eq(lock.parent,current.parent,"lock parent exact");
eq(lock.Owner,current.Owner_source,"literal Owner exact");
must(lock.source_publication===packet.source_publication&&lock.source_publication==="ce82af886ec3a956a7d2eafa6ce824935bd04620","new source publication fixed");
must(current.original3439_gate_namespace==="tools/current_runtime/retained_bool_ordinary57_affinity_native3439_v1","unchanged original source module endpoint");
must(current.candidate.bytes===11299969&&current.candidate.sha256==="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"&&current.parent.bytes===11299471,"distinct current and previous image identities");
must(lock.target==="ranknmm_restore_v1_previous_argument"&&lock.unchanged_other_functions===3438&&lock.no_new_core_functions===true,"single complete Int64 body scope");
must(Object.keys(lock.complete_retained_closure).length===532&&!Object.hasOwn(lock.complete_retained_closure,lock.target)&&lock.helper_names.length===4,"all532 existing retained bodies unaffected");
eq(current.repository_inputs[current.int64_before_path],lock.target_before,"fixed target before pin");
eq(current.repository_inputs[current.int64_after_path],lock.target_after,"fixed target after pin");
const fragments={
 "source.py":[
  'parent, parent_contract = original_parent(inputs, contract)',
  'original_proof, original_binding = parent.bind(admission / "original3439", base, parent_contract)',
  'original_result = parent.admit(parent_output, base, parent_contract)',
  'parent_result["status"] == "PASS_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_SOURCE_ADMISSION_ONLY"',
  'value["Owner_source"] == contract["Owner_source"]',
  'composition["unchanged_original_functions"] == 3438',
  'composition["changed_functions"] == [lock["target"]]',
  'composition["whole_parent_global_inverse"] is True',
  'composition["whole_parent_coordinate_inverse"] is True',
  'len(composition["complete_retained_dependency_closure"]) == 532',
  'len(composition["complete_Owner_highest_ssa_slots"]) == 10',
  'composition["complete_Owner_import_ABIs"] == lock["Owner_imports"]',
  'partition["complete_source_call_sites"] == 38701',
  'partition["predicted_external_source_call_sites"] == 32129',
  'partition["actual_ELF_relocation_rows_received"] is False',
  'independent["limits"] == contract["source_partition_limits"]',
  'independent["processes"] == [] and independent["units"] == []',
  'old.check_receipt(receipt, directory)',
  'receipt["timeout_seconds"] == 1800',
  'if phase == "int64-compose":',
  'common.write_new(output / "complete-source/composed.hepta", raw)'
 ],
 "compose.py":[
  'previous["definitions"][target] == before',
  'before.split(b"\\n", 1)[0] == after.split(b"\\n", 1)[0]',
  'list(current["definitions"]) == list(previous["definitions"])',
  'current["definitions"][name] == (after if name == target else original)',
  'current["signatures"][name] == previous["signatures"][name]',
  'structure.check_function(target, current["definitions"][target])',
  'calls.check_calls(',
  'all(value <= ssa.LIMIT for value in core_slots.values())',
  'dict(sorted(reached.items())) == lock["complete_retained_closure"]',
  'owner_inverse(original_owner, owner, lock)',
  'parsed_owner["exports"] == parsed_original_owner["exports"] == ["step", "close"]',
  'owner_imports == lock["Owner_imports"] and len(owner_imports) == 20',
  'current["signatures"][name] == signature'
 ],
 "cold.py":['len(report["processes"]) == 63','row["environment"] == {"PATH": ""}','row["timeout_seconds"] == 120','check_native('],
 "archive.py":['need(len(raw) <= 1048576','need(total <= 4194304','index * 16384','complete_zlib_EOF_and_byte_roundtrip=True','with tarfile.open(bundle, "x:gz", compresslevel=1)','with tarfile.open(bundle, "r:gz")','fact["stat"] == row["physical"]','"admission/int64-composition/source-admission.json"','"admission/processes/int64-compose/"'],
 "run.py":['NORMAL = ("source", "toolchain", "linker32", "linker16", "cold")','timeout == 1800','original_toolchain_phase_timeout_seconds"] == 600','native_tool_timeout_seconds"] == 120','controller-failure.txt','earlier_failure_conclusions_changed'],
};
for(const [file,list]of Object.entries(fragments))for(const value of list)must(byName[file].includes(value),"whole current interface text "+file+" "+value);
for(const [name,raw]of Object.entries(byName))if(name.endsWith(".py")&&name!=="common.py"){
 must(raw.includes('"'+identity(byName["common.py"]).sha256+'"'),"whole pinned common import "+name);
 must(raw.includes('if _common_path.read_bytes() != _common_raw:'),"second whole common read "+name);
}
const wf=ev(packet.complete_workflow_generator)(packet.complete_original_workflow,current,byName,identity);
must(wf.complete_current===packet.complete_workflow,"whole current workflow generation");
eq(wf,packet.complete_workflow_derivation,"entire workflow forward and reverse ledger");
const j=JSON.parse(wf.complete_current),steps=j.jobs.native.steps,oldJ=JSON.parse(packet.complete_original_workflow);
must(steps.length===13&&j.jobs.native["timeout-minutes"]===360&&j.jobs.native["runs-on"]==="ubuntu-24.04","same original13 native stages and runner");
must(!Object.hasOwn(j,"env")&&!Object.hasOwn(j.jobs.native,"env"),"runner context absent at job/workflow scope");
for(const [key,value]of Object.entries(oldJ.jobs.native))if(key!=="steps")eq(j.jobs.native[key],value,"unchanged job field "+key);
for(const i of [1,2])eq(steps[i],oldJ.jobs.native.steps[i],"entire immutable tool checkout "+i);
const lines=new Set(steps[0].with["sparse-checkout"].trim().split("\n"));
for(const path of Object.keys(current.repository_inputs))must(lines.has("/"+path),"complete source checkout "+path);
must(lines.has("/"+built.namespace)&&lines.has("/"+current.workflow_path),"complete own checkout and exact workflow");
const expectedLine=steps[3].run.match(/expected = ([^\n]+)\nfields = /);
must(expectedLine!==null,"exact receiving pin block");
const expected=JSON.parse(expectedLine[1]);eq(expected,wf.complete_expected_pins,"all complete actual preflight pins");
must(Object.keys(expected).length===112,"all112 pins");
const normalizedPreflight=x=>x.replace(/expected = [^\n]+\nfields = /,"expected = WHOLE_PIN_MAP\nfields = ").replace("PASS_COMPLETE_CURRENT3439_RETAINED_INT64_AFFINITY_NATIVE_RECEIVING_SOURCE_PINS","PASS_COMPLETE_CURRENT3439_RETAINED_AFFINITY_NATIVE_RECEIVING_SOURCE_PINS");
must(normalizedPreflight(steps[3].run)===normalizedPreflight(oldJ.jobs.native.steps[3].run),"whole original strict preflight read and compile code retained");
for(let i=4;i<=10;i++){
 const env=steps[i].env;must(Object.keys(env).length===2&&env.RETAINED_INT643439_AFFINITY_ROOT==="$"+"{{ runner.temp }}/hia-retained-int643439-affinity-native"&&env.RETAINED_INT643439_AFFINITY_ARTIFACT==="$"+"{{ runner.temp }}/hia-retained-int643439-affinity-native-artifact","exact step environment "+i);
 let restored=steps[i].run.split(built.namespace).join(current.original3439_gate_namespace).split("RETAINED_INT643439_AFFINITY_ROOT").join("RETAINED3439_AFFINITY_ROOT").split("RETAINED_INT643439_AFFINITY_ARTIFACT").join("RETAINED3439_AFFINITY_ARTIFACT");
 if(i===10)restored=restored.replace(identity(byName["contract.json"]).sha256,identity(input.complete_original_contract).sha256);
 must(restored===oldJ.jobs.native.steps[i].run,"entire original command and argv preserved "+i);
 for(const key of ["if","id","shell","timeout-minutes"])eq(steps[i][key],oldJ.jobs.native.steps[i][key],"unchanged execution condition "+i+"/"+key);
}
must(steps[11].with.path==="$"+"{{ runner.temp }}/hia-retained-int643439-affinity-native-artifact/","exact uploaded directory equals writer");
for(const key of ["uses","if","id"])eq(steps[11][key],oldJ.jobs.native.steps[11][key],"whole original upload action "+key);
const phases=Object.fromEntries(["source","toolchain","linker32","linker16","cold","custody"].map((name,i)=>[name,steps[4+i].run]));
for(const [phase,run]of Object.entries(phases))must(run.includes("--phase "+phase+" "),"real phase CLI "+phase);
must(!Object.values(byName).some(x=>typeof x==="string"&&x.includes("@@D@@"))&&!packet.complete_workflow.includes("@@D@@"),"all literal dollar placeholders resolved before publication");
return {schema:"heptatorch.retained-int643439.complete-native-gate-source-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_AND_NATIVE_GATE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,namespace:built.namespace,source_publication:packet.source_publication,source:current.candidate,parent:current.parent,Owner:current.Owner_source,complete_files:packet.complete_files.map(({path,bytes,sha256})=>({path,bytes,sha256})),workflow:identity(packet.complete_workflow),complete_module_inverses:moduleProofs,whole_original_functions_preserved:unchanged,base_inputs:215,repository_inputs:99,local_inputs:12,receiving_files:13,preflight_pins:112,units:62,cold_children:126,native_limits:current.limits,source_partition_limits:current.source_partition_limits,current_source_call_prediction:current.source_call_prediction,source_composition_and_all62_emission_already_separately_executed:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
