function deriveMain3908OriginalReportWindows(I,U){
 let checks=0;const ledgers={},files={};const pretty=x=>JSON.stringify(x,null,2)+"\n",same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=x=>U.identity(x);
 function need(ok,why){checks++;if(!ok)throw Error("3908 window source: "+why);}
 function edit(original,replacements,label){
  let current=original;const rows=[];
  for(const[before,after,why]of replacements){need(before&&current.split(before).length===2,"unique "+label+" "+why);const at=current.indexOf(before),next=current.slice(0,at)+after+current.slice(at+before.length);rows.push({at,before,after,why,before_source:pin(current),after_source:pin(next)});current=next;}
  let a=current,b=current;
  for(const e of [...rows].reverse()){need(a.slice(e.at,e.at+e.after.length)===e.after&&b.split(e.after).length===2,"both inverse contexts "+label);a=a.slice(0,e.at)+e.before+a.slice(e.at+e.after.length);b=b.replace(e.after,e.before);}
  need(a===original&&b===original,"entire original restored "+label);
  ledgers[label]={complete_original:original,complete_current:current,original:pin(original),current:pin(current),edits:rows,complete_coordinate_inverse:true,complete_global_inverse:true};return current;
 }
 const ns="tools/main3908_original_native_reports_receive_v1",wfPath=".github/workflows/hia-main3908-original-native-reports-receive.yml",old=I.complete_original_metadata_sources;
 need(I.schema==="heptatorch.main3908.original-native-report-window.complete-source-input.v1"&&I.namespace===ns&&I.workflow_path===wfPath,"complete fixed input and namespace");
 for(const[name,raw]of Object.entries(old))need(same(pin(raw),I.complete_input_pins["metadata/"+name]),"whole original metadata source "+name);
 for(const[name,raw]of [["native-archive.py",I.complete_original_native_archive_source],["original-archive-reader.py",I.complete_original_archive_reader_source],["actual-original-manifest.json",I.complete_original_archive_manifest_raw],["actual-original-export-plan.json",I.complete_original_export_plan_raw]])need(same(pin(raw),I.complete_input_pins[name]),"whole source/data "+name);
 need(same(pin(I.complete_original_archive_manifest_raw),{bytes:2068710,sha256:"4b1eea00772e5a92eb2ea6bd60666bc589e31b2cb6e133bc1fd220c57b3a0681"}),"independent actual complete manifest");
 need(same(pin(I.complete_original_export_plan_raw),{bytes:114568,sha256:"0aa6f13f133dae7a04ac751608dd83235d939f341d9d802625e996d86a6bf9d0"}),"independent actual original plan");
 need(same(pin(I.complete_original_archive_reader_source),{bytes:15683,sha256:"e6192469ce0661b33886a3415e05608cbc3da0c98b0f06ec799b087f52bf812f"}),"unchanged original complete gzip/TAR source");
 need(same(pin(I.complete_original_native_archive_source),{bytes:13852,sha256:"d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270"}),"original producer whole encoder source");
 // Original physical timestamps are kept in the complete raw JSON; no JS number is serialized back to those files.
 const manifest=JSON.parse(I.complete_original_archive_manifest_raw),plan=JSON.parse(I.complete_original_export_plan_raw),byName=new Map(manifest.complete_files.map(r=>[r.path,r]));
 need(byName.size===3480&&manifest.complete_files.length===3480&&plan.complete_files.length===85,"complete two actual populations");
 let payload=0,tarEnd=0,longHeaders=0;
 for(const r of manifest.complete_files){const name="evidence/"+r.path;need(/^[\x20-\x7e]+$/.test(name)&&name.length<=127&&Number.isSafeInteger(r.identity.bytes)&&r.identity.bytes>=0&&r.identity.bytes<8**11,"fixed ASCII PAX/size header domain "+r.path);const long=name.length>100;longHeaders+=long?1:0;tarEnd+=(long?1536:512)+Math.ceil(r.identity.bytes/512)*512;payload+=r.identity.bytes;}
 const tarBytes=Math.ceil((tarEnd+1024)/10240)*10240;need(payload===586145026&&longHeaders===2157&&tarBytes===590919680,"exact source-derived full TAR extent");
 const windows=[];let current=[],encoded=0,ordinal=0,allParts=0,allBytes=0,allEncoded=0;
 function flush(){if(!current.length)return;windows.push({window:windows.length,first_ordinal:current[0].ordinal,last_ordinal:current.at(-1).ordinal,files:current.length,parts:current.reduce((n,r)=>n+r.parts,0),raw_bytes:current.reduce((n,r)=>n+r.bytes,0),original_encoded_characters:encoded,complete_report_names:current.map(r=>r.path)});current=[];encoded=0;}
 for(const r of plan.complete_files){const original=byName.get(r.path);need(original&&same(original.identity,r.complete_identity)&&r.complete_identity.bytes<=16777216,"complete original selected identity");let at=0,enc=0;
  for(const[i,p]of r.complete_parts.entries()){need(p.part_index===i&&p.start===at&&p.end_exclusive===at+p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"whole original ordered raw range");need(p.member==="reports/"+r.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3908-call-forwarders-complete-report-part","whole original stream identity");need(p.encoded_characters===Math.ceil(p.compressed_identity.bytes/3)*4&&p.encoded_characters>0,"original complete encoded count");at=p.end_exclusive;enc+=p.encoded_characters;}
  need(r.complete_parts.length>0&&at===r.complete_identity.bytes&&enc<=3145728,"entire file EOF and eligible whole-file cap");
  if(current.length&&encoded+enc>3145728)flush();current.push({ordinal,path:r.path,bytes:r.complete_identity.bytes,parts:r.complete_parts.length});encoded+=enc;allParts+=r.complete_parts.length;allBytes+=r.complete_identity.bytes;allEncoded+=enc;ordinal++;
 }flush();
 need(same(windows.map(w=>[w.first_ordinal,w.last_ordinal,w.files,w.parts,w.raw_bytes,w.original_encoded_characters]),[[0,19,20,37,18193563,3085004],[20,67,48,58,12326637,3041288],[68,84,17,19,3144862,588332]])&&allParts===114&&allBytes===33665062&&allEncoded===6714624,"complete exhaustive three-window exact census");
 const oldDriver=old["receive.py"],a=oldDriver.indexOf("def receive("),b=oldDriver.indexOf("def main():");need(a>0&&b>a,"whole original receive/main boundaries");
 files["receive.py"]=edit(oldDriver,[
 ['"""Receive one fixed native3908 ZIP and its complete report metadata only."""','"""Recover all original native3908 reports in three fixed bounded windows."""',"scope"],
 ["Native3908 original metadata receiver: ","Native3908 original report window receiver: ","error-scope"],
 ['"heptatorch.main3908.metadata-receiver-source-lock.v1"','"heptatorch.main3908.original-native-report-window.source-lock.v1"',"lock-schema"],
 [oldDriver.slice(a,b),I.complete_templates.driver_functions,"complete-receive-and-window"],
 [oldDriver.slice(b),I.complete_templates.driver_main,"complete-main"]],"receive.py");
 const oldSchema="heptatorch.main3870.streamed-linker.complete-attempted-native-evidence-archive.v1",newSchema="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1";
 files["archive_reader.py"]=edit(I.complete_original_archive_reader_source,[
 ['require(archive["schema"] == "'+oldSchema+'"','require(archive["schema"] == "'+newSchema+'"',"actual-schema"],
 ['archive = dict(schema="'+oldSchema+'",','archive = dict(schema="'+newSchema+'",',"control-schema"],
 ['schema="heptatorch.main3870.actual48-8.complete-tar-readback.v1"','schema="heptatorch.main3908.original-native-report-window.complete-tar-readback.v1"',"report-schema"]],"archive_reader.py");
 const original=I.complete_original_native_archive_source,start=original.indexOf("def ranges(raw):"),end=original.indexOf("def export_reports(root, artifact):"),T=I.complete_templates.transport;
 need(start>0&&end>start&&original.slice(start,end)===T.complete_unchanged_original_functions,"whole original ranges encode chunks unchanged");
 files["transport.py"]=T.header+original.slice(start,end)+T.tail;
 ledgers["transport.py"]={complete_original_native_archive:original,complete_original_functions:original.slice(start,end),complete_new_header:T.header,complete_new_tail:T.tail,complete_current:files["transport.py"],all_three_original_function_bodies_unchanged:true};
 for(const name of ["original_controller.py","original_download.py","original_zip.py","original-run.json","original-jobs.json","original-artifacts.json"])files[name]=old[name];
 files["original_archive_reader.py"]=I.complete_original_archive_reader_source;files["original-native-archive.py"]=original;
 files["original-complete-archive.json"]=I.complete_original_archive_manifest_raw;files["original-complete-export-plan.json"]=I.complete_original_export_plan_raw;
 const fixedPlan={schema:"heptatorch.main3908.original-native-report-windows.v1",original_export_plan:pin(I.complete_original_export_plan_raw),original_archive_manifest:pin(I.complete_original_archive_manifest_raw),window_count:3,complete_windows:windows,complete_union:{files:85,parts:114,raw_bytes:33665062,original_encoded_characters:6714624},original_inline_global_failure_preserved:true,original_per_window_global_cap:4194304,maximum_original_report_encoded_characters_per_window:3145728,maximum_receiver_metadata_encoded_characters_per_window:1048576,all_original_reports_preserved_once:true,whole_file_windows:true,new_receiver_encoded_counts_are_measured_before_any_emission:true};
 files["fixed-window-plan.json"]=pretty(fixedPlan);
 const oldContract=JSON.parse(old["contract.json"]),contract=JSON.parse(old["contract.json"]);
 Object.assign(contract,{schema:"heptatorch.main3908.original-native-report-window.contract.v1",original_archive_manifest:pin(files["original-complete-archive.json"]),original_export_plan:pin(files["original-complete-export-plan.json"]),fixed_window_plan:pin(files["fixed-window-plan.json"]),gzip:manifest.archive,complete_original_archive_files:3480,complete_original_payload_bytes:586145026,exact_complete_TAR_bytes:590919680,fixed_windows:3,metadata_only_actual_receipt:I.metadata_actual_receipt,metadata_only_actual_ready:I.metadata_actual_ready,complete_TAR_header_payload_mode_order_zero_padding_and_EOF_required:true,original_encoded_part_identities_required_unchanged:true,runtime_qualification:false,archived_code_executed:false,native_or_Torch_reexecution_permitted:false,source_only_preparation:true});
 Object.assign(contract.limits,{metadata_raw_part_bytes:675000,original_report_raw_part_bytes:900000,maximum_original_report_encoded_characters_per_window:3145728,maximum_receiver_metadata_encoded_characters_per_window:1048576,maximum_materialized_TAR_bytes:8589934592});
 contract.already_received_whole_original_metadata_not_reexported={manifest:contract.original_archive_manifest,export_plan:contract.original_export_plan,complete_bytes_are_fixed_local_inputs:true,actual_ZIP_members_must_match_those_whole_bytes:true};
 need(same(contract.zip,{bytes:136846701,sha256:"a5458407f14324592fad68a8a03e9eeca8a0e6fc0409acdf8719dc24ed6b3093"})&&contract.artifact_id===17330789273,"fixed original artifact");
 for(const[k,v]of Object.entries(oldContract.limits))need(same(contract.limits[k],v),"every inherited original bound unchanged "+k);
 need(same(contract.original,oldContract.original)&&same(contract.ZIP_members,oldContract.ZIP_members),"complete original failed-run and three-member population unchanged");
 files["contract.json"]=pretty(contract);

 files["README.md"]="# Original3908 complete native report recovery\n\nThis read-only workflow recovers artifact 17330789273 from failed native run 50541854499, attempt 1, head 70104e04014a1e7523b84389d7058629495dc709. The original export failure remains a failure. No compiler, linker, application, Torch or archived program is executed.\n\nThe already received complete export plan contains 85 reports, 114 original UTF-8 streams, 33,665,062 raw bytes and 6,714,624 base64 characters before the index. Consecutive whole-file windows cover ordinals 0–19, 20–67 and 68–84 exactly once. Their original encoded totals are 3,085,004, 3,041,288 and 588,332. Each keeps the original 4 MiB encoded cap. Additional stricter allocations are 3 MiB for original reports and 1 MiB for new proof and inventory. Actual complete counts are measured before emission; any over-budget window fails with its proposed full inventory retained.\n\nEach window verifies the whole fixed ZIP and all three members, strict gzip CRC/ISIZE/EOF, then every one of the 3,480 original TAR files. The original parser checks exact PAX/header bytes, modes, every payload SHA, order, alignment, final zero padding and EOF. Original payload bytes total 586,145,026; the exact metadata-derived TAR extent is 590,919,680. Only the selected whole reports are extracted. Current extracted physical records are explicitly separate from original physical metadata.\n\nThe two original metadata files are complete fixed source inputs and must equal the ZIP members byte for byte; their already received bytes are referenced instead of printed repeatedly. All new proof files, including the entire 3,480-row TAR readback, are exported. Original report ranges, raw and compressed hashes, level-9 zlib bytes, encoded counts, roles and twelve-field chunks remain exact. Empty reports keep a complete nonempty zlib stream.\n\nThree matrix jobs run sequentially with fail-fast false. CPython 3.12.3 uses -I -S -B. Every complete source input is pinned. Receive and export are separate steps; export and artifact preservation run with always(). The uploaded artifact contains the full selected/proof/attempted-output tree. The original ZIP remains unchanged at artifact 17330789273; temporary ZIP/gzip/TAR cache is not uploaded again. Failure or cancellation never promotes qualification. Cancellation can prevent upload; absent windows remain unreceived.\n\nThis is source preparation only. No Python, original report payload, original ZIP/gzip/TAR, native or Torch has been executed or decoded by this preparation. Actual transport still requires independent source, process, ELF, stack and numerical qualification.\n";
 const lock={schema:"heptatorch.main3908.original-native-report-window.source-lock.v1",files:Object.fromEntries(Object.keys(files).sort().map(n=>[n,pin(files[n])])),archived_code_executed:false,native_reexecuted:false};
 files["source-lock.json"]=pretty(lock);
 const oldWFraw=old["hia-main3908-native-report-metadata-receive.yml"],oldWF=JSON.parse(oldWFraw),wf=JSON.parse(oldWFraw),wfEdits=[];
 need(pretty(oldWF)===oldWFraw,"complete original JSON/YAML workflow formatting");
 function set(path,value){let o=wf;for(const k of path.slice(0,-1))o=o[k];const key=path.at(-1),had=Object.prototype.hasOwnProperty.call(o,key),before=o[key];wfEdits.push({path,had,complete_before:before===undefined?null:before,complete_after:value});o[key]=value;}
 const expr=name=>"$"+"{{ "+name+" }}";
 set(["name"],"HIA original3908 complete native reports in three bounded windows");
 set(["on","push","paths"],[wfPath,ns+"/**"]);
 set(["jobs","receive","strategy"],{"fail-fast":false,"max-parallel":1,matrix:{window:[0,1,2]}});
 set(["jobs","receive","steps",0,"name"],"Checkout exact complete report-window sources");
 set(["jobs","receive","steps",0,"with","sparse-checkout"],ns+"\n"+wfPath);
 const PINS=Object.fromEntries(Object.entries(files).map(([name,raw])=>[ns+"/"+name,pin(raw)])),oldRun=wf.jobs.receive.steps[1].run,match=oldRun.match(/^PINS=.*$/m);
 need(match&&match.length===1,"entire original source-admission pin line");
 const newRun=oldRun.replace(match[0],"PINS="+JSON.stringify(PINS)).replace("PASS_COMPLETE_FIXED_NATIVE3908_METADATA_RECEIVER_SOURCE_ONLY","PASS_COMPLETE_FIXED_NATIVE3908_REPORT_WINDOW_SOURCE_ONLY");
 set(["jobs","receive","steps",1,"name"],"Admit all "+Object.keys(files).length+" complete fixed source and original metadata files");
 set(["jobs","receive","steps",1,"run"],newRun);
 const cli="python3.12 -I -S -B "+ns+"/receive.py --source-lock-sha256 "+pin(files["source-lock.json"]).sha256+" --window \""+expr("matrix.window")+"\" --output \"$RUNNER_TEMP/hia-main3908-original-reports-window-"+expr("matrix.window")+"\" --cache \"$RUNNER_TEMP/hia-main3908-original-reports-cache-"+expr("matrix.window")+"\" --phase ";
 set(["jobs","receive","steps",2,"name"],"Read whole original ZIP gzip TAR and this complete fixed report window");
 set(["jobs","receive","steps",2,"run"],"set -euo pipefail\n"+cli+"receive\n");
 set(["jobs","receive","steps",3,"name"],"Export every complete report proof and attempted failure within original bounds");
 set(["jobs","receive","steps",3,"run"],"set -euo pipefail\n"+cli+"export\n");
 set(["jobs","receive","steps",4,"name"],"Preserve every selected original proof and attempted failure byte");
 set(["jobs","receive","steps",4,"with","name"],"hia-main3908-original-reports-"+expr("matrix.window")+"-"+expr("github.run_id")+"-"+expr("github.run_attempt"));
 set(["jobs","receive","steps",4,"with","path"],expr("runner.temp")+"/hia-main3908-original-reports-window-"+expr("matrix.window"));
 const inverse=JSON.parse(pretty(wf));
 for(const e of [...wfEdits].reverse()){let o=inverse;for(const k of e.path.slice(0,-1))o=o[k];const key=e.path.at(-1);need(same(o[key],e.complete_after),"exact workflow field inverse "+e.path.join("."));if(e.had)o[key]=e.complete_before;else delete o[key];}
 need(pretty(inverse)===oldWFraw,"entire original workflow recovered");
 need(same(wf.permissions,{contents:"read",actions:"read"})&&wf.jobs.receive.steps.length===5&&wf.jobs.receive["timeout-minutes"]===20,"original permissions step count timeout");
 need(!wf.jobs.receive.env&&wf.jobs.receive.steps[3].if==="always()"&&wf.jobs.receive.steps[4].if==="always()","step token and always failure preservation");
 const production=Object.fromEntries(Object.entries(files).map(([name,raw])=>[ns+"/"+name,raw]));production[wfPath]=pretty(wf);
 ledgers.workflow={complete_original:oldWFraw,complete_current:production[wfPath],original:pin(oldWFraw),current:pin(production[wfPath]),edits:wfEdits,complete_field_forward:true,complete_field_inverse:true};
 const contractEdits=[];
 for(const key of Object.keys(contract)){if(key==="limits")continue;const had=Object.prototype.hasOwnProperty.call(oldContract,key);if(!had||!same(oldContract[key],contract[key]))contractEdits.push({path:[key],had,complete_before:had?oldContract[key]:null,complete_after:contract[key]});}
 for(const key of Object.keys(contract.limits)){const had=Object.prototype.hasOwnProperty.call(oldContract.limits,key);if(!had||!same(oldContract.limits[key],contract.limits[key]))contractEdits.push({path:["limits",key],had,complete_before:had?oldContract.limits[key]:null,complete_after:contract.limits[key]});}
 const contractForward=JSON.parse(old["contract.json"]),contractInverse=JSON.parse(files["contract.json"]);
 for(const e of contractEdits){let o=contractForward;for(const k of e.path.slice(0,-1))o=o[k];o[e.path.at(-1)]=e.complete_after;}
 for(const e of [...contractEdits].reverse()){let o=contractInverse;for(const k of e.path.slice(0,-1))o=o[k];const key=e.path.at(-1);need(same(o[key],e.complete_after),"whole contract field inverse "+e.path.join("."));if(e.had)o[key]=e.complete_before;else delete o[key];}
 need(pretty(contractForward)===files["contract.json"]&&pretty(contractInverse)===old["contract.json"],"both entire original contract transforms");
 ledgers.contract={complete_original:old["contract.json"],complete_current:files["contract.json"],edits:contractEdits,complete_forward:true,complete_inverse:true,entire_original_limits_unchanged:true,entire_original_run_and_artifact_unchanged:true,new_fields:Object.keys(contract).filter(k=>!(k in oldContract)),new_limit_fields:Object.keys(contract.limits).filter(k=>!(k in oldContract.limits))};
 return {schema:"heptatorch.main3908.original-native-report-window.complete-source-derivation.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",checks,complete_files:production,complete_file_identities:Object.fromEntries(Object.entries(production).map(([path,raw])=>[path,pin(raw)])),complete_ledgers:ledgers,complete_fixed_windows:fixedPlan,complete_input_pins:I.complete_input_pins,exact_original_TAR_extent:{files:3480,payload_bytes:payload,long_PAX_headers:longHeaders,payload_end:tarEnd,whole_TAR_bytes:tarBytes},original_metadata_actual_receipt:I.metadata_actual_receipt,Python_executed:false,original_report_payloads_received:false,original_ZIP_or_TAR_decoded:false,native_or_Torch_reexecuted:false,original_failure_reclassified:false,native_qualification:false};
}