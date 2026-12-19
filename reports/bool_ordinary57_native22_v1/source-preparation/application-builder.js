function buildCombined22Application(input, identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error(m)},clone=x=>JSON.parse(JSON.stringify(x)),pretty=x=>JSON.stringify(x,null,2)+"\n";
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),fact=(a,b)=>a?.bytes===b?.bytes&&a?.sha256===b?.sha256;
const OLD_NS="tests/rankn_f32_dag22_affinity_native3434_v1",NS="tests/rankn_f32_dag22_bool_ordinary57_native3435_v1";
const OLD_GATE="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1",GATE="tools/current_runtime/bool_ordinary57_affinity_native3435_v1";
const WF=".github/workflows/hia-bool-ordinary57-affinity3435-native22.yml";
const SOURCE={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"};
const OLD_SOURCE={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
const OLD_COMMON="bec053179cea71ff5f938725b4ad8a8f00388cce8b15d1ccbe1298c2ad020a48";
const SCHEMA="heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435.";
const oldContract=JSON.parse(input.complete_parent_files["contract.json"]);
need(fact(identity(input.complete_parent_files["contract.json"]),{bytes:31553,sha256:"cc4d3ba997a5527d072e771a20a964ea8733573a0e047a60712929c5e5ba01b5"})&&fact(oldContract.source,OLD_SOURCE),"complete fixed39a original22 contract");
const files={},stages={};
for(const[name,pin]of Object.entries(oldContract.local_inputs)){
 if(Object.hasOwn(input.complete_parent_files,name)){need(fact(identity(input.complete_parent_files[name]),pin),"entire parent application file "+name);files[name]=input.complete_parent_files[name];}
 else need(input.reused_parent_files[name]&&fact(input.reused_parent_files[name].identity,pin)&&/^[0-9a-f]{40}$/.test(input.reused_parent_files[name].blob),"whole unchanged reused parent source "+name);
}
need(Object.keys(input.reused_parent_files).every(n=>["legacy-protocol-evidence.json","created-leaf-protocol-evidence.json","historical-source-provenance.json"].includes(n)),"only three immutable large source evidence files can be reused");
const provenance=JSON.parse(files["source-provenance.json"]),originalProvenance=clone(provenance);
need(provenance.schema==="heptatorch.rankn-f32-dag22-affinity3434.complete-source-provenance.v1"&&fact(provenance.source,OLD_SOURCE),"entire prior source provenance");
function transaction(name,before,after,label,at) {
 const raw=files[name];need(typeof raw==="string"&&before&&after&&before!==after,"nonempty complete source edit "+label);
 at=at===undefined?raw.indexOf(before):at;need(at>=0&&raw.slice(at,at+before.length)===before&&raw.split(before).length===2,"unique exact forward source context "+label);
 const current=raw.slice(0,at)+after+raw.slice(at+before.length);
 need(current.split(after).length===2&&current.replace(after,before)===raw&&current.slice(0,at)+before+current.slice(at+after.length)===raw,"whole global and coordinate inverse "+label);
 if(!stages[name])stages[name]={file:name,complete_original:raw,ledger:{original:identity(raw),current:identity(raw),edits:[]}};
 stages[name].ledger.edits.push({label,at,before,after,original:identity(raw),current:identity(current)});
 stages[name].ledger.current=identity(current);files[name]=current;
}
function tokenAll(name,from,to,label){
 if(from===to)return;
 need(typeof files[name]==="string"&&files[name].includes(from),"existing complete token "+name+" "+label);
 let cursor=0,index=0;
 while(true){
  const raw=files[name],at=raw.indexOf(from,cursor);if(at<0)break;
  const next=raw.slice(0,at)+to+raw.slice(at+from.length);
  let lo=raw.lastIndexOf("\n",at-1)+1,hi=raw.indexOf("\n",at+from.length);if(hi<0)hi=raw.length;else hi++;
  while(true){
   const before=raw.slice(lo,hi),after=raw.slice(lo,at)+to+raw.slice(at+from.length,hi);
   if(raw.split(before).length===2&&next.split(after).length===2){transaction(name,before,after,label+"#"+index,lo);break;}
   need(lo>0||hi<raw.length,"unique expandable source context");
   if(lo>0)lo=raw.lastIndexOf("\n",lo-2)+1;
   if(hi<raw.length){const e=raw.indexOf("\n",hi);hi=e<0?raw.length:e+1;}
  }
  cursor=at+to.length;index++;
 }
 need(index>0,"at least one exact source transaction "+label);
}
function replaceIf(name,from,to,label){if(files[name]?.includes(from))tokenAll(name,from,to,label);}
for(const name of Object.keys(files)){
 if(!name.endsWith(".py")||name==="source_binding.py")continue;
 replaceIf(name,"heptatorch.rankn-f32-dag22-affinity3434.",SCHEMA,"independent combined-source schema");
 replaceIf(name,OLD_NS,NS,"isolated unchanged22 application namespace");
 replaceIf(name,"PASS_ALL_TWENTYTWO_CURRENT3434_DOUBLE_COLD_NATIVE_TRAJECTORIES","PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES","new complete native result domain");
 replaceIf(name,"PASS_ACTUAL_DECLARED22_CURRENT3434_NATIVE_AND_REFERENCE","PASS_ACTUAL_DECLARED22_BOOL_ORDINARY57_3435_NATIVE_AND_REFERENCE","new bounded actual join domain");
 replaceIf(name,"PASS_BOUNDED_DECLARED22_CURRENT3434_ONLY","PASS_BOUNDED_DECLARED22_BOOL_ORDINARY57_3435_ONLY","independent bounded qualification domain");
 const oldDict='dict(bytes=11274792, sha256="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718")';
 const newDict='dict(bytes=11275912, sha256="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a")';
 replaceIf(name,oldDict,newDict,"entire actual combined source pin");
 replaceIf(name,'{"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}',
                 '{"bytes": 11275912, "sha256": "598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"}',"actual image and Memory source identity");
 replaceIf(name,"exact3434","exact Bool+ordinary57 3435","current execution source label");
 replaceIf(name,"whole3434 ancestry","whole Bool+ordinary57 ancestry","current whole-source ancestry label");
 replaceIf(name,"actual3434 source","actual Bool+ordinary57 source","current whole-source proof label");
 replaceIf(name,"current3434 source-binding","combined3435 source-binding","complete binding result label");
 replaceIf(name,"whole_current3434_ABI_checked_only_by_future_cold_binding","whole_combined3435_ABI_checked_only_by_future_cold_binding","no premature actual ABI claim");
}
const gateRaw=input.complete_gate_files[GATE+"/contract.json"],gateContract=JSON.parse(gateRaw);
need(fact(gateContract.candidate,SOURCE)&&gateContract.functions===3435&&gateContract.units===62&&gateContract.cold_builds===2&&gateContract.expected_application_compiler_linker_children===126&&gateContract.workflow_path===WF,"complete fixed combined gate interface and same future workflow");
for(const [name,pin]of Object.entries(gateContract.local_inputs)){
 need(typeof input.complete_gate_files[GATE+"/"+name]==="string"&&fact(identity(input.complete_gate_files[GATE+"/"+name]),pin),"every complete current gate local file "+name);
}
const api=input.gate_api;
need(typeof api.registry_schema==="string"&&typeof api.registry_status==="string"&&typeof api.cold_status==="string"
 &&input.complete_gate_files[GATE+"/run.py"].includes(JSON.stringify(api.registry_schema))
 &&input.complete_gate_files[GATE+"/run.py"].includes(JSON.stringify(api.registry_status))
 &&input.complete_gate_files[GATE+"/cold.py"].includes(JSON.stringify(api.cold_status)),"exact current gate report API from entire actual source");
tokenAll("cold_binding.py",OLD_GATE,GATE,"same combined gate namespace");
tokenAll("cold_binding.py",'contract["functions"] == 3434','contract["functions"] == 3435',"exact combined function count");
tokenAll("cold_binding.py",'original["functions"] == 3434','original["functions"] == 3435',"actual cold function census");
tokenAll("cold_binding.py","heptatorch.current3434_affinity.actual-native-build-run.v1",api.registry_schema,"same complete current gate registry");
tokenAll("cold_binding.py","PASS_COMPLETE_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY",api.registry_status,"current double-cold completion gate");
tokenAll("cold_binding.py","PASS_EXACT_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY",api.cold_status,"exact current cold producer gate");
tokenAll("check.py",OLD_GATE,GATE,"original unchanged read-only cold adapter bound to current producer");
const coldOriginal=input.complete_gate_files[GATE+"/cold.py"],oldColdEdits=JSON.parse(input.complete_parent_files["cold-reader-edits.json"]);
let cold=coldOriginal;const coldEdits=[];
for(const oldEdit of oldColdEdits.edits){
 const before=oldEdit.before,after=oldEdit.after,at=cold.indexOf(before);
 need(at>=0&&cold.split(before).length===2,"same original cold execution operation");
 const next=cold.replace(before,after);
 need(next.split(after).length===2&&next.replace(after,before)===cold&&next.slice(0,at)+before+next.slice(at+after.length)===cold,"both whole read-only cold inverse constructions");
 coldEdits.push({at,before,after,before_source:identity(cold),after_source:identity(next)});cold=next;
}
const coldLedger={original:identity(coldOriginal),current:identity(cold),edits:coldEdits,whole_global_inverse_equal:true,whole_positional_inverse_equal:true};
transaction("complete-cold-reader.py",files["complete-cold-reader.py"],cold,"complete current cold readonly source rederivation");
transaction("cold-reader-edits.json",files["cold-reader-edits.json"],pretty(coldLedger),"current whole cold derivation ledger");
need(fact(identity(input.current_binding.complete_module),input.current_binding.identities.module)&&fact(identity(input.current_binding.complete_binding),input.current_binding.identities.binding),"entire newly authored combined source binder");
const bindingData=JSON.parse(input.current_binding.complete_binding);
need(fact(bindingData.current,SOURCE)&&fact(bindingData.parent,oldContract.historical_fixture_source)&&bindingData.original_error_contract_population.unchanged_complete_bodies===47,"exact combined current/source history and47+1 contract");
files["source_binding.py"]=input.current_binding.complete_module;
files["source-binding.json"]=input.current_binding.complete_binding;
const commonPin=identity(files["common.py"]).sha256;
for(const name of Object.keys(files))if(name.endsWith(".py"))replaceIf(name,OLD_COMMON,commonPin,"complete current local common module pin");
transaction("README.md",files["README.md"],input.complete_readme,"whole separately named combined application documentation");
for(const [name,stage]of Object.entries(stages)){
 const row=provenance.whole_source_derivations.find(r=>r.file===name);
 need(row&&fact(row.ledger.current,stage.ledger.original),"current adaptation extends the complete exact prior ledger "+name);
 row.ledger.edits.push(...clone(stage.ledger.edits));row.ledger.current=stage.ledger.current;
}
provenance.schema=SCHEMA+"complete-source-provenance.v1";
provenance.source=SOURCE;
provenance.current_native_gate_publication=input.gate_publication??null;
provenance.previous_current3434_application={commit:"39a1718248241ca58634e7f2abaada5dd75f2bfc",namespace:OLD_NS,source:OLD_SOURCE,complete_contract:input.complete_parent_files["contract.json"],contract_identity:identity(input.complete_parent_files["contract.json"]),complete_local_input_pins:oldContract.local_inputs};
provenance.complete_current3434_derivation_prefixes=Object.fromEntries(originalProvenance.whole_source_derivations.map(r=>[r.file,{edits:r.ledger.edits.length,current:r.ledger.current}]));
provenance.authored_source_files={"source_binding.py":identity(files["source_binding.py"]),"source-binding.json":identity(files["source-binding.json"])};
delete provenance.current3434_source_binding_checked_in_cold_native_and_pure;
provenance.current_combined_source_binding_required_in_cold_native_and_pure=true;
provenance.original48_error_contract_population={entire_original3434_bodies:48,current_unchanged_bodies:47,approved_single_callee_change:"backward_command",complete_stage_in_binding:true,original_fixtures_and_expected_errors_unchanged:true};
provenance.current_Bool_application_qualification_transferred=false;
files["source-provenance.json"]=pretty(provenance);
const c=clone(oldContract);
c.schema=SCHEMA+"native-contract.v1";c.source=SOURCE;c.source_functions=3435;c.dedicated_namespace=NS;c.application_workflow_path=WF;
c.actual_success_status="PASS_ACTUAL_DECLARED22_BOOL_ORDINARY57_3435_NATIVE_AND_REFERENCE";c.bounded_qualification_status="PASS_BOUNDED_DECLARED22_BOOL_ORDINARY57_3435_ONLY";
c.native_gate={...clone(oldContract.native_gate),namespace:GATE,publication_commit:input.gate_publication??null,contract:identity(gateRaw),source:SOURCE,baseline_commit:gateContract.baseline_commit,upstream_commit:gateContract.upstream_commit,source_publication_commit:input.source_publication??null,whole_source_publication_commit:input.whole_source_publication??null};
for(const[k,v]of [["original_limits",gateContract.limits],["source_partition_limits",gateContract.source_partition_limits],["native_tool_timeout_seconds",gateContract.native_tool_timeout_seconds],["outer_phase_timeout_seconds",gateContract.outer_phase_timeout_seconds],["original_toolchain_phase_timeout_seconds",gateContract.original_toolchain_phase_timeout_seconds]])need(equal(oldContract.native_gate[k],v),"unchanged entire source/native resource budget "+k);
c.producer_inputs=clone(gateContract.repository_inputs);
for(const[name,pin]of Object.entries(gateContract.local_inputs))c.producer_inputs[GATE+"/"+name]=pin;
c.producer_inputs[GATE+"/contract.json"]=identity(gateRaw);
c.current_execution={...clone(c.current_execution),exact_source:SOURCE,actual_new_native_image_binding_and_all_application_gates_required:true};
c.current_source_binding={...clone(c.current_source_binding),source:SOURCE,complete_binding_data:identity(files["source-binding.json"]),complete_binding_code:identity(files["source_binding.py"]),ancestor3434:OLD_SOURCE,original3434_to_a0eb_binder_unchanged:true,complete_two_additional_stages_required:true,error_contract_bodies_unchanged:47,error_contract_body_changes:[{name:"backward_command",kind:"ONE_EXACT_ORDINARY57_CALLEE",original_fixture_and_errors_unchanged:true}]};
c.shared_cold_execution={...clone(c.shared_cold_execution),native_gate_publication:input.gate_publication??null,actual_combined_source:SOURCE};
c.scope={...clone(c.scope),current_Bool25_qualification_transferred:false,current3434_qualification_transferred:false,retained3438_not_integrated:true,ordinary57_changed_command_explicitly_bound:true};
c.known_original3434_actual_failure={run:50383691952,head:"39a1718248241ca58634e7f2abaada5dd75f2bfc",source:OLD_SOURCE,native22_application_conclusion:"FAILURE",original_evidence_and_expectations_preserved:true,new_actual_same_image_qualification_required:true};
c.local_inputs=Object.fromEntries(Object.keys(oldContract.local_inputs).map(name=>[name,Object.hasOwn(files,name)?identity(files[name]):input.reused_parent_files[name].identity]));
c.source_provenance=identity(files["source-provenance.json"]);
need(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.qualification==="HOLD"&&!c.runtime_qualified,"all future execution and qualification identities remain unset");
files["contract.json"]=pretty(c);
for(const[k]of Object.entries(oldContract.local_inputs))need(Object.hasOwn(files,k)||Object.hasOwn(input.reused_parent_files,k),"complete local output population "+k);
for(const key of ["planned_population","original69_ABI","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs"])need(equal(c[key],oldContract[key]),"every original22 mathematical/transport/reference/budget predicate "+key);
for(const name of ["fixtures.json","plan.py","fixture_lineage.py","failure.py","archive.py"])need(files[name]===input.complete_parent_files[name],"entire original unchanged file "+name);
return {namespace:NS,workflow_path:WF,files,reused_parent_files:clone(input.reused_parent_files),contract:c,complete_current_derivations:stages,complete_original_provenance:input.complete_parent_files["source-provenance.json"],complete_current_provenance:files["source-provenance.json"],complete_cold_derivation:coldLedger,source:SOURCE,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}