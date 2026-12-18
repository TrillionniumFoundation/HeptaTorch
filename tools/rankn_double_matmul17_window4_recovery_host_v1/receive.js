function createNative17Window4SeparateRecovery(identity){
"use strict";
const NS="tools/rankn_double_matmul17_proof_parts_v2";
const HOST="tools/rankn_double_matmul17_proof_parts_host_v2";
const PINS=freeze({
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
  "tools/rankn_double_matmul17_proof_parts_v2/receive.py": {
    "bytes": 93983,
    "sha256": "10f0054631d12a969e8f83ecd3dd54fde8603b7f3e640d6369e4aa45b776dab6"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/source-contract.json": {
    "bytes": 68882,
    "sha256": "184b2cf0d165d37508c22ff5669a50b92d98c8b1c0c60406f8afc30edc74d8b7"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/actual-failure.json": {
    "bytes": 211179,
    "sha256": "f1bd85b8225ec41521548e0f0aaf2dc0429c372e9ec569c4333a733f6e299330"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/README.md": {
    "bytes": 3569,
    "sha256": "02adda1098bab9eb95439772e3579dc0546525d9c1e3e4871c737a1fffe34c9f"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/original-window-receiver.py": {
    "bytes": 68324,
    "sha256": "75300eb6870e23bfa8941decd5cfafd39f54a1ffd514c1ad8a8a33834053fd95"
  },
  "tools/rankn_double_matmul17_proof_parts_v2/source-ledger.json": {
    "bytes": 259514,
    "sha256": "96aaf964faeea066b20a4b25043811b41c711742522e92fa1bfa81b3a2da889a"
  },
  ".github/workflows/hia-rankn-double-matmul17-proof-parts.yml": {
    "bytes": 24740,
    "sha256": "c5f0c6fdbd290ee5b15585c6fef572a5ba4d806790f8f104095c145c7c6c5baf"
  }
});
const PROOFS=freeze(["complete-fixed-ZIP-readback.json","complete-fixed-TAR-readback.json","complete-original-stage-custody.json","complete-fixed-group-census.json","complete-official-custody.json","source-admission/source-proof.json","source-admission/original-source-gate/source-proof.json","source-admission/actual-original-source-identities.json","complete-report-structure.json","complete-preparation-receipt.json"]);
const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
const CHUNK_KEYS=["status",...CODEC_FIELDS].sort();
const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
const cache=new WeakMap(),sessions=new WeakMap();

function freeze(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;}
function need(v,r){if(!v)throw Error("Native17 complete report windows: "+r);}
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
 keys(input,Object.keys(PINS),"exact complete source population");
 const sources={};for(const[n,p]of Object.entries(PINS)){need(typeof input[n]==="string","full source text "+n);pin(input[n],p,n);sources[n]=input[n];}
 const deps=JSON.parse(sources["tools/whole_payload_host_v2/dependencies.json"]),parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const codec=new Function(deps.codec.source)(),transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()(),json=t=>parse(t).value;
 const contract=json(sources[NS+"/source-contract.json"]),ledger=json(sources[NS+"/source-ledger.json"]),workflow=json(sources[contract.current_workflow]),capsule=json(sources[NS+"/actual-failure.json"]);
 need(contract.schema==="heptatorch.native17.actual-failure-reports.bounded-proof-parts-contract.v2"&&contract.current_namespace===NS&&contract.host_namespace===HOST&&contract.run_id===50291728808&&contract.job_id===155123282862&&contract.artifact_id===17234665546&&contract.run_head==="116cd58bf11ff56512368cf1eb927b4e76f5fb91"&&contract.original_member_count===59860&&contract.original_regular_file_bytes===3040924563,"one exact original failed application profile");
 need(eq(contract.zip,{bytes:692278409,sha256:"46fdbb2fa811ed04c0efa85798f0b6a6b6395ec72f0326baaa679ccdc55ff807"})&&contract.public_qualification==="HOLD","whole original application artifact identity");
 pin(sources[NS+"/source-contract.json"],ledger.contract,"whole current contract");
 need(eq(ledger.legacy_inputs,contract.legacy_source_pins),"all fixed legacy inputs");
 keys(ledger.own_files,["receive.py","source-contract.json","actual-failure.json","README.md","original-window-receiver.py"].map(n=>NS+"/"+n),"five whole current source inputs");
 for(const[n,p]of Object.entries({...ledger.own_files,...ledger.legacy_inputs}))pin(sources[n],p,"whole source ledger "+n);
 const parent=sources[NS+"/original-window-receiver.py"],producer=sources[NS+"/receive.py"];
 pin(parent,contract.original_window_receiver.identity,"entire unexecuted original window source");
 const derived=wholeDerivation(ledger.complete_source_derivation,parent,producer);
 const original=sources["tools/current_f32_small_reduce_failure_recovery_v1/receive.py"];
 const stage=wholeDerivation(ledger.stage_custody_derivation,functionBody(original,"staged_source_custody"),functionBody(producer,"staged_source_custody"));
 for(const[n,p]of Object.entries(ledger.unchanged_bootstrap_functions)){const a=functionBody(parent,n),b=functionBody(producer,n);need(a===b,"whole unchanged source helper "+n);pin(a,p,n);}
 need(Object.keys(ledger.unchanged_bootstrap_functions).length===9,"all nine complete unchanged window helpers");
 pin(sources[NS+"/actual-failure.json"],contract.actual_failure_capsule.identity,"entire final original failure capture");
 need(capsule.run_id===contract.run_id&&capsule.job_id===contract.job_id&&capsule.run_head===contract.run_head&&eq(json(capsule.complete_official_run_json),contract.expected_run_metadata)&&eq(json(capsule.complete_official_jobs_json).jobs,contract.expected_jobs)&&eq(json(capsule.complete_official_artifacts_json).artifacts,contract.expected_artifacts_metadata)&&eq(capsule.complete_application_archive_readback,contract.complete_actual_original_archive_readback),"all complete original final official records");
 const oldContract=json(sources["tools/current_f32_small_reduce_failure_recovery_v1/source-contract.json"]);
 need(eq(contract.limits,oldContract.limits)&&eq(contract.window_limits,{maximum_part_raw_bytes:1048576,maximum_part_encoded_characters:1400000,maximum_proof_bytes:1048576,maximum_window_encoded_characters:4194304,maximum_window_part_encoded_characters:3145728,maximum_windows:16,maximum_parallel_windows:3,maximum_handoff_raw_bytes:201326592,maximum_handoff_members:384}),"all original container and smaller window budgets unchanged");
 need(eq(Object.keys(workflow.jobs).sort(),["prepare","windows"])&&eq(workflow.permissions,{contents:"read",actions:"read"})&&workflow.jobs.prepare.steps.length===10&&workflow.jobs.windows.steps.length===7&&workflow.jobs.prepare["timeout-minutes"]===30&&workflow.jobs.windows["timeout-minutes"]===30&&workflow.jobs.windows.strategy["fail-fast"]===false&&workflow.jobs.windows.strategy["max-parallel"]===3,"whole independent read-only workflow");
 need(Object.keys(contract.actual_source_pins).length===23&&Object.keys(contract.baseline_source_pins).length===17&&Object.keys(contract.whole_original_stage_inputs).length===39&&contract.groups.sources.members.length===40,"all original application source roles");
 need(contract.original_known_failure.original_expected_status===7&&contract.original_known_failure.actual_status===9&&contract.original_known_failure.original_expectation_changed===false,"original9 versus7 failure remains unchanged");
 const result=freeze({schema:"heptatorch.native17.actual-failure-reports.host-source-admission.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY",complete_source_count:Object.keys(PINS).length,complete_source_pins:PINS,complete_producer_whole_source_derivation:derived,complete_stage_custody_derivation:stage,unchanged_bootstrap_functions:ledger.unchanged_bootstrap_functions,Python_executed:false,native_executed:false,actual_positive_received:false});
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
function reportNames(contract,names){
 need(Array.isArray(names)&&names.every(v=>typeof v==="string")&&new Set(names).size===names.length,"whole unique original file-name population");
 const ordered=[...names].sort(),patterns=contract.complete_report_selection_patterns.map(v=>new RegExp(v));
 const selected=ordered.filter(n=>patterns.some(p=>p.test(n)));
 for(const n of contract.groups.reports.members)need(selected.includes(n),"required entire original report "+n);
 for(const n of ordered){
  need(n&&n[0]!=="/"&&!n.endsWith("/")&&!n.includes("\\")&&!n.includes("\0")&&!n.split("/").some(v=>v===""||v==="."||v===".."),"canonical original member");
  need(!contract.original_unreached_prefixes.some(p=>n.startsWith(p)),"unreached original stages remain absent");
  if(n.startsWith("application/native/")&&/\.(?:json|jsonl)$/.test(n)&&!n.includes("/owner-cas/"))need(selected.includes(n),"no actual native report or identity history skipped");
 }
 need(selected.length<=384,"entire report population fits original bound");
 return selected;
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
 for(const job of j.jobs){need(job.run_id===run.id&&job.head_sha===head&&job.run_attempt===1,"same actual receiving run/head/attempt");if(job===prepare[0])continue;const prefix="Receive complete native17 report window ";need(job.name.startsWith(prefix)&&/^(?:0|[1-9][0-9]*)$/.test(job.name.slice(prefix.length)),"exact matrix window job");const n=Number(job.name.slice(prefix.length));integer(n,0,15,"bounded matrix window");need(!windows.has(n),"one actual job per window");windows.set(n,job);}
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
 const value=one(rows,phase==="check"?"PASS_COMPLETE_NATIVE17_READ_ONLY_WINDOW_SOURCES_ONLY":phase==="prepare"?"PASS_COMPLETE_NATIVE17_WINDOW_PREPARATION_ONLY":"PASS_COMPLETE_NATIVE17_REPORT_WINDOW_ONLY",v=>v.phase===phase);
 need(value.schema==="heptatorch.native17.actual-failure-reports.read-only-execution.v1"&&value.current_run===m.run.id&&value.current_head===m.run.head_sha,"actual complete read-only phase identity");
 noExecution(value,"whole phase");need(value.archived_code_executed===false&&value.original_failure_reclassified===false&&!value.failure,"no hidden execution or failure");
 return value;
}
function proofParts(s,row,number,prefix,withPhysical){
 keys(row,withPhysical?["identity","parts","original_received_physical"]:["identity","parts"],"complete logical proof row");
 fact(row.identity,s.contract.limits.maximum_selected_member_bytes,"whole bounded logical proof");
 need(prefix==="native17-preparation"||prefix==="native17-window","one fixed proof phase");
 integer(number,0,prefix==="native17-preparation"?PROOFS.length-1:2,"fixed original proof position");
 need(s.contract.window_limits.maximum_proof_bytes===1048576&&s.contract.window_limits.maximum_part_raw_bytes===1048576,"unchanged proof byte-part bound");
 const count=Math.max(1,Math.ceil(row.identity.bytes/1048576));need(Array.isArray(row.parts)&&row.parts.length===count,"entire exact proof partition");
 const role=prefix==="native17-preparation"?"native17-whole-preparation-proof-byte-part":"native17-whole-window-proof-byte-part";
 let offset=0;const members={};
 for(let i=0;i<row.parts.length;i++){const p=row.parts[i],length=Math.min(1048576,row.identity.bytes-offset),numberText=String(number).padStart(2,"0"),partText=String(i).padStart(6,"0");
  keys(p,["index","offset","identity","path","stream_member","stream_role","chunks","encoded_characters"],"all individual proof part fields");
  fact(p.identity,1048576,"one complete original bounded proof part");
  need(p.index===i&&p.offset===offset&&p.identity.bytes===length&&p.path==="proofs/"+numberText+"/"+partText+".bin"&&p.stream_member===prefix+"/proof/"+numberText+"/"+partText&&p.stream_role===role,"one exact original proof range and phase");
  integer(p.encoded_characters,4,1400000,"complete original proof part encoding");
  need(p.encoded_characters%4===0&&p.chunks===Math.ceil(p.encoded_characters/16384),"entire original proof part chunk census");
  need(!Object.hasOwn(members,p.path),"no proof part path duplication");members[p.path]=p.identity;offset+=length;
 }
 need(offset===row.identity.bytes,"whole logical proof exact EOF");
 if(withPhysical)physical(row.original_received_physical,row.identity.bytes,"complete original proof physical receipt");
 return members;
}
function bootstrapProofRows(rows){
 const selected=rows.filter(r=>CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k)));let encoded=0;
 for(const r of selected){const v=r.value;need(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&eq(Object.keys(v).sort(),CHUNK_KEYS),"every binary-shaped bootstrap row uses the exact original codec");need(typeof v.encoded==="string"&&v.encoded.length<=16384,"original bounded codec text");encoded+=v.encoded.length;}
 need(encoded<=4194304,"all original encoded payload bytes bounded before bootstrap decoding");
 return {rows:selected,encoded};
}
function decodeWholeProof(s,pop,row,number,prefix,withPhysical){
 proofParts(s,row,number,prefix,withPhysical);
 const raw=new Uint8Array(row.identity.bytes),payloads={};let offset=0;
 for(const p of row.parts){const got=decode(s,pop,p.stream_member,p.stream_role,p.identity,false),encoded=got.chunks.reduce((n,r)=>n+r.value.encoded.length,0);
  need(got.chunks.length===p.chunks&&encoded===p.encoded_characters&&got.bytes.length===p.identity.bytes&&p.offset===offset,"each complete prepared original proof part and codec population");
  raw.set(got.bytes,offset);offset+=got.bytes.length;payloads[p.stream_member]=got.proof;
 }
 need(offset===row.identity.bytes&&eq(identity(raw),row.identity),"whole logical proof rehashed after exact ordered reassembly");
 const text=s.utf8.decode(raw);pin(text,row.identity,"every complete original proof UTF8 byte before parsing");
 return {text,value:s.json(text),complete_payload_receipts:payloads,complete_identity:row.identity,complete_part_count:row.parts.length};
}
function validateIndex(s,index,indexIdentity){
 const c=s.contract;fact(indexIdentity,1048576,"whole bounded index");
 need(index.schema==="heptatorch.native17.actual-failure-reports.complete-window-index.v2"&&index.status==="COMPLETE_ALL_ORIGINAL_NATIVE17_FILE_WINDOWS"&&eq(index.source_contract,identity(s.sources[NS+"/source-contract.json"]))&&index.fixed_original_run===c.run_id&&index.fixed_original_job===c.job_id&&index.fixed_original_head===c.run_head&&index.fixed_original_artifact===c.artifact_id&&eq(index.fixed_original_ZIP,c.zip)&&eq(index.fixed_original_manifest,c.known_zip_member_pins["manifest.json"]),"entire original archive origin in index");
 for(const k of["all_file_ranges_cover_exact_original_EOF","all_whole_original_file_SHA256_recomputed","no_original_data_parsed_projected_or_rewritten_in_transfer"])need(index[k]===true,"full transfer assertion "+k);
 noExecution(index,"complete index");need(index.archived_code_executed===false,"no archived execution");
 fact(index.whole_original_TAR,c.limits.maximum_tar_bytes,"whole original TAR");
 need(eq(index.complete_report_members,reportNames(c,index.complete_report_members)),"all exact ordered original report roles");const expected=[];for(const group of["reports","sources","manifest"]){const spec=c.groups[group];for(const name of(group==="reports"?index.complete_report_members:spec.members))expected.push({kind:spec.kind,name,group});}
 const files=index.complete_original_files,parts=index.complete_parts,groups=index.windows;
 need(Array.isArray(files)&&files.length===expected.length&&Array.isArray(parts)&&parts.length>=files.length&&parts.length<=384&&Array.isArray(groups)&&groups.length>=1&&groups.length<=16,"complete fixed original population");
 let cursor=0,total=0;const members={};
 for(let i=0;i<files.length;i++){const row=files[i],e=expected[i];keys(row,["index","original_archive","original_path","original_group","identity","original_group_record","received_physical","first_part","part_count"],"entire original file record");fact(row.identity,201326592,"whole original file "+e.name);
 need(row.index===i&&row.original_archive===e.kind&&row.original_path===e.name&&row.original_group===e.group&&row.first_part===cursor&&eq(row.identity,row.original_group_record.identity),"exact ordered full file "+e.name);
 physical(row.received_physical,row.identity.bytes,"complete selected physical file");
 const r=row.original_group_record;if(e.kind==="tar"){keys(r,["identity","original_physical","original_mode"],"original TAR record");physical(r.original_physical,row.identity.bytes,"complete original TAR physical");need(Number.isInteger(r.original_mode)&&r.original_mode===(r.original_physical.st_mode&4095)&&r.original_mode===(row.received_physical.st_mode&4095),"complete original mode");}
 else{keys(r,["identity","received_physical"],"original ZIP metadata record");need(eq(row.received_physical,r.received_physical),"whole original ZIP metadata physical");}
 if(c.whole_original_stage_inputs[e.name])need(eq(row.identity,c.whole_original_stage_inputs[e.name]),"fixed complete stage source "+e.name);
 if(e.kind==="zip"&&c.known_zip_member_pins[e.name])need(eq(row.identity,c.known_zip_member_pins[e.name]),"fixed original metadata "+e.name);
 const count=Math.max(1,Math.ceil(row.identity.bytes/1048576));need(row.part_count===count&&cursor+count<=parts.length,"entire original extent partition");
 let offset=0;for(let j=0;j<count;j++,cursor++){const p=parts[cursor],length=Math.min(1048576,row.identity.bytes-offset),number=String(cursor).padStart(6,"0");keys(p,["index","file_index","part_index","offset","original_file_identity","identity","path","stream_member","stream_role","chunks","encoded_characters"],"entire part record");fact(p.identity,1048576,"whole bounded original part");
 need(p.index===cursor&&p.file_index===i&&p.part_index===j&&p.offset===offset&&p.identity.bytes===length&&eq(p.original_file_identity,row.identity)&&p.path==="parts/"+number+".bin"&&p.stream_member==="native17-original-window/"+number&&p.stream_role==="native17-original-file-byte-window","exact ordered original byte interval");
 integer(p.encoded_characters,4,1400000,"complete encoded part");need(p.encoded_characters%4===0&&p.chunks===Math.ceil(p.encoded_characters/16384),"complete original chunk census");members[p.path]=p.identity;offset+=length;}
 need(offset===row.identity.bytes,"exact original file EOF");total+=offset;
 }
 need(cursor===parts.length&&total===index.complete_original_bytes&&total<=201326592,"all exact original selected bytes");
 const flat=[];for(let n=0;n<groups.length;n++){const g=groups[n];keys(g,["index","parts","encoded_characters"],"entire window record");need(g.index===n&&Array.isArray(g.parts)&&g.parts.length>0,"nonempty ordered window");for(const v of g.parts)integer(v,0,parts.length-1,"whole original part index");flat.push(...g.parts);const encoded=g.parts.reduce((sum,i)=>sum+parts[i].encoded_characters,0);need(g.encoded_characters===encoded&&encoded<=3145728,"whole smaller window encoded limit");if(n+1<groups.length)need(encoded+parts[groups[n+1].parts[0]].encoded_characters>3145728,"original deterministic complete window packing");}
 need(eq(flat,Array.from({length:parts.length},(_,i)=>i)),"every byte part assigned once globally, without duplicate or gap");
 keys(index.complete_transport_proofs,PROOFS,"all10 complete preparation proofs");
 for(let i=0;i<PROOFS.length;i++){const p=index.complete_transport_proofs[PROOFS[i]],partMembers=proofParts(s,p,i,"native17-preparation",true);for(const[path,pin]of Object.entries(partMembers)){need(!Object.hasOwn(members,path),"no proof or original part path overlap");members[path]=pin;}}
 need(eq(index.handoff_members,members)&&index.handoff_member_count===Object.keys(members).length+1&&index.handoff_member_count<=384,"complete handoff member roster without unknown files");
 const raw=Object.values(members).reduce((n,p)=>n+p.bytes,0)+indexIdentity.bytes;need(raw<=201326592,"entire handoff raw within original total limit");
 return{files,parts,groups,members:{...members,"index.json":indexIdentity},raw_bytes:raw};
}
function validateSourceProof(s,proof,oldProof){
 need(proof.schema==="heptatorch.native17.actual-failure-reports.source-proof.v1"&&proof.status==="PASS_COMPLETE_NATIVE17_READ_ONLY_WINDOW_SOURCES_ONLY"&&eq(proof.source_contract,identity(s.sources[NS+"/source-contract.json"]))&&eq(proof.source_ledger,identity(s.sources[NS+"/source-ledger.json"]))&&eq(proof.current_receiver,identity(s.sources[NS+"/receive.py"])),"whole current source proof");
 for(const k of["entire_original_source_gate_and_controls_executed","original_container_helpers_imported_unchanged","all_original17_recipes_and_expected_errors_unchanged"])need(proof[k]===true,"whole original source predicate "+k);
 need(eq(proof.whole_source_forward_and_both_inverses,{input:s.ledger.complete_source_derivation.input,output:s.ledger.complete_source_derivation.output,transactions:s.ledger.complete_source_derivation.edits.length,complete_forward_equal:true,complete_coordinate_inverse_equal:true,complete_global_inverse_equal:true})&&eq(proof.complete_original_fixture_identity,s.contract.original_fixture_identity),"entire actual producer derivation and fixed original fixture");
 noExecution(proof,"whole source proof");
 for(const k of["any_original_artifact_received_by_source_checks","archived_code_executed","compiler_executed","original_failure_reclassified"])need(proof[k]===false,"read-only original scope "+k);
 const roles={current:{...s.ledger.own_files,[NS+"/source-ledger.json"]:identity(s.sources[NS+"/source-ledger.json"]),[s.contract.current_workflow]:identity(s.sources[s.contract.current_workflow])},legacy:s.contract.legacy_source_pins,actual:s.contract.actual_source_pins,baseline:s.contract.baseline_source_pins},seen=new Set();
 need(Object.keys(proof.complete_source_identities).length===55,"all55 complete physical source inputs");
 for(const[path,row]of Object.entries(proof.complete_source_identities)){
  need(typeof path==="string"&&path.startsWith("/")&&!path.split("/").some(v=>v===".."||v===".")&&roles[row.role]&&roles[row.role][row.relative]&&path.endsWith("/"+row.relative),"one complete physical source role");
  const key=row.role+":"+row.relative;need(!seen.has(key)&&eq(row.identity,roles[row.role][row.relative]),"all exact original source pins");seen.add(key);physical(row.physical,row.identity.bytes,"entire source physical identity");
 }
 need(seen.size===55&&eq(proof.complete_actual_stage_identities,s.contract.whole_original_stage_inputs),"all39 actual original staged source identities");
 fact(proof.original_source_proof,1048576,"whole original source gate proof");if(oldProof)pin(oldProof,proof.original_source_proof,"entire original source proof bytes");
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


function validateStructureProof(s,structure,info,index){
 const c=s.contract;
 need(structure.schema==="heptatorch.native17.actual-failure-reports.complete-JSON-structure.v1"&&structure.status==="PASS_COMPLETE_ORIGINAL_FAILURE_REPORT_BYTES_AND_POPULATIONS_ONLY"&&structure.original_application_status==="FAIL_BOUNDED_ACTUAL_APPLICATION"&&structure.original_native_status==="FAIL_NATIVE_TRAJECTORIES"&&structure.original_reference_status==="PASS_ALL_SEVENTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES","complete original application failure and original reference status");
 noExecution(structure,"read-only complete report structure");
 for(const k of["archived_code_executed","complete_original_predicate_reexecution_claimed","actual_native_results_recomputed","actual_Torch_results_recomputed","original_failure_reclassified"])need(structure[k]===false,"report receiver does not recompute or reclassify "+k);
 need(structure.all_original_report_bytes_retained_for_window_transfer===true&&eq(structure.original_failure,c.original_known_failure),"all original report bytes retained and original9 versus7 preserved");
 const jsonFiles=info.files.filter(f=>f.original_group==="reports"&&/\.(?:json|jsonl)$/.test(f.original_path));
 keys(structure.complete_report_syntax,jsonFiles.map(f=>f.original_path),"all selected complete JSON and JSONL files checked");
 for(const f of jsonFiles){const row=structure.complete_report_syntax[f.original_path];need(eq(row.identity,f.identity),"complete original report syntax input");if(f.original_path.endsWith(".json"))need(row.entire_JSON_parsed_with_duplicate_and_nonfinite_refusal===true,"whole original JSON syntax");else need(row.entire_JSONL_parsed_with_duplicate_and_nonfinite_refusal===true&&Number.isSafeInteger(row.complete_JSONL_records),"whole original JSONL syntax");}
 const attempts=structure.complete_actual_native_case_reports,population=structure.complete_original_execution_population;
 need(Array.isArray(attempts)&&attempts.length>=1&&attempts.length<=34&&Array.isArray(population)&&population.length===34,"all actual and all planned original native cases");
 const expected=[],failures=[];
 for(let i=0;i<34;i++){const variant=i<17?"a":"b",index=i%17,name=c.original_recipe_names[index],row=i<attempts.length?attempts[i]:null;
  if(row){need(row.variant===variant&&row.index===index&&row.name===name&&["PASS_NATIVE_TRAJECTORY","FAIL_NATIVE_TRAJECTORY"].includes(row.status),"actual original ordered case");
   const file=info.files.find(f=>f.original_path==="application/native/"+variant+"/"+String(index).padStart(2,"0")+"/report.json");need(file&&eq(file.identity,row.complete_report_identity),"whole actual native case report bound to complete archive");
   if(row.status==="FAIL_NATIVE_TRAJECTORY")failures.push({ordinal:i,...row});
  }
  expected.push({variant,index,name,status:row?row.status:"NOT_EXECUTED_AFTER_EARLIER_FAILURE",launch_attempted:row?row.launch_attempted:false});
 }
 need(eq(expected,population)&&eq(expected.filter(v=>v.status==="NOT_EXECUTED_AFTER_EARLIER_FAILURE"),structure.complete_unattempted_original_cases)&&failures.length===1&&failures[0].ordinal===attempts.length-1&&failures[0].index===15,"original complete execution population and exact failing boundary");
 const refs=structure.complete_reference_population;need(Array.isArray(refs)&&refs.length===17&&refs.every((r,i)=>r.index===i&&r.name===c.original_recipe_names[i]&&r.actual_Torch_tensor_operations_executed===true)&&refs.reduce((n,r)=>n+r.complete_observations,0)===331,"all17 original actual Torch reports and331 original observations");
 need(structure.complete_original_native_wire_checks.length===attempts.length,"every attempted case has complete original wire validation");
 for(let i=0;i<attempts.length;i++){const r=structure.complete_original_native_wire_checks[i],a=attempts[i],prefix="application/native/"+a.variant+"/"+String(a.index).padStart(2,"0")+"/transport/";need(r.index===a.index&&r.variant===a.variant&&r.all_recorded_frames_whole_wire_bound===true&&r.full_public_frames===a.complete_public_frames,"all actual public wire frames");
  for(const[n,k]of[["requests.frames.bin","request_file"],["responses.frames.bin","response_file"]])need(eq(r[k],info.files.find(f=>f.original_path===prefix+n)?.identity),"entire original wire file "+n);
 }
 return{actual_native_case_reports:attempts.length,complete_original_native_population:34,complete_actual_reference_trajectories:17,complete_actual_reference_tensor_observations:331,inner_report_bytes_received_in_host:false,original_failure_reclassified:false};
}
function validatePreparationProofs(s,index,info,texts,proofs){
 const c=s.contract,zip=proofs["complete-fixed-ZIP-readback.json"],tar=proofs["complete-fixed-TAR-readback.json"],census=proofs["complete-fixed-group-census.json"],stage=proofs["complete-original-stage-custody.json"],official=proofs["complete-official-custody.json"],source=proofs["source-admission/source-proof.json"],old=proofs["source-admission/original-source-gate/source-proof.json"],origSources=proofs["source-admission/actual-original-source-identities.json"],structure=proofs["complete-report-structure.json"],preparation=proofs["complete-preparation-receipt.json"];
 validateZip(zip,c.zip,Object.fromEntries(c.zip_members.map(n=>[n,c.known_zip_member_pins[n]||null])),c.zip.bytes);
 need(tar.status==="PASS_COMPLETE_FIXED_ORIGINAL_TAR_BYTES_ONLY"&&tar.original_file_count===59860&&tar.original_manifest_file_count===59860&&tar.original_regular_file_bytes===3040924563&&tar.selected_file_count===info.files.length-3&&tar.all_original_payloads_whole_rehashed===true&&tar.all_original_names_modes_order_and_sizes_verified===true,"all59860 original TAR members and every payload");
 need(eq(tar.whole_TAR.identity,index.whole_original_TAR)&&eq(tar.whole_TAR.compressed_identity,c.known_zip_member_pins["evidence.tar.xz"])&&tar.whole_TAR.complete_XZ_CRC64_and_EOF===true&&tar.whole_TAR.concatenated_or_trailing_XZ_bytes===false&&tar.whole_TAR.entire_TAR_including_end_records_and_padding_received===true&&tar.whole_TAR.zero_tail_bytes>=1024&&tar.whole_TAR.identity.bytes-tar.whole_TAR.final_member_end===tar.whole_TAR.zero_tail_bytes&&tar.whole_TAR.identity.bytes%10240===0,"entire CRC64 XZ and TAR end records through complete EOF");
 need(tar.whole_TAR.identity.bytes>=3040924563&&tar.whole_TAR.identity.bytes<=8589934592,"complete original TAR byte bound");
 physical(tar.whole_TAR.compressed_physical,c.known_zip_member_pins["evidence.tar.xz"].bytes,"whole original compressed archive");
 noExecution(tar,"whole original TAR");for(const k of["archived_code_executed","compiler_executed","original_failure_reclassified"])need(tar[k]===false,"read-only original TAR "+k);
 need(census.schema==="heptatorch.current-f32-small-reduce.failure-recovery.group-census.v1"&&eq(census.exact_original_manifest,c.known_zip_member_pins["manifest.json"])&&census.original_file_count===59860&&census.original_file_bytes===3040924563&&census.all_group_files===info.files.length&&census.all_group_parts===info.parts.length&&census.all_group_bytes===index.complete_original_bytes&&census.selected_members_truncated===false&&census.public_qualification==="HOLD","entire original fixed-file census");
 keys(census.entire_disjoint_group_population,["reports","sources","manifest"],"all original disjoint groups");
 keys(tar.complete_selected_files,info.files.filter(f=>f.original_archive==="tar").map(f=>f.original_path),"every exact selected original TAR file");
 for(const[group,declared]of Object.entries(c.groups)){const spec={...declared,members:group==="reports"?index.complete_report_members:declared.members},g=census.entire_disjoint_group_population[group];need(g.kind===spec.kind&&g.file_count===spec.members.length&&eq(Object.keys(g.files).sort(),[...spec.members].sort())&&g.file_bytes===Object.values(g.files).reduce((n,r)=>n+r.identity.bytes,0),"whole original group "+group);}
 for(const f of info.files){const row=census.entire_disjoint_group_population[f.original_group].files[f.original_path];need(eq(row,f.original_group_record),"complete original file bound to full census");if(f.original_archive==="tar"){const t=tar.complete_selected_files[f.original_path];need(eq(t.identity,f.identity)&&eq(t.received_physical,f.received_physical)&&eq(t.original_physical,row.original_physical)&&t.original_mode===row.original_mode,"entire original TAR custody "+f.original_path);}
 else need(eq(zip.complete_members[f.original_path].identity,f.identity),"whole original ZIP metadata payload "+f.original_path);}
 need(stage.status==="PASS_COMPLETE_ORIGINAL_ARCHIVED_STAGE_CUSTODY"&&stage.complete_fixed_source_count===39&&eq(stage.complete_fixed_source_identities,c.whole_original_stage_inputs)&&stage.historical_original_paths_reopened_in_current_process===false&&stage.historical_original_code_executed===false&&stage.native_executed===false&&stage.Torch_executed===false,"all35 original stage source copies and full custody");
 const sr=info.files.find(f=>f.original_path==="staged-repository/stage-custody.json");need(eq(stage.original_stage_report,sr.identity),"complete original staging report");
 need(official.status==="PASS_COMPLETE_ORIGINAL_OFFICIAL_METADATA_BEFORE_AND_AFTER"&&official.every_original_record_unchanged===true&&official.original_failure_reclassified===false&&eq(official.before,official.after)&&eq(official.before.run,c.expected_run_metadata)&&eq([...official.before.jobs].sort((a,b)=>a.id-b.id),[...c.expected_jobs].sort((a,b)=>a.id-b.id))&&eq([...official.before.artifacts].sort((a,b)=>a.id-b.id),[...c.expected_artifacts_metadata].sort((a,b)=>a.id-b.id)),"all original actual success metadata, not just summary");
 need(eq(official.before.fixed_artifact,c.expected_artifacts_metadata.find(a=>a.id===c.artifact_id)),"same immutable original complete artifact");
 validateSourceProof(s,source,texts["source-admission/original-source-gate/source-proof.json"]);validateOldSourceProof(s,old);
 const expectedOriginal={};for(const[role,pins]of[["actual",c.actual_source_pins],["baseline",c.baseline_source_pins]])for(const[n,p]of Object.entries(pins))expectedOriginal[role+"/"+n]=p;
 keys(origSources,Object.keys(expectedOriginal),"all36 actual and baseline source inputs");
 for(const[key,p]of Object.entries(expectedOriginal)){const row=origSources[key],found=Object.values(source.complete_source_identities).filter(v=>v.role+"/"+v.relative===key);need(found.length===1&&eq(row,found[0])&&eq(row.identity,p),"whole actual original source input "+key);}
 const scope=validateStructureProof(s,structure,info,index);
 need(preparation.schema==="heptatorch.native17.actual-failure-reports.complete-preparation.v1"&&preparation.status==="PASS_COMPLETE_ORIGINAL_NATIVE17_CONTAINER_AND_WINDOW_PREPARATION"&&preparation.original_run===c.run_id&&preparation.original_job===c.job_id&&preparation.original_head===c.run_head&&preparation.original_artifact===c.artifact_id&&eq(preparation.original_ZIP,c.zip)&&eq(preparation.original_manifest,c.known_zip_member_pins["manifest.json"])&&eq(preparation.complete_original_TAR,tar.whole_TAR),"entire preparation lineage");
 need(preparation.original_file_count===59860&&preparation.original_regular_file_bytes===3040924563&&preparation.complete_selected_files===info.files.length&&preparation.complete_selected_original_bytes===index.complete_original_bytes&&preparation.complete_part_count===info.parts.length&&preparation.complete_window_count===info.groups.length&&preparation.original_container_downloads===1&&preparation.original_XZ_TAR_complete_scans===1&&preparation.subsequent_windows_download_only_the_smaller_handoff===true&&preparation.all_selected_logical_files_whole_hashed_before_and_after_splitting===true&&preparation.no_original_byte_projected_omitted_reordered_or_rewritten===true,"all complete original bytes and one archive traversal");
 noExecution(preparation,"entire preparation");pin(texts["source-admission/source-proof.json"],preparation.source_proof,"same entire source gate");
 return{original_container_downloads:1,original_full_TAR_traversals:1,original_TAR_identity:index.whole_original_TAR,all59860_payloads_rehashed_in_Actions:true,complete_original_report_structure:structure,original_failed_case_scope:scope};
}
function receivePreparation(admitted,args){
 const s=cache.get(admitted);need(s,"sources admitted by this exact receiver");
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=16777216,"whole bounded complete preparation log");
 let m=metadata(s,args.complete_official,args.expected_head);const rows=s.transport.records(args.complete_job_log),check=sourceExecution(s,rows,m,"check"),execution=sourceExecution(s,rows,m,"prepare"),result=one(rows,"COMPLETE_NATIVE17_WINDOW_PREPARATION"),finalized=one(rows,"COMPLETE_NATIVE17_WINDOW_HANDOFF_UPLOAD_FINALIZED");
 need(plainRows(rows).length===4,"all nonbinary preparation JSON records accounted for");
 need(eq(execution.complete_preparation,result)&&Number.isSafeInteger(result.original_files)&&result.original_files>=67&&result.original_files<=384&&Number.isSafeInteger(result.complete_preparation_streams)&&result.complete_preparation_streams>=11&&result.complete_preparation_streams<=384&&result.complete_logical_preparation_proofs===10&&result.complete_preparation_proof_parts===result.complete_preparation_streams-1&&result.original_container_downloads===1&&result.original_TAR_complete_scans===1&&result.native_executed===false&&result.Torch_executed===false&&result.public_qualification==="HOLD","complete preparation execution summary");
 const indexName="native17-preparation/index.json",indexRole="native17-complete-window-index",bootstrap=bootstrapProofRows(rows),indexChunk=decode(s,bootstrap,indexName,indexRole,result.index_identity),indexRaw=s.utf8.decode(indexChunk.bytes);pin(indexRaw,result.index_identity,"complete original index UTF8");const index=s.json(indexRaw),info=validateIndex(s,index,result.index_identity);
 const names=[indexName],allowed=new Map([[indexName,indexRole]]);
 for(const name of PROOFS)for(const part of index.complete_transport_proofs[name].parts){need(!allowed.has(part.stream_member),"each full preparation proof stream exactly once");names.push(part.stream_member);allowed.set(part.stream_member,part.stream_role);}
 need(names.length===result.complete_preparation_streams&&names.length<=384,"entire complete preparation part population");
 const pop=binaryPopulation(rows,allowed,4194304);orderedStreams(pop,names);need(pop.encoded===result.encoded_characters&&pop.encoded===bootstrap.encoded,"whole preparation encoded population");
 need(result.original_files===info.files.length&&result.window_count===info.groups.length&&eq(result.windows,info.groups.map(v=>v.index))&&result.part_count===info.parts.length&&result.original_bytes===index.complete_original_bytes&&result.complete_handoff_members===index.handoff_member_count&&result.handoff_raw_bytes===info.raw_bytes,"all actual prepared counts");
 m=metadata(s,args.complete_official,args.expected_head,info.groups.length);
 const artifact=finalized.official_artifact,base="native17-complete-report-windows-"+m.run.id+"-"+m.run.run_attempt,retried=artifact.name===base+"-retry";
 need((artifact.name===base||retried)&&m.artifacts.filter(a=>a.id===artifact.id).length===1&&eq(artifact,m.artifacts.find(a=>a.id===artifact.id))&&finalized.original_container_downloads===1&&finalized.native_reexecuted===false&&finalized.Torch_reexecuted===false,"whole finalized smaller same-run handoff");
 const job=completeJob(s,m.prepare,"prepare",retried),texts={"index.json":indexRaw},proofs={},payloadProofs={[names[0]]:indexChunk.proof};
 for(let i=0;i<PROOFS.length;i++){const name=PROOFS[i],p=index.complete_transport_proofs[name],got=decodeWholeProof(s,pop,p,i,"native17-preparation",true);texts[name]=got.text;proofs[name]=got.value;Object.assign(payloadProofs,got.complete_payload_receipts);}
 const verified=validatePreparationProofs(s,index,info,texts,proofs);
 const retain=new Set();
 const report=freeze({schema:"heptatorch.native17.actual-failure-reports.host-preparation.v1",status:"PASS_COMPLETE_ACTUAL_PREPARATION_ONLY_ALL_ORIGINAL_FILE_WINDOWS_PENDING",current_run:m.run.id,current_job:m.prepare.id,current_head:m.run.head_sha,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),complete_job:job,complete_index:result.index_identity,complete_original_file_count:info.files.length,complete_original_bytes:index.complete_original_bytes,complete_part_count:info.parts.length,complete_window_count:info.groups.length,actual_total_jobs:info.groups.length+1,complete_handoff:artifact,complete_handoff_raw_bytes:info.raw_bytes,complete_preparation_encoded_characters:pop.encoded,complete_original_part_encoded_characters:info.parts.reduce((n,v)=>n+v.encoded_characters,0),all_original_selected_files_received_by_host:false,original_failure_claims_not_reclassified:true,verified_preparation:verified,complete_payload_receipts:payloadProofs,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,original_failure_reclassified:false,public_qualification:"HOLD"});
 const handle=Object.freeze({schema:"heptatorch.native17.actual-failure-reports.open-session.v1",current_run:m.run.id,current_head:m.run.head_sha,complete_index:result.index_identity});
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
 const document={schema:"heptatorch.native17.actual-failure-reports.original-byte-part.v1",fixed_original_run:s.contract.run_id,fixed_original_job:s.contract.job_id,fixed_original_head:s.contract.run_head,fixed_original_artifact:s.contract.artifact_id,fixed_original_ZIP:s.contract.zip,complete_index:state.report.complete_index,original_file:{path:file.original_path,group:file.original_group,identity:file.identity},complete_original_part:part,encoding:"base64",original_bytes_base64:base64(bytes)};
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
 const rows=s.transport.records(args.complete_job_log),check=sourceExecution(s,rows,m,"check"),execution=sourceExecution(s,rows,m,"window"),result=one(rows,"PASS_COMPLETE_NATIVE17_REPORT_WINDOW_ONLY",v=>v.phase===undefined);
 need(plainRows(rows).length===3&&eq(execution.complete_window,result)&&result.group_index===n&&eq(result.complete_index,st.report.complete_index)&&result.complete_parts===info.groups[n].parts.length&&result.original_container_downloaded_by_window===false&&result.handoff_artifact_id===st.artifact.id&&result.all_original_window_bytes_transferred===true&&result.native_executed===false&&result.Torch_executed===false&&result.all_windows_complete_inferred===false&&result.public_qualification==="HOLD","entire actual complete window execution");
 const currentProofNames=["complete-handoff-ZIP-readback.json","complete-handoff-official-custody.json","source-admission/source-proof.json"],inventoryName="native17-window/complete-window-inventory.json";
 const bootstrap=bootstrapProofRows(rows),inventoryFirst=bootstrap.rows.find(r=>r.value.original_member===inventoryName);
 need(inventoryFirst,"one complete current window inventory stream");
 const inventoryDecoded=decode(s,bootstrap,inventoryName,"native17-whole-window-proof",inventoryFirst.value.complete_identity),inventoryRaw=s.utf8.decode(inventoryDecoded.bytes),inventory=s.json(inventoryRaw);
 keys(inventory.complete_transport_proofs,currentProofNames,"all three entire current window proofs");
 const names=["native17-window/index.json",...info.groups[n].parts.map(i=>info.parts[i].stream_member)],allowed=new Map(names.map(p=>[p,p==="native17-window/index.json"?"native17-complete-window-index":"native17-original-file-byte-window"]));
 let completeRaw=st.report.complete_index.bytes+identity(inventoryRaw).bytes+info.groups[n].parts.reduce((sum,i)=>sum+info.parts[i].identity.bytes,0);
 for(let i=0;i<currentProofNames.length;i++){const row=inventory.complete_transport_proofs[currentProofNames[i]];proofParts(s,row,i,"native17-window",false);completeRaw+=row.identity.bytes;for(const part of row.parts){need(!allowed.has(part.stream_member),"one exact current proof part stream");names.push(part.stream_member);allowed.set(part.stream_member,part.stream_role);}}
 names.push(inventoryName);allowed.set(inventoryName,"native17-whole-window-proof");
 need(names.length<=384&&completeRaw<=201326592,"complete current stream population and raw bytes within original whole bounds");
 const pop=binaryPopulation(rows,allowed,4194304);orderedStreams(pop,names);
 need(pop.encoded===result.complete_encoded_characters&&pop.encoded===bootstrap.encoded&&result.complete_streams===names.length,"every complete encoded byte and stream in the exact window");
 const indexDecoded=decode(s,pop,names[0],allowed.get(names[0]),st.report.complete_index);need(s.utf8.decode(indexDecoded.bytes)===st.indexRaw,"entire original immutable index bytes identical in every window");
 const expectedInventory={schema:"heptatorch.native17.actual-failure-reports.window-inventory.v2",status:"COMPLETE_ORIGINAL_NATIVE17_FILE_WINDOW",group_index:n,fixed_original_run:s.contract.run_id,fixed_original_job:s.contract.job_id,fixed_original_head:s.contract.run_head,fixed_original_artifact:s.contract.artifact_id,fixed_original_ZIP:s.contract.zip,complete_index:st.report.complete_index,complete_handoff:{bytes:st.artifact.size_in_bytes,sha256:st.artifact.digest.slice(7)},handoff_artifact_id:st.artifact.id,complete_part_indexes:info.groups[n].parts,complete_parts:info.groups[n].parts.map(i=>info.parts[i]),complete_transport_proofs:inventory.complete_transport_proofs,original_container_downloaded_by_window:false,original_qualifier_reexecuted:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
 need(eq(inventory,expectedInventory),"entire fixed window inventory without unknown fields");
 const proofTexts={},proofs={},payloads={[names[0]]:indexDecoded.proof,[inventoryName]:inventoryDecoded.proof};
 for(let i=0;i<currentProofNames.length;i++){const p=currentProofNames[i],row=inventory.complete_transport_proofs[p],got=decodeWholeProof(s,pop,row,i,"native17-window",false);proofTexts[p]=got.text;proofs[p]=got.value;Object.assign(payloads,got.complete_payload_receipts);}
 const rawTotal=validateZip(proofs["complete-handoff-ZIP-readback.json"],expectedInventory.complete_handoff,info.members,1048576);need(rawTotal===info.raw_bytes&&rawTotal<=201326592,"whole immutable handoff including every nonselected part");
 const custody=proofs["complete-handoff-official-custody.json"];need(custody.status==="PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY"&&custody.every_original_record_unchanged===true&&eq(custody.before,custody.after)&&eq(custody.before,st.artifact)&&eq(custody.complete_index,st.report.complete_index)&&custody.original_container_downloaded_by_window===false&&m.artifacts.some(a=>eq(a,st.artifact)),"entire same-run original handoff metadata unchanged");
 validateSourceProof(s,proofs["source-admission/source-proof.json"]);
 const artifactName="native17-original-report-window-"+n+"-"+m.run.id+"-"+m.run.run_attempt,artifacts=m.artifacts.filter(a=>a.name===artifactName);need(artifacts.length===1,"entire completed window retained artifact");
 const stored=[];let partEncoded=0;for(const i of info.groups[n].parts){const part=info.parts[i],got=decode(s,pop,part.stream_member,part.stream_role,part.identity,false),count=got.chunks.reduce((sum,r)=>sum+r.value.encoded.length,0);
 need(got.chunks.length===part.chunks&&count===part.encoded_characters,"exact complete original prepared encoding");partEncoded+=count;stored.push(await preservePart(st,part,got.bytes,args.persist_part));payloads[part.stream_member]=got.proof;}
 need(partEncoded===info.groups[n].encoded_characters,"all original part encoding in this entire window");
 const report=freeze({schema:"heptatorch.native17.actual-failure-reports.host-window.v1",status:"PASS_COMPLETE_DURABLE_ORIGINAL_BYTE_WINDOW_ONLY",current_run:m.run.id,current_job:currentJob.id,current_head:m.run.head_sha,window_index:n,complete_job:job,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),complete_index:st.report.complete_index,complete_handoff:st.artifact,complete_retained_window_artifact:artifacts[0],complete_inventory:identity(inventoryRaw),complete_payload_receipts:payloads,complete_durable_parts:stored,complete_original_files_so_far:st.nextFile,complete_original_parts_so_far:st.nextPart,complete_encoded_characters:pop.encoded,original_container_downloaded_by_window:false,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,all_windows_complete_inferred:false,public_qualification:"HOLD"});
 st.windowReceipts.push(report);st.nextWindow++;st.busy=false;
 return{report,complete_window_proof_texts:{"complete-window-inventory.json":inventoryRaw,...proofTexts}};
 }catch(error){st.busy=false;st.failed=true;throw error;}
}
function originalReportChecks(st){
 need(st.fileReceipts.length===st.info.files.length&&st.partReceipts.length===st.info.parts.length,"all original logical files and exact parts received");
 for(let i=0;i<st.fileReceipts.length;i++){const r=st.fileReceipts[i],f=st.info.files[i];need(r.index===i&&r.original_path===f.original_path&&eq(r.identity,f.identity)&&r.first_part===f.first_part&&r.part_count===f.part_count&&r.complete_ranges_cover_exact_EOF===true&&r.whole_file_SHA256_verified===true&&r.every_part_durably_received_before_advancing===true,"every complete original logical file and final whole SHA");}
 need(eq(st.index.complete_report_members,reportNames(st.s.contract,st.info.files.map(f=>f.original_path))),"all selected report roles preserved in the exact complete file population");
 return{all_selected_original_file_bytes_received:true,full_original_manifest_received:true,large_reports_projected_or_truncated:false,original_case15_expected_status:7,original_failure_reclassified:false,host_inner_semantic_audit_executed:false,complete_read_only_Actions_report_structure:st.report.verified_preparation.complete_original_report_structure};
}
function finish(handle,args){
 const st=sessions.get(handle);need(st&&!st.closed&&!st.failed&&!st.busy,"one live complete receiving session");
 need(st.nextWindow===st.info.groups.length&&st.nextPart===st.info.parts.length&&st.nextFile===st.info.files.length&&st.hash===null&&st.offset===0&&st.retained.length===0,"every original file and window through final whole SHA and EOF");
 const m=metadata(st.s,args.complete_official,handle.current_head,st.info.groups.length);need(m.run.id===handle.current_run&&m.run.status==="completed","complete actual receiving run final metadata");
 const preparation=completeJob(st.s,m.prepare,"prepare",st.retried);for(let i=0;i<st.info.groups.length;i++)completeJob(st.s,m.windows.get(i),"windows");
 need(m.run.conclusion===(preparation.conclusion==="failure"?"failure":"success"),"original receiving upload failure preserved if retry recovered all data");
 const base="native17-complete-report-windows-"+m.run.id+"-"+m.run.run_attempt,diagnostic="native17-window-preparation-diagnostics-"+m.run.id+"-"+m.run.run_attempt,windowNames=st.info.groups.map(g=>"native17-original-report-window-"+g.index+"-"+m.run.id+"-"+m.run.run_attempt),allowed=new Set([base,base+"-retry",diagnostic,...windowNames]);
 need(m.artifacts.every(a=>allowed.has(a.name))&&m.artifacts.some(a=>eq(a,st.artifact))&&m.artifacts.filter(a=>a.name===diagnostic).length===1&&windowNames.every(n=>m.artifacts.filter(a=>a.name===n).length===1),"complete final original receiving artifact census");
 if(!st.retried)need(!m.artifacts.some(a=>a.name===base+"-retry"),"no unused retry artifact");
 const analysis=originalReportChecks(st),report=freeze({schema:"heptatorch.native17.actual-failure-reports.complete-host-receipt.v1",status:"PASS_ALL_COMPLETE_ORIGINAL_FAILURE_FILES_TRANSPORT_ONLY",current_run:m.run.id,current_head:m.run.head_sha,current_run_conclusion:m.run.conclusion,fixed_original_run:st.s.contract.run_id,fixed_original_job:st.s.contract.job_id,fixed_original_head:st.s.contract.run_head,fixed_original_artifact:st.s.contract.artifact_id,fixed_original_ZIP:st.s.contract.zip,
 complete_final_official_metadata:m.raw_identities,complete_preparation:st.report,complete_windows:st.windowReceipts,complete_original_index:st.indexRaw,complete_original_files:st.fileReceipts,complete_original_parts:st.partReceipts,complete_original_file_count:st.info.files.length,complete_original_bytes:st.index.complete_original_bytes,complete_part_count:st.info.parts.length,complete_window_count:st.info.groups.length,actual_total_jobs:st.info.groups.length+1,
 complete_received_encoded_characters:st.report.complete_preparation_encoded_characters+st.windowReceipts.reduce((n,r)=>n+r.complete_encoded_characters,0),all_original_selected_file_bytes_received_and_durably_stored:true,all_original_whole_file_SHA256_recomputed_on_host:true,all_original_file_ranges_received_once_in_global_order:true,original_manifest_received_in_full:true,original_final_application_report_received_in_full:true,original_native_and_reference_reports_received_in_full:true,complete_transport_checks:analysis,large_reports_projected_or_truncated:false,
 large_JSON_syntax_checked_in_read_only_Actions:true,whole_original_native_archive_received_in_Actions:true,whole_original_native_archive_received_in_host:false,original_unselected_payloads_received_in_host:false,original_container_downloads:1,original_complete_XZ_TAR_scans:1,original_native_reexecuted:false,original_Torch_reexecuted:false,original_qualifier_reexecuted:false,archived_code_executed:false,original_failure_reclassified:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"});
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
 for(let i=0;i<count;i++){const length=Math.min(1048576,full.bytes-offset),n=parts.length,id=length===0?empty:{bytes:length,sha256:"1".repeat(64)},encoded=4*Math.ceil((Math.ceil(length/1024)+16)/3);parts.push({index:n,file_index:files.length,part_index:i,offset,original_file_identity:full,identity:id,path:"parts/"+String(n).padStart(6,"0")+".bin",stream_member:"native17-original-window/"+String(n).padStart(6,"0"),stream_role:"native17-original-file-byte-window",chunks:Math.ceil(encoded/16384),encoded_characters:encoded});offset+=length;}
 files.push({index:files.length,original_archive:spec.kind,original_path:name,original_group:group,identity:full,original_group_record:record,received_physical:physical(full.bytes),first_part:first,part_count:count});}}
 const proofs={},members=Object.fromEntries(parts.map(v=>[v.path,v.identity]));for(let i=0;i<PROOFS.length;i++){const number=String(i).padStart(2,"0"),path="proofs/"+number+"/000000.bin",p=identity("{}\n"),part={index:0,offset:0,identity:p,path,stream_member:"native17-preparation/proof/"+number+"/000000",stream_role:"native17-whole-preparation-proof-byte-part",chunks:1,encoded_characters:16};proofs[PROOFS[i]]={identity:p,parts:[part],original_received_physical:physical(p.bytes)};members[path]=p;}
 return{schema:"heptatorch.native17.actual-failure-reports.complete-window-index.v2",status:"COMPLETE_ALL_ORIGINAL_NATIVE17_FILE_WINDOWS",source_contract:identity(s.sources[NS+"/source-contract.json"]),fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,fixed_original_ZIP:c.zip,fixed_original_manifest:c.known_zip_member_pins["manifest.json"],whole_original_TAR:{bytes:3600005120,sha256:"2".repeat(64)},complete_original_files:files,complete_report_members:c.groups.reports.members,complete_original_bytes:files.reduce((n,v)=>n+v.identity.bytes,0),complete_parts:parts,windows:[{index:0,parts:parts.map(v=>v.index),encoded_characters:parts.reduce((n,v)=>n+v.encoded_characters,0)}],complete_transport_proofs:proofs,handoff_members:members,handoff_member_count:Object.keys(members).length+1,all_file_ranges_cover_exact_original_EOF:true,all_whole_original_file_SHA256_recomputed:true,no_original_data_parsed_projected_or_rewritten_in_transfer:true,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,public_qualification:"HOLD"};
}
async function controls(input){
 const admitted=admitSources(input),s=cache.get(admitted),results=[],positives=[];
 function reject(name,body){try{body();}catch(e){results.push({name,rejected:true,error_type:e.name,message:e.message,fixture_not_actual_archive:true});return;}throw Error("negative control admitted: "+name);}
 async function rejectAsync(name,body){try{await body();}catch(e){results.push({name,rejected:true,error_type:e.name,message:e.message,fixture_not_actual_archive:true});return;}throw Error("negative asynchronous control admitted: "+name);}
 const clone=v=>JSON.parse(JSON.stringify(v)),range=rangeFixture(s),indexId=identity(JSON.stringify(range)+"\n");
 const valid=validateIndex(s,range,indexId);positives.push({name:"generic-complete-required-file-range-structure",logical_files:valid.files.length,parts:valid.parts.length,fixture_not_actual_archive:true,original_payloads_received:false});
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
 positives.push({name:"generic-durable-envelope-protocol-across-split-UTF8-scalar",whole_identity:file.identity,part_count:2,whole_SHA_recomputed:true,fixture_not_actual_archive:true,actual_GitHub_blob_written:false,actual_native17_data_received:false});
 const bad=memoryState();await rejectAsync("durable-whole-readback-byte-mismatch",()=>preservePart(bad,parts[0],boundary.subarray(0,1048576),async x=>({blob:"2".repeat(40),complete_readback_text:x.complete_storage_text+" " })));need(bad.nextPart===0&&bad.hash===null,"bad durable receipt cannot advance state");
 await rejectAsync("out-of-order-original-durable-part",()=>preservePart(memoryState(),parts[1],boundary.subarray(1048576),sink));
 const incomplete=Object.freeze({fixture:true});sessions.set(incomplete,{closed:false,failed:false,busy:false,nextWindow:0,info:{groups:[{}],parts:[{}]},nextPart:0,nextFile:0,hash:null,offset:0,retained:[]});reject("all-files-completion-before-final-window",()=>finish(incomplete,{}));
 const proofPrefix='{"whole":"',proofSuffix='"}\n',proofText=proofPrefix+"a".repeat(1048576-s.utf8.encode(proofPrefix).length-1)+"€"+proofSuffix,proofRaw=s.utf8.encode(proofText),proofPartsFixture=[],proofRows=[];
 for(let offset=0,i=0;offset<proofRaw.length;i++){const piece=proofRaw.subarray(offset,Math.min(proofRaw.length,offset+1048576)),member="native17-preparation/proof/00/"+String(i).padStart(6,"0"),role="native17-whole-preparation-proof-byte-part",wire=chunks(piece,storedZlib(piece),member,role),encoded=wire.reduce((n,r)=>n+r.value.encoded.length,0);proofPartsFixture.push({index:i,offset,identity:identity(piece),path:"proofs/00/"+String(i).padStart(6,"0")+".bin",stream_member:member,stream_role:role,chunks:wire.length,encoded_characters:encoded});proofRows.push(...wire);offset+=piece.length;}
 proofRows.forEach((r,i)=>{r.line=i+1;});
 const proofFixture={identity:identity(proofRaw),parts:proofPartsFixture,original_received_physical:{st_dev:1,st_ino:1,st_mode:33024,st_nlink:1,st_size:proofRaw.length,st_mtime_ns:0,st_ctime_ns:0}},proofAllowed=new Map(proofPartsFixture.map(p=>[p.stream_member,p.stream_role])),proofPop=binaryPopulation(proofRows,proofAllowed,4194304),proofBoot=bootstrapProofRows(proofRows);
 orderedStreams(proofPop,proofPartsFixture.map(p=>p.stream_member));
 const completeProof=decodeWholeProof(s,proofPop,proofFixture,0,"native17-preparation",true);
 need(proofRaw.length>1048576&&completeProof.text===proofText&&eq(completeProof.value,JSON.parse(proofText))&&proofBoot.encoded===proofPop.encoded&&proofPartsFixture.length===2,"entire oversized generic proof restored across the UTF8 boundary without any widened part limit");
 positives.push({name:"generic-whole-logical-proof-over-one-MiB-with-two-bounded-parts-and-split-UTF8-scalar",whole_identity:proofFixture.identity,part_count:2,part_identities:proofPartsFixture.map(p=>p.identity),complete_UTF8_and_JSON_restored_after_whole_SHA:true,whole_preparation_part_population_verified:true,fixture_not_actual_archive:true,actual_native17_data_received:false});
 const windowProof=clone(proofFixture);delete windowProof.original_received_physical;
 const windowRows=clone(proofRows);for(const p of windowProof.parts){p.stream_member=p.stream_member.replace("native17-preparation/","native17-window/");p.stream_role="native17-whole-window-proof-byte-part";}
 for(const r of windowRows){r.value.original_member=r.value.original_member.replace("native17-preparation/","native17-window/");r.value.role="native17-whole-window-proof-byte-part";}
 const windowAllowed=new Map(windowProof.parts.map(p=>[p.stream_member,p.stream_role])),windowPop=binaryPopulation(windowRows,windowAllowed,4194304),completeWindowProof=decodeWholeProof(s,windowPop,windowProof,0,"native17-window",false);
 need(completeWindowProof.text===proofText,"both exact proof phases reconstruct all unchanged bytes");
 positives.push({name:"generic-whole-current-window-proof-uses-identical-byte-part-validation",whole_identity:windowProof.identity,part_count:2,fixture_not_actual_archive:true,actual_native17_data_received:false});
 const proofMutations=[
 ["missing-proof-tail",v=>{v.parts.pop();}],
 ["reordered-proof-parts",v=>{[v.parts[0],v.parts[1]]=[v.parts[1],v.parts[0]];}],
 ["overlapping-proof-range",v=>{v.parts[1].offset=0;}],
 ["shortened-logical-proof",v=>{v.identity.bytes--;}],
 ["changed-whole-proof-SHA",v=>{v.identity.sha256="0".repeat(64);}],
 ["changed-proof-part-SHA",v=>{v.parts[0].identity.sha256="0".repeat(64);}],
 ["oversized-raw-proof-part",v=>{v.parts[0].identity.bytes=1048577;}],
 ["unknown-logical-proof-field",v=>{v.unknown=true;}],
 ["changed-proof-codec-census",v=>{v.parts[0].encoded_characters+=4;}],
 ["wrong-proof-phase-role",v=>{v.parts[0].stream_role="native17-whole-window-proof-byte-part";}],
 ["oversized-logical-proof-selected-file-bound",v=>{v.identity.bytes=67108865;}]
 ];
 for(const[name,change]of proofMutations){const p=clone(proofFixture);change(p);reject(name,()=>decodeWholeProof(s,proofPop,p,0,"native17-preparation",true));}
 reject("missing-proof-binary-part-stream",()=>binaryPopulation(proofRows.filter(r=>r.value.original_member!==proofPartsFixture[1].stream_member),proofAllowed,4194304));
 const unknownProofRow=clone(proofRows[0]);unknownProofRow.value.original_member="native17-preparation/proof/99/000000";
 reject("unknown-proof-binary-stream",()=>binaryPopulation([...proofRows,unknownProofRow],proofAllowed,4194304));
 const unknownStatus=clone(proofRows[0]);unknownStatus.value.status="COMPLETE_ORIGINAL_BINARY_ZLIB_OTHER";
 reject("unknown-binary-status-before-index-or-inventory-bootstrap",()=>bootstrapProofRows([unknownStatus]));
 return{schema:"heptatorch.native17.actual-failure-reports.generic-host-controls.v1",status:"PASS_GENERIC_COMPLETE_BYTE_RECEIVER_CONTROLS_ONLY",complete_source_admission:admitted,positive_count:positives.length,rejection_count:results.length,complete_positive_fixtures:positives,complete_rejections:results,all_fixtures_not_actual_native17_archive:true,actual_new_archive_received:false,actual_new_report_bytes_received:false,Python_executed:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
}

const RECOVERY_NS="tools/rankn_double_matmul17_window4_recovery_v1";
const RECOVERY_PINS=freeze({
  "tools/rankn_double_matmul17_window4_recovery_v1/receive.py": {
    "bytes": 20937,
    "sha256": "43bfd1eac690c2aa71d1743a7c28f62c2d940db0816d295ef61a557c701782ce"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/derived-window.py": {
    "bytes": 94668,
    "sha256": "5667e2c6ced3a307e3964f793e8d51324b7cbb2c794b2e17606525e668ce4a8d"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/source-contract.json": {
    "bytes": 5274,
    "sha256": "d44ff42bec9a5d4114b2cd429ac4f18e3cd14149aa7a2392f5b61b3766417967"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/derived-window-ledger.json": {
    "bytes": 103422,
    "sha256": "b939ef702594828d71802d898d327e6a1acd757f7df46e5ec1e98cc626af006f"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/original-failure.json": {
    "bytes": 87135,
    "sha256": "157d70fdf412d29ec8833b0799b3a4c359518894ab8ae956f79fdfb1dddf5d52"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/README.md": {
    "bytes": 4268,
    "sha256": "0bf84271987281e5a5be31f0d41e6c73c91716cdbacca85b4963c0fd1f53f8ec"
  },
  "tools/rankn_double_matmul17_window4_recovery_v1/source-manifest.json": {
    "bytes": 2381,
    "sha256": "78968c196a71e8418626ae91b3c44c92b6b8a9ae4b5939724b29cb948a5ff2cc"
  },
  ".github/workflows/hia-native17-window4-recovery.yml": {
    "bytes": 10596,
    "sha256": "174add7f9bd3f748ece9ba152b63dfbfe7568431d9bad04bdb696a8e4b1d0eaf"
  }
});
const recoveryAdmissions=new WeakMap(),recoverySessions=new WeakMap();

function completeOriginalTerminal(s,r,raw){
 keys(raw,["run","jobs","artifacts"],"three complete original terminal resources");
 const parsed={};for(const name of Object.keys(raw)){
  need(typeof raw[name]==="string"&&identity(raw[name]).bytes<=33554432,"whole original metadata "+name);
  parsed[name]=s.json(raw[name]);
 }
 function normal(v,kind){if(kind==="run")return v;const key=kind==="jobs"?"jobs":"artifacts";
  need(Number.isSafeInteger(v.total_count)&&v.total_count===v[key].length&&new Set(v[key].map(x=>x.id)).size===v[key].length,"complete original population "+kind);
  return {...v,[key]:[...v[key]].sort((a,b)=>a.id-b.id)};
 }
 for(const name of Object.keys(parsed))need(eq(normal(parsed[name],name),normal(r.original[name],name)),"all fixed original terminal values unchanged "+name);
 const m=metadata(s,raw,r.contract.original_receiving_head,6);
 need(m.run.id===50358303128&&m.run.run_attempt===1&&m.run.status==="completed"&&m.run.conclusion==="failure"&&m.windows.get(4).id===155408541971,"original failed run and original failed window preserved");
 completeJob(s,m.prepare,"prepare",false);
 for(const n of[0,1,2,3,5])completeJob(s,m.windows.get(n),"windows");
 const bad=m.windows.get(4);
 need(bad.status==="completed"&&bad.conclusion==="failure"&&bad.steps.find(x=>x.number===3)?.conclusion==="failure"&&[4,5,6,7].every(n=>bad.steps.find(x=>x.number===n)?.conclusion==="skipped")&&bad.steps.find(x=>x.number===8)?.conclusion==="failure","actual checkout failure before window4 receiver");
 need(m.artifacts.length===7&&!m.artifacts.some(x=>x.name==="native17-original-report-window-4-50358303128-1")&&eq(m.artifacts.find(x=>x.id===17261616827),r.contract.handoff.complete_metadata),"no original window4 artifact and exact finalized handoff");
 return m;
}

function admitRecoverySources(admitted,input){
 const s=cache.get(admitted);need(s,"entire original source admission from this exact factory");
 keys(input,Object.keys(RECOVERY_PINS),"complete independent recovery source population");
 const sources={};for(const[name,want]of Object.entries(RECOVERY_PINS)){pin(input[name],want,name);sources[name]=input[name];}
 const contract=s.json(sources[RECOVERY_NS+"/source-contract.json"]),manifest=s.json(sources[RECOVERY_NS+"/source-manifest.json"]),ledger=s.json(sources[RECOVERY_NS+"/derived-window-ledger.json"]),evidence=s.json(sources[RECOVERY_NS+"/original-failure.json"]),workflow=s.json(sources[contract.workflow_path]);
 need(contract.schema==="heptatorch.native17.window4.separate-recovery.contract.v1"&&contract.namespace===RECOVERY_NS&&contract.host_namespace==="tools/rankn_double_matmul17_window4_recovery_host_v1"&&contract.window_index===4&&contract.recovery_attempt===1&&eq(contract.original_successful_windows,[0,1,2,3,5]),"one exact separate original window4 profile");
 need(eq(contract.limits,s.contract.limits)&&eq(contract.window_limits,s.contract.window_limits),"all complete original receiver budgets unchanged");
 pin(sources[RECOVERY_NS+"/original-failure.json"],contract.failure_evidence,"complete original failed receiving run");
 pin(sources[RECOVERY_NS+"/derived-window.py"],contract.derived_window,"whole separate derived window");
 pin(sources[RECOVERY_NS+"/derived-window-ledger.json"],contract.derived_ledger,"complete separate window ledger");
 need(eq(contract.original_files,Object.fromEntries(Object.entries(PINS).filter(([name])=>name.startsWith(NS+"/")||name===s.contract.current_workflow))),"all seven complete original production files independently pinned");
 keys(manifest.files,["receive.py","derived-window.py","source-contract.json","derived-window-ledger.json","original-failure.json","README.md"],"all six own sources");
 for(const[name,want]of Object.entries(manifest.files))pin(sources[RECOVERY_NS+"/"+name],want,"whole manifest "+name);
 const derivation=wholeDerivation(ledger,s.sources[NS+"/receive.py"],sources[RECOVERY_NS+"/derived-window.py"]);
 need(ledger.edits.length===2&&functionBody(sources[RECOVERY_NS+"/derived-window.py"],"receive_window")===functionBody(s.sources[NS+"/receive.py"],"receive_window").replace("PASS_COMPLETE_SAME_RUN_HANDOFF_CUSTODY","PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY"),"whole original window differs only in truthful original-run custody label");
 need(workflow.permissions.contents==="read"&&workflow.permissions.actions==="read"&&eq(Object.keys(workflow.jobs),["recover_window4"])&&workflow.jobs.recover_window4.steps.length===7&&workflow.jobs.recover_window4["timeout-minutes"]===30&&!workflow.jobs.recover_window4.strategy&&!workflow.jobs.recover_window4.needs,"one independent bounded recovery workflow");
 const original=Object.fromEntries(Object.entries(evidence.complete_official).map(([k,v])=>[k,s.json(v)]));
 const r={s,admitted,sources,contract,manifest,ledger,evidence,workflow,original,derivation};
 const om=completeOriginalTerminal(s,r,evidence.complete_official);
 need(evidence.original_receiver_skipped===true&&evidence.original_run_failure_preserved===true&&evidence.original_application_case15_expected7_actual9_unchanged===true,"entire original failure evidence scope preserved");
 need(eq(evidence.complete_preparation_summary.index_identity,contract.index)&&eq(evidence.complete_preparation_finalized_handoff.official_artifact,contract.handoff.complete_metadata),"same fixed successful preparation index and handoff");
 const result=freeze({schema:"heptatorch.native17.window4.recovery-host-source-admission.v1",status:"PASS_COMPLETE_SEPARATE_WINDOW4_SOURCE_BINDINGS_ONLY",complete_original_source_admission:admitted,complete_recovery_source_pins:RECOVERY_PINS,complete_derived_window_inverses:derivation,complete_original_terminal_metadata:om.raw_identities,complete_original_failed_job:om.windows.get(4),separate_actual_recovery_run:null,actual_window4_received:false,original_failure_reclassified:false,Python_executed:false,native_executed:false,public_qualification:"HOLD"});
 recoveryAdmissions.set(result,r);return result;
}

function recoveryMetadata(r,raw,expectedRun,expectedHead){
 keys(raw,["run","jobs","artifacts"],"all three complete separate-run official resources");
 integer(expectedRun,1,Number.MAX_SAFE_INTEGER,"explicit separate actual recovery run");
 need(expectedRun!==50358303128&&expectedRun!==r.s.contract.run_id&&typeof expectedHead==="string"&&/^[0-9a-f]{40}$/.test(expectedHead),"different truthful recovery origin");
 for(const value of Object.values(raw))need(typeof value==="string"&&identity(value).bytes<=33554432,"bounded complete separate official metadata");
 const run=r.s.json(raw.run),jobs=r.s.json(raw.jobs),arts=r.s.json(raw.artifacts);
 need(run.id===expectedRun&&run.head_sha===expectedHead&&run.repository.full_name===r.contract.repository&&run.path===r.contract.workflow_path&&run.head_branch==="hia/continuation-20261215"&&run.run_attempt===1&&["push","workflow_dispatch"].includes(run.event)&&run.status==="completed"&&run.conclusion==="success","one actual completed successful independent recovery; original failure is not rewritten");
 need(jobs.total_count===1&&jobs.jobs.length===1&&jobs.jobs[0].name===r.workflow.jobs.recover_window4.name,"entire one-job recovery census");
 const job=jobs.jobs[0];need(job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1,"same truthful separate job origin");
 integer(job.id,1,Number.MAX_SAFE_INTEGER,"actual separate recovery job");
 completeJob({workflow:r.workflow},job,"recover_window4");
 need(arts.total_count===1&&arts.artifacts.length===1,"one complete retained recovery artifact");
 const artifact=arts.artifacts[0],origin=artifact.workflow_run;
 need(artifact.name==="native17-recovered-original-window4-"+run.id+"-1"&&origin.id===run.id&&origin.head_sha===run.head_sha&&origin.head_branch===run.head_branch&&artifact.expired===false&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"one exact separate retained artifact origin");
 integer(artifact.id,1,Number.MAX_SAFE_INTEGER,"actual recovery artifact ID");integer(artifact.size_in_bytes,1,2147483648,"original full artifact bound");
 return{run,jobs:jobs.jobs,job,artifacts:arts.artifacts,artifact,raw_identities:Object.fromEntries(Object.entries(raw).map(([n,v])=>[n,identity(v)]))};
}

function recoveryExecution(s,r,rows,m,phase){
 const status=phase==="check"?"PASS_COMPLETE_SEPARATE_NATIVE17_WINDOW4_RECOVERY_SOURCES_ONLY":"PASS_SEPARATE_NATIVE17_WINDOW4_RECOVERY_ONLY";
 const v=one(rows,status,x=>x.phase===phase);
 need(v.schema==="heptatorch.native17.window4.separate-recovery.execution.v1"&&v.current_run===m.run.id&&v.current_attempt===1&&v.current_head===m.run.head_sha&&v.original_receiving_run===50358303128&&v.original_receiving_attempt===1&&v.original_receiving_conclusion==="failure"&&v.original_failed_job===155408541971&&v.window_index===4&&!v.failure,"truthful separate execution with complete original failed origin");
 noExecution(v,"separate execution");
 for(const k of["original_preparation_reexecuted","successful_windows_reexecuted","original_application_reexecuted","archived_code_executed","original_failure_reclassified"])need(v[k]===false,"unchanged recovery scope "+k);
 fact(v.source_proof,67108864,"whole separate source-proof identity");
 if(phase==="window"){
  need(v.original_terminal_metadata_stable===true,"complete original metadata checked before and after recovery");
  keys(v.complete_original_terminal_identities,["run","jobs","artifacts"],"all original terminal resources through actual recovery");
  for(const[name,row]of Object.entries(v.complete_original_terminal_identities)){
   keys(row,["before","after"],"both full original metadata bytes "+name);
   fact(row.before,33554432,"complete before metadata "+name);fact(row.after,33554432,"complete after metadata "+name);
  }
 }
 return v;
}

function validateRecoverySourceProof(st,r,proof,text,execution){
 const s=st.s;
 need(proof.schema==="heptatorch.native17.window4.separate-recovery.source-proof.v1"&&proof.status==="PASS_COMPLETE_SEPARATE_NATIVE17_WINDOW4_RECOVERY_SOURCES_ONLY","complete new source proof schema");
 for(const[field,name]of Object.entries({source_contract:"source-contract.json",source_manifest:"source-manifest.json",current_receiver:"receive.py",derived_window:"derived-window.py",derived_ledger:"derived-window-ledger.json",failure_evidence:"original-failure.json"}))need(eq(proof[field],identity(r.sources[RECOVERY_NS+"/"+name])),"complete recovery source field "+field);
 pin(text,execution.source_proof,"whole executed source proof");
 validateSourceProof(s,proof.complete_original_source_proof);
 fact(proof.complete_original_source_proof_identity,67108864,"complete preserved original source-proof identity");
 need(eq(proof.whole_source_forward_and_both_inverses,r.derivation)&&eq(proof.changed_complete_definitions,["handoff_artifact","receive_window"]),"whole exact source inverses and changed definitions");
 const originalCount=[...s.sources[NS+"/receive.py"].matchAll(/^(?:def|class) [A-Za-z0-9_]+[(:]/gm)].length;
 need(proof.original_full_definition_count===originalCount,"all original complete definitions");
 need(proof.original_receiving_run===50358303128&&proof.original_receiving_attempt===1&&proof.original_receiving_conclusion==="failure"&&proof.original_failed_job===155408541971&&proof.fixed_window_index===4&&eq(proof.fixed_original_handoff,r.contract.handoff)&&eq(proof.fixed_complete_index,r.contract.index),"exact original failed origin, finalized handoff and index");
 for(const k of["source_module_paths_truthful","original_source_gate_executed_unchanged","original_limits_unchanged"])need(proof[k]===true,"complete source predicate "+k);
 noExecution(proof,"recovery source proof");
 for(const k of["actual_archive_received_by_source_checks","original_preparation_reexecuted","successful_windows_reexecuted","archived_code_executed","compiler_executed","original_failure_reclassified"])need(proof[k]===false,"original read-only source predicate "+k);
 const originalRows=proof.complete_original_source_proof.complete_source_identities,all=proof.complete_source_identities;
 need(Object.keys(all).length===Object.keys(originalRows).length+8,"all55 original plus8 recovery physical inputs");
 for(const[path,row]of Object.entries(originalRows))need(eq(all[path],row),"whole unchanged original physical source "+path);
 const seen=new Set();
 for(const[path,row]of Object.entries(all)){if(originalRows[path])continue;
  need(typeof path==="string"&&path.startsWith("/")&&!path.split("/").some(x=>x==="."||x==="..")&&path.endsWith("/"+row.relative)&&RECOVERY_PINS[row.relative]&&!seen.has(row.relative),"one exact new physical source");
  need(row.role===(row.relative===r.contract.workflow_path?"recovery-workflow":"recovery")&&eq(row.identity,RECOVERY_PINS[row.relative]),"all complete new physical identities");
  physical(row.physical,row.identity.bytes,"whole new source physical fields");seen.add(row.relative);
 }
 need(eq([...seen].sort(),Object.keys(RECOVERY_PINS).sort()),"all and only eight complete independent inputs");
}

function receivePreparationWithRecovery(recoveryAdmitted,args){
 const r=recoveryAdmissions.get(recoveryAdmitted);need(r,"exact independent recovery sources admitted");
 completeOriginalTerminal(r.s,r,args.complete_official);
 need(args.expected_head===r.contract.original_receiving_head,"exact failed original receiving head");
 const prepared=receivePreparation(r.admitted,args);
 need(eq(prepared.report.complete_index,r.contract.index)&&eq(prepared.report.complete_handoff,r.contract.handoff.complete_metadata)&&prepared.report.complete_window_count===6&&prepared.report.complete_original_file_count===235&&prepared.report.complete_part_count===317,"same actual prepared whole index and fixed window population");
 recoverySessions.set(prepared.session,{r,recoveryAdmitted,received:false,metadata:null,report:null});
 return prepared;
}
async function receiveRecoveryWindow(handle,args){
 const rt=recoverySessions.get(handle);need(rt&&!rt.received,"one independent recovery admitted for window4");const r=rt.r;
 const st=sessions.get(handle);need(st&&!st.closed&&!st.failed&&!st.busy,"one open sequential receiving session");need(typeof args.persist_part==="function","actual durable per-part writer/readback callback");
 st.busy=true;
 try{
 const{s,index,info}=st,n=st.nextWindow;need(n===4&&n<info.groups.length&&(args.window_index===undefined||args.window_index===n),"only the missing fourth index in original global order");
 const originalMetadata=completeOriginalTerminal(s,r,args.complete_original_official);
 const m=recoveryMetadata(r,args.complete_official,args.expected_recovery_run,args.expected_recovery_head);
 const currentJob=m.job,job=completeJob({workflow:r.workflow},currentJob,"recover_window4");need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=16777216,"complete bounded original window job log");
 const rows=s.transport.records(args.complete_job_log),check=recoveryExecution(s,r,rows,m,"check"),execution=recoveryExecution(s,r,rows,m,"window"),result=one(rows,"PASS_COMPLETE_NATIVE17_REPORT_WINDOW_ONLY",v=>v.phase===undefined);
 need(plainRows(rows).length===3&&eq(execution.complete_window,result)&&result.group_index===n&&eq(result.complete_index,st.report.complete_index)&&result.complete_parts===info.groups[n].parts.length&&result.original_container_downloaded_by_window===false&&result.handoff_artifact_id===st.artifact.id&&result.all_original_window_bytes_transferred===true&&result.native_executed===false&&result.Torch_executed===false&&result.all_windows_complete_inferred===false&&result.public_qualification==="HOLD","entire actual complete window execution");
 const currentProofNames=["complete-handoff-ZIP-readback.json","complete-handoff-official-custody.json","source-admission/source-proof.json"],inventoryName="native17-window/complete-window-inventory.json";
 const bootstrap=bootstrapProofRows(rows),inventoryFirst=bootstrap.rows.find(r=>r.value.original_member===inventoryName);
 need(inventoryFirst,"one complete current window inventory stream");
 const inventoryDecoded=decode(s,bootstrap,inventoryName,"native17-whole-window-proof",inventoryFirst.value.complete_identity),inventoryRaw=s.utf8.decode(inventoryDecoded.bytes),inventory=s.json(inventoryRaw);
 keys(inventory.complete_transport_proofs,currentProofNames,"all three entire current window proofs");
 const names=["native17-window/index.json",...info.groups[n].parts.map(i=>info.parts[i].stream_member)],allowed=new Map(names.map(p=>[p,p==="native17-window/index.json"?"native17-complete-window-index":"native17-original-file-byte-window"]));
 let completeRaw=st.report.complete_index.bytes+identity(inventoryRaw).bytes+info.groups[n].parts.reduce((sum,i)=>sum+info.parts[i].identity.bytes,0);
 for(let i=0;i<currentProofNames.length;i++){const row=inventory.complete_transport_proofs[currentProofNames[i]];proofParts(s,row,i,"native17-window",false);completeRaw+=row.identity.bytes;for(const part of row.parts){need(!allowed.has(part.stream_member),"one exact current proof part stream");names.push(part.stream_member);allowed.set(part.stream_member,part.stream_role);}}
 names.push(inventoryName);allowed.set(inventoryName,"native17-whole-window-proof");
 need(names.length<=384&&completeRaw<=201326592,"complete current stream population and raw bytes within original whole bounds");
 const pop=binaryPopulation(rows,allowed,4194304);orderedStreams(pop,names);
 need(pop.encoded===result.complete_encoded_characters&&pop.encoded===bootstrap.encoded&&result.complete_streams===names.length,"every complete encoded byte and stream in the exact window");
 const indexDecoded=decode(s,pop,names[0],allowed.get(names[0]),st.report.complete_index);need(s.utf8.decode(indexDecoded.bytes)===st.indexRaw,"entire original immutable index bytes identical in every window");
 const expectedInventory={schema:"heptatorch.native17.actual-failure-reports.window-inventory.v2",status:"COMPLETE_ORIGINAL_NATIVE17_FILE_WINDOW",group_index:n,fixed_original_run:s.contract.run_id,fixed_original_job:s.contract.job_id,fixed_original_head:s.contract.run_head,fixed_original_artifact:s.contract.artifact_id,fixed_original_ZIP:s.contract.zip,complete_index:st.report.complete_index,complete_handoff:{bytes:st.artifact.size_in_bytes,sha256:st.artifact.digest.slice(7)},handoff_artifact_id:st.artifact.id,complete_part_indexes:info.groups[n].parts,complete_parts:info.groups[n].parts.map(i=>info.parts[i]),complete_transport_proofs:inventory.complete_transport_proofs,original_container_downloaded_by_window:false,original_qualifier_reexecuted:false,native_executed:false,Torch_executed:false,public_qualification:"HOLD"};
 need(eq(inventory,expectedInventory),"entire fixed window inventory without unknown fields");
 const proofTexts={},proofs={},payloads={[names[0]]:indexDecoded.proof,[inventoryName]:inventoryDecoded.proof};
 for(let i=0;i<currentProofNames.length;i++){const p=currentProofNames[i],row=inventory.complete_transport_proofs[p],got=decodeWholeProof(s,pop,row,i,"native17-window",false);proofTexts[p]=got.text;proofs[p]=got.value;Object.assign(payloads,got.complete_payload_receipts);}
 const rawTotal=validateZip(proofs["complete-handoff-ZIP-readback.json"],expectedInventory.complete_handoff,info.members,1048576);need(rawTotal===info.raw_bytes&&rawTotal<=201326592,"whole immutable handoff including every nonselected part");
 const custody=proofs["complete-handoff-official-custody.json"];need(custody.status==="PASS_COMPLETE_ORIGINAL_RUN_HANDOFF_CUSTODY"&&custody.every_original_record_unchanged===true&&eq(custody.before,custody.after)&&eq(custody.before,st.artifact)&&eq(custody.complete_index,st.report.complete_index)&&custody.original_container_downloaded_by_window===false&&originalMetadata.artifacts.some(a=>eq(a,st.artifact)),"entire failed-original-run handoff metadata unchanged");
 validateRecoverySourceProof(st,r,proofs["source-admission/source-proof.json"],proofTexts["source-admission/source-proof.json"],execution);
 const artifactName="native17-recovered-original-window4-"+m.run.id+"-"+m.run.run_attempt,artifacts=m.artifacts.filter(a=>a.name===artifactName);need(artifacts.length===1,"entire completed window retained artifact");
 const stored=[];let partEncoded=0;for(const i of info.groups[n].parts){const part=info.parts[i],got=decode(s,pop,part.stream_member,part.stream_role,part.identity,false),count=got.chunks.reduce((sum,r)=>sum+r.value.encoded.length,0);
 need(got.chunks.length===part.chunks&&count===part.encoded_characters,"exact complete original prepared encoding");partEncoded+=count;stored.push(await preservePart(st,part,got.bytes,args.persist_part));payloads[part.stream_member]=got.proof;}
 need(partEncoded===info.groups[n].encoded_characters,"all original part encoding in this entire window");
 const report=freeze({schema:"heptatorch.native17.window4.separate-recovery.host-window.v1",original_receiving_run:50358303128,original_receiving_conclusion:"failure",original_failed_job:155408541971,original_failed_job_preserved:originalMetadata.windows.get(4),complete_original_terminal_metadata:originalMetadata.raw_identities,complete_source_check:check,complete_recovery_execution:execution,status:"PASS_COMPLETE_DURABLE_ORIGINAL_BYTE_WINDOW_ONLY",current_run:m.run.id,current_job:currentJob.id,current_head:m.run.head_sha,window_index:n,complete_job:job,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),complete_index:st.report.complete_index,complete_handoff:st.artifact,complete_retained_window_artifact:artifacts[0],complete_inventory:identity(inventoryRaw),complete_payload_receipts:payloads,complete_durable_parts:stored,complete_original_files_so_far:st.nextFile,complete_original_parts_so_far:st.nextPart,complete_encoded_characters:pop.encoded,original_container_downloaded_by_window:false,archived_code_executed:false,native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,all_windows_complete_inferred:false,public_qualification:"HOLD"});
 rt.received=true;rt.metadata=m;rt.report=report;
 st.windowReceipts.push(report);st.nextWindow++;st.busy=false;
 return{report,complete_window_proof_texts:{"complete-window-inventory.json":inventoryRaw,...proofTexts}};
 }catch(error){st.busy=false;st.failed=true;throw error;}
}

function finishWithRecovery(handle,args){
 const rt=recoverySessions.get(handle);need(rt&&rt.received&&rt.metadata&&rt.report,"actual separate window4 completed");const r=rt.r;
 const st=sessions.get(handle);need(st&&!st.closed&&!st.failed&&!st.busy,"one live complete receiving session");
 need(st.nextWindow===st.info.groups.length&&st.nextPart===st.info.parts.length&&st.nextFile===st.info.files.length&&st.hash===null&&st.offset===0&&st.retained.length===0,"every original file and window through final whole SHA and EOF");
 const m=completeOriginalTerminal(st.s,r,args.complete_original_official),recovery=recoveryMetadata(r,args.complete_recovery_official,args.expected_recovery_run,args.expected_recovery_head);
 need(m.run.id===handle.current_run&&m.run.status==="completed"&&st.info.groups.length===6&&eq(recovery.run,rt.metadata.run)&&eq(recovery.jobs,rt.metadata.jobs)&&eq(recovery.artifacts,rt.metadata.artifacts),"both complete terminal origins unchanged");
 need(st.windowReceipts.length===6&&st.windowReceipts[4]===rt.report,"one actual separate fourth window in the same complete byte sequence");
 for(const i of[0,1,2,3,5])need(st.windowReceipts[i].current_run===m.run.id&&st.windowReceipts[i].current_job===m.windows.get(i).id&&st.windowReceipts[i].current_head===m.run.head_sha,"five actual successful original windows retained");
 const preparation=completeJob(st.s,m.prepare,"prepare",false);for(const i of[0,1,2,3,5])completeJob(st.s,m.windows.get(i),"windows");
 const recoveryJob=completeJob({workflow:r.workflow},recovery.job,"recover_window4");
 need(!st.retried&&m.run.conclusion==="failure"&&m.windows.get(4).conclusion==="failure"&&recovery.run.conclusion==="success","original failed receiving run remains failed; distinct recovery is independently successful");
 const base="native17-complete-report-windows-"+m.run.id+"-"+m.run.run_attempt,diagnostic="native17-window-preparation-diagnostics-"+m.run.id+"-"+m.run.run_attempt,windowNames=[0,1,2,3,5].map(i=>"native17-original-report-window-"+i+"-"+m.run.id+"-"+m.run.run_attempt),allowed=new Set([base,base+"-retry",diagnostic,...windowNames]);
 need(m.artifacts.every(a=>allowed.has(a.name))&&m.artifacts.some(a=>eq(a,st.artifact))&&m.artifacts.filter(a=>a.name===diagnostic).length===1&&windowNames.every(n=>m.artifacts.filter(a=>a.name===n).length===1),"complete final original receiving artifact census");
 if(!st.retried)need(!m.artifacts.some(a=>a.name===base+"-retry"),"no unused retry artifact");
 const analysis=originalReportChecks(st),report=freeze({schema:"heptatorch.native17.window4.separate-recovery.complete-host-receipt.v1",complete_original_failed_run:m.run,complete_original_failed_job:m.windows.get(4),complete_original_failed_job_log:r.evidence.complete_failed_job_log,complete_separate_recovery_run:recovery.run,complete_separate_recovery_job:recoveryJob,complete_separate_recovery_artifact:recovery.artifact,complete_separate_recovery_official_metadata:recovery.raw_identities,original_failed_job_replaced_or_reclassified:false,original_successful_windows_reexecuted:false,original_preparation_reexecuted:false,status:"PASS_ALL_COMPLETE_ORIGINAL_FAILURE_FILES_TRANSPORT_ONLY",current_run:m.run.id,current_head:m.run.head_sha,current_run_conclusion:m.run.conclusion,fixed_original_run:st.s.contract.run_id,fixed_original_job:st.s.contract.job_id,fixed_original_head:st.s.contract.run_head,fixed_original_artifact:st.s.contract.artifact_id,fixed_original_ZIP:st.s.contract.zip,
 complete_final_official_metadata:m.raw_identities,complete_preparation:st.report,complete_windows:st.windowReceipts,complete_original_index:st.indexRaw,complete_original_files:st.fileReceipts,complete_original_parts:st.partReceipts,complete_original_file_count:st.info.files.length,complete_original_bytes:st.index.complete_original_bytes,complete_part_count:st.info.parts.length,complete_window_count:st.info.groups.length,actual_total_jobs:8,actual_original_job_count:7,actual_recovery_job_count:1,
 complete_received_encoded_characters:st.report.complete_preparation_encoded_characters+st.windowReceipts.reduce((n,r)=>n+r.complete_encoded_characters,0),all_original_selected_file_bytes_received_and_durably_stored:true,all_original_whole_file_SHA256_recomputed_on_host:true,all_original_file_ranges_received_once_in_global_order:true,original_manifest_received_in_full:true,original_final_application_report_received_in_full:true,original_native_and_reference_reports_received_in_full:true,complete_transport_checks:analysis,large_reports_projected_or_truncated:false,
 large_JSON_syntax_checked_in_read_only_Actions:true,whole_original_native_archive_received_in_Actions:true,whole_original_native_archive_received_in_host:false,original_unselected_payloads_received_in_host:false,original_container_downloads:1,original_complete_XZ_TAR_scans:1,original_native_reexecuted:false,original_Torch_reexecuted:false,original_qualifier_reexecuted:false,archived_code_executed:false,original_failure_reclassified:false,full_pytorch_rewrite_complete:false,public_qualification:"HOLD"});
 st.closed=true;st.small={};st.indexRaw="";recoverySessions.delete(handle);return report;
}


function inspectOriginalFailure(recoveryAdmitted,args){
 const r=recoveryAdmissions.get(recoveryAdmitted);need(r,"complete source-bound recovery capability");
 const m=completeOriginalTerminal(r.s,r,args.complete_original_official);
 return freeze({schema:"heptatorch.native17.window4.original-failure-inspection.v1",status:"PASS_FIXED_ORIGINAL_FAILURE_ONLY_RECOVERY_PENDING",complete_original_run:m.run,complete_original_failed_job:m.windows.get(4),complete_successful_window_jobs:[0,1,2,3,5].map(n=>m.windows.get(n)),complete_original_artifacts:m.artifacts,complete_original_metadata_identities:m.raw_identities,failed_receiver_skipped:true,original_window4_artifact_present:false,new_recovery_received:false,original_failure_reclassified:false,public_qualification:"HOLD"});
}

function inspectRecoveryOrigin(recoveryAdmitted,args){
 const r=recoveryAdmissions.get(recoveryAdmitted);need(r,"complete source-bound recovery capability");
 const m=recoveryMetadata(r,args.complete_recovery_official,args.expected_recovery_run,args.expected_recovery_head);
 return freeze({schema:"heptatorch.native17.window4.separate-origin-inspection.v1",status:"PASS_SEPARATE_TERMINAL_METADATA_ONLY_PAYLOAD_PENDING",complete_actual_run:m.run,complete_actual_job:m.job,complete_actual_artifact:m.artifact,complete_metadata_identities:m.raw_identities,actual_payload_received:false,original_failure_reclassified:false,public_qualification:"HOLD"});
}

async function receiveAllWithRecovery(recoveryAdmitted,args){
 const r=recoveryAdmissions.get(recoveryAdmitted);need(r,"complete independent recovery source admission");
 need(typeof args.load_window==="function"&&typeof args.load_recovery_window==="function"&&typeof args.persist_part==="function"&&typeof args.final_metadata==="function","explicit complete two-origin loaders and durable writer");
 const initial=await args.final_metadata();
 completeOriginalTerminal(r.s,r,initial.complete_original_official);
 recoveryMetadata(r,initial.complete_recovery_official,args.expected_recovery_run,args.expected_recovery_head);
 const prepared=receivePreparationWithRecovery(recoveryAdmitted,args.preparation);
 if(args.on_preparation)await args.on_preparation(prepared);
 for(let n=0;n<prepared.report.complete_window_count;n++){
  let received;
  if(n===4){
   const input=await args.load_recovery_window();
   received=await receiveRecoveryWindow(prepared.session,{...input,window_index:4,
    expected_recovery_run:args.expected_recovery_run,expected_recovery_head:args.expected_recovery_head,persist_part:args.persist_part});
  }else{
   const input=await args.load_window(n);
   completeOriginalTerminal(r.s,r,input.complete_official);
   received=await receiveWindow(prepared.session,{...input,window_index:n,persist_part:args.persist_part});
  }
  if(args.on_window)await args.on_window(received);
 }
 const final=await args.final_metadata();
 return finishWithRecovery(prepared.session,{...final,
  expected_recovery_run:args.expected_recovery_run,expected_recovery_head:args.expected_recovery_head});
}

return Object.freeze({admitSources,receivePreparation,receiveWindow,finish,receiveAll,controls,admitRecoverySources,inspectOriginalFailure,inspectRecoveryOrigin,receivePreparationWithRecovery,receiveRecoveryWindow,finishWithRecovery,receiveAllWithRecovery});
}
