function recoverExpWindowPinRepair47(I,U,G){
"use strict";
const checks=[],check=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);},pin=raw=>({blob_sha:G(raw),...U.identity(raw)}),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
const paths={source:"tools/current_runtime/main3908_exp_application_gate_v1/archive_windows.py",derivation:"tools/current_runtime/main3908_exp_application_gate_v1/archive-derivation.json",contract:"tools/current_runtime/main3908_exp_application_gate_v1/contract.json",workflow:".github/workflows/hia-main3908-exp-native.yml"};
const nativePin=pin(I.native_contract),old=I.window_before;
check(nativePin.blob_sha==="e997bea65fc8402b3762883f459a113c26e48d24"&&nativePin.bytes===200339&&nativePin.sha256==="16f62a27d0b7b8fc249f4d77d878660e326115ad303b8de455ca80b3cc3aeaf8","exact unchanged current native contract");
const pattern=/contract\["native_contract"\] == dict\(bytes=(\d+),\n             sha256="([a-f0-9]{64})"\)/g,matches=[...old.matchAll(pattern)];
check(matches.length===1&&matches[0][1]==="162672"&&matches[0][2].startsWith("269da236"),"one exact stale native profile predicate");
const from=matches[0][0],to=from.replace("bytes="+matches[0][1],"bytes=200339").replace(matches[0][2],nativePin.sha256),source=old.replace(from,to);
check(source===I.window_after,"restored complete fixed source equals exact single pin substitution");
check(source.replace(to,from)===old,"source complete inverse restores beforeimage");
const beforeD=JSON.parse(I.derivation_before),afterD=JSON.parse(I.derivation_after);
check(beforeD.edits.length===5&&afterD.edits.length===5,"all five original edit records retained");
function replay(D,name){
 let raw=D.complete_before;check(same(U.identity(raw),D.original),name+" original full digest");
 for(const[e,i]of D.edits.map((e,i)=>[e,i])){check(same(U.identity(raw),e.before_source),name+" before-source "+i);check(raw.slice(e.at,e.at+e.before.length)===e.before,name+" exact source coordinate "+i);raw=raw.slice(0,e.at)+e.after+raw.slice(e.at+e.before.length);check(same(U.identity(raw),e.after_source),name+" after-source "+i);}
 check(raw===D.complete_after&&same(U.identity(raw),D.current),name+" entire final afterimage");
 for(let i=D.edits.length-1;i>=0;i--){const e=D.edits[i];check(raw.slice(e.at,e.at+e.after.length)===e.after,name+" inverse coordinate "+i);raw=raw.slice(0,e.at)+e.before+raw.slice(e.at+e.after.length);}
 check(raw===D.complete_before,name+" entire inverse");
}
replay(beforeD,"before derivation");replay(afterD,"after derivation");
const expectedD=JSON.parse(I.derivation_before);
check(expectedD.edits[1].after.includes(from),"sole helper insertion owns pin predicate");
expectedD.edits[1].after=expectedD.edits[1].after.replace(from,to);
let stage=expectedD.complete_before;
for(const e of expectedD.edits){e.before_source=U.identity(stage);check(stage.slice(e.at,e.at+e.before.length)===e.before,"preserved source coordinates under same-size pin change");stage=stage.slice(0,e.at)+e.after+stage.slice(e.at+e.before.length);e.after_source=U.identity(stage);}
expectedD.complete_after=stage;expectedD.current=U.identity(stage);
check(stage===source,"rederived history ends in exact fixed source");
const derivation=JSON.stringify(expectedD,null,2)+"\n";
check(derivation===I.derivation_after,"only pin-bearing helper and complete digest cascade changed");
const expectedC=JSON.parse(I.contract_before),afterC=JSON.parse(I.contract_after);
check(same(expectedC.native_contract,nativePin)&&same(afterC.native_contract,nativePin),"both contracts already pin current native contract");
check(expectedC.local_inputs["archive_windows.py"]&&expectedC.local_inputs["archive-derivation.json"],"two exact local source identities");
expectedC.local_inputs["archive_windows.py"]=U.identity(source);
expectedC.local_inputs["archive-derivation.json"]=U.identity(derivation);
const contract=JSON.stringify(expectedC,null,2)+"\n";
check(contract===I.contract_after,"only two local input identities changed in window contract");
const replacements=[
 {from:U.identity(I.window_before).sha256,to:U.identity(source).sha256,count:3},
 {from:U.identity(I.derivation_before).sha256,to:U.identity(derivation).sha256,count:3},
 {from:U.identity(I.contract_before).sha256,to:U.identity(contract).sha256,count:6}
];
let workflow=I.workflow_before;
for(const r of replacements){check(workflow.split(r.from).length-1===r.count,"exact workflow old pin occurrences "+r.from);check(workflow.split(r.to).length===1,"new workflow pin absent before substitution "+r.to);workflow=workflow.split(r.from).join(r.to);}
let inverse=workflow;for(const r of [...replacements].reverse())inverse=inverse.split(r.to).join(r.from);
check(inverse===I.workflow_before,"workflow complete inverse preserves every other byte");
check(workflow.includes('if: "false"')&&workflow.includes('needs: "source_controls"'),"native disabled job retained behind source controls");
const files={[paths.source]:source,[paths.derivation]:derivation,[paths.contract]:contract,[paths.workflow]:workflow};
const expected=[
 {path:paths.source,blob_sha:"02e36911653a7876a0529a585134f80428b583a7",bytes:34201,sha256:"3e1142ac3e714367f89ae40d8694d97cf9254f2cfa8614922411c1840ccb7458",before:pin(I.window_before)},
 {path:paths.derivation,blob_sha:"48048ac4de46415b34616417412bf81f227543ed",bytes:74559,sha256:"0431399a9d2e3c2e0d94e05bfa22cfe5fa7a403ad2c7eee61b4780aa85db4046",before:pin(I.derivation_before)},
 {path:paths.contract,blob_sha:"b2adfec23cab8f6881b498d5440d908193a1541c",bytes:51646,sha256:"5d16834899209678835ba0e3f27189a704a98972729319e5dc7fb3ed9346d9c7",before:pin(I.contract_before)},
 {path:paths.workflow,blob_sha:"8c15e6c28eb3f1383ec5f98fdae143419f90f1ad",bytes:348419,sha256:"668ba6e4dd0b3223cbe5db36aa4e0d049ee346ce21ab575e3d9d576c86a57c73",before:pin(I.workflow_before)}
];
for(const p of expected){const got=pin(files[p.path]);check(got.blob_sha===p.blob_sha&&same(got,p),"entire candidate identity "+p.path);}
return{files,report:{schema:"heptatorch.Root.Exp-window-pin-repair-after-runtime-loss.v1",status:"PASS_EXACT_FOUR_CANDIDATES_RECONSTRUCTED",checks,check_count:checks.length,complete_production_rows:expected,complete_source_edit:{before:from,after:to},workflow_replacements:replacements,original_five_edit_history_preserved:true,all_limits_and_numerical_predicates_unchanged:true,complete_original_window_controls:pin(I.source_controls),complete_native_contract:nativePin,original_failure:{run:50671272712,job:156355648937,head:"d1bf1b0b69b05c4706596e8edb8f8c5ed7adcd3a",failed_step:"Run all32 unchanged real bounded window SOURCE controls"},prior_in_memory_control_capture_lost:true,old_runtime_scope_restarted:false,actual_CPython_controls_executed:false,native_executed:false,Torch_executed:false,original_failed_run_reclassified:false}};
}