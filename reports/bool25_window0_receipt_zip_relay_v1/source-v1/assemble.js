function assembleBool0ReceiptZIPRelay(I,U) {
"use strict";
const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
const dump=v=>JSON.stringify(v,null,2)+"\n",clone=v=>JSON.parse(JSON.stringify(v)),id=s=>U.identity(s);
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function canon(v){if(Array.isArray(v))return v.map(canon);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]));return v;}
const eq=(a,b)=>same(canon(a),canon(b));
const replace=(s,a,b,label)=>{need(typeof a==="string"&&a.length>0&&s.split(a).length===2,label+" unique complete source");return s.replace(a,b);};
need(I.schema==="heptatorch.bool25-window0-relay.complete-source-input.v1","exact fixed Bool0 source input");
need(I.previous_complete_window2_ready==="3fc151c8e224975e801f0091b4f5f8b10c18afc4","complete fixed prior source draft, not claimed actual receipt");
let driver=I.complete_base_driver;
const driverEdits=[];
for(const [i,e] of I.complete_driver_edits.entries()){
 need(driver.slice(e.at,e.at+e.before.length)===e.before,"driver edit"+i+" exact current whole coordinate");
 driver=replace(driver,e.before,e.after,"driver edit"+i);
 driverEdits.push({...clone(e),ordinal:i,before_identity:id(e.before),after_identity:id(e.after)});
}
need(driverEdits.length===11&&same(id(driver),I.expected_driver),"exact complete new driver and11 source edits");
let back=driver,global=driver;
for(const [i,e] of I.complete_driver_edits.slice().reverse().entries()){
 need(back.slice(e.at,e.at+e.after.length)===e.after,"driver inverse"+i+" exact current coordinate");
 back=back.slice(0,e.at)+e.before+back.slice(e.at+e.after.length);
 global=replace(global,e.after,e.before,"driver global inverse"+i);
}
need(back===I.complete_base_driver&&global===I.complete_base_driver,"both complete driver inverses");
function fn(s,name){
 const start=s.indexOf("def "+name+"(");need(start>=0,"complete definition exists "+name);
 const next=/\n(?:def |if __name__)/.exec(s.slice(start+1));
 return next?s.slice(start,start+1+next.index+1):s.slice(start);
}
const preservedNames=["need","identity","canonical","parse","stable","write","dump","module","source_finish",
 "directory_report","verify_original_parts","git_sha","prepare_payload","git_json","create_readback_blob"];
const preserved=preservedNames.map(name=>{
 const a=fn(I.complete_base_driver,name),b=fn(driver,name);
 need(a===b,"complete unchanged relay helper "+name);return{name,identity:id(a)};
});
const C0=JSON.parse(I.complete_base_contract),C=clone(C0),contractEdits=[];
for(const e of I.complete_contract_edits){
 need(Object.hasOwn(C,e.key)===e.existed_before&&(!e.existed_before||same(C[e.key],e.before)),"exact whole old contract field "+e.key);
 if(e.exists_after)C[e.key]=clone(e.after);else delete C[e.key];
 contractEdits.push(clone(e));
}
need(new Set(I.complete_contract_field_order).size===I.complete_contract_field_order.length
 &&eq(Object.keys(C).sort(),I.complete_contract_field_order.slice().sort()),"complete exact new contract field order");
const ordered=Object.fromEntries(I.complete_contract_field_order.map(k=>[k,C[k]])),contract=dump(ordered);
need(same(id(contract),I.expected_contract),"exact complete new contract bytes");
let reversed=clone(C);
for(const e of I.complete_contract_edits.slice().reverse())if(e.existed_before)reversed[e.key]=clone(e.before);else delete reversed[e.key];
reversed=Object.fromEntries(Object.keys(C0).map(k=>[k,reversed[k]]));
need(dump(reversed)===I.complete_base_contract,"entire contract field and order inverse");
need(C.namespace==="tools/bool25_window0_receipt_zip_relay_v1"
 &&C.workflow_path===".github/workflows/hia-bool25-window0-receipt-zip-relay.yml","independent exact Bool0 namespace and workflow");
need(C.windows.length===1&&C.windows[0].index===0&&C.windows[0].artifact_id===17303509514
 &&C.windows[0].job_id===155725689749,"one fixed original Bool0 job/artifact only");
need(C.receipt_run===50469059923&&C.receipt_attempt===1&&C.receipt_workflow_id===460207519
 &&C.receipt_head==="36d210adf67441623f4514cfc8145156dd431588"
 &&C.receipt_run_conclusion==="success","exact completed successful receipt identity");
const W=C.windows[0],files={};
for(const [name,raw] of Object.entries(I.complete_basis_files)){
 need(typeof raw==="string"&&same(id(raw),I.complete_basis_pins[name]),"complete fixed input "+name);files[name]=raw;
}
need(Object.keys(files).length===11,"all11 complete original source and data inputs");
const B=JSON.parse(files["original-body-contract.json"]),F=JSON.parse(files["original-failed-export-inventory.json"]),
 D=JSON.parse(files["original-transport-bound-diagnostic.json"]),L=JSON.parse(files["original-body-source-lock.json"]),
 OW=JSON.parse(files["original-body-workflow.json"]);
need(B.repository===C.repository&&B.run_id===50443446004&&B.job_id===155644930832
 &&B.run_head==="bcd7d37aefcdc01b2b15485387492e7e54957ec5"&&B.artifact_id===17295030277,"exact original Bool25 application tuple");
for(const [key,oldkey] of [["run","run_id"],["job","job_id"],["head","run_head"],["artifact","artifact_id"],["source","original_source"],["zip","zip"],["archive","archive"],["manifest","manifest"],["checksums","checksums"]])
 need(eq(C.original_body_source[key],B[oldkey]),"whole original application binding "+key);
need(eq(C.original_body_limits,B.limits)&&eq(C.complete_original_locked_inputs,L.files)
 &&same(C.original_source_lock,id(files["original-body-source-lock.json"])),"all15 original receiving source pins and all original budgets");
need(Object.keys(L.files).length===15,"complete original source population15");
for(const [local,original] of [["original_zip_receiver.py","original_zip_receiver.py"],["original_download.py","original_download.py"],
 ["original-body-receive.py","receive.py"],["original-body-contract.json","source-contract.json"],
 ["original-failed-export-inventory.json","original-failed-export-inventory.json"],
 ["original-transport-bound-diagnostic.json","original-transport-bound-diagnostic.json"]])
 need(eq(id(files[local]),L.files["tools/bool25_application_archive_receive_windows_v1/"+original]),"entire unchanged original file "+original);
need(same(id(files["original_zip_receiver.py"]),{bytes:37225,sha256:"8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"}),"entire Bool original ZIP library, not Saved6 variant");
need(same(C.original_receipt_workflow_source,id(files["original-body-workflow.json"])),"complete current original workflow bytes");
need(OW.jobs.receive.steps.length===6&&OW.jobs.receive.steps[3].if==="always()"
 &&OW.jobs.receive.steps[3].run.includes('root/"workflow-context.json"')
 &&OW.jobs.receive.steps[4].if==="always()"
 &&OW.jobs.receive.steps[4].with.path==="$"+"{{ runner.temp }}/bool25-complete-window-$"+"{{ matrix.window }}/","actual receipt upload includes the always workflow context");
need(C.original_workflow_job_key==="receive"&&same(OW.jobs.receive.strategy.matrix.window,[0,1]),"exact original workflow job context and matrix");
need(F.schema==="heptatorch.bool25.application-archive-receive.complete-export.v1"
 &&F.file_count===206&&F.files.length===206&&F.selected_original_members.length===187,"entire actual historical global inventory");
need(F.files.every((r,i)=>r.ordinal===i)&&new Set(F.files.map(r=>r.path)).size===206,"all206 original global ordinals and unique paths");
const names=F.files.map(r=>r.path),selected=F.selected_original_members,zipNames=names.concat(["export-inventory.json","result.json","workflow-context.json"]);
need(names.slice(0,19).every((n,i)=>n===C.expected_original_metadata[i])&&C.expected_original_metadata.length===19,
 "all19 original current metadata paths");
need(same(names.slice(19),selected.map(n=>"selected/"+n))&&same(selected,selected.slice().sort())
 &&new Set(selected).size===187,"complete sorted187 original selected file paths");
need(zipNames.length===209&&new Set(zipNames).size===209&&W.expected_receipt_members===209
 &&W.expected_all_original_files===206&&W.expected_export_files===188,"complete209 member receipt population");
need(same(B.two_window_export.windows,[{index:0,start:0,end:188},{index:1,start:188,end:206}])
 &&same(W.original_selection,B.two_window_export.windows[0])&&names.slice(188).length===18
 &&names.slice(188).every(n=>n.startsWith("selected/")),"full18 originals outside emitted window are still receipt members");
need(same(id(files["original-failed-export-inventory.json"]),B.two_window_export.complete_original_failed_inventory)
 &&same(id(files["original-transport-bound-diagnostic.json"]),B.two_window_export.complete_original_failed_diagnostic)
 &&same(C.original_failed_global_inventory,B.two_window_export.complete_original_failed_inventory)
 &&same(C.original_failed_global_diagnostic,B.two_window_export.complete_original_failed_diagnostic),"all full original failure bytes immutable");
need(D.status==="ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED"&&same(D.failed_bounds,["encoded_characters"])
 &&D.complete_bounds.total_export_bytes===true&&D.complete_bounds.encoded_characters===false,
 "actual original global encoded failure is not reclassified");
const oldFileEncoded=F.files.reduce((n,r)=>n+r.parts.reduce((q,p)=>q+p.encoded_characters,0),0);
need(F.files.reduce((n,r)=>n+r.identity.bytes,0)===F.complete_bytes&&F.complete_bytes===225516217
 &&oldFileEncoded===41168068&&D.inventory_encoded_characters===76180
 &&oldFileEncoded+D.inventory_encoded_characters===D.total_encoded_characters&&D.total_encoded_characters===41244248
 &&D.total_encoded_characters>B.limits.maximum_encoded_characters,"complete actual global failure measurement unchanged");
need(C.original_failed_global_encoded_characters===41244248&&C.original_failed_global_encoded_limit===33554432
 &&same(C.original_failed_global_export_bounds,["encoded_characters"])&&!C.original_global_failure_reclassified,"new contract retains full failed population");
const e=B.exact_original_member_size_exception,oversized=F.files.filter(r=>r.identity.bytes>67108864);
need(oversized.length===1&&oversized[0].path==="selected/application/report.json"
 &&same(oversized[0].identity,{bytes:68518546,sha256:"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"}),"only one actual historical oversized report");
need(same(C.fixed_receipt_member_exceptions_manifest,B.manifest)&&same(e.manifest,B.manifest)
 &&same(C.fixed_receipt_member_exceptions,{["selected/"+e.path]:e.identity}),"sole exact manifest/path/full identity exception");
const binary=F.files.find(r=>r.path==="selected/application/processes/reference/supervisor-python.bin");
need(same(binary.identity,{bytes:8020928,sha256:"e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f"}),"complete8MB original Python binary retained");
const known={"complete-original-manifest.json":B.manifest,"original-checksums.json":B.checksums};
for(const r of F.files.filter(r=>r.path.startsWith("selected/")))known[r.path]=r.identity;
need(Object.keys(known).length===189,"all189 independently prebound original byte identities");
const officialRun=JSON.parse(files["original-receipt-run.json"]),officialJobs=JSON.parse(files["original-receipt-jobs.json"]),
 officialArtifacts=JSON.parse(files["original-receipt-artifacts.json"]);
need(officialJobs.total_count===officialJobs.jobs.length&&officialArtifacts.total_count===officialArtifacts.artifacts.length,"complete official original row populations");
need(eq(W.complete_fixed_job,officialJobs.jobs.find(x=>x.id===W.job_id))
 &&eq(W.complete_fixed_artifact,officialArtifacts.artifacts.find(x=>x.id===W.artifact_id)),"entire actual selected job/artifact exactly bound");
need(officialRun.id===C.receipt_run&&officialRun.head_sha===C.receipt_head&&officialRun.run_attempt===1
 &&officialRun.workflow_id===C.receipt_workflow_id&&officialRun.path===C.receipt_workflow_path
 &&officialRun.status==="completed"&&officialRun.conclusion==="success","actual completed successful original receipt run");
need(W.complete_fixed_job.status==="completed"&&W.complete_fixed_job.conclusion==="success"
 &&W.complete_fixed_job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all actual original successful job steps");
need(same(W.complete_fixed_job.steps.map(s=>s.number),[1,2,3,4,5,6,7,14,15]),"actual nonconsecutive original step ordinals preserved");
need(same(W.zip,{bytes:30660103,sha256:"f9fd0dd2229249442d3361290c0dff5f4258a3d363708832ca6f9bf58b10094e"})
 &&W.complete_fixed_artifact.size_in_bytes===W.zip.bytes&&W.complete_fixed_artifact.digest==="sha256:"+W.zip.sha256,"whole selected ZIP exact original identity");
need(C.original_dedicated_job_log_received===false&&C.prior_dedicated_job_log_tool_failure.outcome==="Transport closed"
 &&C.prior_dedicated_job_log_tool_failure.whole_log_bytes_received===false
 &&C.prior_dedicated_job_log_tool_failure.retried_by_this_profile===false,"original log transport failure preserved without retry");
const parts=[];
for(let start=0,index=0;start<W.zip.bytes;start+=675000,index++){
 const end=Math.min(start+675000,W.zip.bytes);parts.push({index,start,end,raw_bytes:end-start,base64_characters:4*Math.ceil((end-start)/3),actual_raw_part_SHA:null});
}
need(parts.length===46&&parts.reduce((n,p)=>n+p.base64_characters,0)===40880140&&40880140>33554432,"complete46 raw ZIP parts exceed one original32MiB transport");
const partitionRows=C.transport_partitions.map((p,i)=>{
 const rows=parts.slice(p.first_raw_zip_part,p.end_raw_zip_part);
 need(p.index===i&&rows.length===23&&rows[0].start===p.raw_start&&rows.at(-1).end===p.raw_end,"partition"+i+" complete original byte coordinates");
 need(rows.reduce((n,r)=>n+r.base64_characters,0)===p.base64_zip_characters,"partition"+i+" exact base64 extent");
 need(p.includes_complete_original_inventory_and_diagnostic===(i===0)&&p.includes_final_collection_index===(i===1),"partition"+i+" full metadata/index accounting");
 return{...p,complete_planned_raw_part_coordinates:rows,actual_metadata_and_index_bytes:null,actual_total_transport_bytes:null};
});
need(partitionRows.length===2&&partitionRows[0].raw_start===0&&partitionRows[0].raw_end===partitionRows[1].raw_start
 &&partitionRows[1].raw_end===W.zip.bytes,"two separate transports exhaust original binary once");
need(C.limits.maximum_receipt_member_bytes===67108864&&C.limits.maximum_combined_expanded_bytes===402653184
 &&C.limits.maximum_total_payload_text_bytes===33554432&&C.limits.raw_zip_part_bytes===675000
 &&C.limits.maximum_base64_part_characters===900000,"exact original ordinary and explicit new partition budgets");
files["relay.py"]=driver;files["relay-contract.json"]=contract;files["README.md"]=I.complete_README;
const lock={schema:"heptatorch.bool25-window0-receipt-zip-relay.source-lock.v1",
 files:Object.fromEntries(Object.keys(files).sort().map(k=>[k,id(files[k])]))};
files["source-lock.json"]=dump(lock);
const old=JSON.parse(I.complete_base_workflow),wf=clone(old),steps=wf.jobs.relay.steps;
const oldNS=C0.namespace,ns=C.namespace,oldLock=id(I.complete_base_source_lock).sha256,newLock=id(files["source-lock.json"]).sha256;
wf.name="Receive fixed Bool25 window0 receipt ZIP in two bounded blob transports";
wf.on.push.paths=[ns+"/**",C.workflow_path];
wf.jobs.relay.name="Complete fixed Bool0 receipt; two bounded transports; no refs";
steps[0].with["sparse-checkout"]=ns+"\n.github/workflows";
steps[1].run=steps[1].run.split(oldNS).join(ns).split(id(I.complete_base_driver).sha256).join(id(driver).sha256)
 .split(oldLock).join(newLock).replace("PASS_COMPLETE_FIXED_WINDOW2_RELAY_SOURCE_ONLY","PASS_COMPLETE_FIXED_BOOL0_RELAY_SOURCE_ONLY");
steps[2].name="Receive one fixed Bool0 receipt and publish two complete bounded transports";
steps[2].env.RELAY_OUTPUT="$"+"{{ runner.temp }}/hia-bool25-window0-receipt-zip-relay";
steps[2].env.RELAY_CACHE="$"+"{{ runner.temp }}/hia-bool25-window0-receipt-zip-relay-cache";
steps[2].run=steps[2].run.split(oldNS).join(ns).split(oldLock).join(newLock);
steps[3].with.name="hia-bool25-window0-receipt-zip-relay-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}";
steps[3].with.path="$"+"{{ runner.temp }}/hia-bool25-window0-receipt-zip-relay/";
steps[4].run=steps[4].run.replace("SAVED6_FIXED_WINDOW2_RECEIPT_ZIP_RELAY_ARTIFACT","BOOL25_FIXED_WINDOW0_RECEIPT_ZIP_RELAY_ARTIFACT");
need(steps.length===5&&wf.jobs.relay["timeout-minutes"]===90&&same(wf.permissions,old.permissions),"original five-step90min and exact permissions");
need(steps[0].uses===old.jobs.relay.steps[0].uses&&steps[0].with["persist-credentials"]===false
 &&steps[3].uses===old.jobs.relay.steps[3].uses&&steps[3].if==="always()","fixed checkout/upload and complete failure preservation");
need(!("env"in wf)&&!("env"in wf.jobs.relay)&&same(steps[2].env.GH_TOKEN,old.jobs.relay.steps[2].env.GH_TOKEN),"token only in receiving step");
need(steps[2].run.includes("ulimit -s 8192")&&steps[2].run.includes("python3.12 -I -S -B")
 &&steps[2].run.includes("--source-lock-sha256 "+newLock)
 &&steps[2].run.includes('--output "$RELAY_OUTPUT" --cache "$RELAY_CACHE"'),"exact CLI/stack/isolated Python and complete final lock");
need(steps[1].run.includes(id(driver).sha256)&&steps[1].run.includes(newLock)
 &&!JSON.stringify(wf).includes(oldNS),"exact new driver/source lock and no earlier namespace activation");
const workflowEdits=[];
function walk(a,b,path){
 if(same(a,b))return;
 if(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)){
  need(same(Object.keys(a),Object.keys(b)),"same complete workflow object shape "+path.join("/"));
  for(const key of Object.keys(a))walk(a[key],b[key],path.concat(key));
 }else workflowEdits.push({path,before:a,after:b});
}
walk(old,wf,[]);
const inverse=clone(wf);for(const e of workflowEdits.slice().reverse()){let p=inverse;for(const k of e.path.slice(0,-1))p=p[k];p[e.path.at(-1)]=e.before;}
need(dump(inverse)===I.complete_base_workflow,"entire workflow structural inverse");
files[C.workflow_path]=dump(wf);
const tokens=[
 'full["member_count"]==209','len(parts)==46','len(chosen)==23','len(completed)==2',
 'all187 original whole reports and binaries are present','all18 remaining original selected files received in full',
 'original_single32MiB_transport_passed=False','final_collection_index_counted_in_transport=1',
 'original_dedicated_job_log_received=False','original_window1_received=False',
 'current_original_workflow_context=identity(context_raw)','historical_physical_rows_not_reused_as_current=True',
 'amount<=contract["limits"]["maximum_total_payload_text_bytes"]',
 'whole original ZIP remains unchanged after both payload/index readbacks and before final collection',
 'original_global_export_failures=contract["original_failed_global_export_bounds"]',
 'contract["fixed_receipt_member_exceptions"].get(name)==fact',
 'run["conclusion"]==contract["receipt_run_conclusion"]=="success"',
 'set(inputs)==set(contract["complete_original_locked_inputs"])'];
for(const token of tokens)need(driver.includes(token),"complete bounded original-receipt source branch "+token);
need(driver.indexOf("each explicit transport including every full index stays within its own32MiB")<driver.indexOf("verified.append(create_readback_blob"),
 "all partition and collection budgets before first payload creation");
need(!/Saved6|saved6|50466134902|17302203729|body-export-inventory/.test(driver),"no Saved6 original receiving semantics in Bool driver");
need(!/["']\/git\/(?:refs|trees|commits)/.test(driver)&&!driver.includes("/dispatches"),"no ref/commit/tree/dispatch mutation route");
need(Object.keys(files).length===16&&Object.keys(lock.files).length===14,"exact16-file production and14 locked whole sources");
return{complete_files:files,report:{
 schema:"heptatorch.bool25-window0-relay.source-review.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",
 checks:checks.length,complete_checks:checks,complete_driver_edits:driverEdits,complete_contract_edits:contractEdits,
 complete_old_contract_field_order:Object.keys(C0),complete_new_contract_field_order:I.complete_contract_field_order,
 complete_workflow_edits:workflowEdits,complete_preserved_helpers:preserved,
 complete_production_identities:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,id(v)])),
 complete_expected_original_receipt_names:zipNames,complete_original206_file_order:names,
 complete_original187_selected_names:selected,complete_independent_original_member_pins:known,
 complete_original_nonemitted18_file_order:names.slice(188),complete_planned_original188_export_order:names.slice(0,188),
 complete_transport_partition_coordinates:partitionRows,complete_original_global_failure:D,
 original_global_failure_reclassified:false,original_dedicated_job_log_received:false,original_log_tool_failure_retained:true,
 original_window1_received:false,previous_saved6_profiles_unchanged:true,actual_zip_received:false,
 actual_metadata_and_index_budget:null,application_qualification_recomputed:false,
 Python_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,refs_written:false,
 qualification:"HOLD_ACTUAL_FIXED_RECEIPT_AND_INDEPENDENT_HOST_ADMISSION"}};
}