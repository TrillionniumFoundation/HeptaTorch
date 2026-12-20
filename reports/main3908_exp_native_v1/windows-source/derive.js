function deriveExpWindows(I,U,G){
"use strict";
const checks=[];
function need(v,label){if(!v)throw new Error("Exp windows SOURCE: "+label);checks.push({label,ok:true});}
const j=x=>JSON.stringify(x,null,2)+"\n";
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const id=x=>U.identity(x);
function whole(text,pin,label){need(typeof text==="string"&&same(id(text),{bytes:pin.bytes,sha256:pin.sha256}),label);if(pin.blob_sha)need(G(text,U)===pin.blob_sha,label+" Git");}
function edit(raw,before,after,reason,rows){
 need(before.length>0&&after.length>0&&raw.split(before).length===2,reason+" unique before");
 const at=raw.indexOf(before),next=raw.slice(0,at)+after+raw.slice(at+before.length);
 rows.push({at,reason,before,after,before_source:id(raw),after_source:id(next)});
 return next;
}
function inverse(before,after,rows,label){
 let a=after,b=after;
 for(const r of rows.slice().reverse()){
  need(a.split(r.after).length===2,label+" global unique "+r.reason);
  a=a.replace(r.after,r.before);
  need(b.slice(r.at,r.at+r.after.length)===r.after,label+" coordinate "+r.reason);
  b=b.slice(0,r.at)+r.before+b.slice(r.at+r.after.length);
 }
 need(a===before&&b===before,label+" both complete inverse bodies");
 return {complete_global_inverse:a,complete_coordinate_inverse:b};
}
function fn(raw,name){
 const at=raw.indexOf("\ndef "+name+"(");
 need(at>=0&&raw.indexOf("\ndef "+name+"(",at+1)<0,"unique whole function "+name);
 const lines=raw.slice(at+1).split("\n");let end=1;
 while(end<lines.length&&(!lines[end]||/^[ \t]/.test(lines[end])))end++;
 return lines.slice(0,end).join("\n").trimEnd();
}
need(I.schema==="heptatorch.main3908.exp.window-source-derivation-input.v1","fixed input schema");
const old=I.parent_files,n=I.native_files,nc=JSON.parse(n["contract.json"]),ac=JSON.parse(I.application_contract_raw);
const parent=JSON.parse(old["contract.json"]),oldLedger=JSON.parse(old["archive-derivation.json"]);
whole(old["archive_windows.py"],parent.local_inputs["archive_windows.py"],"whole parent window");
whole(old["source_check.py"],parent.local_inputs["source_check.py"],"whole parent controls");
whole(old["archive-derivation.json"],parent.local_inputs["archive-derivation.json"],"whole parent archive derivation");
whole(old["README.md"],parent.local_inputs["README.md"],"whole parent README");
need(I.native_roster.length===20&&Object.keys(n).length===20,"whole fixed native twenty");
for(const r of I.native_roster){
 need(r.path.startsWith(I.native_namespace+"/"),"native roster namespace "+r.path);
 const name=r.path.slice(I.native_namespace.length+1);
 whole(n[name],r,"fixed complete native "+name);
 if(name!=="contract.json")need(same(nc.local_inputs[name],id(n[name])),"native local contract "+name);
}
need(I.application_roster.length===56&&Object.keys(ac.local_inputs).length===55,"whole fixed application fifty-six");
for(const r of I.application_roster){
 need(r.path.startsWith(I.application_namespace+"/"),"application namespace "+r.path);
 const name=r.path.slice(I.application_namespace.length+1);
 const wanted=name==="contract.json"?id(I.application_contract_raw):ac.local_inputs[name];
 need(same(wanted,{bytes:r.bytes,sha256:r.sha256}),"complete application local identity "+name);
}
need(nc.namespace===I.native_namespace&&nc.candidate.sha256==="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b","new Exp source namespace");
need(nc.native_execution_enabled===false&&nc.current_runtime_image===null&&nc.actual_native_identity===null,"missing actual SOURCE/native qualifications remain disabled");
need(same(ac.source,nc.candidate)&&same(ac.native_producer.contract,id(n["contract.json"]))&&ac.native_producer.namespace===I.native_namespace,"application complete same native contract");
need(ac.runtime_qualified===false&&ac.application_executed===false&&ac.current_runtime_image===null,"application image scope remains pending");
need(same(ac.combined_expected_populations,parent.expected_behavior_populations),"all original96-case populations unchanged");
need(oldLedger.complete_after===old["archive_windows.py"]&&same(id(oldLedger.complete_before),oldLedger.original),"parent complete archive derivation inputs");
let originalReplay=oldLedger.complete_before;
for(const r of oldLedger.edits){need(originalReplay.slice(r.at,r.at+r.before.length)===r.before&&same(id(originalReplay),r.before_source),"parent exact edit "+r.reason);originalReplay=originalReplay.slice(0,r.at)+r.after+originalReplay.slice(r.at+r.before.length);need(same(id(originalReplay),r.after_source),"parent intermediate "+r.reason);}
need(originalReplay===oldLedger.complete_after,"whole original archive parent forward");
inverse(oldLedger.complete_before,oldLedger.complete_after,oldLedger.edits,"parent");
const oldNative="tools/current_runtime/main3908_dptr_inline_native_v1";
const oldCommon=parent.complete_repository_inputs[oldNative+"/common.py"];
const oldArchive=parent.complete_repository_inputs[oldNative+"/archive.py"];
const newCommon=id(n["common.py"]),newArchive=id(n["archive.py"]),newNative=id(n["contract.json"]);
let window=old["archive_windows.py"];const windowEdits=[];
window=edit(window,'HERE = Path(__file__).resolve().parents[3] / "'+oldNative+'"','HERE = Path(__file__).resolve().parents[3] / "'+I.native_namespace+'"',"explicit new native namespace",windowEdits);
window=edit(window,'!= "'+oldCommon.sha256+'"','!= "'+newCommon.sha256+'"',"whole new native common pin",windowEdits);
window=edit(window,'gate == producer / "'+I.parent_namespace+'"','gate == producer / "'+I.namespace+'"',"explicit new transport namespace",windowEdits);
for(const suffix of ["same-job-window-contract.v1","complete-report-window.v1","preserved-original-inline-attempt.v1","complete-window-collection.v1"]){
 window=edit(window,'"heptatorch.main3908.dptr-inline.original48.'+suffix+'"','"heptatorch.main3908.exp.original48.'+suffix+'"',"independent Exp schema "+suffix,windowEdits);
}
window=edit(window,"dict(bytes="+parent.native_contract.bytes+',\n             sha256="'+parent.native_contract.sha256+'")',"dict(bytes="+newNative.bytes+',\n             sha256="'+newNative.sha256+'")',"whole new native contract pin",windowEdits);
window=edit(window,'"'+oldNative+'/archive.py"]','"'+I.native_namespace+'/archive.py"]',"whole new original exporter path",windowEdits);
window=edit(window,"dict(bytes="+oldArchive.bytes+',\n             sha256="'+oldArchive.sha256+'")',"dict(bytes="+newArchive.bytes+',\n             sha256="'+newArchive.sha256+'")',"whole new original exporter pin",windowEdits);
const windowInverse=inverse(old["archive_windows.py"],window,windowEdits,"parent window");
const preserved=["files_below","bounded_read","ranges","encode","chunks","export_reports"];
for(const name of preserved)need(fn(window,name)===fn(old["archive_windows.py"],name)&&fn(window,name)===fn(n["archive.py"],name),"all full original bodies remain "+name);
need(fn(window,"group_report_streams")===fn(old["archive_windows.py"],"group_report_streams"),"whole original grouping/caps definition remains");
need(/RAW_PART = 900000\nMAX_STREAM = 1 << 20\nMAX_ENCODED = 4 << 20\nCHUNK = 16384\nMAX_FILE = 16 << 20\nMAX_SELECTED = 64 << 20/.test(window),"all original six export limits unchanged");
const marker="\n# Explicit successor transport profile.";
const helperAt=window.indexOf(marker),mainAt=window.indexOf("\ndef main():\n",helperAt);
need(helperAt>=0&&mainAt>helperAt,"whole inserted helper span");
const insertion=window.slice(helperAt,mainAt)+"\ndef main():\n";
let fromNative=n["archive.py"];const nativeEdits=[];
fromNative=edit(fromNative,oldLedger.edits[0].before,'HERE = Path(__file__).resolve().parents[3] / "'+I.native_namespace+'"\n',"new archive imports its exact unchanged native common",nativeEdits);
fromNative=edit(fromNative,"\ndef main():\n",insertion,"complete existing bounded window helpers with new profile identity",nativeEdits);
for(const r of oldLedger.edits.slice(2,5))fromNative=edit(fromNative,r.before,r.after,r.reason,nativeEdits);
need(fromNative===window,"new native original plus five explicit window edits equals entire derived driver");
const nativeInverse=inverse(n["archive.py"],window,nativeEdits,"new native archive");
const ledger={schema:"heptatorch.main3908.exp.original48.archive-derivation.v1",
 original:id(n["archive.py"]),current:id(window),complete_before:n["archive.py"],complete_after:window,edits:nativeEdits,
 complete_global_inverse_matched:true,complete_coordinate_inverse_matched:true,
 original_all_limits_unchanged:true,original_export_function_unchanged:true,original_archive_body_unchanged:true,
 Python_executed:false,complete_parent_window_derivation_identity:id(old["archive-derivation.json"]),
 complete_parent_window_identity:id(old["archive_windows.py"])};
let checker=old["source_check.py"];const checkEdits=[];
checker=edit(checker,'NATIVE = HERE.parents[2] / "'+oldNative+'"','NATIVE = HERE.parents[2] / "'+I.native_namespace+'"',"new native SOURCE common namespace",checkEdits);
checker=edit(checker,"COMMON = dict(bytes="+oldCommon.bytes+', sha256="'+oldCommon.sha256+'")',"COMMON = dict(bytes="+newCommon.bytes+', sha256="'+newCommon.sha256+'")',"whole new common SOURCE pin",checkEdits);
checker=edit(checker,'"heptatorch.main3908.dptr-inline.original48.same-job-source-controls.v1"','"heptatorch.main3908.exp.original48.same-job-source-controls.v1"',"independent Exp SOURCE control schema",checkEdits);
checker=edit(checker,'"'+oldNative+'/archive.py"]','"'+I.native_namespace+'/archive.py"]',"exact original native archive SOURCE input",checkEdits);
need(fn(checker,"run_controls")===fn(old["source_check.py"],"run_controls"),"whole original32 real controls unchanged");
const checkerInverse=inverse(old["source_check.py"],checker,checkEdits,"parent checker");
const readme="# Exp native complete report windows\n\n"+
"This independent transport uses the complete new Exp native contract and the unchanged original48 cases on both newly built images. It is SOURCE only until the exact new SOURCE qualification is received and the separate native job is activated.\n\n"+
"The six original archive, range, codec, chunk and export definitions are unchanged. The original exporter runs first. Its complete stdout, stderr, outcome, plan and failure are retained. Only its exact original global four-MiB encoded refusal permits the separately named window export; every other refusal remains a failure.\n\n"+
"Every selected complete stream appears once, in the original order. Each window includes the complete original plan and its own complete index; both allocations count toward the original four-MiB bound. All original limits remain: 900,000 UTF-8 raw bytes per part, one MiB per raw stream, 16 MiB per selected whole file, 64 MiB selected raw total, 16,384 encoded characters per chunk, and at most 64 explicit windows. All application bytes remain in the original mode-preserving complete TAR even when they are not inline-selected reports.\n\n"+
"The same-workspace native path still requires seven original normal phases, both cold images, complete ELF/stack checks, 130 runtime children and eight separate linker children. The original48 application runs on each image before custody. All 96 cases, 768 cycles, 18,880 snapshots, 226,560 public fields and 75,968 saved frames are unchanged.\n\n"+
"Source controls use CPython3.12 -I -S -B. The original32 controls exercise the actual grouping/range/codec/chunk functions with explicitly synthetic SOURCE data. They do not execute an image, Torch, an application, or an evidence archive. All actual SOURCE-control, archive, native, and report-receipt outcomes remain pending in this source package.\n\n"+
"The new native and application source checkpoint is "+I.native_application_source_publication+"; the Exp source package is "+I.source_publication+". The Dptr window source at "+I.parent_publication+" is retained as a derivation template. Its source/image qualification is not inherited.\n";
const files={"archive_windows.py":window,"source_check.py":checker,"archive-derivation.json":j(ledger),"README.md":readme};
const contract=JSON.parse(old["contract.json"]);
contract.schema="heptatorch.main3908.exp.original48.same-job-window-contract.v1";
contract.namespace=I.namespace;
contract.profile="main3908-exp-original48-explicit-complete-report-windows-v1";
contract.source=nc.candidate;
contract.Owner_source=nc.Owner_source;
contract.workflow_path=I.workflow_path;
contract.core_application_publication=I.native_application_source_publication;
contract.native_baseline_publication=I.native_application_source_publication;
contract.native_contract=newNative;contract.original_archive=newArchive;
contract.application_contract={path:I.application_namespace+"/contract.json",identity:id(I.application_contract_raw)};
const repo={};
function add(path,pin,label){
 const value={bytes:pin.bytes,sha256:pin.sha256};
 if(Object.prototype.hasOwnProperty.call(repo,path))need(same(repo[path],value),"same colliding fixed path "+path);
 else repo[path]=value;
 need(typeof path==="string"&&!path.startsWith("/")&&!path.includes("..")&&Number.isSafeInteger(value.bytes)&&value.bytes>=0&&/^[0-9a-f]{64}$/.test(value.sha256),"canonical complete input "+label+" "+path);
}
for(const [p,pin]of Object.entries(parent.complete_repository_inputs))add(p,pin,"preserved parent");
for(const r of I.native_roster)add(r.path,r,"native");
for(const r of I.application_roster)add(r.path,r,"application");
contract.complete_repository_inputs=Object.fromEntries(Object.entries(repo).sort(([a],[b])=>a.localeCompare(b)));
contract.local_inputs=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,id(raw)]));
contract.source_controls_expected=32;
contract.source_control_execution_pending=true;
contract.actual_archive_export_pending=true;
contract.host_complete_report_receipt_pending=true;
contract.native_HIA_source_changed=false;
contract.native_source_differs_from_template=true;
contract.current_archive_only_local_common_pin_changed=true;
contract.native_execution_enabled=nc.native_execution_enabled;
contract.current_runtime_image=null;
contract.source_qualification_available=false;
contract.source_publication=I.source_publication;
contract.preserved_dptr_template={publication:I.parent_publication,namespace:I.parent_namespace,
 contract:id(old["contract.json"]),driver:id(old["archive_windows.py"]),
 source:parent.source,workflow:id(I.parent_workflow_raw),native_contract:parent.native_contract};
contract.complete_direct_closure_policy="All original window/application template inputs plus the exact new native20 and application56. The unchanged native common independently verifies all native repository/base inputs at execution; no source/image qualification is inherited by this transport.";
need(Object.keys(repo).length===244&&Object.keys(contract.local_inputs).length===4,"exact244 direct repository inputs plus4 local source inputs");
need(same(contract.original_limits,parent.original_limits)&&same(contract.window_limits,parent.window_limits),"all whole transport limits exact");
need(same(contract.expected_behavior_populations,ac.combined_expected_populations),"exact96 public behavior populations");
need(contract.original_global_refusal_reclassified===false&&contract.runtime_qualification_inherited===false&&contract.old_native_runs_reclassified===false,"original failures and qualification boundary preserved");
files["contract.json"]=j(contract);
const parsed=JSON.parse(files["contract.json"]);
for(const [name,pin] of Object.entries(parsed.local_inputs))whole(files[name],pin,"complete final local "+name);
return {schema:"heptatorch.main3908.exp.window-source-derivation-result.v1",
 status:"PASS_COMPLETE_SOURCE_DERIVATION_ACTUAL_PENDING",checks,check_count:checks.length,files,
 complete_parent_files:old,complete_native_archive:n["archive.py"],complete_parent_contract:parent,
 complete_contract:contract,complete_window_delta:{complete_before:old["archive_windows.py"],complete_after:window,edits:windowEdits,...windowInverse},
 complete_checker_delta:{complete_before:old["source_check.py"],complete_after:checker,edits:checkEdits,...checkerInverse},
 complete_native_archive_derivation:{...ledger,...nativeInverse},
 whole_original32_controls_preserved:true,whole_original6_export_functions_preserved:true,
 SOURCE_only:true,Python_executed:false,native_executed:false,Torch_executed:false,
 archive_decoded:false,actual_input_payload_read:false,current_runtime_image:null,
 qualification:"HOLD_ACTUAL_EXP_SOURCE_NATIVE_ELF_STACK_96CASES_AND17CALLSITE_REGRESSIONS"};
}