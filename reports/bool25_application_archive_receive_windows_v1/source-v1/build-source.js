function buildBool25CompleteWindowReceiver(input,identity){
 "use strict";
 const oldNS=input.baseline_namespace,NS=input.new_namespace,WF=input.new_workflow,files0=Object.fromEntries(input.complete_original_files.map(r=>[r.key,r.content]));
 const need=(v,s)=>{if(!v)throw Error(s);},pin=raw=>identity(raw),dump=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
 for(const r of input.complete_original_files)need(JSON.stringify(pin(r.content))===JSON.stringify({bytes:r.bytes,sha256:r.sha256}),"entire baseline "+r.key);
 const invRaw=input.complete_actual_failed_inventory.content,inv=JSON.parse(invRaw);
 need(JSON.stringify(pin(invRaw))===JSON.stringify({bytes:400404,sha256:"ebd3d9b7f64b169093427fa81680344003f94822b992140e726e9d3f1ac24268"}),"fixed entire actual failed inventory");
 const diagnostic=input.complete_actual_failure_evidence.find(r=>r.key==="complete-transport-bound-diagnostic.json");
 need(diagnostic&&JSON.stringify(pin(diagnostic.content))===JSON.stringify({bytes:diagnostic.bytes,sha256:diagnostic.sha256}),"entire actual diagnostic");
 const dc=JSON.parse(diagnostic.content);
 need(dc.total_encoded_characters===41244248&&dc.inventory_encoded_characters===76180&&dc.complete_bounds.encoded_characters===false,"preserved actual encoded refusal");
 const beforeC=JSON.parse(files0["source-contract.json"]),C=clone(beforeC);
 C.current_workflow=WF;
 C.two_window_export={
  schema:"heptatorch.bool25.complete-whole-file-window-contract.v1",
  complete_original_failed_inventory:pin(invRaw),
  complete_original_failed_diagnostic:pin(diagnostic.content),
  preserved_failed_receiver:{run_id:50462432238,job_id:155704846824,head_sha:"040bd06d162c0e5424bf76702ab5831539474529",attempt:1,conclusion:"failure"},
  whole_file_count:206,complete_original_selected_count:187,
  windows:[{index:0,start:0,end:188},{index:1,start:188,end:206}],
  original_global_encoded_characters:41244248,original_global_limit:33554432,
  original_global_failure_reclassified:false,limits_unchanged:true,
  per_window_actual_inventory_included_before_emission:true,
  current_local_receipt_identities_not_borrowed_from_historical_inventory:true,
  historical_original_payload_identities_required:true,
  raw_binary_and_JSON_preserved:true,
  scope:"Two independent whole-file windows, each including its own measured inventory in the unchanged32MiB encoded bound. Their sum is not claimed to fit one32MiB export. Each job revalidates the entire fixed original ZIP/XZ/TAR and all187 selected original files. Original global export remains a failed qualification.",
  observed_old_window_file_bytes:[78823196,146693021],
  observed_old_window_file_encoded_characters:[16435600,24732468],
  these_observed_old_sizes_are_not_current_window_PASS:true,
  qualification:"HOLD"
 };
 const cRaw=dump(C),helper="def choose_export_window(contract, paths, records, selected, window_index):\n    plan=contract[\"two_window_export\"]\n    need(type(window_index) is int and window_index in (0,1),\n         \"one of the two separately bounded whole-file windows\")\n    basis_raw,_=stable(HERE/\"original-failed-export-inventory.json\",plan[\"complete_original_failed_inventory\"])\n    diagnostic_raw,_=stable(HERE/\"original-transport-bound-diagnostic.json\",plan[\"complete_original_failed_diagnostic\"])\n    basis,diagnostic=parse(basis_raw),parse(diagnostic_raw)\n    need(basis[\"schema\"]==\"heptatorch.bool25.application-archive-receive.complete-export.v1\"\n         and basis[\"status\"]==\"COMPLETE_BOOL25_APPLICATION_REPORT_BYTE_EXPORT_PLAN\"\n         and basis[\"original_run\"]==contract[\"run_id\"]\n         and basis[\"original_job\"]==contract[\"job_id\"]\n         and basis[\"original_head\"]==contract[\"run_head\"]\n         and basis[\"original_artifact\"]==contract[\"artifact_id\"]\n         and basis[\"original_attempt\"]==1\n         and basis[\"whole_original_ZIP\"]==contract[\"zip\"]\n         and basis[\"whole_original_XZ\"]==contract[\"archive\"]\n         and basis[\"whole_original_manifest\"]==contract[\"manifest\"]\n         and basis[\"original_archive_member_count\"]==contract[\"original_file_count\"]\n         and basis[\"limits\"]==contract[\"limits\"],\n         \"complete fixed historical export inventory and original archive identity\")\n    need(diagnostic[\"status\"]==\"ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED\"\n         and diagnostic[\"complete_inventory\"]==identity(basis_raw)\n         and diagnostic[\"original_limits\"]==contract[\"limits\"]\n         and diagnostic[\"failed_bounds\"]==[\"encoded_characters\"]\n         and diagnostic[\"complete_bounds\"]==dict(encoded_characters=False,total_export_bytes=True)\n         and diagnostic[\"original_report_payload_emitted\"] is False\n         and diagnostic[\"original_acceptance_changed\"] is False,\n         \"the original global transport failure remains a failure\")\n    old=basis[\"files\"]\n    need(len(old)==basis[\"file_count\"]==len(paths)==len(records)==206\n         and len(selected)==187 and selected==basis[\"selected_original_members\"]\n         and [row[\"ordinal\"] for row in old]==list(range(206))\n         and paths==[row[\"path\"] for row in old]\n         and len(set(paths))==206,\n         \"all original206 paths retain their exact complete order\")\n    old_encoded=sum(part[\"encoded_characters\"] for row in old for part in row[\"parts\"])\n    need(sum(row[\"identity\"][\"bytes\"] for row in old)==basis[\"complete_bytes\"]==225516217\n         and old_encoded==41168068\n         and diagnostic[\"inventory_encoded_characters\"]==76180\n         and old_encoded+diagnostic[\"inventory_encoded_characters\"]==diagnostic[\"total_encoded_characters\"]==41244248\n         and diagnostic[\"total_encoded_characters\"]>contract[\"limits\"][\"maximum_encoded_characters\"],\n         \"actual historical encoded overflow without changing its original gate\")\n    for ordinal,(current,previous) in enumerate(zip(records,old)):\n        need(current[\"ordinal\"]==previous[\"ordinal\"]==ordinal\n             and current[\"path\"]==previous[\"path\"]==paths[ordinal],\n             \"whole current file aligned with the fixed historical ordinal\")\n        if current[\"path\"].startswith(\"selected/\"):\n            need(current[\"identity\"]==previous[\"identity\"],\n                 \"every selected original file keeps its whole manifest-bound identity\")\n    need(plan[\"windows\"]==[dict(index=0,start=0,end=188),dict(index=1,start=188,end=206)]\n         and plan[\"whole_file_count\"]==206 and plan[\"complete_original_selected_count\"]==187\n         and plan[\"original_global_failure_reclassified\"] is False\n         and plan[\"limits_unchanged\"] is True,\n         \"fixed disjoint exhaustive two-window contract\")\n    window=plan[\"windows\"][window_index]\n    chosen=records[window[\"start\"]:window[\"end\"]]\n    need(len(chosen)==window[\"end\"]-window[\"start\"]\n         and [row[\"ordinal\"] for row in chosen]==list(range(window[\"start\"],window[\"end\"])),\n         \"each window retains complete files with original global ordinals\")\n    return chosen,window\n\n";
 const oldDriver=files0["receive.py"],start=oldDriver.indexOf("def export(D, contract, selected, output):"),end=oldDriver.indexOf("def main():",start);
 need(start>=0&&end>start,"complete original export definition");
 const originalExport=oldDriver.slice(start,end),windowEdits=[];
 function edit(source,before,after,ledger,label){need(source.split(before).length===2,"unique whole edit "+label);const result=source.replace(before,()=>after);need(result.replace(after,()=>before)===source,"whole inverse "+label);ledger.push({label,before,after,original:pin(source),current:pin(result)});return result;}
 let windowExport=originalExport;
 const we=(b,a,l)=>{windowExport=edit(windowExport,b,a,windowEdits,l);};
 we("def export(D, contract, selected, output):","def export_window(D, contract, selected, output, window_index):","separate window entry");
 we('    limits=contract["limits"]\n','    limits=contract["limits"]\n    prefix=PREFIX+"window-"+str(window_index)+"/"\n',"unique per-window transport prefix");
 const occurrences=windowExport.split("PREFIX+").length-1;
 need(occurrences===4,"original four inventory/file prefix sites");
 const beforePrefix=windowExport;
 const afterPrefix=beforePrefix.split("PREFIX+").join("prefix+").replace('    prefix=prefix+"window-"',()=>'    prefix=PREFIX+"window-"');
 windowExport=edit(windowExport,beforePrefix,afterPrefix,windowEdits,"three output prefix sites use separate window prefix");
 const selection='    records,window=choose_export_window(contract,paths,records,selected,window_index)\n    total=sum(row["identity"]["bytes"] for row in records)\n    encoded=sum(part["encoded_characters"] for row in records for part in row["parts"])\n';
 we('    inventory=dict(schema="heptatorch.bool25.application-archive-receive.complete-export.v1",',selection+'    inventory=dict(schema="heptatorch.bool25.application-archive-receive.window-export.v1",',"select whole fixed contiguous files before bounded window inventory");
 we('        status="COMPLETE_BOOL25_APPLICATION_REPORT_BYTE_EXPORT_PLAN",','        status="COMPLETE_BOOL25_APPLICATION_REPORT_WINDOW_BYTE_EXPORT_PLAN",',"new window status");
 we('        original_archive_member_count=contract["original_file_count"],files=records,file_count=len(records),','        original_archive_member_count=contract["original_file_count"],files=records,file_count=len(records),\n        window_index=window_index,window=window,window_count=2,whole_file_count=206,\n        original_failed_global_inventory=contract["two_window_export"]["complete_original_failed_inventory"],\n        original_failed_global_diagnostic=contract["two_window_export"]["complete_original_failed_diagnostic"],\n        original_global_failure_reclassified=False,all187_original_files_revalidated=True,\n        current_window_inventory_measured=True,complete_original_order=[row["path"] for row in parse(stable(HERE/"original-failed-export-inventory.json",contract["two_window_export"]["complete_original_failed_inventory"])[0])["files"]],',"complete exhaustive window/source provenance");
 we('            status="ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED",','            status="CURRENT_BOOL25_WINDOW_EXPORT_BOUND_FAILURE",\n            window_index=window_index,window=window,whole_file_count=206,\n            original_global_failure_reclassified=False,',"a new failed window is not the old global failure");
 we('    return dict(inventory=identity(inventory_raw),complete_files=len(records),','    return dict(inventory=identity(inventory_raw),window_index=window_index,window=window,\n                whole_file_count=206,window_count=2,original_global_failure_reclassified=False,\n                complete_files=len(records),',"complete current window result");
 const driverEdits=[];let driver=oldDriver;
 const de=(b,a,l)=>{driver=edit(driver,b,a,driverEdits,l);};
 de('"""Receive the exact successful Bool25 application reports; never execute archived code."""','"""Receive two exhaustive windows of exact Bool25 reports; never execute archived code."""',"independent window profile description");
 de('NAMESPACE = "'+oldNS+'"','NAMESPACE = "'+NS+'"',"separate namespace");
 de("CONTRACT_PIN = "+JSON.stringify(pin(files0["source-contract.json"])),"CONTRACT_PIN = "+JSON.stringify(pin(cRaw)),"complete new contract pin");
 de("def main():",helper+windowExport+"def main():","retain original export and add complete window definitions");
 de('    parser.add_argument("--cache",type=Path,required=True)\n','    parser.add_argument("--cache",type=Path,required=True)\n    parser.add_argument("--window",type=int,choices=(0,1),required=True)\n',"explicit fixed window CLI");
 de('        status="FAIL_COMPLETE_ORIGINAL_BOOL25_REPORT_RECEIPT",native_executed=False,','        status="FAIL_COMPLETE_ORIGINAL_BOOL25_WINDOW_RECEIPT",window_index=args.window,\n        whole_report_windows_required=2,original_global_failure_reclassified=False,native_executed=False,',"preserve failure before any window receipt");
 de('        transferred=export(D,contract,selected,output)','        transferred=export_window(D,contract,selected,output,args.window)',"only new bounded window is emitted");
 de('        result.update(status="PASS_COMPLETE_ORIGINAL_BOOL25_REPORT_BYTES_ONLY",','        result.update(status="PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY",',"no whole-global PASS claim");
 const readme="# Bool25 complete two-window report receipt\n\n"+
 "This independent read-only profile retains the failed global export of run50462432238. Its206 complete files total225,516,217 bytes; the original encoded payload plus inventory is41,244,248 characters and exceeds the unchanged33,554,432-character gate.\n\n"+
 "Each new job validates the original723,241,636-byte ZIP, complete719,141,168-byte XZ and every one of58,420 original TAR members, using the original full manifest, checksums, source bindings and before/after official metadata. The original parser, downloader,64MiB member gate and exact manifest/path/whole-identity exception are unchanged. No native, Torch, compiler, archived program or application computation is run.\n\n"+
 "Window0 exports original file ordinals0 through187 inclusive; window1 exports188 through205. The fixed failed inventory supplies the complete206-path order and all187 original selected-file identities. No JSON fields or raw binary bytes are removed, including the8,020,928-byte supervised Python executable. Nineteen newly generated local receipt records use their current physical identities; no historical inode/time values are copied into new custody.\n\n"+
 "Each window constructs the complete actual chunk plan and its own whole inventory before emitting any selected payload. Its inventory counts toward the original32MiB encoded bound and402,653,184-byte total raw bound. Every raw part remains at most900,000 bytes, every stream at most1MiB and each encoded chunk at most16KiB. All other limits remain byte-for-byte equal to the original contract. A failure remains a failure; no truncation or partial success is allowed. Both windows are required to reconstruct the complete206-file population. Their combined encoded size is not claimed to fit one32MiB export.\n\n"+
 "The original export function and global encoded guard remain intact; the new export_window function is an explicit complete derivation. The complete original parser, download and archive functions are not generalized. The fixed old application result is received as evidence, not requalified.\n\n"+
 "The new workflow has a two-element matrix, independent output/cache/artifact paths and the original six steps and30-minute job bound. runner.temp is used only within step contexts. --window 0 or --window 1 is passed together with the original three required arguments. Complete artifacts and failures are retained by always() steps. Each job archives all received files even though its log carries just its own window.\n\n"+
 "Qualification remains HOLD until both real window results and complete original payloads are received and independently checked. This source package has not executed Python, downloaded archives or run either workflow. Historical size predictions are not new execution results.\n";
 const files={};
 for(const [path,p]of Object.entries(JSON.parse(files0["source-lock.json"]).files)){const key=path.slice(oldNS.length+1);if(!["receive.py","source-contract.json","README.md"].includes(key))files[NS+"/"+key]=files0[key];}
 files[NS+"/receive.py"]=driver;files[NS+"/source-contract.json"]=cRaw;files[NS+"/README.md"]=readme;
 files[NS+"/original-failed-export-inventory.json"]=invRaw;
 files[NS+"/original-transport-bound-diagnostic.json"]=diagnostic.content;
 const lock={schema:JSON.parse(files0["source-lock.json"]).schema,files:Object.fromEntries(Object.keys(files).sort().map(k=>[k,pin(files[k])]))};
 const lockRaw=dump(lock);files[NS+"/source-lock.json"]=lockRaw;
 const oldWF=JSON.parse(files0["workflow.yml"]),workflow=clone(oldWF);
 workflow.name="Receive complete original Bool25 reports in two bounded windows";
 workflow.on.push.paths=[NS+"/**",WF];
 workflow.concurrency.group="bool25-two-window-receive-"+"$"+"{{ github.run_id }}";
 const job=workflow.jobs.receive;job.strategy={"fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}};
 job.steps[0].with["sparse-checkout"]="/"+NS+"/\n";
 const expected={...lock.files,[NS+"/source-lock.json"]:pin(lockRaw)};
 const check=job.steps[1].run,mark="expected = ",s=check.indexOf(mark),e=check.indexOf("\nfields=",s);
 need(s>=0&&e>s,"complete original workflow expected literal");job.steps[1].run=check.slice(0,s)+mark+JSON.stringify(expected)+check.slice(e);
 const out="$"+"{{ runner.temp }}/bool25-complete-window-"+"$"+"{{ matrix.window }}",cache=out+"-cache";
 job.steps[2].name="Read the whole original archive and emit one complete bounded window";
 job.steps[2].env.BOOL25_RECEIVE_OUTPUT=out;job.steps[2].env.BOOL25_RECEIVE_CACHE=cache;job.steps[2].env.BOOL25_RECEIVE_WINDOW="$"+"{{ matrix.window }}";
 job.steps[2].run='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+NS+'/receive.py --source-lock-sha256 '+pin(lockRaw).sha256+' --output "$BOOL25_RECEIVE_OUTPUT" --cache "$BOOL25_RECEIVE_CACHE" --window "$BOOL25_RECEIVE_WINDOW"\n';
 job.steps[3].env.BOOL25_RECEIVE_OUTPUT=out;job.steps[3].env.BOOL25_RECEIVE_CACHE=cache;job.steps[3].env.BOOL25_RECEIVE_WINDOW="$"+"{{ matrix.window }}";
 job.steps[3].run=job.steps[3].run.replace('value=dict(schema=',()=>'value=dict(window_index=int(os.environ["BOOL25_RECEIVE_WINDOW"]),whole_report_windows_required=2,original_global_failure_reclassified=False,schema=');
 job.steps[4].with.name="bool25-complete-window-"+"$"+"{{ matrix.window }}-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}";
 job.steps[4].with.path=out+"/";
 files[WF]=dump(workflow);
 let reversed=driver;for(const e of driverEdits.slice().reverse()){need(reversed.split(e.after).length===2,"unique reverse "+e.label);reversed=reversed.replace(e.after,()=>e.before);}need(reversed===oldDriver,"whole current receiver inverse");
 const windowIntermediateRows=windowEdits.filter(r=>r.label!=="three output prefix sites use separate window prefix");
 return{schema:"heptatorch.bool25.complete-two-window-source-derivation.v1",files,complete_driver_derivation:{original:oldDriver,current:driver,edits:driverEdits,complete_reverse_equals_original:true},complete_window_derivation:{original:originalExport,current:windowExport,helper,edits:windowEdits,scope:"new complete entry, original global export unchanged"},complete_contract_derivation:{original:files0["source-contract.json"],current:cRaw,changed_original_fields:["current_workflow"],added_fields:["two_window_export"]},complete_workflow_derivation:{original:files0["workflow.yml"],current:files[WF]},original_limits_unchanged:JSON.stringify(beforeC.limits)===JSON.stringify(C.limits),original_zip_xz_tar_selection_functions_unchanged:true,old_global_export_retained_byte_for_byte:driver.includes(originalExport),scope:{Python_executed:false,native_executed:false,Torch_executed:false,archives_received:false,window_receipts_obtained:false,original_failure_reclassified:false,qualification:"HOLD"}};
}