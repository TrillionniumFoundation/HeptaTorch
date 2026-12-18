function createAffinity3434GateReportHost(identity) {
"use strict";
const NS="tools/affinity3434_application_reports_gate_v1";
const RECEIVING_HEAD="7e2ef959889d50360537aec4c8d26d58417471f3";
const RECEIVING_RUN=50394965219;
const PINS={
  "tools/affinity3434_application_reports_gate_v1/receive.py": {
    "bytes": 38878,
    "sha256": "6f041de031a0a98748fc66cd872cf1f8bb513be000c6dcf26969ca3d2a8935f2"
  },
  "tools/affinity3434_application_reports_gate_v1/archive_reader.py": {
    "bytes": 15685,
    "sha256": "60903bd20ae20acb792756d66450f413daa82d77a037720094fea1049a06c47e"
  },
  "tools/affinity3434_application_reports_gate_v1/original_zip_receiver.py": {
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  "tools/affinity3434_application_reports_gate_v1/original_download_codec.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/affinity3434_application_reports_gate_v1/original_archive.py": {
    "bytes": 8722,
    "sha256": "56987dfdd33abf224291d6a43d6376ced00cdfdfceae7066022e01adc8771580"
  },
  "tools/affinity3434_application_reports_gate_v1/original_archive_common.py": {
    "bytes": 6136,
    "sha256": "b18faa8ca7aee08517f4854a93590800990594999705a79359e87f131ccc1b55"
  },
  "tools/affinity3434_application_reports_gate_v1/original_join.py": {
    "bytes": 32871,
    "sha256": "d8cc34b9d04b13ddd19dd57c57b08d64f62b0f76f640bffddd978b22e5658037"
  },
  "tools/affinity3434_application_reports_gate_v1/original_workflow.json": {
    "bytes": 77633,
    "sha256": "5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"
  },
  "tools/affinity3434_application_reports_gate_v1/original_gate_contract.json": {
    "bytes": 47589,
    "sha256": "5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11"
  },
  "tools/affinity3434_application_reports_gate_v1/original-run.json": {
    "bytes": 13820,
    "sha256": "ad610a6229d09ce7af90142ef4e62bfca79758963e8262b5b6203324eb83c078"
  },
  "tools/affinity3434_application_reports_gate_v1/original-jobs.json": {
    "bytes": 9378,
    "sha256": "2064e3b8e186f6d88b429b61625854a05273bd06855bae723e4dbd302b22d857"
  },
  "tools/affinity3434_application_reports_gate_v1/original-artifacts.json": {
    "bytes": 794,
    "sha256": "2ede61e6bd83194a0657dcdd71e5929b7c6cdb728649393392958960d39c9573"
  },
  "tools/affinity3434_application_reports_gate_v1/archive-derivation.json": {
    "bytes": 18222,
    "sha256": "e2025473e1112aeb3e4594e3ee9e4d852fe85f0ea6ca9559f9cf87c2893dc7f2"
  },
  "tools/affinity3434_application_reports_gate_v1/source-contract.json": {
    "bytes": 19290,
    "sha256": "f5baf6b9cff04e6dd917418498413910987d56a088e94bff13c130e6821fa9b9"
  },
  "tools/affinity3434_application_reports_gate_v1/README.md": {
    "bytes": 5831,
    "sha256": "573423b921d6bfc6bad948dcae8ede6cbf40e8b4266b695f3d97c8cbc18e6d56"
  },
  "tools/affinity3434_application_reports_gate_v1/source-lock.json": {
    "bytes": 3051,
    "sha256": "c18049a396981e723c880e447a0a80b8a266306de18e45f3663e684e037aee97"
  },
  ".github/workflows/hia-affinity3434-gate-report-receipt.yml": {
    "bytes": 9790,
    "sha256": "b40f54a7300d19c5d304d9483c1d8059af8a6a1e0ec7de563fd7b40260c91c3f"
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
  "tools/whole_payload_host_v2/dependencies.json": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "tools/whole_payload_host_v2/streaming-sha256.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  }
};
for (const v of Object.values(PINS)) Object.freeze(v);
Object.freeze(PINS);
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

function sourceInteger(x,name){if(Number.isSafeInteger(x))return BigInt(x);need(x&&Object.keys(x).join(",")==="exact_integer"&&/^-?(0|[1-9][0-9]*)$/.test(x.exact_integer),"exact physical integer "+name);return BigInt(x.exact_integer);}

function bytesEqual(a,b){if(a.length!==b.length)return false;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true;}

function hexBytes(text){
 need(typeof text==="string"&&text.length%2===0&&/^[0-9a-f]*$/.test(text),"complete canonical hexadecimal bytes");
 const out=new Uint8Array(text.length/2);for(let i=0;i<out.length;i++)out[i]=parseInt(text.slice(i*2,i*2+2),16);return out;
}

function hex(raw){const alphabet="0123456789abcdef",out=new Array(raw.length);for(let i=0;i<raw.length;i++)out[i]=alphabet[raw[i]>>4]+alphabet[raw[i]&15];return out.join("");}

function slice(raw,at,length){need(Number.isSafeInteger(at)&&Number.isSafeInteger(length)&&at>=0&&length>=0&&at<=raw.length&&length<=raw.length-at,"entire bounded byte interval");return raw.subarray(at,at+length);}

function ascii(raw){need(raw.every(x=>x<=127),"canonical complete ASCII");let out="";for(const value of raw)out+=String.fromCharCode(value);return out;}

function zero(raw){return raw.every(x=>x===0);}

function nul(raw){const at=raw.indexOf(0);return at<0?raw:raw.subarray(0,at);}

function tarHeader(s,raw,row){
 need(raw.length>=512&&raw.length%512===0,"whole TAR header records");
 function octal(v){const text=ascii(v).replace(/\0+$/,"").trim();need(/^[0-7]+$/.test(text),"canonical original TAR octal");const n=parseInt(text,8);need(Number.isSafeInteger(n),"exact original TAR integer");return n;}
 let at=0,pax={};
 while(at<raw.length){
  const h=slice(raw,at,512);let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:h[i];
  need(octal(h.subarray(148,156))===sum&&ascii(h.subarray(257,265))==="ustar\0"+"00","complete original TAR checksum and PAX-compatible magic");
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
  need(octal(h.subarray(100,108))===row.mode&&octal(h.subarray(108,116))===0&&octal(h.subarray(116,124))===0&&octal(h.subarray(136,148))===0&&octal(h.subarray(329,337))===0&&octal(h.subarray(337,345))===0,"entire original permission/zero ownership/time/device fields");
  const actualName=pax.path===undefined?name:pax.path,actualSize=pax.size===undefined?size:Number(pax.size);
  if(pax.size!==undefined)need(/^(0|[1-9][0-9]*)$/.test(pax.size),"canonical PAX size");
  need(actualName==="evidence/"+row.path&&actualSize===row.identity.bytes,"complete original header matches full archive name/length");
  return raw.length;
 }
 need(false,"one complete final regular-file header required");
}

function relative(name) {
 need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")
  &&!name.split("/").some(x=>x===""||x==="."||x===".."),"canonical complete relative path");
 return name;
}
function textCompare(a,b) {
 const x=Array.from(a,c=>c.codePointAt(0)),y=Array.from(b,c=>c.codePointAt(0));
 for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]<y[i]?-1:1;
 return x.length<y.length?-1:x.length>y.length?1:0;
}
function admitSources(input) {
 need(input&&eq(Object.keys(input).sort(),Object.keys(PINS).sort()),"all and only complete gate receiver source inputs");
 const sources={};for(const [name,want]of Object.entries(PINS)){need(typeof input[name]==="string","entire source text "+name);pin(input[name],want,name);sources[name]=input[name];}
 const parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])(),json=raw=>parse(raw).value;
 const deps=json(sources["tools/whole_payload_host_v2/dependencies.json"]),codec=new Function(deps.codec.source)();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
 const c=json(sources[NS+"/source-contract.json"]),lock=json(sources[NS+"/source-lock.json"]),workflow=json(sources[c.current_workflow]);
 need(c.schema==="heptatorch.affinity3434.application-gate.source-contract.v1"&&c.run_id===50383691952&&c.job_id===155442972568&&c.artifact_id===17268435533&&c.run_head==="39a1718248241ca58634e7f2abaada5dd75f2bfc","fixed one original gate origin");
 need(eq(c.zip,{bytes:171068066,sha256:"4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7"})&&eq(c.zip_members,["complete-evidence.tar.gz","complete-archive.json"]),"exact whole ZIP and complete member census");
 need(c.limits.maximum_encoded_characters===16777216&&c.limits.maximum_total_export_bytes===100663296&&c.limits.maximum_member_bytes===16777216&&c.limits.maximum_selected_original_bytes===67108864&&c.limits.maximum_tar_bytes===8589934592&&c.limits.chunk_characters===16384,"all actual fixed whole-byte ceilings");
 for(const[name,want]of Object.entries(lock.files))pin(sources[name],want,"entire locked source "+name);
 need(Object.keys(lock.files).length===15&&workflow.jobs.receive.steps.length===5&&workflow.jobs.receive["timeout-minutes"]===30&&eq(workflow.permissions,{contents:"read",actions:"read"}),"all complete source/producer interfaces");
 const workflowPins={...lock.files,[NS+"/source-lock.json"]:identity(sources[NS+"/source-lock.json"])};
 const match=workflow.jobs.receive.steps[1].run.match(/\npins=(\{[\s\S]*?\})\nroot=/);
 need(match&&eq(json(match[1]),workflowPins),"entire independent workflow source-pin dictionary");
 for(const i of[1,2])need(workflow.jobs.receive.steps[i].run.includes(identity(sources[NS+"/source-lock.json"]).sha256),"same fixed source lock in both producer stages");
 const originalWorkflow=json(sources[NS+"/original_workflow.json"]),originalGate=json(sources[NS+"/original_gate_contract.json"]);
 need(eq(originalGate.candidate,c.source)&&originalGate.functions===3434&&originalGate.units===62&&originalGate.cold_builds===2,"same actual original source and native gate");
 const frozen={run:json(sources[NS+"/original-run.json"]),jobs:json(sources[NS+"/original-jobs.json"]),artifacts:json(sources[NS+"/original-artifacts.json"])};
 const s={sources,c,lock,workflow,workflowPins,originalWorkflow,originalGate,frozen,parse,json,transport,utf8};
 originalMetadata(s,frozen);
 const report=Object.freeze({schema:"heptatorch.affinity3434.application-gate.host-source-admission.v1",status:"PASS_COMPLETE_FIXED_GATE_REPORT_HOST_SOURCES_ONLY",complete_input_count:Object.keys(PINS).length,complete_inputs:PINS,original_archive_received:false,Python_executed:false,native_executed:false,qualification:"HOLD"});
 cache.set(report,s);return report;
}
function originalMetadata(s,values) {
 const c=s.c,run=values.run,jobs=values.jobs,arts=values.artifacts;
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.repository.full_name===c.repository&&run.head_repository.full_name===c.repository&&run.repository.id===c.repository_id&&run.head_repository.id===c.repository_id&&run.workflow_id===c.workflow_id&&run.run_attempt===1&&run.event==="push"&&run.head_branch===c.branch&&run.path===c.original_workflow,"whole original source run");
 const valid=(x)=>(x.status==="in_progress"&&x.conclusion===null)||(x.status==="completed"&&x.conclusion==="failure");
 need(valid(run)&&jobs.total_count===1&&jobs.jobs.length===1,"truthful unfinished or failed parent with one complete job");
 const job=jobs.jobs[0];need(job.id===c.job_id&&job.run_id===c.run_id&&job.head_sha===c.run_head&&job.run_attempt===1&&job.name==="native"&&job.head_branch===c.branch&&valid(job),"whole original producing job");
 need(new Set(job.steps.map(x=>x.number)).size===job.steps.length,"unique complete official original steps");
 const by=new Map(job.steps.map(x=>[x.number,x]));
 for(let i=0;i<c.original_core_step_names.length;i++)need(by.get(i+1)?.name===c.original_core_step_names[i],"all original core step names");
 for(const expected of c.already_completed_steps)need(eq(by.get(expected.number),expected),"all original completed outcomes/time records unchanged");
 need(Number.isSafeInteger(arts.total_count)&&arts.total_count===arts.artifacts.length&&arts.total_count>=1&&arts.total_count<=4&&new Set(arts.artifacts.map(x=>x.id)).size===arts.total_count,"complete original artifact page may gain its other three siblings");
 for(const a of arts.artifacts)need(c.possible_original_artifact_names.includes(a.name)&&a.workflow_run.id===c.run_id&&a.workflow_run.head_sha===c.run_head,"only original workflow artifact origins");
 need(eq(arts.artifacts.filter(x=>x.id===c.artifact_id),[c.complete_fixed_artifact]),"entire fixed finalized original gate artifact");
 if(values.artifact!==undefined)need(eq(values.artifact,c.complete_fixed_artifact),"entire direct original artifact endpoint");
 return {run_status:run.status,run_conclusion:run.conclusion,job_status:job.status,job_conclusion:job.conclusion,complete_gate_artifact:c.complete_fixed_artifact,application_step_outcomes:Object.fromEntries([21,22,23,24].map(n=>[String(n),by.get(n).conclusion])),original_artifact_count:arts.total_count};
}

function receivingMetadata(s,raw) {
 need(raw&&eq(Object.keys(raw).sort(),["artifacts","jobs","run"]),"three complete terminal receiving resources");
 for(const v of Object.values(raw))need(typeof v==="string"&&identity(v).bytes<=33554432,"bounded complete official receiving metadata");
 const run=s.json(raw.run),jobs=s.json(raw.jobs),arts=s.json(raw.artifacts);
 need(run.id===RECEIVING_RUN&&run.id!==s.c.run_id&&run.repository.full_name===s.c.repository&&run.head_repository.full_name===s.c.repository&&run.path===s.c.current_workflow&&run.head_sha===RECEIVING_HEAD&&run.status==="completed"&&run.conclusion==="success"&&run.run_attempt===1&&run.event==="push"&&run.head_branch==="hia/continuation-20261215"&&run.workflow_id===459778601&&run.repository.id===1458991568&&run.head_repository.id===1458991568,"one actual successful distinct finalized gate receiver run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"complete single receiving job page");const job=jobs.jobs[0];
 need(job.run_id===run.id&&job.head_sha===RECEIVING_HEAD&&job.run_attempt===1&&job.name==="receive"&&job.status==="completed"&&job.conclusion==="success","whole actual successful receiving job");
 const names=["Set up job",...s.workflow.jobs.receive.steps.map(x=>x.name),"Post "+s.workflow.jobs.receive.steps[0].name,"Complete job"];
 need(names.length===8&&job.steps.length===8,"all eight complete actual receiving steps");
 let previous=0;for(let i=0;i<names.length;i++){const step=job.steps[i];need(step.name===names[i]&&step.status==="completed"&&step.conclusion==="success"&&Number.isSafeInteger(step.number)&&step.number>previous,"entire successful actual step in order");previous=step.number;}
 need(arts.total_count===1&&arts.artifacts.length===1,"one complete receiving output artifact");const artifact=arts.artifacts[0];
 need(artifact.name==="affinity3434-gate-reports-"+run.id+"-1"&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===RECEIVING_HEAD&&artifact.expired===false&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&artifact.size_in_bytes<=2147483648&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"exact finalized complete receiving report artifact");
 return {run,job,artifact,complete_raw_identities:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,identity(v)]))};
}
function sourceReceipt(s,value,m) {
 need(value.schema==="heptatorch.affinity3434.application-gate.source-admission.v1"&&value.status==="PASS_COMPLETE_FIXED_GATE_REPORT_RECEIVER_SOURCE_ONLY"&&value.current_run===m.run.id&&value.current_head===m.run.head_sha,"complete actual source admission");
 need(eq(value.source_lock,identity(s.sources[NS+"/source-lock.json"]))&&eq(value.complete_workflow,identity(s.sources[s.c.current_workflow])),"complete actual lock/workflow identities");
 need(eq(Object.keys(value.complete_fixed_inputs).sort(),Object.keys(s.lock.files).sort()),"all actual fixed source inputs");
 for(const[name,id]of Object.entries(s.lock.files)){need(eq(value.complete_fixed_inputs[name].identity,id),"whole actual source identity");const f=value.complete_fixed_inputs[name].physical;need(f&&eq(Object.keys(f).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&Object.values(f).every(v=>typeof v==="string"&&/^[0-9]+$/.test(v))&&BigInt(f.st_size)===BigInt(id.bytes)&&BigInt(f.st_nlink)===1n&&(BigInt(f.st_mode)&61440n)===32768n,"complete exact physical source integer strings");}
 const l=s.json(s.sources[NS+"/archive-derivation.json"]);
 need(eq(value.archive_reader_complete_derivation,{original:l.input,received:l.output,edits:2,complete_forward_and_both_inverses:true}),"complete actual archive reader inverse receipt");
 need(eq(value.original_snapshot_observation,originalMetadata(s,s.frozen)),"whole source admission frozen official snapshot");
 for(const k of["original_ZIP_received","generic_controls_reexecuted","archived_code_executed","compiler_executed","native_executed","Torch_executed","original_qualifiers_reexecuted","original_application_outcomes_changed","runtime_qualified"])need(value[k]===false,"actual source-only boundary "+k);
 need(value.Python_source_compiled===true&&value.qualification==="HOLD","actual source syntax scope only");
}
function completeSourceRecords(s,archive) {
 const oldNS="tools/current_runtime/legacy_f32_leaf202_affinity_native3434_v1", suffix=oldNS+"/contract.json";
 const keys=Object.keys(archive.complete_fixed_inputs),matches=keys.filter(k=>k.endsWith("/"+suffix));
 need(matches.length===1,"one actual original complete gate contract path");
 const root=matches[0].slice(0,-suffix.length);
 need(root.startsWith("/")&&root.endsWith("/")&&!root.includes("\\")&&!root.includes("\0"),"canonical actual source workspace");
 const expected={};
 for(const [prefix,field]of [[root+".toolchain/public32-fixed-base/","base_inputs"],[root+oldNS+"/","local_inputs"],[root,"repository_inputs"]])
  for(const [path,p]of Object.entries(s.originalGate[field])){relative(path);need(!Object.hasOwn(expected,prefix+path),"unique original fixed source input");expected[prefix+path]=p;}
 expected[root+suffix]=identity(s.sources[NS+"/original_gate_contract.json"]);
 need(eq(Object.keys(expected).sort(),keys.sort()),"complete original source roster from full original contract");
 for(const [path,p]of Object.entries(expected)){
  const got=archive.complete_fixed_inputs[path];
  need(eq({bytes:got.bytes,sha256:got.sha256},p)&&Number.isSafeInteger(got.mode)&&got.mode>=0&&got.mode<=4095&&got.stat.st_size===p.bytes&&(got.stat.st_mode&61440)===32768&&(got.stat.st_mode&4095)===got.mode,"every original complete source identity and mode "+path);
  for(const [k,v]of Object.entries(got.stat))sourceInteger(v,k);
 }
 return {actual_source_workspace:root,complete_fixed_source_record_count:keys.length,complete_original_source_pins:expected,individual_source_payload_locations_claimed:false};
}

function archiveProof(s,bytes,values) {
 const c=s.c,archive=values["complete-archive.json"],zip=values["complete-ZIP-readback.json"],tar=values["complete-TAR-readback.json"];
 need(eq(Object.keys(archive).sort(),["schema","status","archive","complete_files","independent_every_payload_readback","all_original_payloads_unchanged","complete_fixed_inputs","earlier_failure_conclusions_changed","application_executed","Torch_executed","runtime_qualified","qualification"].sort()),"all complete original archive fields");
 need(archive.schema==="heptatorch.current3434_affinity.complete-attempted-native-evidence-archive.v1"&&archive.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&archive.qualification==="HOLD","original complete custody manifest");
 for(const k of["independent_every_payload_readback","all_original_payloads_unchanged"])need(archive[k]===true,"original full custody predicate "+k);
 for(const k of["earlier_failure_conclusions_changed","application_executed","Torch_executed","runtime_qualified"])need(archive[k]===false,"preserved original custody scope "+k);
 fact(archive.archive,c.limits.maximum_outer_member_bytes,"entire manifest-bound gzip");
 const fixedSources=completeSourceRecords(s,archive),rows=archive.complete_files;
 need(Array.isArray(rows)&&rows.length>0&&rows.length<=c.limits.maximum_original_file_count,"actual complete original file count");
 need(zip.schema==="heptatorch.guarded2487.pure-values.complete-fixed-ZIP-readback.v1"&&zip.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&zip.member_count===2&&eq(zip.ZIP,c.zip)&&zip.complete_ZIP_received===true&&zip.geometry.all_physical_ZIP_bytes_accounted_for===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&eq(Object.keys(zip.complete_members).sort(),[...c.zip_members].sort()),"whole fixed ZIP reader receipt");
 for(const[name,v]of Object.entries(zip.complete_members)){fact(v.identity,c.limits.maximum_outer_member_bytes,name);need(v.complete_compressed_extent===true&&v.complete_uncompressed_extent_CRC32_and_SHA256===true&&v.original_ZIP_metadata.expanded===v.identity.bytes&&v.original_ZIP_metadata.name===name,"whole original ZIP member receipt");}
 need(eq(zip.complete_members["complete-evidence.tar.gz"].identity,archive.archive),"complete gzip equals whole original manifest identity");
 pin(bytes["complete-archive.json"],zip.complete_members["complete-archive.json"].identity,"whole original archive manifest payload");
 for(const k of["archived_code_executed","compiler_executed","native_executed","actual_Torch_executed","original_source_gate_reexecuted","original_join_reexecuted","original_failure_reclassified","original_guard_predicate_outcomes_inferred"])need(zip[k]===false,"old ZIP receipt scope "+k);
 need(zip.public_qualification==="HOLD","no ZIP qualification transfer");
 const tarKeys=["schema","status","original_archive_identity","original_file_count","exact_uncompressed_tar_bytes","complete_original_files","selected_complete_originals","complete_zero_end_and_record_padding_bytes","whole_payloads_read","all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","compiler_executed","native_executed","original_failure_changed","first_linker_refusal_proven","qualification","complete_gzip_identity","complete_materialized_TAR_identity","complete_materialized_TAR_physical","complete_selected_independent_readbacks","uncompressed_identity_previously_known","uncompressed_identity_bound_by_fixed_complete_gzip"];
 need(eq(Object.keys(tar).sort(),tarKeys.sort())&&tar.schema==="heptatorch.affinity3434.application-gate.complete-tar-readback.v1"&&tar.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&tar.original_file_count===rows.length&&tar.whole_payloads_read===rows.length&&tar.complete_original_files.length===rows.length&&eq(tar.original_archive_identity,archive.archive)&&eq(tar.complete_gzip_identity,archive.archive),"all original TAR proof fields and exact actual census");
 for(const k of["all_headers_and_PAX_bytes_equal","all_payload_SHA256_equal","complete_TAR_EOF","complete_selected_independent_readbacks","uncompressed_identity_bound_by_fixed_complete_gzip"])need(tar[k]===true,"full original TAR check "+k);
 for(const k of["compiler_executed","native_executed","original_failure_changed","first_linker_refusal_proven","uncompressed_identity_previously_known"])need(tar[k]===false,"complete original TAR scope "+k);
 need(tar.qualification==="HOLD","no original TAR qualification transfer");

 const members=new Map();let cursor=0,previous=null;
 for(let i=0;i<rows.length;i++){
  const row=rows[i],got=tar.complete_original_files[i];relative(row.path);
  need(eq(Object.keys(row).sort(),["identity","mode","path","physical"])&&(previous===null||textCompare(previous,row.path)<0)&&s.utf8.encode(row.path).length<=4096,"whole sorted unique canonical original roster");
  previous=row.path;fact(row.identity,c.limits.maximum_tar_bytes,row.path);
  need(Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=4095&&Number.isSafeInteger(row.physical.st_mode)&&(row.physical.st_mode&61440)===32768&&(row.physical.st_mode&4095)===row.mode&&row.physical.st_size===row.identity.bytes,"complete original regular mode and physical byte length");
  for(const[k,v]of Object.entries(row.physical))sourceInteger(v,k);
  const header=hexBytes(got.complete_header_hex),length=tarHeader(s,header,row),pad=(512-row.identity.bytes%512)%512,next=cursor+length+row.identity.bytes+pad;
  need(next<=c.limits.maximum_tar_bytes-1024,"every complete TAR interval within original bound");
  need(eq(Object.keys(got).sort(),["alignment_bytes","archive_header_offset","complete_header_hex","next_offset","original_identity","original_mode","original_physical","path","payload_bytes","payload_offset"].sort())&&got.path===row.path&&eq(got.original_identity,row.identity)&&got.original_mode===row.mode&&eq(got.original_physical,row.physical)&&got.archive_header_offset===cursor&&got.payload_offset===cursor+length&&got.payload_bytes===row.identity.bytes&&got.alignment_bytes===pad&&got.next_offset===next,"every complete header/physical/identity/contiguous byte interval");
  cursor=next;members.set(row.path,row);
 }
 const total=Math.ceil((cursor+1024)/10240)*10240;
 need(total<=c.limits.maximum_tar_bytes&&tar.exact_uncompressed_tar_bytes===total&&tar.complete_zero_end_and_record_padding_bytes===total-cursor&&tar.complete_materialized_TAR_identity.bytes===total&&tar.complete_materialized_TAR_physical.st_size===total,"all exact TAR end records, padding and byte extent");
 fact(tar.complete_materialized_TAR_identity,c.limits.maximum_tar_bytes,"entire decompressed TAR identity bound by original gzip");
 let selected=rows.filter(r=>r.path.startsWith("application-join/")).map(r=>r.path);
 need(selected.every(n=>n.endsWith(".json"))&&c.required_join_members.every(n=>selected.includes(n)),"every complete join JSON including all actual application reports");
 selected=[...new Set([...selected,...c.gate_context_members.filter(n=>members.has(n))])].sort(textCompare);
 need(selected.length>0&&selected.length<=c.limits.maximum_selected_file_count&&c.required_gate_context_members.every(n=>selected.includes(n)),"all actual gate context and bounded selection");
 need(eq(Object.keys(tar.selected_complete_originals).sort(),[...selected].sort()),"exact selected-member census");
 let rawTotal=0;for(const name of selected){const row=members.get(name);need(eq(tar.selected_complete_originals[name],row.identity),"every selected identity");fact(row.identity,c.limits.maximum_member_bytes,name);pin(bytes["selected/"+name],row.identity,"entire selected original "+name);rawTotal+=row.identity.bytes;}
 need(rawTotal<=c.limits.maximum_selected_original_bytes,"all selected raw bytes within original64MiB aggregate");
 return {members,selected,archive,zip,tar,fixedSources,selected_bytes:rawTotal};
}

function summaryProjection(s,r,reportIdentity) {
 const profiles={};
 for(const role of Object.keys(s.c.profile_spec)){
  const row=r.profiles?.[role];
  if(!row){profiles[role]={join_status:"NOT_OBSERVED",attempt_state:"UNKNOWN",actual_counts:null,reports:null};continue;}
  profiles[role]={join_status:row.status,bounded_qualified:row.bounded_qualified,observed:row.observed,actual_counts:row.actual_counts,reports:Object.fromEntries(["application","qualification","binding"].map(name=>[name,{state:row.inputs[name].state,identity:row.inputs[name].identity,path:row.inputs[name].path}])),error:row.error};
 }
 const gate=r.gate&&typeof r.gate==="object"?r.gate:null;
 const images=gate?Object.fromEntries(Object.entries(gate.images).map(([side,records])=>[side,Object.fromEntries(Object.entries(records).map(([kind,fact])=>[kind,{state:fact.state,path:fact.path,identity:fact.identity,physical:fact.physical}]))])):null;
 return {schema:"heptatorch.affinity3434.three-application-join.summary.v1",status:r.status,qualification:r.qualification,source:s.c.source,gate_publication:"7dc9d95d44b0cbf24b24db2b1d40d42a2e878459",complete_report:reportIdentity,gate_status:gate?gate.status:"NOT_OBSERVED",gate_run_identity:gate?gate.registry_fact.identity:null,same_actual_images:images,image_continuity_verified:Boolean(gate&&gate.valid===true&&r.complete_inputs_unchanged===true),profiles,actual_count_contributors:r.actual_count_contributors??[],actual_verified_subset_counts:r.actual_verified_subset_counts??null,actual_all_three_counts:r.actual_all_three_counts??null,all_three_bounded_qualified:r.all_three_bounded_qualified??false,native_executed_by_join:false,Torch_executed_by_join:false,original_qualifiers_reexecuted:false,runtime_qualified:false,full_pytorch_rewrite_complete:false,missing_is_unknown_not_unattempted:true,errors:r.errors??[]};
}
function joinCopies(s,bytes,values,archive) {
 const pre="selected/application-join/",report=values[pre+"report.json"],summary=values[pre+"summary.json"],received=values["complete-join-copy-bindings.json"];
 need(report.schema==="heptatorch.affinity3434.three-application-join.v1"&&eq(report.source,s.c.source)&&report.runtime_qualified===false&&report.full_pytorch_rewrite_complete===false&&report.native_executed_by_join===false&&report.Torch_executed_by_join===false&&report.old_qualifiers_reexecuted===false,"entire original bounded read-only join report");
 need(eq(summary,summaryProjection(s,report,identity(bytes[pre+"report.json"]))),"every original compact summary value independently derived from the whole report");
 const observations=report.complete_input_observations??{},bindings={},expectedCopies=[],profiles={};
 for(const[label,row]of Object.entries(observations)){
  if(row.snapshot===null||row.snapshot===undefined)continue;
  relative(row.snapshot);need(row.snapshot==="received/"+label+".json","exact original copied input name");
  const name=pre+row.snapshot,payload=bytes[name];need(payload,"complete original snapshot received");
  pin(payload,row.identity,"whole original join observation "+label);
  const parsed=row.state==="READ"?values[name]:null;
  need(row.state==="READ"||row.state==="READ_ERROR","original copy read state");
  if(row.state==="READ")need(parsed&&typeof parsed==="object"&&!Array.isArray(parsed),"whole original JSON object");
  expectedCopies.push(name.slice("selected/".length));
  bindings[label]={original_snapshot:name.slice("selected/".length),complete_identity:identity(payload),original_state:row.state,original_path:row.path,complete_original_observation:row,original_status:parsed?.status??null};
 }
 need(eq(expectedCopies.sort(),archive.selected.filter(n=>n.startsWith("application-join/received/")).sort()),"every copied original without omission");
 for(const role of Object.keys(s.c.profile_spec)){
  need(bindings[role+"-application"],"each entire attempted application original");
  const app=values[pre+"received/"+role+"-application.json"],qName=role+"-qualification",bName=role+"-binding",r=report.profiles?.[role]??{};
  if(bindings[qName]?.original_state==="READ"){
   const q=values[pre+"received/"+qName+".json"];
   if(app.actual_qualification!==null&&app.actual_qualification!==undefined)need(eq(app.actual_qualification,q),"whole original app qualification copy equality");
   if(bindings[bName]&&q.binding_identity!==null&&q.binding_identity!==undefined)need(eq(q.binding_identity,bindings[bName].complete_identity),"entire original q binding hash");
  }
  if(r.bounded_qualified!==true)need(r.actual_counts===null||r.actual_counts===undefined,"failed or missing q stays null, never plan counts");
  profiles[role]={application_identity:bindings[role+"-application"].complete_identity,application_status:app.status??null,original_join_status:r.status??null,original_join_bounded_qualified:r.bounded_qualified??null,original_join_actual_counts:r.actual_counts??null,qualification_identity:bindings[qName]?.complete_identity??null,binding_identity:bindings[bName]?.complete_identity??null};
 }
 const expected={schema:"heptatorch.affinity3434.application-gate.original-copy-bindings.v1",status:"PASS_COMPLETE_ORIGINAL_JOIN_SNAPSHOT_IDENTITIES_ONLY",complete_report:identity(bytes[pre+"report.json"]),original_summary:summary,complete_original_snapshot_bindings:bindings,original_profile_observations:profiles,all_original_copies_received_without_modification:true,original_failures_preserved:true,original_gate_registry_is_a_point_in_time_snapshot:true,snapshot_registry_not_conflated_with_later_custody_registry:true,original_summary_projection_recomputed:true,original_qualifiers_reexecuted:false,original_join_reexecuted:false,original14_fields_or_Owner_comparison_reexecuted:false,four_application_archives_received:false,final_all_application_certification:"UNKNOWN",compiler_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false,qualification:"HOLD"};
 need(eq(received,expected),"entire new receiver original-copy report independently reproduced");
 return {report,summary,bindings,profile_observations:profiles};
}

function originalSnapshotContinuity(s,bytes,values,joined) {
 const r=joined.report,observations=r.complete_input_observations,pre="selected/application-join/received/",wholeCustody={};
 need(observations&&typeof observations==="object"&&!Array.isArray(observations),"entire original input observation object");
 const keys=["st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"].sort();
 for(const [label,f]of Object.entries(observations)){
  need(f&&typeof f.path==="string"&&f.path.startsWith("/")&&["MISSING","READ","READ_ERROR"].includes(f.state),"whole original read observation "+label);
  if(f.identity!==null&&f.identity!==undefined){
   fact(f.identity,8589934592,label);
   need(f.physical&&eq(Object.keys(f.physical).sort(),keys)&&f.physical.st_size===f.identity.bytes,"complete physical identity of original observation "+label);
   for(const [key,value]of Object.entries(f.physical))sourceInteger(value,key);
   const whole={identity:f.identity,physical:f.physical};
   if(Object.hasOwn(wholeCustody,f.path))need(eq(wholeCustody[f.path],whole),"repeated original observed path agrees");
   wholeCustody[f.path]=whole;
  }else need(f.state!=="READ","successful original observation carries complete identity");
 }
 if(r.complete_inputs_unchanged===true)need(eq(r.complete_input_custody,wholeCustody),"all original final custody records equal every complete input observation");
 const g=r.gate;
 if(g){
  need(eq(g.contract_fact,observations["gate-contract"])&&eq(g.registry_fact,observations["gate-run"]),"complete original gate input fact objects");
  for(const [phase,f]of Object.entries(g.phase_facts))need(eq(f,observations["gate-phase-"+phase]),"complete original phase observation "+phase);
  for(const side of ["a","b"])for(const kind of ["source","native"])need(eq(g.images[side][kind],observations["gate-"+side+"-"+kind]),"complete original image observation");
 }
 for(const role of Object.keys(s.c.profile_spec)){
  const row=r.profiles[role],names=["producer_contract","staged_contract","application","qualification","binding"];
  need(row.role===role&&eq(Object.keys(row.inputs).sort(),[...names].sort())&&eq(Object.keys(row.paths).sort(),[...names].sort()),"all five complete original profile input roles");
  for(const name of names){
   const f=row.inputs[name],o=observations[role+"-"+name];
   need(eq(f,o)&&row.paths[name]===f.path,"entire original profile input fact/path "+role+"/"+name);
   if(f.state==="READ")pin(bytes[pre+role+"-"+name+".json"],f.identity,"complete original successful profile input");
  }
  const application=row.inputs.application.state==="READ"?values[pre+role+"-application.json"]:null;
  const qualification=row.inputs.qualification.state==="READ"?values[pre+role+"-qualification.json"]:null;
  need(eq(row.complete_qualification_report,qualification),"whole original qualification value retained in profile record");
  const observed={application_status:application?.status??null,qualification_status:qualification?.status??null,native_launch_attempted:application?.native_launch_attempted??null,reference_launch_attempted:application?.reference_launch_attempted??null,native_executed:application?.native_executed??null,Torch_executed:application?.Torch_executed??null};
  need(eq(row.observed,observed)&&row.missing_report_does_not_establish_no_attempt===true,"all original observed execution fields; missing remains unknown");
 }
 return {complete_input_observation_count:Object.keys(observations).length,complete_observed_physical_input_count:Object.keys(wholeCustody).length,all_profile_input_facts_and_qualification_copies_verified:true,complete_final_custody_equality_verified:r.complete_inputs_unchanged===true};
}

function verifyOriginalQualifiedRecords(s,bytes,values,archive,joined) {
 const r=joined.report,g=r.gate,pre="selected/application-join/received/",accepted=[],profiles={};
 const phases={source:["admission/result.json","PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY"],toolchain:["toolchain/build.json","PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"],linker32:["linker32/build.json","PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"],linker16:["linker16/build.json","PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"],cold:["cold/result.json","PASS_EXACT_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"],custody:["custody/result.json","PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"]};
 const sameCustody=(mapping,f)=>need(mapping&&eq(mapping[f.path],{identity:f.identity,physical:f.physical}),"whole recorded original physical input "+f.path);
 for(const [role,spec]of Object.entries(s.c.profile_spec)){
  const row=r.profiles?.[role];need(row,"all three original profile records retained");
  if(row.bounded_qualified!==true){need(row.actual_counts===null,"failed profile actual counts null");profiles[role]={original_status:row.status,whole_qualification_record_verified:false,actual_counts:null};continue;}
  need(g&&g.valid===true&&r.complete_inputs_unchanged===true,"original accepted profile had complete gate/input continuity");
  need(eq(g.contract,s.originalGate)&&eq(g.contract,values[pre+"gate-contract.json"])&&eq(g.contract_fact.identity,identity(bytes[pre+"gate-contract.json"])),"whole original gate contract copy");
  need(eq(g.registry,values[pre+"gate-run.json"])&&eq(g.registry_fact.identity,identity(bytes[pre+"gate-run.json"])),"entire original pre-custody gate registry");
  const reg=g.registry,phaseNames=reg.phases.map(x=>x.phase);
  need(reg.schema==="heptatorch.current3434_affinity.actual-native-build-run.v1"&&eq(reg.source,s.c.source)&&reg.status==="PASS_COMPLETE_CURRENT3434_AFFINITY_DOUBLE_COLD_BUILD_ONLY"&&eq(reg.failed_phases,[])&&reg.earlier_failure_conclusions_changed===false,"whole actual shared successful build registry");
  need(eq(phaseNames,["source","toolchain","linker32","linker16","cold"])||eq(phaseNames,["source","toolchain","linker32","linker16","cold","custody"]),"original five build phases with optional custody");
  need(eq(Object.keys(g.reports).sort(),[...phaseNames].sort()),"every original phase present");
  for(const phaseRow of reg.phases){const name=phaseRow.phase,v=g.reports[name],f=g.phase_facts[name],raw=bytes[pre+"gate-phase-"+name+".json"];
   need(f.state==="READ"&&eq(identity(raw),f.identity)&&eq(v,values[pre+"gate-phase-"+name+".json"])&&phaseRow.status==="PASS"&&phaseRow.report_path===phases[name][0]&&phaseRow.producer_status===v.status&&v.status===phases[name][1]&&eq(phaseRow.complete_producer_report,f.identity)&&phaseRow.all_fixed_inputs_unchanged===true&&phaseRow.timeout_seconds===1800,"complete original phase report and unchanged budget "+name);}
  for(const phase of phaseNames.filter(x=>x!=="custody")){const name="selected/"+phases[phase][0];need(eq(identity(bytes[name]),g.phase_facts[phase].identity)&&eq(values[name],g.reports[phase]),"whole unchanged gate phase also equals its later archive payload");}
  const cold=g.reports.cold;need(eq(cold.source,s.c.source)&&cold.functions===3434&&cold.units_per_cold===62&&cold.independently_produced_objects===124&&cold.application_compiler_linker_children===126,"entire actual double-cold population");
  const app=values[pre+role+"-application.json"],q=values[pre+role+"-qualification.json"],b=values[pre+role+"-binding.json"];
  need(app&&q&&b&&app.schema===spec.application_schema&&q.schema===spec.qualification_schema&&app.status===spec.actual_status&&q.status===spec.actual_status&&app.qualification===spec.bounded_status&&q.qualification===spec.bounded_status&&app[spec.bounded_flag]===true&&q[spec.bounded_flag]===true,"original independently successful bounded application/qualifier receipts");
  need(app.native_executed===true&&app.Torch_executed===true&&app.native_launch_attempted===true&&app.reference_launch_attempted===true&&q.actual_native_executed===true&&q.actual_Torch_executed===true,"original actual execution fields, no plan substitution");
  for(const x of[app,q])need(x.runtime_qualified===false&&x.full_pytorch_rewrite_complete===false,"original success remains bounded");
  need(eq(app.actual_qualification,q)&&eq(q.binding_identity,identity(bytes[pre+role+"-binding.json"])),"whole original app/q and q/binding equality");
  need(b.schema===spec.binding_schema&&b.status==="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"&&eq(b.source,s.c.source)&&b.native_application_qualified===false&&b.qualification==="HOLD","whole original source/image binding remains separate");
  need(eq(b.complete_original_registry,g.registry)&&eq(b.complete_phase_reports,Object.fromEntries(Object.entries(g.reports).map(([k,v])=>[k,{identity:g.phase_facts[k].identity,complete_report:v}])) )&&eq(b.complete_source_admission,g.reports.source)&&eq(b.complete_cold_admission,g.reports.cold),"all complete original registry and phase values");
  need(eq(Object.keys(b.images).sort(),["a","b"])&&eq(q.actual_images,b.images),"same complete original two-image records");
  for(const side of["a","b"]){
   const files=g.images[side],bound=b.images[side];
   need(files.source.state==="READ"&&files.native.state==="READ"&&eq(files.source.identity,s.c.source)&&eq(files.native.identity,cold.native)&&files.native.identity.bytes>0&&files.native.identity.bytes<=s.originalGate.limits.image_bytes,"original actual source/image observations");
   need(bound.source_path===files.source.path&&eq(bound.source,s.c.source)&&bound.runtime_path===files.native.path&&eq(bound.native,files.native.identity),"same whole original source/image paths and hashes");
   for(const[kind,name]of[["source","runtime.hepta"],["native","heptatorch"]]){
    const fact=files[kind],tarRow=archive.members.get("cold/"+side+"/native/"+name);
    need(tarRow&&eq(tarRow.identity,fact.identity)&&eq(tarRow.physical,fact.physical),"whole actually archived image/source equals original join observation");
    sameCustody(b.application_source_custody,fact);sameCustody(q.complete_input_reads,fact);
   }
  }
  need(eq(row.shared_images,g.images),"entire original shared image record retained");
  const facts=row.inputs;
  for(const f of Object.values(facts))need(f.state==="READ","all accepted profile original inputs read");
  for(const name of["producer_contract","staged_contract"]){const raw=bytes[pre+role+"-"+name+".json"];pin(raw,spec.contract,"complete original profile contract");need(eq(values[pre+role+"-"+name+".json"].source,s.c.source),"same current source in whole original profile contract");}
  sameCustody(app.source_custody,facts.staged_contract);sameCustody(q.complete_input_reads,facts.staged_contract);sameCustody(b.application_source_custody,facts.staged_contract);sameCustody(app.source_custody,facts.binding);sameCustody(app.source_custody,facts.qualification);
  const comparison=q.complete_comparison,counts={};
  need(eq(comparison.original14_fields_preserved,["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"]),"whole original14-field comparison receipt");
  for(const [key,expected]of Object.entries(spec.expected_counts)){const actual=comparison[key];need(Number.isSafeInteger(actual)&&actual===expected,"actual completed qualifier count "+key);counts[key]=actual;}
  need(comparison.complete_cases.length===counts.declared_case_count&&comparison.complete_paired_Owner_identities.length===counts.paired_complete_Owner_bytes_comparisons&&counts.actual_complete_Owner_observations===2*counts.paired_complete_Owner_bytes_comparisons&&eq(counts,row.actual_counts),"actual whole qualifier record populations");
  accepted.push(role);profiles[role]={original_status:row.status,whole_qualification_record_verified:true,actual_counts:counts};
 }
 need(eq(accepted,r.actual_count_contributors),"exact original accepted subset, no promoted failed profile");
 let subset=null;if(accepted.length){subset={};for(const key of Object.keys(profiles[accepted[0]].actual_counts))subset[key]=accepted.reduce((n,role)=>n+profiles[role].actual_counts[key],0);}
 need(eq(subset,r.actual_verified_subset_counts),"only actually completed original qualifier counts summed");
 need(r.all_three_bounded_qualified===false&&r.actual_all_three_counts===null&&r.qualification==="HOLD","original failed three-profile join remains failed/incomplete");
 return {profiles,actual_verified_subset_counts:subset,actual_count_contributors:accepted,original_qualifier_math_reexecuted:false,all_four_archives_received:false,final_application_certification:"UNKNOWN"};
}

function receive(admitted,args) {
 const s=cache.get(admitted);need(s,"source admission from this exact fixed host instance");const c=s.c,m=receivingMetadata(s,args.complete_official);
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=33554432,"entire bounded actual receiving log");
 const rows=s.transport.records(args.complete_job_log),pinned=one(rows,"PASS_COMPLETE_GATE_REPORT_RECEIVER_SOURCE_PINS"),source=one(rows,"PASS_COMPLETE_FIXED_GATE_REPORT_RECEIVER_SOURCE_ONLY"),execution=one(rows,"PASS_COMPLETE_FINALIZED_GATE_ARTIFACT_REPORT_BYTES_ONLY"),final=one(rows,"COMPLETE_GATE_REPORT_RECEIVER_UPLOAD_FINALIZED");
 need(eq(Object.keys(pinned).sort(),["complete_inputs","native_executed","status","Torch_executed"].sort())&&eq(pinned.complete_inputs,s.workflowPins)&&pinned.native_executed===false&&pinned.Torch_executed===false,"whole actual independent workflow input pins");
 sourceReceipt(s,source,m);
 need(execution.schema==="heptatorch.affinity3434.application-gate.result.v1"&&execution.current_run===m.run.id&&execution.current_head===m.run.head_sha&&execution.current_run_attempt===1&&execution.original_run===c.run_id&&execution.original_job===c.job_id&&execution.original_head===c.run_head&&execution.original_artifact===c.artifact_id&&eq(execution.whole_original_ZIP,c.zip),"entire actual fixed-original receipt summary");
 for(const k of["original_report_bytes_changed","original_report_bytes_truncated","archived_code_executed","original_qualifiers_reexecuted","compiler_executed","native_executed","Torch_executed","four_application_archives_received","runtime_qualified","full_pytorch_rewrite_complete"])need(execution[k]===false,"complete receiver-only scope "+k);
 need(execution.all_original_archive_members_received===true&&execution.original_failures_preserved===true&&execution.final_all_application_certification==="UNKNOWN"&&execution.qualification==="HOLD","complete report receipt is not all-applications qualification");
 need(final.schema==="heptatorch.affinity3434.application-gate.upload.v1"&&eq(final.complete_artifact,m.artifact)&&final.receive_step_outcome==="success"&&final.original_application_outcomes_changed===false&&final.native_executed===false&&final.Torch_executed===false&&final.qualification==="HOLD","whole finalized new report artifact equals official receiving metadata");
 const er=execution.complete_export;fact(er.inventory,c.limits.maximum_new_proof_bytes,"complete fixed export inventory");
 const initial=s.transport.decodeChunks(rows,"export-inventory.json","complete-export-inventory-before-values",er.inventory,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.limits.maximum_new_proof_bytes,maximumEncodedCharacters:c.limits.maximum_encoded_characters});
 const inventoryText=s.utf8.decode(initial.bytes),inv=s.json(inventoryText);
 need(inv.schema==="heptatorch.affinity3434.application-gate.complete-export.v1"&&inv.status==="COMPLETE_GATE_REPORT_EXPORT_PLAN"&&inv.original_run===c.run_id&&inv.original_job===c.job_id&&inv.original_head===c.run_head&&inv.original_artifact===c.artifact_id&&eq(inv.whole_original_ZIP,c.zip)&&inv.file_count===inv.files.length&&inv.files.length>14&&inv.files.length<=14+c.limits.maximum_selected_file_count,"entire complete export inventory");
 need(inv.original_report_bytes_changed===false&&inv.original_report_bytes_truncated===false&&inv.native_executed===false&&inv.Torch_executed===false&&inv.qualification==="HOLD","inventory retains original complete bytes and scope");
 const expected=[{member:"export-inventory.json",role:"complete-export-inventory-before-values"}];
 let declared=0;const seen=new Set();
 for(const row of inv.files){need(eq(Object.keys(row).sort(),["chunk_count","compressed_identity","encoded_characters","identity","path"].sort()),"all five exact inventory record fields");relative(row.path);need(row.path!=="export-inventory.json"&&!seen.has(row.path),"one exact original/proof once");seen.add(row.path);
  const limit=row.path.startsWith("selected/")?c.limits.maximum_member_bytes:c.limits.maximum_new_proof_bytes;fact(row.identity,limit,row.path);fact(row.compressed_identity,c.limits.maximum_encoded_characters,row.path+" compressed");
  need(Number.isSafeInteger(row.encoded_characters)&&row.encoded_characters===4*Math.ceil(row.compressed_identity.bytes/3)&&row.chunk_count===Math.ceil(row.encoded_characters/16384),"exact bounded original chunk population");
  declared+=row.identity.bytes;need(declared<=c.limits.maximum_total_export_bytes,"complete aggregate budget before decoding");
  expected.push({member:row.path,role:"complete-fixed-gate-original-or-receiver-proof"});
 }
 need(declared===inv.complete_bytes,"every declared uncompressed byte accounted for");
 const population=binaryPopulation(rows,expected,c.limits.maximum_encoded_characters);
 need(rows.length-population.rows.length===4,"every actual nonbinary JSON record explicitly bound");
 const non=rows.filter(r=>r.value.status!=="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
 need(eq(non.map(x=>x.value.status),["PASS_COMPLETE_GATE_REPORT_RECEIVER_SOURCE_PINS","PASS_COMPLETE_FIXED_GATE_REPORT_RECEIVER_SOURCE_ONLY","PASS_COMPLETE_FINALIZED_GATE_ARTIFACT_REPORT_BYTES_ONLY","COMPLETE_GATE_REPORT_RECEIVER_UPLOAD_FINALIZED"]),"all actual producer event statuses in exact order");
 need(non[1].line<population.rows[0].line&&population.rows.at(-1).line<non[2].line&&non[2].line<non[3].line,"source admission, full binary population, summary and finalized upload order");
 const bytes={"export-inventory.json":initial.bytes},texts={"export-inventory.json":inventoryText},values={"export-inventory.json":inv},proofs={"export-inventory.json":initial.proof},parseErrors={};
 for(const row of inv.files){
  const got=s.transport.decodeChunks(population.rows,row.path,"complete-fixed-gate-original-or-receiver-proof",row.identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.limits.maximum_member_bytes,maximumEncodedCharacters:c.limits.maximum_encoded_characters});
  need(got.proof.chunks===row.chunk_count&&eq(got.proof.compressed_identity,row.compressed_identity),"every entire transmitted member matches inventory");
  bytes[row.path]=got.bytes;proofs[row.path]=got.proof;
  try{const text=s.utf8.decode(got.bytes);pin(text,row.identity,row.path);texts[row.path]=text;values[row.path]=s.json(text);}
  catch(error){need(row.path.startsWith("selected/application-join/received/"),"only an original failed JSON input copy may retain a parse failure");parseErrors[row.path]={error_type:error.name,message:error.message};}
 }

 const total=Object.values(bytes).reduce((n,b)=>n+b.length,0);
 need(eq(Object.keys(er).sort(),["inventory","file_count","complete_bytes","encoded_characters","complete_original_report_export"].sort())&&er.file_count===inv.files.length+1&&er.complete_bytes===total&&total===inv.complete_bytes+initial.bytes.length&&er.encoded_characters===population.encoded&&er.complete_original_report_export===true,"all complete actual export counts including the original whole inventory");
 const archive=archiveProof(s,bytes,values),prefixPaths=["source-admission/source-proof.json","complete-archive.json","complete-ZIP-readback.json","complete-TAR-readback.json","complete-official-custody.json","complete-join-copy-bindings.json"];
 for(const phase of["before","after"])for(const name of["run","jobs","artifacts","artifact"])prefixPaths.push("official/"+phase+"/"+name+".json");
 const expectedPaths=[...prefixPaths,...archive.selected.map(n=>"selected/"+n)];
 need(eq(inv.files.map(x=>x.path),expectedPaths),"entire original inventory is exactly the producer's complete original and proof plan");
 const custody=values["complete-official-custody.json"],official={};
 for(const moment of["before","after"]){const original=Object.fromEntries(["run","jobs","artifacts","artifact"].map(k=>[k,values["official/"+moment+"/"+k+".json"]]));const observed=originalMetadata(s,original);need(eq(custody[moment],original)&&eq(custody[moment+"_observation"],observed),"all full original raw official resources bind custody");official[moment]={values:original,observation:observed};}
 const expectedCustody={schema:"heptatorch.affinity3434.application-gate.official-custody.v1",before:official.before.values,after:official.after.values,before_observation:official.before.observation,after_observation:official.after.observation,whole_finalized_artifact_unchanged:true,parent_metadata_may_advance:true,parent_terminal_required:false,parent_success_claimed:false,original_source_run:c.run_id,original_source_head:c.run_head,original_application_outcomes_changed:false,four_archives_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 need(eq(custody,expectedCustody)&&eq(official.before.values.artifact,official.after.values.artifact),"whole original official custody without requiring unrelated sibling completion");
 need(!(official.before.observation.run_status==="completed"&&official.after.observation.run_status!=="completed")&&!(official.before.observation.job_status==="completed"&&official.after.observation.job_status!=="completed"),"actual parent status can advance, never regress");
 const actualSource=values["source-admission/source-proof.json"];sourceReceipt(s,actualSource,m);
 need(eq(actualSource,source),"full actual receiving source receipt equals independent source-stage receipt");
 const joined=joinCopies(s,bytes,values,archive),continuity=originalSnapshotContinuity(s,bytes,values,joined),qualification=verifyOriginalQualifiedRecords(s,bytes,values,archive,joined);
 for(const name of Object.keys(parseErrors)){const label=name.slice("selected/application-join/received/".length,-5);need(joined.bindings[label]?.original_state==="READ_ERROR","any retained parse failure is explicitly the original failed-input observation");}
 need(eq(execution.whole_original_gzip,archive.archive.archive)&&eq(execution.whole_original_TAR,archive.tar.complete_materialized_TAR_identity)&&execution.complete_original_file_count===archive.archive.complete_files.length&&execution.complete_selected_original_file_count===archive.selected.length&&eq(execution.actual_parent_observation,official.after.observation)&&eq(execution.original_profile_observations,joined.profile_observations)&&execution.original_join_status===joined.summary.status,"complete final receiver summary binds all raw original reports and archive identities");
 const report={schema:"heptatorch.affinity3434.application-gate.complete-host-receipt.v1",status:"PASS_COMPLETE_FIXED_GATE_ORIGINAL_REPORT_BYTES_ONLY",actual_receiving_run:m.run.id,actual_receiving_job:m.job.id,actual_receiving_head:m.run.head_sha,actual_receiving_conclusion:m.run.conclusion,complete_receiving_official_metadata:m.complete_raw_identities,complete_actual_job_log:identity(args.complete_job_log),fixed_original_run:c.run_id,fixed_original_job:c.job_id,fixed_original_head:c.run_head,fixed_original_artifact:c.artifact_id,whole_original_ZIP:c.zip,whole_original_gzip:archive.archive.archive,whole_original_TAR:archive.tar.complete_materialized_TAR_identity,actual_original_parent_observation:official.after.observation,complete_original_archive_file_count:archive.archive.complete_files.length,complete_selected_original_count:archive.selected.length,complete_received_streams:expected.length,complete_received_bytes:total,complete_encoded_characters:population.encoded,complete_payload_receipts:proofs,complete_original_source_record_binding:archive.fixedSources,complete_original_join_summary:joined.summary,complete_original_profile_observations:joined.profile_observations,complete_original_qualification_record_checks:qualification,complete_original_snapshot_continuity:continuity,complete_original_failed_JSON_copy_parse_errors:parseErrors,complete_receiving_artifact:m.artifact,all_received_original_bytes_preserved:true,all_complete_raw_reports_retained:true,original_failures_preserved:true,all_original_archive_payloads_received_by_CI:true,all_unselected_archive_payloads_received_by_host:false,whole_original_ZIP_received_by_host:false,complete_original_header_geometry_and_selected_payloads_independently_verified:true,original_qualifiers_reexecuted:false,original_join_reexecuted:false,Python_executed_by_host:false,compiler_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,four_application_archives_received:false,final_all_application_certification:"UNKNOWN",runtime_qualified:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
 return {report,complete_received_bytes:bytes,complete_received_JSON_texts:texts};
}
return Object.freeze({admitSources,receive});
}
