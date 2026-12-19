function assembleSaved6Window2ReceiptRelay(I,U) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const dump=v=>JSON.stringify(v,null,2)+"\n",clone=v=>JSON.parse(JSON.stringify(v));
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
 const replace=(s,a,b,label)=>{need(s.split(a).length===2,label+" unique full source");return s.replace(a,b);};
 need(I.schema==="heptatorch.saved6-window2-relay.complete-source-input.v1","exact complete assembly input");
 need(I.original_01_relay_publication==="154484f1e51101768edfdd58130bad5062f9cb2b","immutable earlier0/1 profile publication");
 let driver=I.complete_base_driver;
 const applied=[];
 for(const [i,e] of I.complete_driver_edits.entries()){
  need(driver.slice(e.at,e.at+e.before.length)===e.before,"edit"+i+" full original coordinate");
  driver=replace(driver,e.before,e.after,"edit"+i);
  applied.push({ordinal:i,label:e.label,at:e.at,complete_before:e.before,complete_after:e.after,
   before:id(e.before),after:id(e.after)});
 }
 need(same(id(driver),I.expected_driver),"complete new driver identity");
 let back=driver,global=driver;
 for(const [i,e] of I.complete_driver_edits.slice().reverse().entries()){
  need(back.slice(e.at,e.at+e.after.length)===e.after,"full reverse coordinate"+i);
  back=back.slice(0,e.at)+e.before+back.slice(e.at+e.after.length);
  global=replace(global,e.after,e.before,"full global inverse"+i);
 }
 need(back===I.complete_base_driver&&global===I.complete_base_driver,"both entire driver inverses");
 const functionBody=(s,name)=>{
  const start=s.indexOf("def "+name+"(");need(start>=0,"complete function exists "+name);
  const rest=s.slice(start+1),next=/\n(?:def |if __name__)/.exec(rest);
  return next?s.slice(start,start+1+next.index+1):s.slice(start);
 };
 const preserved=["need","identity","canonical","parse","stable","write","dump","module","source_finish",
  "directory_report","verify_original_parts","git_sha","prepare_payload","git_json","create_readback_blob"];
 const preservedRows=preserved.map(name=>{
  const a=functionBody(I.complete_base_driver,name),b=functionBody(driver,name);
  need(a===b,"whole unmodified source helper "+name);return{name,identity:id(a)};
 });
 const C=JSON.parse(I.complete_base_contract),contractEdits=[];
 for(const e of I.complete_contract_edits){
  need(Object.hasOwn(C,e.key)===e.existed&&(!e.existed||same(C[e.key],e.before)),"complete prior contract field "+e.key);
  C[e.key]=clone(e.after);contractEdits.push(clone(e));
 }
 const contract=dump(C);need(same(id(contract),I.expected_contract),"complete exact new contract");
 const BC=clone(C);
 for(const e of I.complete_contract_edits.slice().reverse())if(e.existed)BC[e.key]=clone(e.before);else delete BC[e.key];
 need(dump(BC)===I.complete_base_contract,"entire contract field inverse");
 need(C.windows.length===1&&C.windows[0].index===2&&C.windows[0].artifact_id===17302203729,"one fixed failed artifact only");
 need(C.receipt_run===50466134902&&C.receipt_head==="db4ea7d0f3695ec7448681a309d3b50885901c42"
  &&C.receipt_run_conclusion==="failure","actual failed parent remains fixed");
 const W=C.windows[0];
 need(W.zip.bytes===34458970&&W.zip.sha256==="94f62cc521b081a9abbb326984053912a0955cd2b9b43bfd57278c3167958d0b","whole fixed ZIP metadata identity");
 const B=JSON.parse(I.complete_basis_files["original-body-contract.json"]);
 const S=JSON.parse(I.complete_basis_files["original-selected-files.json"]);
 need(same(id(I.complete_basis_files["original-selected-files.json"]),B.fixed_actual_selection),"entire original actual selection identity");
 need(S.chosen_files.length===4861&&same(S.failed_bounds,["original_member_bytes","selected_file_count"]),"both actual global failures preserved");
 const oldWindow=B.complete_body_windows[2],subset=S.chosen_files.slice(oldWindow.start,oldWindow.end);
 need(subset.length===765&&subset.reduce((n,r)=>n+r.identity.bytes,0)===218788371,"exact original window2 selected census");
 const names=C.expected_original_metadata.concat(subset.map(r=>"selected/"+r.path));
 const zipNames=names.concat(["body-export-inventory.json","body-export-inventory-root.json","result.json"]);
 need(C.expected_original_metadata.length===21&&names.length===786&&zipNames.length===789&&new Set(zipNames).size===789,"entire expected789 original member population");
 need(same(C.original_body_limits,B.limits)&&C.limits.maximum_receipt_member_bytes===67108864
  &&C.limits.maximum_combined_expanded_bytes===402653184&&C.limits.maximum_total_payload_text_bytes===33554432,"old ordinary limits and new separate transport bounds unchanged");
 const exceptionRows=subset.filter(r=>r.identity.bytes>67108864);
 need(exceptionRows.length===2,"only two actual source-identified oversized original members");
 for(const r of exceptionRows)need(same(C.fixed_receipt_member_exceptions["selected/"+r.path],r.identity),"exact exception path/whole identity "+r.path);
 need(same(C.fixed_receipt_member_exceptions_manifest,B.manifest)
  &&same(C.fixed_receipt_member_exceptions_manifest,B.fixed_oversized_original_members_manifest),"full original exception manifest pin");
 const J=JSON.parse(I.complete_basis_files["original-receipt-jobs.json"]),A=JSON.parse(I.complete_basis_files["original-receipt-artifacts.json"]),R=JSON.parse(I.complete_basis_files["original-receipt-run.json"]);
 need(J.total_count===J.jobs.length&&A.total_count===A.artifacts.length,"whole original official lists");
 need(same(W.complete_fixed_job,J.jobs.find(j=>j.id===W.job_id))&&same(W.complete_fixed_artifact,A.artifacts.find(a=>a.id===W.artifact_id)),"exact entire failed job and artifact from actual official rows");
 need(R.status==="completed"&&R.conclusion==="failure"&&R.workflow_id===460185921,"original failed parent actual metadata");
 const failures=[];
 for(const line of I.complete_basis_files["original-receipt-failure.log"].split("\n")){
  const match=/^\S+ (.*)$/.exec(line);if(!match)continue;
  try{const x=JSON.parse(match[1]);if(x.schema==="heptatorch.saved6-native22.application-report-window.result.v1")failures.push(x);}catch{}
 }
 need(failures.length===1&&same(failures[0],C.complete_original_failure_result),"one complete actual failure result equals complete official log");
 need(failures[0].failure.type==="ValueError"&&failures[0].failure.message.endsWith("all raw and encoded bytes planned within unchanged total limits before emission"),"precise original combined-bound failure preserved");
 const parts=[];
 for(let start=0,index=0;start<W.zip.bytes;start+=675000,index++){
  const end=Math.min(W.zip.bytes,start+675000),bytes=end-start;
  parts.push({index,start,end,raw_bytes:bytes,base64_characters:4*Math.ceil(bytes/3),actual_raw_part_SHA:null});
 }
 need(parts.length===52&&parts.reduce((n,p)=>n+p.base64_characters,0)===45945296,"all52 raw ZIP parts and exact total base64 length");
 need(45945296>33554432,"original single32MiB payload is explicitly impossible");
 const partitions=[];
 for(const p of C.transport_partitions){
  const rows=parts.slice(p.first_raw_zip_part,p.end_raw_zip_part);
  need(rows.length===26&&rows[0].start===p.raw_start&&rows.at(-1).end===p.raw_end,"transport"+p.index+" exact interval");
  need(rows.reduce((n,r)=>n+r.base64_characters,0)===p.base64_zip_characters,"transport"+p.index+" exact ZIP text length");
  partitions.push({...p,complete_planned_raw_part_coordinates:rows,actual_metadata_and_index_bytes:null,actual_total_transport_bytes:null});
 }
 need(partitions.length===2&&partitions[0].raw_start===0&&partitions[0].raw_end===partitions[1].raw_start&&partitions[1].raw_end===W.zip.bytes,"two-partition original binary coverage");
 const files={};
 for(const [name,raw] of Object.entries(I.complete_basis_files)){
  need(typeof raw==="string"&&same(id(raw),I.complete_basis_pins[name]),"complete unchanged basis "+name);files[name]=raw;
 }
 need(Object.keys(files).length===11,"all11 exact data/source inputs");
 files["relay.py"]=driver;files["relay-contract.json"]=contract;files["README.md"]=I.complete_README;
 const lock={schema:"heptatorch.saved6-window2-receipt-zip-relay.source-lock.v1",
  files:Object.fromEntries(Object.keys(files).sort().map(name=>[name,id(files[name])]))};
 files["source-lock.json"]=dump(lock);
 const old=JSON.parse(I.complete_base_workflow),wf=clone(old),oldNS=JSON.parse(I.complete_base_contract).namespace,ns=C.namespace;
 wf.name="Receive fixed failed Saved6 window2 receipt ZIP in two bounded blob transports";
 wf.on.push.paths=[ns+"/**",C.workflow_path];
 wf.jobs.relay.name="Complete fixed failed window2 receipt; two bounded transports; no refs";
 const steps=wf.jobs.relay.steps;
 steps[0].with["sparse-checkout"]=ns+"\n.github/workflows";
 const oldLock=id(I.complete_base_source_lock).sha256,newLock=id(files["source-lock.json"]).sha256;
 steps[1].run=steps[1].run.split(oldNS).join(ns).split(id(I.complete_base_driver).sha256).join(id(driver).sha256)
  .split(oldLock).join(newLock).replace("PASS_COMPLETE_FIXED_RECEIPT_RELAY_SOURCE_ONLY","PASS_COMPLETE_FIXED_WINDOW2_RELAY_SOURCE_ONLY");
 steps[2].name="Receive one fixed failed receipt and publish two complete bounded transports";
 steps[2].env.RELAY_OUTPUT="$"+"{{ runner.temp }}/hia-saved6-window2-receipt-zip-relay";
 steps[2].env.RELAY_CACHE="$"+"{{ runner.temp }}/hia-saved6-window2-receipt-zip-relay-cache";
 steps[2].run=steps[2].run.split(oldNS).join(ns).split(oldLock).join(newLock);
 steps[3].with.name="hia-saved6-window2-receipt-zip-relay-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}";
 steps[3].with.path="$"+"{{ runner.temp }}/hia-saved6-window2-receipt-zip-relay/";
 steps[4].run=steps[4].run.replace("SAVED6_FIXED_RECEIPT_ZIP_RELAY_ARTIFACT","SAVED6_FIXED_WINDOW2_RECEIPT_ZIP_RELAY_ARTIFACT");
 need(steps.length===5&&wf.jobs.relay["timeout-minutes"]===90&&same(wf.permissions,old.permissions),"five original steps90min and exact minimal token permissions");
 need(steps[0].uses===old.jobs.relay.steps[0].uses&&steps[0].with["persist-credentials"]===false
  &&steps[3].uses===old.jobs.relay.steps[3].uses&&steps[3].if==="always()","fixed checkout/upload and full failure preservation");
 need(!("env" in wf)&&!("env" in wf.jobs.relay)&&same(steps[2].env.GH_TOKEN,old.jobs.relay.steps[2].env.GH_TOKEN),"only receiving-step token exposure");
 need(steps[2].run.includes("ulimit -s 8192")&&steps[2].run.includes("python3.12 -I -S -B")&&steps[2].run.includes("--source-lock-sha256 "+newLock),"unchanged original execution flags/stack and actual final lock");
 const WFedits=[];
 function walk(a,b,path){
  if(same(a,b))return;
  if(a&&b&&typeof a==="object"&&typeof b==="object"&&Array.isArray(a)===Array.isArray(b)){
   need(same(Object.keys(a),Object.keys(b)),"unchanged workflow object shape "+path.join("/"));
   for(const key of Object.keys(a))walk(a[key],b[key],path.concat(key));
  } else WFedits.push({path,before:a,after:b});
 }
 walk(old,wf,[]);
 const reversed=clone(wf);
 for(const e of WFedits.slice().reverse()){let p=reversed;for(const k of e.path.slice(0,-1))p=p[k];p[e.path.at(-1)]=e.before;}
 need(dump(reversed)===I.complete_base_workflow,"entire workflow structured inverse");
 files[C.workflow_path]=dump(wf);
 for(const token of ['result==contract["complete_original_failure_result"]','exact_original_root_encoded_characters=None',
  'exact_original_total_encoded_characters=None','current_reconstruction_not_claimed_original_encoding=True',
  'encoded_outcome="FAIL" if raw_pass or lower_proves_encoded_failure else "UNKNOWN"',
  'original_single_window_bound_accepted=False','len(parts)==52','len(completed)==2',
  'original_single32MiB_transport_passed=False','final_collection_index_counted_in_transport=1',
  'amount<=contract["limits"]["maximum_total_payload_text_bytes"]','whole original ZIP remains unchanged after both payload/index readbacks and before final collection'])
  need(driver.includes(token),"exact bounded failure/custody source branch "+token);
 need(driver.indexOf('each explicit transport including every full index stays within its own32MiB')<
  driver.indexOf('verified.append(create_readback_blob'),"every partition budget planned before any payload write");
 need(driver.includes('if fact["bytes"]<=contract["limits"]["maximum_receipt_member_bytes"]')
  &&driver.includes('contract["fixed_receipt_member_exceptions"].get(name)==fact'),"ordinary64MiB unchanged with exact identity exception");
 need(!driver.includes('run["conclusion"]=="success"')&&!driver.includes('job["conclusion"]=="success"'),"failed parent and failed selected job not converted to success");
 need(!/["']\/git\/(?:refs|trees|commits)/.test(driver)&&!driver.includes("/dispatches"),"no ref/commit/tree/dispatch mutation route");
 return {complete_files:files,report:{schema:"heptatorch.saved6-window2-relay.source-review.v1",
  status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",checks:checks.length,complete_checks:checks,
  complete_driver_edits:applied,complete_contract_edits:contractEdits,complete_workflow_edits:WFedits,
  complete_preserved_helpers:preservedRows,complete_production_identities:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,id(v)])),
  complete_expected_original_receipt_names:zipNames,complete_planned_export_file_order:names,
  complete_transport_partition_coordinates:partitions,complete_original_failure_result:failures[0],
  preserved_original_global_failures:S.failed_bounds,original_failed_receipt_reclassified:false,
  original_source_limited_window2:true,actual_zip_received:false,actual_failed_bound:null,
  exact_original_root_encoded_characters:null,actual_metadata_and_index_budget:null,
  original_01_profile_unchanged:true,native_executed:false,Torch_executed:false,Python_executed:false,
  archived_code_executed:false,refs_written:false,qualification:"HOLD_ACTUAL_FIXED_RECEIPT_AND_HOST_ADMISSION"}};
}