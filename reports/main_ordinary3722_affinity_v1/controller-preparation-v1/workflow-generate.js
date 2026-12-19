function buildMain3722NativeWorkflow(originalWorkflowRaw,originalContractRaw,contractRaw,localFiles,identity){
"use strict";
const need=(x,m)=>{if(!x)throw Error("main3722 native workflow: "+m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const original=JSON.parse(originalWorkflowRaw),oldContract=JSON.parse(originalContractRaw),contract=JSON.parse(contractRaw);
const oldNamespace="tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1",namespace="tools/current_runtime/main_ordinary3722_affinity_native_v1";
const workflowPath=".github/workflows/hia-main-ordinary3722-affinity-native.yml";
need(contract.schema==="heptatorch.main_ordinary3722_affinity.complete-native-build-contract.v1"
 &&contract.functions===3722&&contract.candidate.bytes===11977298
 &&contract.candidate.sha256==="ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"
 &&Number.isInteger(contract.units)&&contract.units>=3&&contract.units<=64
 &&contract.cold_builds===2&&contract.expected_application_compiler_linker_children===2*(contract.units+1)
 &&contract.workflow_path===workflowPath,"complete exact source and legally bounded frozen plan");
need(contract.source_call_prediction.external_calls<32768
 &&contract.source_call_prediction.linker_original_relocation_limit===32768
 &&contract.source_call_prediction.actual_ELF_rows_received===false,"strict original source relocation prediction gate");
for(const key of ["base_inputs","baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"])
 need(same(contract[key],oldContract[key]),"complete original build contract field "+key);
need(same(contract.Owner_source,contract.original_Owner_source)
 &&contract.Owner_source.bytes===19708
 &&contract.Owner_source.sha256==="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e","entire original Owner retained");
need(original.jobs.native.steps.length===13,"complete original thirteen-step workflow");
const pin=identity(contractRaw),expected={};
for(const [path,id]of Object.entries(contract.repository_inputs))expected[path]=id;
for(const [name,id]of Object.entries(contract.local_inputs)){
 need(Object.hasOwn(localFiles,name)&&same(identity(localFiles[name]),id),"entire current local source "+name);
 const path=namespace+"/"+name;need(!Object.hasOwn(expected,path),"unique source inventory path");expected[path]=id;
}
expected[namespace+"/contract.json"]=pin;
const sorted=Object.fromEntries(Object.keys(expected).sort().map(p=>[p,expected[p]]));
for(const [path,id]of Object.entries(sorted))need(typeof path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(path)&&!path.split("/").includes("..")&&Number.isSafeInteger(id.bytes)&&id.bytes>=0&&/^[a-f0-9]{64}$/.test(id.sha256),"exact canonical source inventory");
let workflow=JSON.parse(originalWorkflowRaw);
const replacements=[
[oldNamespace,namespace],
["RETAINED_INT643439_AFFINITY_","MAIN_ORDINARY3722_AFFINITY_"],
["hia-retained-int643439-affinity-native","hia-main-ordinary3722-affinity-native"]
];
function strings(x){if(typeof x==="string"){let s=x;for(const [a,b]of replacements)s=s.split(a).join(b);return s;}if(Array.isArray(x))return x.map(strings);if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).map(([k,v])=>[strings(k),strings(v)]));return x;}
workflow=strings(workflow);workflow.name="Build exact main3722 ordinary HIA and original Owner twice";
workflow.on.push={branches:["hia/continuation-20261215"],paths:[namespace+"/**",contract.partitioner_path.slice(0,contract.partitioner_path.lastIndexOf("/"))+"/**",workflowPath]};
const steps=workflow.jobs.native.steps,oldSteps=original.jobs.native.steps;
steps[0].name="Checkout exact main3722 composition, original Owner and complete fixed native inputs";
steps[0].with["sparse-checkout"]=[...new Set([...Object.keys(sorted),workflowPath])].sort().map(p=>"/"+p).join("\n")+"\n";
const before=oldSteps[3].run,m=/^expected = (\{[^\n]*\})\n/m.exec(before);
need(m,"entire original preflight inventory is one exact JSON object");
JSON.parse(m[1]);
const newTable="expected = "+JSON.stringify(sorted)+"\n";
let preflight=before.replace(m[0],newTable);
const oldStatus="PASS_COMPLETE_CURRENT3439_RETAINED_INT64_AFFINITY_NATIVE_RECEIVING_SOURCE_PINS",newStatus="PASS_COMPLETE_MAIN3722_ORDINARY_NATIVE_RECEIVING_SOURCE_PINS";
need(preflight.split(oldStatus).length===2,"exact original preflight status marker");
preflight=preflight.replace(oldStatus,newStatus);
need(preflight.replace(newTable,m[0]).replace(newStatus,oldStatus)===before,"entire original preflight logic preserved outside complete inventory and status");
steps[3].name="Verify all"+Object.keys(sorted).length+" complete receiving source pins and compile every Python module";steps[3].run=preflight;
steps[4].name="Recompose all32 main source stages and run full original source and module checks";
steps[8].name="Build exact main3722 twice with all"+contract.units+" complete native units and original predicates";
steps[11].name="Upload every complete main3722 native build byte with original modes";
const oldPin=identity(originalContractRaw).sha256;
need(steps[10].run.split(oldPin).length===2,"whole old archive contract pin");
steps[10].run=steps[10].run.replace(oldPin,pin.sha256);
const oldArtifactStatus="CURRENT3439_RETAINED_INT64_AFFINITY_NATIVE_ARTIFACT_IDENTITY",newArtifactStatus="MAIN3722_ORDINARY_AFFINITY_NATIVE_ARTIFACT_IDENTITY";
need(steps[12].run.split(oldArtifactStatus).length===2,"exact artifact metadata marker");steps[12].run=steps[12].run.replace(oldArtifactStatus,newArtifactStatus);
need(same(steps[1],oldSteps[1])&&same(steps[2],oldSteps[2]),"both whole original immutable toolchain checkouts unchanged");
need(same(workflow.permissions,original.permissions)&&workflow.concurrency["cancel-in-progress"]===false
 &&workflow.jobs.native["runs-on"]===original.jobs.native["runs-on"]
 &&workflow.jobs.native["timeout-minutes"]===original.jobs.native["timeout-minutes"],"preserve native workflow envelope");
need(workflow.jobs.native["timeout-minutes"]===360,"original complete native workflow timeout");
for(const i of [4,5,6,7,8,9,10])need(steps[i].run.includes("ulimit -s 8192")&&steps[i].run.includes("python3.12 -I -S -B"),"original stack and Python environment flags "+i);
for(const i of [9,10,11,12])need(steps[i].if==="always()","original failed-attempt custody and artifact capture "+i);
need(steps[11].uses===oldSteps[11].uses&&steps[11].with["if-no-files-found"]==="error"
 &&steps[11].with["include-hidden-files"]===true
 &&steps[11].with["retention-days"]===30
 &&steps[11].with["compression-level"]===6,"complete original artifact policy");
const raw=JSON.stringify(workflow,null,2)+"\n";
return{path:workflowPath,source:raw,identity:identity(raw),complete_contract:pin,
 complete_preflight_pins:sorted,complete_step_changes:steps.map((s,i)=>({ordinal:i,original:oldSteps[i],current:s})),
 complete_original_toolchain_checkouts_equal:true,complete_original_preflight_body_preserved:true,
 original_native_limits_and_tools_unchanged:true,original_stack_and_phase_budgets_unchanged:true,
 Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 actual_workflow_dispatched:false,qualification:"HOLD"};
}
