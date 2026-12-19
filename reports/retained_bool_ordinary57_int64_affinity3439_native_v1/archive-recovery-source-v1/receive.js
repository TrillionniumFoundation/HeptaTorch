function createRetainedInt643439NativeArchiveHost(identity){
"use strict";
const NS="tools/retained_int64_3439_native_archive_recovery_v1",WF=".github/workflows/hia-retained-int64-3439-native-archive-recovery.yml",PREFIX="retained-int64-3439-native-archive-recovery/";
const PINS={
  ".github/workflows/hia-retained-int64-3439-native-archive-recovery.yml": {
    "bytes": 10138,
    "sha256": "b021a6676c862d5e24acbe52c65335c20cf0113537cae3ceadb69aec00ed8755"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/archive_reader.py": {
    "bytes": 15745,
    "sha256": "7acd05867cd085dd6b8ca9bf77fa4c3582a5f48baaff99a3f19bf1ba3f19ae9a"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/archive-derivation.json": {
    "bytes": 18114,
    "sha256": "0c330a2a08f831957a2838f9d5caeed0d757cf0d558a40f13ef6cb58bb3434d4"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_archive_common.py": {
    "bytes": 6182,
    "sha256": "4b16e5ef375d76e185e396a30e5fd189ed63c24e7a4f117f2d58bc76b4b7c2ff"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_archive.py": {
    "bytes": 9026,
    "sha256": "a3cbf2f9d8fda83c44936dd5d8b4fb816139b2bf2bf9a3f7cfafddbeb3a82177"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_download_codec.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_gate_contract.json": {
    "bytes": 65024,
    "sha256": "de5c371292fa3daaa8b9184cf3b2ff2bb83679002f162ca01f3c3b1faa0bce47"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_workflow.json": {
    "bytes": 49874,
    "sha256": "14207576794a99f96559c6c2aa1d95f27a57bb8be4ecbe1019870bae8e691b84"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original_zip_receiver.py": {
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original-artifacts.json": {
    "bytes": 802,
    "sha256": "04ff0403460409804a716dc050218099831d8a1b37c73e7f08a5382155e888d7"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original-failure-receipt.json": {
    "bytes": 12920,
    "sha256": "cc0fcc3c756ea62bfc0b9c666b69205f36f0239c1158be0b7bc423e24115fe72"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original-jobs.json": {
    "bytes": 4742,
    "sha256": "b558aba1eb9b0cb7e5beb0366cc14e9875b812f4c4f440e14144ecd6520e22d9"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/original-run.json": {
    "bytes": 13790,
    "sha256": "063ad21c3dcc61d4a0596ff8a745055d175d5b66d4c216daa3f287e353cfe225"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/README.md": {
    "bytes": 4157,
    "sha256": "abfd2207929d8c246df478b79e1701879b832ab4192224ab392492959aa0771b"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/receive.py": {
    "bytes": 36572,
    "sha256": "9e1808b2e65d8f5661bde95104e77c0af4397f06b20059273e78fd9a36f12cd8"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/source-contract.json": {
    "bytes": 13649,
    "sha256": "1b1522817406f2ecf26d736bcbf9622bd7908011c32a6426664b89d0a89e085f"
  },
  "tools/retained_int64_3439_native_archive_recovery_v1/source-lock.json": {
    "bytes": 3034,
    "sha256": "aeec5db11308e864fe2b3ac1a8c23ceec34136ea73100760ab7ec38aed70073b"
  }
};
const DEPS={
  "transport": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "codec-package": {
    "bytes": 11642,
    "sha256": "88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"
  },
  "json": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "sha": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "utf8": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  }
};
for(const value of Object.values(PINS))Object.freeze(value);Object.freeze(PINS);
for(const value of Object.values(DEPS))Object.freeze(value);Object.freeze(DEPS);
const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
const CHUNK_KEYS=["status",...CODEC_FIELDS].sort();
function need(ok,why){if(!ok)throw Error("originalInt643439 complete archive host: "+why);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v!==null&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function eq(a,b){return canon(a)===canon(b);}
function pin(raw,want,label){need(eq(identity(raw),want),"complete input identity "+label);return want;}
function fact(v,max,label){need(v&&Object.keys(v).sort().join(",")==="bytes,sha256"&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&v.bytes<=max&&typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"bounded whole identity "+label);}
function keys(v,names,label){need(v&&typeof v==="object"&&!Array.isArray(v)&&eq(Object.keys(v).sort(),names.slice().sort()),"exact fields "+label);}
function integer(v,label){need(Number.isSafeInteger(v)||v&&Object.keys(v).join()==="exact_integer"&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer),"complete original integer "+label);}
function relative(v){need(typeof v==="string"&&v&&v.split("/").every(x=>x&&x!=="."&&x!=="..")&&!v.startsWith("/")&&!/[\\\0]/.test(v),"canonical complete relative path");return v;}
function one(rows,status){const a=rows.filter(r=>r.value.status===status);need(a.length===1,"one actual complete "+status+" record");return a[0].value;}
function prepare(input){
 need(input&&input.sources&&input.dependencies,"complete source/dependency inputs");
 need(eq(Object.keys(input.sources).sort(),Object.keys(PINS).sort()),"all and only17 complete production sources");
 for(const [name,want]of Object.entries(PINS))pin(input.sources[name],want,name);
 need(eq(Object.keys(input.dependencies).sort(),Object.keys(DEPS).sort()),"all complete original codec dependencies");
 for(const [name,want]of Object.entries(DEPS))pin(input.dependencies[name],want,name);
 const parse=new Function(input.dependencies.json)(),json=s=>parse(s).value;
 const dep=json(input.dependencies["codec-package"]),codec=new Function(dep.codec.source)();
 pin(dep.codec.source,dep.codec.identity,"unchanged original Base64/deflate codec");
 pin(dep.identity.source,dep.identity.identity,"unchanged original identity utility");
 const sha=new Function("return ("+input.dependencies.sha+");")()();
 const utf8=new Function("return ("+input.dependencies.utf8+");")()();
 const transport=new Function("return ("+input.dependencies.transport+");")()(identity,codec,parse,sha);
 const c=json(input.sources[NS+"/source-contract.json"]),w=json(input.sources[WF]),lock=json(input.sources[NS+"/source-lock.json"]);
 need(c.run_id===50430604148&&c.job_id===155602844386&&c.run_attempt===1&&c.run_head==="7b105ca0e37a90bafe07d4a4aff632b30b747455"&&c.artifact_id===17290490473,"exact original terminal artifact tuple");
 need(eq(c.zip,{bytes:165782401,sha256:"6e21f63eb3ad697429720ff7c587396609ad0f879aecc3800181bc9a736b9ed9"}),"exact whole original ZIP identity");
 need(c.current_workflow===WF&&c.original_run_conclusion==="failure"&&c.qualification==="HOLD","original failure and independent workflow retained");
 const expected=Object.fromEntries(Object.entries(PINS).filter(([n])=>n.startsWith(NS+"/")&&!n.endsWith("/source-lock.json")));
 need(eq(lock.files,expected),"every namespace source pin and no circular workflow pin");
 need(w.jobs.receive.steps.length===5&&!w.jobs.receive.env&&w.jobs.receive["timeout-minutes"]===30&&eq(w.permissions,{contents:"read",actions:"read"}),"read-only five-step workflow and original time bound");
 for(const i of [1,2])need(w.jobs.receive.steps[i].run.includes(PINS[NS+"/source-lock.json"].sha256),"actual invocation fixes whole source lock");
 const state={parse,json,codec,sha,utf8,transport,c,w,lock,input};
 return {state,report:{schema:"heptatorch.retained-int64-3439.native-archive-recovery.host-source.v1",status:"PASS_COMPLETE_NATIVEINT643439_RECOVERY_HOST_SOURCE_ONLY",complete_production:PINS,complete_original_dependencies:DEPS,unchanged_original_binary_population:true,unchanged_original_records_and_decodeChunks:true,actual_receive_called:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"}};
}
function metadata(s,capture,expected){
 keys(expected,["run","job","head","attempt"],"explicit immutable actual receiver tuple");
 need(Number.isSafeInteger(expected.run)&&Number.isSafeInteger(expected.job)&&expected.attempt===1&&/^[0-9a-f]{40}$/.test(expected.head),"one actual attempt and immutable receiving commit");
 keys(capture,["run","jobs","artifacts","log","identities"],"complete official capture");
 for(const k of ["run","jobs","artifacts","log"]){need(typeof capture[k]==="string"&&identity(capture[k]).bytes<=33554432,"bounded whole capture "+k);pin(capture[k],capture.identities[k],k);}
 const run=s.json(capture.run),jobs=s.json(capture.jobs),artifacts=s.json(capture.artifacts);
 need(run.id===expected.run&&run.run_attempt===1&&run.head_sha===expected.head&&run.path===WF&&run.repository.full_name===s.c.repository&&run.head_repository.full_name===s.c.repository&&run.status==="completed"&&run.conclusion==="success"&&["push","workflow_dispatch"].includes(run.event)&&["main","hia/continuation-20261215"].includes(run.head_branch),"complete successful receiving run; incomplete or failed receipt remains a failure");
 need(jobs.total_count===1&&jobs.jobs.length===1,"complete one-job current receipt");
 const job=jobs.jobs[0];
 need(job.id===expected.job&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===expected.head&&job.name==="receive"&&job.status==="completed"&&job.conclusion==="success","exact current receiving job");
 const names=["Set up job",...s.w.jobs.receive.steps.map(v=>v.name),"Post "+s.w.jobs.receive.steps[0].name,"Complete job"];
 need(names.length===8&&job.steps.length===8,"all eight actual receiving step records");
 let last=0;for(let i=0;i<names.length;i++){const step=job.steps[i];need(step.name===names[i]&&step.status==="completed"&&step.conclusion==="success"&&Number.isSafeInteger(step.number)&&step.number>last,"complete successful receiving step "+i);last=step.number;}
 need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole current receipt artifact page");
 const artifact=artifacts.artifacts[0];
 need(artifact.name==="retained-int64-3439-native-recovery-"+run.id+"-1"&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===expected.head&&artifact.expired===false&&Number.isSafeInteger(artifact.size_in_bytes)&&artifact.size_in_bytes>0&&artifact.size_in_bytes<=2147483648&&/^sha256:[0-9a-f]{64}$/.test(artifact.digest),"exact complete current uploaded evidence artifact");
 return {run,job,artifact,raw_identities:capture.identities};
}
function originalMetadata(s,value){
 const c=s.c,run=value.run,jobs=value.jobs,artifacts=value.artifacts;
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.run_attempt===1&&run.workflow_id===c.workflow_id&&run.path===c.original_workflow&&run.head_branch===c.branch&&run.event==="push"&&run.status==="completed"&&run.conclusion==="failure"&&run.repository.full_name===c.repository&&run.head_repository.full_name===c.repository&&run.repository.id===c.repository_id&&run.head_repository.id===c.repository_id,"whole original failed run association");
 need(jobs.total_count===1&&jobs.jobs.length===1,"whole original single-job metadata");const j=jobs.jobs[0];
 need(j.id===c.job_id&&j.run_id===c.run_id&&j.head_sha===c.run_head&&j.run_attempt===1&&j.name==="native"&&j.head_branch===c.branch&&j.status==="completed"&&j.conclusion==="failure"&&eq(j.steps,c.complete_original_steps),"all original step outcomes unchanged");
 need(artifacts.total_count===1&&eq(artifacts.artifacts,[c.complete_fixed_artifact])&&eq(value.artifact,c.complete_fixed_artifact),"whole finalized original artifact and direct record");
}
function archiveManifest(s,a){
 need(a.schema==="heptatorch.retained_boolordinary57_int64_3439_affinity.complete-attempted-native-evidence-archive.v1"&&a.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&a.independent_every_payload_readback===true&&a.all_original_payloads_unchanged===true&&a.earlier_failure_conclusions_changed===false&&a.application_executed===false&&a.Torch_executed===false&&a.runtime_qualified===false&&a.qualification==="HOLD","whole original archive status and qualification boundary");
 fact(a.archive,536870912,"complete original gzip");
 need(Array.isArray(a.complete_files)&&a.complete_files.length>0&&a.complete_files.length<=32768,"bounded whole original archive inventory");
 const byName=new Map(),names=[];
 for(const row of a.complete_files){keys(row,["path","identity","mode","physical"],"original file record");relative(row.path);fact(row.identity,8589934592,row.path);need(!byName.has(row.path)&&Number.isSafeInteger(row.mode)&&row.mode>=0&&row.mode<=4095,"unique ordinary original file/mode");
   for(const [k,v]of Object.entries(row.physical))integer(v,k);
   need(Number.isSafeInteger(row.physical.st_mode)&&(row.physical.st_mode&61440)===32768&&(row.physical.st_mode&4095)===row.mode&&row.physical.st_size===row.identity.bytes,"whole original physical extent and mode");
   byName.set(row.path,row);names.push(row.path);
 }
 need(eq(names,names.slice().sort()),"all original names in exact sorted order");
 const selected=s.c.original_selected_members.filter(n=>byName.has(n)).sort();
 need(s.c.required_original_members.every(n=>byName.has(n)),"every indispensable original native report");
 const gate=s.json(s.input.sources[NS+"/original_gate_contract.json"]),suffix="/"+s.c.original_namespace+"/contract.json";
 const matches=Object.keys(a.complete_fixed_inputs).filter(k=>k.endsWith(suffix));need(matches.length===1,"original complete input root");
 const root=matches[0].slice(0,-suffix.length),expected={};
 for(const [prefix,field]of [[root+"/"+s.c.original_base_relative_path,"base_inputs"],[root+"/"+s.c.original_namespace,"local_inputs"],[root,"repository_inputs"]])for(const [name,p]of Object.entries(gate[field])){const k=prefix+"/"+name;need(!expected[k]||eq(expected[k],p),"consistent whole original input path");expected[k]=p;}
 expected[matches[0]]=PINS[NS+"/original_gate_contract.json"];
 need(eq(Object.keys(a.complete_fixed_inputs).sort(),Object.keys(expected).sort()),"all original215/local/repository/contract records");
 const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
 for(const [name,want]of Object.entries(expected)){const f=a.complete_fixed_inputs[name];keys(f,["bytes","sha256","mode","stat"],"original source fact");need(eq({bytes:f.bytes,sha256:f.sha256},want),"exact original source pin "+name);keys(f.stat,fields,"original source physical fact");for(const [k,v]of Object.entries(f.stat))integer(v,k);need(f.stat.st_size===want.bytes&&(f.stat.st_mode&61440)===32768&&(f.stat.st_mode&4095)===f.mode,"original full source mode and extent");}
 return {byName,selected,original_inputs:Object.keys(expected).length};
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
async function receive(input,capture,expected,savePart){
 need(typeof savePart==="function","explicit immutable complete-part writer");
 const prepared=prepare(input),s=prepared.state,official=metadata(s,capture,expected);
 const rows=s.transport.records(capture.log),c=s.c,format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:900000,maximumEncodedCharacters:4194304};
 const result=one(rows,"PASS_COMPLETE_NATIVEINT643439_ORIGINAL_ARCHIVE_REPORT_BYTES_ONLY");
 need(result.current_run===expected.run&&result.current_head===expected.head&&result.current_run_attempt===1&&result.original_run===c.run_id&&result.original_job===c.job_id&&result.original_attempt===1&&result.original_head===c.run_head&&result.original_artifact===c.artifact_id&&eq(result.whole_original_ZIP,c.zip),"complete receiver terminal result and exact original/current association");
 for(const key of ["archived_code_executed","original_qualifiers_reexecuted","compiler_executed","native_executed","Torch_executed","original_source_gate_reexecuted","native_qualification_recomputed","runtime_qualified","full_pytorch_rewrite_complete"])need(result[key]===false,"no inherited or replayed computation "+key);
 need(result.qualification==="HOLD"&&result.all_original_archive_members_received===true&&result.original_failures_preserved===true&&result.original_report_bytes_changed===false&&result.original_report_bytes_truncated===false,"receipt-only complete original bytes and retained failure");
 const upload=one(rows,"COMPLETE_RETAINED_INT64_3439_ARCHIVE_RECOVERY_UPLOAD_FINALIZED");
 need(eq(upload.complete_artifact,official.artifact)&&upload.receive_step_outcome==="success"&&upload.native_executed===false&&upload.Torch_executed===false&&upload.qualification==="HOLD","complete official receipt artifact identity after successful receive");
 const invName=PREFIX+"export-inventory.json",invRole="retained-int64-3439-native-complete-export-inventory";
 const invRows=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&r.value.original_member===invName);
 need(invRows.length>0,"complete original export inventory stream");
 const decoded=s.transport.decodeChunks(rows,invName,invRole,invRows[0].value.complete_identity,format);
 const invRaw=s.utf8.decode(decoded.bytes),inv=s.json(invRaw);pin(invRaw,decoded.proof.complete_identity,"whole range inventory UTF-8 identity");
 need(inv.schema==="heptatorch.retained-int64-3439.native-archive-recovery.complete-export.v1"&&inv.status==="COMPLETE_NATIVEINT643439_REPORT_RANGE_EXPORT_PLAN"&&inv.original_run===c.run_id&&inv.original_job===c.job_id&&inv.original_attempt===1&&inv.original_head===c.run_head&&inv.original_artifact===c.artifact_id&&eq(inv.whole_original_ZIP,c.zip),"complete range inventory original fixed association");
 need(inv.maximum_part_bytes===900000&&inv.original_stream_cap===1048576&&inv.original_encoded_cap===4194304&&inv.original_chunk_characters===16384&&inv.native_executed===false&&inv.Torch_executed===false&&inv.native_qualification_recomputed===false&&inv.original_report_bytes_changed===false&&inv.original_report_bytes_truncated===false&&inv.original_qualifiers_reexecuted===false&&inv.qualification==="HOLD","unchanged whole transport limits and qualification");
 need(Array.isArray(inv.files)&&inv.files.length===inv.file_count&&inv.files.length>=14&&inv.files.length<=142&&Array.isArray(inv.selected_original_members),"bounded complete exported file census");
 const streams=[{member:invName,role:invRole}],seenPaths=new Set();let total=0,totalParts=0;
 for(let ordinal=0;ordinal<inv.files.length;ordinal++){
  const file=inv.files[ordinal];keys(file,["ordinal","path","identity","physical","part_count","parts","entire_original_byte_range_covered_once"],"whole exported file");
  relative(file.path);need(file.ordinal===ordinal&&!seenPaths.has(file.path)&&file.entire_original_byte_range_covered_once===true,"unique ordered full file");
  seenPaths.add(file.path);fact(file.identity,16777216,file.path);
  need(Array.isArray(file.parts)&&file.parts.length===file.part_count&&file.part_count>=1&&file.part_count<=20,"bounded whole per-file range population");
  keys(file.physical,["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"],"newly received physical file");
  need(Object.values(file.physical).every(v=>typeof v==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(v))&&file.physical.st_size===String(file.identity.bytes),"complete new-file physical record preserved separately");
  let cursor=0;
  for(let index=0;index<file.parts.length;index++){
   const part=file.parts[index];keys(part,["index","start","end","member","identity","compressed_identity","chunk_count","encoded_characters"],"complete original byte range");
   const member=PREFIX+"files/"+String(ordinal).padStart(4,"0")+"/part-"+String(index).padStart(4,"0")+".utf8";
   need(part.index===index&&part.member===member&&part.start===cursor&&Number.isSafeInteger(part.end)&&part.end>=part.start&&part.end<=file.identity.bytes,"exact order and continuous byte range");
   fact(part.identity,900000,member);fact(part.compressed_identity,4194304,member+" compressed");
   need(part.identity.bytes===part.end-part.start&&part.identity.bytes<=1048576&&(file.identity.bytes===0?file.part_count===1&&part.start===0&&part.end===0:part.end>part.start),"nonempty progress or exactly one explicit empty whole file");
   need(part.encoded_characters===4*Math.ceil(part.compressed_identity.bytes/3)&&part.chunk_count===Math.ceil(part.encoded_characters/16384),"exact complete compressed interval count");
   cursor=part.end;streams.push({member,role:"retained-int64-3439-native-complete-report-part"});totalParts++;
  }
  need(cursor===file.identity.bytes,"each entire original byte range covered with no gap or overlap");total+=file.identity.bytes;
 }
 need(total===inv.complete_bytes&&total+decoded.bytes.length<=100663296,"whole raw export budget");
 const population=binaryPopulation(rows,streams,4194304);
 const inventoryLocation=await savePart({path:"export-inventory.json",part_index:0,start:0,end:decoded.bytes.length,identity:decoded.proof.complete_identity,raw:invRaw});
 need(inventoryLocation&&inventoryLocation.whole_readback===true&&eq({bytes:inventoryLocation.bytes,sha256:inventoryLocation.sha256},decoded.proof.complete_identity)&&/^[0-9a-f]{40}$/.test(inventoryLocation.blob),"complete inventory immutable blob readback");
 const completeFiles=[],documents=new Map();let encoded=decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0);
 for(const file of inv.files){
  const hash=s.sha.create(),pieces=[],proofs=[],locations=[],keep=!file.path.startsWith("selected/");
  for(const part of file.parts){
   const received=s.transport.decodeChunks(rows,part.member,"retained-int64-3439-native-complete-report-part",part.identity,format);
   need(eq(received.proof.compressed_identity,part.compressed_identity)&&received.proof.chunks===part.chunk_count,"complete received compressed identity/census");
   const text=s.utf8.decode(received.bytes);need(eq(identity(s.utf8.encode(text)),part.identity),"strict UTF-8 raw range without character replacement");
   const chars=received.chunks.reduce((n,r)=>n+r.value.encoded.length,0);need(chars===part.encoded_characters,"all range encoded characters");encoded+=chars;hash.update(received.bytes);
   if(keep)pieces.push(text);
   const location=await savePart({path:file.path,part_index:part.index,start:part.start,end:part.end,identity:part.identity,whole_file:file.identity,raw:text});
   need(location&&location.whole_readback===true&&eq({bytes:location.bytes,sha256:location.sha256},part.identity)&&/^[0-9a-f]{40}$/.test(location.blob),"every complete original raw part frozen and independently read back");
   locations.push({index:part.index,start:part.start,end:part.end,...location});proofs.push(received.proof);
  }
  need(eq(hash.finish(),file.identity),"incremental whole original file SHA-256 and byte extent");
  if(keep){const raw=pieces.join("");pin(raw,file.identity,file.path+" whole strict UTF8");documents.set(file.path,{value:s.json(raw),identity:file.identity});}
  completeFiles.push({path:file.path,identity:file.identity,original_complete_range_count:file.parts.length,complete_ordered_raw_parts:locations,complete_original_codec_receipts:proofs,whole_file_incremental_SHA256_verified:true});
 }
 need(encoded===population.encoded&&encoded===result.complete_export.encoded_characters&&result.complete_export.part_count===totalParts&&result.complete_export.file_count===inv.file_count&&result.complete_export.complete_bytes===total&&eq(result.complete_export.inventory,decoded.proof.complete_identity)&&result.complete_export.complete_original_report_export===true&&result.complete_export.original_report_bytes_truncated===false&&result.complete_export.original_failure_reclassified===false,"all actual whole export totals and terminal identity");
 const get=n=>{need(documents.has(n),"complete required report "+n);return documents.get(n).value;};
 const source=get("source-admission/source-proof.json"),printed=one(rows,"PASS_COMPLETE_FIXED_NATIVE_ARCHIVE_RECOVERY_SOURCE_ONLY");
 need(eq(source,printed)&&eq(source.source_lock,PINS[NS+"/source-lock.json"])&&eq(source.complete_workflow,PINS[WF])&&source.current_run===expected.run&&source.current_head===expected.head&&source.original_ZIP_received===false&&source.Python_source_compiled===true&&source.generic_controls_reexecuted===false,"complete unchanged source admission received from both actual phases");
 need(eq(Object.keys(source.complete_fixed_inputs).sort(),Object.keys(s.lock.files).sort()),"all original receiver source identities");
 for(const [path,want]of Object.entries(s.lock.files))need(eq(source.complete_fixed_inputs[path].identity,want),"every actual full receiver source pin "+path);
 const archive=get("complete-archive.json"),indexed=archiveManifest(s,archive),zip=get("complete-ZIP-readback.json"),tar=get("complete-TAR-readback.json");
 need(eq(inv.selected_original_members,indexed.selected),"full actual original72-name recipe intersection");
 const fixedPaths=["source-admission/source-proof.json","complete-archive.json","complete-ZIP-readback.json","complete-TAR-readback.json","complete-original-input-binding.json","complete-official-custody.json"];
 for(const phase of ["before","after"])for(const name of ["run","jobs","artifacts","artifact"])fixedPaths.push("official/"+phase+"/"+name+".json");
 fixedPaths.push(...indexed.selected.map(n=>"selected/"+n));need(eq(inv.files.map(v=>v.path),fixedPaths),"all and only complete original and custody reports in exact producer order");
 for(const file of inv.files.filter(v=>v.path.startsWith("selected/")))need(eq(file.identity,indexed.byName.get(file.path.slice(9)).identity),"selected whole original bytes equal full manifest pin");
 need(zip.status==="PASS_COMPLETE_FIXED_ZIP_MEMBER_BYTES_ONLY"&&eq(zip.ZIP,c.zip)&&zip.member_count===2&&eq(Object.keys(zip.complete_members).sort(),c.zip_members.slice().sort())&&zip.complete_ZIP_received===true&&zip.every_compressed_member_through_deflate_EOF===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true&&zip.every_retained_member_rehashed_in_full===true,"received full producer ZIP validation");
 need(eq(zip.complete_members["complete-evidence.tar.gz"].identity,archive.archive)&&eq(zip.complete_members["complete-archive.json"].identity,documents.get("complete-archive.json").identity),"complete ZIP-to-gzip/manifest identity binding");
 need(tar.schema==="heptatorch.retained-int64-3439.native-archive-recovery.complete-tar-readback.v1"&&tar.status==="PASS_COMPLETE_ORIGINAL_TAR_BYTES"&&tar.original_file_count===indexed.byName.size&&tar.whole_payloads_read===indexed.byName.size&&tar.complete_original_files.length===indexed.byName.size&&tar.complete_TAR_EOF===true&&tar.all_headers_and_PAX_bytes_equal===true&&tar.all_payload_SHA256_equal===true&&tar.complete_selected_independent_readbacks===true&&tar.uncompressed_identity_bound_by_fixed_complete_gzip===true&&eq(tar.complete_gzip_identity,archive.archive)&&eq(tar.original_archive_identity,archive.archive),"complete producer gzip/TAR every-file readback");
 fact(tar.complete_materialized_TAR_identity,8589934592,"complete producer uncompressed TAR");
 let cursor=0;
 for(let i=0;i<archive.complete_files.length;i++){
  const file=archive.complete_files[i],r=tar.complete_original_files[i];
  need(r.path===file.path&&eq(r.original_identity,file.identity)&&r.original_mode===file.mode&&eq(r.original_physical,file.physical)&&r.archive_header_offset===cursor,"whole original file receipt, mode and physical record in order");
  need(typeof r.complete_header_hex==="string"&&/^(?:[0-9a-f]{2})+$/.test(r.complete_header_hex)&&r.complete_header_hex.length%1024===0,"whole original regular/PAX header byte intervals");
  const headerBytes=r.complete_header_hex.length/2,padding=(512-file.identity.bytes%512)%512;
  need(r.payload_offset===cursor+headerBytes&&r.payload_bytes===file.identity.bytes&&r.alignment_bytes===padding&&r.next_offset===r.payload_offset+r.payload_bytes+padding,"full contiguous TAR header/payload/padding interval");cursor=r.next_offset;
 }
 const end=tar.complete_materialized_TAR_identity.bytes-cursor;
 need(end>=1024&&end===tar.complete_zero_end_and_record_padding_bytes&&tar.exact_uncompressed_tar_bytes===tar.complete_materialized_TAR_identity.bytes&&tar.complete_materialized_TAR_identity.bytes%10240===0,"complete end records and physical TAR EOF");
 need(eq(tar.selected_complete_originals,Object.fromEntries(indexed.selected.map(n=>[n,indexed.byName.get(n).identity]))),"every selected full original through second readback");
 const binding=get("complete-original-input-binding.json");need(binding.complete_original_input_count===indexed.original_inputs&&binding.every_original_input_identity_matches_fixed_contract===true&&binding.original_physical_records_preserved===true&&binding.extracted_files_claimed_as_original_physical_files===false,"entire original source input custody without forged current inodes");
 const custody=get("complete-official-custody.json"),before={},after={};
 for(const phase of ["before","after"])for(const name of ["run","jobs","artifacts","artifact"])(phase==="before"?before:after)[name]=get("official/"+phase+"/"+name+".json");
 need(eq(before,after)&&eq(custody.before,before)&&eq(custody.after,after)&&custody.whole_terminal_metadata_unchanged===true&&custody.original_run_failure_preserved===true,"complete identical original official before/after resources");originalMetadata(s,before);originalMetadata(s,after);
 need(eq(result.whole_original_gzip,archive.archive)&&eq(result.whole_original_TAR,tar.complete_materialized_TAR_identity)&&result.complete_original_file_count===indexed.byName.size&&result.complete_selected_original_file_count===indexed.selected.length&&result.complete_original_input_count===indexed.original_inputs,"every complete terminal archive count and identity");
 return {schema:"heptatorch.retained-int64-3439.native-archive-recovery.complete-host-receipt.v1",status:"PASS_COMPLETE_NATIVEINT643439_ORIGINAL_REPORT_BYTES_ONLY",
  original:{run:c.run_id,job:c.job_id,attempt:1,head:c.run_head,artifact:c.artifact_id,zip:c.zip,original_run_conclusion:"failure"},
  receiving:expected,complete_official_capture:official.raw_identities,complete_receiving_artifact:official.artifact,complete_host_source:prepared.report,
  complete_inventory:inventoryLocation,complete_inventory_transport:decoded.proof,complete_files:completeFiles,
  complete_original_file_count:indexed.byName.size,complete_selected_original_file_count:indexed.selected.length,complete_original_input_count:indexed.original_inputs,
  complete_encoded_characters:encoded,complete_part_count:totalParts,complete_original_file_inventory_received:true,all_original_selected_report_bytes_received:true,
  original_whole_file_SHA256_and_exact_ordered_ranges_verified:true,producer_complete_ZIP_gzip_TAR_verification_received:true,
  host_original_ZIP_bytes_received:false,host_original_TAR_payloads_received:false,original_native_report_semantics_recomputed:false,original_failed_inline_export_preserved:true,
  Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,original_qualifiers_reexecuted:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"};
}
return Object.freeze({prepare,receive});
}
