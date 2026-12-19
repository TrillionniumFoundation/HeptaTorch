function generateWideAdam3870PreflightWorkflow(input,identity){
"use strict";
const old=JSON.parse(input.original_workflow),manifest=JSON.parse(input.manifest_raw),before=old.jobs.source_preflight.steps,checks=[];
function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
const NS="tools/current_runtime/main3870_wide_adam_source_v1",PF="tools/current_runtime/main3870_wide_adam_preflight_v1";
const OUT="hia-main3870-wide-adam-source-preflight",PATH=".github/workflows/hia-main3870-wide-adam-source-preflight.yml";
need(before.length===9&&manifest.complete_inputs===107,"original nine steps and exact current107 inputs");
need(manifest.limits.single_report_bytes===8388608&&manifest.limits.total_report_bytes===33554432&&manifest.limits.part_bytes===900000&&manifest.limits.chunk_characters===16384&&manifest.limits.total_encoded_characters===16777216,"all original bounded export limits");
const wf=JSON.parse(input.original_workflow),step0=JSON.parse(JSON.stringify(before[0]));
wf.name="HIA current3870 wide Adam complete CPython source preflight";
wf.on.push.paths=[NS+"/**",PF+"/**",PATH];
step0.name="Checkout all exact current3870 source and original c55d parent inputs";
step0.with["sparse-checkout"]=[...Object.keys(manifest.inputs).map(n=>"/"+n),"/"+PF+"/verify.py","/"+PF+"/input-pins.json"].join("\n");
const bootstrap=JSON.parse(JSON.stringify(before[1]));
bootstrap.name="Verify exact source preflight controller and all107 complete inputs";
let script=bootstrap.run;
const expected={};expected[PF+"/verify.py"]=identity(input.verify_raw);expected[PF+"/input-pins.json"]=identity(input.manifest_raw);
const a=script.indexOf("expected = "),b=script.indexOf("\nfields=",a);
need(a>=0&&b>a,"exact original two-controller bootstrap");
script=script.slice(0,a)+"expected = "+JSON.stringify(expected)+script.slice(b);
script=script.replaceAll("MAIN3777","MAIN3870").replaceAll("tools/current_runtime/main3777_source_preflight_v1",PF).replaceAll("hia-main3777-source-preflight",OUT);
bootstrap.run=script;
const prepare={name:"Execute full six-stage composition63-unit partition and original check-only",shell:"bash",run:"set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B "+NS+"/prepare.py --producer-root \"$GITHUB_WORKSPACE\" --output \"$RUNNER_TEMP/"+OUT+"/prepared\"\n"};
function replaceStep(index){const r=JSON.parse(JSON.stringify(before[index]));r.run=r.run.replaceAll("tools/current_runtime/main3777_source_preflight_v1",PF).replaceAll("hia-main3777-source-preflight",OUT).replaceAll("MAIN3777","MAIN3870");return r;}
const after=replaceStep(5),exporter=replaceStep(6),upload=JSON.parse(JSON.stringify(before[7])),artifact=replaceStep(8);
upload.with.name="wide-adam3870-source-preflight-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}";
upload.with.path="$"+"{{ runner.temp }}/"+OUT+"/";
wf.jobs.source_preflight.steps=[step0,bootstrap,prepare,after,exporter,upload,artifact];
need(wf.jobs.source_preflight["timeout-minutes"]===30&&wf.jobs.source_preflight["runs-on"]==="ubuntu-24.04","original source runner and budget");
need(wf.permissions.contents==="read"&&wf.on.push.branches.length===1&&wf.on.push.branches[0]===manifest.branch,"original branch and read-only token");
need(upload.uses===before[7].uses&&upload.if===before[7].if&&exporter.if===before[6].if,"complete reports and failure context always retained");
need(wf.jobs.source_preflight.steps.every(s=>!("continue-on-error" in s)),"no hidden failing source step");
need(step0.with["sparse-checkout"].split("\n").length===109,"all107 source inputs plus two controllers checked out");
need(prepare.run.includes("prepare.py")&&!prepare.run.includes("--compiler")&&!prepare.run.includes("--linker"),"only source preparation CLI");
const raw=JSON.stringify(wf,null,2)+"\n";
const ledger={schema:"heptatorch.wide3870.complete-preflight-workflow-derivation.v1",complete_before:input.original_workflow,complete_after:raw,whole_forward:true,whole_inverse:true,removed_original_steps:[{ordinal:2,step:before[2]},{ordinal:3,step:before[3]},{ordinal:4,step:before[4]}],replacement_complete_prepare_step:prepare,complete_original_steps:before,complete_current_steps:wf.jobs.source_preflight.steps,reason:"prepare.py invokes the same original partition and check-only builder explicitly in one Python process; all complete outputs retained"};
need(JSON.stringify(JSON.parse(ledger.complete_before))===JSON.stringify(old)&&JSON.stringify(JSON.parse(ledger.complete_after))===JSON.stringify(wf),"whole workflow forward and inverse");
return {workflow:raw,derivation:ledger,report:{schema:"heptatorch.wide3870.source-preflight-workflow-review.v1",status:"PASS_SOURCE_WORKFLOW_INTERFACE_ONLY",checks:checks.length,complete_checks:checks,steps:7,complete_inputs:107,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}