function assembleOriginal16Current3884Publication(input,U){
"use strict";
const need=(v,m)=>{if(!v)throw Error("original16 current3884 publication: "+m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),encode=v=>JSON.stringify(v,null,2)+"\n";
const s=input.scope,oldContract=JSON.parse(input.old_contract),oldWorkflow=JSON.parse(input.old_workflow);
need(s.run_id===50519250634&&s.job_id===155880659227&&s.run_head==="b1d15f41d054d6cc8d5175d20418855ca3018f92"&&s.run_attempt===1
 &&s.artifact_id===17322741201&&s.outer_count===4308&&s.inner_count===314&&same(s.windows,[0,1]),"fixed official source scope");
const files={...input.stage_files,"README.md":input.README};
for(const[name,want]of Object.entries(input.stage_identities))need(typeof files[name]==="string"&&same(U.identity(files[name]),want),"whole stage source "+name);
need(Object.keys(input.stage_identities).length===Object.keys(input.stage_files).length,"complete stage identity table");
const run=JSON.parse(files["original-run.json"]),jobs=JSON.parse(files["original-jobs.json"]),arts=JSON.parse(files["original-artifacts.json"]),app=JSON.parse(files["original_application_contract.json"]),fixture=JSON.parse(files["original-cases.json"]);
need(run.id===s.run_id&&run.head_sha===s.run_head&&run.status==="completed"&&run.conclusion==="success"&&run.workflow_id===s.workflow_id&&run.path===s.original_workflow,"actual original successful run source");
need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===s.job_id&&jobs.jobs[0].head_sha===s.run_head&&jobs.jobs[0].conclusion==="success","actual original successful job source");
need(arts.total_count===1&&arts.artifacts.length===1&&arts.artifacts[0].id===s.artifact_id&&arts.artifacts[0].size_in_bytes===s.zip.bytes&&arts.artifacts[0].digest==="sha256:"+s.zip.sha256,"actual fixed official ZIP source");
need(fixture.cases.length===16&&same(app.fixed_case_source,U.identity(files["original-cases.json"]))&&same(app.fixed_reference,{bytes:2234928,sha256:"afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"}),"whole original fixture/reference");
const c={...oldContract};
Object.assign(c,s,{
 schema:"heptatorch.main3884.original-adam16.actual50519250634.fixed-inner-archive-relay.v1",
 namespace:s.namespace.split("/").at(-1),source_namespace:s.namespace,workflow_path:s.workflow,
 complete_original_steps:jobs.jobs[0].steps,complete_fixed_artifact:arts.artifacts[0],complete_original_artifacts:arts.artifacts,
 complete_original_log:input.whole_original_log,original_complete_file_count:314,
 original_application_source:app.source,application_source:app.source,
 original_Owner_source:app.Owner_source,Owner_source:app.Owner_source,fixed_case_source:app.fixed_case_source,fixed_reference:app.fixed_reference,
 actual_native:input.actual_native,
 original_case_names:fixture.cases.map((v,i)=>({ordinal:i,name:v.name})),
 original_application_qualification:"ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY",
 archive_application_status:"PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES",
 original_case_objects_and_all_reference_files_unchanged:true,
 planned_whole_files_per_window:{"0":16,"1":25},actual_complete_stream_count:null,
 original_archive_received_by_this_profile:false,actual_receiving_tuple:null,
 original_production_ref:s.run_head,original_official_publication:"1acb9ccdce3358624d28ade73990f01f96d24563",
 previous_failed_original16:{run_id:oldContract.run_id,head:oldContract.run_head,artifact_id:oldContract.artifact_id,
  zip:oldContract.zip,gzip:oldContract.gzip,source:oldContract.original_application_source,original_complete_file_count:oldContract.original_complete_file_count,
  reclassified:false,original_profile_modified:false},
 host_outer_payload_reception_claimed:false,host_inner_payload_reception_required:true,
 new_application_numeric_comparison_executed:false,qualification:"TRANSPORT_ONLY"
});
delete c.gzip;delete c.planned_stdout_streams;
c.files=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,U.identity(raw)]));
need(same(c.limits,oldContract.limits)&&c.limits.maximum_encoded_characters===4194304&&c.limits.maximum_windows===16,"entire inherited limits object unchanged");
files["source-contract.json"]=encode(c);
const lock={schema:"heptatorch.main3884.original-adam16.actual50519250634.relay-source-lock.v1",namespace:s.namespace,
 files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,U.identity(raw)])),
 complete_original_module_sources_preserved:true,archive_and_native_not_executed:true};
files["source-lock.json"]=encode(lock);
const wf=JSON.parse(JSON.stringify(oldWorkflow)),job=wf.jobs.relay,steps=job.steps;
const beforeSteps=JSON.parse(JSON.stringify(steps));
wf.name="Receive the complete successful current3884 original Adam16 evidence";
wf.on.push.paths=[s.workflow,s.namespace+"/**"];
job.name="window-${{ matrix.window }}";job.strategy={"fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}};
steps[0].name="Checkout the fixed readonly current3884 original16 evidence reader";
steps[0].with["sparse-checkout"]=s.namespace+"\n"+s.workflow;
const pins=Object.fromEntries(Object.entries(files).map(([name,raw])=>[s.namespace+"/"+name,U.identity(raw)]));
const match=steps[1].run.match(/pins=([\s\S]*?)\nfields=/);need(match,"entire original inline source-pin statement");
steps[1].run=steps[1].run.replace(match[0],"pins="+JSON.stringify(pins,null,2)+"\nfields=");
const oldTail='python3.12 -I -S -B tools/main3777_adam16_actual50498695624_zip_relay_v1/receive.py --check-only --output "$RUNNER_TEMP/main3777-adam16-original-zip/check"';
need(steps[1].run.includes(oldTail),"exact original check-only CLI");
steps[1].run=steps[1].run.replace(oldTail,'python3.12 -I -S -B '+s.namespace+'/receive.py --check-only --window "${{ matrix.window }}" --output "$RUNNER_TEMP/main3884-original16-inner/window-${{ matrix.window }}/check"');
steps[2].name="Receive the complete fixed outer evidence and relay this exact original16 window";
steps[2].run='set -euo pipefail\npython3.12 -I -S -B '+s.namespace+'/receive.py --window "${{ matrix.window }}" --output "$RUNNER_TEMP/main3884-original16-inner/window-${{ matrix.window }}/actual"';
steps[3].with.name="main3884-original16-inner-${{ github.run_id }}-${{ github.run_attempt }}-${{ matrix.window }}";
steps[3].with.path="${{ runner.temp }}/main3884-original16-inner/window-${{ matrix.window }}";
need(same(wf.permissions,oldWorkflow.permissions)&&job["runs-on"]===oldWorkflow.jobs.relay["runs-on"]&&job["timeout-minutes"]===30&&steps.length===4
 &&same(steps[2].env,beforeSteps[2].env)&&steps[3].if==="always()"&&steps[3].uses===beforeSteps[3].uses
 &&steps[0].uses===beforeSteps[0].uses&&steps[0].with["persist-credentials"]===false,"all original permissions/runtime/upload and isolated execution roles retained");
function delta(before,after){const edits=[];for(const key of new Set([...Object.keys(before),...Object.keys(after)])){
 const existsBefore=Object.hasOwn(before,key),existsAfter=Object.hasOwn(after,key);
 if(existsBefore!==existsAfter||!same(before[key],after[key]))edits.push({key,existsBefore,existsAfter,before:existsBefore?before[key]:null,after:existsAfter?after[key]:null});
 }let f={...before};for(const e of edits){if(e.existsAfter)f[e.key]=e.after;else delete f[e.key];}
 need(same(f,after),"complete forward object transformation");
 let r={...after};for(const e of [...edits].reverse()){if(e.existsBefore)r[e.key]=e.before;else delete r[e.key];}
 need(JSON.stringify(Object.keys(r).sort().map(k=>[k,r[k]]))===JSON.stringify(Object.keys(before).sort().map(k=>[k,before[k]])),"complete inverse object transformation including absence");
 return edits;
}
const contractDelta=delta(oldContract,c),workflowDelta=delta(oldWorkflow,wf);
const fullFiles=Object.fromEntries(Object.entries(files).map(([name,raw])=>[s.namespace+"/"+name,raw]));
fullFiles[s.workflow]=encode(wf);
return {schema:"heptatorch.main3884.original-adam16.actual50519250634.publication-source.v1",
 complete_files:fullFiles,complete_identities:Object.fromEntries(Object.entries(fullFiles).map(([p,r])=>[p,U.identity(r)])),
 complete_contract_changes:contractDelta,complete_workflow_changes:workflowDelta,
 original_all_limits:oldContract.limits,complete_original_limits_preserved:true,
 full_original_workflow:input.old_workflow,full_original_contract:input.old_contract,
 prospective_windows:[0,1],actual_encoded_window_sizes:null,
 Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false,refs_written:false,qualification:"SOURCE_ONLY"};
}
