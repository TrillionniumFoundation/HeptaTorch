function createRetained3215ReportsRelayHost(identity) {
"use strict";
const PINS={
  ".github/workflows/hia-rankn-retain3215-reports-relay.yml": {
    "bytes": 10389,
    "sha256": "5b8227c2f59b101c67c72026406df2c9807c033ee8bcb25b87945e20912f079a"
  },
  "tools/complete_original_job_logs_host_v1/strict-json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "tools/complete_original_job_logs_host_v1/utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "tools/current_f32_small_reduce_failure_recovery_v1/receive.py": {
    "bytes": 70540,
    "sha256": "090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"
  },
  "tools/explicit2492_short32_failure_host_v1/transport.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/rankn_retain3215_reports_relay_v1/README.md": {
    "bytes": 6178,
    "sha256": "13f0e6ea286d3a6a7ee81d0af5875c838e041264d46573c53c71fc021d3b9f4b"
  },
  "tools/rankn_retain3215_reports_relay_v1/actual-success.json": {
    "bytes": 311517,
    "sha256": "249009c5856b3249ef67aeb4283c386f0c55c293e33299eaa1460e9104cb9700"
  },
  "tools/rankn_retain3215_reports_relay_v1/receive.py": {
    "bytes": 38564,
    "sha256": "86d177c8456ecdb1c89b3fd5a5ecbcb5b64d88f31f686aa94c08813e52ef5dd6"
  },
  "tools/rankn_retain3215_reports_relay_v1/source-construction.json": {
    "bytes": 46054,
    "sha256": "511d52b391488f3b735520677e0f56871d4dadb061e47902c2d842130175896c"
  },
  "tools/rankn_retain3215_reports_relay_v1/source-contract.json": {
    "bytes": 70351,
    "sha256": "a7536ca6994c7f34589e21a5be42adff17cbf15abd0211bb6a0d108dc33b22aa"
  },
  "tools/rankn_retain3215_reports_relay_v1/source-lock.json": {
    "bytes": 1435,
    "sha256": "cd7fadfa1f330099873901746ecfd2424fa353faf43f88c2209eaf0ed477c9fc"
  },
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/whole_payload_host_v2/streaming-sha256.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  }
};

for(const value of Object.values(PINS))Object.freeze(value);
Object.freeze(PINS);
const NS="tools/rankn_retain3215_reports_relay_v1";
const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
const CHUNK_KEYS=["status",...CODEC_FIELDS].sort();
const cache=new WeakMap();
function need(value,why){if(!value)throw Error("retained3215 complete report host: "+why);}
function canon(value){
 if(Array.isArray(value))return "["+value.map(canon).join(",")+"]";
 if(value!==null&&typeof value==="object")return "{"+Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+canon(value[k])).join(",")+"}";
 return JSON.stringify(value);
}
function eq(a,b){return canon(a)===canon(b);}
function pin(raw,want,name){need(typeof raw==="string"||raw instanceof Uint8Array,"whole input "+name);const got=identity(raw);need(eq(got,want),"whole identity "+name);return got;}
function fact(value,max,name){need(value&&Object.keys(value).sort().join(",")==="bytes,sha256"&&Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=max&&typeof value.sha256==="string"&&/^[0-9a-f]{64}$/.test(value.sha256),"complete bounded identity "+name);}
function one(rows,status){const values=rows.filter(r=>r.value.status===status);need(values.length===1,"one complete "+status);return values[0].value;}
function paths(c){
 const out=c.required_members.map(n=>({member:"original-tar/"+n,role:"retained3215-original-tar-whole-file",origin:"original-tar",original_member:n}));
 for(const n of c.zip_members)if(n!=="bundle/native-evidence.tar")out.push({member:"original-zip/"+n,role:"retained3215-original-zip-whole-file",origin:"original-zip",original_member:n});
 const names=["complete-ZIP-readback.json","complete-TAR-readback.json","complete-official-custody.json","complete-original-report-bindings.json","source-admission/source-proof.json"];
 for(const moment of["before","after"])for(const kind of["run","jobs","artifacts"])names.push("official/"+moment+"/"+kind+".json");
 for(const n of names)out.push({member:"current-proof/"+n,role:"retained3215-complete-transport-proof",origin:"receiver-proof",original_member:n});
 out.push({member:"current-proof/complete-export-inventory.json",role:"retained3215-complete-transport-proof",origin:"receiver-proof",original_member:"complete-export-inventory.json"});
 need(out.length===139&&new Set(out.map(x=>x.member)).size===139,"complete139 expected stream names");
 return out;
}
function admitSources(input){
 need(input&&typeof input==="object"&&!Array.isArray(input),"complete source text map");
 need(eq(Object.keys(input).sort(),Object.keys(PINS).sort()),"all and only fixed complete source inputs");
 const sources={};for(const[n,p]of Object.entries(PINS)){need(typeof input[n]==="string","whole source text "+n);pin(input[n],p,n);sources[n]=input[n];}
 const parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])();
 const json=raw=>parse(raw).value;
 const deps=json(sources["tools/whole_payload_host_v2/dependencies.json"]);
 const codec=new Function(deps.codec.source)();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
 const c=json(sources[NS+"/source-contract.json"]),lock=json(sources[NS+"/source-lock.json"]),construction=json(sources[NS+"/source-construction.json"]),actual=json(sources[NS+"/actual-success.json"]);
 const workflow=json(sources[c.current_workflow]);
 need(c.schema==="heptatorch.rankn-retain3215.complete-original-reports-relay.contract.v1"&&c.run_id===50256496535&&c.job_id===155004256024&&c.artifact_id===17211283495&&c.run_head==="e735690da0ecac9e6862a0dbcd24f84a8d427803","exact original native success profile");
 need(c.zip.bytes===95648683&&c.zip.sha256==="0196321afbce38197a6e95188683e7b9d4e5c6480920892afaf93350e5135ce1"&&c.tar.bytes===567633920&&c.tar.sha256==="e0ff640c34245ad5f13a2f91d13b96c28a027f082736cf09a0f6e9a1a6bb61dd","entire fixed original ZIP and TAR identities");
 need(c.required_members.length===117&&new Set(c.required_members).size===117&&Object.keys(c.source_pins).length===248&&c.zip_members.length===11,"entire original finite file/source populations");
 need(c.limits.chunk_characters===16384&&c.limits.maximum_encoded_characters===16777216&&c.limits.maximum_member_bytes===16777216&&c.public_qualification==="HOLD","original16KiB chunks and entire16MiB encoded bound");
 for(const[n,p]of Object.entries(lock.files))pin(sources[n],p,"source lock "+n);
 const assembled=construction.complete_header+construction.complete_bootstrap_order.map(x=>x.complete_source+"\n").join("")+construction.complete_new_literal;
 need(assembled===sources[NS+"/receive.py"],"complete original bootstrap plus whole new receiver construction");
 need(eq(construction.complete_original_module_pins,Object.fromEntries(["tools/current_f32_small_reduce_failure_recovery_v1/receive.py","tools/explicit2492_short32_failure_recovery_v1/recover.py"].map(n=>[n,identity(sources[n])]))),"two complete original imported modules unchanged");
 need(actual.run===c.run_id&&actual.job===c.job_id&&actual.head===c.run_head&&actual.artifact.id===c.artifact_id&&actual.all8_phase_whole_report_payloads_received===false,"the prior log capture never claims the report bodies");
 need(workflow.jobs.relay.steps.length===6&&workflow.jobs.relay["timeout-minutes"]===30&&eq(workflow.permissions,{contents:"read",actions:"read"}),"whole finite read-only workflow");
 const wfPins={...lock.files,[NS+"/source-lock.json"]:identity(sources[NS+"/source-lock.json"])};
 for(const n of Object.keys(wfPins))need(workflow.jobs.relay.steps[1].run.includes(JSON.stringify(n)+":")&&workflow.jobs.relay.steps[1].run.includes(wfPins[n].sha256),"whole literal workflow pin "+n);
 need(workflow.jobs.relay.steps[1].run.includes(identity(sources[NS+"/source-lock.json"]).sha256)&&workflow.jobs.relay.steps[2].run.includes(identity(sources[NS+"/source-lock.json"]).sha256),"same exact lock in source-only and receive commands");
 const admitted=Object.freeze({schema:"heptatorch.rankn-retain3215.reports-relay.host-source-admission.v1",status:"PASS_ALL_COMPLETE_RETAINED3215_REPORT_RELAY_SOURCES_ONLY",complete_source_count:Object.keys(PINS).length,complete_sources:PINS,actual_report_payload_received:false,Python_executed:false,native_executed:false});
 cache.set(admitted,{sources,c,lock,workflow,construction,actual,transport,utf8,json,parse,wfPins,expected:paths(c)});return admitted;
}
function officialOriginal(c,resources){
 const run=resources.run,jobs=resources.jobs,artifacts=resources.artifacts;
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.repository.full_name===c.repository&&run.head_repository.full_name===c.repository&&run.workflow_id===c.workflow_id&&run.run_attempt===1&&run.event==="push"&&run.head_branch===c.branch&&run.path===c.original_workflow&&run.status==="completed"&&run.conclusion==="success","complete fixed original successful run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"one complete original job");const j=jobs.jobs[0];
 need(j.id===c.job_id&&j.run_id===c.run_id&&j.head_sha===c.run_head&&j.run_attempt===1&&j.name==="native"&&j.status==="completed"&&j.conclusion==="success"&&j.steps.length===19,"complete original native job");
 for(let i=0;i<19;i++)for(const[k,v]of Object.entries(c.expected_steps[i]))need(eq(j.steps[i][k],v),"entire original noncontiguous step "+i+" "+k);
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"one complete original artifact");const a=artifacts.artifacts[0];
 need(a.id===c.artifact_id&&a.name===c.artifact_name&&a.size_in_bytes===c.zip.bytes&&a.digest==="sha256:"+c.zip.sha256&&a.expired===false&&a.workflow_run.id===c.run_id&&a.workflow_run.head_sha===c.run_head&&a.workflow_run.head_branch===c.branch,"whole exact original artifact");
 return {run,jobs,artifacts};
}
function metadata(s,raw,head){
 need(typeof head==="string"&&/^[0-9a-f]{40}$/.test(head),"explicit published receiving head");
 need(raw&&Object.keys(raw).sort().join(",")==="artifacts,jobs,run","three whole official resources");
 for(const v of Object.values(raw))need(typeof v==="string"&&identity(v).bytes<=33554432,"bounded complete official raw resource");
 const run=s.json(raw.run),jobs=s.json(raw.jobs),artifacts=s.json(raw.artifacts);
 need(run.repository.full_name===s.c.repository&&run.path===s.c.current_workflow&&run.head_sha===head&&run.status==="completed"&&run.run_attempt===1&&["push","workflow_dispatch"].includes(run.event)&&["main","hia/continuation-20261215"].includes(run.head_branch),"actual current receiving run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"whole one receiving job");const job=jobs.jobs[0];
 need(job.run_id===run.id&&job.head_sha===head&&job.status==="completed"&&job.run_attempt===1&&job.name==="relay","one exact actual receiving job");
 const names=["Set up job",...s.workflow.jobs.relay.steps.map(x=>x.name),"Post "+s.workflow.jobs.relay.steps[0].name,"Complete job"];
 need(names.length===9&&job.steps.length===9,"all nine receiving steps");const retried=job.steps[4].conclusion==="failure";
 const conclusions=["success","success","success","success",retried?"failure":"success",retried?"success":"skipped","success","success","success"];
 let previous=0;for(let i=0;i<9;i++){const row=job.steps[i];need(row.name===names[i]&&row.status==="completed"&&row.conclusion===conclusions[i]&&Number.isSafeInteger(row.number)&&row.number>previous,"complete official receiving step/order "+i);previous=row.number;}
 need(job.conclusion===(retried?"failure":"success")&&run.conclusion===job.conclusion,"preserve first upload failure even when full retry succeeds");
 need(Number.isSafeInteger(artifacts.total_count)&&artifacts.total_count===artifacts.artifacts.length&&artifacts.total_count>=1&&artifacts.total_count<=2&&new Set(artifacts.artifacts.map(a=>a.id)).size===artifacts.total_count,"whole current artifact page");
 for(const a of artifacts.artifacts)need(a.workflow_run.id===run.id&&a.workflow_run.head_sha===head&&a.expired===false,"each actual receiving artifact provenance");
 return{run,job,artifacts:artifacts.artifacts,retried,raw_identities:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,identity(v)]))};
}
function binaryPopulation(rows,expected,limit){
 const byName=new Map(expected.map(r=>[r.member,r]));
 need(byName.size===expected.length,"distinct expected original streams");
 const binary=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"||CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k)));
 let encoded=0,stream=0,index=0;
 for(const row of binary){
  const v=row.value,e=expected[stream];
  need(e&&v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","every binary-shaped row is an exact expected chunk");
  need(eq(Object.keys(v).sort(),CHUNK_KEYS),"all and only twelve original codec fields");
  need(v.original_member===e.member&&v.role===e.role&&v.encoding==="base64-zlib","strict complete producer stream order/member/role");
  need(Number.isSafeInteger(v.chunk_count)&&v.chunk_count>0&&v.chunk_count<=1024&&v.chunk_index===index&&v.text_offset===index*16384,"complete contiguous chunk interval");
  need(typeof v.encoded==="string"&&v.encoded.length>0&&v.encoded.length<=16384&&v.complete_zlib_EOF_and_byte_roundtrip===true,"bounded complete original chunk");
  encoded+=v.encoded.length;need(encoded<=limit,"entire original log encoded budget");
  index++;if(index===v.chunk_count){stream++;index=0;}
 }
 need(stream===expected.length&&index===0,"all complete streams reach declared EOF, no missing or extra stream");
 return{rows:binary,encoded};
}
function sourceReport(s,proof,controls){
 need(proof.schema==="heptatorch.rankn-retain3215.reports-relay.source-admission.v1"&&proof.status==="PASS_COMPLETE_RETAINED3215_REPORT_RELAY_SOURCE_ONLY"&&proof.source_only===true,"entire source admission report");
 need(eq(proof.source_lock,identity(s.sources[NS+"/source-lock.json"]))&&eq(proof.complete_workflow,identity(s.sources[s.c.current_workflow])),"whole actual lock/workflow pins");
 need(eq(Object.keys(proof.complete_fixed_inputs).sort(),Object.keys(s.lock.files).sort()),"complete actual source population");
 for(const[n,p]of Object.entries(s.lock.files))need(eq(proof.complete_fixed_inputs[n].identity,p),"entire actual input "+n);
 need(eq(proof.complete_original_modules,s.construction.complete_original_module_pins)&&proof.complete_receiver_source_reconstructed===true&&proof.original_helper_bodies_changed===false,"complete original modules and source construction");
 for(const name of["need","identity","read_stable"])need(eq(proof.copied_original_helpers[name],s.construction.copied_original_definitions[name].identity),"entire original helper "+name);
 if(controls)need(proof.complete_generic_ZIP_controls.positive_count===3&&proof.complete_generic_ZIP_controls.rejection_count===12&&proof.complete_generic_ZIP_controls.complete_positive_fixtures.length===3&&proof.complete_generic_ZIP_controls.complete_rejections.length===12,"every original complete generic ZIP control");
 else need(proof.complete_generic_ZIP_controls===null,"original generic controls are not redundantly rerun by receiving mode");
 for(const k of["archived_code_executed","compiler_executed","native_executed","original_replay_executed","Torch_executed","original_report_bytes_received"])need(proof[k]===false,"source proof scope "+k);
 need(proof.public_qualification==="HOLD"&&proof.original_run===s.c.run_id&&proof.original_artifact===s.c.artifact_id,"fixed original source-only scope");
}
function wholeManifest(s,manifest,zip,tar){
 const c=s.c;
 need(manifest.schema==="heptatorch-evidence-archive-v1"&&manifest.qualification==="transport-only"&&eq(manifest.missing_inputs,[])&&eq(manifest.source_roots,c.source_roots)&&manifest.archive.path==="native-evidence.tar"&&manifest.archive.size===c.tar.bytes&&manifest.archive.sha256===c.tar.sha256&&manifest.members.length===20896,"entire original manifest and roots");
 const members=new Map();let regular=0;
 for(const row of manifest.members){
  const name=row.path;need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")&&!name.split("/").some(x=>["",".",".."].includes(x))&&Object.hasOwn(c.source_roots,name.split("/")[0])&&!members.has(name),"every normalized original member once");
  need(["file","directory","symlink"].includes(row.kind)&&typeof row.mode==="string"&&/^[0-7]{4}$/.test(row.mode),"original ordinary member kind/mode");
  if(row.kind==="file"){fact({bytes:row.size,sha256:row.sha256},c.tar.bytes,name);regular++;if(row.hardlink_to!==undefined){const previous=members.get(row.hardlink_to);need(previous&&previous.kind==="file"&&previous.size===row.size&&previous.sha256===row.sha256,"whole original prior hardlink");}}
  if(row.kind==="symlink")need(typeof row.target==="string"&&!row.target.includes("\0")&&/^[0-9a-f]{64}$/.test(row.target_sha256),"complete original symlink text without following it");
  members.set(name,row);
 }
 for(const[n,p]of Object.entries(c.source_pins)){const row=members.get(n);need(row&&row.kind==="file"&&eq({bytes:row.size,sha256:row.sha256},p),"entire fixed original source pin "+n);}
 need(zip.member_count===11&&eq(zip.ZIP,c.zip)&&zip.complete_ZIP_received===true&&zip.geometry.all_physical_ZIP_bytes_accounted_for===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&eq(Object.keys(zip.complete_members).sort(),[...c.zip_members].sort()),"entire fixed eleven-member ZIP receipt");
 for(const[n,row]of Object.entries(zip.complete_members)){
  fact(row.identity,n==="bundle/native-evidence.tar"?c.tar.bytes:c.limits.maximum_manifest_bytes,n);
  need(row.complete_compressed_extent===true&&row.complete_uncompressed_extent_CRC32_and_SHA256===true&&row.original_ZIP_metadata.expanded===row.identity.bytes&&row.original_ZIP_metadata.name===n,"complete ZIP member extent and checksum");
 }
 need(eq(zip.complete_members["bundle/native-evidence.tar"].identity,c.tar),"complete large original TAR inside fixed ZIP");
 need(tar.schema==="heptatorch.rankn-retain3215.complete-original-TAR-readback.v1"&&tar.status==="PASS_COMPLETE_FIXED_RETAINED3215_TAR_BYTES_ONLY"&&eq(tar.archive,c.tar)&&tar.original_member_count===20896&&tar.original_regular_file_count===regular&&tar.original_source_pin_count===248&&tar.selected_original_file_count===117&&eq(Object.keys(tar.complete_selected_files).sort(),[...c.required_members].sort()),"complete original TAR/member/source/selected populations");
 for(const k of["all_original_headers_names_modes_ownership_times_verified","all_original_regular_payloads_completely_read_and_SHA256_verified","all_links_verified_without_following","entire_TAR_through_EOF"])need(tar[k]===true,"complete original TAR verification "+k);
 for(const n of c.required_members){const row=members.get(n),got=tar.complete_selected_files[n];need(row&&row.kind==="file"&&eq(got.original_manifest_record,row)&&eq(got.identity,{bytes:row.size,sha256:row.sha256}),"every complete selected file binds whole original manifest");}
 return members;
}
function wireFrames(raw,magic){
 let at=0;const answer=[];
 const want=Array.from(magic).map(x=>x.charCodeAt(0));
 while(at<raw.length){
  need(at+16<=raw.length&&want.every((v,i)=>raw[at+i]===v),"entire original wire magic/header");
  let size=0n;for(let i=7;i>=0;i--)size=(size<<8n)|BigInt(raw[at+8+i]);
  need(size>=32n&&size<=1048576n&&BigInt(at+16)+size<=BigInt(raw.length),"bounded complete original wire payload");
  at+=16;const length=Number(size);answer.push(raw.subarray(at,at+length));at+=length;
 }
 need(at===raw.length,"every original wire byte through EOF");return answer;
}
function u64(raw,offset){need(offset+8<=raw.length,"whole original u64");let x=0n;for(let i=7;i>=0;i--)x=(x<<8n)|BigInt(raw[offset+i]);return x;}
function reportBindings(s,bytes,jsonFiles){
 const c=s.c,base="original-tar/actual/hia-rankn-retain3215-native/";
 const get=n=>jsonFiles[base+n],raw=n=>bytes[base+n];
 const source=get("admission/result.json"),cold=get("cold/result.json"),runtime=get("runtime/result.json"),replay=get("replay/result.json");
 for(const p of c.expected_phase_reports){const got=jsonFiles["original-tar/"+p.member];need(got.status===p.producer_status,"whole original "+p.phase+" report status");}
 need(eq(source.candidate,c.source)&&eq(cold.source,c.source)&&eq(runtime.source,c.source)&&eq(replay.source,c.source),"one exact historical3215 source across original reports");
 need(eq(cold.native,c.native)&&eq(runtime.native,c.native)&&eq(replay.native,c.native)&&cold.functions===3215&&cold.units_per_cold===60&&cold.independently_produced_objects===120&&cold.application_compiler_linker_children===122,"entire native identity and original double cold count");
 for(const side of["a","b"]){const n="cold/"+side+"/native/build.json",build=get(n);pin(raw(n),cold.original_build_reports[side],n);need(eq({bytes:build.native_bytes,sha256:build.native_sha256},c.native),"complete native build image");}
 pin(raw("admission/decoder-controls.json"),source.complete_decoder_controls,"complete decoder controls");
 need(source.original_python_partition_executed===true&&source.native_executed===false&&source.complete_fixture_plans.length===6,"actual whole source admission");
 need(runtime.actual_processes===12&&replay.actual_processes===12&&runtime.actual_wire_frames===1054&&replay.actual_wire_frames===1054&&runtime.actual_owner_observations===2108&&replay.actual_owner_observations===2108&&replay.source_predicted_puts===1581&&runtime.cases.length===12&&replay.complete_cases.length===12,"all original finite native/replay counts");
 need(runtime.native_executed===true&&runtime.Torch_executed===false&&replay.Torch_executed===false&&runtime.source_states_injected===false&&replay.source_state_injected===false&&replay.extra_internal_trial_requests_sent===false&&runtime.current3390_integrated===false&&replay.current3390_integrated===false,"actual historical execution scope without injection/transfer");
 let total=0,reads=0;const seen=new Set(),result=[];
 for(let index=0;index<12;index++){
  const side=index<6?"a":"b",ordinal=index%6,prefix="runtime/cases/"+side+"/"+String(ordinal).padStart(2,"0")+"/",v=get(prefix+"result.json"),ref=runtime.cases[index],expected=c.cases[ordinal],plan=source.complete_fixture_plans[ordinal].complete_plan;
  pin(raw(prefix+"result.json"),{bytes:ref.bytes,sha256:ref.sha256},"entire original case report");
  need(ref.path===c.original_native_root+"/"+prefix+"result.json"&&ref.side===side&&ref.ordinal===ordinal&&v.side===side&&v.ordinal===ordinal&&v.name===expected.name&&v.status==="PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_CASE","original actual case path/order/status");
  need(v.initial_original_owner_empty===true&&eq(v.expected_native,c.native)&&v.public_client_frames===expected.public_frames&&v.source_entry_attempts===expected.source_entry_attempts&&v.wire_frame_count===expected.public_frames+1&&v.actual_owner_observations===2*v.wire_frame_count&&v.wire_frames.length===v.wire_frame_count&&v.observations.length===v.actual_owner_observations&&plan.complete_public_frames.length===expected.public_frames,"every original public frame and observation");
  need(v.exit_code===0&&v.stdout_EOF===true&&v.stderr_EOF===true&&v.original_finish_completed===true&&v.all_capture_files_closed===true&&v.source_internal_trials_observed===false&&v.source_states_injected===false&&v.extra_internal_trial_requests_sent===false,"actual EOF and original no-injection/no-extra-trial scope");
  const t=get(prefix+"transport/transport.json");need(eq(t,v.complete_original_transport)&&t.pid===v.pid&&t.frames===v.wire_frame_count&&t.exit_code===0&&t.responses_before_stdin_eof===true&&t.executable_sha256===c.native.sha256&&t.rows.length===v.wire_frame_count,"whole original OwnerSession receipt");
  for(const channel of["stdin","stdout","stderr"])pin(raw(prefix+"transport/"+channel+".complete.bin"),v.complete_pipe_captures[channel].identity,"whole native "+channel);
  need(raw(prefix+"transport/stderr.complete.bin").length===0,"all original actual stderr EOF bytes");
  const requests=wireFrames(raw(prefix+"transport/stdin.complete.bin"),"HTOWNR01"),responses=wireFrames(raw(prefix+"transport/stdout.complete.bin"),"HTOWNS01");
  need(requests.length===responses.length&&requests.length===v.wire_frame_count,"all original captured wire frames");
  let previous=identity(new Uint8Array());
  for(let i=0;i<v.wire_frame_count;i++){
   const f=v.wire_frames[i],before=v.observations[2*i],after=v.observations[2*i+1];
   const predicted=i===0?{request:source.initialization.request,response:source.initialization.response,owner:source.initialization.initial}:plan.complete_public_frames[i-1];
   pin(requests[i],f.request,"entire original request");pin(responses[i],f.response,"entire original response");
   need(eq(f.request,predicted.request)&&eq(f.response,predicted.response)&&eq(f.expected_source_response,predicted.response)&&f.ordinal===i&&f.exact_response_bytes===true&&f.pid===v.pid&&f.alive_after_complete_response===true&&f.stdin_open===true&&f.source_client_frame===(i===0?null:i-1)&&f.label===(i===0?"original-empty-public-initialization":predicted.label),"exact original complete finite public response");
   if(i>0)need(eq(before.owner,predicted.before),"entire original source-plan before Owner");
   need(before.phase==="before"&&after.phase==="after"&&eq(before.owner,previous)&&eq(after.owner,predicted.owner)&&eq(before.owner,before.expected_source_owner)&&eq(after.owner,after.expected_source_owner),"whole original committed Owner identity chain");
   for(const o of[before,after])need(o.pid===v.pid&&o.actual_native_memory_read===true&&o.injected_source_owner_bytes===false&&o.exact_expected_owner_bytes===true&&o.stdin_open===true&&o.length===o.owner.bytes&&o.process.pid===v.pid&&o.process.start_ticks===v.start_ticks&&eq(o.process.executable,c.native)&&eq(o.process.environment,{PATH:""})&&o.process.stdin_open===true&&o.process.parent_pid===runtime.runtime_process_pid&&o.process.cwd===c.original_native_root+"/"+prefix.slice(0,-1)&&eq(o.process.argv,[v.executable]),"entire actual native process/Owner observation record");
   if(i===0)need(before.pointer===0&&before.length===0,"original actual empty native Owner");
   if(u64(responses[i],24)!==0n)need(eq(before.owner,after.owner)&&eq(before.pointer,after.pointer)&&before.length===after.length,"original refusal commits no Owner change");
   need(t.rows[i].frame===i+1&&t.rows[i].pid===v.pid&&t.rows[i].stdin_open===true&&t.rows[i].response_bytes===responses[i].length,"original session response-before-EOF row");
   previous=after.owner;
  }
  seen.add(String(v.pid)+":"+String(v.start_ticks));total+=v.wire_frame_count;reads+=v.actual_owner_observations;
  result.push({side,ordinal,name:v.name,complete_original_report:identity(raw(prefix+"result.json")),pid:v.pid,start_ticks:v.start_ticks,wire_frames:v.wire_frame_count,Owner_observations:v.actual_owner_observations,all_captured_wire_bytes_decoded:true,both_original_EOFs:true});
 }
 need(seen.size===12&&total===1054&&reads===2108,"entire distinct process population");
 need(runtime.complete_source_prediction_reports.length===6,"all six complete source predictions");
 for(let i=0;i<6;i++){const n="runtime/source-predictions/"+String(i).padStart(2,"0")+".json",ref=runtime.complete_source_prediction_reports[i],p=get(n);pin(raw(n),{bytes:ref.bytes,sha256:ref.sha256},"complete original source prediction");need(ref.path===c.original_native_root+"/"+n&&p.name===c.cases[i].name&&p.frames.length===c.cases[i].public_frames&&p.source_entry_attempts===c.cases[i].source_entry_attempts&&p.source_owner_phases===c.cases[i].source_owner_phases&&p.actual_native_memory_reads===false&&p.source_states_injected_into_native===false&&p.source_attempts_sent_as_extra_requests===false,"complete source prediction scope");}
 return{complete_case_bindings:result,actual_processes:12,actual_wire_frames:1054,actual_owner_observation_records:2108,all_captured_wire_bytes_received_and_decoded:true,complete_raw_Owner_CAS_received:false,original_native_execution_repeated:false,original_pure_replay_reexecuted:false,qualification:"HOLD"};
}
function receive(admitted,args){
 const s=cache.get(admitted);need(s,"source admission from this exact current module instance");const c=s.c,m=metadata(s,args.complete_official,args.expected_head);
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=c.limits.maximum_complete_log_bytes,"bounded complete actual receiving log");
 const rows=s.transport.records(args.complete_job_log),pinned=one(rows,"PASS_COMPLETE_RETAINED3215_REPORT_RELAY_SOURCE_PINS"),source=one(rows,"PASS_COMPLETE_RETAINED3215_REPORT_RELAY_SOURCE_ONLY"),execution=one(rows,"PASS_COMPLETE_FIXED_RETAINED3215_ORIGINAL_REPORTS_ONLY"),final=one(rows,"COMPLETE_RETAINED3215_REPORT_RELAY_UPLOAD_FINALIZED");
 need(eq(Object.keys(pinned.complete_fixed_inputs).sort(),Object.keys(s.wfPins).sort()),"all actual workflow source pins");for(const[n,p]of Object.entries(s.wfPins))need(eq(pinned.complete_fixed_inputs[n].identity,p),"whole actual workflow pin "+n);
 sourceReport(s,source,true);need(source.current_run===m.run.id&&source.current_head===m.run.head_sha,"actual current source-only run");
 need(execution.current_run===m.run.id&&execution.current_head===m.run.head_sha&&execution.fixed_original_run===c.run_id&&execution.fixed_original_job===c.job_id&&execution.fixed_original_head===c.run_head&&execution.fixed_original_artifact===c.artifact_id&&execution.source_only===false&&execution.original_success_preserved===true&&eq(execution.whole_fixed_ZIP,c.zip)&&eq(execution.whole_fixed_TAR,c.tar)&&execution.whole_ZIP_received===true&&execution.all20896_original_TAR_members_verified===true&&execution.all248_source_pins_verified===true,"complete exact original receiving execution");
 for(const k of["original_report_payloads_changed","original_report_payloads_truncated","archived_code_executed","compiler_executed","native_executed","original_replay_executed","Torch_executed","whole_Owner_CAS_received_by_host"])need(execution[k]===false,"receive-only scope "+k);
 need(execution.public_qualification==="HOLD","no qualification promotion");
 const name="retained3215-complete-original-reports-"+m.run.id+"-"+m.run.run_attempt+(m.retried?"-retry":"");
 const finalized=m.artifacts.filter(a=>a.id===final.artifact_id);need(finalized.length===1&&finalized[0].name===name&&final.artifact_name===name&&finalized[0].size_in_bytes===final.bytes&&finalized[0].digest==="sha256:"+final.sha256&&final.read_only_receive_step_outcome==="success"&&final.original_success_preserved===true&&final.original_replay_reexecuted===false&&final.original_production_guard_changed===false&&final.native_qualification_claimed===false,"whole finalized current original-report artifact");
 const population=binaryPopulation(rows,s.expected,c.limits.maximum_encoded_characters);
 need(rows.length-population.rows.length===4,"all non-binary actual JSON records explicitly accounted for");
 need(execution.complete_export.complete_streams===139&&execution.complete_export.complete_original_TAR_files===117&&execution.complete_export.complete_original_ZIP_metadata_files===10&&execution.complete_export.complete_receiving_proofs_including_inventory===12&&execution.complete_export.complete_encoded_characters===population.encoded&&execution.complete_export.complete_12_field_chunks===population.rows.length&&execution.complete_export.chunk_characters===16384&&execution.complete_export.no_original_payload_truncated===true&&execution.complete_export.all_stream_capacities_checked_before_first_chunk===true,"complete finite actual encoded stream census");
 const bytes={},jsonFiles={},texts={},receipts={};
 function decode(row,p){fact(p,c.limits.maximum_member_bytes,row.member);const got=s.transport.decodeChunks(population.rows,row.member,row.role,p,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.limits.maximum_member_bytes,maximumEncodedCharacters:c.limits.maximum_encoded_characters});bytes[row.member]=got.bytes;receipts[row.member]=got.proof;if(row.member.endsWith(".json")){const text=s.utf8.decode(got.bytes);pin(text,p,row.member);texts[row.member]=text;jsonFiles[row.member]=s.json(text);}return got.bytes;}
 const last=s.expected[s.expected.length-1];decode(last,execution.complete_export.complete_export_inventory);
 const inv=jsonFiles[last.member];need(inv.schema==="heptatorch.rankn-retain3215.complete-original-reports-relay.inventory.v1"&&inv.status==="COMPLETE_FIXED_RETAINED3215_ORIGINAL_REPORT_STREAM_INVENTORY"&&inv.original_run===c.run_id&&inv.original_job===c.job_id&&inv.original_head===c.run_head&&inv.original_artifact===c.artifact_id&&eq(inv.original_ZIP,c.zip)&&eq(inv.original_TAR,c.tar)&&inv.complete_original_TAR_file_count===117&&inv.complete_original_ZIP_metadata_files===10&&inv.complete_receiving_proofs===11&&inv.complete_stream_count_including_inventory===139&&inv.complete_streams.length===138,"entire original complete export inventory");
 for(let i=0;i<138;i++){const row=inv.complete_streams[i],expected=s.expected[i];need(eq(Object.keys(row).sort(),["member","role","origin","original_member","identity"].sort()),"all complete inventory fields");for(const[k,v]of Object.entries(expected))need(row[k]===v,"exact stream role/name/order");decode(expected,row.identity);}
 const total=Object.values(bytes).reduce((n,b)=>n+b.length,0);need(total===execution.complete_export.complete_export_raw_bytes&&total<=c.limits.maximum_total_export_bytes&&total-bytes[last.member].length===inv.complete_export_raw_bytes_excluding_inventory,"all received bytes counted exactly");
 const zip=jsonFiles["current-proof/complete-ZIP-readback.json"],tar=jsonFiles["current-proof/complete-TAR-readback.json"],manifest=jsonFiles["original-zip/bundle/manifest.json"];
 const members=wholeManifest(s,manifest,zip,tar);
 for(const row of inv.complete_streams){
  if(row.origin==="original-tar"){const original=members.get(row.original_member);pin(bytes[row.member],{bytes:original.size,sha256:original.sha256},"all original TAR bytes");}
  if(row.origin==="original-zip")pin(bytes[row.member],zip.complete_members[row.original_member].identity,"all original ZIP member bytes");
 }
 for(const p of c.expected_phase_reports)pin(bytes["original-tar/"+p.member],p.identity,"independently fixed original "+p.phase);
 const sums=s.utf8.decode(bytes["original-zip/bundle/SHA256SUMS"]);
 need(sums===c.tar.sha256+"  native-evidence.tar\n"+identity(bytes["original-zip/bundle/manifest.json"]).sha256+"  manifest.json\n","complete original two-line checksums");
 const archiveReceipt=jsonFiles["original-zip/complete-archive-readback.json"];
 const receiptExpected={...c.actual_original_native_readback,schema:"heptatorch.nested-options-logical.archive-readback.v1",qualification:"transport-only",manifest:identity(bytes["original-zip/bundle/manifest.json"]),checksums:identity(bytes["original-zip/bundle/SHA256SUMS"]),complete_file_payload_identities:[...members.values()].filter(r=>r.kind==="file").length,all_declared_member_payloads_and_modes_verified:true,selected_native_original_bytes_hashes_modes_and_extents_equal:true,single_sequential_archive_readback_pass:true,files_extracted:false,archived_producer_code_executed:false,compiler_executed:false,native_executed:false,actual_Torch_executed:false,earlier_failure_conclusions_changed:false,runtime_qualified:false,full_pytorch_rewrite_complete:false};
 need(Object.keys(receiptExpected).length===21&&eq(archiveReceipt,receiptExpected),"all twenty-one original archive receipt fields");
 const ar=jsonFiles["original-zip/result.json"];need(ar.status==="PASS_COMPLETE_ACTUAL_NATIVE_ARCHIVE_TRANSPORT_ONLY"&&ar.actual_run_status==="PASS_COMPLETE_FINITE_SOURCE_NATIVE_AND_PURE_ONLY"&&eq(ar.complete_archive_readback,archiveReceipt)&&eq(ar.complete_archive,c.tar)&&eq(ar.archive_manifest,receiptExpected.manifest)&&eq(ar.checksums,receiptExpected.checksums)&&eq(ar.earlier_failed_phases,[])&&eq(ar.fixed_input_failures_retained,[])&&ar.runtime_qualified===false,"entire original archive result binds complete receipt");
 need(eq(tar.manifest,receiptExpected.manifest)&&eq(tar.checksums,receiptExpected.checksums)&&eq(tar.original_archive_receipt,identity(bytes["original-zip/complete-archive-readback.json"])),"TAR proof binds every entire original metadata file");
 const custody=jsonFiles["current-proof/complete-official-custody.json"];
 for(const moment of["before","after"]){const parsed=Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,jsonFiles["current-proof/official/"+moment+"/"+k+".json"]]));officialOriginal(c,parsed);need(eq(parsed,custody[moment]),"whole original raw official records bind custody");}
 need(custody.every_original_record_unchanged===true&&eq(custody.before,custody.after)&&custody.actual_original_conclusion==="success","all complete original official records unchanged");
 const sp=jsonFiles["current-proof/source-admission/source-proof.json"];sourceReport(s,sp,false);need(sp.current_run===m.run.id&&sp.current_head===m.run.head_sha,"actual receiving source custody");
 const binding=reportBindings(s,bytes,jsonFiles);
 const cross=jsonFiles["current-proof/complete-original-report-bindings.json"];
 need(cross.status==="PASS_COMPLETE_ORIGINAL_REPORT_IDENTITIES_AND_CROSS_BINDINGS_ONLY"&&eq(cross.source,c.source)&&eq(cross.native,c.native)&&eq(cross.complete_main_reports,c.expected_phase_reports)&&cross.original_native_processes===12&&cross.original_wire_frames===1054&&cross.original_owner_observations===2108&&cross.original_source_prediction_puts===1581&&cross.complete_case_bindings.length===12,"complete receiving report binding proof");
 const report={schema:"heptatorch.rankn-retain3215.complete-original-reports.host-receipt.v1",status:"PASS_COMPLETE_ORIGINAL_RETAINED3215_REPORT_BYTES_ONLY",actual_receiving_run:m.run.id,actual_receiving_job:m.job.id,actual_receiving_head:m.run.head_sha,actual_receiving_conclusion:m.run.conclusion,complete_official_metadata:m.raw_identities,complete_actual_log:identity(args.complete_job_log),fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,complete_fixed_ZIP:c.zip,complete_fixed_TAR:c.tar,complete_original_TAR_files:117,complete_original_ZIP_metadata_files:10,complete_streams:139,complete_received_bytes:total,complete_encoded_characters:population.encoded,complete_payload_receipts:receipts,complete_received_original_report_bindings:binding,whole_original_archive_received_by_CI:true,whole_original_archive_received_by_host:false,complete_raw_Owner_CAS_received:false,all_139_streams_received_in_original_order:true,archived_code_executed:false,Python_executed_by_host:false,compiler_reexecuted:false,native_reexecuted:false,original_replay_reexecuted:false,Torch_reexecuted:false,original_success_preserved:true,public_qualification:"HOLD",complete_retained_current_artifact:finalized[0]};
 return{report,complete_received_bytes:bytes,complete_received_JSON_texts:texts};
}
function controls(sources){
 const admitted=admitSources(sources),s=cache.get(admitted),rejects=[];let positives=1;
 function reject(name,fn){try{fn();}catch(e){rejects.push({name,rejected:true,error_type:e.name,message:e.message,synthetic_control_not_actual_receipt:true});return;}throw Error("negative admitted: "+name);}
 const name=Object.keys(PINS)[0],missing={...sources};delete missing[name];
 reject("missing-complete-source",()=>admitSources(missing));reject("extra-source",()=>admitSources({...sources,unexpected:"x"}));reject("changed-complete-source",()=>admitSources({...sources,[name]:sources[name]+" "}));
 const expected=[{member:"generic-a",role:"generic-whole"},{member:"generic-b",role:"generic-whole"}];
 const make=n=>({status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:n,role:"generic-whole",complete_identity:{bytes:1,sha256:"0".repeat(64)},compressed_identity:{bytes:9,sha256:"1".repeat(64)},encoding:"base64-zlib",chunk_index:0,chunk_count:1,text_offset:0,chunk_text_sha256:"2".repeat(64),complete_zlib_EOF_and_byte_roundtrip:true,encoded:"eA=="});
 const a=make("generic-a"),b=make("generic-b"),rows=values=>values.map((value,i)=>({line:i+1,value}));
 need(binaryPopulation(rows([a,b]),expected,8).encoded===8,"two generic ordered structural envelopes");positives++;
 reject("unknown-binary-status",()=>binaryPopulation(rows([{...a,status:"UNKNOWN"},b]),expected,8));
 reject("wrong-role",()=>binaryPopulation(rows([{...a,role:"other"},b]),expected,8));
 reject("extra-codec-field",()=>binaryPopulation(rows([{...a,extra:true},b]),expected,8));
 reject("missing-codec-field",()=>{const v={...a};delete v.encoding;binaryPopulation(rows([v,b]),expected,8);});
 reject("unknown-member",()=>binaryPopulation(rows([{...a,original_member:"unknown"},b]),expected,8));
 reject("reordered-complete-streams",()=>binaryPopulation(rows([b,a]),expected,8));
 reject("duplicate-original-chunk",()=>binaryPopulation(rows([a,a,b]),expected,12));
 reject("missing-entire-stream",()=>binaryPopulation(rows([a]),expected,8));
 reject("entire-encoded-capacity",()=>binaryPopulation(rows([a,b]),expected,7));
 reject("unadmitted-source-handle",()=>receive({},{}));
 const prior=s.actual.complete_official_files;need(Array.isArray(prior)&&prior.length===4,"prior whole recorded resources available");
 return{schema:"heptatorch.rankn-retain3215.reports-relay.host-controls.v1",status:"PASS_COMPLETE_SOURCE_AND_GENERIC_ORDER_REFUSALS_ONLY",positive_count:positives,rejection_count:rejects.length,complete_rejections:rejects,complete_source_admission:admitted,generic_envelopes_not_decompressed:true,actual_original_report_positive_received:false,Python_executed:false,native_executed:false,public_qualification:"HOLD"};
}
return Object.freeze({admitSources,receive,controls});
}
