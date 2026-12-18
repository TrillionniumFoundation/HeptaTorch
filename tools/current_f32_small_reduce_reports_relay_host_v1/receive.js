function createOwner69ReportsRelayHost(identity) {
"use strict";
const PINS={
  "tools/current_f32_small_reduce_reports_relay_v1/receive.py": {
    "bytes": 30935,
    "sha256": "ab3e6e8badfb4bb6acd1162ff35fd17da9d3225791867831c0ac38ebdca018d2"
  },
  "tools/current_f32_small_reduce_reports_relay_v1/source-contract.json": {
    "bytes": 142215,
    "sha256": "01eab0c1d94258e030fd3b8ead2795aaa0f63ddccb39e1ef7deeb3a6b733806f"
  },
  "tools/current_f32_small_reduce_reports_relay_v1/complete-original-census.json": {
    "bytes": 171263,
    "sha256": "15b92dc4382c9ee385205f4fabd250bca831a9bd184ad204e625524d4cd10e05"
  },
  "tools/current_f32_small_reduce_reports_relay_v1/actual-recovery.json": {
    "bytes": 28551,
    "sha256": "f7bee0f49932abe9617f09761b738a2baf5b41922c75713a4fc6d6a872e1c2f2"
  },
  "tools/current_f32_small_reduce_reports_relay_v1/README.md": {
    "bytes": 5115,
    "sha256": "ebb8c2b5800a0fabdc6c671dce2ffda4b0a1e640f90ccde0dd424142815d0775"
  },
  "tools/current_f32_small_reduce_reports_relay_v1/source-edits.json": {
    "bytes": 122173,
    "sha256": "0802cf1915c82e2d0f5d0b1311b073e2f306a9ae15580bd7bbdd9f43e0a61fbc"
  },
  ".github/workflows/hia-current-f32-small-reduce-reports-relay.yml": {
    "bytes": 11349,
    "sha256": "f18708d55c152657fcb8b8fb2bbf5d2415041817748ee14b316453db1fced686"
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
  "tools/current_f32_small_reduce_reports_relay_host_v1/original-qualifier.py": {
    "bytes": 15186,
    "sha256": "b1dd3d98f5a8778d328f2affca6af1f9a4a4a106f0e4c97bd0b55c57bd5b1b22"
  }
};
const NS="tools/current_f32_small_reduce_reports_relay_v1";
const HOST="tools/current_f32_small_reduce_reports_relay_host_v1";
const CODEC_FIELDS=["original_member","role","complete_identity","compressed_identity","encoding","chunk_index","chunk_count","text_offset","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip","encoded"];
const CHUNK_KEYS=["status",...CODEC_FIELDS].sort();
const FIELDS=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
const cache=new WeakMap();
function need(v,r){if(!v)throw Error("Owner69 complete reports host: "+r);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v!==null&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function eq(a,b){return canon(a)===canon(b);}
function pin(raw,want,label){need(typeof raw==="string"||raw instanceof Uint8Array,"whole raw input "+label);const got=identity(raw);need(eq(got,want),"whole identity "+label);return got;}
function jsonFrom(parse,text){return parse(text).value;}
function admitSources(input){
 need(input&&typeof input==="object"&&!Array.isArray(input),"complete source map");
 need(eq(Object.keys(input).sort(),Object.keys(PINS).sort()),"exact complete source population");
 const sources={};for(const[n,p]of Object.entries(PINS)){need(typeof input[n]==="string","whole source text "+n);pin(input[n],p,n);sources[n]=input[n];}
 const deps=JSON.parse(sources["tools/whole_payload_host_v2/dependencies.json"]);
 const parse=new Function(sources["tools/complete_original_job_logs_host_v1/strict-json.js"])();
 const streaming=new Function("return ("+sources["tools/whole_payload_host_v2/streaming-sha256.js"]+");")()();
 const codec=new Function(deps.codec.source)();
 const transport=new Function("return ("+sources["tools/explicit2492_short32_failure_host_v1/transport.js"]+");")()(identity,codec,parse,streaming);
 const utf8=new Function("return ("+sources["tools/complete_original_job_logs_host_v1/utf8.js"]+");")()();
 const json=text=>jsonFrom(parse,text);
 const contract=json(sources[NS+"/source-contract.json"]),ledger=json(sources[NS+"/source-edits.json"]);
 const census=json(sources[NS+"/complete-original-census.json"]),capsule=json(sources[NS+"/actual-recovery.json"]);
 const old=json(sources["tools/current_f32_small_reduce_failure_recovery_v1/source-contract.json"]),workflow=json(sources[contract.current_workflow]);
 need(contract.schema==="heptatorch.owner69.complete-critical-reports-relay.contract.v1"
 &&contract.actual_recovery.run_id===50235045834&&contract.actual_recovery.artifact_id===17200024235
 &&contract.critical_original_file_count===10&&contract.critical_original_file_bytes===3164169
 &&contract.whole_archive_member_count===363&&contract.complete_reports_file_count===274&&contract.public_qualification==="HOLD","exact actual profile");
 need(sources[HOST+"/original-qualifier.py"].includes('TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",\n                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",\n                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")'),"whole original qualifier and exact14 fields");
 for(const[n,p]of Object.entries({...ledger.current_sources,...ledger.fixed_original_source_pins}))pin(sources[n],p,"producer "+n);
 const expectedPins={...ledger.current_sources,...ledger.fixed_original_source_pins,[NS+"/source-edits.json"]:identity(sources[NS+"/source-edits.json"])};
 const sorted=Object.fromEntries(Object.entries(expectedPins).sort(([a],[b])=>a<b?-1:a>b?1:0));
 need(workflow.jobs.relay.steps[1].run===ledger.workflow_pin_prefix+JSON.stringify(sorted,null,2)+ledger.workflow_pin_suffix,"entire literal workflow source gate");
 const admitted=Object.freeze({schema:"heptatorch.owner69.complete-critical-reports-relay.host-admission.v1",status:"PASS_ALL_COMPLETE_SOURCE_INPUTS_ONLY",complete_source_count:Object.keys(PINS).length,complete_sources:Object.fromEntries(Object.entries(PINS).map(([n,p])=>[n,{...p}])),actual_positive_received:false,Python_executed:false,native_executed:false});
 cache.set(admitted,{sources,contract,ledger,census,capsule,old,workflow,transport,utf8,json,expectedPins});return admitted;
}
function one(rows,status){const found=rows.filter(r=>r.value.status===status);need(found.length===1,"exact one "+status);return found[0].value;}
function binaryPopulation(rows,allowed,max){
 const selected=rows.filter(r=>CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k)));let encoded=0;
 for(const r of selected){const v=r.value;need(v.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK","every binary-shaped row has exact status");need(eq(Object.keys(v).sort(),CHUNK_KEYS),"all and only12 codec fields");need(allowed.has(v.original_member)&&allowed.get(v.original_member)===v.role,"every member and role expected");need(typeof v.encoded==="string"&&v.encoded.length<=16384,"bounded original chunk");encoded+=v.encoded.length;}
 need(encoded<=max,"complete encoded log bound");
 for(const[member]of allowed){const p=selected.filter(r=>r.value.original_member===member);need(p.length>0&&p.length===p[0].value.chunk_count,"complete stream population");for(let i=0;i<p.length;i++)need(p[i].value.chunk_index===i&&p[i].value.chunk_count===p.length&&p[i].value.text_offset===i*16384,"ordered complete chunks without duplicate or gap");}
 return {rows:selected,encoded};
}
function originalRecords(c,inv){
 need(inv.schema==="heptatorch.owner69.complete-critical-reports-relay.inventory.v1"&&inv.status==="COMPLETE_ORIGINAL_OWNER69_TEN_REPORT_FILES"
 &&eq(inv.fixed_recovery,c.actual_recovery)&&eq(inv.original_failure,c.original_failure)
 &&inv.complete_original_file_count===10&&inv.complete_original_file_bytes===3164169&&inv.complete_stream_count_including_inventory===21
 &&inv.entire_reports_artifact_read_and_all_363_members_rehashed===true&&inv.all274_original_report_identities_verified===true
 &&inv.all274_reports_received_by_host===false&&inv.original_report_bytes_parsed_or_modified===false&&inv.original_reports_truncated===false
 &&inv.original_failure_reclassified===false&&inv.public_qualification==="HOLD","exact inventory scope");
 need(Array.isArray(inv.complete_original_files)&&inv.complete_original_files.length===10,"all10 original files");
 for(let i=0;i<10;i++){const g=inv.complete_original_files[i],e=c.critical_original_files[i];need(g.original_path===e.original_path&&g.archive_path===e.archive_path&&eq(g.identity,e.identity)&&g.stream_member==="original-owner69/"+e.original_path&&g.stream_role==="owner69-critical-original-whole-file","ordered exact original file "+i);}
 for(const k of["original_predicates_changed","archived_code_executed","compiler_executed","native_executed","Torch_executed","original_qualifier_reexecuted","numerical_qualification_inferred"])need(inv[k]===false,"no extra execution or qualification "+k);
}
function metadata(s,raw,head){
 const{contract,workflow,json}=s;need(typeof head==="string"&&/^[0-9a-f]{40}$/.test(head),"explicit published head");
 need(raw&&Object.keys(raw).sort().join(",")==="artifacts,jobs,run","complete3 official raw resources");
 for(const v of Object.values(raw))need(typeof v==="string"&&identity(v).bytes<=32*1048576,"bounded whole metadata");
 const run=json(raw.run),jobs=json(raw.jobs),artifacts=json(raw.artifacts);
 need(run.repository.full_name===contract.repository&&run.path===contract.current_workflow&&run.head_sha===head
 &&run.status==="completed"&&run.run_attempt===1&&["push","workflow_dispatch"].includes(run.event)
 &&["main","hia/continuation-20261215"].includes(run.head_branch),"actual current relay run");
 need(jobs.total_count===1&&jobs.jobs.length===1,"entire single job");const job=jobs.jobs[0];
 need(job.run_id===run.id&&job.head_sha===head&&job.status==="completed"&&job.run_attempt===run.run_attempt&&job.steps.length===9,"actual current job");
 const names=["Set up job",...workflow.jobs.relay.steps.map(s=>s.name),"Post "+workflow.jobs.relay.steps[0].name,"Complete job"],numbers=[1,2,3,4,5,6,7,14,15];
 const retried=job.steps[4].conclusion==="failure",want=["success","success","success","success",retried?"failure":"success",retried?"success":"skipped","success","success","success"];
 for(let i=0;i<9;i++)need(job.steps[i].name===names[i]&&job.steps[i].number===numbers[i]&&job.steps[i].status==="completed"&&job.steps[i].conclusion===want[i],"complete step "+i);
 need(run.conclusion===(retried?"failure":"success")&&job.conclusion===run.conclusion,"preserve upload failure with a successful retry");
 need(Number.isSafeInteger(artifacts.total_count)&&artifacts.total_count===artifacts.artifacts.length&&artifacts.total_count>=1&&artifacts.total_count<=2&&new Set(artifacts.artifacts.map(a=>a.id)).size===artifacts.total_count,"entire artifact census");
 for(const a of artifacts.artifacts)need(a.workflow_run.id===run.id&&a.workflow_run.head_sha===head&&a.expired===false,"current artifact run/head");
 return{run,job,artifacts:artifacts.artifacts,retried,raw_identities:Object.fromEntries(Object.entries(raw).map(([k,v])=>[k,identity(v)]))};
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

function receive(admitted,args){
 const s=cache.get(admitted);need(s,"sources admitted by this actual module instance");
 const{contract:c,ledger,census,capsule,old,transport,utf8,json}=s,m=metadata(s,args.complete_official,args.expected_head);
 need(typeof args.complete_job_log==="string"&&identity(args.complete_job_log).bytes<=8*1048576,"complete bounded current log");
 const rows=transport.records(args.complete_job_log),pinned=one(rows,"PASS_COMPLETE_OWNER69_CRITICAL_RELAY_SOURCE_PINS");
 need(eq(Object.keys(pinned.complete_fixed_inputs).sort(),Object.keys(s.expectedPins).sort()),"actual source gate population");
 for(const[n,p]of Object.entries(s.expectedPins))need(eq(pinned.complete_fixed_inputs[n].identity,p),"actual whole source pin "+n);
 const source=one(rows,"PASS_COMPLETE_OWNER69_REPORTS_RELAY_SOURCES_ONLY");
 need(source.source_only===true&&source.current_run===m.run.id&&source.current_head===m.run.head_sha,"actual source-only gate");
 const execution=one(rows,"PASS_COMPLETE_OWNER69_TEN_ORIGINAL_REPORT_FILES_ONLY");
 need(execution.source_only===false&&execution.current_run===m.run.id&&execution.current_head===m.run.head_sha
 &&execution.fixed_recovery_run===50235045834&&execution.fixed_reports_artifact===17200024235
 &&execution.original_native_run===50216933501&&execution.original_native_job===154874881037
 &&execution.whole_reports_ZIP_received===true&&execution.all363_archive_files_rehashed===true
 &&execution.all274_report_identities_verified===true&&execution.complete_ten_original_files_exported===true
 &&execution.original_native_archive_redownloaded===false&&execution.original_failure_reclassified===false
 &&execution.public_qualification==="HOLD","complete actual read-only execution");
 for(const k of["original_predicates_changed","original_qualifier_reexecuted","archived_code_executed","compiler_executed","native_executed","Torch_executed","numerical_qualification_inferred"])need(execution[k]===false,"read-only scope "+k);
 const finalized=one(rows,"COMPLETE_OWNER69_CRITICAL_RELAY_UPLOAD_FINALIZED");
 const name="owner69-ten-original-reports-"+m.run.id+"-"+m.run.run_attempt+(m.retried?"-retry":"");
 const final=m.artifacts.filter(a=>a.id===finalized.artifact_id);
 need(final.length===1&&final[0].name===name&&finalized.artifact_name===name&&final[0].size_in_bytes===finalized.bytes&&final[0].digest==="sha256:"+finalized.sha256
 &&finalized.read_only_receive_step_outcome==="success"&&finalized.original_failure_remains==="failure"
 &&finalized.original_qualifier_reexecuted===false&&finalized.original_production_guard_changed===false&&finalized.native_qualification_claimed===false,"complete finalized retained artifact");
 const allowed=new Map(c.critical_original_files.map(r=>["original-owner69/"+r.original_path,"owner69-critical-original-whole-file"]));
 for(const n of c.complete_original_proofs)allowed.set("recovery-proof/"+n,"owner69-critical-whole-transport-proof");
 for(const n of["complete-reports-ZIP-readback.json","complete-official-custody.json","source-admission/source-proof.json","complete-critical-inventory.json"])allowed.set("current-proof/"+n,"owner69-critical-whole-transport-proof");
 const pop=binaryPopulation(rows,allowed,c.limits.maximum_encoded_characters);
 need(allowed.size===21&&pop.encoded===execution.complete_export.complete_encoded_characters&&execution.complete_export.complete_original_files===10&&execution.complete_export.complete_original_file_bytes===3164169&&execution.complete_export.complete_streams===21,"complete finite stream census");
 need(rows.filter(r=>!CODEC_FIELDS.some(k=>Object.prototype.hasOwnProperty.call(r.value,k))).length===4,"all ordinary status rows accounted for");
 const texts={},receipts={};
 function decode(n,p,proof){const got=transport.decodeChunks(pop.rows,n,allowed.get(n),p,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:proof?1048576:67108864,maximumEncodedCharacters:4194304});const raw=utf8.decode(got.bytes);pin(raw,p,n);texts[n]=raw;receipts[n]=got.proof;return raw;}
 const inventoryName="current-proof/complete-critical-inventory.json",inv=json(decode(inventoryName,execution.complete_export.complete_export_inventory,true));
 originalRecords(c,inv);
 const proofNames=[...allowed.keys()].filter(n=>n!==inventoryName&&!n.startsWith("original-owner69/")).sort();
 need(eq(Object.keys(inv.complete_transport_proofs).sort(),proofNames),"all and only10 complete proof files");
 for(const r of inv.complete_original_files)decode(r.stream_member,r.identity,false);
 const proofs={};for(const n of proofNames){const r=inv.complete_transport_proofs[n];need(r.stream_member===n&&r.stream_role===allowed.get(n),"whole proof role");proofs[n]=json(decode(n,r.identity,true));}
 const zip=proofs["current-proof/complete-reports-ZIP-readback.json"];
 need(eq(zip.ZIP,c.actual_recovery.zip)&&zip.member_count===363&&zip.complete_ZIP_received===true&&zip.all_member_names_modes_offsets_sizes_and_CRC_verified===true
 &&zip.every_compressed_member_through_deflate_EOF===true&&zip.every_retained_member_rehashed_in_full===true&&eq(Object.keys(zip.complete_members).sort(),c.whole_archive_members)&&zip.geometry.all_physical_ZIP_bytes_accounted_for===true,"entire363 member ZIP receipt");
 let total=0;for(const[n,r]of Object.entries(zip.complete_members)){need(Number.isSafeInteger(r.identity.bytes)&&r.identity.bytes>=0&&r.identity.bytes<=67108864,"complete archive member bounds");total+=r.identity.bytes;if(c.known_archive_member_pins[n])need(eq(r.identity,c.known_archive_member_pins[n]),"complete known original member "+n);}
 need(total<=201326592,"entire expanded archive bound");
 for(const r of inv.complete_original_files)need(eq(zip.complete_members[r.archive_path].identity,r.identity),"every received critical file belongs to fixed archive");
 const ci=proofs["recovery-proof/complete-original-group-inventory.json"];
 need(ci.group==="reports"&&ci.complete_original_file_count===274&&ci.complete_original_files.length===274&&ci.complete_stream_count_including_inventory===281
 &&ci.fixed_original_run===old.run_id&&ci.fixed_original_job===old.job_id&&ci.fixed_original_head===old.run_head&&ci.fixed_original_artifact===old.artifact_id&&eq(ci.complete_original_ZIP,old.zip)
 &&eq(ci.complete_original_files.map(r=>r.original_path),old.groups.reports.members),"complete original ordered274 inventory");
 const cc=proofs["recovery-proof/complete-fixed-group-census.json"];
 need(cc.all_group_files===313&&cc.all_group_bytes===110484732&&cc.original_file_count===60655&&cc.original_file_bytes===3478850611&&cc.selected_members_truncated===false
 &&eq(cc.entire_disjoint_group_population.reports,census.entire_disjoint_group_population.reports)&&eq(cc.entire_disjoint_group_population.sources,census.entire_disjoint_group_population.sources),"complete original shared census across actual jobs");
 const tar=proofs["recovery-proof/complete-fixed-TAR-readback.json"];
 need(tar.original_file_count===60655&&tar.original_manifest_file_count===60655&&tar.original_regular_file_bytes===3478850611&&tar.selected_file_count===274
 &&tar.all_original_payloads_whole_rehashed===true&&tar.all_original_names_modes_order_and_sizes_verified===true&&tar.whole_TAR.complete_XZ_CRC64_and_EOF===true
 &&tar.whole_TAR.entire_TAR_including_end_records_and_padding_received===true&&tar.whole_TAR.concatenated_or_trailing_XZ_bytes===false
 &&eq(Object.keys(tar.complete_selected_files).sort(),Object.keys(c.complete_report_identities).sort()),"entire original TAR and selected-file scope");
 for(const r of ci.complete_original_files)need(r.original_archive==="tar"&&r.stream_member==="original-tar/"+r.original_path&&r.stream_role==="owner69-original-reports-whole-file"
 &&eq(r.identity,c.complete_report_identities[r.original_path])&&eq(r.original_group_record,cc.entire_disjoint_group_population.reports.files[r.original_path])
 &&eq(r.received_physical,tar.complete_selected_files[r.original_path].received_physical)&&eq(r.identity,zip.complete_members["received/selected/"+r.original_path].identity),"each original full report identity and custody");
 for(const[n,r]of Object.entries(ci.complete_transport_proofs))pin(texts["recovery-proof/"+n],r.identity,"original proof "+n);
 const originalZip=proofs["recovery-proof/complete-fixed-ZIP-readback.json"];
 need(eq(originalZip.ZIP,old.zip)&&originalZip.member_count===4&&originalZip.complete_ZIP_received===true&&originalZip.every_compressed_member_through_deflate_EOF===true,"complete original754MB archive retained");
 const stage=proofs["recovery-proof/complete-original-stage-custody.json"];
 need(stage.complete_fixed_source_count===35&&eq(stage.complete_fixed_source_identities,old.whole_original_stage_inputs),"entire original35-stage custody");
 const oc=proofs["recovery-proof/complete-official-custody.json"];
 need(oc.every_original_record_unchanged===true&&eq(oc.before,oc.after)&&eq(oc.before.run,old.expected_run_metadata)
 &&eq([...oc.before.jobs].sort((a,b)=>a.id-b.id),[...old.expected_jobs].sort((a,b)=>a.id-b.id))
 &&eq([...oc.before.artifacts].sort((a,b)=>a.id-b.id),[...old.expected_artifacts_metadata].sort((a,b)=>a.id-b.id)),"all original terminal failure metadata");
 const cur=proofs["current-proof/complete-official-custody.json"],want={run:json(capsule.complete_official.run),jobs:json(capsule.complete_official.jobs).jobs,artifacts:json(capsule.complete_official.artifacts).artifacts};
 need(cur.every_original_record_unchanged===true&&eq(cur.before,cur.after)&&eq(cur.before.run,want.run)
 &&eq([...cur.before.jobs].sort((a,b)=>a.id-b.id),[...want.jobs].sort((a,b)=>a.id-b.id))
 &&eq([...cur.before.artifacts].sort((a,b)=>a.id-b.id),[...want.artifacts].sort((a,b)=>a.id-b.id))
 &&cur.aggregate_recovery_run_conclusion==="failure"&&cur.selected_reports_job_conclusion==="success","complete successful reports-group origin with aggregate failure preserved");
 const os=proofs["recovery-proof/source-admission/source-proof.json"],ns=proofs["current-proof/source-admission/source-proof.json"];
 need(os.status==="PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"&&ns.status==="PASS_COMPLETE_OWNER69_REPORTS_RELAY_SOURCES_ONLY"
 &&eq(ns.source_contract,identity(s.sources[NS+"/source-contract.json"]))&&eq(ns.source_ledger,identity(s.sources[NS+"/source-edits.json"]))
 &&eq(ns.entire_expected_archive_names,c.whole_archive_members)&&eq(ns.known_archive_member_pins,c.known_archive_member_pins),"both complete source proofs");
 function sourcePins(proof,pins){for(const[rel,p]of Object.entries(pins)){const found=Object.entries(proof.complete_current_sources).filter(([n])=>n.endsWith("/"+rel));need(found.length===1&&eq(found[0][1].identity,p),"whole actual admitted source "+rel);}}
 sourcePins(os,ledger.fixed_original_source_pins);sourcePins(ns,s.expectedPins);sourcePins(ns,{[c.current_workflow]:identity(s.sources[c.current_workflow])});
 for(const p of[os,ns.entire_original_source_gate])need(p.complete_generic_ZIP_controls.positive_count===3&&p.complete_generic_ZIP_controls.rejection_count===12&&p.complete_generic_XZ_TAR_controls.positive_count===1&&p.complete_generic_XZ_TAR_controls.rejection_count===20,"all original complete source controls passed");
 for(const p of[ci,tar,originalZip,oc,cur,os,ns])need(p.original_failure_reclassified===false,"every full proof preserves original failure");
 const pure=json(texts["original-owner69/application/pure/report.json"]),reference=json(texts["original-owner69/application/reference/report.json"]),diagnosis=diagnose(pure,reference);
 const report={schema:"heptatorch.owner69.complete-critical-reports-relay.host-receipt.v1",status:"PASS_COMPLETE_TEN_ORIGINAL_REPORT_FILES_AND_ALL_TRANSPORT_PROOFS_ONLY",
 actual_run:m.run.id,actual_job:m.job.id,actual_head:m.run.head_sha,actual_run_conclusion:m.run.conclusion,complete_official_metadata:m.raw_identities,complete_job_log:identity(args.complete_job_log),
 fixed_recovery:c.actual_recovery,original_native_failure:c.original_failure,complete_original_file_count:10,complete_original_file_bytes:3164169,complete_streams:21,
 complete_encoded_characters:pop.encoded,complete_payload_receipts:receipts,complete_original_zip_members:363,complete_original_report_identities:274,complete_original_archive_raw_bytes:total,
 all274_reports_received_by_host:false,complete_retained_current_artifact:final[0],diagnosis,archived_code_executed:false,Python_qualifier_reexecuted:false,native_reexecuted:false,
 original_failure_reclassified:false,public_qualification:"HOLD"};
 return{report,complete_received_file_texts:texts,complete_original_tensor_differences:diagnosis};
}

function controls(sources){
 const admitted=admitSources(sources),s=cache.get(admitted),results=[];
 function reject(name,body){try{body();}catch(e){results.push({name,rejected:true,error_type:e.name,message:e.message,fixture_not_actual_relay:true});return;}throw Error("negative admitted "+name);}
 const n=Object.keys(PINS)[0],missing={...sources};delete missing[n];
 reject("missing-whole-source",()=>admitSources(missing));
 reject("extra-whole-source",()=>admitSources({...sources,"unexpected-file":"x"}));
 reject("changed-whole-source",()=>admitSources({...sources,[n]:sources[n]+" "}));
 const role="owner69-control",member="whole-control",sample={status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,complete_identity:{bytes:1,sha256:"0".repeat(64)},compressed_identity:{bytes:9,sha256:"1".repeat(64)},encoding:"base64-zlib",chunk_index:0,chunk_count:1,text_offset:0,chunk_text_sha256:"2".repeat(64),complete_zlib_EOF_and_byte_roundtrip:true,encoded:"eA=="};
 const allowed=new Map([[member,role]]),row=value=>({line:1,value});
 need(binaryPopulation([row(sample)],allowed,4).encoded===4,"generic bounded row population");
 reject("unknown-binary-status",()=>binaryPopulation([row({...sample,status:"UNKNOWN"})],allowed,4));
 reject("wrong-binary-role",()=>binaryPopulation([row({...sample,role:"other"})],allowed,4));
 reject("extra-binary-member",()=>binaryPopulation([row(sample),row({...sample,original_member:"extra"})],allowed,8));
 reject("extra-codec-field",()=>binaryPopulation([row({...sample,unaccounted:true})],allowed,4));
 reject("missing-codec-field",()=>{const x={...sample};delete x.encoding;binaryPopulation([row(x)],allowed,4);});
 reject("duplicate-binary-chunk",()=>binaryPopulation([row(sample),row(sample)],allowed,8));
 reject("wrong-first-chunk",()=>binaryPopulation([row({...sample,chunk_index:1})],allowed,4));
 reject("wrong-original-text-offset",()=>binaryPopulation([row({...sample,text_offset:1})],allowed,4));
 reject("complete-log-over-bound",()=>binaryPopulation([row(sample)],allowed,3));
 reject("whole-stream-missing",()=>binaryPopulation([],allowed,4));
 reject("historical-three-group-run-is-not-new-relay",()=>metadata(s,s.capsule.complete_official,s.capsule.head));
 reject("unadmitted-source-handle",()=>receive({},{}));
 const tensor=Object.fromEntries(FIELDS.map(k=>[k,k==="shape"||k==="strides"?[]:k.endsWith("_hex")?"0000803f":0]));
 need(differences(tensor,tensor).length===0,"all generic tensor fields agree");
 const d=differences({...tensor,logical_bytes_hex:"00000040"},tensor);
 need(d.length===1&&d[0].field==="logical_bytes_hex"&&d[0].actual==="00000040"&&d[0].reference==="0000803f","exact tensor bytes are never rounded");
 reject("missing-selected-tensor-field",()=>{const t={...tensor};delete t.version;differences(t,tensor);});
 return{schema:"heptatorch.owner69.complete-critical-reports-relay.host-controls.v1",status:"PASS_COMPLETE_SOURCE_ADMISSION_AND_GENERIC_REFUSALS_ONLY",
 complete_source_admission:admitted,positive_controls:3,rejection_count:results.length,complete_rejections:results,
 actual_relay_positive_received:false,Python_executed:false,native_executed:false,public_qualification:"HOLD"};
}
return Object.freeze({admitSources,receive,controls});
}
