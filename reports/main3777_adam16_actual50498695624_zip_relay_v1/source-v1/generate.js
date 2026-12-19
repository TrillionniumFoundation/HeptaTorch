function generateAdam16OriginalZipRelay(input,U){
"use strict";
const need=(v,m)=>{if(!v)throw Error("fixed Adam16 relay source: "+m);};
const json=v=>JSON.stringify(v,null,2)+"\n",pin=v=>U.identity(v);
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const verify=(v,n)=>need(typeof v.raw==="string"&&equal(pin(v.raw),{bytes:v.bytes,sha256:v.sha256}),"whole original "+n);
function body(raw,name){const m=new RegExp("^def "+name+"\\b","m").exec(raw);need(m,"full original function "+name);const n=raw.slice(m.index+1).search(/\n(?:def|class) /);return n<0?raw.slice(m.index):raw.slice(m.index,m.index+n+2);}
function edit(raw,before,after,name){need(raw.split(before).length===2,"one original block "+name);const offset=raw.indexOf(before),result=raw.replace(before,after);need(result.slice(0,offset)+before+result.slice(offset+after.length)===raw,"entire coordinate inverse "+name);return {raw:result,edit:{offset,complete_before:before,complete_after:after}};}
need(input.schema==="heptatorch.adam16.actual50498695624.relay-production-input.v1","input schema");
for(const [n,v]of Object.entries(input.base))verify(v,n);
for(const [n,v]of Object.entries(input.original_sources))verify(v,n);
for(const n of ["original_run","original_jobs","original_artifacts"])verify(input[n],n);
need(equal(pin(input.complete_original_archive_stdout),{bytes:input.complete_original_archive_stdout_pin.bytes,sha256:input.complete_original_archive_stdout_pin.sha256}),"complete archive stdout proof");
const archiveOriginal=input.base.archive_reader.raw,arc=edit(archiveOriginal,input.archive_edited_before,input.archive_edited_after,"archive custody");
const archiveDerivation={schema:"heptatorch.adam16.actual50498695624.archive-reader-derivation.v1",complete_original_source:archiveOriginal,complete_derived_source:arc.raw,original_whole:{blob_sha:input.base.archive_reader.blob_sha,...pin(archiveOriginal)},derived_whole:pin(arc.raw),edits:[arc.edit],complete_forward:true,complete_reverse:true,scope:"Only original producer schema and failed-application custody fields. All complete ZIP, gzip, TAR, PAX, file roster, mode, physical, padding, CRC, SHA and EOF rules remain unchanged."};
const metadataOriginal=body(input.base.collector_receive.raw,"validate_metadata");let metadata=metadataOriginal;const metadataEdits=[];
for(const row of input.metadata_edits){const v=edit(metadata,row.complete_before,row.complete_after,"original metadata");need(v.edit.offset===row.offset,"exact metadata offset");metadata=v.raw;metadataEdits.push(v.edit);}
let rev=metadata;for(const r of metadataEdits.slice().reverse()){need(rev.slice(r.offset,r.offset+r.complete_after.length)===r.complete_after,"metadata inverse interval");rev=rev.slice(0,r.offset)+r.complete_before+rev.slice(r.offset+r.complete_after.length);}need(rev===metadataOriginal,"all original metadata restored");
const official=body(input.base.collector_receive.raw,"official");
let driver=input.driver_template.replace("__METADATA_VALIDATOR__",metadata).replace("__OFFICIAL_FUNCTION__",official);
const initialDriver=driver,driverEdits=[];
for(const row of input.driver_bound_edits){const v=edit(driver,row.complete_before,row.complete_after,"original proof bound");need(v.edit.offset===row.offset,"exact proof-bound offset");driver=v.raw;driverEdits.push(v.edit);}
need(equal(pin(driver),input.complete_expected_driver_identity),"whole independently frozen driver");
const files={};function add(name,raw){need(typeof raw==="string"&&!Object.hasOwn(files,name),"one full file "+name);files[name]=raw;}
add("receive.py",driver);
add("original_download_codec.py",input.base.download_codec.raw);
add("original_zip_receiver.py",input.base.zip_receiver.raw);
add("original_metadata_receiver.py",input.base.collector_receive.raw);
add("archive_reader.py",arc.raw);
add("archive-derivation.json",json(archiveDerivation));
add("metadata-derivation.json",json({schema:"heptatorch.adam16.actual50498695624.metadata-source-derivation.v1",complete_original_source:metadataOriginal,complete_derived_source:metadata,edits:metadataEdits,unchanged_official_function:official,original_complete_module:{blob_sha:input.base.collector_receive.blob_sha,...pin(input.base.collector_receive.raw)},complete_forward:true,complete_reverse:true}));
add("driver-bound-derivation.json",json({schema:"heptatorch.adam16.actual50498695624.relay-proof-bounds.v1",complete_original_source:initialDriver,complete_derived_source:driver,edits:driverEdits,complete_forward:true,complete_reverse:true}));
add("original-run.json",input.original_run.raw);add("original-jobs.json",input.original_jobs.raw);add("original-artifacts.json",input.original_artifacts.raw);
add("original-archive-stdout.json",input.complete_original_archive_stdout);
const sourceNames={"archive.py":"original_application_archive.py","contract.json":"original_application_contract.json","controller.py":"original_application_controller.py","run_native.py":"original_run_native.py","native.py":"original_native.py","cases.json":"original-cases.json","public_wire.py":"original_public_wire.py"};
for(const [name,target]of Object.entries(sourceNames))add(target,input.original_sources[name].raw);
add("README.md",[
"# Complete original failed Adam16 application ZIP","",
"This isolated reader receives the existing application artifact from run 50498695624, attempt 1, job 155816963433, head a7a029babf953cef2336aef795b95ece3a129156. It executes no compiler, native image, Torch, historical observer, qualifier, archive producer, or code found inside the archive.","",
"The original run and job concluded failure. The application artifact is 17316446017: 1,732,762 bytes / c61bc1d465128c0c4c476a63f2f2319abcd2b60d9125884fc0d62716352a6b39. Its original complete job log records the inner gzip as 1,763,162 bytes / c031e238b9a87d94ab0ca4170a9e1839c01caaad15759534d350cb9f2b97b520, with 310 original file records. This log observation is separate from receipt of those bytes. No archive was downloaded while constructing this source package.","",
"The finalized ZIP is downloaded once with the unchanged original authenticated API reader. The API credential is absent from the signed storage request. Full official before/after run, job, list and direct-artifact responses are preserved. Both original artifacts remain in the list; only the exact application artifact is downloaded.","",
"The entire ZIP directory, both local members, raw-deflate EOF, CRC, sizes and hashes are verified. Its two members are complete-evidence.tar.gz and complete-archive.json. The exact gzip identity is bound to the original log. The preserved gzip/TAR reader verifies all 310 payloads, PAX headers, modes, physical metadata, complete SHA-256, every padding byte and final EOF. Its single edit changes only the original producer schema and failed-application custody fields. No subset is extracted. The original ZIP preserves every file.","",
"Three ordered binary parts have lengths 675,000, 675,000 and 382,762 bytes. Each uses the unchanged twelve-field original Base64/zlib codec. Original limits remain: 900,000-byte part maximum, 1 MiB original/encoded stream, 16,384-character chunks and 4 MiB encoded population. All streams are prepared and checked before the first chunk is printed. The inherited 512 MiB ZIP-member, 16 MiB manifest/new-proof, 8 GiB TAR and total export bounds remain intact.","",
"The stdout plan, three parts, full official before/after raw responses, source admission and summary comprise exactly fourteen streams. Complete ZIP/TAR verification reports and all preserved bytes also stay in the always-uploaded receipt directory. Transport success does not change the original application failure or establish any numeric comparison result. A host receiver must additionally bind the new relay run/head/job/attempt and full stream census.","",
"File availability is reported for all 32 original case directories without treating a missing file as success or zero observations. The unchanged observer collected requests.frames.bin and responses.frames.bin containing native Owner protocol envelopes, transport/frames/report JSON and both final streams. It explicitly did not read process memory; this reader does not invent raw Owner memory captures. First F64 failure cause stays null until the original case bytes are inspected.","",
"CI uses isolated CPython 3.12 with -I -S -B. A --check-only invocation precedes the fixed readonly receipt, with two independent output paths. The single workflow preserves the entire output directory on success and failure. All source and original evidence are pinned. Reports-only publications do not trigger the workflow.","",
"Source generation, full inverses and finite review are separate from execution. Python execution, archive receipt and actual failure diagnosis remain pending until the new job produces complete evidence.",""].join("\n"));
const run=JSON.parse(input.original_run.raw),jobs=JSON.parse(input.original_jobs.raw),artifacts=JSON.parse(input.original_artifacts.raw);
need(run.id===50498695624&&run.head_sha==="a7a029babf953cef2336aef795b95ece3a129156"&&run.status==="completed"&&run.conclusion==="failure","fixed original run failure");
need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].id===155816963433&&jobs.jobs[0].conclusion==="failure","fixed original job failure");
need(artifacts.total_count===2&&artifacts.artifacts.length===2,"complete two original artifacts");
const selected=artifacts.artifacts.filter(x=>x.id===17316446017);need(selected.length===1,"one exact application archive");
const originalApp=JSON.parse(input.original_sources["contract.json"].raw),cases=JSON.parse(input.original_sources["cases.json"].raw);
need(cases.expected_case_count===cases.cases.length&&cases.cases.length===16,"all original sixteen cases");
need(equal(pin(input.original_sources["cases.json"].raw),originalApp.fixed_case_source),"whole original case pin");
const limits=JSON.parse(input.original_collector_contract).limits;
const contract={
schema:"heptatorch.adam16.actual50498695624.fixed-original-ZIP-relay.v1",namespace:input.namespace.split("/").at(-1),
repository:"TrillionniumFoundation/HeptaTorch",repository_id:1458991568,run_id:50498695624,job_id:155816963433,workflow_id:460236481,
run_head:"a7a029babf953cef2336aef795b95ece3a129156",run_attempt:1,branch:"hia/continuation-20261215",
original_workflow:".github/workflows/hia-main3777-adam-order-native16.yml",original_run_conclusion:"failure",original_job_conclusion:"failure",
artifact_id:17316446017,artifact_name:"hia-main3777-adam16-application-50498695624-1",
zip:{bytes:1732762,sha256:"c61bc1d465128c0c4c476a63f2f2319abcd2b60d9125884fc0d62716352a6b39"},
gzip:{bytes:1763162,sha256:"c031e238b9a87d94ab0ca4170a9e1839c01caaad15759534d350cb9f2b97b520"},
original_complete_file_count:310,complete_original_steps:jobs.jobs[0].steps,complete_fixed_artifact:selected[0],complete_original_artifacts:artifacts.artifacts,
complete_original_log:input.original_complete_job_log,original_application_source:originalApp.source,original_Owner_source:originalApp.Owner_source,
fixed_case_source:originalApp.fixed_case_source,complete_original_case_objects_preserved:true,planned_original_images:2,planned_original_cases_per_image:16,
original_case_names:cases.cases.map((value,ordinal)=>({ordinal,name:value.name})),
original_application_qualification:"HOLD",archive_application_status:"INCOMPLETE_OR_FAILED",
original_observer_process_memory_accessed:false,raw_Owner_memory_received:false,native_executed:false,Torch_executed:false,
archive_received:false,numeric_failure_cause:null,part_bytes:675000,planned_part_lengths:[675000,675000,382762],
planned_stdout_streams:14,limits,original_limits_unchanged:true,selection_subset:[],complete_original_files_verified_not_executed:true,
workflow_path:input.workflow_path,files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,pin(raw)])),qualification:"TRANSPORT_ONLY"};
need(selected[0].size_in_bytes===contract.zip.bytes&&selected[0].digest==="sha256:"+contract.zip.sha256,"fixed original whole ZIP identity");
add("source-contract.json",json(contract));
add("source-lock.json",json({schema:"heptatorch.adam16.actual50498695624.relay-source-lock.v1",namespace:input.namespace,files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,pin(raw)])),complete_original_module_sources_preserved:true,archive_and_native_not_executed:true}));
const pins=Object.fromEntries(Object.entries(files).map(([name,raw])=>[input.namespace+"/"+name,pin(raw)]));
const check=[
"set -euo pipefail","python3.12 -I -S -B - <<'PY'","import hashlib,json,os,stat,sys","from pathlib import Path",
"assert __debug__ and sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12)",
"assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize",
"pins="+JSON.stringify(pins,null,2),
"fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')",
"for name,wanted in pins.items():","    path=Path(name).absolute(); before=path.lstat()",
"    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1",
"    raw=path.read_bytes(); after=path.lstat()",
"    assert all(getattr(before,key)==getattr(after,key) for key in fields)",
"    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==wanted,name",
"    if name.endswith('.py'): compile(raw,str(path),'exec',dont_inherit=True,optimize=0)",
"print(json.dumps({'status':'PASS_COMPLETE_FIXED_RELAY_SOURCE_PINS_ONLY','complete_source_files':len(pins),'native_executed':False},sort_keys=True))",
"PY",'python3.12 -I -S -B '+input.namespace+'/receive.py --check-only --output "$RUNNER_TEMP/main3777-adam16-original-zip/check"'].join("\n");
const oldWF=JSON.parse(input.base.collector_workflow.raw),checkout=oldWF.jobs.prepare.steps[0].uses,upload=oldWF.jobs.prepare.steps.find(s=>s.uses?.startsWith("actions/upload-artifact@")).uses;
const workflow={name:"Receive the complete original failed Adam16 application ZIP",
on:{push:{branches:["main","hia/continuation-20261215"],paths:[input.workflow_path,input.namespace+"/**"]}},
permissions:{contents:"read",actions:"read"},jobs:{relay:{"runs-on":"ubuntu-24.04","timeout-minutes":30,steps:[
{name:"Checkout the fixed readonly Adam16 original ZIP reader",uses:checkout,with:{"persist-credentials":false,"sparse-checkout":input.namespace+"\n"+input.workflow_path,"sparse-checkout-cone-mode":false,ref:"$"+"{{ github.sha }}"}},
{name:"Bind and compile every complete source and fixed original identity",run:check},
{name:"Receive and relay the entire fixed original failed application ZIP",id:"receipt",env:{GITHUB_TOKEN:"$"+"{{ github.token }}"},run:'set -euo pipefail\npython3.12 -I -S -B '+input.namespace+'/receive.py --output "$RUNNER_TEMP/main3777-adam16-original-zip/actual"'},
{name:"Preserve every original byte and receipt failure",if:"always()",uses:upload,with:{name:"main3777-adam16-original-zip-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}",path:"$"+"{{ runner.temp }}/main3777-adam16-original-zip","include-hidden-files":true,"if-no-files-found":"error","retention-days":30,"compression-level":6}}
]}}};
const production=Object.fromEntries(Object.entries(files).map(([name,raw])=>[input.namespace+"/"+name,raw]));production[input.workflow_path]=json(workflow);
const roster=Object.entries(production).map(([path,raw])=>({path,...pin(raw)}));
return {schema:"heptatorch.adam16.actual50498695624.complete-relay-production.v1",files:production,roster,archive_derivation:archiveDerivation,metadata_edits:metadataEdits,driver_bound_edits:driverEdits,original_case_source:contract.fixed_case_source,original_limits:limits,actual_archive_received:false,native_or_Torch_reexecuted:false,original_application_failure_preserved:true,complete_source_identity:pin(json(roster))};
}