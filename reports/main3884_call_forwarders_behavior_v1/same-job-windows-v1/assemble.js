function assembleMain3908Original48SameJobWindows(I,U){
"use strict";
const checks=[],need=(x,m)=>{if(!x)throw Error(m);checks.push(m);};
const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
const same=(a,b)=>canon(a)===canon(b),dump=x=>JSON.stringify(x,null,2)+"\n";
const id=U.identity;
need(I.schema==="heptatorch.main3908.original48.same-job-window-source-input.v1","fixed complete source input schema");
const core=JSON.parse(I.complete_core_contract),native=JSON.parse(I.complete_native_contract),parent=JSON.parse(I.complete_parent_contract),roster=JSON.parse(I.complete_core_roster);
const gateNS="tools/current_runtime/main3908_original48_application_gate_v1";
const nativeNS="tools/current_runtime/main3884_call_forwarders_native_v1";
need(core.namespace==="tests/main3884_call_forwarders_public48_v1"
 &&parent.namespace==="tests/main3884_step64_public16x2_v1"
 &&core.source.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"
 &&same(core.source,native.candidate)&&native.functions===3908&&native.units===64,"complete current source and original namespaces");
need(same(id(I.complete_native_contract),{bytes:180629,sha256:"311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206"})
 &&same(id(I.complete_original_archive),{bytes:13852,sha256:"d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270"}),"actual corrected native contract and unchanged original archive");
need(same(id(I.complete_core_contract),{bytes:149087,sha256:"bb4044ce766a93ec6dffb152446c36e2a1e01185ebdccd0caa84be31c65ef322"})
 &&I.core_publication==="21a61fa16747437430983ac277f5b6dc99d350ba","complete published behavior core remains exact");
need(roster.count===54&&roster.files.length===54&&Object.keys(core.local_inputs).length===53,"all54 complete behavior source inputs");
const corePins={...core.local_inputs,"contract.json":id(I.complete_core_contract)};
for(const row of roster.files)need(row.path===core.namespace+"/"+row.relative_path&&same({bytes:row.bytes,sha256:row.sha256},corePins[row.relative_path]),"published complete behavior input "+row.relative_path);
need(new Set(roster.files.map(x=>x.relative_path)).size===54,"all published behavior paths unique");
need(Object.keys(parent.local_inputs).length===52&&same(core.parent_application.contract,id(I.complete_parent_contract))
 &&same(core.parent_application.files,parent.local_inputs),"complete53 parent source inputs retained");
const repository={};
for(const [name,pin]of Object.entries(corePins))repository[core.namespace+"/"+name]=pin;
for(const [name,pin]of Object.entries(parent.local_inputs))repository[parent.namespace+"/"+name]=pin;
repository[parent.namespace+"/contract.json"]=id(I.complete_parent_contract);
repository[nativeNS+"/common.py"]=native.local_inputs["common.py"];
repository[nativeNS+"/archive.py"]=id(I.complete_original_archive);
repository[nativeNS+"/contract.json"]=id(I.complete_native_contract);
need(Object.keys(repository).length===110,"exact110 complete repository input pins");
for(const[name,pin]of Object.entries(repository))need(typeof name==="string"&&!name.startsWith("/")&&!name.includes("..")&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"bounded exact repository source identity "+name);
let driver=I.complete_original_archive;const driverEdits=[];
function de(before,after,reason){
 need(before&&after&&driver.split(before).length===2,"one exact archive edit "+reason);
 const row={reason,at:driver.indexOf(before),before,after,before_source:id(driver)};
 driver=driver.replace(before,after);row.after_source=id(driver);driverEdits.push(row);
}
de('HERE = Path(__file__).resolve().parent\n','HERE = Path(__file__).resolve().parents[3] / "'+nativeNS+'"\n',"retain exact original native common/contract in its original namespace");
de('\ndef main():\n',I.complete_window_helper+'\n\ndef main():\n',"explicit complete bounded successor transport helpers");
de('    parser.add_argument("--contract-sha256", required=True)\n','    parser.add_argument("--contract-sha256", required=True)\n    parser.add_argument("--transport-contract-sha256", required=True)\n',"independent exact transport contract CLI binding");
de('    inputs = common.bind_inputs(base, decode(contract_raw))\n','    inputs = common.bind_inputs(base, decode(contract_raw))\n    split_contract, split_inputs = bind_window_inputs(args.transport_contract_sha256)\n',"bind all complete transport and application source inputs before archive");
de('    export_reports(root, output)\n','    prepare_split_export(root, output, split_contract, split_inputs)\n',"preserve whole original archive and original exporter attempt; explicit window output");
let global=driver,coordinate=driver;
for(const e of [...driverEdits].reverse()){
 need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"both entire archive inverse contexts");
 global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
 need(same(id(global),e.before_source)&&same(id(coordinate),e.before_source),"both complete intermediate inverse identities");
}
need(global===I.complete_original_archive&&coordinate===I.complete_original_archive,"whole original archive recovered by both inverses");
const definitions=s=>{const m=[...s.matchAll(/^def (\w+)\([^\n]*\):\n/gm)],o={};for(let j=0;j<m.length;j++)o[m[j][1]]=s.slice(m[j].index,m[j+1]?.index??s.indexOf('\nif __name__',m[j].index)).trimEnd();return o;};
const beforeDefs=definitions(I.complete_original_archive),afterDefs=definitions(driver);
for(const n of ["files_below","bounded_read","ranges","encode","chunks"])need(beforeDefs[n]===afterDefs[n],"entire unchanged original definition "+n);
// The helper insertion follows export_reports; exclude the explicit inserted suffix.
const oldExporter=I.complete_original_archive.slice(I.complete_original_archive.indexOf("def export_reports("),I.complete_original_archive.indexOf("\ndef main():"));
const newExporter=driver.slice(driver.indexOf("def export_reports("),driver.indexOf(I.complete_window_helper));
need(newExporter===oldExporter,"entire original export_reports function and trailing whitespace unchanged");
for(const literal of ["RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20"])
 need(driver.split(literal).length===2&&I.complete_original_archive.includes(literal),"unchanged original limit "+literal);
const hs=I.complete_window_helper;
for(const literal of [
 "type(caught) is ValueError and str(caught) == GLOBAL_CAP_MESSAGE",
 "original_accepted == (caught is None)",
 'original_failure_reclassified=False',
 'len(encoded_index) <= WINDOW_INDEX_ENCODED_RESERVE',
 "encoded_total <= MAX_ENCODED",
 "len(raw_index) > WINDOW_INDEX_RAW_CAP",
 "middle = len(ordinals) // 2",
 'covered == list(range(len(streams)))',
 'physical == row["complete_original_physical"]',
 "fact == declared",
 'original_global_refusal_preserved=not original_accepted',
 "complete_source_inputs=source_inputs.finish()",
 "host_received_complete_reports=False",
 'complete_chunk_prefix=dict(bytes=prefix_bytes, sha256=digest.hexdigest())',
 'all_application_bytes_in_complete_TAR=True',
 'need(stdout_raw == stderr_raw == b""',
 "raise caught"
])need(hs.includes(literal),"complete explicit transport guard "+literal);
need(hs.indexOf("if not (type(caught)")<hs.indexOf("raw_plan, plan_physical")
 &&hs.indexOf('save(artifact / "original-inline-attempt.json", original_attempt)')<hs.indexOf("raise caught"),"preserve exact actual failure before refusing unrelated errors");
need(hs.indexOf("index_member")<hs.indexOf("encoded_total = sum")
 &&hs.indexOf("encoded_total <= MAX_ENCODED")<hs.indexOf('log_path.open("xb")'),"complete actual indices counted before every emitted window");
need(hs.indexOf('stream.write(raw_index)')<hs.indexOf("entire window index independent file readback")
 &&hs.indexOf("every completed whole window remains unchanged")<hs.indexOf('save(artifact / "complete-window-collection.json"'),"all completed file readbacks precede final collection");
const derivation={schema:"heptatorch.main3908.original48.archive-window-complete-derivation.v1",original:id(I.complete_original_archive),current:id(driver),complete_before:I.complete_original_archive,complete_after:driver,edits:driverEdits,complete_global_inverse_matched:true,complete_coordinate_inverse_matched:true,original_all_limits_unchanged:true,original_export_function_unchanged:true,original_archive_body_unchanged:true,Python_executed:false};
const local={"archive_windows.py":driver,"source_check.py":I.complete_source_check,"archive-derivation.json":dump(derivation),"README.md":I.complete_readme};
need(I.complete_source_check.includes("C.apply_edits(original_raw, derivation) == driver_raw")
 &&I.complete_source_check.includes('originals[name] == currents[name]')
 &&I.complete_source_check.includes('report["checks"] = run_controls(D)')
 &&I.complete_source_check.includes("complete_fixed_inputs=complete_inputs.finish()"),"real generated Python source and protocol control entry");
for(const l of ['[budget] * 64','[budget] * 65','[budget + 1]','[budget - 2, 1, 1, 1]','D.MAX_STREAM + 1','D.RAW_PART - 1'])need(I.complete_source_check.includes(l),"actual generated control boundary "+l);
const contract={schema:"heptatorch.main3908.original48.same-job-window-contract.v1",namespace:gateNS,profile:"main3908-original48-explicit-complete-report-windows-v1",source:core.source,Owner_source:core.Owner_source,workflow_path:core.workflow_path,core_application_publication:I.core_publication,native_baseline_publication:"70104e04014a1e7523b84389d7058629495dc709",native_contract:core.native_producer.contract,original_archive:id(I.complete_original_archive),original_native_workflow:id(I.complete_native_workflow),original_application_workflow:id(I.complete_parent_workflow),application_contract:{path:core.namespace+"/contract.json",identity:id(I.complete_core_contract)},normal_native_phases:["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"],application_after_all_normal_phases:true,application_before_original_custody:true,expected_behavior_populations:core.combined_expected_populations,complete_repository_inputs:repository,local_inputs:Object.fromEntries(Object.entries(local).map(([p,r])=>[p,id(r)])),original_limits:{raw_part_bytes:900000,raw_stream_bytes:1048576,global_encoded_characters:4194304,chunk_characters:16384,whole_file_bytes:16777216,whole_selected_bytes:67108864},window_limits:{max_windows:64,index_raw_bytes:65536,index_encoded_reserve:131072,encoded_characters_including_all_indices:4194304},window_coverage:"Every original selected part exactly once in original order; whole original plan repeated in every window; every index counted.",native_HIA_source_changed:false,original_native_archive_changed:false,original_global_limit_changed:false,original_global_refusal_reclassified:false,old_native_runs_reclassified:false,old_native_failures_preserved:["50541029361","50541854499"],all_application_bytes_retained_in_original_TAR:true,original_stdout_stderr_and_outcome_preserved:true,runtime_qualification_inherited:false,source_controls_expected:32,source_control_execution_pending:true,actual_archive_export_pending:true,host_complete_report_receipt_pending:true,application_executed_during_source_preparation:false,native_executed_during_source_preparation:false,Torch_executed_during_source_preparation:false,performance_comparison_pending:true,qualification:"SOURCE_PREPARATION_ONLY"};
local["contract.json"]=dump(contract);
const split=raw=>{const ats=[...raw.matchAll(/^      -\n/gm)].map(x=>x.index);return{header:raw.slice(0,ats[0]),steps:ats.map((n,i)=>raw.slice(n,ats[i+1]??raw.length))};};
const n=split(I.complete_native_workflow),p=split(I.complete_parent_workflow);
need(n.steps.length===15&&p.steps.length===18,"complete15 native and18 parent steps");
need(same(id(I.complete_native_workflow),{bytes:85166,sha256:"a3b90ae93cc23f80a173988d98529d71e0faf981b5114fdb43bf51f23431f85a"})
 &&same(id(I.complete_parent_workflow),{bytes:107150,sha256:"9696c67f80132146f4d43fcef39ef39e819ba44b5800d8e748948b29d8e24701"}),"complete actual corrected workflow and original behavior parent");
const substitutions=[];
function once(s,b,a,reason){need(s.split(b).length===2,"one workflow edit "+reason);substitutions.push({reason,before:b,after:a});return s.replace(b,a);}
let header=once(n.header,'name: "HIA exact3908 original-limit double-cold ELF and stack gate"\n','name: "HIA exact3908 double-cold original48 behavior and bounded report windows"\n',"explicit successor name");
header=once(header,'      - "tools/current_runtime/main3884_call_forwarders_source_v1/**"\n','      - "tools/current_runtime/main3884_call_forwarders_source_v1/**"\n      - "tests/main3884_call_forwarders_public48_v1/**"\n      - "tools/current_runtime/main3908_original48_application_gate_v1/**"\n',"new exact trigger paths");
const checkout=once(n.steps[0],'            reports/main3884_call_forwarders_source_v1/actual-50535865227-v1\n','            reports/main3884_call_forwarders_source_v1/actual-50535865227-v1\n            tests/main3884_call_forwarders_public48_v1\n            tests/main3884_step64_public16x2_v1\n            tools/current_runtime/main3908_original48_application_gate_v1\n',"complete source checkouts");
const newPins=Object.fromEntries(Object.entries(local).map(([name,raw])=>[gateNS+"/"+name,id(raw)]));
let controlBlock=I.complete_control_workflow_template
 .replace("__PINS__",JSON.stringify(newPins,null,2).split("\n").join("\n          "))
 .replace("__GATE_SHA__",id(local["contract.json"]).sha256);
need(!controlBlock.includes("__PINS__")&&!controlBlock.includes("__GATE_SHA__"),"all current control pins materialized");
const historical=p.steps[5]+controlBlock;
let app=p.steps[12];
app=once(app,'name: "Run all original32 plus original Adam16 cases on both newly built3884 images"','name: "Run all48 original cases on both images built in this exact3908 workspace"',"behavior label");
app=once(app,"tests/main3884_step64_public16x2_v1/controller.py",core.namespace+"/controller.py","exact published controller");
need(app.split("$RUNNER_TEMP/hia-main3884-step64").length===3,"exact gate and output paths");
app=app.replaceAll("$RUNNER_TEMP/hia-main3884-step64","$RUNNER_TEMP/hia-main3908-call-forwarders");
app=once(app,"91bbcd23813d5f79d6b839eec971f1adc0ca8c6b259e95e048fe97fe20097a79",id(I.complete_core_contract).sha256,"complete application contract");
let archive=once(n.steps[11],'name: "Archive every complete attempted byte and export bounded whole report parts"','name: "Retain the full original TAR and original global refusal; prepare complete bounded report windows"',"explicit archive profile");
archive=once(archive,nativeNS+"/archive.py",gateNS+"/archive_windows.py","independent wrapper");
archive=once(archive,"--contract-sha256 "+id(I.complete_native_contract).sha256+"\n","--contract-sha256 "+id(I.complete_native_contract).sha256+" --transport-contract-sha256 "+id(local["contract.json"]).sha256+"\n","both complete contract pins");
const steps=[checkout,n.steps[1],n.steps[2],p.steps[3],n.steps[3],historical,...n.steps.slice(4,10),app,n.steps[10],archive,...n.steps.slice(12)];
const workflow=header+steps.join("");
need(steps.length===18,"exact final18 workflow steps");
const mapping=[0,1,2,null,3,null,4,5,6,7,8,9,null,10,11,12,13,14];
const reconstructed=Array(15);
for(let i=0;i<steps.length;i++)if(mapping[i]!==null){const q=mapping[i];need(reconstructed[q]===undefined,"one represented native step "+q);reconstructed[q]=q===0?n.steps[0]:q===11?n.steps[11]:steps[i];}
need(n.header+reconstructed.join("")===I.complete_native_workflow,"entire15-step native workflow inverse exactly recovered");
const pureNativeIndices=mapping.filter(x=>x!==null&&x!==0&&x!==11);
need(pureNativeIndices.length===13&&pureNativeIndices.every(q=>steps[mapping.indexOf(q)]===n.steps[q]),"all13 other whole native steps byte-identical");
need(steps[3]===p.steps[3]&&historical.slice(0,p.steps[5].length)===p.steps[5],"whole historical checkout and135-input source verification retained");
need(steps[12]===app&&steps[13]===n.steps[10]
 &&app.includes("always() && steps.cold.outcome == 'success' && steps.historical.outcome == 'success'"),"all normal phases before application before always custody");
need(!workflow.includes("690f17b33b6c662a0c3e2be204182393003acda185c2bc0b00259f24d761fdb9")
 &&archive.includes("--contract-sha256 "+id(I.complete_native_contract).sha256)
 &&archive.includes("--transport-contract-sha256 "+id(local["contract.json"]).sha256),"no stale native archive contract pin");
need(header.includes("timeout-minutes: 360")&&header.includes('contents: "read"'),"original time and read permissions preserved");
need(native.original_global_source_prediction.external_calls===32732
 &&native.original_global_source_prediction.accepted===true
 &&native.original_global_source_prediction.threshold===32768,"unchanged exact strict source prediction remains narrow");
for(const spec of [["application-contract",app,id(I.complete_core_contract).sha256],["transport-source",controlBlock,id(local["contract.json"]).sha256],["transport-archive",archive,id(local["contract.json"]).sha256],["native-archive",archive,id(I.complete_native_contract).sha256]])
 need(spec[1].includes("--contract-sha256 "+spec[2])||spec[1].includes("--transport-contract-sha256 "+spec[2]),"complete current CLI pin "+spec[0]);
need(core.combined_expected_populations.both_images.cases===96
 &&core.combined_expected_populations.both_images.frames===75968
 &&core.combined_expected_populations.runtime_compiler_linker_children===130,"all original behavior and build counts preserved");
const workflowDerivation={schema:"heptatorch.main3908.original48.same-job-workflow-derivation.v1",complete_native_before:I.complete_native_workflow,complete_application_before:I.complete_parent_workflow,complete_after:workflow,complete_native_step_mapping:mapping,complete_edited_native_steps:[{ordinal:0,before:n.steps[0],after:checkout},{ordinal:11,before:n.steps[11],after:archive}],complete_added_historical_checkout:p.steps[3],complete_original_historical_verification:p.steps[5],complete_historical_append:controlBlock,complete_parent_application_step:p.steps[12],complete_current_application_step:app,header:{before:n.header,after:header},complete_substitutions:substitutions,whole_original_native:id(I.complete_native_workflow),whole_original_application:id(I.complete_parent_workflow),whole_current:id(workflow),whole_native_inverse_matched:true,unchanged_native_steps:13,original_application_before_image_preserved:true};
const files=Object.fromEntries(Object.entries(local).map(([p,r])=>[gateNS+"/"+p,r]));
files[contract.workflow_path]=workflow;
return{schema:"heptatorch.main3908.original48.same-job-window-source-result.v1",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",namespace:gateNS,complete_files:files,complete_file_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,id(r)])),complete_driver_derivation:derivation,complete_workflow_derivation:workflowDerivation,complete_repository_inputs:repository,check_count:checks.length,checks,expected_CPython_controls:32,actual_CPython_controls_executed:false,actual_archive_export_executed:false,actual_behavior_executed:false,actual_native_executed:false,Torch_executed:false,performance_measured:false,old4MiB_global_refusal_reclassified:false,complete_host_receipt:false,qualification:"SOURCE_ONLY"};
}