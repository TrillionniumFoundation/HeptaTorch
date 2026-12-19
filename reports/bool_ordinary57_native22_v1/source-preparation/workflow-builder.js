function buildCombined22Workflow(input, identity) {
"use strict";
const need=(x,m)=>{if(!x)throw Error(m)},clone=x=>JSON.parse(JSON.stringify(x)),pretty=x=>JSON.stringify(x,null,2)+"\n";
const parent=JSON.parse(input.complete_parent_workflow),w=clone(parent),s=w.jobs.native.steps;
need(pretty(parent)===input.complete_parent_workflow&&s.length===21,"entire original Bool25 workflow");
const OLD_APP="tests/bool_not25_native3435_v1",APP="tests/rankn_f32_dag22_bool_ordinary57_native3435_v1",OLD_GATE="tools/current_runtime/bool_not_affinity_native3435_v1",GATE="tools/current_runtime/bool_ordinary57_affinity_native3435_v1";
const PATH=".github/workflows/hia-bool-ordinary57-affinity3435-native22.yml",c=JSON.parse(input.application_files["contract.json"]),gc=JSON.parse(input.complete_gate_files[GATE+"/contract.json"]);
need(c.application_workflow_path===PATH&&gc.workflow_path===PATH&&JSON.stringify(c.native_gate.contract)===JSON.stringify(identity(input.complete_gate_files[GATE+"/contract.json"])),"entire new native and application contracts share one actual workflow");
const pairs=[
 [OLD_APP,APP],[OLD_GATE,GATE],
 ["BOOL3435_NOT25_ROOT","BOOL_ORDINARY57_3435_NATIVE22_ROOT"],["BOOL3435_NOT25_PRIVATE","BOOL_ORDINARY57_3435_NATIVE22_PRIVATE"],["BOOL3435_NOT25_ARTIFACT","BOOL_ORDINARY57_3435_NATIVE22_ARTIFACT"],
 ["BOOL3435_ROOT","BOOL_ORDINARY57_3435_ROOT"],["BOOL3435_ARTIFACT","BOOL_ORDINARY57_3435_ARTIFACT"],
 ["hia-bool3435-not25","hia-bool-ordinary57-3435-native22"],["hia-bool3435-native","hia-bool-ordinary57-3435-native"],
 ["bool_not25","bool_ordinary57_native22"],["bool-not25","bool-ordinary57-native22"],
 ["heptatorch.bool3435-affinity.","heptatorch.bool-ordinary57-3435-affinity."]
];
const rewriteString=x=>{for(const[a,b]of pairs)x=x.split(a).join(b);return x};
function rewrite(x){if(typeof x==="string")return rewriteString(x);if(Array.isArray(x))return x.map(rewrite);if(x&&typeof x==="object")return Object.fromEntries(Object.entries(x).map(([k,v])=>[rewriteString(k),rewrite(v)]));return x;}
w.name="Bool and ordinary57 combined3435 dual-cold build and unchanged22 actual matmul Torch qualification";
w.on={push:{branches:clone(parent.on.push.branches),paths:[APP+"/**","tools/current_runtime/bool_ordinary57_affinity3435_v1/**",GATE+"/**",PATH]},workflow_dispatch:{}};
w.concurrency={group:"hia-bool-ordinary57-affinity3435-native22-"+"$"+"{{ github.ref }}","cancel-in-progress":false};
const sparse=parent.jobs.native.steps[0].with["sparse-checkout"].split("\n").filter(p=>p!==OLD_APP&&p!==".github/workflows/hia-bool-not3435-native25.yml");
s[0].with["sparse-checkout"]=[...new Set([...sparse,...Object.keys(c.producer_inputs),APP,PATH])].join("\n");
s[0].name="Checkout exact combined3435 gate and complete unchanged22 application";
for(let i=4;i<s.length;i++)s[i]=rewrite(s[i]);
function one(raw,before,after,label){need(raw.split(before).length===2,label);return raw.replace(before,after);}
function expected(raw,pins,label){
 const m=raw.match(/^expected = .*$/m);need(m,"one entire expected source map "+label);
 return one(raw,m[0],"expected = "+JSON.stringify(pins),"whole map "+label);
}
s[4].run=expected(s[4].run,c.producer_inputs,"combined native gate");
s[4].run=s[4].run.split("PASS_COMPLETE_BOOL3435_NATIVE_RECEIVING_SOURCE_PINS").join("PASS_COMPLETE_BOOL_ORDINARY57_3435_NATIVE_RECEIVING_SOURCE_PINS");
s[4].name="Verify all complete combined source gate inputs and compile their Python";
const appPins={};
for(const[name,pin]of Object.entries(c.local_inputs))appPins[APP+"/"+name]=pin;
appPins[APP+"/contract.json"]=identity(input.application_files["contract.json"]);
appPins["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
s[5].run=expected(s[5].run,appPins,"complete original22 app");
s[5].run=s[5].run.split("PASS_COMPLETE_BOOL_NOT25_APPLICATION_RECEIVING_SOURCE_PINS").join("PASS_COMPLETE_BOOL_ORDINARY57_3435_NATIVE22_APPLICATION_RECEIVING_SOURCE_PINS");
s[5].name="Verify every complete unchanged22 application source and original custody file";
s[6].name="Stage all17 immutable reference inputs and all combined-source22 application files";
const oldCommon=parent.jobs.native.steps[7].run.match(/== (\{"bytes":[^\n]+\})/);
need(oldCommon,"complete original workflow common pin");
s[7].run=one(s[7].run,oldCommon[1],JSON.stringify(identity(input.application_files["common.py"])),"current local application common");
s[7].run=one(s[7].run,
 'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"),\n        "--output", str(root / "source-admission")]',
 'argv = [sys.executable, "-I", "-S", "-B", str(here / "check.py"), "--baseline", str(baseline),\n        "--producer-root", str(producer), "--output", str(root / "source-admission")]',
 "original22 full source-admission CLI");
s[7].run=s[7].run.split('root / "source-admission/source-admission.json"').join('root / "source-admission/report.json"');
s[7].run=s[7].run.split("PASS_COMPLETE_BOOL_NOT25_SOURCE_ONLY").join(c.source_check_status);
s[7].run=s[7].run.split("actual_bool3435_gate_and_application_share_this_workflow").join("actual_combined3435_gate_and_application_share_this_workflow");
s[7].name="Execute original22 whole source inverses and all existing source gates under original900-second supervision";
s[8].name="Compose exact Bool and ordinary57 source and check every original-budget unit";
s[12].name="Build all62 exact combined3435 units independently twice under unchanged limits";
s[13].name="Execute all22 unchanged matmul recipes on both new images and actual fixed Torch";
const oldGateHash=JSON.parse(input.complete_parent_gate_contract).candidate.sha256;
need(oldGateHash==="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72","exact Bool native gate parent");
const oldGateContractHash=identity(input.complete_parent_gate_contract).sha256,newGateContractHash=identity(input.complete_gate_files[GATE+"/contract.json"]).sha256;
s[15].run=one(s[15].run,oldGateContractHash,newGateContractHash,"same current gate archive contract pin");
s[14].name="Retain every attempted combined-source build input and real failure conclusion";
s[16].name="Upload complete independent combined3435 build evidence";
s[17].run=s[17].run.split("BOOL3435_NATIVE_ARTIFACT_IDENTITY").join("BOOL_ORDINARY57_3435_NATIVE_ARTIFACT_IDENTITY");
s[18].name="Archive all22 actual application trajectories and complete failures";
s[18].run=s[18].run.split('root/"source-admission/source-admission.json"').join('root/"source-admission/report.json"');
s[19].name="Upload complete original22 current application evidence";
s[20].name="Record official complete current22 application artifact identity";
s[20].run=s[20].run.split("BOOL3435_NOT25_APPLICATION_ARTIFACT_IDENTITY").join("BOOL_ORDINARY57_3435_NATIVE22_APPLICATION_ARTIFACT_IDENTITY");
const edits=[];
function walk(a,b,p){
 if(JSON.stringify(a)===JSON.stringify(b))return;
 if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)&&Object.keys(a).join("\0")===Object.keys(b).join("\0")){for(const k of Object.keys(a))walk(a[k],b[k],p.concat(k));return;}
 if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length){for(let i=0;i<a.length;i++)walk(a[i],b[i],p.concat(i));return;}
 edits.push({path:p,before:a,after:b});
}
walk(parent,w,[]);
function apply(obj,direction){
 const out=clone(obj),rows=direction==="forward"?edits:edits.slice().reverse();
 for(const e of rows){let x=out;for(const k of e.path.slice(0,-1))x=x[k];const key=e.path.at(-1),before=direction==="forward"?e.before:e.after,after=direction==="forward"?e.after:e.before;
 need(JSON.stringify(x[key])===JSON.stringify(before),"whole structured workflow edit precondition");x[key]=clone(after);}
 return out;
}
const content=pretty(w);
need(pretty(apply(parent,"forward"))===content&&pretty(apply(w,"inverse"))===input.complete_parent_workflow,"entire workflow forward and inverse");
need(s.length===21&&JSON.stringify(s.slice(1,4))===JSON.stringify(parent.jobs.native.steps.slice(1,4)),"all immutable original checkouts remain identical");
need(w.jobs.native["timeout-minutes"]===parent.jobs.native["timeout-minutes"]&&JSON.stringify(w.permissions)===JSON.stringify(parent.permissions),"original job budget and permissions");
need(s[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.bool_ordinary57_native22_source.outcome == 'success'"&&s[13].run.startsWith("set -euo pipefail\n"),"only same-image successful source/cold may run application and real exit is propagated");
need([14,15,16,17,18,19,20].every(i=>s[i].if==="always()"&&!s[i]["continue-on-error"]),"all original complete custody/upload steps keep actual failure semantics");
need(!Object.values(s).some(v=>v["continue-on-error"]),"no failed application status suppression");
return {path:PATH,content,complete_parent_workflow:input.complete_parent_workflow,derivation:{original:identity(input.complete_parent_workflow),current:identity(content),complete_structured_edits:edits,whole_forward:true,whole_inverse:true},complete_gate_input_pins:c.producer_inputs,complete_application_input_pins:appPins,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}