function buildMain3908Original48MetadataReceiver(I,U){
"use strict";
const checks=[],edits=[];
const fail=(why)=>{throw Error("main3908 new original48 metadata source: "+why);};
const need=(ok,label)=>{if(!ok)fail(label);checks.push(label);};
const canon=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canon).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";
const same=(a,b)=>canon(a)===canon(b);
const json=v=>JSON.stringify(v,null,2)+"\n";
need(I.schema==="heptatorch.main3908.original48.metadata-receiver-derivation-input.v1","exact complete source input schema");
need(I.actual_metadata_reception_executed===false&&I.actual_TAR_decoding_executed===false,"source only; no actual archive claimed");
const old=I.original_receiver.complete_files,oldWF=JSON.parse(old["workflow.yml"]),oldContract=JSON.parse(old["contract.json"]);
const oldPins=JSON.parse(oldWF.jobs.receive.steps[1].run.match(/^PINS=(.+)$/m)[1]);
for(const [name,raw]of Object.entries(old))if(name!=="workflow.yml")need(same(U.identity(raw),oldPins[I.original_receiver.namespace+"/"+name]),"whole original receiver pin: "+name);
const run=JSON.parse(I.complete_official.run),jobs=JSON.parse(I.complete_official.jobs),artifacts=JSON.parse(I.complete_official.artifacts),fixed=I.fixed_original;
need(run.id===fixed.run_id&&run.head_sha===fixed.head&&run.run_attempt===1&&run.workflow_id===fixed.workflow_id&&run.path===fixed.path&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","complete original successful run binding");
need(jobs.total_count===1&&jobs.jobs.length===1,"complete original single job");
const job=jobs.jobs[0],artifact=artifacts.artifacts[0];
need(job.id===fixed.job_id&&job.run_id===fixed.run_id&&job.head_sha===fixed.head&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","complete original successful job binding");
need(same(job.steps.filter(s=>s.conclusion==="skipped").map(s=>s.number),[18])&&job.steps.every(s=>s.status==="completed"&&s.conclusion===(s.number===18?"skipped":"success")),"all actual original steps; only retry18 skipped");
need(artifacts.total_count===1&&artifacts.artifacts.length===1&&artifact.id===17332949059&&artifact.name==="hia-main3908-call-forwarders-50545500536-1"&&artifact.size_in_bytes===I.fixed_zip.bytes&&artifact.digest==="sha256:"+I.fixed_zip.sha256&&artifact.expired===false&&artifact.workflow_run.id===fixed.run_id&&artifact.workflow_run.head_sha===fixed.head,"whole official original artifact identity");
const producer=JSON.parse(I.original_producer.complete_window_contract);
need(same(U.identity(I.original_producer.complete_archive_writer),producer.local_inputs["archive_windows.py"]),"full unchanged actual archive writer");
need(same(producer.original_limits,{raw_part_bytes:900000,raw_stream_bytes:1048576,global_encoded_characters:4194304,chunk_characters:16384,whole_file_bytes:16777216,whole_selected_bytes:67108864}),"all original producer report bounds retained");
need(I.fixed_TAR_member_count===4467&&I.fixed_windows.length===2,"exact actual log population; no assumed application file census");
need(I.complete_official.job_log.includes(I.fixed_gzip.sha256)&&I.complete_official.job_log.includes(I.fixed_collection.sha256)&&I.fixed_windows.every(w=>I.complete_official.job_log.includes(w.identity.sha256)),"fixed gzip, collection and both native windows occur in complete original log");
let driver=old["receive.py"];
function change(label,before,after,count=1){
 const offsets=[];let at=0;while((at=driver.indexOf(before,at))!==-1){offsets.push(at);at+=before.length;}
 need(before.length>0&&before!==after&&offsets.length===count,"exact original edit coordinate/count: "+label);
 const beforeIdentity=U.identity(driver);driver=driver.split(before).join(after);
 edits.push({label,before,after,occurrences:count,original_offsets:offsets,before_identity:beforeIdentity,after_identity:U.identity(driver)});
}
change("separate original48 receiver description",
 '"""Receive one fixed native3908 ZIP and its complete report metadata only."""',
 '"""Receive the fixed successful3908 original48 ZIP metadata, without opening its TAR."""');
change("separate receiver error prefix","Native3908 original metadata receiver: ","Native3908 original48 metadata receiver: ");
change("separate exact source-lock schema","heptatorch.main3908.metadata-receiver-source-lock.v1","heptatorch.main3908.original48.metadata-receiver-source-lock.v1");
change("successful original run remains distinct from original inline refusal",
 'fixed["path"], "push", "completed", "failure"), "exact original failed run")',
 'fixed["path"], "push", "completed", "success"), "exact original successful run")');
change("successful original complete job",
 'and job["status"] == "completed" and job["conclusion"] == "failure", "exact original failed job")',
 'and job["status"] == "completed" and job["conclusion"] == "success", "exact original successful job")');
change("all actual completed steps with only retry18 skipped",
 '    need([s["number"] for s in job["steps"] if s["conclusion"] == "failure"] == [13]\n         and all(next(s for s in job["steps"] if s["number"] == n)["conclusion"] == "success"\n                 for n in range(5, 13)), "native phases passed; inline export failure preserved")',
 '    need([s["number"] for s in job["steps"]] == fixed["complete_step_numbers"]\n         and all(s["status"] == "completed" and s["conclusion"] ==\n                 ("skipped" if s["number"] in fixed["skipped_steps"] else "success")\n                 for s in job["steps"]), "all exact successful original steps; only upload retry skipped")');
change("complete original window metadata helper",
 '\ndef receive(R, D, Z, contract, output, cache):',
 I.complete_new_metadata_helper+'\ndef receive(R, D, Z, contract, output, cache):');
change("complete expanded ZIP aggregate bound",
 '    table = {row["name"]: row for row in rows}\n',
 '    table = {row["name"]: row for row in rows}\n    need(sum(row["expanded"] for row in rows) <= contract["limits"]["maximum_expanded_ZIP_total_bytes"],\n         "all original ZIP members together obey unchanged expanded ZIP bound")\n');
change("read and bind the eight whole original metadata members while ZIP is open",
 '        plan_raw = archive.read("complete-export-plan.json")\n',
 '        plan_raw = archive.read("complete-export-plan.json")\n        metadata_raw, known, window_summary = complete_window_metadata(\n            R, D, contract, archive, archive_raw, plan_raw, table)\n');
change("all original full archive unchanged predicates",
 '         and archived["independent_every_payload_readback"] is True\n         and archived["earlier_failure_conclusions_changed"] is False\n',
 '         and archived["independent_every_payload_readback"] is True\n         and archived["all_original_payloads_unchanged"] is True\n         and archived["qualification"] == "HOLD"\n         and archived["earlier_failure_conclusions_changed"] is False\n');
change("all eleven identities from exact whole original metadata and actual official windows",
 '    known = {"complete-archive.json": identity(archive_raw), "complete-export-plan.json": identity(plan_raw),\n             "complete-evidence.tar.gz": archived["archive"]}\n',
 '    need(set(known) == set(contract["ZIP_members"]), "all eleven original ZIP identities explicitly bound")\n');
change("all eleven complete members",
 '"whole original ZIP, all three complete members, CRC and deflate EOF"',
 '"whole original ZIP, all eleven complete members, CRC and deflate EOF"');
change("retain all eight metadata original byte strings",
 '    R.write_raw(output / "original-complete-export-plan.json", plan_raw)\n',
 '    R.write_raw(output / "original-complete-export-plan.json", plan_raw)\n    for name, value in metadata_raw.items():\n        if name not in ("complete-archive.json", "complete-export-plan.json"):\n            R.write_raw(output / ("original-" + name.replace("/", "__")), value)\n');

change("bind full original manifest population and record only actual metadata census",
 '        original[name] = row\n    need(plan["schema"]',
 '        original[name] = row\n    need(len(original) == contract["original_TAR_member_count"]\n         and list(original) == sorted(original), "whole original manifest population and canonical original order")\n    app_prefix = "applications/step16x2/"\n    app_groups = {}\n    for name, row in original.items():\n        if name.startswith(app_prefix):\n            group = name[len(app_prefix):].split("/", 1)[0]\n            fact = app_groups.setdefault(group, dict(files=0, declared_bytes=0))\n            fact["files"] += 1\n            fact["declared_bytes"] += row["identity"]["bytes"]\n    need(app_groups, "original application subtree appears in the complete manifest")\n    need(plan["schema"]');
change("exact new metadata receipt schema",
 'schema="heptatorch.main3908.complete-native-report-metadata-receipt.v1"',
 'schema="heptatorch.main3908.original48.complete-report-metadata-receipt.v1"');
change("preserve complete window binding and explicit application pending scope",
 '        original_run=contract["original"], complete_ZIP=contract["zip"],\n',
 '        original_run=contract["original"], complete_ZIP=contract["zip"],\n        complete_original_window_metadata=window_summary,\n        original_application_prefix=app_prefix,\n        application_manifest_groups=app_groups,\n        original_TAR_payload_bytes_declared=sum(row["identity"]["bytes"] for row in original.values()),\n        application_manifest_count=sum(row["files"] for row in app_groups.values()),\n        actual_application_case_files_received=False,\n');
change("all eight complete selected metadata files",
 '        full_original_qualification=False, complete_selected_file_count=2,\n        complete_selected_bytes=len(archive_raw) + len(plan_raw), runtime_qualified=False)',
 '        full_original_qualification=False, complete_selected_file_count=len(metadata_raw),\n        complete_selected_bytes=sum(len(value) for value in metadata_raw.values()), runtime_qualified=False)');
change("exact new receiver contract schema",
 'heptatorch.main3908.complete-native-report-metadata-receive.v1',
 'heptatorch.main3908.original48.complete-report-metadata-receive.v1');
change("source branch and exact successful original run",
 '"exact repository, source branch and fixed original failed run"',
 '"exact repository, source branch and fixed successful original run"');
change("isolated new output","hia-main3908-original-metadata-receipt","hia-main3908-original48-metadata-receipt");
change("isolated new cache","hia-main3908-original-metadata-cache","hia-main3908-original48-metadata-cache");
change("separate actual metadata failure status","FAIL_ORIGINAL_MAIN3908_METADATA_RECEIPT","FAIL_ORIGINAL_MAIN3908_ORIGINAL48_METADATA_RECEIPT");
let restored=driver;
for(const edit of edits.slice().reverse()){
 need(restored.split(edit.after).length-1===edit.occurrences,"entire inverse occurrence: "+edit.label);
 restored=restored.split(edit.after).join(edit.before);
 need(same(U.identity(restored),edit.before_identity),"entire original body after inverse: "+edit.label);
}
need(restored===old["receive.py"],"complete original metadata receiver restored byte for byte");
const contract=JSON.parse(old["contract.json"]);
contract.schema="heptatorch.main3908.original48.complete-report-metadata-receive.v1";
contract.original={...fixed,complete_step_numbers:job.steps.map(s=>s.number)};
contract.artifact_id=artifact.id;contract.artifact_name=artifact.name;contract.zip=I.fixed_zip;
contract.ZIP_members=["complete-evidence.tar.gz","complete-archive.json","complete-export-plan.json","original-inline.stdout","original-inline.stderr","original-inline-attempt.json","windows/window-0000-index.json","windows/window-0000.log","windows/window-0001-index.json","windows/window-0001.log","complete-window-collection.json"];
contract.limits.whole_ZIP_bytes=I.fixed_zip.bytes;
contract.metadata_members={"complete-archive.json":16777216,"complete-export-plan.json":1048576,"complete-window-collection.json":1048576,"original-inline-attempt.json":1048576,"windows/window-0000-index.json":65536,"windows/window-0001-index.json":65536,"original-inline.stdout":0,"original-inline.stderr":0};
contract.original_gzip=I.fixed_gzip;contract.original_collection=I.fixed_collection;
contract.original_window_logs=I.fixed_windows;contract.original_TAR_member_count=I.fixed_TAR_member_count;
contract.original_report_limits=producer.original_limits;contract.original_window_limits=producer.window_limits;
contract.actual_producer_sources={publication:I.original_producer.publication,complete_archive_writer:U.identity(I.original_producer.complete_archive_writer),complete_window_contract:U.identity(I.original_producer.complete_window_contract)};
contract.scope="Entire fixed successful3908 ZIP and eight complete original metadata members only. Both original windows contain native reports; all96 application-case payloads remain in the unexpanded original TAR. Complete manifest determines later exact member selection and bounded windows. No archived program or native process is executed.";
contract.original_inline_global_refusal_preserved=true;
contract.actual_TAR_payload_reports_received=false;contract.actual_application_payload_received=false;
contract.runtime_qualified=false;
for(const [key,val]of Object.entries(oldContract.limits))if(key!=="whole_ZIP_bytes")need(contract.limits[key]===val,"unchanged original receiver limit: "+key);
const readme=[
"# Fixed successful3908 native and original48 report metadata",
"",
"This separate receiver binds original run50545500536, job155962646572, attempt1, source d55c09edd8c77e1924d14a832266094072d8769e, and artifact17332949059. It verifies the entire174544980-byte original ZIP, every central/local/descriptor extent, all eleven original members, complete CRC32/SHA-256 and raw-deflate EOF. It does not open the gzip/TAR payload.",
"",
"Eight metadata files are retained byte for byte: complete archive manifest, native export plan, original inline attempt, both original window indices, complete window collection, and both full empty original stdout/stderr files. The two native window logs and compressed TAR are checked as whole ZIP members; their bodies are not substituted for complete application files.",
"",
"The successful producer deliberately preserved its original6732888-character global native-report export refusal against4194304. The two bounded native windows did not include application-case bodies. All96 application cases and their supporting files are inside the original complete TAR; the entire4467-member manifest must establish their actual path, byte and identity census before the later fixed full-payload receiver is prepared. No application-file count or numerical qualification is inferred from the job's success.",
"",
"The three original download, ZIP and export helpers remain byte-identical. Native, Torch, compiler and archived source execution are absent. CPython3.12.3 only executes this fixed receiver and those fixed helpers; the retained original producer writer is compiled for syntax only.",
"",
"All original16MiB metadata-member,64MiB selected,256-file,402MiB raw-export,1MiB stream,16KiB chunk and4MiB total encoded export limits remain. The fixed ZIP byte extent changes only to this independent original artifact. The existing512MiB expanded ZIP bound is additionally checked on the sum of all eleven members. Any refusal retains the complete artifact and full failure; no report is truncated. Both source/official before-and-after custody and full ZIP final readback are required.",
"",
"The five-step workflow checks all current source pins, receives once, always attempts bounded export, and always uploads the complete receipt and original ZIP cache. It is a read-only Actions consumer with contents/actions read permissions. Root alone publishes refs.",
"",
"Status before execution: SOURCE_PREPARATION_ONLY. Actual metadata receipt, TAR payload receipt, ELF/stack/application semantics and complete qualification remain pending."
].join("\n")+"\n";
const files={
 "receive.py":driver,
 "contract.json":json(contract),
 "original_controller.py":old["original_controller.py"],
 "original_download.py":old["original_download.py"],
 "original_zip.py":old["original_zip.py"],
 "original-run.json":I.complete_official.run,
 "original-jobs.json":I.complete_official.jobs,
 "original-artifacts.json":I.complete_official.artifacts,
 "original-archive-writer.py":I.original_producer.complete_archive_writer,
 "original-window-contract.json":I.original_producer.complete_window_contract,
 "README.md":readme
};
const lock={schema:"heptatorch.main3908.original48.metadata-receiver-source-lock.v1",files:{}};
for(const[name,raw]of Object.entries(files))lock.files[name]=U.identity(raw);
files["source-lock.json"]=json(lock);

const wf=JSON.parse(old["workflow.yml"]);
wf.name="HIA fixed successful3908 complete native and original48 artifact metadata";
wf.on.push.paths=[I.workflow_path,I.namespace+"/**"];
wf.jobs.receive.steps[0].with["sparse-checkout"]=I.namespace+"\n"+I.workflow_path;
wf.jobs.receive.steps[1].name="Admit all twelve complete source files with exact CPython";
const pins={};for(const[name,raw]of Object.entries(files))pins[I.namespace+"/"+name]=U.identity(raw);
wf.jobs.receive.steps[1].run=wf.jobs.receive.steps[1].run.replace(/^PINS=.+$/m,"PINS="+JSON.stringify(pins))
 .replace("PASS_COMPLETE_FIXED_NATIVE3908_METADATA_RECEIVER_SOURCE_ONLY","PASS_COMPLETE_FIXED_NATIVE3908_ORIGINAL48_METADATA_SOURCE_ONLY");
const oldLock=U.identity(old["source-lock.json"]).sha256,newLock=U.identity(files["source-lock.json"]).sha256;
for(const index of [2,3]){
 const step=wf.jobs.receive.steps[index];
 need(step.run.includes(oldLock)&&step.run.includes(I.original_receiver.namespace),"original complete receive/export command retained");
 step.run=step.run.split(I.original_receiver.namespace).join(I.namespace).split(oldLock).join(newLock)
  .split("hia-main3908-original-metadata-receipt").join("hia-main3908-original48-metadata-receipt")
  .split("hia-main3908-original-metadata-cache").join("hia-main3908-original48-metadata-cache");
}
wf.jobs.receive.steps[2].name="Verify the entire fixed eleven-member ZIP and receive eight complete original metadata files";
wf.jobs.receive.steps[3].name="Export every complete original metadata file and success or failure report";
wf.jobs.receive.steps[4].with.name="hia-main3908-original48-report-metadata-$"+"{{ github.run_id }}-$"+"{{ github.run_attempt }}";
wf.jobs.receive.steps[4].with.path="$"+"{{ runner.temp }}/hia-main3908-original48-metadata-receipt\n$"+"{{ runner.temp }}/hia-main3908-original48-metadata-cache";
need(same(wf.permissions,{contents:"read",actions:"read"})&&!wf.jobs.receive.env&&wf.jobs.receive.steps.length===5,"same read-only five-step workflow without job context substitution");
need(wf.jobs.receive.steps[2].env.GH_TOKEN==="$"+"{{ github.token }}"&&!wf.jobs.receive.steps[3].env,"token in receive step only");
need(wf.jobs.receive.steps[3].if==="always()"&&wf.jobs.receive.steps[4].if==="always()","complete export and artifact preservation on success or failure");
need(wf.jobs.receive["timeout-minutes"]===oldWF.jobs.receive["timeout-minutes"]&&wf.jobs.receive["runs-on"]===oldWF.jobs.receive["runs-on"],"unchanged runner and timeout");
need(wf.jobs.receive.steps[0].uses===oldWF.jobs.receive.steps[0].uses&&wf.jobs.receive.steps[4].uses===oldWF.jobs.receive.steps[4].uses,"both immutable action commits unchanged");
const repoFiles={};for(const[name,raw]of Object.entries(files))repoFiles[I.namespace+"/"+name]=raw;
repoFiles[I.workflow_path]=json(wf);
need(Object.keys(repoFiles).length===13&&Object.keys(pins).length===12&&Object.keys(lock.files).length===11,"complete13 production files and12 workflow pins");
for(const[name,raw]of Object.entries(files)){
 need(same(pins[I.namespace+"/"+name],U.identity(raw)),"whole workflow pin equals complete production: "+name);
 if(name!=="source-lock.json")need(same(lock.files[name],U.identity(raw)),"whole locked source equals complete production: "+name);
}
for(const name of["original_controller.py","original_download.py","original_zip.py"])need(files[name]===old[name],"byte-identical original helper: "+name);
const originalPrefixes={};
for(const name of["original_controller.py","original_download.py","original_zip.py"])originalPrefixes[name]=U.identity(files[name]);
const report={
 schema:"heptatorch.main3908.original48.metadata-receiver-source-result.v1",
 status:"PASS_COMPLETE_ORIGINAL_SOURCE_DERIVATION_AND_FIXED_METADATA_BINDINGS_ONLY",
 checks:checks.length,complete_checks:checks,
 complete_original_receiver:U.identity(old["receive.py"]),
 complete_current_receiver:U.identity(driver),
 complete_driver_edits:edits,
 complete_original_driver_restored:restored===old["receive.py"],
 complete_original_contract:old["contract.json"],
 complete_current_contract:files["contract.json"],
 complete_original_workflow:old["workflow.yml"],
 complete_current_workflow:repoFiles[I.workflow_path],
 original_helpers_unchanged:originalPrefixes,
 original_receiver_limits:oldContract.limits,current_receiver_limits:contract.limits,
 only_fixed_ZIP_extent_changed:true,
 complete_original_official_identities:Object.fromEntries(Object.entries(I.complete_official).map(([k,v])=>[k,U.identity(v)])),
 complete_original_actual_producer:contract.actual_producer_sources,
 original_successful_run:fixed,
 original_global_native_export_failure_preserved:true,
 complete_original_ZIP_member_names:contract.ZIP_members,
 complete_selected_metadata_names:Object.keys(contract.metadata_members),
 complete_selected_metadata_count:8,
 original_TAR_member_count:4467,
 actual_application_payload_file_count:null,
 actual_metadata_bytes_received:false,
 actual_archive_decoded:false,actual_Python_executed:false,
 archived_code_executed:false,native_executed:false,Torch_executed:false,
 full_original_qualification:false,
 complete_production_roster:Object.entries(repoFiles).map(([path,raw])=>({path,identity:U.identity(raw)}))
};
return{complete_files:repoFiles,report};
}
