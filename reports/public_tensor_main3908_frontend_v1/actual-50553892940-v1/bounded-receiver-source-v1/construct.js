function buildTensor3908BoundedReceiver(input,U){
"use strict";const checks=[];function need(v,label){if(!v)throw Error("Tensor3908 bounded receiver construction: "+label);checks.push(label);}
const run=JSON.parse(input.run),jobs=JSON.parse(input.jobs),artifacts=JSON.parse(input.artifacts);
need(run.id===50553892940&&run.run_attempt===1&&run.head_sha==="18d3f862fffa30d527e15cb7be60b1829e816460"&&run.workflow_id===460857647&&run.path===".github/workflows/hia-public-tensor-main3908-frontend.yml"&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","whole fixed successful original run");
need(jobs.total_count===1&&jobs.jobs.length===1,"whole single original job");const job=jobs.jobs[0];
need(job.id===155988895868&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.status==="completed"&&job.conclusion==="success"&&job.steps.length===55,"whole actual completed original job");
need(job.steps.every(s=>s.status==="completed"&&s.conclusion===([42,46].includes(s.number)?"skipped":"success")),"all original steps and exact unused retries");
const expectedArtifacts=[{id:17337316089,name:"hia-public-tensor-main3908-native-50553892940-1",bytes:142128634,sha256:"95691a3ce586e93ae04c585771240cdfeafc0d01176c7ef2217ab437dfb461bc"},{id:17337097402,name:"hia-public-dtype-frontend-50553892940-1",bytes:1634123692,sha256:"46eba6e4270199d3201589461d6bbf712f57a5057157bddd3a23e01f9a3c1c59"}];
need(artifacts.total_count===2&&artifacts.artifacts.length===2,"whole two original artifacts");for(const [i,e]of expectedArtifacts.entries()){const a=artifacts.artifacts[i];need(a.id===e.id&&a.name===e.name&&a.size_in_bytes===e.bytes&&a.digest==="sha256:"+e.sha256&&a.expired===false&&a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha,"complete actual artifact "+e.name);}
const archive=JSON.parse(input.archive_summary);need(archive.status==="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK"&&archive.archive_sha256==="9c8442a0a181200caf1cad346aea73e17d2633510296bb6c21236977b326000a"&&archive.members===44386&&archive.full_payload_bytes===4159221547&&archive.qualification==="transport-only","complete original archive stdout");
const front=JSON.parse(input.frontend_contract),parent=JSON.parse(input.parent_contract);
need(U.identity(input.frontend_contract).bytes===17509&&U.identity(input.frontend_contract).sha256==="585d5a5c3256551b3480a5d3c74f19acaa63657186eebe2e76b6e906ed49165a","whole actual frontend contract");
need(U.identity(input.original_workflow).bytes===103502&&U.identity(input.original_workflow).sha256==="a9b913c80bd83427ab8e3302db392f9b053820bbed15e335f42c6d7f8c4f1366","whole actual frontend workflow");
const expectedSources={
"receive.py":{bytes:17530,sha256:"c2515c7361b859ac3dea4ab10412fc601010abe6c33294ef17b4a93be2ae4c51"},
"disk_zip.py":{bytes:18488,sha256:"7c6c46734f66e5a6159cf0f01a0d165cc2766c95c93adafa5bfc3d9f3e613eee"},
"check.py":{bytes:10342,sha256:"8fefdad62a08ee920ffc303b911bb3b0d83faa32b6635e91c71c15f56c83c09e"},
"original_controller.py":{bytes:44356,sha256:"08f4b831f63da8273513e3724547c096ae7e26ca3600be352ec8d3556f60b171"},
"original_download.py":{bytes:51045,sha256:"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"},
"original_zip.py":{bytes:37225,sha256:"8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"}};
for(const [name,pin]of Object.entries(expectedSources)){const actual=U.identity(input.sources[name]);need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"complete selected receiver source "+name);}

const base="runner-temp/hia-public-tensor-main3908-frontend";
const prefixes=[base+"/","runner-temp/hia-public-tensor-main3908-native-launcher/"];
const exact=["runner-temp/hia-public-dtype-frontend/qualification.json","runner-temp/hia-public-tensor-main3908-native/public-cli.json"];
const required=[base+"/source.json",base+"/installation/installation.json",base+"/qualification.json",base+"/application/report.json",...exact];
for(const side of ["a","b"])required.push(base+"/application/"+side+"/actual/report.json",...["owner.json","owner.json.request.json","stdout.raw","stderr.raw"].map(n=>base+"/application/"+side+"/process/"+n));
const sourcePins={};for(const [name,pin]of Object.entries(front.production_files))sourcePins["workspace/.tensor-source/"+name]=pin;
sourcePins["workspace/.tensor-source/tools/public_tensor_main3908_frontend_v1/contract.json"]=U.identity(input.frontend_contract);
sourcePins["workspace/.tensor-source/.github/workflows/hia-public-tensor-main3908-frontend.yml"]=U.identity(input.original_workflow);
sourcePins["workspace/tools/archive_evidence.py"]={bytes:10190,sha256:"5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"};
need(Object.keys(sourcePins).length===23,"all20 source files plus full contract workflow and archive writer");
const contract={schema:"heptatorch.public.tensor3908-original-receive.v1",repository:parent.repository,
original:{run_id:run.id,job_id:job.id,head:run.head_sha,attempt:1,workflow_id:run.workflow_id,path:run.path,event:run.event,run_status:run.status,run_conclusion:run.conclusion,failure_steps:[],complete_steps:job.steps.map(s=>Object.fromEntries(["number","name","status","conclusion"].map(k=>[k,s[k]]))),complete_original_artifact_ids:artifacts.artifacts.map(a=>a.id)},
artifact_id:17337097402,artifact_name:expectedArtifacts[1].name,zip:{bytes:1634123692,sha256:expectedArtifacts[1].sha256},
ZIP_members:parent.ZIP_members,tar_sha256:archive.archive_sha256,members:archive.members,original_regular_payload_bytes:archive.full_payload_bytes,source_roots:parent.source_roots,source_pins:sourcePins,required_suffixes:[],selected_prefixes:prefixes,selected_exact_paths:exact,required_members:required,
limits:{...parent.limits,whole_ZIP_bytes:1634123692},
memory_limits:{process_address_space_bytes:536870912,maximum_compressed_block_bytes:1048576,maximum_expanded_block_bytes:1048576,original_ZIP_memory_mapped:false,original_ZIP_whole_buffer:false},
diagnostic_scope:"Every original ordinary Tensor frontend report and every dynamic journal, binary request/response stream, Owner snapshot and observation under its complete subtree; complete launcher records and dtype prerequisite report. No archived code execution.",
original_owner_predicate_changed:false,original_failure_reclassified:false,actual_archive_stdout:archive,complete_archive_stdout_identity:U.identity(input.archive_summary),original_terminal_job_log_identity:{bytes:1524912,sha256:"3fa1cf05e955324d0431b703ddcb3beade3ab83f2cb0efa76b03cbbcf073f22a"},original_source:front.source,original_native:front.native,original_Owner:front.Owner,
expected_application_scope:{math_cases_per_side:8,sides:["a","b"],native_sessions_per_side:3,owned_observer_processes:2,host_rejections_per_side:11,native_refusals_per_side:1,public_opcodes:[1,2,13,39,41],rank_maximum:4,requires_grad:false},
actual_selected_population:null,actual_selected_bytes:null,actual_encoded_bytes:null,
output_qualification:"BYTES_ONLY",actual_original_archive_bytes_received_here:false,actual_Python_executed_here:false,public_tensor_qualified:false,canonical_default_changed:false,global_coverage_counts_changed:false};
for(const key of Object.keys(parent.limits))if(key!=="whole_ZIP_bytes")need(contract.limits[key]===parent.limits[key],"unchanged original limit "+key);
const NS="tools/public_tensor3908_original_report_receive_v1",WF=".github/workflows/hia-public-tensor3908-original-report-receive.yml";
const files={...input.sources,"original-run.json":input.run,"original-jobs.json":input.jobs,"original-artifacts.json":input.artifacts,"original-archive-summary.json":input.archive_summary,"original-frontend-contract.json":input.frontend_contract,"original-current-workflow.yml":input.original_workflow,"contract.json":JSON.stringify(contract,null,2)+"\n","README.md":input.readme};
const pins={};for(const [name,raw]of Object.entries(files))pins[name]=U.identity(raw);
const lock={schema:"heptatorch.public.tensor3908.receiver-source-lock.v1",files:pins};
files["source-lock.json"]=JSON.stringify(lock,null,2)+"\n";

const oldWF=JSON.parse(input.parent_workflow),oldLock="72f92c04a3a1796d7b5d77b3d34c7e5f3ce01d9103e36213d700e7caa9512318",newLock=U.identity(files["source-lock.json"]).sha256;
let wraw=JSON.stringify(oldWF);const wfEdits=[];
function replaceAll(before,after,label,count){const p=wraw.split(before);need(p.length-1===count,"exact workflow edit population "+label);wfEdits.push({label,before,after,count});wraw=p.join(after);}
replaceAll("HIA original Autograd533 failure receipt","HIA original Tensor3908 complete report receipt","workflow title",1);
replaceAll("tools/public_tensor_autograd_533c_failure_receive_v1",NS,"isolated source namespace",5);
replaceAll(".github/workflows/hia-public-tensor-autograd-533c-failure-receive.yml",WF,"only new workflow trigger",1);
replaceAll(oldLock,newLock,"every source gate and CLI lock",5);
replaceAll("hia-autograd533-original-receipt","hia-public-tensor3908-original-receipt","output and uploaded receipt",4);
replaceAll("hia-autograd533-original-cache","hia-public-tensor3908-original-cache","excluded original ZIP cache",2);
replaceAll("Receive whole original failed Autograd subtree","Receive whole original Tensor3908 reports and journals","step purpose",1);
const workflow=JSON.parse(wraw),steps=workflow.jobs.receive.steps;
const sourceBefore=steps[1].run,pathBefore=steps[4].with.path;
steps[1].run += "\npython3 -I -S -B "+NS+"/check.py --source-lock-sha256 "+newLock+' --output "$RUNNER_TEMP/hia-public-tensor3908-zip-controls"\n';
steps[4].with.path += "\n"+("$"+"{{ runner.temp }}")+"/hia-public-tensor3908-zip-controls";
const added=[{path:"jobs.receive.steps[1].run",before:sourceBefore,after:steps[1].run},{path:"jobs.receive.steps[4].with.path",before:pathBefore,after:steps[4].with.path}];
need(workflow.permissions.contents==="read"&&workflow.permissions.actions==="read"&&steps.length===5,"five original read-only steps");
need(steps[3].if===("$"+"{{ always() }}")&&steps[4].if===("$"+"{{ always() }}"),"complete failure export and artifact retention");
need(steps[2].env.GH_TOKEN===("$"+"{{ github.token }}")&&!workflow.jobs.receive.env,"read-only token scoped to one receive step");
need(!steps[4].with.path.includes("original-cache"),"whole ZIP cache excluded from small receipt upload");
const reverseWF=JSON.parse(JSON.stringify(workflow));reverseWF.jobs.receive.steps[1].run=sourceBefore;reverseWF.jobs.receive.steps[4].with.path=pathBefore;
need(JSON.stringify(reverseWF)===wraw,"two exact control and failure-artifact fields reverse completely");
let reverse=wraw;for(let i=wfEdits.length-1;i>=0;i--){const e=wfEdits[i],p=reverse.split(e.after);need(p.length-1===e.count,"whole workflow inverse "+e.label);reverse=p.join(e.before);}
need(reverse===JSON.stringify(oldWF)&&JSON.stringify(JSON.parse(reverse),null,2)+"\n"===input.parent_workflow,"whole exact parent workflow source restored");
files[WF]=JSON.stringify(workflow,null,2)+"\n";
return{schema:"heptatorch.public-tensor3908.bounded-receiver-construction.v1",status:"PASS_COMPLETE_FIXED_SOURCE_AND_TERMINAL_BINDINGS_ONLY",namespace:NS,workflow_path:WF,complete_files:files,complete_contract:contract,complete_source_lock:lock,complete_workflow_token_edits:wfEdits,complete_workflow_added_fields:added,source_lock_identity:U.identity(files["source-lock.json"]),checks,check_count:checks.length,Python_executed:false,archive_decoded:false,native_reexecuted:false,public_tensor_qualified:false};
}
