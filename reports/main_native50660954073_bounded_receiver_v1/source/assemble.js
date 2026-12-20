function assembleMainNativeReportReceiver(input,U,G){
 const checks=[];
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 const id=raw=>U.identity(raw), canon=v=>JSON.stringify(v), raw=v=>JSON.stringify(v,null,2)+"\n";
 need(input.schema==="heptatorch.main-native506609.source-assembly-input.v1","fixed source assembly input");
 const sources={};
 for(const row of input.complete_inputs){
  need(typeof row.raw==="string","whole text "+row.name);
  need(id(row.raw).bytes===row.bytes&&id(row.raw).sha256===row.sha256&&G(row.raw,U)===row.blob_sha,"whole triple identity "+row.name);
  need(!Object.hasOwn(sources,row.name),"unique input "+row.name);sources[row.name]=row.raw;
 }
 const original=JSON.parse(sources["original-run.json"]),jobs=JSON.parse(sources["original-jobs.json"]),
  artifacts=JSON.parse(sources["original-artifacts-http.json"]),commit=JSON.parse(sources["original-commit.json"]);
 need(original.id===50660954073&&original.run_attempt===1&&original.head_sha==="ad6b96d378ae9134e728368dee63638172500665"&&original.status==="completed"&&original.conclusion==="success","fixed successful main original run");
 need(original.path===".github/workflows/native.yml"&&original.event==="push"&&original.workflow_id===419308369,"original workflow identity");
 need(commit.sha===original.head_sha&&commit.tree.sha==="823c66335d96d989dc88d5ba03d24241d8889013","whole original Git commit/tree");
 need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===156331749864&&jobs.jobs[0].steps.length===115,"entire original one-job 115-step census");
 for(const s of jobs.jobs[0].steps)need(s.status==="completed"&&s.conclusion==="success","metadata-only completed step "+s.number);
 need(artifacts.total_count===14&&artifacts.artifacts.length===14,"whole original14 artifact HTTP population");
 const target=artifacts.artifacts.filter(x=>x.id===17389352234);
 need(target.length===1,"only target report artifact");
 need(target[0].name==="native-reports-50660954073-1-native"&&target[0].size_in_bytes===6309183&&
  target[0].digest==="sha256:89e4d73aee5b55a6a29ddceca18766f3e6512e7274b693b895a4c22f62f5c8bd"&&!target[0].expired,"fixed whole compact report ZIP");
 need(target[0].workflow_run.id===original.id&&target[0].workflow_run.head_sha===original.head_sha&&target[0].workflow_run.head_branch==="main","original artifact main provenance");
 const required=[...new Set([...sources["original-native-workflow.yml"].matchAll(/tools\/emit_ci_report\.py (build\/[A-Za-z0-9_.-]+\.json)(?:\s|$)/g)].map(x=>x[1].slice(6)))].sort();
 const additional=["alpha-semantics.json","layout-semantics.json","pytorch-native-linked.json","pytorch-monolithic.json","hosted-tensor-composition.json","pytorch-session-modular.json","pytorch-session-monolithic.json","hosted-persistent-session-oracle.json","pytorch-install.json"];
 need(required.length===53&&new Set(required.concat(additional)).size===62,"53 original envelopes plus9 oracle reports");
 for(const name of additional)need(sources["original-native-workflow.yml"].includes("build/"+name),"literal original additional report "+name);
 need(sources["original-native-workflow.yml"].includes("path: build/*.json")&&sources["original-native-workflow.yml"].includes("name: native-reports-${{ github.run_id }}-${{ github.run_attempt }}-${{ github.job }}"),"original upload is only complete root JSON report bytes");
 const parent=JSON.parse(sources["parent-contract.json"]),limitRaw=raw(parent.limits);
 for(const [k,v]of Object.entries({maximum_encoded_characters:4194304,raw_part_bytes:675000,maximum_stream_bytes:1048576,maximum_selected_member_bytes:16777216,maximum_selected_total_bytes:67108864,maximum_export_files:256}))
  need(parent.limits[k]===v,"unchanged limit "+k);
 const copied=["original-native-workflow.yml","original-collect-ci-reports.py","original-run.json","original-jobs.json","original-commit.json","original-artifacts-http.json","original_controller.py","original_download.py","original_zip.py"];
 const files={};for(const name of copied)files[name]=sources[name];
 files["original-limits.json"]=limitRaw;files["receive.py"]=sources["receive.py"];files["check.py"]=sources["check.py"];
 const contract={
  schema:"heptatorch.main-native506609.fixed-report-ZIP-windows.v1",
  repository:"TrillionniumFoundation/HeptaTorch",
  original:{run_id:50660954073,job_id:156331749864,attempt:1,head:original.head_sha,tree:commit.tree.sha,workflow:".github/workflows/native.yml",conclusion:"success"},
  artifact_id:17389352234,artifact_name:target[0].name,
  zip:{bytes:6309183,sha256:target[0].digest.slice(7)},
  limits:parent.limits,maximum_original_members:256,maximum_whole_expanded_bytes:268435456,
  window_part_ranges:[[0,4],[4,8],[8,10]],whole_part_count:10,
  maximum_process_address_space_bytes:536870912,
  whole_ZIP_read_strategy:"fixed6.3MB bytes after streamed authenticated download; strict bounded per-member deflate and disk retention; no mmap",
  required_envelope_reports:required,additional_required_reports:additional,
  complete_original_source_bindings:Object.fromEntries(copied.map(name=>[name,id(sources[name])])),
  complete_original_limits_source:{blob_sha:input.complete_inputs.find(x=>x.name==="parent-contract.json").blob_sha,...id(sources["parent-contract.json"])},
  inherited_limits_interpretation:"Original 675k/1MiB/4MiB/16MiB/64MiB/256-file transport gates remain exact. New whole report ZIP is exactly6309183B and complete expanded bytes are additionally capped256MiB.",
  original_report_manifest_schema:"heptatorch.ci-report-artifact.v1",
  original_report_manifest_complete_keys:13,
  artifact_HTTP_fields_preserved_including_node_id:true,
  original_sdk_array_and_derived_envelope_are_evidence_only:true,
  actual_original_member_count:null,actual_original_report_bytes:null,actual_window_encoded_counts:null,
  receipt_scope:"Complete original report bytes and original source/official custody only; all3 windows and host wholeZIP join required.",
  historical_transport_schema:"Unchanged R/D strict12 uses original baseline-failure names; this run remains success, and these names do not reclassify it.",
  independent_readonly_ZIP_downloads_planned:3,same_run_handoff_available:false,
  original_job_log_requests_permitted:0,
  original_other13_artifacts_downloaded:false,actual_ZIP_received:false,
  native_reexecuted:false,Torch_reexecuted:false,archived_code_executed:false,
  mathematical_or_Owner_qualification:false,public_qualification:"HOLD"
 };
 files["contract.json"]=raw(contract);
 const lock={schema:"heptatorch.main-native506609.receiver-source-lock.v1",
  files:Object.fromEntries(Object.keys(files).sort().map(name=>[name,id(files[name])]))};
 files["source-lock.json"]=raw(lock);
 const before=JSON.parse(sources["parent-workflow.json"]),workflow=JSON.parse(sources["parent-workflow.json"]),edits=[];
 function set(path,value){let p=workflow;for(const k of path.slice(0,-1))p=p[k];const key=path.at(-1);edits.push({path,before:p[key],after:value});p[key]=value;}
 const old="tools/public_tensor3908_receipt_zip_windows_v1",next="tools/main_native506609_report_receive_v1",
  oldsha="aadc209f58135bbbfbea49b42317932da7a42a037a197c9c244cc542cd7f7517",newsha=id(files["source-lock.json"]).sha256;
 function translated(s){return s.split(old).join(next).split(oldsha).join(newsha)
 .split("hia-tensor3908-receipt-window-controls-").join("hia-main-native506609-controls-")
 .split("hia-tensor3908-receipt-zip-window-").join("hia-main-native506609-window-")
 .split("hia-tensor3908-receipt-zip-cache-").join("hia-main-native506609-cache-");}
 set(["name"],"HIA fixed main native506609 complete report ZIP three bounded windows");
 set(["on","push","paths"],[next+"/**",".github/workflows/hia-main-native506609-report-receive.yml"]);
 set(["jobs","receive","strategy","matrix","window"],[0,1,2]);
 set(["jobs","receive","steps",0,"name"],"Checkout exact fixed main report receiver sources");
 set(["jobs","receive","steps",0,"with","sparse-checkout"],next);
 set(["jobs","receive","steps",1,"name"],"Compile every fixed source and run finite NON_NATIVE receiver controls");
 set(["jobs","receive","steps",2,"name"],"Receive only the fixed successful main report ZIP and prepare this byte window");
 set(["jobs","receive","steps",3,"name"],"Always export the complete byte window under the unchanged4MiB encoded cap");
 for(const i of [1,2,3])set(["jobs","receive","steps",i,"run"],translated(before.jobs.receive.steps[i].run));
 set(["jobs","receive","steps",4,"name"],"Always retain all complete window bytes and original failures");
 set(["jobs","receive","steps",4,"with","name"],"hia-main-native506609-report-window-${{ matrix.window }}-${{ github.run_id }}-${{ github.run_attempt }}");
 set(["jobs","receive","steps",4,"with","path"],"${{ runner.temp }}/hia-main-native506609-window-${{ matrix.window }}\n${{ runner.temp }}/hia-main-native506609-controls-${{ matrix.window }}");
 const reversed=JSON.parse(raw(workflow));for(const edit of [...edits].reverse()){let p=reversed;for(const k of edit.path.slice(0,-1))p=p[k];need(canon(p[edit.path.at(-1)])===canon(edit.after),"exact WF inverse after "+edit.path.join("."));p[edit.path.at(-1)]=edit.before;}
 need(canon(reversed)===canon(before),"complete original workflow exact reverse");
 need(workflow.jobs.receive.steps.length===5&&workflow.jobs.receive.strategy["max-parallel"]===1&&workflow.jobs.receive.strategy["fail-fast"]===false,"original bounded job and5step shape");
 need(canon(workflow.permissions)===canon({contents:"read",actions:"read"})&&workflow.on.push.branches[0]==="hia/continuation-20261215","read-only Actions/contents and fixed branch");
 need(workflow.jobs.receive.steps[3].if==="${{ always() }}"&&workflow.jobs.receive.steps[4].if==="${{ always() }}","export and retention always paths");
 const production=Object.entries(files).map(([name,text])=>({path:next+"/"+name,blob_sha:G(text,U),...id(text),before:null,raw:text}));
 const wfraw=raw(workflow);production.push({path:".github/workflows/hia-main-native506609-report-receive.yml",blob_sha:G(wfraw,U),...id(wfraw),before:null,raw:wfraw});
 need(production.length===15&&new Set(production.map(x=>x.path)).size===15,"15 unique new SOURCE/workflow paths");
 return {schema:"heptatorch.main-native506609.source-assembly-result.v1",
  status:"PASS_SOURCE_CONSTRUCTION_ONLY",complete_checks:checks,check_count:checks.length,
  complete_production:production,complete_workflow_before:sources["parent-workflow.json"],
  complete_workflow_after:wfraw,complete_workflow_edits:edits,complete_workflow_reversed:raw(reversed),
  complete_contract:contract,complete_source_lock:lock,
  actual_Python_executed:false,actual_original_ZIP_downloaded:false,actual_original_ZIP_decoded:false,
  actual_job_log_requested:false,actual_native_or_Torch_executed:false,refs_written:false,
  qualification:"SOURCE_ONLY_AWAITING_ROOT_REVIEW_AND_REAL_RECEPTION"};
}
