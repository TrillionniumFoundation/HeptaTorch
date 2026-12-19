function generateCombined22OriginalReceipt(input,U){
const need=(x,m)=>{if(!x)throw Error(m);},J=x=>JSON.stringify(x,null,2)+"\n",E=x=>U.identity(x);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const oldns="tools/bool_not25_actual50411623228_receipt_v1",ns="tools/bool_ordinary57_native22_actual50419639592_receipt_v1";
const wfpath=".github/workflows/hia-bool-ordinary57-native22-original-archives-receipt.yml";
need(input.new_namespace===ns&&input.workflow_path===wfpath,"isolated fixed new namespace");
const donor=input.donor.complete_sources,base=JSON.parse(donor[oldns+"/contract.json"]),files={},originals={};
for(const[n,r]of Object.entries(input.originals)){
 const content=r.content??r.raw;need(eq(E(content),{bytes:r.bytes,sha256:r.sha256}),"complete original "+n);
 if(n!=="source-provenance.json")originals[n]={path:r.path,commit:r.ref??r.commit,blob:r.blob,...E(content),content};
}
const oc=JSON.parse(originals["contract.json"].content),run=JSON.parse(input.official.run.raw),jobs=JSON.parse(input.official.jobs.raw),arts=JSON.parse(input.official.artifacts.raw);
for(const k of["run","jobs","artifacts"])need(eq(E(input.official[k].raw),{bytes:input.official[k].bytes,sha256:input.official[k].sha256}),"whole official "+k);
need(run.id===50419639592&&run.head_sha==="665af54df3d146bd48b41fa6cb0774b9f5b0d05e"&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","original terminal");
need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===155566441972&&arts.total_count===2&&arts.artifacts.length===2,"complete original pages");
need(eq(E(input.original_log.raw),{bytes:2038541,sha256:"b2e0df9806d8497eb3cf2ac1e116f0dbb4e2ad06587bc72a6e50843e1a37bb0c"}),"whole original terminal log");
const ap=input.archive_stdout.find(r=>r.value.status==="PASS_COMPLETE_NATIVE_EVIDENCE_TAR_READBACK"),na=input.archive_stdout.find(r=>r.value.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE");
need(ap&&na&&input.original_log.raw.includes(ap.raw)&&input.original_log.raw.includes(na.raw),"complete actual archive stdout");
const source={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"},appns="tests/rankn_f32_dag22_bool_ordinary57_native3435_v1";
need(eq(oc.source,source),"exact original combined source");
const artifacts={};
for(const[role,id]of[["application",17284732135],["native",17283484235]]){
 const a=arts.artifacts.find(x=>x.id===id);need(a,"original artifact");
 artifacts[role]={id,name:a.name,zip:{bytes:a.size_in_bytes,sha256:a.digest.slice(7)},root:"/home/runner/work/_temp/hia-bool-ordinary57-3435-"+(role==="application"?"native22":"native"),zip_members:base.artifacts[role].zip_members,known_zip_member_pins:{}};
}
Object.assign(artifacts.application,{known_zip_member_pins:{"evidence.tar.xz":ap.value.archive,"manifest.json":ap.value.manifest,"checksums.json":ap.value.checksums},file_count:ap.value.file_count,file_bytes:ap.value.file_bytes,complete_original_archive_stdout:ap.value});
Object.assign(artifacts.native,{known_zip_member_pins:{"complete-evidence.tar.gz":na.value.archive},file_count:na.value.complete_files,complete_original_archive_stdout:na.value});
need(eq(artifacts.application.zip,{bytes:697004497,sha256:"20005c8653ac06ceaa085678038be5b0f1c032dbd17e668f66a5965e0027db93"})&&eq(artifacts.native.zip,{bytes:134226066,sha256:"cb4734acb0f24a53aedef0565b2c014ab59fc769a3fe31dfb3299a21a298318d"}),"both actual whole ZIPs");
need(ap.value.file_count===62983&&ap.value.file_bytes===3120968122&&na.value.complete_files===3175,"all original member populations");
const staged={};for(const[n,p]of Object.entries(oc.local_inputs))staged["staged-repository/"+appns+"/"+n]=p;
staged["staged-repository/"+appns+"/contract.json"]=E(originals["contract.json"].content);
for(const[n,p]of Object.entries(oc.original_stage_inputs))staged["staged-repository/"+n]=p;
staged["staged-repository/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]=E(originals["original-common.py"].content);
const prefix="heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435.";
const contract={schema:"heptatorch.combined22.original-archives.contract.v1",repository:base.repository,repository_id:base.repository_id,branch:run.head_branch,run_id:run.id,job_id:jobs.jobs[0].id,attempt:1,head:run.head_sha,workflow_id:run.workflow_id,original_workflow_path:run.path,source,original_application_namespace:appns,original_application_baseline:oc.baseline_commit,original_complete_step_outcomes:jobs.jobs[0].steps.map(s=>({number:s.number,name:s.name,status:s.status,conclusion:s.conclusion})),artifacts,limits:base.limits,private_root:artifacts.application.root+"-private",complete_staged_input_pins:staged,original_local_source_pins:oc.local_inputs,original_stage_pins:oc.original_stage_inputs,original_reference_contract:oc.reference,unchanged_original_native_limits:oc.native_gate.original_limits,original_image_limit_bytes:base.original_image_limit_bytes,native_images:oc.native_gate.image_paths,
application_members:["application/report.json","application/reference/report.json","application/native/report.json","application/pure/report.json","application/qualification/report.json","application/cold-binding/binding.json","application/processes/qualify/terminal.json","application/processes/qualify/runner.json","application/processes/qualify/runner.stdout","application/processes/qualify/runner.stderr","staged-repository/stage-custody.json"],native_members:base.native_members,
original_report_schemas:Object.fromEntries([["application","application"],["qualification","qualification"],["reference","reference"],["native","native"],["pure","native-pure"]].map(([a,b])=>[a,prefix+b+".v1"])),
old_failure:{status:"FAIL_BOUNDED_ACTUAL_APPLICATION",qualification_status:"FAIL_BOUNDED_ACTUAL_QUALIFICATION",native_executed:true,Torch_executed:true,exact_original_child_message:"actual Torch negative leaves the same unbound gradients as the native atomicity contract",exact_original_application_message:"complete successful original supervised process qualify",actual_first_case_and_values:null},
complete_original_terminal_log:{blob:input.original_log.blob,identity:E(input.original_log.raw)},
scope:{downloads_existing_archives_only:true,all_original_payloads_read_and_hashed:true,archived_code_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,changes_original_fixture:false,changes_original_fourteen_fields:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"}};
need(contract.application_members.length===base.limits.maximum_selected_files,"same eleven selected files");
files[ns+"/contract.json"]=J(contract);
for(const n of["ordinary_archive_reader.py","original_zip_receiver.py","original_download_codec.py"])files[ns+"/"+n]=donor[oldns+"/"+n];
const oldArchive=donor[oldns+"/archive_reader.py"],before='require(archive["schema"] == "heptatorch.bool3435_affinity.complete-attempted-native-evidence-archive.v1"',after='require(archive["schema"] == "heptatorch.boolordinary57_3435_affinity.complete-attempted-native-evidence-archive.v1"';
need(oldArchive.split(before).length===2&&!oldArchive.includes(after),"one exact archive schema");
const archive=oldArchive.replace(before,after);need(archive.replace(after,before)===oldArchive,"archive full inverse");
const gateLedger={before:E(oldArchive),after:E(archive),complete_before:oldArchive,complete_after:archive,edit:{offset:oldArchive.indexOf(before),before,after,schema_before:"heptatorch.bool3435_affinity.complete-attempted-native-evidence-archive.v1",schema_after:"heptatorch.boolordinary57_3435_affinity.complete-attempted-native-evidence-archive.v1"},whole_forward_and_global_inverse:true,whole_coordinate_inverse:true,all_other_bytes_unchanged:true,original_producer:E(originals["gate-archive.py"].content)};
files[ns+"/archive_reader.py"]=archive;files[ns+"/diagnose.py"]=input.complete_diagnostic_source;
const oldEvidence=JSON.parse(donor[oldns+"/source-evidence.json"]);
files[ns+"/source-evidence.json"]=J({schema:"heptatorch.combined22.original-archives.whole-source-evidence.v1",originals,helper_origins:oldEvidence.helper_origins,gate_reader_derivation:gateLedger,original_official_receipt:Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,{blob:input.official[k].blob,identity:E(input.official[k].raw)}])),original_complete_terminal_log:{blob:input.original_log.blob,identity:E(input.original_log.raw)},complete_original_archive_stdout:{application:ap,native:na},original_root_artifacts_summary:{blob:input.original_root_artifacts_snapshot.blob,identity:E(input.original_root_artifacts_snapshot.raw),raw:input.original_root_artifacts_snapshot.raw,scope:"Original root wrapper lacks total_count; the separately pinned full official endpoint supplies the complete admitted page."},Python_receiver_executed:false,native_or_Torch_executed:false});
files[ns+"/original-official.json"]=J({schema:"heptatorch.combined22.original-archives.original-official.v1",...Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,{raw:input.official[k].raw,identity:E(input.official[k].raw)}]))});

let receiver=donor[oldns+"/receive.py"];const originalReceiver=receiver,ledgers=[];
function edit(before,after,label,expectedCount){
 const count=receiver.split(before).length-1;
 need(count>0&&(expectedCount===undefined||count===expectedCount),"source edit "+label);
 const offsets=[];for(let at=0;(at=receiver.indexOf(before,at))!==-1;at+=before.length)offsets.push(at);
 const previous=receiver,next=receiver.split(before).join(after);
 need(next.split(after).join(before)===previous,"whole global inverse "+label);
 let restored=next;for(let i=offsets.length-1;i>=0;i--){const at=offsets[i]+i*(after.length-before.length);need(restored.slice(at,at+after.length)===after,"inverse coordinate");restored=restored.slice(0,at)+before+restored.slice(at+after.length);}
 need(restored===previous,"whole coordinate inverse "+label);
 ledgers.push({label,before_identity:E(previous),after_identity:E(next),before,after,occurrences:count,original_offsets:offsets,whole_global_inverse:true,whole_coordinate_inverse:true});receiver=next;
}
edit('"""Receive the two immutable failed Bool25 archives; execute no archived program."""','"""Read both immutable failed combined22 archives; execute no archived program."""',"doc",1);
edit(oldns,ns,"isolated namespace",1);
edit("fixed original Bool25 archive receipt","fixed original combined22 archive receipt","error label",1);
edit("heptatorch.bool25.","heptatorch.combined22.","distinct schemas");
edit("bool_original_receipt_","combined22_original_receipt_","module label",1);
edit('contract["run_id"] == 50411623228','contract["run_id"] == 50419639592',"exact source run",1);
edit("original_run_id=50411623228","original_run_id=50419639592","exact result run",1);
edit("155539228339","155566441972","exact original job");
edit("3ae87b3da2f15b868b42129f029454540bf30716","665af54df3d146bd48b41fa6cb0774b9f5b0d05e","exact original head");
edit("11275915","11275912","whole source bytes",1);
edit("b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72",source.sha256,"whole source SHA",1);
edit("one fixed original Bool3435 source and failed application","one fixed combined Bool and ordinary57 source and failed application","source scope",1);
edit("PASS_FIXED_ORIGINAL_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY","PASS_FIXED_ORIGINAL_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY","source status",1);
edit("PASS_FIXED_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY","PASS_FIXED_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY","check status",1);
edit("entire fixed original58216-member application manifest and observed3GB payload","entire fixed original62983-member application manifest and3120968122 payload bytes","original member count",1);
edit("heptatorch.bool-not25-affinity3435.actual-cold-binding.v1",prefix+"actual-cold-binding.v1","original binding schema",1);
const at=receiver.indexOf("def receive_application("),end=receiver.indexOf("def receive_native(",at);
need(at>=0&&end>at,"whole original application function");
edit(receiver.slice(at,end),input.complete_application_functions.trimStart(),"full report receipt and diagnostic",1);
edit("def receive_native(P, R, Q, A, contract, token, cache, output, provided, binding):","def receive_native(P, R, Q, A, contract, token, cache, output, provided, binding, native_external):","cross source records parameter",1);
const cross=[
'    original_root = contract["artifacts"]["native"]["root"]',
'    cross_archive = []',
'    for fact in native_external:',
'        prefix = original_root + "/"',
'        need(fact["path"].startswith(prefix), "one exact original native root")',
'        name = fact["path"][len(prefix):]',
'        Q.canonical_member(name)',
'        need(name in rows and fact["complete_original_record"] ==',
'             dict(identity=rows[name]["identity"], physical=rows[name]["physical"]),',
'             "every report-captured native source/image/phase matches the other complete archive")',
'        cross_archive.append(fact)',
'    images = {}',''].join("\n");
edit('    images = {}\n    original_root = contract["artifacts"]["native"]["root"]\n',cross,"cross archive exact records",1);
edit('        complete_original_phase_bindings=phase_bindings, selected_original_bytes=total,','        complete_original_phase_bindings=phase_bindings,\n        complete_cross_archive_report_records=cross_archive, selected_original_bytes=total,',"full cross archive report",1);
edit("        app, binding, diagnostic = receive_application(","        app, binding, diagnostic, native_external = receive_application(","four result binding",1);
edit("cache, output, args.native_zip, binding)","cache, output, args.native_zip, binding, native_external)","full native records argument",1);
edit("PASS_WHOLE_ORIGINAL_BOOL_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY","PASS_WHOLE_ORIGINAL_COMBINED22_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY","new receipt status",1);
edit('                      original_native_executed=False, original_Torch_executed=True)','                      original_native_executed=app["original_native_executed"],\n                      original_Torch_executed=app["original_Torch_executed"],\n                      original_qualification_status=app["original_qualification_status"])',"real original execution flags",1);
edit('            original_reference_status=result.get("original_reference_status"),','            original_qualification_status=result.get("original_qualification_status"),\n            original_reference_status=result.get("original_reference_status"),',"retain qualification failure status",1);
files[ns+"/receive.py"]=receiver;files[ns+"/README.md"]=input.complete_readme;
const pins=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,E(s)]));
files[ns+"/source-lock.json"]=J({schema:"heptatorch.combined22.original-archives.source-lock.v1",files:pins});
const lockHash=E(files[ns+"/source-lock.json"]).sha256;
const wf=JSON.parse(donor[".github/workflows/hia-bool25-original-archives-receipt.yml"]);
wf.name="Read complete original combined22 failure and all actual negative gradients";
wf.on.push.paths=[ns+"/**",wfpath];
const steps=wf.jobs.receive.steps;
steps[0].name="Checkout only the fixed read-only combined22 archive receiver";
steps[0].with["sparse-checkout"]=ns+"\n"+wfpath;
const env={COMBINED22_RECEIPT_ROOT:"\u0024{{ runner.temp }}/hia-combined22-original-receipt",COMBINED22_RECEIPT_CACHE:"\u0024{{ runner.temp }}/hia-combined22-original-receipt-cache"};
steps[1].env=env;
const allPins=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,E(s)]));
const pinLine=steps[1].run.split("\n").find(s=>s.startsWith("expected=json.loads("));
need(pinLine,"original whole workflow source gate");
steps[1].run=steps[1].run.replace(pinLine,"expected=json.loads("+JSON.stringify(JSON.stringify(allPins))+")");
for(const n of[1,2])steps[n].run=steps[n].run.split(oldns).join(ns).split("BOOL_RECEIPT_").join("COMBINED22_RECEIPT_").split("05bade9ef0973bd494867c32d214a1e963d1f6d5e852cd084465b16aa3858ec6").join(lockHash);
steps[1].run=steps[1].run.replace("PASS_FIXED_BOOL_RECEIPT_FULL_SOURCE_BYTES_ONLY","PASS_FIXED_COMBINED22_RECEIPT_FULL_SOURCE_BYTES_ONLY");
steps[2].name="Read both fixed original archives and emit all complete actual negative gradients";
steps[2].env={GH_TOKEN:"\u0024{{ secrets.GITHUB_TOKEN }}",...env};
steps[3].with.name="hia-combined22-original-receipt-\u0024{{ github.run_id }}-\u0024{{ github.run_attempt }}";
steps[3].with.path="\u0024{{ runner.temp }}/hia-combined22-original-receipt/";
files[wfpath]=J(wf);
let inverse=receiver;for(const r of ledgers.slice().reverse()){need(eq(E(inverse),r.after_identity),"whole inverse stage");inverse=inverse.split(r.after).join(r.before);need(eq(E(inverse),r.before_identity),"whole inverse predecessor");}
need(inverse===originalReceiver,"entire original receiver recovered");
return {schema:"heptatorch.combined22.original-archives.complete-generation.v1",files,
 complete_receiver_derivation:{original:E(originalReceiver),candidate:E(receiver),edits:ledgers,whole_global_and_coordinate_inverse:true},
 complete_gate_reader_derivation:gateLedger,unchanged_limits:base.limits,
 unchanged_archive_helpers:["ordinary_archive_reader.py","original_zip_receiver.py","original_download_codec.py"],
 whole_original_source_pin:source,prospective_only:true,Python_executed:false,original_archives_received:false,native_or_Torch_executed:false};
}
