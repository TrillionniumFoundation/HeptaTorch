function deriveAdamFactsIdentityRepair(input,U) {
"use strict";
const need=(x,m)=>{if(!x)throw Error(m);},id=U.identity;
const N="tools/current_runtime/main3777_adam_order_native_v1",A="tests/main3777_adam_order_public16_v1",W=".github/workflows/hia-main3777-adam-order-native16.yml";
const old=input.complete_original_files,files={},derivations={};
const edits=[
['    composition = composition_binding(inputs, admission, contract, plan, literal)\n','    composition = composition_binding(inputs, admission, contract, plan, literal)\n    frozen_facts_raw = inputs.read(common.relative(common.ROOT, contract["facts_path"]),\n                                  contract["repository_inputs"][contract["facts_path"]])\n    rebuilt_facts_raw = (json.dumps(decode(frozen_facts_raw), indent=2, sort_keys=True,\n                                   allow_nan=False) + "\\n").encode()\n'],
['         and literal["complete_frozen_facts"] == contract["repository_inputs"][contract["facts_path"]]\n         and literal["complete_rebuilt_facts"] == plan["complete_grouping"]["complete_facts_identity"],','         and literal["complete_frozen_facts"] == contract["repository_inputs"][contract["facts_path"]]\n         and literal["complete_frozen_facts"] == plan["complete_grouping"]["complete_facts_identity"]\n         and literal["complete_rebuilt_facts"] == identity(rebuilt_facts_raw),']
];
let raw=old[N+"/source.py"];const ledger=[];
for(const [before,after]of edits){need(raw.split(before).length===2,"exact current-only source context");const at=raw.indexOf(before),original=id(raw);raw=raw.slice(0,at)+after+raw.slice(at+before.length);ledger.push({ordinal:ledger.length,at,before,after,before_source:original,after_source:id(raw)});}
let inverse=raw;for(const e of [...ledger].reverse()){need(inverse.slice(e.at,e.at+e.after.length)===e.after,"source coordinate inverse");inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);}need(inverse===old[N+"/source.py"],"whole original source inverse");files[N+"/source.py"]=raw;
const C=JSON.parse(old[N+"/contract.json"]),D=JSON.parse(old[A+"/contract.json"]);
need(JSON.stringify(C,null,2)+"\n"===old[N+"/contract.json"]&&JSON.stringify(D,null,2)+"\n"===old[A+"/contract.json"],"complete original contract serialization");
C.local_inputs["source.py"]=id(raw);files[N+"/contract.json"]=JSON.stringify(C,null,2)+"\n";
D.native_contract=id(files[N+"/contract.json"]);D.native_producer_files[N+"/source.py"]=id(raw);D.native_producer_files[N+"/contract.json"]=id(files[N+"/contract.json"]);files[A+"/contract.json"]=JSON.stringify(D,null,2)+"\n";
let wf=old[W];const begin=wf.indexOf("          pins = "),end=wf.indexOf("\n          for ",begin);need(begin>=0&&end>begin,"exact workflow pin block");
const oldText=wf.slice(begin+17,end).split("\n").map((s,i)=>i?s.slice(10):s).join("\n"),pins=JSON.parse(oldText);
for(const path of Object.keys(files)){need(JSON.stringify(pins[path])===JSON.stringify(id(old[path])),"old full workflow pin "+path);pins[path]=id(files[path]);}
const newText=JSON.stringify(pins,null,2).split("\n").map((s,i)=>i?"          "+s:s).join("\n");wf=wf.slice(0,begin+17)+newText+wf.slice(end);
const extra=[];
for(const path of [N+"/contract.json",A+"/contract.json"]){const before=id(old[path]).sha256,after=id(files[path]).sha256,count=wf.split(before).length-1;need(count===(path===N+"/contract.json"?1:2),"exact remaining workflow contract arguments");extra.push({before,after,count});wf=wf.split(before).join(after);}
files[W]=wf;
for(const [path,next]of Object.entries(files))derivations[path]={complete_original:old[path],complete_current:next,original:id(old[path]),current:id(next),whole_original_preserved_as_inverse:true};
return {schema:"heptatorch.adam16.actual-facts-serialization-contract-repair.v1",complete_files:files,complete_source_edits:ledger,complete_whole_file_derivations:derivations,workflow_pin_count:Object.keys(pins).length,complete_workflow_pins:pins,extra_workflow_contract_hash_edits:extra,source_changes_only_current_bind:true,producer_HIA_and_published_facts_changed:false,previous_failed_run:50473945585,no_new_native_or_application_execution:true,qualification:"HOLD_PENDING_ACTUAL_REPAIRED_RUN"};
}