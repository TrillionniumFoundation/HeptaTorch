function makeMain3777QualifiedStreamedWorkflow(originalWorkflow, contract, contractRaw, identity, editWhole) {
"use strict";
const oldPin={bytes:12551,sha256:"fa6c8b1af94cfb92197aadde3526e6b7028237872e1f498972d5958a647650b6"};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
if(!same(identity(originalWorkflow),oldPin))throw Error("whole original published finite-gate workflow");
if(contract.native_execution_enabled!==true||!contract.qualified_streamed_linker
 ||!same(contract.linker,contract.qualified_streamed_linker.native)||!contract.recorded_builder
 ||contract.functions!==3777||contract.units!==63||contract.expected_application_compiler_linker_children!==128
 ||contract.current_fresh_linker_native_children!==8||contract.job_timeout_minutes!==360
 ||contract.native_tool_timeout_seconds!==120||contract.outer_phase_timeout_seconds!==1800
 ||contract.original_toolchain_phase_timeout_seconds!==600)throw Error("HOLD until actual qualified identity and every original budget is fixed");
if(!same(JSON.parse(contractRaw),contract))throw Error("whole activated contract text");
const blocks=originalWorkflow.split("      -\n");
if(blocks.length!==16)throw Error("exact original fifteen steps");
const ns=contract.namespace,wf=contract.workflow_path,oldNS="tools/current_runtime/linker_image16_object_stream_native_v1";
const headerChanges=[
 {before:'name: "HIA image16 object-streamed linker finite native gate"',after:'name: "HIA main3777 qualified streamed-linker complete double-cold build"'},
 {before:'      - "tools/current_runtime/linker_image16_object_stream_native_v1/**"\n      - "tools/current_runtime/linker_image16_object_stream_v1/**"\n      - ".github/workflows/hia-linker-image16-object-stream-native.yml"',after:'      - "'+ns+'/**"\n      - "'+contract.source_namespace+'/**"\n      - "'+wf+'"'}
];
const header=editWhole(blocks[0],headerChanges,identity);
const pins={};
for(const [name,pin]of Object.entries(contract.repository_inputs))pins[name]=pin;
for(const [name,pin]of Object.entries(contract.local_inputs)) {
 const path=ns+"/"+name;if(pins[path]&&!same(pins[path],pin))throw Error("conflicting exact whole pin");pins[path]=pin;
}
pins[ns+"/contract.json"]=identity(contractRaw);
const parents=[...new Set(Object.keys(pins).map(p=>p.slice(0,p.lastIndexOf("/"))).concat([".github/workflows"]))].sort();
const sparse=parents.filter(p=>!parents.some(q=>q!==p&&p.startsWith(q+"/")));
const oldSparse=blocks[1].slice(blocks[1].indexOf("          sparse-checkout: |"));
const checkout=editWhole(blocks[1],[
 {before:'name: "Check out exact streamed-linker production source"',after:'name: "Check out exact main3777 source, historical qualification and complete controller"'},
 {before:oldSparse,after:"          sparse-checkout: |\n"+sparse.map(p=>"            "+p+"\n").join("")}
],identity);
const root='"$RUNNER_TEMP/hia-main3777-qualified-streamed"';
const command=phase=>'python3.12 -I -S -B '+ns+'/run.py --phase '+phase+' --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root '+root;
const oldPinsStart=blocks[4].indexOf("          pins = ");
const oldPinsEnd=blocks[4].indexOf("          for name, pin in pins.items():");
if(oldPinsStart<0||oldPinsEnd<=oldPinsStart)throw Error("complete original workflow pin preflight");
const pinLiteral=JSON.stringify(Object.fromEntries(Object.entries(pins).sort(([a],[b])=>a.localeCompare(b))),null,2);
const newPins="          pins = "+pinLiteral.split("\n").join("\n          ")+"\n";
const oldSourceCommand=blocks[4].split("\n").find(x=>x.includes(oldNS+"/run.py --phase source"));
const preflight=editWhole(blocks[4],[
 {before:'name: "Admit complete code, original budgets and all18 compiler inputs"',after:'name: "Admit every main3777 body, all63 modules, exact21-import Owner and complete source checks"'},
 {before:blocks[4].slice(oldPinsStart,oldPinsEnd),after:newPins},
 {before:"'PASS_COMPLETE_STREAMED_LINKER_PRODUCTION_PINS'",after:"'PASS_COMPLETE_MAIN3777_STREAMED_LINKER_PRODUCTION_PINS'"},
 {before:oldSourceCommand,after:"          "+command("source")}
],identity);
function step(title,id,phase,always=false){
 return '        name: "'+title+'"\n'+(always?'        if: "always()"\n':"")
 +'        id: "'+id+'"\n        run: |\n          set -euo pipefail\n          '+command(phase)+"\n";
}
const phaseSteps=[
 step("Bind complete actual historical linker evidence and admit current streamed source","linker_source","linker-source"),
 step("Rebuild the original compiler and complete fixed toolchain once","toolchain","toolchain"),
 step("Cold-build qualified streamed linker A with all four original children","streamed_a","streamed-a"),
 step("Independently cold-build qualified streamed linker B with all four original children","streamed_b","streamed-b"),
 step("Require both fresh tools to equal the actual qualified image and every whole product","linker_bind","linker-bind"),
 step("Compile and link both complete63-object main3777 images with all128 original child receipts","cold","cold")
];
const custody=step("Preserve every original attempted tool input without changing failures","custody","custody",true);
const archive='        name: "Archive every complete attempted byte and export bounded whole report parts"\n'
 +'        if: "always()"\n        id: "archive"\n        run: |\n          set -euo pipefail\n'
 +'          python3.12 -I -S -B '+ns+'/archive.py --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --root '+root
 +' --output "$RUNNER_TEMP/hia-main3777-qualified-streamed-artifact" --contract-sha256 '+identity(contractRaw).sha256+"\n";
const upload=editWhole(blocks[13],[
 {before:'name: "Upload complete streamed-linker native evidence"',after:'name: "Upload complete main3777 streamed-linker native evidence"'},
 {before:'          name: "hia-linker-object-stream-',after:'          name: "hia-main3777-qualified-streamed-'},
 {before:'hia-linker-object-stream-artifact/',after:'hia-main3777-qualified-streamed-artifact/'}
],identity);
const retry=editWhole(blocks[14],[
 {before:'          name: "hia-linker-object-stream-',after:'          name: "hia-main3777-qualified-streamed-'},
 {before:'hia-linker-object-stream-artifact/',after:'hia-main3777-qualified-streamed-artifact/'}
],identity);
const finalized=editWhole(blocks[15],[
 {before:'COMPLETE_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED',after:'COMPLETE_MAIN3777_STREAMED_LINKER_EVIDENCE_UPLOAD_FINALIZED'}
],identity);
const steps=[checkout.complete_current,blocks[2],blocks[3],preflight.complete_current,...phaseSteps,
 custody,archive,upload.complete_current,retry.complete_current,finalized.complete_current];
if(steps.length!==15)throw Error("one exact source/build-only fifteen-step workflow");
const raw=header.complete_current+steps.map(s=>"      -\n"+s).join("");
if(raw.includes("        env:\n          ROOT:")||/^    env:\r?$/m.test(raw))throw Error("no job-level runner context");
if(!raw.includes('timeout-minutes: 360')||!raw.includes('permissions:\n  contents: "read"')||raw.includes('--phase behavior'))throw Error("unchanged resource limits, read-only permissions and no finite-gate rerun");
return {workflow_path:wf,workflow:raw,identity:identity(raw),
 complete_original_workflow:originalWorkflow,
 whole_preserved_baseline_checkout:blocks[2],whole_preserved_upstream_checkout:blocks[3],
 complete_source_derivations:{header,checkout,preflight,upload,retry,finalized},
 complete_new_phase_steps:phaseSteps,complete_new_custody_step:custody,complete_new_archive_step:archive,
 full_preflight_pins:pins,preflight_files:Object.keys(pins).length,
 steps:15,planned_runtime_children:128,planned_fresh_linker_children:8,
 runtime_modules_per_cold:63,planned_independent_objects:126,
 current_finite_linker_behavior_rerun:false,application_executed:false,Torch_executed:false,
 workflow_dispatched_by_generation:false};
}