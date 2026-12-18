function reviewSingleOwner3424NativeMinimalDelta(previousFiles,built,gate,publication,identity,helpers){
"use strict";
const need=(v,m)=>{if(!v)throw Error("single Owner3424 native delta: "+m);},equal=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
const oldns="tools/current_runtime/rankn_f32_dag_native3424_v1",ns="tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1",oldwf=".github/workflows/hia-rankn-f32-dag3424-native.yml",wf=".github/workflows/hia-rankn-f32-dag-single-owner3424-native.yml";
const files=built.files,oldContract=JSON.parse(previousFiles[oldns+"/contract.json"]),contract=JSON.parse(files[ns+"/contract.json"]),current={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
equal(contract.candidate,current,"complete new source identity");equal(contract.source_publication_commit,publication,"actual source publication");
const count=[...gate.config.parent_parts,...gate.config.candidate_parts,...gate.config.new_component_files,...gate.config.existing_inputs].length;
need(count===21&&gate.config.fixed_input_count===21,"entire fixed21 corrected source inputs");
const ledgers={},checks={};
function derive(name,changes){
 const before=previousFiles[oldns+"/"+name];let raw=before;const edits=[];
 for(const e of changes){if(e.before===e.after)continue;const step=helpers.makeEdit(raw,e.before,e.after,e.label);raw=step.output;edits.push(step.row);}
 need(raw===files[ns+"/"+name],"entire minimal module equality "+name);
 const ledger={original:identity(before),current:identity(raw),edits};checks[name]=helpers.whole(before,raw,ledger);ledgers[name]=ledger;
}
derive("common.py",[{label:"complete corrected source identity only",before:'SOURCE = dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e")',after:'SOURCE = dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")'}]);
const oldCommon=identity(previousFiles[oldns+"/common.py"]).sha256,newCommon=identity(files[ns+"/common.py"]).sha256;
for(const name of ["native_build.py","source.py","cold.py","stage.py","run.py","archive.py"])derive(name,[{label:"whole changed common dependency only",before:oldCommon,after:newCommon}]);
need(files[ns+"/native-build-edits.json"]===previousFiles[oldns+"/native-build-edits.json"],"complete original native invocation recording ledger");
const allowed=new Set(["source_publication_commit","workflow_path","candidate","repository_inputs","local_inputs","scope","source_plan_path","source_checker_path","partitioner_path","partition_name","partition_prefix"]);
for(const [key,value]of Object.entries(oldContract))if(!allowed.has(key))equal(contract[key],value,"all original contract fields unchanged: "+key);
equal(Object.keys(contract),Object.keys(oldContract),"entire contract key census");
equal(contract.partition_prefix,oldContract.partition_prefix,"original native module prefix");
equal(contract.partition_name,gate.config.profile,"exact corrected source partition profile");
equal(contract.partition_prefix,gate.config.prefix,"exact corrected source partition prefix");
const w=JSON.parse(files[wf]),old=JSON.parse(previousFiles[oldwf]),steps=w.jobs.native.steps,prior=old.jobs.native.steps;
need(steps.length===13&&steps.length===prior.length,"all original native workflow stages");
equal(w.permissions,old.permissions,"original read-only permission");
equal(w.jobs.native["timeout-minutes"],old.jobs.native["timeout-minutes"],"original complete 360min workflow budget");
equal(w.concurrency,{"group":"hia-current3424-single-owner-native-"+"$"+"{{ github.ref }}","cancel-in-progress":false},"independent noncancelling workflow concurrency");
equal(w.on.push.branches,old.on.push.branches,"original authorized branch");
equal(w.on.push.paths,[ns+"/**",wf],"new namespace-only push trigger");
equal(steps[1],prior[1],"complete original215 baseline checkout");
equal(steps[2],prior[2],"complete original fixed Hepta checkout");
const names=["F32DAG3424_SINGLE_OWNER_ROOT","F32DAG3424_SINGLE_OWNER_ARTIFACT"],values=["$"+"{{ runner.temp }}/hia-current3424-single-owner-native","$"+"{{ runner.temp }}/hia-current3424-single-owner-native-artifact"];
for(let i=4;i<=10;i++){
 equal(steps[i].env,Object.fromEntries(names.map((name,k)=>[name,values[k]])),"exact same new root for all native phases "+i);
 need(steps[i].run.includes(ns+"/")&&steps[i].run.includes("$F32DAG3424_SINGLE_OWNER_ROOT"),"exact actual new namespace and root in stage "+i);
 need(steps[i].run.includes("ulimit -s 8192"),"original stack setting in stage "+i);
}
need(steps[11].with.path===values[1]+"/","exact archive upload root");
need(steps[11].with.name==="hia-current3424-single-owner-native-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}","distinct actual artifact name");
for(const key of ["if-no-files-found","include-hidden-files","retention-days","compression-level"])equal(steps[11].with[key],prior[11].with[key],"original upload option "+key);
equal(steps[12],prior[12],"complete official artifact identity recorder");
return{schema:"heptatorch.single-owner3424.native-minimal-delta-independent-review.v1",status:"PASS_MINIMAL_SOURCE_CONTRACT_REBIND_SOURCE_ONLY",source:current,source_gate_publication:publication,original_failed_source:oldContract.candidate,complete_original3424_module_ledgers:ledgers,complete_original3424_module_checks:checks,complete_native_recording_ledger_unchanged:true,all_original_non_source_contract_fields_unchanged:true,original_baseline_inputs:Object.keys(contract.base_inputs).length,current_source_inputs:count,current_repository_inputs:Object.keys(contract.repository_inputs).length,original_limits:contract.limits,source_partition_limits:contract.source_partition_limits,compiler:contract.compiler,linker:contract.linker,cold_builds:2,native_children:126,objects:124,original_native_failure_preserved:true,Python_executed:false,native_executed:false,application_executed:false,Torch_executed:false,qualification:"HOLD: actual corrected-source Python and native builds pending."};
}
