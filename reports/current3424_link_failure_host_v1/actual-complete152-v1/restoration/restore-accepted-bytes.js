function createCurrent3424LinkFailureHost(identity) {
"use strict";
const PINS={
  ".github/workflows/hia-current3424-link-failure-relay.yml": {
    "bytes": 13682,
    "sha256": "16268d1aaba5af6453cdbe8508d346701ebb3bd621b52cd4a078ea5a97f07521"
  },
  "reports/rankn_f32_dag3424_v1/actual-native-link-failure-v1/complete-job.log": {
    "bytes": 2120754,
    "sha256": "fdeab9d415d04e71afcd891c76ebc11826b59e8ec27e303ba3027d73cab85cb3"
  },
  "reports/rankn_f32_dag3424_v1/actual-native-link-failure-v1/complete-linker-source-recovery.json": {
    "bytes": 775088,
    "sha256": "06c14982e14e358dfdfb0a0614bf2fafbfa1d19294c5670a6a9c4c127e9cc37e"
  },
  "reports/rankn_f32_dag3424_v1/actual-native-link-failure-v1/original/current3424-native/cold/a/native/build.json": {
    "bytes": 116182,
    "sha256": "55a90d0d1f8a5653b82218111061b2a3581b7db9bebfdb1918ccacf18099205a"
  },
  "reports/rankn_f32_dag3424_v1/actual-native-link-failure-v1/original/current3424-native/linker16/build.json": {
    "bytes": 244415,
    "sha256": "76d058f74d87b8c6857ee39ca04fe8a1f9e0ec06812f48f9cfb3e6ac76f8a5d6"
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
  "tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1/complete-plan.json": {
    "bytes": 1834719,
    "sha256": "fe87ba29f19a48565b2261883e34afd8df3061d61813b477827b39a0d629c1d9"
  },
  "tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1/archive.py": {
    "bytes": 8278,
    "sha256": "bdb77ebb6d3289b7ab6b671eb29b2057d834e73eee4150808c96bf07e71d3ae7"
  },
  "tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1/common.py": {
    "bytes": 6118,
    "sha256": "9bca9737edd3f2c12fb511f7ed402b49dd787b759a8be8c7eb3cbf2eab373834"
  },
  "tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1/contract.json": {
    "bytes": 45640,
    "sha256": "7a7cc65aff70e3c9428239526a86332e2ad285c4437a0c71569313e926de0136"
  },
  "tools/current3424_link_failure_relay_v1/actual-failure.json": {
    "bytes": 21929,
    "sha256": "9a78eead0b9beeb30738206797f27fff0b0ca015dddf21faf736f21f719ee9c0"
  },
  "tools/current3424_link_failure_relay_v1/archive_reader.py": {
    "bytes": 15662,
    "sha256": "b13e7ec3417f0ea1da9e50218af7b0de9f16e06a7a7583d90e3e6fb220245333"
  },
  "tools/current3424_link_failure_relay_v1/elf_readback.py": {
    "bytes": 19611,
    "sha256": "7468fe10917e61b4c1306ad23d37b49f9ee14b8f13b6285d54617fb4683ca144"
  },
  "tools/current3424_link_failure_relay_v1/original_inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "tools/current3424_link_failure_relay_v1/README.md": {
    "bytes": 3298,
    "sha256": "ff7c1cb98a0f9a42c56b91b1ef75a10c4dd4c47364c41becedce3068ce0f0460"
  },
  "tools/current3424_link_failure_relay_v1/receive.py": {
    "bytes": 33806,
    "sha256": "cbf218b8ea97d4f502f603d2c4c71389c6306e3692a31da567db4694bbcf546b"
  },
  "tools/current3424_link_failure_relay_v1/source-construction.json": {
    "bytes": 122078,
    "sha256": "8e1cb6bad3cdc33d603acb9a5cc7c5fa642f7d6c0701e3b99ce71a270fd2e9b7"
  },
  "tools/current3424_link_failure_relay_v1/source-contract.json": {
    "bytes": 96484,
    "sha256": "d5b45c18858ca08834e6a35485bba6a85fce673aeb0466ea42da06c5012d310a"
  },
  "tools/current3424_link_failure_relay_v1/source-lock.json": {
    "bytes": 3833,
    "sha256": "325e6454de806f17c12eddbc058acb601223acd2b229562117bd553d424a45b4"
  },
  "tools/explicit2492_short32_failure_host_v1/transport.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/rankn_retain3215_reports_relay_host_v1/receive.js": {
    "bytes": 42808,
    "sha256": "6a1aae2c34b19f875e2c3f45c672ce9e284ee04ab1882d725d198b59018b7312"
  },
  "tools/rankn_retain3215_reports_relay_v1/source-contract.json": {
    "bytes": 70351,
    "sha256": "a7536ca6994c7f34589e21a5be42adff17cbf15abd0211bb6a0d108dc33b22aa"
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
for(const v of Object.values(PINS))Object.freeze(v);Object.freeze(PINS);
const NS="tools/current3424_link_failure_relay_v1";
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
function u64(raw,offset){need(offset+8<=raw.length,"whole original u64");let x=0n;for(let i=7;i>=0;i--)x=(x<<8n)|BigInt(raw[offset+i]);return x;}
function paths(c){
 const out=c.required_members.map(n=>({member:"original-tar/"+n,role:"current3424-link-failure-original-file",origin:"original-tar",original_member:n}));
 out.push({member:"original-zip/complete-archive.json",role:"current3424-link-failure-original-ZIP-metadata",origin:"original-zip",original_member:"complete-archive.json"});
 for(const n of [...c.complete_ELF_report_paths,...c.complete_receiving_proof_paths,"complete-export-inventory.json"])out.push({member:"current-proof/"+n,role:"current3424-complete-link-failure-proof",origin:"receiver-proof",original_member:n});
 need(out.length===152&&c.complete_stream_count===152&&new Set(out.map(x=>x.member)).size===152,"exact152 complete expected streams");return out;
}
function sourceInteger(x,name){if(Number.isSafeInteger(x))return BigInt(x);need(x&&Object.keys(x).join(",")==="exact_integer"&&/^-?(0|[1-9][0-9]*)$/.test(x.exact_integer),"exact physical integer "+name);return BigInt(x.exact_integer);}
function sourceReport(s,proof,controls){
 need(proof.schema==="heptatorch.current3424.link-failure-relay.source-admission.v1"&&proof.status==="PASS_COMPLETE_FIXED_LINK_FAILURE_RELAY_SOURCE_ONLY"&&proof.source_only===true,"entire actual source admission");
 need(eq(proof.source_lock,identity(s.sources[NS+"/source-lock.json"]))&&eq(proof.complete_workflow,identity(s.sources[s.c.current_workflow])),"whole actual workflow/lock identities");
 need(eq(Object.keys(proof.complete_fixed_inputs).sort(),Object.keys(s.lock.files).sort()),"all complete locked source inputs");
 for(const[n,p]of Object.entries(s.lock.files))need(eq(proof.complete_fixed_inputs[n].identity,p),"entire actual source "+n);
 for(const name of["need","identity","read_stable"])need(eq(proof.copied_original_helpers[name],identity(s.construction.copied_original_definitions[name].complete_source)),"entire unchanged original Python helper "+name);
 need(proof.complete_source_reconstructed===true&&proof.original_helpers_changed===false&&proof.original_run===s.c.run_id&&proof.original_artifact===s.c.artifact_id&&proof.original_native_conclusion==="failure","original full source/failure binding");
 if(controls){
  const z=proof.complete_generic_ZIP_controls,a=proof.complete_archive_controls;
  need(z&&z.positive_count===3&&z.rejection_count===12&&z.complete_positive_fixtures.length===3&&z.complete_rejections.length===12,"all original Python ZIP controls");
  need(a&&a.status==="PASS_COMPLETE_FINITE_ARCHIVE_READER_CONTROLS"&&a.positives.length===2&&a.refusals.length===8&&a.synthetic_controls_only===true&&a.original_artifact_received===false,"all complete original finite archive controls");
 }else need(proof.complete_generic_ZIP_controls===null&&proof.complete_archive_controls===null,"receiving mode does not repeat source-only controls");
 for(const k of["archived_code_executed","compiler_executed","linker_executed","native_executed","Torch_executed","original_report_bytes_received","first_linker_refusal_proven","runtime_qualified"])need(proof[k]===false,"actual source-only boundary "+k);
 need(proof.qualification==="HOLD","source does not qualify native execution");
}
function admitSources(input){
 need(input&&typeof input==="object"&&!Array.isArray(input)&&eq(Object.keys(input).sort(),Object.keys(PINS).sort()),"all and only complete fixed source strings");
 const sources={};for(const[n,p]of Object.entries(PINS)){need(typeof input[n]==="string","whole source "+n);pin(input[n],p,n);sources[n]=input[n];}
 const parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])(),json=raw=>parse(raw).value;
 const deps=json(sources["tools/whole_payload_host_v2/dependencies.json"]),codec=new Function(deps.codec.source)();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
 const c=json(sources[NS+"/source-contract.json"]),lock=json(sources[NS+"/source-lock.json"]),construction=json(sources[NS+"/source-construction.json"]),actual=json(sources[NS+"/actual-failure.json"]),workflow=json(sources[c.current_workflow]);
 need(c.schema==="heptatorch.current3424.link-failure-relay.contract.v1"&&c.run_id===50328845936&&c.job_id===155250850243&&c.run_head==="cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"&&c.artifact_id===17251502116,"exact sole original failed run/job/head/artifact");
 need(c.zip.bytes===84722306&&c.zip.sha256==="bcfb26d83595c4b4dc31286d0c6c4a6f4b920ba3eafcf3e031d53df1703c15bd"&&c.gzip.bytes===85428729&&c.gzip.sha256==="7de6a3d097c0d46d9078fe67630546eb1f2b5ec0c6acbda5173697b064bb4c0d","whole fixed ZIP/gzip identities");
 need(c.complete_original_file_count===2628&&c.required_members.length===76&&Object.keys(c.known_original_pins).length===75&&Object.keys(c.original_source_pins).length===248&&c.complete_ELF_report_paths.length===62&&c.complete_receiving_proof_paths.length===12,"all original finite file/source populations");
 need(eq(c.limits,json(sources[c.original_relay_contract_path]).limits)&&c.limits.maximum_encoded_characters===16777216&&c.limits.chunk_characters===16384,"all inherited limits unchanged");
 for(const[n,p]of Object.entries(lock.files))pin(sources[n],p,"complete source-lock input "+n);
 need(construction.complete_header+construction.complete_bootstrap_order.map(x=>x.complete_source+"\n").join("")+construction.complete_new_literal===sources[NS+"/receive.py"],"complete Python receiver construction");
 for(const[n,p]of Object.entries(construction.complete_original_module_pins))pin(sources[n],p,"original imported module");
 for(const[n,raw]of Object.entries(construction.complete_other_modules))need(raw===sources[NS+"/"+n],"complete other module construction "+n);
 const wfPins={...lock.files,[NS+"/source-lock.json"]:identity(sources[NS+"/source-lock.json"])};
 need(workflow.jobs.relay.steps.length===6&&workflow.jobs.relay["timeout-minutes"]===30&&eq(workflow.permissions,{contents:"read",actions:"read"}),"entire original read-only workflow and time limit");
 const run=workflow.jobs.relay.steps[1].run,match=run.match(/\npins\s*=\s*(\{[\s\S]*?\})\nroot=/);
 need(match&&eq(json(match[1]),wfPins)&&Object.keys(wfPins).length===20,"all twenty distinct literal workflow input pins");
 for(const index of[1,2])need(workflow.jobs.relay.steps[index].run.includes(identity(sources[NS+"/source-lock.json"]).sha256),"exact source lock in source/receive calls");
 const admitted=Object.freeze({schema:"heptatorch.current3424.link-failure.host-source-admission.v1",status:"PASS_COMPLETE_FIXED_LINK_FAILURE_HOST_SOURCES_ONLY",complete_source_count:Object.keys(PINS).length,complete_sources:PINS,actual_report_payload_received:false,Python_executed:false,native_executed:false,qualification:"HOLD"});
 cache.set(admitted,{sources,c,lock,construction,actual,workflow,wfPins,parse,json,transport,utf8,expected:paths(c),plan:json(sources[c.original_plan_path]),build:json(sources[c.original_build_path])});return admitted;
}
function officialOriginal(c,resources){
 const run=resources.run,jobs=resources.jobs,artifacts=resources.artifacts;
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.repository.full_name===c.repository&&run.head_repository.full_name===c.repository&&run.workflow_id===c.workflow_id&&run.run_attempt===1&&run.event==="push"&&run.head_branch===c.branch&&run.path===c.original_workflow&&run.status==="completed"&&run.conclusion==="failure","whole original failed run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"one complete original failed job");const j=jobs.jobs[0];
 need(j.id===c.job_id&&j.run_id===c.run_id&&j.head_sha===c.run_head&&j.run_attempt===1&&j.name==="native"&&j.status==="completed"&&j.conclusion==="failure"&&j.steps.length===18,"whole original job and eighteen exact steps");
 for(let i=0;i<18;i++)for(const[k,v]of Object.entries(c.expected_steps[i]))need(eq(j.steps[i][k],v),"original exact step "+i+" "+k);
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole single original artifact");const a=artifacts.artifacts[0];
 need(a.id===c.artifact_id&&a.name===c.artifact_name&&a.size_in_bytes===c.zip.bytes&&a.digest==="sha256:"+c.zip.sha256&&a.expired===false&&a.workflow_run.id===c.run_id&&a.workflow_run.head_sha===c.run_head&&a.workflow_run.head_branch===c.branch,"whole original artifact metadata");
 return resources;
}
function bytesEqual(a,b){if(a.length!==b.length)return false;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true;}
function hexBytes(text){
 need(typeof text==="string"&&text.length%2===0&&/^[0-9a-f]*$/.test(text),"complete canonical hexadecimal bytes");
 const out=new Uint8Array(text.length/2);for(let i=0;i<out.length;i++)out[i]=parseInt(text.slice(i*2,i*2+2),16);return out;
}
function hex(raw){const alphabet="0123456789abcdef",out=new Array(raw.length);for(let i=0;i<raw.length;i++)out[i]=alphabet[raw[i]>>4]+alphabet[raw[i]&15];return out.join("");}
function slice(raw,at,length){need(Number.isSafeInteger(at)&&Number.isSafeInteger(length)&&at>=0&&length>=0&&at<=raw.length&&length<=raw.length-at,"entire bounded byte interval");return raw.subarray(at,at+length);}
function smallU64(raw,at){const n=u64(raw,at);need(n<=BigInt(Number.MAX_SAFE_INTEGER),"exact bounded integer word");return Number(n);}
function uint(raw,at,length){slice(raw,at,length);let n=0;for(let i=length-1;i>=0;i--)n=n*256+raw[at+i];need(Number.isSafeInteger(n),"safe unsigned fixed-width value");return n;}
function ascii(raw){need(raw.every(x=>x<=127),"canonical complete ASCII");let out="";for(const value of raw)out+=String.fromCharCode(value);return out;}
function zero(raw){return raw.every(x=>x===0);}
function nul(raw){const at=raw.indexOf(0);return at<0?raw:raw.subarray(0,at);}
function tarHeader(s,raw,row){
 need(raw.length>=512&&raw.length%512===0,"whole TAR header records");
 function octal(v){const text=ascii(v).replace(/\0+$/,"").trim();need(/^[0-7]+$/.test(text),"canonical original TAR octal");const n=parseInt(text,8);need(Number.isSafeInteger(n),"exact original TAR integer");return n;}
 function checksumOctal(v){const text=ascii(v);need(v.length===8&&/^[0-7]{6}\0 $/.test(text),"canonical original Python TAR checksum field");const n=parseInt(text.slice(0,6),8);need(Number.isSafeInteger(n),"exact original TAR checksum integer");return n;}
 let at=0,pax={};
 while(at<raw.length){
  const h=slice(raw,at,512);let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:h[i];
  need(checksumOctal(h.subarray(148,156))===sum&&ascii(h.subarray(257,265))==="ustar\0"+"00","complete original TAR checksum and PAX-compatible magic");
  const type=h[156],name=type===120||pax.path===undefined?s.utf8.decode(nul(h.subarray(0,100))):null,size=octal(h.subarray(124,136));at+=512;
  if(type===120){
   need(Object.keys(pax).length===0&&name==="././@PaxHeader","one original PAX extension");
   const data=slice(raw,at,size);let q=0;
   while(q<data.length){
    const space=data.indexOf(32,q);need(space>q,"complete PAX record length");const word=ascii(data.subarray(q,space));need(/^[1-9][0-9]*$/.test(word),"canonical PAX length");const length=Number(word);
    need(Number.isSafeInteger(length)&&length>space-q+2&&q+length<=data.length&&data[q+length-1]===10,"whole complete PAX extent");
    const field=s.utf8.decode(data.subarray(space+1,q+length-1)),equal=field.indexOf("=");
    need(equal>0,"PAX key/value");const key=field.slice(0,equal);need(["path","size"].includes(key)&&!Object.hasOwn(pax,key),"only original path/size PAX keys once");pax[key]=field.slice(equal+1);q+=length;
   }
   const pad=(512-size%512)%512;need(zero(slice(raw,at+size,pad)),"entire PAX alignment zero");at+=size+pad;continue;
  }
  need(type===48&&at===raw.length&&zero(h.subarray(157,257))&&zero(h.subarray(265,329))&&zero(h.subarray(345)),"one complete ordinary original regular-file header");
  need(octal(h.subarray(100,108))===row.mode&&octal(h.subarray(108,116))===0&&octal(h.subarray(116,124))===0&&octal(h.subarray(136,148))===0&&zero(h.subarray(329,337))&&zero(h.subarray(337,345)),"entire original permission/zero ownership/time/device fields");
  const actualName=pax.path===undefined?name:pax.path,actualSize=pax.size===undefined?size:Number(pax.size);
  if(pax.size!==undefined)need(/^(0|[1-9][0-9]*)$/.test(pax.size),"canonical PAX size");
  need(actualName==="evidence/"+row.path&&actualSize===row.identity.bytes,"complete original header matches full archive name/length");
  return raw.length;
 }
 need(false,"one complete final regular-file header required");
}
function wholeArchive(s,bytes,jsonFiles){
 const c=s.c,metadata=jsonFiles["original-zip/complete-archive.json"],zip=jsonFiles["current-proof/complete-ZIP-readback.json"],tar=jsonFiles["current-proof/complete-TAR-readback.json"];
 need(metadata.schema==="heptatorch.current3424.complete-attempted-native-evidence-archive.v1"&&metadata.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&eq(metadata.archive,c.gzip)&&metadata.complete_files.length===2628,"whole original gzip archive metadata");
 for(const k of["independent_every_payload_readback","all_original_payloads_unchanged"])need(metadata[k]===true,"original full archive "+k);
 for(const k of["earlier_failure_conclusions_changed","application_executed","Torch_executed","runtime_qualified"])need(metadata[k]===false,"preserved original failed archive "+k);
 need(metadata.qualification==="HOLD"&&eq(Object.keys(metadata.complete_fixed_inputs).sort(),Object.keys(c.original_source_pins).sort()),"entire original248 source identity records");
 for(const[n,p]of Object.entries(c.original_source_pins)){const got=metadata.complete_fixed_inputs[n];need(eq({bytes:got.bytes,sha256:got.sha256},p)&&got.stat.st_size===p.bytes&&(got.stat.st_mode&61440)===32768&&(got.stat.st_mode&4095)===got.mode,"complete original fixed-input physical identity record "+n);}
 need(zip.member_count===2&&eq(zip.ZIP,c.zip)&&zip.complete_ZIP_received===true&&zip.geometry.all_physical_ZIP_bytes_accounted_for===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&eq(Object.keys(zip.complete_members).sort(),[...c.zip_members].sort()),"whole strict original ZIP receipt");
 for(const[n,v]of Object.entries(zip.complete_members)){fact(v.identity,n==="complete-evidence.tar.gz"?c.gzip.bytes:c.limits.maximum_manifest_bytes,n);need(v.complete_compressed_extent===true&&v.complete_uncompressed_extent_CRC32_and_SHA256===true&&v.original_ZIP_metadata.expanded===v.identity.bytes&&v.original_ZIP_metadata.name===n,"entire original ZIP member metadata");}
 need(eq(zip.complete_members["complete-evidence.tar.gz"].identity,c.gzip),"whole fixed gzip in original ZIP");
 pin(bytes["original-zip/complete-archive.json"],zip.complete_members["complete-archive.json"].identity,"complete original ZIP metadata bytes");
 need(tar.schema==="heptatorch.current3424.link-failure.complete-tar-readback.v1"&&tar.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&eq(tar.original_archive_identity,c.gzip)&&eq(tar.complete_gzip_identity,c.gzip)&&tar.original_file_count===2628&&tar.whole_payloads_read===2628&&tar.complete_original_files.length===2628,"whole original TAR receiving proof");
 for(const k of["all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","complete_selected_independent_readbacks","uncompressed_identity_bound_by_fixed_complete_gzip"])need(tar[k]===true,"whole original TAR predicate "+k);
 for(const k of["compiler_executed","native_executed","original_failure_changed","first_linker_refusal_proven","uncompressed_identity_previously_known","all_fixed_input_payloads_independently_identified_within_TAR"])need(tar[k]===false,"original TAR scope "+k);
 need(tar.original_fixed_input_records_verified===248&&tar.qualification==="HOLD"&&eq(tar.complete_original_archive_metadata_identity,identity(bytes["original-zip/complete-archive.json"])),"whole archive metadata binding without claiming unknown individual source payload placement");
 const members=new Map();let cursor=0,previous="";
 for(let i=0;i<2628;i++){
  const row=metadata.complete_files[i],got=tar.complete_original_files[i];
  need(eq(Object.keys(row).sort(),["identity","mode","path","physical"])&&typeof row.path==="string"&&row.path>previous&&!row.path.startsWith("/")&&!row.path.includes("\\")&&!row.path.includes("\0")&&!row.path.split("/").some(x=>["",".",".."].includes(x)),"whole sorted canonical original file roster");
  previous=row.path;fact(row.identity,8589934592,row.path);need(Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=4095&&(row.physical.st_mode&61440)===32768&&(row.physical.st_mode&4095)===row.mode&&row.physical.st_size===row.identity.bytes,"original regular-file mode and physical length");
  for(const[k,v]of Object.entries(row.physical))sourceInteger(v,k);
  const h=hexBytes(got.complete_header_hex),headerBytes=tarHeader(s,h,row),pad=(512-row.identity.bytes%512)%512,next=cursor+headerBytes+row.identity.bytes+pad;
  need(eq(Object.keys(got).sort(),["alignment_bytes","archive_header_offset","complete_header_hex","next_offset","original_identity","original_mode","original_physical","path","payload_bytes","payload_offset"].sort())&&got.path===row.path&&eq(got.original_identity,row.identity)&&got.original_mode===row.mode&&eq(got.original_physical,row.physical)&&got.archive_header_offset===cursor&&got.payload_offset===cursor+headerBytes&&got.payload_bytes===row.identity.bytes&&got.alignment_bytes===pad&&got.next_offset===next,"every full original TAR record and contiguous extent");
  cursor=next;members.set(row.path,row);
 }
 const total=Math.ceil((cursor+1024)/10240)*10240;
 need(total<=8589934592&&tar.exact_uncompressed_tar_bytes===total&&tar.complete_zero_end_and_record_padding_bytes===total-cursor&&tar.complete_materialized_TAR_identity.bytes===total&&tar.complete_materialized_TAR_physical.st_size===total,"entire metadata-derived TAR extent and physical EOF");
 fact(tar.complete_materialized_TAR_identity,8589934592,"complete raw TAR identity bound through original gzip");
 need(eq(Object.keys(tar.selected_complete_originals).sort(),[...c.required_members].sort()),"all76 selected original TAR members");
 for(const n of c.required_members){const row=members.get(n);need(row&&eq(tar.selected_complete_originals[n],row.identity),"whole selected original metadata "+n);pin(bytes["original-tar/"+n],row.identity,"entire selected original "+n);}
 for(const[n,p]of Object.entries(c.known_original_pins)){need(eq(members.get(n).identity,p),"fixed independent original identity "+n);pin(bytes["original-tar/"+n],p,n);}
 return {members,archive:metadata,ZIP:zip,TAR:tar};
}
function originalBindings(s,bytes,jsonFiles){
 const c=s.c,raw=n=>bytes["original-tar/"+n],get=n=>jsonFiles["original-tar/"+n],build=get("cold/a/native/build.json"),link=build.processes[62],plan=s.plan;
 need(eq(build,s.build)&&eq(get("linker16/build.json"),s.json(s.sources[c.original_linker_build_path])),"whole received original build reports equal complete prior official log streams");
 need(build.status===c.actual_build_status&&build.error==="native tool refused: link"&&build.source_sha256===c.source.sha256&&build.units.length===62&&build.processes.length===63,"preserved entire actual first-cold failed build");
 need(link.name==="link"&&link.started===true&&link.exit_code===2&&link.stdout_EOF===true&&link.stderr_EOF===true&&link.stdout_bytes===0&&link.stderr_bytes===0&&link.timeout_seconds===120&&eq(link.environment,{PATH:""}),"original complete linker process and EOF/refusal facts");
 need(raw("cold/a/native/link.stdout").length===0&&raw("cold/a/native/link.stderr").length===0,"whole original empty stdout/stderr");pin(raw("cold/a/native/link.request.bin"),{bytes:link.input_bytes,sha256:link.input_sha256},"whole actual linker request");
 need(s.utf8.decode(raw("cold/a/native/manifest.json"))===plan.manifest_raw,"original complete manifest text");
 const argument=get("cold/a/native/complete-native-argument-derivation.json");need(eq(argument,build.actual_process_recording_derivation)&&eq(identity(raw("cold/a/native/complete-recorded-image16-builder.py")),argument.current)&&argument.all_original_native_acceptance_predicates_preserved===true,"original complete builder and exact argument derivation");
 const recovery=s.json(s.sources[c.linker_source_recovery_path]),linker=raw("linker16/linker.hepta"),admission=get("linker16/source-admission.json");
 need(s.utf8.decode(linker)===recovery.complete_source_derivation.current&&eq(identity(linker),recovery.derived)&&recovery.original_relocation_cap===32768,"entire original derived numerical linker and unchanged cap");
 need(admission.schema==="heptatorch.linker-image16.source.v1"&&admission.source_sha256===identity(linker).sha256&&admission.original_sha256===recovery.original.sha256&&admission.functions===44&&admission.unchanged_function_count===41&&admission.complete_source_inverse===true&&admission.original_object_module_stack_and_relocation_checks_preserved===true&&admission.native_executed===false,"complete original image16 source-admission report");
 pin(raw("linker16/generator-session-linker-image16"),c.linker,"whole original inert linker binary");need(eq(link.tool_identity,c.linker),"same actual rebuilt linker identity");
 need(get("custody/result.json").earlier_failure_conclusions_changed===false&&get("run.json").status===c.actual_run_status&&get("cold/result.json").status===c.actual_cold_status,"all original failure conclusions preserved");
 const proof=jsonFiles["current-proof/complete-original-report-bindings.json"],expected={
  schema:"heptatorch.current3424.link-failure-relay.original-report-bindings.v1",
  status:"PASS_COMPLETE_ORIGINAL_FAILED_REPORT_AND_TOOL_BYTES",
  complete_original_build:identity(raw("cold/a/native/build.json")),complete_actual_linker_source:identity(linker),
  complete_actual_linker_binary:link.tool_identity,complete_original_manifest:plan.manifest_identity,
  complete_actual_recorded_builder:identity(raw("cold/a/native/complete-recorded-image16-builder.py")),
  complete_original_request:identity(raw("cold/a/native/link.request.bin")),complete_original_argument_derivation:argument,complete_original_linker_source_admission:admission,
  original_failed_link_process:link,original_successful_compiler_children:62,original_fixed_input_records:248,actual_object_bytes_received:true,
  first_native_linker_refusal_proven:false,original_failure_changed:false,archived_code_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,runtime_qualified:false,qualification:"HOLD"};
 need(eq(proof,expected),"entire original binding proof independently reproduced");
 return {build,plan,original_linker:link,complete_original_report_binding:proof};
}
function cstring(raw,at){need(Number.isSafeInteger(at)&&at>=0&&at<raw.length,"complete string-table offset");const end=raw.indexOf(0,at);need(end>=at,"complete terminated symbol");return ascii(raw.subarray(at,end));}
function sourceCalls(source){
 const order=[],imported=new Set(),counts=Object.create(null);let current=null;
 for(const line of source.split(/\r?\n/)){
  if(line.startsWith("fn ")){need(current===null&&line.includes("("),"whole source function boundary");current=line.slice(3,line.indexOf("("));need(!order.includes(current),"distinct complete source function");order.push(current);if(line.endsWith("external()")){imported.add(current);current=null;}else counts[current]=Object.create(null);}
  else if(current!==null){if(line==="end")current=null;else for(const m of line.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g))counts[current][m[1]]=(counts[current][m[1]]||0)+1;}
 }
 need(current===null,"every source function consumed");return{order,imported,counts};
}
function inspectStack(s,raw,source,sections,calls){
 const [textAt,textLen]=sections[1].slice(4,6),[symAt,symLen]=sections[2].slice(4,6),[stringAt,stringLen]=sections[3].slice(4,6),[metaAt,metaLen]=sections[7].slice(4,6),[stackAt,stackLen]=sections[8].slice(4,6);
 need(ascii(slice(raw,stackAt,8))==="HIASTK03","complete original stack signature");
 const n=smallU64(raw,stackAt+16),width=smallU64(raw,stackAt+40);need(n===calls.order.length,"original stack/source function census");
 const records=[],exports={},imports={},ids=new Map(calls.order.map((name,i)=>[name,i]));
 for(let i=0;i<n;i++){
  const name=calls.order[i],at=stackAt+64+i*64,row=Array.from({length:8},(_,k)=>smallU64(raw,at+k*8)),[ordinal,offset,size,declared,symbol,imported,slots,reserved]=row;
  need(ordinal===i&&reserved===0,"entire stack record ordinal/reserved");
  const expected=[...new Set(Object.keys(calls.counts[name]||{}).filter(t=>t!==name).map(t=>{need(ids.has(t),"every original source callee declared");return ids.get(t);} ))].sort((a,b)=>a-b);
  const matrix=stackAt+64+n*64+i*width,actual=[];slice(raw,matrix,width);
  for(let j=0;j<n;j++){need((j>>3)<width,"complete stack call bitmap bounds");if(raw[matrix+(j>>3)]&(1<<(j%8)))actual.push(j);}
  need(eq(actual,expected),"entire original call bitset equals full source");
  let frame=0;
  if(!imported){
   const code=slice(raw,textAt+offset,size);need(hex(slice(code,0,4))==="554889e5","original native function prologue");let cursor=4;
   while(cursor+3<=code.length&&hex(code.subarray(cursor,cursor+3))==="4881ec"){
    const amount=uint(code,cursor+3,4);need(amount>=1&&amount<=4096&&hex(slice(code,cursor+7,4))==="488b0424","every original native stack probe");frame+=amount;cursor+=11;
   }
   need(frame===declared&&declared===(slots+2)*16+576,"all complete decoded and declared stack frames");
  }else need(!Object.hasOwn(calls.counts,name)&&declared===0&&offset===0&&size===0&&slots===0,"original complete imported stack record");
  if(symbol){need(symbol*24+24<=symLen,"complete stack symbol index");const nameAt=stringAt+uint(raw,symAt+symbol*24,4);need(cstring(raw,nameAt)===name,"original stack symbol name");(imported?imports:exports)[name]=i;}
  records.push({name,ordinal:i,offset,size,decoded_frame:frame,imported:!!imported,calls_from_source:expected,symbol,stack_record_offset:at});
 }
 return{source_sha256:identity(source).sha256,object_sha256:identity(raw).sha256,text_sha256:identity(slice(raw,textAt,textLen)).sha256,text_at:textAt,metadata_at:metaAt,metadata_bytes:metaLen,stack_at:stackAt,stack_bytes:stackLen,function_count:n,row_bytes:width,records,exports,imports};
}
function verifyObject(s,raw,source,unit,reported,ordinal,startGlobal){
 need(raw.length>=64&&raw.length<=1048576,"original complete one-MiB object bound");
 const type=uint(raw,16,2),machine=uint(raw,18,2),version=uint(raw,20,4),entry=smallU64(raw,24),phoff=smallU64(raw,32),shoff=smallU64(raw,40),flags=uint(raw,48,4),ehsize=uint(raw,52,2),phnum=uint(raw,56,2),shentsize=uint(raw,58,2),count=uint(raw,60,2),strings=uint(raw,62,2);
 need(hex(raw.subarray(0,7))==="7f454c46020101"&&[0,3].includes(raw[7])&&zero(raw.subarray(8,16))&&eq([type,machine,version,entry,phoff,flags,ehsize,phnum,shentsize,count,strings],[1,62,1,0,0,0,64,0,64,9,4]),"entire original ELF64 header");
 need(shoff>=64&&shoff+count*64===raw.length,"complete final ELF section table");
 const sections=Array.from({length:9},(_,i)=>{const at=shoff+i*64;return[uint(raw,at,4),uint(raw,at+4,4),smallU64(raw,at+8),smallU64(raw,at+16),smallU64(raw,at+24),smallU64(raw,at+32),uint(raw,at+40,4),uint(raw,at+44,4),smallU64(raw,at+48),smallU64(raw,at+56)];});
 need(sections[0].every(x=>x===0),"complete zero ELF section");
 const specs=[[1,1,6,16,0],[7,2,0,8,24],[15,3,0,1,0],[23,3,0,1,0],[33,1,0,1,0],[49,4,0,8,24],[60,1,0,8,0],[75,1,0,8,0]];
 for(let i=1;i<9;i++){const row=sections[i];need(eq([row[0],row[1],row[2],row[8],row[9]],specs[i-1])&&row[3]===0&&eq(row.slice(6,8),i===2?[3,2]:i===6?[2,1]:[0,0]),"all original section kinds/alignment/link/info");slice(raw,row[4],row[5]);}
 const content=sections.map(row=>slice(raw,row[4],row[5])),[text,symtab,stringtab,names,note,relas,interfaces,stack]=content.slice(1);
 need(text.length>0&&sections[1][4]===64&&sections[2][4]===Math.ceil((64+text.length)/8)*8&&sections[3][4]===sections[2][4]+symtab.length&&sections[4][4]===sections[3][4]+stringtab.length&&ascii(names)==="\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0.hia.interface\0.hia.stack\0"&&note.length===0&&sections[5][4]===sections[4][4]+names.length&&sections[6][4]===Math.ceil((sections[4][4]+names.length)/8)*8&&relas.length%24===0&&sections[7][4]===sections[6][4]+relas.length&&sections[8][4]===sections[7][4]+interfaces.length&&shoff===sections[8][4]+stack.length,"all original complete section offsets/extents");
 need(symtab.length>0&&symtab.length%24===0&&stringtab[0]===0&&interfaces.length>=64&&stack.length>=64,"complete original sections");
 const meta=[0,...Array.from({length:7},(_,i)=>smallU64(interfaces,(i+1)*8))];
 need(ascii(interfaces.subarray(0,8))==="HIAOBJ01"&&meta[1]===3&&meta[2]>=1&&meta[2]<=256&&meta[3]>=meta[2]&&meta[3]<=256&&meta[4]>=1&&meta[4]<=meta[2]&&meta[5]===meta[2]-meta[4]&&eq(meta.slice(6),[256,0])&&interfaces.length===64+meta[2]*256&&symtab.length/24===meta[2]+2,"entire original interface header");
 const calls=sourceCalls(source);
 need(unit.imports!==null&&typeof unit.imports==="object"&&!Array.isArray(unit.imports),"complete original imports mapping");
 need(calls.order.length===unit.signatures&&unit.signatures===meta[3]&&eq(Object.keys(calls.counts),unit.complete_defined_function_order)&&eq([...calls.imported].sort(),Object.keys(unit.imports).sort()),"whole original unit source census and exact order");
 const symbols=[],contracts=[];let stringCursor=1;
 for(let i=0;i<symtab.length/24;i++){
  const at=i*24,nameAt=uint(symtab,at,4),info=symtab[at+4],other=symtab[at+5],section=uint(symtab,at+6,2),value=u64(symtab,at+8),size=u64(symtab,at+16),name=cstring(stringtab,nameAt);
  symbols.push({ordinal:i,complete_record_hex:hex(symtab.subarray(at,at+24)),name_offset:nameAt,name,binding:info>>4,kind:info&15,visibility:other,section,value:String(value),size:String(size)});
  if(i===0)need(zero(symtab.subarray(0,24)),"complete zero symbol");
  else if(i===1)need(eq([nameAt,info,other,section,String(value),String(size)],[0,3,0,1,"0","0"]),"complete original local text symbol");
  else{
   const row=Array.from({length:32},(_,k)=>smallU64(interfaces,64+(i-2)*256+k*8)),imported=i>=meta[4]+2;
   need(row[0]===i&&row[1]===Number(imported)&&eq([info,other,section],[18,0,imported?0:1])&&nameAt===stringCursor&&/^[A-Za-z_][A-Za-z_0-9]*$/.test(name),"every original named symbol/interface");
   need(imported?value===0n&&size===0n:size>0n&&value+size<=BigInt(text.length),"every original defined/imported physical interval");
   need(row[2]<=16&&row[3]<=3&&row[4]<=15&&row[24]<calls.order.length&&row.slice(25).every(x=>x===0),"every original signature count/effect/ordinal");
   const results=[row[5],row[22],row[23]];
   need(results.every((t,j)=>j<row[3]?t>=1&&t<=16&&![6,7].includes(t):t===0)&&row.slice(6,22).every((t,j)=>j<row[2]?t>=1&&t<=15:t===0)&&calls.order[row[24]]===name,"all original parameter/result types and function ordinal");
   contracts.push({symbol_ordinal:i,name,imported,complete_record_hex:hex(interfaces.subarray(64+(i-2)*256,64+(i-1)*256)),complete_u64_words:row.map(String)});stringCursor+=name.length+1;
  }
 }
 need(stringCursor===stringtab.length&&eq(symbols.slice(2,meta[4]+2).map(x=>x.name),unit.exports)&&eq(symbols.slice(meta[4]+2).map(x=>x.name).sort(),[...calls.imported].sort()),"whole string table and all exports/imports");
 const view=inspectStack(s,raw,source,sections,calls);
 need(view.function_count===calls.order.length&&eq(Object.keys(view.exports).sort(),[...unit.exports].sort())&&eq(Object.keys(view.imports).sort(),[...calls.imported].sort()),"complete independent stack/source inspector");
 const ranges=view.records.filter(x=>!x.imported),relocations=[],actualCounts=Object.create(null);let previous=-1;
 for(let i=0;i<relas.length/24;i++){
  const at=i*24,offset=smallU64(relas,at),packed=u64(relas,at+8),kind=Number(packed&0xffffffffn),symbol=Number(packed>>32n),addend=BigInt.asIntN(64,u64(relas,at+16));
  need(offset>previous&&kind===4&&addend===-4n&&symbol>=meta[4]+2&&symbol<meta[2]+2&&offset>=1&&offset<=text.length-4&&text[offset-1]===232&&zero(text.subarray(offset,offset+4)),"every actual relocation, original call opcode and operand");
  const owners=ranges.filter(x=>x.offset<=offset-1&&offset+4<=x.offset+x.size);need(owners.length===1,"one complete actual relocation caller");
  const caller=owners[0].name,target=symbols[symbol].name;actualCounts[caller]||=Object.create(null);actualCounts[caller][target]=(actualCounts[caller][target]||0)+1;
  relocations.push({unit_ordinal:ordinal,local_relocation_ordinal:i,complete_record_hex:hex(relas.subarray(at,at+24)),text_operand_offset:offset,kind,symbol_ordinal:symbol,addend:String(addend),caller,target,complete_call_bytes_hex:hex(text.subarray(offset-1,offset+4)),global_relocation_ordinal:startGlobal+i});previous=offset;
 }
 const expectedCounts=Object.fromEntries(Object.entries(calls.counts).map(([caller,values])=>[caller,Object.fromEntries(Object.entries(values).filter(([target])=>calls.imported.has(target)).sort(([a],[b])=>a.localeCompare(b)))]));
 for(const[caller,counts]of Object.entries(expectedCounts))need(eq(actualCounts[caller]||{},counts),"every actual source caller/target multiplicity");
 need(Object.keys(actualCounts).every(n=>Object.hasOwn(expectedCounts,n)),"no extra actual relocation caller");
 const labels=["name_offset","kind","flags","address","offset","bytes","link","info","alignment","entry_bytes"];
 const sectionReports=sections.map((row,i)=>{const value={ordinal:i,name:i===0?"":cstring(names,row[0]),complete_header_hex:hex(raw.subarray(shoff+i*64,shoff+(i+1)*64)),complete_values:Object.fromEntries(labels.map((n,j)=>[n,String(row[j])])),content_identity:identity(content[i])};if(i!==1)value.complete_content_hex=hex(content[i]);return value;});
 const expected={schema:"heptatorch.current3424.link-failure.complete-original-ELF.v1",status:"PASS_COMPLETE_ORIGINAL_OBJECT_READBACK",unit:unit.name,ordinal,source_identity:identity(source),object_identity:identity(raw),complete_ELF_header_hex:hex(raw.subarray(0,64)),complete_sections:sectionReports,complete_symbols:symbols,complete_interfaces:contracts,original_inspect_stack:view,complete_relocations:relocations,relocation_count:relocations.length,complete_per_caller_external_source_counts:expectedCounts,all_actual_relocations_equal_source_multiplicities:true,original_linker_machine_instruction_decoder_replayed:false,compiler_executed:false,native_executed:false,qualification:"HOLD"};
 need(eq(reported,expected),"entire actual ELF report independently reproduced from original complete bytes");
 return startGlobal+relocations.length;
}
function longest(views){
 const exports=new Map(),edges=new Map(),weights=new Map(),parents=new Map();
 for(let u=0;u<views.length;u++)for(const[name,n]of Object.entries(views[u].exports)){need(!exports.has(name),"whole original export namespace unique");exports.set(name,u+":"+n);}
 for(let u=0;u<views.length;u++)for(let i=0;i<views[u].records.length;i++){
  const row=views[u].records[i],key=u+":"+i,targets=row.imported?[exports.get(row.name)]:row.calls_from_source.map(n=>u+":"+n);
  need(targets.every(x=>typeof x==="string"),"every original import resolved");edges.set(key,new Set(targets));weights.set(key,row.imported?0:row.decoded_frame+16);
  for(const target of new Set(targets)){if(!parents.has(target))parents.set(target,new Set());parents.get(target).add(key);}
 }
 const pending=new Map([...edges].map(([key,value])=>[key,value.size])),ready=[...pending].filter(([,n])=>n===0).map(([key])=>key),results=new Map();let at=0,maximum=0,sum=0;
 while(at<ready.length){const key=ready[at++],targets=[...edges.get(key)],value=weights.get(key)+Math.max(0,...targets.map(n=>results.get(n)));need(Number.isSafeInteger(value),"whole stack path exact");results.set(key,value);maximum=Math.max(maximum,value);for(const parent of parents.get(key)||[]){pending.set(parent,pending.get(parent)-1);if(pending.get(parent)===0)ready.push(parent);}}
 need(results.size===edges.size,"all complete original source/stack DAG nodes");
 for(const view of views)for(const row of view.records)if(!row.imported)sum+=row.decoded_frame+16;
 const sorted=[...results].sort(([a],[b])=>{const x=a.split(":").map(Number),y=b.split(":").map(Number);return x[0]-y[0]||x[1]-y[1];});
 return{maximum_path_bytes:maximum,reserved_helper_and_startup_bytes:4096,required_stack_bytes:maximum+4096,sum_all_frames_bytes:sum,per_function_path_bytes:Object.fromEntries(sorted)};
}
function wholeRequest(s,bytes,jsonFiles,binding){
 const c=s.c,request=bytes["original-tar/cold/a/native/link.request.bin"],build=binding.build,plan=binding.plan,summary=jsonFiles["current-proof/complete-original-ELF-summary.json"];
 need(request.length<=33554432&&ascii(slice(request,0,8))==="HIACGS01"&&eq([smallU64(request,8),smallU64(request,16),smallU64(request,24)],[62,4,0])&&ascii(slice(request,32,4))==="step","entire original bounded native request frame");
 let cursor=36,count=0,total=0;const intervals=[],reports=[],failures=[];
 for(let i=0;i<62;i++){
  const unit=plan.unit_roster[i],actual=build.units[i],process=build.processes[i],frame=cursor,size=smallU64(request,cursor);cursor+=8;
  const object=slice(request,cursor,size),objectIdentity=identity(object),sourceRaw=bytes["original-tar/cold/a/native/"+unit.name+".hepta"],report=jsonFiles["current-proof/"+c.complete_ELF_report_paths[i]];
  need(unit.name===actual.name&&unit.name===process.name&&process.started===true&&process.exit_code===0&&process.stdout_EOF===true&&process.stderr_EOF===true&&process.stderr_bytes===0&&eq({bytes:process.input_bytes,sha256:process.input_sha256},unit.source),"every original successful compiler child");
  need(eq(objectIdentity,{bytes:actual.object_bytes,sha256:actual.object_sha256})&&eq(objectIdentity,{bytes:process.stdout_bytes,sha256:process.stdout_sha256}),"whole actual object equals both original compiler stdout records");pin(sourceRaw,unit.source,"entire original unit source "+unit.name);
  need(report.schema==="heptatorch.current3424.link-failure.complete-original-ELF.v1"&&report.unit===unit.name&&report.ordinal===i&&eq(report.source_identity,unit.source)&&eq(report.object_identity,objectIdentity)&&report.compiler_executed===false&&report.native_executed===false&&report.qualification==="HOLD","each entire object readback identity and scope");
  if(report.status==="PASS_COMPLETE_ORIGINAL_OBJECT_READBACK")count=verifyObject(s,object,s.utf8.decode(sourceRaw),unit,report,i,count);
  else{
   need(report.status==="OBSERVED_ORIGINAL_OBJECT_READER_REFUSAL"&&report.relocation_count===null&&eq(report.complete_relocations,[])&&typeof report.error_type==="string"&&report.error_type.length>0&&typeof report.error==="string"&&report.error.length>0&&bytesEqual(hexBytes(report.complete_object_hex),object),"complete original bytes and actual reader refusal preserved");
   failures.push(unit.name);
  }
  intervals.push({ordinal:i,unit:unit.name,size_word_offset:frame,payload_offset:cursor,payload_end:cursor+size,object_identity:objectIdentity,source_identity:unit.source,relocations:report.relocation_count});cursor+=size;total+=size;reports.push(report);
 }
 need(cursor===request.length&&total+36+62*8===request.length,"every complete original ELF and every link request byte through EOF");
 let expected;
 if(failures.length){
  expected={schema:"heptatorch.current3424.link-failure.complete-original-request.v1",status:"COMPLETE_ORIGINAL_REQUEST_WITH_OBJECT_READER_REFUSALS",request_identity:identity(request),complete_request_intervals:intervals,complete_object_count:62,complete_object_bytes:total,object_reader_refusals:failures,complete_actual_relocation_count:null,original_relocation_capacity:32768,first_native_linker_refusal_proven:false,full_ELF_bytes_preserved_in_complete_link_request:true,refused_objects_preserved_in_full_hex:true,compiler_executed:false,native_executed:false,failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"};
 }else{
  const stack=longest(reports.map(x=>x.original_inspect_stack));need(eq(Object.fromEntries(Object.keys(build.stack).map(k=>[k,stack[k]])),build.stack)&&stack.required_stack_bytes<=8388608,"complete independent stack/DAG equals original actual build");
  const globals={},duplicates=[],imported=[],exported={};let symbolCount=0;const targets=new Set();let first=null;
  for(const report of reports){symbolCount+=report.complete_symbols.length;
   for(const symbol of report.complete_symbols)if(symbol.binding&&symbol.section){if(Object.hasOwn(globals,symbol.name))duplicates.push(symbol.name);globals[symbol.name]={unit:report.unit,symbol};}
   for(const row of report.complete_interfaces){const signature=row.complete_u64_words.slice(2,24);if(row.imported)imported.push([report.unit,row.name,signature]);else exported[row.name]=signature;}
   for(const row of report.complete_relocations){targets.add(row.target);if(row.global_relocation_ordinal===32768)first=row;}
  }
  const unresolved=[...targets].filter(x=>!Object.hasOwn(globals,x)).sort(),mismatches=imported.filter(([,target,signature])=>!eq(exported[target],signature)).map(([unit,target,signature])=>({unit,target,actual:signature,exporter:exported[target]||null}));
  expected={schema:"heptatorch.current3424.link-failure.complete-original-request.v1",status:"PASS_COMPLETE_ORIGINAL_REQUEST_AND_RELOCATION_READBACK",request_identity:identity(request),complete_request_intervals:intervals,complete_object_count:62,complete_object_bytes:total,complete_actual_relocation_count:count,original_relocation_capacity:32768,complete_actual_relocation_capacity_exceeded:count>32768,first_record_above_original_relocation_capacity:first,source_prediction_relocation_count:32848,actual_relocation_count_equals_previous_source_prediction:count===32848,complete_symbol_count:symbolCount,original_symbol_capacity:32768,complete_global_export_count:Object.keys(globals).length,original_global_capacity:8192,duplicate_global_names:duplicates,unresolved_relocation_targets:unresolved,complete_signature_mismatches:mismatches,original_inspect_stack_complete_result:stack,original_native_linker_exit_code:build.processes[62].exit_code,original_native_linker_stderr_bytes:build.processes[62].stderr_bytes,first_native_linker_refusal_proven:false,first_refusal_remaining_boundary:"The original native machine-instruction scanner and every earlier linker predicate have not been replayed. Complete actual relocation overflow is a necessary rejection condition, not proof that it was the first refusal.",full_ELF_bytes_preserved_in_complete_link_request:true,compiled_code_or_linker_executed:false,compiler_executed:false,native_executed:false,failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"};
 }
 need(eq(summary,expected),"entire complete request/relocation/stack summary independently reproduced");
 return summary;
}
function receive(admitted,args){
 const s=cache.get(admitted);need(s,"source admission from this exact current module instance");const c=s.c;
 need(args.expected_head==="ad357cec2b4a175bd3b5c17a06862f30879b32a1","fixed published original-failure relay head");
 const m=metadata(s,args.complete_official,args.expected_head);
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=c.limits.maximum_complete_log_bytes,"whole bounded actual relay log");
 const rows=s.transport.records(args.complete_job_log),pinned=one(rows,"PASS_COMPLETE_CURRENT3424_LINK_FAILURE_RELAY_SOURCE_PINS"),source=one(rows,"PASS_COMPLETE_FIXED_LINK_FAILURE_RELAY_SOURCE_ONLY"),execution=one(rows,"PASS_COMPLETE_FIXED_FAILED_NATIVE_ARTIFACT_BYTES_ONLY"),final=one(rows,"COMPLETE_CURRENT3424_LINK_FAILURE_RELAY_UPLOAD_FINALIZED");
 need(eq(Object.keys(pinned.complete_fixed_inputs).sort(),Object.keys(s.wfPins).sort()),"all actual workflow pins");
 for(const[n,p]of Object.entries(s.wfPins))need(eq(pinned.complete_fixed_inputs[n].identity,p),"whole actual workflow input "+n);
 need(pinned.Python_source_compilation_only===true&&pinned.original_replay_executed===false&&pinned.archived_code_executed===false&&pinned.original_production_guard_changed===false&&pinned.original_failure_preserved===true&&pinned.public_qualification==="HOLD","entire workflow source-pin scope");
 sourceReport(s,source,true);need(source.current_run===m.run.id&&source.current_head===m.run.head_sha,"actual source-only run/head");
 need(execution.schema==="heptatorch.current3424.link-failure-relay.result.v1"&&execution.current_run===m.run.id&&execution.current_head===m.run.head_sha&&execution.fixed_original_run===c.run_id&&execution.fixed_original_job===c.job_id&&execution.fixed_original_head===c.run_head&&execution.fixed_original_artifact===c.artifact_id&&execution.original_failure_preserved===true&&eq(execution.whole_fixed_ZIP,c.zip)&&eq(execution.whole_fixed_gzip,c.gzip)&&execution.whole_ZIP_received===true&&execution.all2628_original_payloads_verified===true&&execution.complete_object_count===62,"entire fixed original artifact receive result");
 for(const k of["original_report_payloads_changed","original_report_payloads_truncated","archived_code_executed","compiler_executed","linker_executed","native_executed","Torch_executed","runtime_qualified","first_native_linker_refusal_proven"])need(execution[k]===false,"complete receive-only scope "+k);
 need(execution.qualification==="HOLD","no runtime qualification transfer");
 const artifactName="current3424-complete-original-link-failure-"+m.run.id+"-"+m.run.run_attempt+(m.retried?"-retry":"");
 const finalized=m.artifacts.filter(a=>a.id===final.artifact_id);
 need(finalized.length===1&&finalized[0].name===artifactName&&final.artifact_name===artifactName&&finalized[0].size_in_bytes===final.bytes&&finalized[0].digest==="sha256:"+final.sha256&&final.read_only_receive_step_outcome==="success"&&final.original_failure_preserved===true&&final.original_replay_reexecuted===false&&final.original_production_guard_changed===false&&final.native_qualification_claimed===false,"whole finalized relay artifact");
 const population=binaryPopulation(rows,s.expected,c.limits.maximum_encoded_characters);
 need(rows.length-population.rows.length===4,"all non-binary actual JSON records explicitly bound");
 const er=execution.complete_export;
 need(eq(Object.keys(er).sort(),["complete_streams","complete_original_TAR_files","complete_original_ZIP_metadata_files","complete_ELF_reports","complete_export_raw_bytes","complete_encoded_characters","complete_export_inventory","complete_12_field_chunks","chunk_characters","all_capacities_checked_before_first_chunk","no_original_payload_truncated"].sort())&&er.complete_streams===152&&er.complete_original_TAR_files===76&&er.complete_original_ZIP_metadata_files===1&&er.complete_ELF_reports===62&&er.complete_encoded_characters===population.encoded&&er.complete_12_field_chunks===population.rows.length&&er.chunk_characters===16384&&er.all_capacities_checked_before_first_chunk===true&&er.no_original_payload_truncated===true,"all exact original export receipt fields");
 const bytes={},jsonFiles={},texts={},receipts={};
 function decode(row,p){
  fact(p,c.limits.maximum_member_bytes,row.member);
  const got=s.transport.decodeChunks(population.rows,row.member,row.role,p,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.limits.maximum_member_bytes,maximumEncodedCharacters:c.limits.maximum_encoded_characters});
  bytes[row.member]=got.bytes;receipts[row.member]=got.proof;
  if(row.member.endsWith(".json")){const text=s.utf8.decode(got.bytes);pin(text,p,row.member);texts[row.member]=text;jsonFiles[row.member]=s.json(text);}
  return got.bytes;
 }
 const last=s.expected[151];decode(last,er.complete_export_inventory);
 const inv=jsonFiles[last.member];
 need(inv.schema==="heptatorch.current3424.link-failure-relay.inventory.v1"&&inv.status==="COMPLETE_FIXED_ORIGINAL_LINK_FAILURE_STREAM_INVENTORY"&&inv.original_run===c.run_id&&inv.original_job===c.job_id&&inv.original_head===c.run_head&&inv.original_artifact===c.artifact_id&&eq(inv.original_ZIP,c.zip)&&eq(inv.original_gzip,c.gzip)&&inv.complete_original_TAR_file_count===76&&inv.complete_original_ZIP_metadata_files===1&&inv.complete_object_reports===62&&inv.complete_stream_count_including_inventory===152&&inv.complete_streams.length===151,"whole fixed152-stream inventory");
 for(const k of["all2628_original_payloads_and_headers_verified","all248_original_input_records_verified","all62_complete_unit_sources_and_all62_ELF_bytes_transmitted"])need(inv[k]===true,"entire received inventory proof "+k);
 for(const k of["original_report_payloads_changed","original_report_payloads_truncated","complete_raw_TAR_transmitted","complete_original_ZIP_transmitted","archived_code_executed","compiler_executed","linker_executed","native_executed","Torch_executed","first_native_linker_refusal_proven","original_failure_reclassified"])need(inv[k]===false,"precise inventory scope "+k);
 need(inv.qualification==="HOLD","inventory qualification stays HOLD");
 for(let i=0;i<151;i++){const row=inv.complete_streams[i],expected=s.expected[i];need(eq(Object.keys(row).sort(),["member","role","origin","original_member","identity"].sort()),"all original inventory fields");for(const[k,v]of Object.entries(expected))need(row[k]===v,"exact original stream order/name/role");decode(expected,row.identity);}
 const total=Object.values(bytes).reduce((sum,b)=>sum+b.length,0);
 need(total===er.complete_export_raw_bytes&&total<=c.limits.maximum_total_export_bytes&&total-bytes[last.member].length===inv.complete_export_raw_bytes_excluding_inventory,"all complete received bytes counted exactly");
 need(c.required_members.reduce((sum,n)=>sum+bytes["original-tar/"+n].length,0)<=c.limits.maximum_selected_original_bytes,"all selected original files retain the original aggregate64MiB bound");
 const archive=wholeArchive(s,bytes,jsonFiles),binding=originalBindings(s,bytes,jsonFiles);
 const custody=jsonFiles["current-proof/complete-official-custody.json"];
 for(const moment of["before","after"]){const values=Object.fromEntries(["run","jobs","artifacts"].map(k=>[k,jsonFiles["current-proof/official/"+moment+"/"+k+".json"]]));officialOriginal(c,values);need(eq(values,custody[moment]),"all complete original official responses bind custody");}
 const expectedCustody={schema:"heptatorch.current3424.link-failure-relay.official-custody.v1",before:custody.before,after:custody.after,every_original_record_unchanged:true,fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,actual_original_conclusion:"failure",archived_code_executed:false,native_reexecuted:false,compiler_reexecuted:false,linker_reexecuted:false,original_failure_changed:false,qualification:"HOLD"};
 need(eq(custody,expectedCustody)&&eq(custody.before,custody.after),"entire original official metadata unchanged");
 const sourceReceiving=jsonFiles["current-proof/source-admission/source-proof.json"];sourceReport(s,sourceReceiving,false);
 need(sourceReceiving.current_run===m.run.id&&sourceReceiving.current_head===m.run.head_sha,"receiving mode actual source provenance");
 const summary=wholeRequest(s,bytes,jsonFiles,binding);
 need(execution.actual_ELF_summary_status===summary.status&&execution.complete_actual_relocation_count===summary.complete_actual_relocation_count&&eq(execution.complete_original_request,summary.request_identity),"final result binds complete independently decoded actual ELF/request summary");
 const report={schema:"heptatorch.current3424.link-failure.complete-host-receipt.v1",status:"PASS_COMPLETE_FIXED_FAILED_NATIVE_ARTIFACT_BYTES_ONLY",actual_receiving_run:m.run.id,actual_receiving_job:m.job.id,actual_receiving_head:m.run.head_sha,actual_receiving_conclusion:m.run.conclusion,complete_official_metadata:m.raw_identities,complete_actual_log:identity(args.complete_job_log),fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,complete_fixed_ZIP:c.zip,complete_fixed_gzip:c.gzip,complete_original_TAR_files:76,complete_original_ZIP_metadata_files:1,complete_ELF_reports:62,complete_streams:152,complete_received_bytes:total,complete_encoded_characters:population.encoded,complete_payload_receipts:receipts,complete_received_original_report_bindings:binding.complete_original_report_binding,complete_independently_decoded_ELF_summary:summary,whole_original_archive_received_by_CI:true,whole_original_archive_received_by_host:false,all_152_streams_received_in_original_order:true,original2628_payload_receipts_received:true,original2628_raw_payloads_received_by_host:false,original248_source_identity_records_received:true,all_original248_source_payloads_identified_within_TAR:false,archived_code_executed:false,Python_executed_by_host:false,compiler_reexecuted:false,linker_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,first_native_linker_refusal_proven:false,original_failure_preserved:true,public_qualification:"HOLD",complete_retained_current_artifact:finalized[0]};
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
 return{schema:"heptatorch.current3424.link-failure.host-controls.v1",status:"PASS_COMPLETE_LINK_FAILURE_SOURCE_AND_ORIGINAL_GENERIC_ORDER_REFUSALS_ONLY",positive_count:positives,rejection_count:rejects.length,complete_rejections:rejects,complete_source_admission:admitted,generic_envelopes_not_decompressed:true,actual_original_report_positive_received:false,Python_executed:false,native_executed:false,public_qualification:"HOLD"};
}
async function restoreAcceptedPayloadBytes(admitted,args,consume){
 const s=cache.get(admitted);need(s,"same admitted instance for accepted payload restoration");need(typeof consume==="function","explicit complete-byte custody consumer");
 const successfulPin=pin(args.complete_successful_receipt,{bytes:342726,sha256:"b1304b2fcdae46fba498811e8b8ab39a610fd956df28da9b6d2ec5dc905bde23"},"complete already-successful strict152 receipt");
 const accepted=s.json(args.complete_successful_receipt);
 need(accepted.status==="PASS_COMPLETE_FIXED_FAILED_NATIVE_ARTIFACT_BYTES_ONLY"&&accepted.complete_streams===152&&accepted.all_152_streams_received_in_original_order===true,"fixed completed original full acceptance");
 need(accepted.actual_receiving_head==="ad357cec2b4a175bd3b5c17a06862f30879b32a1"&&accepted.fixed_original_artifact===17251502116,"same sole original receiving event and artifact");
 const official=metadata(s,args.complete_official,accepted.actual_receiving_head);
 need(eq(official.raw_identities,accepted.complete_official_metadata),"all original official raw bytes unchanged");
 const logPin=pin(args.complete_job_log,accepted.complete_actual_log,"same complete original accepted log");
 const rows=s.transport.records(args.complete_job_log),execution=one(rows,"PASS_COMPLETE_FIXED_FAILED_NATIVE_ARTIFACT_BYTES_ONLY");
 need(execution.current_run===official.run.id&&execution.current_head===official.run.head_sha&&execution.fixed_original_artifact===s.c.artifact_id,"same complete original producer context");
 const population=binaryPopulation(rows,s.expected,s.c.limits.maximum_encoded_characters);
 need(population.encoded===accepted.complete_encoded_characters&&population.encoded===execution.complete_export.complete_encoded_characters&&rows.length-population.rows.length===4,"unchanged full152 transport population and encoded global bound");
 const receipts=accepted.complete_payload_receipts;
 need(receipts!==null&&typeof receipts==="object"&&!Array.isArray(receipts)&&Object.keys(receipts).length===152,"all152 accepted exact byte identities");
 let expectedBytes=0,expectedChunks=0;
 for(const expected of s.expected){const p=receipts[expected.member];need(p&&p.member===expected.member&&p.role===expected.role,"same original ordered stream definition");fact(p.complete_identity,s.c.limits.maximum_member_bytes,expected.member);expectedBytes+=p.complete_identity.bytes;expectedChunks+=p.chunks;}
 need(expectedBytes===accepted.complete_received_bytes&&expectedBytes===74451873&&expectedChunks===population.rows.length,"entire previously accepted raw byte and chunk population");
 need(Array.isArray(args.members)&&new Set(args.members).size===args.members.length&&args.members.every(n=>typeof n==="string"&&Object.prototype.hasOwnProperty.call(receipts,n)),"distinct exact previously accepted restoration targets");
 const preserved=[];
 for(const member of args.members){
  const expected=receipts[member],decoded=s.transport.decodeChunks(population.rows,member,expected.role,expected.complete_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:s.c.limits.maximum_member_bytes,maximumEncodedCharacters:s.c.limits.maximum_encoded_characters});
  need(eq(decoded.proof,expected),"complete original compressed/raw/EOF/12-field proof equals successful receipt for "+member);
  const stored=await consume({member,original_identity:expected.complete_identity,complete_accepted_transport_proof:expected,bytes:decoded.bytes});
  preserved.push({member,original_identity:expected.complete_identity,complete_stored_stream:stored});
 }
 return{schema:"heptatorch.current3424.previously-accepted-byte-custody-restoration.v1",status:"PASS_SELECTED_ALREADY_ACCEPTED_ORIGINAL_BYTES_RESTORED",complete_successful_receipt:successfulPin,complete_original_log:logPin,complete_original_official:official.raw_identities,entire_original_transport_stream_count:152,entire_original_transport_chunks:population.rows.length,entire_original_encoded_characters:population.encoded,entire_original_accepted_bytes:expectedBytes,complete_restored_streams:preserved,full_strict152_reexecuted:false,ELF_verifier_reexecuted:false,compiler_reexecuted:false,linker_reexecuted:false,native_reexecuted:false,original_native_failure_preserved:true,first_native_linker_refusal_proven:false,qualification:"HOLD"};
}
return Object.freeze({admitSources,receive,controls,restoreAcceptedPayloadBytes});
}
