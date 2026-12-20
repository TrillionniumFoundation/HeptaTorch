function deriveTensor3908ReceiptZIPWindows(input,U){
"use strict";
const checks=[];function need(v,s){if(!v)throw Error("Tensor3908 receipt windows derivation: "+s);checks.push(s);}
const js=v=>JSON.stringify(v,null,2)+"\n";
const base=input.complete_before_files,auth=input.complete_authored_files;
for(const [name,row]of Object.entries(base))need(JSON.stringify(U.identity(row.complete_raw))===JSON.stringify(row.identity),"complete original input "+name);
for(const [name,row]of Object.entries(auth))need(JSON.stringify(U.identity(row.complete_raw))===JSON.stringify(row.identity),"complete authored input "+name);
const parent=JSON.parse(base["original-contract.json"].complete_raw),run=JSON.parse(base["original-run.json"].complete_raw),jobs=JSON.parse(base["original-jobs.json"].complete_raw),arts=JSON.parse(base["original-artifacts.json"].complete_raw),handoff=JSON.parse(base["original-failure-handoff.json"].complete_raw);
need(run.id===50570877795&&run.head_sha==="9bfcef3f81e43fbf2601c0f7dd0318a0fd6a59b4"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","exact original terminal run");
need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===156042288008&&jobs.jobs[0].conclusion==="failure","exact complete original job");
need(arts.total_count===1&&arts.artifacts.length===1&&arts.artifacts[0].id===17347049206&&arts.artifacts[0].size_in_bytes===4757234&&arts.artifacts[0].digest==="sha256:4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7","whole exact original artifact");
need(handoff.original_receive.files===158&&handoff.original_receive.bytes===33880354&&handoff.failure.line===613,"complete fixed Root failure handoff");
const metadata=["before-run.json","before-jobs.json","before-artifacts.json","before-binding.json","after-run.json","after-jobs.json","after-artifacts.json","after-binding.json","download.json","complete-ZIP-readback.json","original-manifest.json","original-SHA256SUMS","selection.json","result.json","source-before.json","source-after.json","workflow-context.json","transport-inventory.json"];
const controls=["ordinary-deflate.zip","streaming-descriptors.zip","streaming-ZIP64-descriptors.zip","high-expansion-bounded-output.zip","stored-block-boundary.zip","whole-fixed-ZIP-identity.zip","trailing-whole-ZIP-byte.zip","truncated-final-ZIP-record.zip","reserved-raw-DEFLATE-block.zip","wrong-complete-member-name.zip","original-expanded-extent-limit.zip","result.json"];
const receiptPrefix="hia-public-tensor3908-original-receipt/",controlsPrefix="hia-public-tensor3908-zip-controls/";
const oldWorkflow=JSON.parse(base["original-workflow.yml"].complete_raw);
need(js(oldWorkflow)===base["original-workflow.yml"].complete_raw,"whole original workflow exact JSON reserialization");
need(oldWorkflow.jobs.receive.steps.at(-1).with.path==="${{ runner.temp }}/hia-public-tensor3908-original-receipt\n${{ runner.temp }}/hia-public-tensor3908-zip-controls","actual two uploaded original directory roots");
for(const s of controls.filter(s=>s!=="result.json"))need(base["original-check.py"].complete_raw.includes('"'+s.slice(0,-4)+'"'),"original control writer name "+s);
for(const s of metadata.filter(s=>s!=="transport-inventory.json"))need(base["original-receiver.py"].complete_raw.includes('"'+s+'"')||/^(before|after)-(run|jobs|artifacts|binding)\.json$/.test(s),"original receipt writer name "+s);
need(base["original_controller.py"].complete_raw.includes('write_raw(output / "transport-inventory.json", inventory_raw)')&&base["original_controller.py"].complete_raw.includes('total_encoded <= limits["maximum_encoded_characters"]'),"original proposed inventory before original total guard");
const names=[...metadata.map(n=>receiptPrefix+n),...Array.from({length:158},(_,i)=>receiptPrefix+"selected/"+String(i).padStart(4,"0")+".bin"),...controls.map(n=>controlsPrefix+n)].sort();
need(names.length===188&&new Set(names).size===188,"complete source-derived188 member population");
const selected=parent.original_public_cli_copy.complete_selected_identities;
need(selected.length===158&&selected.reduce((a,r)=>a+r.bytes,0)===33880354,"all158 frozen original selected identities");
const completeParents=Object.fromEntries(Object.entries(base).map(([k,v])=>[k,v.identity]));
const contract={
schema:"heptatorch.public.tensor3908.fixed-receipt-ZIP-windows.v1",repository:input.repository,profile:"tensor3908-failed-receipt17347049206-two-fixed-zip-byte-windows",
original:{run_id:run.id,job_id:jobs.jobs[0].id,head:run.head_sha,attempt:run.run_attempt,workflow_id:run.workflow_id,path:run.path,event:run.event,run_status:run.status,run_conclusion:run.conclusion,complete_steps:jobs.jobs[0].steps.map(r=>({number:r.number,name:r.name,status:r.status,conclusion:r.conclusion})),complete_original_artifact_ids:[arts.artifacts[0].id]},
artifact_id:arts.artifacts[0].id,artifact_name:arts.artifacts[0].name,zip:{bytes:4757234,sha256:arts.artifacts[0].digest.slice(7)},
limits:parent.limits,raw_part_bytes:675000,whole_part_count:8,window_part_ranges:[[0,4],[4,8]],whole_member_count:188,
receipt_prefix:receiptPrefix,controls_prefix:controlsPrefix,complete_receipt_metadata_names:metadata,complete_control_member_names:controls,
complete_expected_ZIP_names:names,complete_parent_sources:completeParents,
complete_original_source_bindings:Object.fromEntries(Object.entries(base).map(([k,v])=>[k,{blob_sha:v.blob_sha,...v.identity}])),
fixed_source_publication:input.fixed_source_publication,original_receiver_head:input.original_receiver_head,
original_application_run:parent.original,original_source:parent.original_source,original_native:parent.original_native,original_Owner:parent.original_Owner,
original_complete_selected_files:158,original_complete_selected_bytes:33880354,original_proposed_export_files:175,original_global_export_passed:false,original_failure_reclassified:false,
whole_original_ZIP_received_here:false,actual_current_window_encoded_characters:null,actual_expanded_original_ZIP_bytes:null,both_windows_required_for_complete_ZIP:true,original_limits_dictionary_changed:false,
compiler_executed:false,native_reexecuted:false,Torch_reexecuted:false,archived_application_code_executed:false,public_tensor_qualified:false};
need(JSON.stringify(contract.limits)===JSON.stringify(parent.limits),"entire original numeric limits dictionary unchanged");
const files=Object.fromEntries(Object.entries(base).map(([k,v])=>[input.namespace+"/"+k,v.complete_raw]));
for(const[name,row]of Object.entries(auth))files[input.namespace+"/"+name]=row.complete_raw;
files[input.namespace+"/contract.json"]=js(contract);
const lock={schema:"heptatorch.public.tensor3908.receipt-zip-window-source-lock.v1",files:Object.fromEntries(Object.entries(files).map(([p,raw])=>[p.slice(input.namespace.length+1),U.identity(raw)]))};
files[input.namespace+"/source-lock.json"]=js(lock);
const lockSHA=U.identity(files[input.namespace+"/source-lock.json"]).sha256;
const wf=JSON.parse(base["original-workflow.yml"].complete_raw),edits=[];
function change(path,after){let obj=wf;for(const k of path.slice(0,-1))obj=obj[k];const key=path.at(-1),has=Object.prototype.hasOwnProperty.call(obj,key),before=has?JSON.parse(JSON.stringify(obj[key])):null;obj[key]=after;edits.push({path,before_present:has,before,after});}
change(["name"],"HIA fixed Tensor3908 receipt ZIP two original-limit windows");
change(["on","push","paths"],[input.namespace+"/**",input.workflow]);
change(["jobs","receive","strategy"],{"fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}});
change(["jobs","receive","env"],{RECEIPT_WINDOW:"${{ matrix.window }}"});
change(["jobs","receive","steps",0,"with","sparse-checkout"],input.namespace);
change(["jobs","receive","steps",0,"name"],"Checkout exact fixed receipt window sources");
const oldNS="tools/public_tensor3908_original_report_receive_v1",oldLock=U.identity(base["original-source-lock.json"].complete_raw).sha256;
function sharedRun(s){return s.split(oldNS).join(input.namespace).split(oldLock).join(lockSHA);}
const checkRun=sharedRun(oldWorkflow.jobs.receive.steps[1].run).split('$RUNNER_TEMP/hia-public-tensor3908-zip-controls').join('$RUNNER_TEMP/hia-tensor3908-receipt-window-controls-$RECEIPT_WINDOW');
change(["jobs","receive","steps",1,"name"],"Compile all exact generated sources and exercise actual bounded-window interfaces");
change(["jobs","receive","steps",1,"run"],checkRun);
for(const [i,phase]of [[2,"receive"],[3,"export"]]){
 let runText=sharedRun(oldWorkflow.jobs.receive.steps[i].run);
 const line=runText.split("\n").filter(s=>s.startsWith("sys.argv = "));need(line.length===1,"one original "+phase+" argv block");
 const after='sys.argv = [str(source), "--phase", "'+phase+'", "--window", os.environ["RECEIPT_WINDOW"], "--source-lock-sha256", "'+lockSHA+'", "--output", os.path.join(os.environ["RUNNER_TEMP"], "hia-tensor3908-receipt-zip-window-" + os.environ["RECEIPT_WINDOW"]), "--cache", os.path.join(os.environ["RUNNER_TEMP"], "hia-tensor3908-receipt-zip-cache-" + os.environ["RECEIPT_WINDOW"])]';
 runText=runText.replace(line[0],after);
 change(["jobs","receive","steps",i,"name"],phase==="receive"?"Receive the one fixed failed ZIP and prepare this exact original-byte window":"Always export this complete window under the unchanged original4MiB cap");
 change(["jobs","receive","steps",i,"run"],runText);
}
change(["jobs","receive","steps",4,"name"],"Always retain all current window bytes, controls and failures");
change(["jobs","receive","steps",4,"with","name"],"hia-tensor3908-receipt-window-${{ matrix.window }}-${{ github.run_id }}-${{ github.run_attempt }}");
change(["jobs","receive","steps",4,"with","path"],"${{ runner.temp }}/hia-tensor3908-receipt-zip-window-${{ matrix.window }}\n${{ runner.temp }}/hia-tensor3908-receipt-window-controls-${{ matrix.window }}");
need(wf.jobs.receive.steps.length===5&&wf.jobs.receive.steps[3].if==="${{ always() }}"&&wf.jobs.receive.steps[4].if==="${{ always() }}","original five-step retention and always-export shape retained");
need(JSON.stringify(wf.permissions)===JSON.stringify(oldWorkflow.permissions)&&wf.jobs.receive["timeout-minutes"]===oldWorkflow.jobs.receive["timeout-minutes"]&&wf.jobs.receive["runs-on"]===oldWorkflow.jobs.receive["runs-on"],"original permissions timeout and runner unchanged");
need(wf.jobs.receive.steps[0].uses===oldWorkflow.jobs.receive.steps[0].uses&&wf.jobs.receive.steps[4].uses===oldWorkflow.jobs.receive.steps[4].uses,"both original immutable action identities unchanged");
const reverted=JSON.parse(JSON.stringify(wf));
for(const e of [...edits].reverse()){let obj=reverted;for(const k of e.path.slice(0,-1))obj=obj[k];need(JSON.stringify(obj[e.path.at(-1)])===JSON.stringify(e.after),"exact whole workflow after field "+JSON.stringify(e.path));if(e.before_present)obj[e.path.at(-1)]=e.before;else delete obj[e.path.at(-1)];}
need(js(reverted)===base["original-workflow.yml"].complete_raw,"entire original workflow exact inverse");
files[input.workflow]=js(wf);
for(const[name,row]of Object.entries(base))need(files[input.namespace+"/"+name]===row.complete_raw,"full parent body preserved "+name);
const outputRows=Object.entries(files).map(([path,complete_raw])=>({path,identity:U.identity(complete_raw),complete_raw,original_path_before:null,new_path_only:true}));
need(outputRows.length===18,"eighteen complete new production files and zero replaced original files");
return {schema:"heptatorch.public.tensor3908.receipt-windows.full-source-derivation.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ACTUAL_RUNTIME_PENDING",
checks:checks.length,complete_checks:checks,complete_input_identities:Object.fromEntries(Object.entries(base).map(([n,r])=>[n,r.identity])),
complete_original_workflow:base["original-workflow.yml"].complete_raw,complete_generated_workflow:files[input.workflow],complete_workflow_edits:edits,complete_workflow_inverse:js(reverted),
complete_output_files:outputRows,complete_source_lock:lock,complete_contract:contract,
all_original_production_paths_modified:false,actual_archive_downloaded:false,actual_Python_executed:false,actual_ZIP_decoded:false,native_or_Torch_executed:false,original_failure_reclassified:false};
}