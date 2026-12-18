function createCurrent3206SuccessReportWindows(identity){
"use strict";
const NS="tools/current_f32_opcode69_view_success_reports_v1";
const HOST="tools/current_f32_opcode69_view_success_reports_host_v1";
const PINS=freeze({
  "tools/current_f32_opcode69_view_success_reports_v1/receive.py": {
    "bytes": 68324,
    "sha256": "75300eb6870e23bfa8941decd5cfafd39f54a1ffd514c1ad8a8a33834053fd95"
  },
  "tools/current_f32_opcode69_view_success_reports_v1/source-contract.json": {
    "bytes": 64997,
    "sha256": "2d4ceb807ea443938623eb4347c861999bc7ccf2aa44773e12e2fb79fadb1361"
  },
  "tools/current_f32_opcode69_view_success_reports_v1/actual-success.json": {
    "bytes": 205962,
    "sha256": "51c76b3f83e5dfc7d8e8118d3dee23534a59bb3efea1f30e8225982d77f157fd"
  },
  "tools/current_f32_opcode69_view_success_reports_v1/README.md": {
    "bytes": 5075,
    "sha256": "4f7716a5943757a008d8bf2fcc37e63a9d8917ad0cac3654e945171bc535e447"
  },
  "tools/current_f32_opcode69_view_success_reports_v1/original-qualifier.py": {
    "bytes": 15186,
    "sha256": "b1dd3d98f5a8778d328f2affca6af1f9a4a4a106f0e4c97bd0b55c57bd5b1b22"
  },
  "tools/current_f32_opcode69_view_success_reports_v1/source-ledger.json": {
    "bytes": 101864,
    "sha256": "7e2891972cf0e61c6785779bbed4fb16a3fea3b9f3d04e6dbde4d4d5acbcbcb1"
  },
  ".github/workflows/hia-current-f32-opcode69-view-success-reports.yml": {
    "bytes": 24482,
    "sha256": "bce1dedc00661e8c939296ef905d18966571a9838a9fac93d719c76d98fef967"
  },
  "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/scoped_complete2487_binary_pure_values_v1/receive.py": {
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/receive.py": {
    "bytes": 70540,
    "sha256": "090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/source-contract.json": {
    "bytes": 67266,
    "sha256": "f5f6382cdf3ef99b9af33c1f2dce83caf4096a81a6c3792b18ac0041cd7d570b"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/README.md": {
    "bytes": 7364,
    "sha256": "f6d1194de439dfecd5a3ff2fb5b71579ad2d3e3d4ab67ebf188ae3aff7ed885d"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/actual-owner69-failure.json": {
    "bytes": 629105,
    "sha256": "071325bf4e5cf77f2bf9a38db3be2ddc891527074df6e187ede7fb15c715b448"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/source-edits.json": {
    "bytes": 165714,
    "sha256": "0a3105db049a3d668bbf3424521391542476b2765dd07cfb9e14421ceec1ed7a"
  },
  ".github/workflows/hia-current-f32-small-reduce-failure-recovery.yml": {
    "bytes": 10165,
    "sha256": "f2660dcfab327d6f88c3cb7f91f7116e973ca1c83f937692460c8b1cf2607b49"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/whole_payload_host_v2/streaming-sha256.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "tools/complete_original_job_logs_host_v1/strict-json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "tools/complete_original_job_logs_host_v1/utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "tools/explicit2492_short32_failure_host_v1/transport.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "tools/current_f32_small_reduce_reports_relay_host_v1/receive.js": {
    "bytes": 32156,
    "sha256": "c86c9a90990cfd7d521fc40890a673f1f40d38e214b1b6b4a36f190e8656c50b"
  }
});
const PROOFS=freeze(["complete-fixed-ZIP-readback.json","complete-fixed-TAR-readback.json","complete-original-stage-custody.json","complete-fixed-group-census.json","complete-official-custody.json","source-admission/source-proof.json","source-admission/original-source-gate/source-proof.json","source-admission/actual-original-source-identities.json","complete-report-structure.json","complete-preparation-receipt.json"]);
const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
const CHUNK_KEYS=["status",...CODEC_FIELDS].sort();
const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
const cache=new WeakMap(),sessions=new WeakMap();

function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}
function need(v,r){if(!v)throw Error("Current3206 complete report windows: "+r);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v!==null&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function eq(a,b){return canon(a)===canon(b);}
function integer(v,min,max,label){need(Number.isSafeInteger(v)&&v>=min&&v<=max,label);}
function fact(p,max,label){need(p&&eq(Object.keys(p).sort(),["bytes","sha256"])&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=max&&typeof p.sha256==="string"&&/^[0-9a-f]{64}$/.test(p.sha256),label);}
function pin(raw,want,label){need(typeof raw==="string"||raw instanceof Uint8Array,"whole raw "+label);const got=identity(raw);need(eq(got,want),"whole identity "+label);return got;}
function keys(v,want,label){need(v&&typeof v==="object"&&!Array.isArray(v)&&eq(Object.keys(v).sort(),[...want].sort()),label);}
function physical(p,n,label){keys(p,["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"],label);for(const v of Object.values(p))need(Number.isSafeInteger(v)||(v&&eq(Object.keys(v),["exact_integer"])&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer)),label+" exact integer");need((p.st_mode&61440)===32768&&p.st_nlink===1&&p.st_size===n,label+" one full regular file");}
function functionBody(source,name){const needle="def "+name+"(";const starts=[...source.matchAll(new RegExp("^def "+name+"\\(","gm"))];need(starts.length===1,"one whole function "+name);const at=starts[0].index;const first=source.indexOf("\n",at)+1;let end=source.length;for(const m of source.slice(first).matchAll(/^[^\s#]/gm)){end=first+m.index;break;}return source.slice(at,end).trimEnd()+"\n";}
function wholeDerivation(row,original,current){
 pin(original,row.input,"entire derivation parent");pin(current,row.output,"entire derivation candidate");need(row.complete_original_source===original,"whole original source retained");
 let value=original;for(const e of row.edits){pin(value,e.input,e.label+" input");need(typeof e.before==="string"&&e.before.length&&typeof e.after==="string"&&e.after.length&&e.before!==e.after,"literal edit");const at=[];let p=0;while((p=value.indexOf(e.before,p))>=0){at.push(p);p+=e.before.length;}need(at.length===e.count&&eq(e.positions,at.map((x,i)=>({before_byte_offset:x,after_byte_offset:x+i*(e.after.length-e.before.length)}))),"entire byte-coordinate census");value=value.split(e.before).join(e.after);pin(value,e.output,e.label+" output");need(value.split(e.after).length-1===e.count,"unique complete inverse population");}
 need(value===current,"whole forward equality");let global=current,coordinate=current;
 for(const e of [...row.edits].reverse()){need(global.split(e.after).length-1===e.count,"inverse count");global=global.split(e.after).join(e.before);for(const p of [...e.positions].reverse()){const at=p.after_byte_offset;need(coordinate.slice(at,at+e.after.length)===e.after,"whole coordinate inverse");coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}pin(global,e.input,"global inverse");pin(coordinate,e.input,"coordinate inverse");}
 need(global===original&&coordinate===original,"both whole inverses");return{input:row.input,output:row.output,transactions:row.edits.length,complete_forward_equal:true,complete_coordinate_inverse_equal:true,complete_global_inverse_equal:true};
}
function admitSources(input){
 keys(input,Object.keys(PINS),"exact complete source population");const sources={};for(const[n,p]of Object.entries(PINS)){need(typeof input[n]==="string","full source text "+n);pin(input[n],p,n);sources[n]=input[n];}
 const deps=JSON.parse(sources["tools/whole_payload_host_v2/dependencies.json"]),parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const codec=new Function(deps.codec.source)(),transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()(),json=t=>parse(t).value;
 const contract=json(sources[NS+"/source-contract.json"]),ledger=json(sources[NS+"/source-ledger.json"]),workflow=json(sources[contract.current_workflow]),capsule=json(sources[NS+"/actual-success.json"]);
 need(contract.schema==="heptatorch.current3206.success-reports.bounded-window-contract.v1"&&contract.current_namespace===NS&&contract.host_namespace===HOST&&contract.run_id===50265253324&&contract.job_id===155033555670&&contract.artifact_id===17216583986&&contract.run_head==="9dddce8d1dd3fc0b4d7626c432573468b9867bb2"&&contract.original_member_count===60671&&contract.original_regular_file_bytes===3594754041,"exact immutable original success profile");
 need(eq(contract.zip,{bytes:765142897,sha256:"50751057ba3c36522367e1bb941342490a3039916e3acf50eae69829e04572b2"})&&contract.public_qualification==="HOLD","full original archive identity");
 pin(sources[NS+"/source-contract.json"],ledger.contract,"entire current contract");need(eq(ledger.legacy_inputs,contract.legacy_source_pins),"all legacy inputs");
 keys(ledger.own_files,["receive.py","source-contract.json","actual-success.json","README.md","original-qualifier.py"].map(n=>NS+"/"+n),"five complete current production source pins");
 for(const[n,p]of Object.entries({...ledger.own_files,...ledger.legacy_inputs}))pin(sources[n],p,"source ledger "+n);
 let offset=0;for(const r of ledger.complete_source_assembly){pin(r.complete_source,{bytes:r.bytes,sha256:r.sha256},"whole module section "+r.name);need(r.byte_offset===offset,"all module section byte positions");offset+=r.bytes+1;}
 need(ledger.complete_source_assembly.map(r=>r.complete_source).join("\n")===sources[NS+"/receive.py"],"entire receiving module assembly");
 const original=sources["tools/current_f32_small_reduce_failure_recovery_v1/receive.py"],derived=[];
 for(const[name,row]of Object.entries(ledger.derived_functions))derived.push(wholeDerivation(row.derivation,functionBody(original,row.original_name),functionBody(sources[NS+"/receive.py"],name)));
 need(derived.length===3&&derived.reduce((n,r)=>n+r.transactions,0)===11,"all three complete function derivations");
 for(const[name,p]of Object.entries(ledger.unchanged_bootstrap_functions)){const a=functionBody(original,name),b=functionBody(sources[NS+"/receive.py"],name);need(a===b,"whole unchanged bootstrap "+name);pin(a,p,name);}
 need(Object.keys(ledger.unchanged_bootstrap_functions).length===8,"all8 unchanged original helpers");
 pin(sources[NS+"/actual-success.json"],contract.actual_success_capsule.identity,"complete official capture");
 for(const[n,raw]of Object.entries(capsule.complete_official))pin(raw,capsule.complete_official_identities[n],"full actual official "+n);
 need(eq(json(capsule.complete_official["run.json"]),contract.expected_run_metadata)&&eq(json(capsule.complete_official["jobs.json"]).jobs,contract.expected_jobs)&&eq(json(capsule.complete_official["artifacts.json"]).artifacts,contract.expected_artifacts_metadata)&&eq(capsule.complete_JSON_records.at(-1),contract.complete_actual_original_archive_readback),"entire actual terminal metadata");
 const oldContract=json(sources["tools/current_f32_small_reduce_failure_recovery_v1/source-contract.json"]);
 need(eq(contract.limits,oldContract.limits)&&eq(contract.window_limits,{maximum_part_raw_bytes:1048576,maximum_part_encoded_characters:1400000,maximum_proof_bytes:1048576,maximum_window_encoded_characters:4194304,maximum_window_part_encoded_characters:3145728,maximum_windows:16,maximum_parallel_windows:3,maximum_handoff_raw_bytes:201326592,maximum_handoff_members:384}),"unchanged original and tighter window limits");
 need(eq(Object.keys(workflow.jobs).sort(),["prepare","windows"])&&eq(workflow.permissions,{contents:"read",actions:"read"})&&workflow.jobs.prepare.steps.length===10&&workflow.jobs.windows.steps.length===7&&workflow.jobs.prepare["timeout-minutes"]===30&&workflow.jobs.windows["timeout-minutes"]===30&&workflow.jobs.windows.strategy["fail-fast"]===false&&workflow.jobs.windows.strategy["max-parallel"]===3,"whole bounded read-only workflow");
 const qualifier=sources[NS+"/original-qualifier.py"];pin(qualifier,contract.original_qualifier_bridge.original,"whole original14-field qualifier");need(qualifier.includes('TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",\n                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",\n                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")'),"exact original tensor fields");
 const result=freeze({schema:"heptatorch.current3206.success-reports.host-source-admission.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY",complete_source_count:Object.keys(PINS).length,complete_source_pins:PINS,complete_whole_function_derivations:derived,unchanged_bootstrap_functions:ledger.unchanged_bootstrap_functions,Python_executed:false,native_executed:false,actual_positive_received:false});
 cache.set(result,{sources,contract,ledger,workflow,capsule,oldContract,streaming,codec,transport,utf8,json});return result;
}
function one(rows,status,predicate=()=>true){const r=rows.filter(x=>x.value.status===status&&predicate(x.value));need(r.length===1,"exactly one "+status);return r[0].value;}
function orderedStreams(pop,expected){const observed=[];for(const r of pop.rows){const m=r.value.original_member;if(observed.at(-1)!==m)observed.push(m);}need(eq(observed,expected),"every complete stream in original global order without interleaving or duplication");}
function decode(s,pop,member,role,want,proof=true){fact(want,1048576,"bounded full payload "+member);if(!proof)need(pop.rows.filter(r=>r.value.original_member===member).reduce((n,r)=>n+r.value.encoded.length,0)<=1400000,"entire tighter original part encoding");const r=s.transport.decodeChunks(pop.rows,member,role,want,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});return r;}
function plainRows(rows){return rows.filter(r=>!CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k)));}
function noExecution(value,label){for(const k of["native_executed","Torch_executed","original_qualifier_reexecuted"])need(value[k]===false,label+" "+k);need(value.public_qualification==="HOLD",label+" bounded receipt only");}

function binaryPopulation(rows,allowed,max){
 const selected=rows.filter(r=>CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k)));let encoded=0;
 for(const r of selected){const v=r.value;need(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","every binary-shaped row has exact status");need(eq(Object.keys(v).sort(),CHUNK_KEYS),"all and only12 codec fields");need(allowed.has(v.original_member)&&allowed.get(v.original_member)===v.role,"every member and role expected");need(typeof v.encoded==="string"&&v.encoded.length<=16384,"bounded original chunk");encoded+=v.encoded.length;}
 need(encoded<=max,"complete encoded log bound");
 for(const[member]of allowed){const p=selected.filter(r=>r.value.original_member===member);need(p.length>0&&p.length===p[0].value.chunk_count,"complete stream population");for(let i=0;i<p.length;i++)need(p[i].value.chunk_index===i&&p[i].value.chunk_count===p.length&&p[i].value.text_offset===i*16384,"ordered complete chunks without duplicate or gap");}
 return {rows:selected,encoded};
}

function differences(actual,reference){
 const rows=[];for(const field of FIELDS){need(Object.prototype.hasOwnProperty.call(actual,field)&&Object.prototype.hasOwnProperty.call(reference,field),"complete tensor field "+field);if(!eq(actual[field],reference[field]))rows.push({field,actual:actual[field],reference:reference[field]});}return rows;
}
function diagnose(pure,reference){
 need(pure.status==="PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF"&&pure.public_frames===232&&pure.complete_owner_observations===244&&pure.original_refusals===6&&pure.trajectories.length===26&&reference.trajectories.length===13,"all original trajectories");
 need(reference.schema==="heptatorch.current-f32-small-reduce.reference.v1"&&reference.status==="PASS_ALL_THIRTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES"
 &&reference.Torch_executed===true&&reference.native_executed===false&&reference.allow_unverified_local===false
 &&reference.actual_version==="2.15.0+cpu"&&reference.actual_git_version==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 &&reference.cpu_capability==="AVX2"&&reference.c10_cpu_capability==="AVX2"&&reference.actual_threads===1&&reference.complete_official_wheel_after_numerical_program===true,"whole pinned reference scope");
 const all=[],history=[],counts={selected_trajectories:0,selected_tensor_pairs:0,selected_observations:0,fields_compared:0};
 for(let i=0;i<13;i++){const p=pure.trajectories[i],c=pure.trajectories[13+i],r=reference.trajectories[i];
 need(p.variant==="parent"&&c.variant==="candidate"&&p.index===i&&c.index===i,"original role order");const a=c.trajectory,b=p.trajectory;
 need(eq(a.recipe,b.recipe)&&eq(a.recipe,r.recipe)&&a.selected===b.selected&&a.selected===r.selected&&eq(a.observations.map(x=>x.label),b.observations.map(x=>x.label))&&eq(a.observations.map(x=>x.label),r.observations.map(x=>x.label)),"all complete recipes/labels");
 if(!a.selected)continue;counts.selected_trajectories++;
 for(let j=0;j<a.observations.length;j++){const o=a.observations[j],e=r.observations[j];need(eq(Object.keys(o.tensors).sort(),Object.keys(e.tensors).sort()),"all tensor roles");counts.selected_observations++;
 for(const name of Object.keys(o.tensors)){const l=o.tensors[name],rr=e.tensors[name],found=differences(l,rr),at={case_index:i,recipe:a.recipe,observation_index:j,label:o.label,tensor:name};counts.selected_tensor_pairs++;counts.fields_compared+=14;if(found.length)all.push({...at,complete_field_differences:found});if((l.grad_fn!==null)!==(rr.grad_fn!==null)||rr.device!=="cpu")history.push({...at,actual_grad_fn:l.grad_fn,reference_grad_fn:rr.grad_fn,reference_device:rr.device});}}}
 return{schema:"heptatorch.owner69.actual-whole-report-fourteen-field-differences.v1",status:"COMPLETE_FIELDS_FROM_ACTUAL_RECEIVED_REPORTS_ONLY",unchanged_original_fields:[...FIELDS],counts,complete_tensor_field_differences:all,complete_history_or_device_differences:history,first_original_fourteen_field_failure:all.length?{...all[0],first_field_under_original_short_circuit:all[0].complete_field_differences[0]}:null,report_bytes_changed:false,Python_qualifier_reexecuted:false,native_reexecuted:false,full_Owner_CAS_received:false,original_failure_reclassified:false,public_qualification:"HOLD"};
}



function metadata(s,raw,head,windowCount){
 keys(raw,["run","jobs","artifacts"],"all3 complete official metadata resources");
 need(typeof head==="string"&&/^[0-9a-f]{40}$/.test(head),"explicit immutable published receiving head");
 for(const x of Object.values(raw))need(typeof x==="string"&&identity(x).bytes<=33554432,"bounded complete official text");
 const run=s.json(raw.run),j=s.json(raw.jobs),a=s.json(raw.artifacts),c=s.contract;
 need(run.repository.full_name===c.repository&&run.path===c.current_workflow&&run.head_sha===head&&run.head_branch==="hia/continuation-20261215"&&run.run_attempt===1&&["push","workflow_dispatch"].includes(run.event)&&["in_progress","completed"].includes(run.status)&&run.id!==c.run_id,"one actual read-only receiving run");
 integer(run.id,1,Number.MAX_SAFE_INTEGER,"current run ID");
 need(Number.isSafeInteger(j.total_count)&&j.total_count===j.jobs.length&&j.jobs.length>=1&&j.jobs.length<=17&&new Set(j.jobs.map(v=>v.id)).size===j.jobs.length,"whole official receiving-job census");
 const prepare=j.jobs.filter(x=>x.name===s.workflow.jobs.prepare.name);need(prepare.length===1,"one complete preparation job");
 const windows=new Map();
 for(const job of j.jobs){need(job.run_id===run.id&&job.head_sha===head&&job.run_attempt===1,"same actual receiving run/head/attempt");if(job===prepare[0])continue;const prefix="Receive complete current3206 report window ";need(job.name.startsWith(prefix)&&/^(?:0|[1-9][0-9]*)$/.test(job.name.slice(prefix.length)),"exact matrix window job");const n=Number(job.name.slice(prefix.length));integer(n,0,15,"bounded matrix window");need(!windows.has(n),"one actual job per window");windows.set(n,job);}
 if(windowCount!==undefined){need(j.jobs.length===windowCount+1&&eq([...windows.keys()].sort((a,b)=>a-b),Array.from({length:windowCount},(_,i)=>i)),"entire actual window-job population");}
 need(Number.isSafeInteger(a.total_count)&&a.total_count===a.artifacts.length&&a.total_count>=1&&a.total_count<=19&&new Set(a.artifacts.map(v=>v.id)).size===a.artifacts.length&&new Set(a.artifacts.map(v=>v.name)).size===a.artifacts.length,"entire official current artifact census");
 for(const artifact of a.artifacts){need(artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===head&&artifact.workflow_run.head_branch==="hia/continuation-20261215"&&artifact.expired===false&&typeof artifact.digest==="string"&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"every complete current artifact has fixed origin");integer(artifact.size_in_bytes,1,2147483648,"whole artifact bound");}
 return{run,jobs:j.jobs,prepare:prepare[0],windows,artifacts:a.artifacts,raw_identities:Object.fromEntries(Object.entries(raw).map(([n,v])=>[n,identity(v)]))};
}
function completeJob(s,job,kind,retried=false){
 const declared=s.workflow.jobs[kind].steps,post=declared.filter(x=>x.uses?.startsWith("actions/checkout@")).reverse().map(x=>"Post "+x.name);
 const names=["Set up job",...declared.map(x=>x.name),...post,"Complete job"];
 need(job.status==="completed"&&Array.isArray(job.steps)&&job.steps.length===names.length,"every declared, post and terminal step");
 let number=0;
 for(let i=0;i<names.length;i++){const step=job.steps[i];need(step.name===names[i]&&step.status==="completed"&&Number.isSafeInteger(step.number)&&step.number>number,"entire actual ordered step "+i);if(i<=declared.length)need(step.number===i+1,"declared original step number "+i);number=step.number;
 let conclusion="success";if(kind==="prepare"&&i===7)conclusion=retried?"failure":"success";if(kind==="prepare"&&i===8)conclusion=retried?"success":"skipped";need(step.conclusion===conclusion,"exact successful source/readback/upload/post outcome "+i);}
 need(job.conclusion==="success"||(kind==="prepare"&&retried&&job.conclusion==="failure"),"no receiving failure except preserved first upload with completed retry");
 return{job:job.id,name:job.name,conclusion:job.conclusion,complete_steps:job.steps,first_upload_failure_preserved:kind==="prepare"&&retried};
}
function sourceExecution(s,rows,m,phase){
 const value=one(rows,phase==="check"?"PASS_COMPLETE_CURRENT3206_READ_ONLY_WINDOW_SOURCES_ONLY":phase==="prepare"?"PASS_COMPLETE_CURRENT3206_WINDOW_PREPARATION_ONLY":"PASS_COMPLETE_CURRENT3206_REPORT_WINDOW_ONLY",v=>v.phase===phase);
 need(value.schema==="heptatorch.current3206.success-reports.read-only-execution.v1"&&value.current_run===m.run.id&&value.current_head===m.run.head_sha,"actual complete read-only phase identity");
 noExecution(value,"whole phase");need(value.archived_code_executed===false&&value.original_failure_reclassified===false&&!value.failure,"no hidden execution or failure");
 return value;
}
function validateIndex(s,index,indexIdentity){
 const c=s.contract;fact(indexIdentity,1048576,"whole bounded index");
 need(index.schema==="heptatorch.current3206.success-reports.complete-window-index.v1"&&index.status==="COMPLETE_ALL_ORIGINAL_CURRENT3206_FILE_WINDOWS"&&eq(index.source_contract,identity(s.sources[NS+"/source-contract.json"]))&&index.fixed_original_run===c.run_id&&index.fixed_original_job===c.job_id&&index.fixed_original_head===c.run_head&&index.fixed_original_artifact===c.artifact_id&&eq(index.fixed_original_ZIP,c.zip)&&eq(index.fixed_original_manifest,c.known_zip_member_pins["manifest.json"]),"entire original archive origin in index");
 for(const k of["all_file_ranges_cover_exact_original_EOF","all_whole_original_file_SHA256_recomputed","no_original_data_parsed_projected_or_rewritten_in_transfer"])need(index[k]===true,"full transfer assertion "+k);
 noExecution(index,"complete index");need(index.archived_code_executed===false,"no archived execution");
 fact(index.whole_original_TAR,c.limits.maximum_tar_bytes,"whole original TAR");
 const expected=[];for(const group of["reports","sources","manifest"]){const spec=c.groups[group];for(const name of spec.members)expected.push({kind:spec.kind,name,group});}
 const files=index.complete_original_files,parts=index.complete_parts,groups=index.windows;
 need(Array.isArray(files)&&files.length===53&&Array.isArray(parts)&&parts.length>=53&&parts.length<=384&&Array.isArray(groups)&&groups.length>=1&&groups.length<=16,"complete fixed original population");
 let cursor=0,total=0;const members={};
 for(let i=0;i<53;i++){const row=files[i],e=expected[i];keys(row,["index","original_archive","original_path","original_group","identity","original_group_record","received_physical","first_part","part_count"],"entire original file record");fact(row.identity,201326592,"whole original file "+e.name);
 need(row.index===i&&row.original_archive===e.kind&&row.original_path===e.name&&row.original_group===e.group&&row.first_part===cursor&&eq(row.identity,row.original_group_record.identity),"exact ordered full file "+e.name);
 physical(row.received_physical,row.identity.bytes,"complete selected physical file");
 const r=row.original_group_record;if(e.kind==="tar"){keys(r,["identity","original_physical","original_mode"],"original TAR record");physical(r.original_physical,row.identity.bytes,"complete original TAR physical");need(Number.isInteger(r.original_mode)&&r.original_mode===(r.original_physical.st_mode&4095)&&r.original_mode===(row.received_physical.st_mode&4095),"complete original mode");}
 else{keys(r,["identity","received_physical"],"original ZIP metadata record");need(eq(row.received_physical,r.received_physical),"whole original ZIP metadata physical");}
 if(c.whole_original_stage_inputs[e.name])need(eq(row.identity,c.whole_original_stage_inputs[e.name]),"fixed complete stage source "+e.name);
 if(e.kind==="zip"&&c.known_zip_member_pins[e.name])need(eq(row.identity,c.known_zip_member_pins[e.name]),"fixed original metadata "+e.name);
 const count=Math.max(1,Math.ceil(row.identity.bytes/1048576));need(row.part_count===count&&cursor+count<=parts.length,"entire original extent partition");
 let offset=0;for(let j=0;j<count;j++,cursor++){const p=parts[cursor],length=Math.min(1048576,row.identity.bytes-offset),number=String(cursor).padStart(6,"0");keys(p,["index","file_index","part_index","offset","original_file_identity","identity","path","stream_member","stream_role","chunks","encoded_characters"],"entire part record");fact(p.identity,1048576,"whole bounded original part");
 need(p.index===cursor&&p.file_index===i&&p.part_index===j&&p.offset===offset&&p.identity.bytes===length&&eq(p.original_file_identity,row.identity)&&p.path==="parts/"+number+".bin"&&p.stream_member==="current3206-original-window/"+number&&p.stream_role==="current3206-original-file-byte-window","exact ordered original byte interval");
 integer(p.encoded_characters,4,1400000,"complete encoded part");need(p.encoded_characters%4===0&&p.chunks===Math.ceil(p.encoded_characters/16384),"complete original chunk census");members[p.path]=p.identity;offset+=length;}
 need(offset===row.identity.bytes,"exact original file EOF");total+=offset;
 }
 need(cursor===parts.length&&total===index.complete_original_bytes&&total<=201326592,"all exact original selected bytes");
 const flat=[];for(let n=0;n<groups.length;n++){const g=groups[n];keys(g,["index","parts","encoded_characters"],"entire window record");need(g.index===n&&Array.isArray(g.parts)&&g.parts.length>0,"nonempty ordered window");for(const v of g.parts)integer(v,0,parts.length-1,"whole original part index");flat.push(...g.parts);const encoded=g.parts.reduce((sum,i)=>sum+parts[i].encoded_characters,0);need(g.encoded_characters===encoded&&encoded<=3145728,"whole smaller window encoded limit");if(n+1<groups.length)need(encoded+parts[groups[n+1].parts[0]].encoded_characters>3145728,"original deterministic complete window packing");}
 need(eq(flat,Array.from({length:parts.length},(_,i)=>i)),"every byte part assigned once globally, without duplicate or gap");
 keys(index.complete_transport_proofs,PROOFS,"all10 complete preparation proofs");
 for(let i=0;i<PROOFS.length;i++){const p=index.complete_transport_proofs[PROOFS[i]],path="proofs/"+String(i).padStart(2,"0")+".json";keys(p,["path","identity","original_received_physical"],"whole preparation proof pin");fact(p.identity,1048576,"bounded complete proof");need(p.path===path,"fixed proof position");physical(p.original_received_physical,p.identity.bytes,"whole preparation proof physical");members[path]=p.identity;}
 need(eq(index.handoff_members,members)&&index.handoff_member_count===Object.keys(members).length+1&&index.handoff_member_count<=384,"complete handoff member roster without unknown files");
 const raw=Object.values(members).reduce((n,p)=>n+p.bytes,0)+indexIdentity.bytes;need(raw<=201326592,"entire handoff raw within original total limit");
 return{files,parts,groups,members:{...members,"index.json":indexIdentity},raw_bytes:raw};
}
function validateSourceProof(s,proof,oldProof){
 need(proof.schema==="heptatorch.current3206.success-reports.source-proof.v1"&&proof.status==="PASS_COMPLETE_CURRENT3206_READ_ONLY_WINDOW_SOURCES_ONLY"&&eq(proof.source_contract,identity(s.sources[NS+"/source-contract.json"]))&&eq(proof.source_ledger,identity(s.sources[NS+"/source-ledger.json"]))&&eq(proof.current_receiver,identity(s.sources[NS+"/receive.py"]))&&proof.derived_whole_function_count===3,"whole current source proof");
 for(const k of["entire_original_source_gate_and_controls_executed","original_container_helpers_imported_unchanged","whole_original_qualifier_inverse","all_original14_tensor_fields_unchanged"])need(proof[k]===true,"whole source predicate "+k);
 noExecution(proof,"current source proof");for(const k of["any_original_artifact_received_by_source_checks","archived_code_executed","compiler_executed","original_failure_reclassified"])need(proof[k]===false,"read-only source scope "+k);
 const roles={current:{...s.ledger.own_files,[NS+"/source-ledger.json"]:identity(s.sources[NS+"/source-ledger.json"]),[s.contract.current_workflow]:identity(s.sources[s.contract.current_workflow])},legacy:s.contract.legacy_source_pins,actual:s.contract.actual_source_pins,baseline:s.contract.baseline_source_pins},seen=new Set();
 need(Object.keys(proof.complete_source_identities).length===51,"all51 complete physical source inputs");
 for(const[path,row]of Object.entries(proof.complete_source_identities)){need(typeof path==="string"&&path.startsWith("/")&&!path.split("/").some(v=>v===".."||v===".")&&roles[row.role]&&roles[row.role][row.relative]&&path.endsWith("/"+row.relative),"one complete physical source role");const key=row.role+":"+row.relative;need(!seen.has(key)&&eq(row.identity,roles[row.role][row.relative]),"every exact original source identity");seen.add(key);physical(row.physical,row.identity.bytes,"current whole source physical");}
 need(seen.size===51&&eq(proof.complete_actual_stage_identities,s.contract.whole_original_stage_inputs),"entire fixed35-stage source census");fact(proof.original_source_proof,1048576,"entire original source gate identity");
 if(oldProof)pin(oldProof,proof.original_source_proof,"complete original source gate bytes");
}
function validateOldSourceProof(s,proof){
 const ns="tools/current_f32_small_reduce_failure_recovery_v1",oldLedger=s.json(s.sources[ns+"/source-edits.json"]);
 need(proof.status==="PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"&&eq(proof.source_contract,identity(s.sources[ns+"/source-contract.json"]))&&eq(proof.source_ledger,identity(s.sources[ns+"/source-edits.json"]))&&eq(proof.current_receiver,identity(s.sources[ns+"/receive.py"]))&&eq(proof.copied_complete_helpers,oldLedger.copied_complete_helpers),"unchanged whole original source gate");
 need(Object.keys(proof.complete_current_sources).length===8,"entire original eight-source gate");
 for(const[n,p]of Object.entries(s.contract.legacy_source_pins)){const found=Object.entries(proof.complete_current_sources).filter(([path])=>path.endsWith("/"+n));need(found.length===1&&eq(found[0][1].identity,p),"complete original source input "+n);physical(found[0][1].physical,p.bytes,"original source physical");}
 const z=proof.complete_generic_ZIP_controls,x=proof.complete_generic_XZ_TAR_controls;
 need(z.positive_count===3&&z.rejection_count===12&&z.complete_positive_fixtures.length===3&&z.complete_rejections.length===12&&z.complete_rejections.every(v=>v.rejected===true&&v.fixture_not_actual_archive===true)&&z.actual_fixed_artifact_executed_by_controls===false,"all original complete ZIP controls");
 need(x.positive_count===1&&x.rejection_count===20&&x.complete_rejections.length===20&&x.complete_rejections.every(v=>v.rejected===true&&v.fixture_not_actual_archive===true)&&x.fixture_not_actual_archive===true&&x.actual_original_archive_received_by_controls===false,"all original complete XZ/TAR controls");
 noExecution(proof,"original source proof");for(const k of["actual_original_archive_received_by_source_controls","original_predicates_changed","archived_code_executed","compiler_executed","original_failure_reclassified"])need(proof[k]===false,"unchanged original scope "+k);
}
function validateZip(proof,want,members,maxMember){
 need(proof.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&proof.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&eq(proof.ZIP,want)&&proof.member_count===Object.keys(members).length&&eq(Object.keys(proof.complete_members).sort(),Object.keys(members).sort()),"entire exact original ZIP roster and hash");
 for(const k of["complete_ZIP_received","all_member_names_modes_offsets_sizes_and_CRC_verified","every_compressed_member_through_deflate_EOF","every_retained_member_rehashed_in_full"])need(proof[k]===true,"complete ZIP verification "+k);
 need(proof.geometry.all_physical_ZIP_bytes_accounted_for===true&&proof.geometry.bytes===want.bytes&&proof.geometry.entries===proof.member_count,"every original physical ZIP byte accounted for");
 let total=0;for(const[n,row]of Object.entries(proof.complete_members)){fact(row.identity,maxMember,"bounded whole ZIP member");if(members[n])need(eq(row.identity,members[n]),"whole fixed ZIP member "+n);need(row.complete_compressed_extent===true&&row.complete_uncompressed_extent_CRC32_and_SHA256===true&&(row.raw_deflate_EOF_verified===true||row.stored_payload_extent_verified===true),"whole compressed and decoded member EOF");total+=row.identity.bytes;}
 for(const k of["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])need(proof[k]===false,"read-only entire ZIP scope "+k);
 return total;
}


function validatePreparationProofs(s,index,info,texts,proofs){
 const c=s.contract,zip=proofs["complete-fixed-ZIP-readback.json"],tar=proofs["complete-fixed-TAR-readback.json"],census=proofs["complete-fixed-group-census.json"],stage=proofs["complete-original-stage-custody.json"],official=proofs["complete-official-custody.json"],source=proofs["source-admission/source-proof.json"],old=proofs["source-admission/original-source-gate/source-proof.json"],origSources=proofs["source-admission/actual-original-source-identities.json"],structure=proofs["complete-report-structure.json"],preparation=proofs["complete-preparation-receipt.json"];
 validateZip(zip,c.zip,Object.fromEntries(c.zip_members.map(n=>[n,c.known_zip_member_pins[n]||null])),c.zip.bytes);
 need(tar.status==="PASS_COMPLETE_FIXED_ORIGINAL_TAR_BYTES_ONLY"&&tar.original_file_count===60671&&tar.original_manifest_file_count===60671&&tar.original_regular_file_bytes===3594754041&&tar.selected_file_count===50&&tar.all_original_payloads_whole_rehashed===true&&tar.all_original_names_modes_order_and_sizes_verified===true,"all60671 original TAR members and every payload");
 need(eq(tar.whole_TAR.identity,index.whole_original_TAR)&&eq(tar.whole_TAR.compressed_identity,c.known_zip_member_pins["evidence.tar.xz"])&&tar.whole_TAR.complete_XZ_CRC64_and_EOF===true&&tar.whole_TAR.concatenated_or_trailing_XZ_bytes===false&&tar.whole_TAR.entire_TAR_including_end_records_and_padding_received===true&&tar.whole_TAR.zero_tail_bytes>=1024&&tar.whole_TAR.identity.bytes-tar.whole_TAR.final_member_end===tar.whole_TAR.zero_tail_bytes&&tar.whole_TAR.identity.bytes%10240===0,"entire CRC64 XZ and TAR end records through complete EOF");
 need(tar.whole_TAR.identity.bytes>=3594754041&&tar.whole_TAR.identity.bytes<=8589934592,"complete original TAR byte bound");
 physical(tar.whole_TAR.compressed_physical,c.known_zip_member_pins["evidence.tar.xz"].bytes,"whole original compressed archive");
 noExecution(tar,"whole original TAR");for(const k of["archived_code_executed","compiler_executed","original_failure_reclassified"])need(tar[k]===false,"read-only original TAR "+k);
 need(census.schema==="heptatorch.current-f32-small-reduce.failure-recovery.group-census.v1"&&eq(census.exact_original_manifest,c.known_zip_member_pins["manifest.json"])&&census.original_file_count===60671&&census.original_file_bytes===3594754041&&census.all_group_files===53&&census.all_group_parts===info.parts.length&&census.all_group_bytes===index.complete_original_bytes&&census.selected_members_truncated===false&&census.public_qualification==="HOLD","entire original fixed-file census");
 keys(census.entire_disjoint_group_population,["reports","sources","manifest"],"all original disjoint groups");
 keys(tar.complete_selected_files,info.files.filter(f=>f.original_archive==="tar").map(f=>f.original_path),"every exact selected original TAR file");
 for(const[group,spec]of Object.entries(c.groups)){const g=census.entire_disjoint_group_population[group];need(g.kind===spec.kind&&g.file_count===spec.members.length&&eq(Object.keys(g.files).sort(),[...spec.members].sort())&&g.file_bytes===Object.values(g.files).reduce((n,r)=>n+r.identity.bytes,0),"whole original group "+group);}
 for(const f of info.files){const row=census.entire_disjoint_group_population[f.original_group].files[f.original_path];need(eq(row,f.original_group_record),"complete original file bound to full census");if(f.original_archive==="tar"){const t=tar.complete_selected_files[f.original_path];need(eq(t.identity,f.identity)&&eq(t.received_physical,f.received_physical)&&eq(t.original_physical,row.original_physical)&&t.original_mode===row.original_mode,"entire original TAR custody "+f.original_path);}
 else need(eq(zip.complete_members[f.original_path].identity,f.identity),"whole original ZIP metadata payload "+f.original_path);}
 need(stage.status==="PASS_COMPLETE_ORIGINAL_ARCHIVED_STAGE_CUSTODY"&&stage.complete_fixed_source_count===35&&eq(stage.complete_fixed_source_identities,c.whole_original_stage_inputs)&&stage.historical_original_paths_reopened_in_current_process===false&&stage.historical_original_code_executed===false&&stage.native_executed===false&&stage.Torch_executed===false,"all35 original stage source copies and full custody");
 const sr=info.files.find(f=>f.original_path==="stage/stage-custody.json");need(eq(stage.original_stage_report,sr.identity),"complete original staging report");
 need(official.status==="PASS_COMPLETE_ORIGINAL_OFFICIAL_METADATA_BEFORE_AND_AFTER"&&official.every_original_record_unchanged===true&&official.original_failure_reclassified===false&&eq(official.before,official.after)&&eq(official.before.run,c.expected_run_metadata)&&eq([...official.before.jobs].sort((a,b)=>a.id-b.id),[...c.expected_jobs].sort((a,b)=>a.id-b.id))&&eq([...official.before.artifacts].sort((a,b)=>a.id-b.id),[...c.expected_artifacts_metadata].sort((a,b)=>a.id-b.id)),"all original actual success metadata, not just summary");
 need(eq(official.before.fixed_artifact,c.expected_artifacts_metadata.find(a=>a.id===c.artifact_id)),"same immutable original complete artifact");
 validateSourceProof(s,source,texts["source-admission/original-source-gate/source-proof.json"]);validateOldSourceProof(s,old);
 const expectedOriginal={};for(const[role,pins]of[["actual",c.actual_source_pins],["baseline",c.baseline_source_pins]])for(const[n,p]of Object.entries(pins))expectedOriginal[role+"/"+n]=p;
 keys(origSources,Object.keys(expectedOriginal),"all36 actual and baseline source inputs");
 for(const[key,p]of Object.entries(expectedOriginal)){const row=origSources[key],found=Object.values(source.complete_source_identities).filter(v=>v.role+"/"+v.relative===key);need(found.length===1&&eq(row,found[0])&&eq(row.identity,p),"whole actual original source input "+key);}
 need(structure.schema==="heptatorch.current3206.success-reports.complete-JSON-structure.v1"&&structure.status==="PASS_COMPLETE_ORIGINAL_JSON_SYNTAX_AND_FIXED_STATUS_BINDINGS"&&structure.complete_original_qualification_embedded_unchanged===true&&structure.all_original_report_bytes_retained_for_window_transfer===true&&structure.complete_original_predicate_reexecution_claimed===false,"complete original report syntax and status validation in read-only Actions");
 noExecution(structure,"complete report syntax");need(structure.archived_code_executed===false,"no archived report code executed");
 const reportNames=["application/pure/report.json","application/reference/report.json","application/native/report.json","application/cold-binding/binding.json","application/qualification/report.json","application/report.json"];keys(structure.complete_reports,reportNames,"all six complete original JSON reports");
 const statuses=["PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF","PASS_ALL_THIRTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES","PASS_ALL_THIRTEEN_PAIRED_NATIVE_TRAJECTORIES","PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING","PASS_ACTUAL_BOUNDED_F32_5_TO_7_ORDER_AND_BOUNDARIES","PASS_ACTUAL_13_CASE_BOUNDED_F32_NATIVE_AND_REFERENCE"];
 for(let i=0;i<reportNames.length;i++){const name=reportNames[i],r=structure.complete_reports[name],f=info.files.find(v=>v.original_path===name);need(eq(r.identity,f.identity)&&eq(r.physical,f.received_physical)&&r.status===statuses[i]&&r.entire_JSON_parsed_with_duplicate_and_nonfinite_refusal===true&&Array.isArray(r.complete_top_level_fields)&&new Set(r.complete_top_level_fields).size===r.complete_top_level_fields.length,"entire original report bound to raw source "+name);}
 const q=structure.complete_reports["application/qualification/report.json"].checked_original_scope,a=structure.complete_reports["application/report.json"].checked_original_scope,comparison=q.complete_comparison;
 need(eq(q.canonical_entire_report,a.embedded_complete_qualification_canonical)&&comparison.selected_finite_trajectories.length===5&&comparison.unchanged_success_boundaries.length===5&&comparison.unchanged_protocol_refusals.length===3&&comparison.actual_gradient_payload_comparisons===2&&comparison.cross_process_pointer_addresses_not_compared===true&&comparison.nonfinite_selected_domain_qualified===false&&comparison.generic_PyTorch_reduction_equivalence_claimed===false,"unchanged complete finite original qualification result");
 need(preparation.schema==="heptatorch.current3206.success-reports.complete-preparation.v1"&&preparation.status==="PASS_COMPLETE_ORIGINAL_CURRENT3206_CONTAINER_AND_WINDOW_PREPARATION"&&preparation.original_run===c.run_id&&preparation.original_job===c.job_id&&preparation.original_head===c.run_head&&preparation.original_artifact===c.artifact_id&&eq(preparation.original_ZIP,c.zip)&&eq(preparation.original_manifest,c.known_zip_member_pins["manifest.json"])&&eq(preparation.complete_original_TAR,tar.whole_TAR),"entire preparation lineage");
 need(preparation.original_file_count===60671&&preparation.original_regular_file_bytes===3594754041&&preparation.complete_selected_files===53&&preparation.complete_selected_original_bytes===index.complete_original_bytes&&preparation.complete_part_count===info.parts.length&&preparation.complete_window_count===info.groups.length&&preparation.original_container_downloads===1&&preparation.original_XZ_TAR_complete_scans===1&&preparation.subsequent_windows_download_only_the_smaller_handoff===true&&preparation.all_selected_logical_files_whole_hashed_before_and_after_splitting===true&&preparation.no_original_byte_projected_omitted_reordered_or_rewritten===true,"all complete original bytes and one archive traversal");
 noExecution(preparation,"entire preparation");pin(texts["source-admission/source-proof.json"],preparation.source_proof,"same entire source gate");
 return{original_container_downloads:1,original_full_TAR_traversals:1,original_TAR_identity:index.whole_original_TAR,all60671_payloads_rehashed_in_Actions:true,complete_original_report_structure:structure,original_whole_qualification_comparison:comparison};
}
function receivePreparation(admitted,args){
 const s=cache.get(admitted);need(s,"sources admitted by this exact receiver");
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=16777216,"whole bounded complete preparation log");
 let m=metadata(s,args.complete_official,args.expected_head);const rows=s.transport.records(args.complete_job_log),check=sourceExecution(s,rows,m,"check"),execution=sourceExecution(s,rows,m,"prepare"),result=one(rows,"COMPLETE_CURRENT3206_WINDOW_PREPARATION"),finalized=one(rows,"COMPLETE_CURRENT3206_WINDOW_HANDOFF_UPLOAD_FINALIZED");
 need(plainRows(rows).length===4,"all nonbinary preparation JSON records accounted for");
 need(eq(execution.complete_preparation,result)&&result.original_files===53&&result.complete_preparation_streams===11&&result.original_container_downloads===1&&result.original_TAR_complete_scans===1&&result.native_executed===false&&result.Torch_executed===false&&result.public_qualification==="HOLD","complete preparation execution summary");
 const names=["current3206-preparation/index.json",...PROOFS.map(n=>"current3206-preparation/"+n)],allowed=new Map(names.map((n,i)=>[n,i===0?"current3206-complete-window-index":"current3206-whole-preparation-proof"])),pop=binaryPopulation(rows,allowed,4194304);orderedStreams(pop,names);need(pop.encoded===result.encoded_characters,"whole preparation encoded population");
 const indexChunk=decode(s,pop,names[0],allowed.get(names[0]),result.index_identity),indexRaw=s.utf8.decode(indexChunk.bytes);pin(indexRaw,result.index_identity,"complete original index UTF8");const index=s.json(indexRaw),info=validateIndex(s,index,result.index_identity);
 need(result.window_count===info.groups.length&&eq(result.windows,info.groups.map(v=>v.index))&&result.part_count===info.parts.length&&result.original_bytes===index.complete_original_bytes&&result.complete_handoff_members===index.handoff_member_count&&result.handoff_raw_bytes===info.raw_bytes,"all actual prepared counts");
 m=metadata(s,args.complete_official,args.expected_head,info.groups.length);
 const artifact=finalized.official_artifact,base="current3206-complete-report-windows-"+m.run.id+"-"+m.run.run_attempt,retried=artifact.name===base+"-retry";
 need((artifact.name===base||retried)&&m.artifacts.filter(a=>a.id===artifact.id).length===1&&eq(artifact,m.artifacts.find(a=>a.id===artifact.id))&&finalized.original_container_downloads===1&&finalized.native_reexecuted===false&&finalized.Torch_reexecuted===false,"whole finalized smaller same-run handoff");
 const job=completeJob(s,m.prepare,"prepare",retried),texts={"index.json":indexRaw},proofs={},payloadProofs={[names[0]]:indexChunk.proof};
 for(const name of PROOFS){const member="current3206-preparation/"+name,p=index.complete_transport_proofs[name],got=decode(s,pop,member,allowed.get(member),p.identity),text=s.utf8.decode(got.bytes);pin(text,p.identity,"whole original proof UTF8");texts[name]=text;proofs[name]=s.json(text);payloadProofs[member]=got.proof;}
 const verified=validatePreparationProofs(s,index,info,texts,proofs);
 const retain=new Set(s.contract.groups.reports.members.slice(0,10));const retainedBytes=info.files.filter(v=>retain.has(v.original_path)).reduce((n,v)=>n+v.identity.bytes,0);need(retainedBytes<=16777216,"bounded whole small pure/reference/process population; large reports remain byte windows");
 const report=freeze({schema:"heptatorch.current3206.success-reports.host-preparation.v1",status:"PASS_COMPLETE_ACTUAL_PREPARATION_ONLY_ALL_ORIGINAL_FILE_WINDOWS_PENDING",current_run:m.run.id,current_job:m.prepare.id,current_head:m.run.head_sha,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),complete_job:job,complete_index:result.index_identity,complete_original_file_count:53,complete_original_bytes:index.complete_original_bytes,complete_part_count:info.parts.length,complete_window_count:info.groups.length,actual_total_jobs:info.groups.length+1,complete_handoff:artifact,complete_handoff_raw_bytes:info.raw_bytes,complete_preparation_encoded_characters:pop.encoded,complete_original_part_encoded_characters:info.parts.reduce((n,v)=>n+v.encoded_characters,0),all53_original_files_received_by_host:false,original_success_claims_not_reexecuted:true,verified_preparation:verified,complete_payload_receipts:payloadProofs,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,original_failure_reclassified:false,public_qualification:"HOLD"});
 const handle=Object.freeze({schema:"heptatorch.current3206.success-reports.open-session.v1",current_run:m.run.id,current_head:m.run.head_sha,complete_index:result.index_identity});
 sessions.set(handle,{s,index,indexRaw,info,artifact,retried,report,nextWindow:0,nextPart:0,nextFile:0,hash:null,offset:0,retained:[],small:{},retain,partReceipts:[],fileReceipts:[],windowReceipts:[],busy:false,failed:false,closed:false});
 return{session:handle,report,complete_preparation_texts:texts};
}


function base64(bytes){
 need(bytes instanceof Uint8Array&&bytes.length<=1048576,"one complete bounded original part to preserve");
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 let out="",chunk="";
 for(let i=0;i<bytes.length;i+=3){const a=bytes[i],hasB=i+1<bytes.length,hasC=i+2<bytes.length,b=hasB?bytes[i+1]:0,c=hasC?bytes[i+2]:0;chunk+=alphabet[a>>2]+alphabet[((a&3)<<4)|(b>>4)]+(hasB?alphabet[((b&15)<<2)|(c>>6)]:"=")+(hasC?alphabet[c&63]:"=");if(chunk.length>=16384){out+=chunk;chunk="";}}
 return out+chunk;
}
async function preservePart(state,part,bytes,persist){
 const{s,index,info}=state,file=info.files[part.file_index];
 need(part.index===state.nextPart&&part.file_index===state.nextFile&&part.offset===state.offset,"next exact global original byte interval");
 pin(bytes,part.identity,"complete original part before durable storage");
 const document={schema:"heptatorch.current3206.success-reports.original-byte-part.v1",fixed_original_run:s.contract.run_id,fixed_original_job:s.contract.job_id,fixed_original_head:s.contract.run_head,fixed_original_artifact:s.contract.artifact_id,fixed_original_ZIP:s.contract.zip,complete_index:state.report.complete_index,original_file:{path:file.original_path,group:file.original_group,identity:file.identity},complete_original_part:part,encoding:"base64",original_bytes_base64:base64(bytes)};
 const text=JSON.stringify(document)+"\n",wanted=identity(text);
 const ack=await persist({file:freeze({...file}),part:freeze({...part}),complete_storage_text:text,complete_storage_identity:wanted});
 need(ack&&typeof ack.blob==="string"&&/^[0-9a-f]{40}$/.test(ack.blob)&&typeof ack.complete_readback_text==="string","one actual durable Git blob and its entire readback");
 need(ack.complete_readback_text===text,"every durable envelope byte independently read back unchanged");pin(ack.complete_readback_text,wanted,"complete durable original-part envelope");
 const readback=s.json(ack.complete_readback_text);keys(readback,Object.keys(document),"complete stored byte envelope");
 const restored=s.codec.decodeBase64(readback.original_bytes_base64);pin(restored,part.identity,"independent complete original bytes restored from durable readback");
 need(restored.length===bytes.length&&restored.every((v,i)=>v===bytes[i]),"entire original part equality after durable receipt");
 if(!state.hash){need(part.part_index===0&&part.offset===0,"new whole original file");state.hash=s.streaming.create();}
 state.hash.update(restored);state.offset+=restored.length;
 if(state.retain.has(file.original_path))state.retained.push(restored.slice());
 const receipt=freeze({index:part.index,file_index:part.file_index,part_index:part.part_index,offset:part.offset,original_part:part.identity,original_file:file.identity,complete_durable_envelope:{repository:s.contract.repository,blob:ack.blob,encoding:"utf-8",identity:wanted},complete_remote_blob_readback_equal:true,all_original_part_bytes_recovered_from_readback:true});
 state.partReceipts.push(receipt);state.nextPart++;
 if(part.part_index+1===file.part_count){need(state.offset===file.identity.bytes,"exact complete file endpoint before SHA finalization");const whole=state.hash.finish();need(eq(whole,file.identity),"every original logical file byte through exact whole SHA256");
 if(state.retain.has(file.original_path)){const merged=new Uint8Array(file.identity.bytes);let at=0;for(const b of state.retained){merged.set(b,at);at+=b.length;}need(at===merged.length,"whole retained small file");const text=s.utf8.decode(merged);pin(text,file.identity,"entire small original file UTF8");state.small[file.original_path]=text;}
 state.fileReceipts.push(freeze({index:file.index,original_path:file.original_path,original_group:file.original_group,identity:whole,first_part:file.first_part,part_count:file.part_count,complete_ranges_cover_exact_EOF:true,whole_file_SHA256_verified:true,every_part_durably_received_before_advancing:true,large_JSON_parsed_in_host:false}));
 state.nextFile++;state.hash=null;state.offset=0;state.retained=[];
 }
 return receipt;
}
async function receiveWindow(handle,args){
 const st=sessions.get(handle);need(st&&!st.closed&&!st.failed&&!st.busy,"one open sequential receiving session");need(typeof args.persist_part==="function","actual durable per-part writer/readback callback");
 st.busy=true;
 try{
 const{s,index,info}=st,n=st.nextWindow;need(n<info.groups.length&&(args.window_index===undefined||args.window_index===n),"next complete window in original order");
 const m=metadata(s,args.complete_official,handle.current_head,info.groups.length);need(m.run.id===handle.current_run,"same original receiving workflow");
 const currentJob=m.windows.get(n),job=completeJob(s,currentJob,"windows");need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=16777216,"complete bounded original window job log");
 const rows=s.transport.records(args.complete_job_log),check=sourceExecution(s,rows,m,"check"),execution=sourceExecution(s,rows,m,"window"),result=one(rows,"PASS_COMPLETE_CURRENT3206_REPORT_WINDOW_ONLY",v=>v.phase===undefined);
 need(plainRows(rows).length===3&&eq(execution.complete_window,result)&&result.group_index===n&&eq(result.complete_index,st.report.complete_index)&&result.complete_parts===info.groups[n].parts.length&&result.original_container_downloaded_by_window===false&&result.handoff_artifact_id===st.artifact.id&&result.all_original_window_bytes_transferred===true&&result.native_executed===false&&result.Torch_executed===false&&result.all_windows_complete_inferred===false&&result.public_qualification==="HOLD","entire actual complete window execution");
 const currentProofNames=["complete-handoff-ZIP-readback.json","complete-handoff-official-custody.json","source-admission/source-proof.json"],inventoryName="current3206-window/complete-window-inventory.json";
 const names=["current3206-window/index.json",...info.groups[n].parts.map(i=>info.parts[i].stream_member),...currentProofNames.map(p=>"current3206-window/"+p),inventoryName];
 const allowed=new Map(names.map(p=>[p,p==="current3206-window/index.json"?"current3206-complete-window-index":p.startsWith("current3206-original-window/")?"current3206-original-file-byte-window":"current3206-whole-window-proof"])),pop=binaryPopulation(rows,allowed,4194304);orderedStreams(pop,names);
 need(pop.encoded===result.complete_encoded_characters&&result.complete_streams===names.length,"every complete encoded byte and stream in the exact window");
 const indexDecoded=decode(s,pop,names[0],allowed.get(names[0]),st.report.complete_index);need(s.utf8.decode(indexDecoded.bytes)===st.indexRaw,"entire original immutable index bytes identical in every window");
 const inventoryFirst=pop.rows.find(r=>r.value.original_member===inventoryName).value,inventoryDecoded=decode(s,pop,inventoryName,allowed.get(inventoryName),inventoryFirst.complete_identity),inventoryRaw=s.utf8.decode(inventoryDecoded.bytes),inventory=s.json(inventoryRaw);
 keys(inventory.complete_transport_proofs,currentProofNames,"all three entire current window proofs");
 const expectedInventory={schema:"heptatorch.current3206.success-reports.window-inventory.v1",status:"COMPLETE_ORIGINAL_CURRENT3206_FILE_WINDOW",group_index:n,fixed_original_run:s.contract.run_id,fixed_original_job:s.contract.job_id,fixed_original_head:s.contract.run_head,fixed_original_artifact:s.contract.artifact_id,fixed_original_ZIP:s.contract.zip,complete_index:st.report.complete_index,complete_handoff:{bytes:st.artifact.size_in_bytes,sha256:st.artifact.digest.slice(7)},handoff_artifact_id:st.artifact.id,complete_part_indexes:info.groups[n].parts,complete_parts:info.groups[n].parts.map(i=>info.parts[i]),complete_transport_proofs:inventory.complete_transport_proofs,original_container_downloaded_by_window:false,original_qualifier_reexecuted:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
 need(eq(inventory,expectedInventory),"entire fixed window inventory without unknown fields");
 const proofTexts={},proofs={},payloads={[names[0]]:indexDecoded.proof,[inventoryName]:inventoryDecoded.proof};
 for(const p of currentProofNames){const row=inventory.complete_transport_proofs[p],member="current3206-window/"+p;keys(row,["identity","stream_member","stream_role"],"whole window proof role");need(row.stream_member===member&&row.stream_role==="current3206-whole-window-proof","exact whole window proof member");const got=decode(s,pop,member,row.stream_role,row.identity);proofTexts[p]=s.utf8.decode(got.bytes);pin(proofTexts[p],row.identity,"whole current proof UTF8");proofs[p]=s.json(proofTexts[p]);payloads[member]=got.proof;}
 const rawTotal=validateZip(proofs["complete-handoff-ZIP-readback.json"],expectedInventory.complete_handoff,info.members,1048576);need(rawTotal===info.raw_bytes&&rawTotal<=201326592,"whole immutable handoff including every nonselected part");
 const custody=proofs["complete-handoff-official-custody.json"];need(custody.status==="PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY"&&custody.every_original_record_unchanged===true&&eq(custody.before,custody.after)&&eq(custody.before,st.artifact)&&eq(custody.complete_index,st.report.complete_index)&&custody.original_container_downloaded_by_window===false&&m.artifacts.some(a=>eq(a,st.artifact)),"entire same-run original handoff metadata unchanged");
 validateSourceProof(s,proofs["source-admission/source-proof.json"]);
 const artifactName="current3206-original-report-window-"+n+"-"+m.run.id+"-"+m.run.run_attempt,artifacts=m.artifacts.filter(a=>a.name===artifactName);need(artifacts.length===1,"entire completed window retained artifact");
 const stored=[];let partEncoded=0;for(const i of info.groups[n].parts){const part=info.parts[i],got=decode(s,pop,part.stream_member,part.stream_role,part.identity,false),count=got.chunks.reduce((sum,r)=>sum+r.value.encoded.length,0);
 need(got.chunks.length===part.chunks&&count===part.encoded_characters,"exact complete original prepared encoding");partEncoded+=count;stored.push(await preservePart(st,part,got.bytes,args.persist_part));payloads[part.stream_member]=got.proof;}
 need(partEncoded===info.groups[n].encoded_characters,"all original part encoding in this entire window");
 const report=freeze({schema:"heptatorch.current3206.success-reports.host-window.v1",status:"PASS_COMPLETE_DURABLE_ORIGINAL_BYTE_WINDOW_ONLY",current_run:m.run.id,current_job:currentJob.id,current_head:m.run.head_sha,window_index:n,complete_job:job,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),complete_index:st.report.complete_index,complete_handoff:st.artifact,complete_retained_window_artifact:artifacts[0],complete_inventory:identity(inventoryRaw),complete_payload_receipts:payloads,complete_durable_parts:stored,complete_original_files_so_far:st.nextFile,complete_original_parts_so_far:st.nextPart,complete_encoded_characters:pop.encoded,original_container_downloaded_by_window:false,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,all_windows_complete_inferred:false,public_qualification:"HOLD"});
 st.windowReceipts.push(report);st.nextWindow++;st.busy=false;
 return{report,complete_window_proof_texts:{"complete-window-inventory.json":inventoryRaw,...proofTexts}};
 }catch(error){st.busy=false;st.failed=true;throw error;}
}
function originalReportChecks(st){
 const{s,small}=st,c=s.contract,pure=s.json(small["application/pure/report.json"]),reference=s.json(small["application/reference/report.json"]),diagnosis=diagnose(pure,reference);
 need(diagnosis.complete_tensor_field_differences.length===0&&diagnosis.complete_history_or_device_differences.length===0&&diagnosis.counts.selected_trajectories===5,"every original14-field tensor comparison and grad/device relation passes on complete actual reports");
 const selected=[],boundaries=[],refusals=[];let gradients=0,boundaryObservations=0;
 for(let i=0;i<13;i++){const p=pure.trajectories[i].trajectory,a=pure.trajectories[13+i].trajectory,r=reference.trajectories[i];if(a.selected){selected.push(a.recipe.name);for(let j=0;j<a.observations.length;j++){const o=a.observations[j],e=r.observations[j];if(["read-mean-gradient","read-axis-sum-gradient"].includes(o.label)){need(e.base_gradient!==null&&o.replies.length===1&&o.replies[0].opcode===11&&o.replies[0].value===e.base_gradient.numel&&o.replies[0].payload_hex===e.base_gradient.logical_bytes_hex,"complete actual public gradient payload");gradients++;}}}
 else{for(let j=0;j<p.observations.length;j++){const old=p.observations[j],now=a.observations[j];need(eq(old.frame,now.frame)&&eq(old.tensors,now.tensors)&&eq(old.replies||[],now.replies||[])&&old.owner.length===now.owner.length&&old.owner.live===1&&now.owner.live===1&&old.owner.sha256===now.owner.sha256,"complete boundary reports and original Owner whole identities");boundaryObservations++;}
 if(Object.prototype.hasOwnProperty.call(a.recipe,"refusal")){need(r.wire_refusal_translated===false&&r.observations.at(-1).wire_protocol_refusal_not_translated_to_Torch===true&&r.observations.at(-1).original_expected_native_status===a.recipe.expected_status,"unchanged actual protocol refusal boundary");refusals.push({name:a.recipe.name,expected_status:a.recipe.expected_status});}else boundaries.push(a.recipe.name);}}
 const differences={},old=pure.trajectories[0].trajectory,current=pure.trajectories[13].trajectory,target=reference.trajectories[0];
 for(const[label,role]of Object.entries({"read-sum":"sum","read-mean":"mean","read-axis-sum":"axis-sum","read-axis-mean":"axis-mean-keep"})){const a=old.observations.find(v=>v.label===label).replies[0].payload_hex,b=current.observations.find(v=>v.label===label).replies[0].payload_hex,d=target.observations.find(v=>v.label===label).tensors[role].logical_bytes_hex;need(a!==d&&b===d,"actual whole original cancellation discrepancy repaired");differences[label]={parent_hex:a,candidate_hex:b,actual_Torch_hex:d};}
 const comparison=st.report.verified_preparation.original_whole_qualification_comparison;
 need(eq(comparison.selected_finite_trajectories,selected)&&eq(comparison.unchanged_success_boundaries,boundaries)&&eq(comparison.unchanged_protocol_refusals,refusals)&&comparison.compared_selected_tensor_observations===diagnosis.counts.selected_tensor_pairs&&comparison.actual_gradient_payload_comparisons===gradients&&gradients===2&&comparison.entire_boundary_Owner_byte_comparisons===boundaryObservations&&eq(comparison.original_counterexample_actual_differences,differences),"original complete qualification report joined to complete actual trajectory values");
 const request=s.json(small["application/processes/qualify/request.json"]),runner=s.json(small["application/processes/qualify/runner.json"]),terminal=s.json(small["application/processes/qualify/terminal.json"]),stage=c.original_manifest_root+"/stage",application=c.original_manifest_root+"/application";
 need(Array.isArray(request.argv)&&typeof request.argv[0]==="string"&&request.argv[0].startsWith("/")&&request.argv[0].endsWith("/python3.12")&&eq(request.argv.slice(1),["-I","-S","-B",stage+"/tests/current_f32_opcode69_view_native_v1/qualify.py","--binding",application+"/cold-binding/binding.json","--native",application+"/native","--pure",application+"/pure","--reference",application+"/reference","--reference-process",application+"/processes/reference","--output",application+"/qualification"])&&request.cwd===stage&&request.timeout_seconds===900,"complete original qualifier argv, cwd and unchanged900-second budget");
 need(eq(runner,terminal)&&eq(runner.argv,request.argv)&&runner.timeout_seconds===900&&runner.started===true&&runner.exit_code===0&&runner.stdout_EOF===true&&runner.stderr_EOF===true&&runner.stderr_bytes===0&&runner.forced_cleanup===false&&runner.stderr_mirrored===true&&runner.termination_method==="exact-PID-starttime-and-pidfd-signals","original complete successful bounded qualifier process");
 for(const k of["timed_out","execution_error"])need(!runner[k],"no original qualifier process error");for(const k of["cleanup_errors","running_descendants_after_cleanup","terminated_process_groups"])need(Array.isArray(runner[k])&&runner[k].length===0,"all original process cleanup boundaries");
 for(const channel of["stdout","stderr"])pin(small["application/processes/qualify/runner."+channel],{bytes:runner[channel+"_bytes"],sha256:runner[channel+"_sha256"]},"entire original qualifier "+channel+" through EOF");
 need(small["application.exit-code.txt"]==="0\n","complete original application exit code");
 const summary=s.json(small["application/processes/qualify/runner.stdout"].trim());need(summary.status==="PASS_ACTUAL_BOUNDED_F32_5_TO_7_ORDER_AND_BOUNDARIES"&&summary.qualification==="PASS_BOUNDED_FINITE_13_TRAJECTORIES_ONLY"&&summary.runtime_qualified===false&&summary.full_pytorch_rewrite_complete===false,"original qualifier stdout remains bounded finite success");
 return{complete_fourteen_field_comparison:diagnosis,complete_actual_gradient_comparisons:gradients,original_boundary_whole_Owner_hash_comparisons:boundaryObservations,complete_original_cancellation_values:differences,complete_original_qualifier_process:{request,receipt:runner,stdout_summary:summary},whole_boundary_Owner_payloads_reopened_in_host:false,original_qualifier_reexecuted:false,complete_large_JSON_parsed_in_host:false};
}
function finish(handle,args){
 const st=sessions.get(handle);need(st&&!st.closed&&!st.failed&&!st.busy,"one live unfailed complete receiving session");need(st.nextWindow===st.info.groups.length&&st.nextPart===st.info.parts.length&&st.nextFile===53&&st.hash===null&&st.offset===0&&st.retained.length===0,"all original windows, every file and every final whole SHA reached EOF");
 const m=metadata(st.s,args.complete_official,handle.current_head,st.info.groups.length);need(m.run.id===handle.current_run&&m.run.status==="completed","entire actual receiving workflow terminal metadata");
 const preparation=completeJob(st.s,m.prepare,"prepare",st.retried);for(let i=0;i<st.info.groups.length;i++)completeJob(st.s,m.windows.get(i),"windows");
 need(m.run.conclusion===(preparation.conclusion==="failure"?"failure":"success"),"preserve any first-upload failure and require every data/source/window step success");
 const base="current3206-complete-report-windows-"+m.run.id+"-"+m.run.run_attempt,diagnostic="current3206-window-preparation-diagnostics-"+m.run.id+"-"+m.run.run_attempt,windowNames=st.info.groups.map(g=>"current3206-original-report-window-"+g.index+"-"+m.run.id+"-"+m.run.run_attempt),allowed=new Set([base,base+"-retry",diagnostic,...windowNames]);
 need(m.artifacts.every(a=>allowed.has(a.name))&&m.artifacts.some(a=>eq(a,st.artifact))&&m.artifacts.filter(a=>a.name===diagnostic).length===1&&windowNames.every(n=>m.artifacts.filter(a=>a.name===n).length===1),"complete final current artifact census without unrelated payloads");
 if(!st.retried)need(!m.artifacts.some(a=>a.name===base+"-retry"),"no unused retry artifact in normal completion");
 const analysis=originalReportChecks(st),report=freeze({schema:"heptatorch.current3206.success-reports.complete-host-receipt.v1",status:"PASS_ALL53_COMPLETE_ORIGINAL_SUCCESS_FILES_AND_ACTUAL14_FIELD_COMPARISONS",current_run:m.run.id,current_head:m.run.head_sha,current_run_conclusion:m.run.conclusion,complete_final_official_metadata:m.raw_identities,complete_preparation:st.report,complete_windows:st.windowReceipts,complete_original_files:st.fileReceipts,complete_original_parts:st.partReceipts,complete_original_file_count:53,complete_original_bytes:st.index.complete_original_bytes,complete_part_count:st.info.parts.length,complete_window_count:st.info.groups.length,actual_total_jobs:st.info.groups.length+1,complete_received_encoded_characters:st.report.complete_preparation_encoded_characters+st.windowReceipts.reduce((n,r)=>n+r.complete_encoded_characters,0),all_original_selected_file_bytes_received_and_durably_stored:true,all53_whole_file_SHA256_recomputed_on_host:true,all_original_file_ranges_received_once_in_global_order:true,original_manifest_received_in_full:true,original_final_qualification_report_received_in_full:true,original_final_application_report_received_in_full:true,large_reports_projected_or_truncated:false,complete_actual_value_checks:analysis,large_JSON_syntax_checked_in_read_only_Actions:true,whole_original_native_archive_received_in_Actions:true,whole_original_native_archive_received_in_host:false,original60671_nonselected_payloads_received_in_host:false,original_container_downloads:1,original_complete_XZ_TAR_scans:1,original_native_reexecuted:false,original_Torch_reexecuted:false,original_qualifier_reexecuted:false,archived_code_executed:false,original_failure_reclassified:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"});
 st.closed=true;st.small={};st.indexRaw="";return report;
}
async function receiveAll(admitted,args){
 need(typeof args.load_window==="function"&&typeof args.persist_part==="function"&&typeof args.final_metadata==="function","explicit whole-input loader and durable writer");
 const prepared=receivePreparation(admitted,args.preparation);if(args.on_preparation)await args.on_preparation(prepared);
 for(let n=0;n<prepared.report.complete_window_count;n++){const input=await args.load_window(n);const received=await receiveWindow(prepared.session,{...input,window_index:n,persist_part:args.persist_part});if(args.on_window)await args.on_window(received);}
 return finish(prepared.session,{complete_official:await args.final_metadata()});
}


function rangeFixture(s){
 const c=s.contract,empty=identity(""),files=[],parts=[],physical=n=>({st_dev:1,st_ino:1,st_mode:33024,st_nlink:1,st_size:n,st_mtime_ns:0,st_ctime_ns:0});
 for(const group of["reports","sources","manifest"]){const spec=c.groups[group];for(const name of spec.members){const wanted=c.whole_original_stage_inputs[name]||(spec.kind==="zip"?c.known_zip_member_pins[name]:null)||empty,full={...wanted},record=spec.kind==="tar"?{identity:full,original_physical:physical(full.bytes),original_mode:256}:{identity:full,received_physical:physical(full.bytes)},first=parts.length,count=Math.max(1,Math.ceil(full.bytes/1048576));let offset=0;
 for(let i=0;i<count;i++){const length=Math.min(1048576,full.bytes-offset),n=parts.length,id=length===0?empty:{bytes:length,sha256:"1".repeat(64)},encoded=4*Math.ceil((Math.ceil(length/1024)+16)/3);parts.push({index:n,file_index:files.length,part_index:i,offset,original_file_identity:full,identity:id,path:"parts/"+String(n).padStart(6,"0")+".bin",stream_member:"current3206-original-window/"+String(n).padStart(6,"0"),stream_role:"current3206-original-file-byte-window",chunks:Math.ceil(encoded/16384),encoded_characters:encoded});offset+=length;}
 files.push({index:files.length,original_archive:spec.kind,original_path:name,original_group:group,identity:full,original_group_record:record,received_physical:physical(full.bytes),first_part:first,part_count:count});}}
 const proofs={},members=Object.fromEntries(parts.map(v=>[v.path,v.identity]));for(let i=0;i<PROOFS.length;i++){const path="proofs/"+String(i).padStart(2,"0")+".json",p=identity("{}\n");proofs[PROOFS[i]]={path,identity:p,original_received_physical:physical(p.bytes)};members[path]=p;}
 return{schema:"heptatorch.current3206.success-reports.complete-window-index.v1",status:"COMPLETE_ALL_ORIGINAL_CURRENT3206_FILE_WINDOWS",source_contract:identity(s.sources[NS+"/source-contract.json"]),fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,fixed_original_ZIP:c.zip,fixed_original_manifest:c.known_zip_member_pins["manifest.json"],whole_original_TAR:{bytes:3600005120,sha256:"2".repeat(64)},complete_original_files:files,complete_original_bytes:files.reduce((n,v)=>n+v.identity.bytes,0),complete_parts:parts,windows:[{index:0,parts:parts.map(v=>v.index),encoded_characters:parts.reduce((n,v)=>n+v.encoded_characters,0)}],complete_transport_proofs:proofs,handoff_members:members,handoff_member_count:Object.keys(members).length+1,all_file_ranges_cover_exact_original_EOF:true,all_whole_original_file_SHA256_recomputed:true,no_original_data_parsed_projected_or_rewritten_in_transfer:true,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,public_qualification:"HOLD"};
}
async function controls(input){
 const admitted=admitSources(input),s=cache.get(admitted),results=[],positives=[];
 function reject(name,body){try{body();}catch(e){results.push({name,rejected:true,error_type:e.name,message:e.message,fixture_not_actual_archive:true});return;}throw Error("negative control admitted: "+name);}
 async function rejectAsync(name,body){try{await body();}catch(e){results.push({name,rejected:true,error_type:e.name,message:e.message,fixture_not_actual_archive:true});return;}throw Error("negative asynchronous control admitted: "+name);}
 const clone=v=>JSON.parse(JSON.stringify(v)),range=rangeFixture(s),indexId=identity(JSON.stringify(range)+"\n");
 const valid=validateIndex(s,range,indexId);positives.push({name:"generic-complete-53-file-range-structure",logical_files:valid.files.length,parts:valid.parts.length,fixture_not_actual_archive:true,original_payloads_received:false});
 const altered={...input},first=Object.keys(PINS)[0];delete altered[first];reject("missing-complete-source",()=>admitSources(altered));reject("changed-complete-source",()=>admitSources({...input,[first]:input[first]+"\n"}));
 const mutations=[
 ["missing-original-file",v=>v.complete_original_files.pop()],
 ["reordered-original-files",v=>{[v.complete_original_files[0],v.complete_original_files[1]]=[v.complete_original_files[1],v.complete_original_files[0]];}],
 ["overlapping-original-byte-range",v=>{v.complete_parts[1].offset=1;}],
 ["wrong-original-part-length",v=>{v.complete_parts[0].identity.bytes=1;}],
 ["duplicate-original-part-index",v=>{v.complete_parts[1].index=0;}],
 ["incomplete-original-file-part-census",v=>{v.complete_original_files[0].part_count++;}],
 ["wrong-original-source-whole-hash",v=>{const f=v.complete_original_files.find(f=>s.contract.whole_original_stage_inputs[f.original_path]);f.identity.sha256="0".repeat(64);}],
 ["unknown-handoff-payload",v=>{v.handoff_members["unexpected.bin"]=identity("");}],
 ["missing-whole-transport-proof",v=>{delete v.complete_transport_proofs[PROOFS[0]];}],
 ["duplicate-window-part",v=>{v.windows[0].parts.push(v.windows[0].parts[0]);}],
 ["reordered-window-parts",v=>{[v.windows[0].parts[0],v.windows[0].parts[1]]=[v.windows[0].parts[1],v.windows[0].parts[0]];}],
 ["unknown-original-archive-identity",v=>{v.fixed_original_ZIP.sha256="0".repeat(64);}],
 ["incomplete-original-whole-byte-total",v=>{v.complete_original_bytes--;}],
 ["complete-original-chunk-count-mismatch",v=>{v.complete_parts[0].chunks++;}],
 ["whole-window-encoded-overflow",v=>{v.windows[0].encoded_characters=4194305;}],
 ];
 for(const[name,change]of mutations){const v=clone(range);change(v);reject(name,()=>validateIndex(s,v,identity(JSON.stringify(v)+"\n")));}
 function storedZlib(bytes){
 need(bytes.length<=1048576,"generic complete stored-block fixture");const count=Math.max(1,Math.ceil(bytes.length/65535)),out=new Uint8Array(bytes.length+6+5*count);out.set([120,1]);let at=2,pos=0;for(let i=0;i<count;i++){const n=Math.min(65535,bytes.length-pos);out.set([i===count-1?1:0,n&255,n>>>8,(~n)&255,((~n)>>>8)&255],at);at+=5;out.set(bytes.subarray(pos,pos+n),at);at+=n;pos+=n;}let a=1,b=0;for(const x of bytes){a=(a+x)%65521;b=(b+a)%65521;}const sum=((b<<16)|a)>>>0;out.set([sum>>>24,(sum>>>16)&255,(sum>>>8)&255,sum&255],at);return out;
 }
 function chunks(raw,compressed,member="fixture",role="generic-complete-byte-fixture"){
 let encoded="";for(let at=0;at<compressed.length;at+=1048575)encoded+=base64(compressed.subarray(at,Math.min(compressed.length,at+1048575)));const count=Math.ceil(encoded.length/16384),rows=[];for(let i=0;i<count;i++){const value=encoded.slice(i*16384,(i+1)*16384);rows.push({line:i+1,value:{status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,complete_identity:identity(raw),compressed_identity:identity(compressed),encoding:"base64-zlib",chunk_index:i,chunk_count:count,text_offset:i*16384,chunk_text_sha256:identity(value).sha256,complete_zlib_EOF_and_byte_roundtrip:true,encoded:value}});}return rows;
 }
 const raw=s.utf8.encode("complete original byte fixture \u20ac\n"),compressed=storedZlib(raw),rows=chunks(raw,compressed),allowed=new Map([["fixture","generic-complete-byte-fixture"]]);
 const decoded=decode(s,binaryPopulation(rows,allowed,4194304),"fixture","generic-complete-byte-fixture",identity(raw));need(eq(identity(decoded.bytes),identity(raw)),"complete unchanged generic codec");positives.push({name:"unchanged-original-codec-complete-zlib-and-UTF8",identity:identity(raw),fixture_not_actual_archive:true});
 for(const name of["wrong-binary-status","unknown-binary-field","unknown-binary-member","wrong-binary-role","wrong-chunk-index","wrong-chunk-text-SHA"]){const r=clone(rows);if(name==="wrong-binary-status")r[0].value.status="IGNORED";if(name==="unknown-binary-field")r[0].value.extra=true;if(name==="unknown-binary-member")r[0].value.original_member="unknown";if(name==="wrong-binary-role")r[0].value.role="wrong";if(name==="wrong-chunk-index")r[0].value.chunk_index=1;if(name==="wrong-chunk-text-SHA")r[0].value.chunk_text_sha256="0".repeat(64);reject(name,()=>decode(s,binaryPopulation(r,allowed,4194304),"fixture","generic-complete-byte-fixture",identity(raw)));}
 reject("unknown-binary-shaped-extra-row",()=>binaryPopulation([...rows,{line:9,value:{status:"OTHER",encoded:"AAAA"}}],allowed,4194304));
 reject("duplicate-complete-stream-chunk",()=>binaryPopulation([...rows,...rows],allowed,4194304));
 reject("missing-complete-stream",()=>binaryPopulation([],allowed,4194304));
 const truncated=chunks(raw,compressed.subarray(0,compressed.length-1)),trailingBytes=new Uint8Array(compressed.length+1);trailingBytes.set(compressed);const trailing=chunks(raw,trailingBytes);
 reject("truncated-complete-zlib-EOF",()=>decode(s,binaryPopulation(truncated,allowed,4194304),"fixture","generic-complete-byte-fixture",identity(raw)));
 reject("trailing-byte-after-complete-zlib",()=>decode(s,binaryPopulation(trailing,allowed,4194304),"fixture","generic-complete-byte-fixture",identity(raw)));
 const maximumRaw=new Uint8Array(1048576);for(let i=0;i<maximumRaw.length;i++)maximumRaw[i]=i&255;const maximumRows=chunks(maximumRaw,storedZlib(maximumRaw));need(maximumRows.length===86,"full1MiB stored-zlib fixture crosses the86th chunk");const maximumDecoded=decode(s,binaryPopulation(maximumRows,allowed,4194304),"fixture","generic-complete-byte-fixture",identity(maximumRaw),false);need(eq(identity(maximumDecoded.bytes),identity(maximumRaw)),"all1MiB original bytes and complete86-chunk EOF");positives.push({name:"generic-full-oneMiB86-chunk-part-with-tight1400000-character-bound",whole_identity:identity(maximumRaw),chunks:maximumRows.length,encoded_characters:maximumRows.reduce((n,r)=>n+r.value.encoded.length,0),fixture_not_actual_archive:true});
 const manyRaw=new Uint8Array(32768);for(let i=0;i<manyRaw.length;i++)manyRaw[i]=i&255;const many=chunks(manyRaw,storedZlib(manyRaw));const swapped=[many[1],many[0],...many.slice(2)];reject("reordered-complete-original-chunks",()=>binaryPopulation(swapped,allowed,4194304));
 const second=chunks(raw,compressed,"second","generic-complete-byte-fixture"),interleaved=[many[0],...second,...many.slice(1)],two=new Map([...allowed,["second","generic-complete-byte-fixture"]]);
 reject("interleaved-whole-streams",()=>orderedStreams(binaryPopulation(interleaved,two,4194304),["fixture","second"]));
 const boundary=new Uint8Array(1048579);boundary.fill(97,0,1048575);boundary.set([226,130,172,120],1048575);
 const file={index:0,original_path:"generic-UTF8-boundary.txt",original_group:"fixture",identity:identity(boundary),first_part:0,part_count:2},parts=[boundary.subarray(0,1048576),boundary.subarray(1048576)].map((b,i)=>({index:i,file_index:0,part_index:i,offset:i*1048576,original_file_identity:file.identity,identity:identity(b),path:"parts/"+String(i).padStart(6,"0")+".bin",stream_member:"generic/"+i,stream_role:"generic",chunks:1,encoded_characters:12}));
 function memoryState(){return{s,index:{},info:{files:[file],parts},report:{complete_index:identity("generic index only")},nextPart:0,nextFile:0,offset:0,hash:null,retained:[],small:{},retain:new Set([file.original_path]),partReceipts:[],fileReceipts:[]};}
 const state=memoryState(),sink=async x=>({blob:"1".repeat(40),complete_readback_text:x.complete_storage_text});
 await preservePart(state,parts[0],boundary.subarray(0,1048576),sink);need(state.nextFile===0&&state.nextPart===1,"incomplete first part cannot finish original file");
 await preservePart(state,parts[1],boundary.subarray(1048576),sink);need(state.nextFile===1&&state.nextPart===2&&eq(identity(state.small[file.original_path]),file.identity)&&state.fileReceipts.length===1,"complete whole SHA and UTF8 only after original EOF");
 positives.push({name:"generic-durable-envelope-protocol-across-split-UTF8-scalar",whole_identity:file.identity,part_count:2,whole_SHA_recomputed:true,fixture_not_actual_archive:true,actual_GitHub_blob_written:false,actual_current3206_data_received:false});
 const bad=memoryState();await rejectAsync("durable-whole-readback-byte-mismatch",()=>preservePart(bad,parts[0],boundary.subarray(0,1048576),async x=>({blob:"2".repeat(40),complete_readback_text:x.complete_storage_text+" " })));need(bad.nextPart===0&&bad.hash===null,"bad durable receipt cannot advance state");
 await rejectAsync("out-of-order-original-durable-part",()=>preservePart(memoryState(),parts[1],boundary.subarray(1048576),sink));
 const incomplete=Object.freeze({fixture:true});sessions.set(incomplete,{closed:false,failed:false,busy:false,nextWindow:0,info:{groups:[{}],parts:[{}]},nextPart:0,nextFile:0,hash:null,offset:0,retained:[]});reject("all-files-completion-before-final-window",()=>finish(incomplete,{}));
 return{schema:"heptatorch.current3206.success-reports.generic-host-controls.v1",status:"PASS_GENERIC_COMPLETE_BYTE_RECEIVER_CONTROLS_ONLY",complete_source_admission:admitted,positive_count:positives.length,rejection_count:results.length,complete_positive_fixtures:positives,complete_rejections:results,all_fixtures_not_actual_current3206_archive:true,actual_new_archive_received:false,actual_new_report_bytes_received:false,Python_executed:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
}

return Object.freeze({admitSources,receivePreparation,receiveWindow,finish,receiveAll,controls});
}
