function createAffinity3434PrepareV2Host(identity) {
"use strict";
const NS="tools/affinity3434_application_reports_prepare_v2";
const RECEIVING=Object.freeze({run_id:50412297854,head:"61e1452bc2cceec5e10424aed1174f133df48989",attempt:2,job_id:155576342134});
const PINS={
  "tools/affinity3434_application_reports_prepare_v2/archive_reader.py": {
    "bytes": 15685,
    "sha256": "60903bd20ae20acb792756d66450f413daa82d77a037720094fea1049a06c47e"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_zip_receiver.py": {
    "bytes": 37225,
    "sha256": "8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_download_codec.py": {
    "bytes": 51045,
    "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_archive.py": {
    "bytes": 8722,
    "sha256": "56987dfdd33abf224291d6a43d6376ced00cdfdfceae7066022e01adc8771580"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_archive_common.py": {
    "bytes": 6136,
    "sha256": "b18faa8ca7aee08517f4854a93590800990594999705a79359e87f131ccc1b55"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_join.py": {
    "bytes": 32871,
    "sha256": "d8cc34b9d04b13ddd19dd57c57b08d64f62b0f76f640bffddd978b22e5658037"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_workflow.json": {
    "bytes": 77633,
    "sha256": "5d46a3fcdb184d44f9beab35d11089074d6f33dc51effaa3e045065f21c795bd"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_gate_contract.json": {
    "bytes": 47589,
    "sha256": "5d2468b6b513979dc6c03d07088b9ca3ec332cd883218a8b0cc491c6d1ea8f11"
  },
  "tools/affinity3434_application_reports_prepare_v2/original-run.json": {
    "bytes": 13820,
    "sha256": "ad610a6229d09ce7af90142ef4e62bfca79758963e8262b5b6203324eb83c078"
  },
  "tools/affinity3434_application_reports_prepare_v2/original-jobs.json": {
    "bytes": 9378,
    "sha256": "2064e3b8e186f6d88b429b61625854a05273bd06855bae723e4dbd302b22d857"
  },
  "tools/affinity3434_application_reports_prepare_v2/original-artifacts.json": {
    "bytes": 794,
    "sha256": "2ede61e6bd83194a0657dcdd71e5929b7c6cdb728649393392958960d39c9573"
  },
  "tools/affinity3434_application_reports_prepare_v2/archive-derivation.json": {
    "bytes": 18222,
    "sha256": "e2025473e1112aeb3e4594e3ee9e4d852fe85f0ea6ca9559f9cf87c2893dc7f2"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_gate_receiver.py": {
    "bytes": 38878,
    "sha256": "6f041de031a0a98748fc66cd872cf1f8bb513be000c6dcf26969ca3d2a8935f2"
  },
  "tools/affinity3434_application_reports_prepare_v2/receive.py": {
    "bytes": 76557,
    "sha256": "53832a1109673077254fb41091f560e6d645bb3a1de973a059acf1c9f460d50e"
  },
  "tools/affinity3434_application_reports_prepare_v2/receiver-derivation.json": {
    "bytes": 95152,
    "sha256": "294de497db997b3488c36981c39ff9df0720a808d7c49273bfcdbaddaafcf879"
  },
  "tools/affinity3434_application_reports_prepare_v2/ordinary_archive_reader.py": {
    "bytes": 27313,
    "sha256": "04df517352307a6d22d7aeb41efea3579bf78fdbd2f206f1bb58d6a6cee66b5e"
  },
  "tools/affinity3434_application_reports_prepare_v2/ordinary-reader-derivation.json": {
    "bytes": 40713,
    "sha256": "6b747643e27e4d75a1e68779c54289deb0cd708c7a8dc1ec0622a4720abef7d1"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_ordinary_receiver.py": {
    "bytes": 70540,
    "sha256": "090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"
  },
  "tools/affinity3434_application_reports_prepare_v2/original_ordinary_success_receiver.py": {
    "bytes": 68324,
    "sha256": "75300eb6870e23bfa8941decd5cfafd39f54a1ffd514c1ad8a8a33834053fd95"
  },
  "tools/affinity3434_application_reports_prepare_v2/diagnostic.py": {
    "bytes": 26677,
    "sha256": "2d996a3bdcd9c16728a9862ac05e27843e125bdc476667a697763b3ca60a085e"
  },
  "tools/affinity3434_application_reports_prepare_v2/diagnostic-source-provenance.json": {
    "bytes": 156947,
    "sha256": "a62d3d72637553dd54138b65e974dacab54de46fdb77d9d601f259f05ae1fc46"
  },
  "tools/affinity3434_application_reports_prepare_v2/actual-terminal-summary.json": {
    "bytes": 6524,
    "sha256": "16931aea78f1b999e5f593abd9e08f31074503ad797ffa060f63d1dfbdfdfc9b"
  },
  "tools/affinity3434_application_reports_prepare_v2/source-contract.json": {
    "bytes": 47094,
    "sha256": "47985bd56118d8ad87dc42762f1a683791d5d3b16678bf210b98394a76e9ce9a"
  },
  "tools/affinity3434_application_reports_prepare_v2/README.md": {
    "bytes": 7937,
    "sha256": "6a0675dbd0a602627888c23ffd528fd621e3e7eb7f55f01e33037972d70efbbe"
  },
  "tools/affinity3434_application_reports_prepare_v2/source-lock.json": {
    "bytes": 4770,
    "sha256": "85649b4d8ab41a142780e44e1302ff7b454efb9b0370595dcfd6557ac4f12d0d"
  },
  ".github/workflows/hia-affinity3434-application-report-prepare-v2.yml": {
    "bytes": 13677,
    "sha256": "82f653a6b1b716ab48c068933a560ec734bde94a006ca24b61935f6160fd9334"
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
for(const p of Object.values(PINS))Object.freeze(p);Object.freeze(PINS);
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

function relative(name) {
 need(typeof name==="string"&&name.length>0&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")
  &&!name.split("/").some(x=>x===""||x==="."||x===".."),"canonical complete relative path");
 return name;
}
function sourceInteger(x,name){if(Number.isSafeInteger(x))return BigInt(x);need(x&&Object.keys(x).join(",")==="exact_integer"&&/^-?(0|[1-9][0-9]*)$/.test(x.exact_integer),"exact physical integer "+name);return BigInt(x.exact_integer);}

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

function admitSources(input) {
 need(input&&eq(Object.keys(input).sort(),Object.keys(PINS).sort()),"all and only complete v2 preparation/codec sources");
 const sources={};for(const[name,want]of Object.entries(PINS)){need(typeof input[name]==="string","whole source text");pin(input[name],want,name);sources[name]=input[name];}
 const parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])(),json=raw=>parse(raw).value;
 const deps=json(sources["tools/whole_payload_host_v2/dependencies.json"]),codec=new Function(deps.codec.source)();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
 const c=json(sources[NS+"/source-contract.json"]),lock=json(sources[NS+"/source-lock.json"]),workflow=json(sources[c.current_workflow]);
 need(c.run_id===50383691952&&c.run_head==="39a1718248241ca58634e7f2abaada5dd75f2bfc"&&c.job_id===155442972568&&c.parent_terminal_required===true,"exact original terminal failed run");
 need(c.artifact_id===17268435533&&eq(c.zip,{bytes:171068066,sha256:"4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7"}),"complete fixed gate ZIP");
 need(c.application_archives.native22.artifact_id===17268894573&&c.application_archives.retained.artifact_id===17270281789,"two exact original failed app archives");
 for(const[name,want]of Object.entries(lock.files))pin(sources[name],want,"every complete actual locked input");
 need(Object.keys(lock.files).length===24&&workflow.jobs.prepare.steps.length===6&&workflow.jobs.prepare["timeout-minutes"]===30&&eq(workflow.permissions,{contents:"read",actions:"read"}),"entire final26 producer/6-step workflow");
 const workflowPins={...lock.files,[NS+"/source-lock.json"]:identity(sources[NS+"/source-lock.json"])};
 const match=workflow.jobs.prepare.steps[1].run.match(/\npins=(\{[\s\S]*?\})\nroot=/);
 need(match&&eq(json(match[1]),workflowPins),"complete workflow source pin dictionary");
 for(const i of[1,2])need(workflow.jobs.prepare.steps[i].run.includes(identity(sources[NS+"/source-lock.json"]).sha256),"same complete source lock in actual CLI");
 const frozen={run:json(sources[NS+"/original-run.json"]),jobs:json(sources[NS+"/original-jobs.json"]),artifacts:json(sources[NS+"/original-artifacts.json"])};
 const s={sources,c,lock,workflow,workflowPins,frozen,parse,json,transport,utf8};originalMetadata(s,frozen);
 const report=Object.freeze({schema:"heptatorch.affinity3434.application-report-preparation.host-source.v2",
 status:"PASS_COMPLETE_FIXED_PREPARE_HOST_SOURCE_ONLY",complete_input_count:Object.keys(PINS).length,complete_inputs:PINS,
 actual_diagnostics_received:false,all_original_reports_received:false,Python_executed:false,native_executed:false,qualification:"HOLD"});
 cache.set(report,s);return report;
}

function receivingMetadata(s,raw) {
 need(raw&&eq(Object.keys(raw).sort(),["artifacts","jobs","run"]),"all three complete terminal receiving metadata resources");
 for(const v of Object.values(raw))need(typeof v==="string"&&identity(v).bytes<=33554432,"bounded complete raw official metadata");
 const run=s.json(raw.run),jobs=s.json(raw.jobs),arts=s.json(raw.artifacts);
 need(run.id===RECEIVING.run_id&&run.head_sha===RECEIVING.head&&run.path===s.c.current_workflow&&run.id!==s.c.run_id&&run.event==="push"&&run.head_branch===s.c.branch&&run.status==="completed"&&run.conclusion==="success"&&run.run_attempt===RECEIVING.attempt&&Number.isSafeInteger(run.workflow_id)&&run.workflow_id>0,"fixed actually successful preparation run and complete official workflow identity");
 need(run.repository.full_name===s.c.repository&&run.head_repository.full_name===s.c.repository&&run.repository.id===s.c.repository_id&&run.head_repository.id===s.c.repository_id,"whole actual repository identities");
 need(jobs.total_count===1&&jobs.jobs.length===1,"complete single preparing job page");const job=jobs.jobs[0];
 need(Number.isSafeInteger(job.id)&&job.id>0&&job.id===RECEIVING.job_id&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===RECEIVING.attempt&&job.name==="prepare"&&job.status==="completed"&&job.conclusion==="success"&&job.head_branch===s.c.branch,"actual successful preparing job belongs to the exact fixed run");
 const names=["Set up job",...s.workflow.jobs.prepare.steps.map(x=>x.name),"Post "+s.workflow.jobs.prepare.steps[0].name,"Complete job"];
 need(names.length===9&&job.steps.length===names.length,"all nine complete actual preparation steps");
 let prev=0;for(let i=0;i<names.length;i++){const step=job.steps[i];need(step.name===names[i]&&step.status==="completed"&&step.conclusion==="success"&&Number.isSafeInteger(step.number)&&step.number>prev,"entire successful actual step in order");prev=step.number;}
 need(arts.total_count===2&&arts.artifacts.length===2&&new Set(arts.artifacts.map(a=>a.id)).size===2,"both whole finalized output artifacts");
 const byRole={};for(const [role,prefix]of[["evidence","affinity3434-application-report-preparation-"],["handoff","affinity3434-application-report-parts-"]]){
 const rows=arts.artifacts.filter(a=>a.name===prefix+run.id+"-"+RECEIVING.attempt);need(rows.length===1,"one exact complete "+role+" artifact");const a=rows[0];
 need(a.workflow_run.id===run.id&&a.workflow_run.head_sha===run.head_sha&&a.workflow_run.head_branch===s.c.branch&&a.expired===false&&Number.isSafeInteger(a.size_in_bytes)&&a.size_in_bytes>0&&a.size_in_bytes<=2147483648&&/^sha256:[0-9a-f]{64}$/.test(a.digest),"whole finalized actual output artifact");
 byRole[role]=a;}
 return {run,job,artifacts:byRole,complete_raw_identities:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,identity(v)]))};
}

function sourceReceipt(s,v,m) {
 need(eq(Object.keys(v).sort(),["schema","status","source_lock","complete_fixed_inputs","complete_workflow","archive_reader_complete_derivation","original_snapshot_observation","complete_receiver_derivation","ordinary_reader_complete_derivation","diagnostic_complete_source_derivation","current_run","current_head","original_ZIP_received","generic_controls_reexecuted","Python_source_compiled","archived_code_executed","compiler_executed","native_executed","Torch_executed","original_qualifiers_reexecuted","original_application_outcomes_changed","runtime_qualified","qualification"].sort()),"every exact complete source receipt field");
 need(v.schema==="heptatorch.affinity3434.application-report-preparation.source-admission.v2"&&v.status==="PASS_COMPLETE_FIXED_ORIGINAL_REPORT_PREPARATION_SOURCE_ONLY"&&v.current_run===m.run.id&&v.current_head===m.run.head_sha,"whole actual source-admission record");
 need(eq(v.source_lock,identity(s.sources[NS+"/source-lock.json"]))&&eq(v.complete_workflow,identity(s.sources[s.c.current_workflow])),"entire actual source lock and workflow");
 need(eq(Object.keys(v.complete_fixed_inputs).sort(),Object.keys(s.lock.files).sort()),"whole actual24 input census");
 for(const[name,id]of Object.entries(s.lock.files)){
 need(eq(v.complete_fixed_inputs[name].identity,id),"all actual source whole identities");
 const f=v.complete_fixed_inputs[name].physical;
 need(f&&eq(Object.keys(f).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&Object.values(f).every(x=>typeof x==="string"&&/^[0-9]+$/.test(x))&&BigInt(f.st_size)===BigInt(id.bytes)&&BigInt(f.st_nlink)===1n&&(BigInt(f.st_mode)&61440n)===32768n,"all actual stable source physical integers");
 }
 const a=s.json(s.sources[NS+"/archive-derivation.json"]),r=s.json(s.sources[NS+"/receiver-derivation.json"]),o=s.json(s.sources[NS+"/ordinary-reader-derivation.json"]),d=s.json(s.sources[NS+"/diagnostic-source-provenance.json"]);
 need(eq(v.archive_reader_complete_derivation,{original:a.input,received:a.output,edits:2,complete_forward_and_both_inverses:true}),"actual unchanged complete gzip derivation");
 need(eq(v.complete_receiver_derivation,{input:r.input,output:r.output,edits:r.edits.length,whole_forward_global_and_coordinate_inverses:true}),"actual complete receiver inverses");
 need(eq(v.ordinary_reader_complete_derivation,{module:o.module,entire_unchanged_definitions:10,complete_whole_definition_derivation:true,old_controls_reexecuted:false,archived_code_executed:false}),"actual full ordinary11 reader derivation");
 need(eq(v.diagnostic_complete_source_derivation,{module:d.diagnostic_identity,complete_original_sources:6,complete_derivation:{input:d.derivation.input,output:d.derivation.output,edits:5,whole_forward_global_and_coordinate_inverses:true},actual_diagnosis_executed:false,original_qualifier_imported:false,native_executed:false,Torch_executed:false}),"entire original source-only diagnostic provenance");
 need(eq(v.original_snapshot_observation,originalMetadata(s,s.frozen)),"complete original source snapshot observation");
 for(const k of["original_ZIP_received","generic_controls_reexecuted","archived_code_executed","compiler_executed","native_executed","Torch_executed","original_qualifiers_reexecuted","original_application_outcomes_changed","runtime_qualified"])need(v[k]===false,"actual source-only scope "+k);
 need(v.Python_source_compiled===true&&v.qualification==="HOLD","exact source stage classification");
}

function partPlan(s,plan,m,receipts) {
 need(eq(Object.keys(plan).sort(),["schema","status","preparing_run","preparing_attempt","preparing_head","original_run","original_head","original_gate_artifact","whole_original_gate_ZIP","original_application_archives","limits","files","parts","windows","file_count","part_count","window_count","complete_raw_bytes","complete_compressed_part_bytes","actual_diagnostic_receipts","all_original_raw_files_retained_losslessly","every_original_file_has_exact_offset_and_whole_SHA256","stored_part_encoding","original_bytes_truncated","original_bytes_changed","original_failures_preserved","original_qualifiers_reexecuted","native_executed","Torch_executed","qualification"].sort()),"every exact original whole plan field");
 const c=s.c,l=c.window_plan;
 need(plan.schema==="heptatorch.affinity3434.application-report-preparation.complete-part-plan.v2"&&plan.status==="COMPLETE_FIXED_ORIGINAL_REPORT_PART_PLAN"&&plan.preparing_run===m.run.id&&plan.preparing_attempt===RECEIVING.attempt&&plan.preparing_head===m.run.head_sha&&plan.original_run===c.run_id&&plan.original_head===c.run_head&&plan.original_gate_artifact===c.artifact_id&&eq(plan.whole_original_gate_ZIP,c.zip),"entire fixed original plan origin");
 need(eq(plan.original_application_archives,Object.fromEntries(Object.entries(c.application_archives).map(([role,v])=>[role,{artifact_id:v.artifact_id,ZIP:v.zip}]))),"exact two complete original failed app artifact pins");
 need(eq(plan.limits,l)&&eq(plan.actual_diagnostic_receipts,receipts),"complete actual window limits and both original diagnostic receipts");
 for(const k of["all_original_raw_files_retained_losslessly","every_original_file_has_exact_offset_and_whole_SHA256","original_failures_preserved"])need(plan[k]===true,"complete original plan declaration "+k);
 for(const k of["original_bytes_truncated","original_bytes_changed","original_qualifiers_reexecuted","native_executed","Torch_executed"])need(plan[k]===false,"complete original plan restriction "+k);
 need(plan.qualification==="HOLD"&&plan.stored_part_encoding==="one complete original-codec zlib stream per exact raw interval","plan describes lossless storage only");
 need(Array.isArray(plan.files)&&plan.files.length===plan.file_count&&plan.file_count>0&&plan.file_count<=l.maximum_export_files&&Array.isArray(plan.parts)&&plan.parts.length===plan.part_count&&plan.part_count>0&&plan.part_count<=l.maximum_parts,"complete file and part census");
 const seen=new Set(),allparts=[],knownSeen=new Set();let total=0,compressed=0,proof=0,diag=0,otherGate=0;const appTotals={native22:0,retained:0},fileMap={};
 for(const [index,f]of plan.files.entries()){
 need(eq(Object.keys(f).sort(),["index","path","identity","classification","original_received_physical","parts","part_count"].sort())&&f.index===index,"entire exact file record");
 relative(f.path);need(!seen.has(f.path),"one exact original file once");seen.add(f.path);fileMap[f.path]=f;
 fact(f.identity,l.maximum_total_export_bytes,"full declared original file");
 const physical=f.original_received_physical;need(physical&&eq(Object.keys(physical).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&Object.values(physical).every(v=>typeof v==="string"&&/^[0-9]+$/.test(v))&&BigInt(physical.st_size)===BigInt(f.identity.bytes)&&BigInt(physical.st_nlink)===1n&&(BigInt(physical.st_mode)&61440n)===32768n,"complete original received physical record");
 if(f.path.startsWith("selected/")){
 const path=f.path.slice(9),known=c.known_exact_original_report_pins[path];
 need(f.classification==="complete-original-gate-file","original gate file class");
 need(path.startsWith("application-join/")||c.gate_context_members.includes(path),"only exact join prefix or configured original gate context");
 if(known){need(eq(f.identity,known),"independently known full large original pin");knownSeen.add(path);}
 else {need(f.identity.bytes<=c.limits.maximum_member_bytes,"other whole gate member retains original bound");otherGate+=f.identity.bytes;}
 }else if(f.path==="diagnostics/native22.json"||f.path==="diagnostics/retained.json"){
 need(f.classification==="complete-derived-diagnostic","complete diagnostic class");diag+=f.identity.bytes;
 }else{
 const match=/^applications\/(native22|retained)\/(selected\/|archive-metadata\/)/.exec(f.path);
 if(match){need(f.classification==="complete-original-application-file"&&f.identity.bytes<=c.application_limits.maximum_selected_member_bytes,"complete original app member bound");appTotals[match[1]]+=f.identity.bytes;}
 else {need(f.classification==="complete-receiver-proof"&&f.identity.bytes<=c.limits.maximum_new_proof_bytes,"whole new proof bound");proof+=f.identity.bytes;}
 }
 const count=Math.max(1,Math.ceil(f.identity.bytes/l.part_bytes));need(f.part_count===count&&Array.isArray(f.parts)&&f.parts.length===count,"all complete contiguous file intervals including exact empty file");
 let at=0;
 for(const [ordinal,pid]of f.parts.entries()){
 need(pid===allparts.length,"global original-file/part order without omission");
 const p=plan.parts[pid];need(p&&eq(Object.keys(p).sort(),["index","file_index","file","ordinal","file_offset","raw_identity","compressed_member","compressed_identity","transport_member","transport_role","encoded_characters","chunk_count","chunk_characters"].sort()),"all original interval fields");
 need(p.index===pid&&p.file_index===index&&p.file===f.path&&p.ordinal===ordinal&&p.file_offset===at,"whole exact source interval coordinate");
 fact(p.raw_identity,l.part_bytes,"raw original interval");fact(p.compressed_identity,l.maximum_part_encoded_characters,"compressed original interval");
 need(p.raw_identity.bytes===Math.min(l.part_bytes,f.identity.bytes-at),"full interval length and original last tail");
 const number=String(pid).padStart(6,"0");
 need(p.compressed_member==="pieces/part-"+number+".zlib"&&p.transport_member==="complete-report-part-"+number+".bin"&&p.transport_role==="complete-fixed-original-or-diagnostic-file-part"&&p.chunk_characters===16384,"exact original stored and transmitted member");
 need(Number.isSafeInteger(p.encoded_characters)&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.encoded_characters<=l.maximum_part_encoded_characters&&p.chunk_count===Math.ceil(p.encoded_characters/16384)&&p.compressed_identity.bytes>0,"complete interval codec extent");
 at+=p.raw_identity.bytes;compressed+=p.compressed_identity.bytes;allparts.push(pid);
 }
 need(at===f.identity.bytes,"full declared original file EOF");
 total+=f.identity.bytes;
 }
 need(knownSeen.size===10&&eq([...knownSeen].sort(),Object.keys(c.known_exact_original_report_pins).sort()),"all ten actual known large originals present in full");
 need(otherGate<=c.limits.maximum_selected_original_bytes&&proof<=c.limits.maximum_total_export_bytes-c.limits.maximum_selected_original_bytes&&diag<=l.maximum_diagnostic_total_bytes&&Object.values(appTotals).every(v=>v<=c.application_limits.maximum_selected_total_bytes),"all complete original/proof/diagnostic subgroup ceilings");
 need(total===plan.complete_raw_bytes&&total<=l.maximum_total_export_bytes&&compressed===plan.complete_compressed_part_bytes&&allparts.length===plan.part_count,"every declared original and compressed byte accounted for");
 const windows=[];let current=[],encoded=0,raw=0;
 function close(){if(current.length){windows.push({index:windows.length,parts:current,raw_bytes:raw,part_encoded_characters:encoded});current=[];encoded=0;raw=0;}}
 for(const p of plan.parts){if(current.length&&(encoded+p.encoded_characters>l.maximum_window_part_encoded_characters||raw+p.raw_identity.bytes>l.maximum_window_original_bytes||current.length>=128))close();current.push(p.index);encoded+=p.encoded_characters;raw+=p.raw_identity.bytes;}close();
 need(windows.length===plan.window_count&&windows.length>0&&windows.length<=l.maximum_windows&&eq(windows,plan.windows),"entire original deterministic actual compression window plan");
 const prefix=["source-admission/source-proof.json","complete-archive.json","complete-ZIP-readback.json","complete-TAR-readback.json","complete-official-custody.json","complete-join-copy-bindings.json"];
 for(const phase of["before","after"])for(const name of["run","jobs","artifacts","artifact"])prefix.push("official/"+phase+"/"+name+".json");
 need(eq(plan.files.slice(0,14).map(f=>f.path),prefix),"complete original source/proof/official prefix");
 const gatePaths=plan.files.filter(f=>f.classification==="complete-original-gate-file").map(f=>f.path);
 need(gatePaths.length<=c.limits.maximum_selected_file_count&&eq(gatePaths,gatePaths.slice().sort()),"whole selected gate census and producer order");
 for(const name of [...c.required_join_members,...c.required_gate_context_members])need(seen.has("selected/"+name),"each required complete original gate member");
 const appPaths=[],proofPaths=[],diagnosticPaths=[],receiptPaths=[];
 for(const role of["native22","retained"]){
  const base="applications/"+role+"/";
  const selected=["application/report.json","application/qualification/report.json","application/cold-binding/binding.json","application/native/report.json","application/pure/report.json","application/reference/report.json","staged-repository/stage-custody.json","workflow-archive-context.json"].sort();
  for(const name of selected)appPaths.push(base+"selected/"+name);
  for(const name of["manifest.json","checksums.json","readback.json"])appPaths.push(base+"archive-metadata/"+name);
  for(const name of["complete-ZIP-readback.json","complete-TAR-readback.json","complete-original-app-binding.json","official/before/artifact.json","official/after/artifact.json"])proofPaths.push(base+name);
  diagnosticPaths.push("diagnostics/"+role+".json");receiptPaths.push("diagnostics/"+role+"-receipt.json");
  for(const[label,name]of[["application","application/report.json"],["qualification","application/qualification/report.json"],["binding","application/cold-binding/binding.json"]])
   need(eq(fileMap[base+"selected/"+name]?.identity,c.application_archives[role].whole_original_reports[label].identity),"all three independently fixed complete gate/app copies");
 }
 need(eq(plan.files.map(f=>f.path),[...prefix,...gatePaths,...appPaths,...proofPaths,...diagnosticPaths,...receiptPaths]),"every complete declared file exactly once in original producer order without unknown paths");
 for(const row of receipts){
 need(eq(fileMap["diagnostics/"+row.role+".json"]?.identity,row.diagnostic_identity),"complete diagnostic bytes match the full interval plan");
 need(eq(fileMap["applications/"+row.role+"/selected/application/qualification/report.json"]?.identity,row.complete_original_qualification),"whole actual failed qualifier pin in plan");
 for(const [label,pin]of Object.entries(row.complete_original_report_inputs))need(eq(fileMap["applications/"+row.role+"/selected/application/"+label+"/report.json"]?.identity,pin),"whole actual diagnostic input file identity in plan");
 }
 return {complete_file_count:plan.file_count,complete_part_count:plan.part_count,complete_window_count:plan.window_count,
 complete_declared_raw_bytes:total,complete_declared_compressed_part_bytes:compressed,
 whole_interval_index_received:true,original_report_intervals_received_by_this_entry:false,
 all_original_raw_reports_received_by_host:false,window_execution_or_artifact_receipts_inferred:false};
}

function applicationBindings(s,result,receipts,plan) {
 const c=s.c,summary=s.json(s.sources[NS+"/actual-terminal-summary.json"]),files=new Map(plan.files.map(f=>[f.path,f.identity]));
 const expectedProfiles={};
 for(const role of["native22","retained","normal99"]){const p=summary.profiles[role],prefix="application-join/received/"+role;
 expectedProfiles[role]={application_identity:c.known_exact_original_report_pins[prefix+"-application.json"],
 application_status:p.observed.application_status,original_join_status:p.join_status,
 original_join_bounded_qualified:p.bounded_qualified,original_join_actual_counts:p.actual_counts,
 qualification_identity:c.known_exact_original_report_pins[prefix+"-qualification.json"],
 binding_identity:c.known_exact_original_report_pins[prefix+"-binding.json"]};}
 need(eq(result.original_profile_observations,expectedProfiles)&&result.original_join_status===summary.status,"every original profile status/count/report identity matches the entire independently fixed terminal summary");
 need(Array.isArray(result.complete_application_bindings)&&result.complete_application_bindings.length===2,"both complete actual original app binding receipts");
 for(const[i,role]of["native22","retained"].entries()){
 const b=result.complete_application_bindings[i],spec=c.application_archives[role],r=receipts[i],base="applications/"+role+"/";
 need(eq(Object.keys(b).sort(),["schema","role","original_artifact_before","original_artifact_after","original_ZIP","complete_original_XZ","complete_original_manifest","complete_original_manifest_file_count","complete_original_manifest_file_bytes","complete_qualifier_captured_report_inputs","complete_stage_source_pins","gate_application_copy_equals_original_archive","gate_qualification_copy_equals_original_archive","all_original_TAR_members_and_payloads_received","all_original_physical_report_records_verified","original_qualifier_reexecuted","archived_code_executed","native_executed","Torch_executed","original_failure_reclassified","original_failures_preserved","qualification"].sort()),"every actual complete app-binding field");
 need(b.schema==="heptatorch.affinity3434.application-report-preparation.original-app-binding.v2"&&b.role===role&&eq(b.original_ZIP,spec.zip)&&eq(b.original_artifact_before,b.original_artifact_after),"whole current app binding origin and stable original artifact");
 const a=b.original_artifact_before;
 need(a.id===spec.artifact_id&&a.name===spec.artifact_name&&a.size_in_bytes===spec.zip.bytes&&a.digest==="sha256:"+spec.zip.sha256&&a.expired===false&&a.workflow_run.id===c.run_id&&a.workflow_run.head_sha===c.run_head&&a.workflow_run.head_branch===c.branch&&a.workflow_run.repository_id===c.repository_id&&a.workflow_run.head_repository_id===c.repository_id,"full original failed app artifact origin");
 fact(b.complete_original_XZ,c.application_limits.maximum_original_zip_bytes,"whole original XZ");
 fact(b.complete_original_manifest,c.application_limits.maximum_manifest_bytes,"complete original ordinary manifest");
 need(eq(b.complete_original_manifest,files.get(base+"archive-metadata/manifest.json"))&&Number.isSafeInteger(b.complete_original_manifest_file_count)&&b.complete_original_manifest_file_count>0&&b.complete_original_manifest_file_count<=c.application_limits.maximum_original_file_count&&Number.isSafeInteger(b.complete_original_manifest_file_bytes)&&b.complete_original_manifest_file_bytes>=0&&b.complete_original_manifest_file_bytes<=c.application_limits.maximum_tar_bytes,"whole original app manifest identity and complete declared archive census");
 need(eq(b.complete_stage_source_pins,spec.complete_staged_input_pins)&&eq(Object.keys(b.complete_qualifier_captured_report_inputs).sort(),["native","pure","reference"]),"all independent fixed staged sources and exact three diagnostic inputs");
 for(const[name,row]of Object.entries(b.complete_qualifier_captured_report_inputs)){
 const member="application/"+name+"/report.json";
 need(eq(Object.keys(row).sort(),["member","original_path","complete_captured_input"].sort())&&row.member===member&&row.original_path===spec.root+"/"+member&&eq(Object.keys(row.complete_captured_input).sort(),["identity","physical"]),"exact original qualifier absolute report path and whole captured-input fields");
 need(eq(row.complete_captured_input.identity,r.complete_original_report_inputs[name])&&eq(row.complete_captured_input.identity,files.get(base+"selected/"+member)),"entire diagnostic/qualifier/part-plan report identity equality");
 const p=row.complete_captured_input.physical;
 need(eq(Object.keys(p).sort(),["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"].sort())&&Object.values(p).every(v=>sourceInteger(v,"complete captured physical")>=0n)&&sourceInteger(p.st_size,"size")===BigInt(row.complete_captured_input.identity.bytes)&&sourceInteger(p.st_nlink,"nlink")===1n&&(sourceInteger(p.st_mode,"mode")&61440n)===32768n,"all exact original qualifier physical fields");
 }
 for(const k of["gate_application_copy_equals_original_archive","gate_qualification_copy_equals_original_archive","all_original_TAR_members_and_payloads_received","all_original_physical_report_records_verified","original_failures_preserved"])need(b[k]===true,"complete binding preservation "+k);
 for(const k of["original_qualifier_reexecuted","archived_code_executed","native_executed","Torch_executed","original_failure_reclassified"])need(b[k]===false,"complete binding non-execution "+k);
 need(b.qualification==="HOLD","actual app binding remains custody-only");
 }
 fact(result.whole_original_gzip,c.limits.maximum_outer_member_bytes,"whole original gate gzip");
 fact(result.whole_original_gate_TAR,c.limits.maximum_tar_bytes,"whole original gate TAR");
 need(Number.isSafeInteger(result.complete_original_gate_file_count)&&result.complete_original_gate_file_count>0&&result.complete_original_gate_file_count<=c.limits.maximum_original_file_count&&result.complete_selected_original_gate_file_count===plan.files.filter(f=>f.classification==="complete-original-gate-file").length,"actual complete gate census and index selected census");
 return {all_original_profile_statuses_and_counts_from_fixed_summary:true,complete_app_binding_receipts:2,
 complete_captured_original_report_identities:6,full_raw_manifests_and_original_reports_received_by_host:false,
 original_input_physical_records_compared_exactly:true};
}

function receivePreparation(admitted,args) {
 const s=cache.get(admitted);need(s,"source admission from this exact fixed host instance");
 const c=s.c,m=receivingMetadata(s,args.complete_official);
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=67108864,"entire actual preparation log within explicit two-diagnostic+index64MiB log ceiling");
 const rows=s.transport.records(args.complete_job_log);
 const allowed=["PASS_COMPLETE_ORIGINAL_REPORT_PREPARATION_SOURCE_PINS","PASS_COMPLETE_FIXED_ORIGINAL_REPORT_PREPARATION_SOURCE_ONLY",
  "COMPLETE_READ_ONLY_ORIGINAL_FAILURE_DIAGNOSTIC","PASS_COMPLETE_FIXED_REPORT_BYTES_AND_LOSSLESS_PART_PREPARATION_ONLY",
  "COMPLETE_REPORT_PREPARATION_UPLOADS_FINALIZED"];
 const non=rows.filter(r=>allowed.includes(r.value.status));
 need(eq(non.map(r=>r.value.status),[allowed[0],allowed[1],allowed[2],allowed[2],allowed[3],allowed[4]]),"all six complete actual nonbinary producer records in exact order");
 const pinned=non[0].value,source=non[1].value,receipts=[non[2].value,non[3].value],result=non[4].value,final=non[5].value;
 need(eq(Object.keys(pinned).sort(),["complete_inputs","native_executed","status","Torch_executed"].sort())&&eq(pinned.complete_inputs,s.workflowPins)&&pinned.native_executed===false&&pinned.Torch_executed===false,"complete actual workflow pin preflight");
 sourceReceipt(s,source,m);
 need(eq(Object.keys(result).sort(),["schema","status","current_run","current_head","current_run_attempt","original_run","original_job","original_head","original_gate_artifact","whole_original_gate_ZIP","whole_original_gzip","whole_original_gate_TAR","complete_original_gate_file_count","complete_selected_original_gate_file_count","complete_part_preparation","complete_application_bindings","early_complete_diagnostic_receipts","original_profile_observations","original_join_status","all_three_received_archive_members_and_payloads_verified","original_failures_preserved","original_report_bytes_changed","original_report_bytes_truncated","archived_code_executed","original_qualifiers_reexecuted","compiler_executed","native_executed","Torch_executed","fourth_application_ZIP_received","full_window_host_receipt_pending","final_all_application_certification","runtime_qualified","full_pytorch_rewrite_complete","qualification"].sort()),"every exact complete preparing result field");
 need(eq(Object.keys(final).sort(),["schema","status","complete_original_upload_records","prepare_step_outcome","original_application_outcomes_changed","original_failures_preserved","native_executed","Torch_executed","full_window_host_receipt_pending","qualification"].sort()),"every exact actual upload receipt field");
 const expected=[];
 for(const[i,role]of["native22","retained"].entries()){
  const r=receipts[i];
  need(eq(Object.keys(r).sort(),["schema","status","role","original_gate_artifact","original_application_artifact","complete_original_qualification","complete_original_report_inputs","diagnostic_identity","compressed_identity","encoded_characters","chunk_count","original_failure_preserved","original_qualifier_reexecuted","native_executed","Torch_executed","qualification"].sort()),"all complete diagnostic receipt fields");
  need(r.schema==="heptatorch.affinity3434.application-report-preparation.diagnostic.v2"&&r.role===role&&r.original_gate_artifact===c.artifact_id&&r.original_application_artifact===c.application_archives[role].artifact_id,"exact actual diagnostic role and original artifacts");
  need(eq(r.complete_original_qualification,c.known_exact_original_report_pins["application-join/received/"+role+"-qualification.json"])&&eq(Object.keys(r.complete_original_report_inputs).sort(),["native","pure","reference"]),"full original qualifier identity and three complete actual reports");
  for(const [name,v]of Object.entries(r.complete_original_report_inputs))fact(v,c.application_limits.maximum_selected_member_bytes,"entire original diagnostic input "+name);
  fact(r.diagnostic_identity,c.window_plan.maximum_diagnostic_total_bytes,"whole actual diagnostic");fact(r.compressed_identity,c.limits.maximum_encoded_characters,"compressed actual diagnostic");
  need(Number.isSafeInteger(r.encoded_characters)&&r.encoded_characters===4*Math.ceil(r.compressed_identity.bytes/3)&&r.encoded_characters<=c.limits.maximum_encoded_characters&&r.chunk_count===Math.ceil(r.encoded_characters/16384),"all exact diagnostic codec extents");
  need(r.original_failure_preserved===true&&r.original_qualifier_reexecuted===false&&r.native_executed===false&&r.Torch_executed===false&&r.qualification==="HOLD","whole diagnostic restricted to original failed evidence");
  expected.push({member:"diagnostics/"+role+".json",role:"complete-read-only-original-failure-diagnostic"});
 }
 need(receipts.reduce((n,r)=>n+r.diagnostic_identity.bytes,0)<=c.window_plan.maximum_diagnostic_total_bytes,"both whole diagnostic raw files within total budget");
 expected.push({member:"complete-part-plan.json",role:"complete-original-file-and-window-index"});
 const binaryCandidates=rows.filter(r=>!allowed.includes(r.value.status));
 const population=binaryPopulation(binaryCandidates,expected,2*c.limits.maximum_encoded_characters+c.window_plan.maximum_window_index_encoded_characters);
 need(rows.length===population.rows.length+6,"every original JSON or binary-shaped log record accounted for, no unknown records ignored");
 const memberRows=name=>population.rows.filter(r=>r.value.original_member===name);
 const first=memberRows(expected[0].member),second=memberRows(expected[1].member),third=memberRows(expected[2].member);
 need(non[0].line<non[1].line&&non[1].line<non[2].line&&non[2].line<first[0].line&&first.at(-1).line<non[3].line&&non[3].line<second[0].line&&second.at(-1).line<third[0].line&&third.at(-1).line<non[4].line&&non[4].line<non[5].line,"complete diagnostic-before-next-archive and complete-index-before-finalization order");
 need(result.schema==="heptatorch.affinity3434.application-report-preparation.result.v2"&&result.current_run===m.run.id&&result.current_head===m.run.head_sha&&result.current_run_attempt===RECEIVING.attempt&&result.original_run===c.run_id&&result.original_job===c.job_id&&result.original_head===c.run_head&&result.original_gate_artifact===c.artifact_id&&eq(result.whole_original_gate_ZIP,c.zip),"whole actual fixed-original preparation result");
 need(eq(result.early_complete_diagnostic_receipts,receipts),"complete actual diagnostic receipt objects equal result");
 for(const k of["original_report_bytes_changed","original_report_bytes_truncated","archived_code_executed","original_qualifiers_reexecuted","compiler_executed","native_executed","Torch_executed","fourth_application_ZIP_received","runtime_qualified","full_pytorch_rewrite_complete"])need(result[k]===false,"actual preparation-only restriction "+k);
 need(result.all_three_received_archive_members_and_payloads_verified===true&&result.original_failures_preserved===true&&result.full_window_host_receipt_pending===true&&result.final_all_application_certification==="UNKNOWN"&&result.qualification==="HOLD","actual byte preparation never confers application qualification");
 need(final.schema==="heptatorch.affinity3434.application-report-preparation.upload.v2"&&final.prepare_step_outcome==="success"&&eq(final.complete_original_upload_records,Object.fromEntries(Object.entries(m.artifacts).map(([role,v])=>[role,{upload_outcome:"success",complete_artifact:v}]))),"both actual finalized artifact objects equal the complete official resources");
 need(final.original_application_outcomes_changed===false&&final.original_failures_preserved===true&&final.native_executed===false&&final.Torch_executed===false&&final.full_window_host_receipt_pending===true&&final.qualification==="HOLD","actual finalization preserves original failures and pending full reports");
 const bytes={},texts={},values={},proofs={};
 for(const[i,role]of["native22","retained"].entries()){
  const receipt=receipts[i],name="diagnostics/"+role+".json";
  const got=s.transport.decodeChunks(population.rows,name,"complete-read-only-original-failure-diagnostic",receipt.diagnostic_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.window_plan.maximum_diagnostic_total_bytes,maximumEncodedCharacters:c.limits.maximum_encoded_characters});
  need(eq(got.proof.compressed_identity,receipt.compressed_identity)&&got.proof.chunks===receipt.chunk_count,"whole actual diagnostic decoded EOF/CRC/hash and complete population");
  const text=s.utf8.decode(got.bytes);pin(text,receipt.diagnostic_identity,"entire diagnostic UTF8 text");const value=s.json(text);
  need(value.schema==="heptatorch.affinity3434.original-application-diagnostic.v1"&&value.profile===role&&value.qualification==="HOLD"&&["COMPLETE_READ_ONLY_ORIGINAL_REPORT_DIAGNOSIS","FAIL_DIAGNOSTIC_INPUT_SCHEMA"].includes(value.status),"entire actual diagnostic schema and success-or-UNKNOWN scope");
  for(const k of["original_qualification_reclassified","original_qualifier_executed","Torch_executed","native_executed","HIA_VM_executed","input_objects_mutated","independent_fixture_or_owner_cas_validation_executed"])need(value[k]===false,"diagnostic cannot reclassify original result "+k);
  need(value.original_complete_raw_reports_must_be_saved_separately===true&&value.whole_file_identity_and_manifest_binding==="required external caller responsibility; not inferred from parsed objects","full original inputs remain a separate receiving obligation");
  if(value.status==="FAIL_DIAGNOSTIC_INPUT_SCHEMA")need(value.diagnostic_scope==="UNKNOWN"&&value.failure,"actual missing diagnostic values remain UNKNOWN");
  else need(value.diagnostic_scope==="COMPLETE_FIXED_REPORT_FIELDS_ONLY"&&value.original_qualification_first_failure_reexecuted===false&&value.complete_original_qualification_failure&&typeof value.complete_original_qualification_failure.message==="string","whole original failure and bounded completed diagnostic");
  bytes[name]=got.bytes;texts[name]=text;values[name]=value;proofs[name]=got.proof;
 }
 const er=result.complete_part_preparation;need(eq(Object.keys(er).sort(),["complete_plan","file_count","part_count","window_count","windows","complete_raw_bytes","complete_compressed_part_bytes","complete_index_encoded_characters","all_original_files_stored_as_full_lossless_intervals","full_window_host_receipt_pending"].sort()),"every complete part-preparation result field");fact(er.complete_plan,c.window_plan.maximum_handoff_index_bytes,"entire actual file/interval/window index");
 const index=s.transport.decodeChunks(population.rows,"complete-part-plan.json","complete-original-file-and-window-index",er.complete_plan,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:c.window_plan.maximum_handoff_index_bytes,maximumEncodedCharacters:c.window_plan.maximum_window_index_encoded_characters});
 const indexText=s.utf8.decode(index.bytes);pin(indexText,er.complete_plan,"entire index UTF8 text");const plan=s.json(indexText);
 const checked=partPlan(s,plan,m,receipts),bindings=applicationBindings(s,result,receipts,plan);
 const chars=third.reduce((n,r)=>n+r.value.encoded.length,0);
 need(er.file_count===plan.file_count&&er.part_count===plan.part_count&&er.window_count===plan.window_count&&eq(er.windows,plan.windows.map(w=>w.index))&&er.complete_raw_bytes===plan.complete_raw_bytes&&er.complete_compressed_part_bytes===plan.complete_compressed_part_bytes&&er.complete_index_encoded_characters===chars&&er.all_original_files_stored_as_full_lossless_intervals===true&&er.full_window_host_receipt_pending===true,"all original index and result counts agree, no interval receipt inferred");
 for(const w of plan.windows)need(w.part_encoded_characters+chars<=c.window_plan.maximum_window_encoded_characters,"actual complete future index+window extents stay within original bound");
 bytes["complete-part-plan.json"]=index.bytes;texts["complete-part-plan.json"]=indexText;values["complete-part-plan.json"]=plan;proofs["complete-part-plan.json"]=index.proof;
 return {report:{schema:"heptatorch.affinity3434.application-report-preparation.early-host-receipt.v2",
 status:"PASS_COMPLETE_ACTUAL_DIAGNOSTIC_AND_PART_INDEX_BYTES_ONLY",
 actual_receiving_run:m.run.id,actual_receiving_job:m.job.id,actual_receiving_head:m.run.head_sha,
 complete_official_metadata:m.complete_raw_identities,complete_original_job_log:identity(args.complete_job_log),
 complete_actual_source_receipt:source,complete_finalized_output_artifacts:m.artifacts,
 complete_received_payloads:proofs,complete_received_payload_bytes:Object.values(bytes).reduce((n,v)=>n+v.length,0),
 complete_encoded_characters:population.encoded,complete_plan_validation:checked,complete_original_binding_validation:bindings,
 complete_original_diagnostic_receipts:receipts,
 diagnostic_states:Object.fromEntries(["native22","retained"].map(role=>[role,{status:values["diagnostics/"+role+".json"].status,scope:values["diagnostics/"+role+".json"].diagnostic_scope}])),
 complete_preparing_result:result,original_failures_preserved:true,
 original_full_report_intervals_received_by_host:false,original_ZIPs_received_by_host:false,
 whole_archive_verified_by_fixed_CI_producer:true,whole_archive_independently_recomputed_by_host:false,
 global_first_difference_ordinal_independently_replayed_from_all_original_raw_reports:false,
 original_qualifiers_reexecuted:false,native_reexecuted:false,Torch_reexecuted:false,
 full_window_host_receipt_pending:true,final_all_application_certification:"UNKNOWN",qualification:"HOLD"},
 complete_received_bytes:bytes,complete_received_JSON_texts:texts,complete_received_values:values};
}

return Object.freeze({admitSources,receivePreparation});
}
