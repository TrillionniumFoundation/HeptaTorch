function deriveCallForwarderSourceWorkflow(input,U){
"use strict";
const N=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
N(same(U.identity(input.original_workflow),{bytes:15395,sha256:"f7db34f35e3d0707e0c1dac397daf4ae4201d1acff05c1beb3db702181ffb3f1"}),"whole original seven-step workflow");
const M=JSON.parse(input.complete_input_pins),mp=U.identity(input.complete_input_pins),vp=U.identity(input.complete_verifier);
N(M.complete_inputs===207&&M.input_bytes===95828832&&M.Python_source_count===19&&Object.keys(M.inputs).length===207,"complete actual manifest population");
const S="tools/current_runtime/main3884_call_forwarders_source_v1",P="tools/current_runtime/main3884_call_forwarders_preflight_v1",F=".github/workflows/hia-main3884-call-forwarders-source-preflight.yml",T="hia-main3884-call-forwarders-source-preflight";
const old=JSON.parse(input.original_workflow),w=JSON.parse(input.original_workflow),edits=[];
function change(path,value){let p=w;for(let i=0;i<path.length-1;i++)p=p[path[i]];const key=path.at(-1),before=p[key];N(!same(before,value),"real complete workflow edit");p[key]=value;edits.push({path,before,after:value});}
change(["name"],"HIA current3908 exact call-forwarder complete CPython source preflight");
change(["on","push","paths"],[S+"/**",P+"/**",F]);
const steps=w.jobs.source_preflight.steps;N(steps.length===7,"original seven stages");
change(["jobs","source_preflight","steps",0,"name"],"Checkout exact3908 candidate and all118 unchanged3884 parent inputs");
const paths=Object.keys(M.inputs).concat([P+"/verify.py",P+"/input-pins.json"]).sort();
N(new Set(paths).size===209,"exact209 checkout files");
change(["jobs","source_preflight","steps",0,"with","sparse-checkout"],paths.map(p=>"/"+p).join("\n"));
change(["jobs","source_preflight","steps",1,"name"],"Compile and verify exact controller and all207 whole source inputs");
let run=steps[1].run;
const a=run.indexOf("expected = "),b=run.indexOf("\nfields=",a);
N(a>=0&&b>a,"complete bootstrap pin assignment");
const pins={};pins[P+"/verify.py"]=vp;pins[P+"/input-pins.json"]=mp;
run=run.slice(0,a)+"expected = "+JSON.stringify(pins)+run.slice(b);
run=run.replaceAll("COMPLETE_MAIN3884_","COMPLETE_MAIN3908_").replaceAll("tools/current_runtime/main3884_step64_preflight_v1",P).replaceAll("hia-main3884-step64-source-preflight",T);
change(["jobs","source_preflight","steps",1,"run"],run);
change(["jobs","source_preflight","steps",2,"name"],"Run unchanged3884 parent then exact3908 composition and64-unit original check-only");
change(["jobs","source_preflight","steps",2,"run"],steps[2].run.replaceAll("tools/current_runtime/main3884_step64_source_v1",S).replaceAll("hia-main3884-step64-source-preflight",T));
for(const n of [3,4])change(["jobs","source_preflight","steps",n,"run"],steps[n].run.replaceAll("tools/current_runtime/main3884_step64_preflight_v1",P).replaceAll("hia-main3884-step64-source-preflight",T));
change(["jobs","source_preflight","steps",5,"with","name"],"call-forwarder3908-source-preflight-${{ github.run_id }}-${{ github.run_attempt }}");
change(["jobs","source_preflight","steps",5,"with","path"],"${{ runner.temp }}/"+T+"/");
change(["jobs","source_preflight","steps",6,"run"],steps[6].run.replaceAll("COMPLETE_MAIN3884_","COMPLETE_MAIN3908_"));
N(same(w.permissions,old.permissions)&&w.jobs.source_preflight["timeout-minutes"]===old.jobs.source_preflight["timeout-minutes"]&&w.jobs.source_preflight["runs-on"]===old.jobs.source_preflight["runs-on"],"unchanged execution authority and budget");
N(steps[4].if===old.jobs.source_preflight.steps[4].if&&steps[5].if===old.jobs.source_preflight.steps[5].if&&steps[6].if===old.jobs.source_preflight.steps[6].if,"all original always export and archive");
N(steps[0].uses===old.jobs.source_preflight.steps[0].uses&&steps[5].uses===old.jobs.source_preflight.steps[5].uses&&steps[0].with["persist-credentials"]===false,"fixed original actions and no checkout credentials");
N([1,2,3,4].every(n=>steps[n].run.includes("ulimit -s 8192")&&steps[n].run.includes("python3.12 -I -S -B")),"all original stack and interpreter gates");
N(steps[2].run.includes("--producer-root \"$GITHUB_WORKSPACE\" --output \"$RUNNER_TEMP/"+T+"/prepared\""),"actual exact producer arguments");
N(same(M.limits,{single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216}),"all original source export limits");
const back=JSON.parse(JSON.stringify(w));
for(const e of edits.slice().reverse()){let p=back;for(let i=0;i<e.path.length-1;i++)p=p[e.path[i]];N(same(p[e.path.at(-1)],e.after),"whole forward image");p[e.path.at(-1)]=e.before;}
N(same(back,old),"complete original workflow inverse");
const raw=JSON.stringify(w,null,2)+"\n";
return {schema:"heptatorch.main3884-call-forwarders.source-workflow-derivation.v1",complete_original_workflow:input.original_workflow,complete_workflow:raw,original:U.identity(input.original_workflow),candidate:U.identity(raw),complete_edits:edits,whole_inverse:true,original_steps:7,current_steps:7,checkout_inputs:paths,manifest:mp,verifier:vp,source_script_will_execute_under_CPython:true,Python_executed:false,native_executed:false,qualification:"HOLD"};
}
