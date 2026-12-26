// Pure SOURCE fixtures. No production factory, read/save, IO, network, archive, Python or old entry is invoked.
function runRetainedFailureHostedPureFixtures(H,inputRaw,rawFiles){
"use strict";
const FIXED={"hosted":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/read_and_save.js","blob_sha":"2721182138fa1d40565cbde5eed9d1614766ad7e","bytes":121376,"sha256":"1d450598cfd42262bdc4da3d8b2b25bc76aeea9145051a31b97c7ac1e1e12436"},"parent_hosted":{"path":"continuation/nll252_reference_artifact_return_v1/path-order-repair-v1/hosted-readback-v1/read_and_save.js","blob_sha":"2928938f73d70b3fd06b6a59e52be47dcc856666","bytes":86702,"sha256":"5bc90f92fdde7514a200efc9d4fb0d08ca3cbba03d60a1b8c409f5b08ec43c9d"},"hosted_template":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/hosted-readback-v1/input-unbound-template.json","blob_sha":"67c1d0791d5dfc0de647be3fa433715f73ca41a3","bytes":23618,"sha256":"9cf973f2cdcc6907866b003c73de97b98913c75b87d4a2fd4fc0cb9cac7971bf"},"producer":{"path":"continuation/nll252_reference_artifact_return_v1/retained-failure-carrier-v1/recover_retained_artifact.py","blob_sha":"348aed13f2647f9db3f0661895ae68ab2d1d1eaf","bytes":115451,"sha256":"65d3358718ead9270de18939bda277b81d399aa56197b7add598adc19d163d49"},"historical_failure":{"path":"continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/root-original-readback-v1/transport/0000.utf8","blob_sha":"ae699b4f12ad5eccb87201dda46030c6842f2592","bytes":3706,"sha256":"329ff141afecd12383d7f937d9b92b74e5be7cca7ead781918a945725e12e895"},"strict_codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"original_artifact_list":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-api-artifacts-list.json","blob_sha":"984b95cdb1b25c9c7188fe4bacdbab08eb0e19d3","bytes":791,"sha256":"34d3f60595e05e888a6bde365ef0dc3926c3611ddd10c6c3ba9dbba9d090914d"},"original_artifact_projection":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/artifact-object-projection-proof.json","blob_sha":"4f03022a9c9acb9bae0720057cf0fdc01e5d72e4","bytes":1914,"sha256":"0a90637b1ebff1d6ee3efb1a408d44f71aa283accf48705d879f1d2734001de2"},"original_artifact_object":{"path":"continuation/nll252_reference_artifact_return_v1/original-run51898436881-artifact17894316738/original-artifact-object-raw-projection.json","blob_sha":"56458851d7d7b53949eba3748a5e2a692ff3045d","bytes":759,"sha256":"3203652921f7de60ecb1bf4bbc050ceb5319d36f25ede4107b01c331defd07cc"}};

let assertions=0;
function check(v,label){assertions++;if(!v)throw Error("retained-hosted-source-fixture: "+label);}
function rejects(fn,label){let threw=false;try{fn();}catch(_){threw=true;}check(threw,label);}
function clone(v){if(Array.isArray(v))return v.map(clone);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).map(k=>[k,clone(v[k])]));return v;}
function relation(a,b){if(Object.is(a,b))return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();return ka.length===kb.length&&ka.every((k,i)=>k===kb[i]&&relation(a[k],b[k]));}
function ID(v){return{blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256};}
check(H&&typeof H.identity==="function"&&typeof H.utf8==="function","injected original identity primitives");
const input=JSON.parse(inputRaw);
check(input.schema==="heptatorch.nll252.retained-failure-hosted.pure-source-fixtures.v1"&&relation(input.sources,FIXED)&&input.fixture_count===12&&input.execute_actual===false,"fixed nine-source input");
check(rawFiles&&relation(Object.keys(rawFiles).sort(),Object.values(FIXED).map(p=>p.path).sort()),"exact nine complete SOURCE bodies");
const raw={};let sourceBytes=0;
for(const [name,p]of Object.entries(FIXED)){const s=rawFiles[p.path];check(typeof s==="string"&&relation(H.identity(s),ID(p)),"whole source "+name);raw[name]=s;sourceBytes+=p.bytes;}
const J=Function(raw.strict_codec+";return createStoppedDiagnosticSourceDecoder;")()(H);
function sourceFunction(s,name){
 const matches=[...s.matchAll(/^(?:async )?function\*? ([A-Za-z_$][A-Za-z0-9_$]*)\(/gm)];
 const at=matches.findIndex(x=>x[1]===name);
 check(at>=0,"exact top-level source definition "+name);
 const start=matches[at].index,end=at+1<matches.length?matches[at+1].index:s.length;
 return s.slice(start,end);
}
const privateNames=["need","object","same","keys","id","eq","fields","count","identity","exactID","pin","relative","absolute","bigint","recordedPhysical","sourceFact","utc","validateCarrierTarget","originalProjectionAdmission","validateOriginalAPIs","validateHistoricalFailure","validateRetainedZIP","newContext","manifestHead","transportReceipt","validateFailure","json","negativeZeroPaths","pieces","cleanLine","collectPackets"];
const declarations=raw.hosted.slice(raw.hosted.indexOf('"use strict";'),raw.hosted.indexOf("class CustodyFailure"))+
 privateNames.map(n=>sourceFunction(raw.hosted,n)).join("\n");
check(!declarations.includes("async function readAndSave")&&!declarations.includes("createNLLRetainedFailureCarrierHostedReadback(")&&!declarations.includes("IO."),"private pure helpers only, no production factory or IO");
const V=Function("H",declarations+";return{"+privateNames.join(",")+",SCHEMA,PRODUCER_SCHEMA,ORIGINAL_PRODUCER_SCHEMA,SOURCES,CARRIER_POLICY,POLICY,LIMITS,PHYSICAL_PART_MAX};")(H);
const C=V.CARRIER_POLICY,root="/fixture/work/retained-reference-artifact-return-910000001-1";
const T={run_id:910000001,job_id:910000002,run_attempt:1,head_sha:"f".repeat(40)};
function context(t=T){return{GITHUB_REPOSITORY:V.POLICY.repository,GITHUB_WORKSPACE:"/fixture/work",GITHUB_RUN_ID:String(t.run_id),GITHUB_RUN_ATTEMPT:String(t.run_attempt),GITHUB_SHA:t.head_sha,GITHUB_JOB:C.recovery_job_name};}
function statFor(bytes,mode){return{st_dev:1,st_ino:2,st_mode:32768+mode,st_nlink:1,st_uid:1,st_gid:1,st_size:bytes,st_mtime_ns:{__exact_decimal_integer__:"1798271248308709480"},st_ctime_ns:{__exact_decimal_integer__:"1798271250503688509"}};}
function fact(p,path,mode){return{path,...ID(p),physical:statFor(p.bytes,mode)};}
function carrierStatement(){
 // These are SYNTHETIC descriptor values only; no bytes, ZIP, CRC calculation or real observation is simulated as acceptance.
 const rows=Object.keys(C.expected_members).map((member,n)=>({member,identity:ID(C.expected_members[member]),path:root+"/retained-failure/"+member,mode:384,physical:statFor(C.expected_members[member].bytes,384),CRC32:n,compression:0,compressed_bytes:C.expected_members[member].bytes,header_offset:n*100,compressed_stream_check:{compressed_bytes:C.expected_members[member].bytes,bytes:C.expected_members[member].bytes,CRC32:n,full_compressed_stream_EOF:true}}));
 const arbitraryDownloadedGitID="a".repeat(40);
 return{downloaded_retained_carrier:fact({...C.carrier_artifact,blob_sha:arbitraryDownloadedGitID},root+"/retained-failure-artifact.zip",256),
  retained_carrier_ZIP:{files:rows,all_nine_members_read:true,all_CRC_complete:true,physical_EOF:true,no_extraction_paths_from_untrusted_names:true,original_member_set_now_observed_by_complete_decode:true},
  expected_retained_member_contract:clone(C.expected_members),recovered_original_archive:fact(C.expected_members["artifact.zip"],root+"/retained-failure/artifact.zip",384),original_archive_GETs_in_this_consumer:0};
}
function API(t,a){
 const job={id:t.job_id,run_id:t.run_id,head_sha:t.head_sha,head_branch:t.branch,workflow_name:t.workflow_name,name:t.job_name,status:"completed",conclusion:t.job_conclusion,started_at:"2026-12-01T00:00:00Z",completed_at:"2027-01-01T00:00:00Z",steps:[]};
 return{run:{id:t.run_id,run_attempt:t.run_attempt,head_sha:t.head_sha,head_branch:t.branch,name:t.workflow_name,status:"completed",conclusion:t.run_conclusion,event:t.event,path:t.workflow_path,repository:{id:1,full_name:V.POLICY.repository},head_repository:{id:1,full_name:V.POLICY.repository},run_started_at:"2026-12-01T00:00:00Z",updated_at:"2027-01-01T00:00:00Z"},
  jobs:{total_count:1,jobs:[clone(job)]},job,
  artifact:{id:a.id,name:a.name,expired:false,size_in_bytes:a.bytes,digest:"sha256:"+a.sha256,created_at:a.created_at,expires_at:a.expires_at,workflow_run:{id:t.run_id,head_sha:t.head_sha,head_branch:t.branch,repository_id:1,head_repository_id:1},archive_download_url:"https://api.github.com/repos/"+V.POLICY.repository+"/actions/artifacts/"+a.id+"/zip"}};
}
const MFIELDS=["schema","status","original_reference_target","original_reference_artifact","retained_failure_target","retained_failure_artifact","new_consumer_context","program","input","carrier_registration_source","original_registration_source","original_retention_receipt_source","original_bound_input_source","original_failure_source","original_artifact_projection","current_carrier_API_response_count","historical_reference_API_response_count","historical_reference_API_responses_not_fresh","current_carrier_metadata_binding","historical_reference_metadata_binding","carrier_registration_projection","logical_bodies","logical_body_count","complete_returned_original_bytes","physical_parts","downloaded_retained_carrier","retained_carrier_ZIP","expected_retained_member_contract","recovered_original_archive","original_archive_GETs_in_this_consumer","recovered_original_outer_ZIP","inner_tar_summary","original_INDEX_identity","original_RETENTION_identity","recovered_FAILURE_identity","original_failed_consumer_status","original_failed_consumer_error","original_failed_consumer_conclusion_not_upgraded","missing_required_originals","original_retention_status","original_readback_status","descriptor_only","original_exact_integer_and_other_raw_lexemes_preserved","local_payloads_not_Git_blobs_or_published_refs","original_Control_FAIL_unchanged","old_Control_target_reused","original_reference_worker_not_executed","native_qualification","numerical_comparison_performed","full_PyTorch_qualification"],RFIELDS=["schema","status","complete_raw_return_packet_set","manifest","original_reference_target","original_reference_artifact","retained_failure_target","retained_failure_artifact","current_context","current_carrier_API_response_count","historical_reference_API_response_count","historical_API_responses_not_fresh","retained_carrier_archive_GETs","retained_carrier_body_GETs","original_archive_GETs","complete_retained_ZIP_and_nine_members_read","complete_original_ZIP_and_inner_gzip_tar_read","root_returned_logical_bodies","root_returned_original_bytes","all_packet_bytes_limit","descriptor_only_large_bodies_not_root_raw","original_failed_consumer_conclusion_not_upgraded","original_task_qualifications_not_upgraded","storage_only","native_qualification","numerical_comparison_performed","original_Control_FAIL_unchanged","reference_budgets_unchanged"],FFIELDS=["schema","status","error","complete_raw_return_packet_set","retained_carrier_fully_read","whole_original_archive_already_verified","downloaded_retained_carrier","recovered_original_archive","original_failure_raw_verified","original_failure_source","tar_summary","partial_original_files_are_preserved_not_promoted","original_artifact_GETs","original_FAILED_consumer_conclusion_not_upgraded","recovered_historical_metadata_not_claimed_fresh","original_Control_FAIL_unchanged","reference_budgets_unchanged","old_Control_target_reused","native_qualification","numerical_comparison_performed","original_reference_worker_not_executed"];
function manifestFixture(){
 const m=Object.fromEntries(MFIELDS.map(k=>[k,null]));
 const inputPin={path:"fixture-only/not-a-runtime-input.json",...H.identity("fixture only input\n")};
 const registry={path:"fixture-only/not-a-runtime-registration.json",...H.identity("fixture only registration\n")};
 const CB={value:{carrier_target:C.carrier_target,carrier_artifact:C.carrier_artifact,carrier_registration_source:registry},original:{value:{target:C.original_reference_target,artifact:C.original_reference_artifact}},inputPin,
  originalArtifactProjection:{synthetic_pure_helper_fixture:true},carrierRegistrationProjection:{synthetic_pure_helper_fixture:true}};
 const partID=H.identity("fixture original part\n"),role="reference-return-part-000000";
 Object.assign(m,{schema:V.PRODUCER_SCHEMA+".manifest",status:"COMPLETE_STORAGE_ONLY_RECOVERED_REFERENCE_ORIGINAL_BYTES",
  original_reference_target:C.original_reference_target,original_reference_artifact:C.original_reference_artifact,
  retained_failure_target:C.carrier_target,retained_failure_artifact:C.carrier_artifact,new_consumer_context:context(),
  program:ID(V.SOURCES.consumer),input:ID(inputPin),carrier_registration_source:registry,original_registration_source:C.original_registry,original_retention_receipt_source:C.original_retention,original_bound_input_source:C.original_input,original_failure_source:C.failure_source,
  original_artifact_projection:CB.originalArtifactProjection,carrier_registration_projection:CB.carrierRegistrationProjection,
  current_carrier_API_response_count:4,historical_reference_API_response_count:4,historical_reference_API_responses_not_fresh:true,
  current_carrier_metadata_binding:{repository:V.POLICY.repository,...C.carrier_target,artifact:clone(C.carrier_artifact),metadata_only_does_not_grant_numerical_qualification:true},
  historical_reference_metadata_binding:{repository:V.POLICY.repository,...C.original_reference_target,artifact:clone(C.original_reference_artifact),metadata_only_does_not_grant_numerical_qualification:true},
  logical_bodies:Array.from({length:11},()=>({synthetic_head_only_fixture:true})),logical_body_count:11,complete_returned_original_bytes:0,
  physical_parts:[{path:"parts/"+partID.blob_sha+".utf8",identity:partID,physical:statFor(partID.bytes,384),role}],
  original_INDEX_identity:ID(C.expected_members["outer/INDEX.json"]),original_RETENTION_identity:ID(C.original_retention),recovered_FAILURE_identity:ID(C.failure_source),
  original_failed_consumer_status:"INCOMPLETE_FIXED_REFERENCE_ARTIFACT_RETURN",original_failed_consumer_error:"complete_original_retainer_member_order",original_failed_consumer_conclusion_not_upgraded:true,
  original_exact_integer_and_other_raw_lexemes_preserved:true,local_payloads_not_Git_blobs_or_published_refs:true,original_Control_FAIL_unchanged:true,old_Control_target_reused:false,original_reference_worker_not_executed:true,native_qualification:false,numerical_comparison_performed:false,full_PyTorch_qualification:false});
 return{m,CB,physical:new Map([[role,{identity:partID}]])};
}
function receiptFixture(m){
 return Object.assign(Object.fromEntries(RFIELDS.map(k=>[k,null])),{
  schema:V.PRODUCER_SCHEMA+".receipt",status:m.status,complete_raw_return_packet_set:true,manifest:H.identity("synthetic manifest\n"),
  original_reference_target:m.original_reference_target,original_reference_artifact:m.original_reference_artifact,retained_failure_target:m.retained_failure_target,retained_failure_artifact:m.retained_failure_artifact,current_context:m.new_consumer_context,
  current_carrier_API_response_count:4,historical_reference_API_response_count:4,historical_API_responses_not_fresh:true,retained_carrier_archive_GETs:1,retained_carrier_body_GETs:1,original_archive_GETs:0,
  complete_retained_ZIP_and_nine_members_read:true,complete_original_ZIP_and_inner_gzip_tar_read:true,root_returned_logical_bodies:m.logical_body_count,root_returned_original_bytes:m.complete_returned_original_bytes,
  all_packet_bytes_limit:V.LIMITS.console_bytes,descriptor_only_large_bodies_not_root_raw:true,original_failed_consumer_conclusion_not_upgraded:true,original_task_qualifications_not_upgraded:true,storage_only:true,native_qualification:false,numerical_comparison_performed:false,original_Control_FAIL_unchanged:true,reference_budgets_unchanged:true});
}
function failureFixture(){
 return Object.assign(Object.fromEntries(FFIELDS.map(k=>[k,null])),{
  schema:V.PRODUCER_SCHEMA+".failure",status:"INCOMPLETE_RETAINED_FAILURE_CARRIER_RETURN",error:"tiny-fixture-before-network",
  complete_raw_return_packet_set:false,retained_carrier_fully_read:false,whole_original_archive_already_verified:false,downloaded_retained_carrier:null,recovered_original_archive:null,original_failure_raw_verified:false,original_failure_source:C.failure_source,tar_summary:null,
  partial_original_files_are_preserved_not_promoted:true,original_artifact_GETs:0,original_FAILED_consumer_conclusion_not_upgraded:true,recovered_historical_metadata_not_claimed_fresh:true,original_Control_FAIL_unchanged:true,reference_budgets_unchanged:true,old_Control_target_reused:false,native_qualification:false,numerical_comparison_performed:false,original_reference_worker_not_executed:true});
}
function emptyWire(role){return"OWNED_LEAF-COMPLETE "+JSON.stringify({role,identity:H.identity(""),parts:1})+"\nOWNED_LEAF-PART "+JSON.stringify({role,index:0,bytes:0,sha256:H.identity("").sha256,base64:""})+"\n";}
const cases=[
 ["test_01_unbound_template_and_distinct_schemas",()=>{
  const t=J.parseBody(raw.hosted_template).value;
  check(t.schema===V.SCHEMA+".input"&&t.binding_status==="UNBOUND_NO_RECOVERY_CONSUMER_TARGET","unbound independent input");
  for(const k of ["registered_target","consumer_target","capture_spec","consumer_bound_input","consumer_workflow","persistence_prefix","capture"])check(t[k]===null,"unbound "+k);
  check(relation(t.sources,V.SOURCES)&&relation(t.carrier_policy,C)&&relation(t.producer_limits,V.LIMITS),"fixed new sources/caps");
  check(V.SCHEMA!==V.PRODUCER_SCHEMA&&V.PRODUCER_SCHEMA!==V.ORIGINAL_PRODUCER_SCHEMA,"three schema domains");
  check(C.original_reference_artifact.id!==C.carrier_artifact.id&&C.original_reference_target.run_id!==C.carrier_target.run_id,"different historical targets");
 }],
 ["test_02_fixed_carrier_and_original_API_domains",()=>{
  V.validateCarrierTarget(C.carrier_target,C.carrier_artifact);
  rejects(()=>V.validateCarrierTarget(C.original_reference_target,C.original_reference_artifact),"original target cannot replace carrier");
  const current=API(C.carrier_target,C.carrier_artifact),history=API(C.original_reference_target,C.original_reference_artifact);
  V.validateOriginalAPIs(current,C.carrier_target,C.carrier_artifact);V.validateOriginalAPIs(history,C.original_reference_target,C.original_reference_artifact);
  rejects(()=>V.validateOriginalAPIs(current,C.original_reference_target,C.original_reference_artifact),"current API cannot become reference API");
  const bad=clone(current);bad.run.conclusion="success";rejects(()=>V.validateOriginalAPIs(bad,C.carrier_target,C.carrier_artifact),"failed carrier conclusion preserved");
  const expired=clone(current);expired.artifact.expired=true;rejects(()=>V.validateOriginalAPIs(expired,C.carrier_target,C.carrier_artifact),"expired metadata rejected");
  const original={target:C.original_reference_target,artifact:C.original_reference_artifact},pins={artifact:FIXED.original_artifact_object};
  const span=V.originalProjectionAdmission(raw.original_artifact_list,raw.original_artifact_projection,raw.original_artifact_object,original,pins,J);
  check(span.raw_bytes_reencoded===false&&span.independent_original_artifact_endpoint_response_claimed===false&&span.complete_original_byte_span.bytes===759,"original parent raw object span retained");
  rejects(()=>V.originalProjectionAdmission(raw.original_artifact_list,raw.original_artifact_projection,raw.original_artifact_object+"\n",original,pins,J),"reserialized artifact is not original span");
  const wrongSpan=J.parseBody(raw.original_artifact_projection).value;wrongSpan.span.start_byte+=1;
  rejects(()=>V.originalProjectionAdmission(raw.original_artifact_list,JSON.stringify(wrongSpan),raw.original_artifact_object,original,pins,J),"UTF8 byte span checked independently of UTF16");
 }],
 ["test_03_recovery_execution_context_is_new",()=>{
  check(V.newContext(context(),T)===root,"new exact output context");
  for(const id of [C.carrier_target.run_id,C.original_reference_target.run_id]){const old={...T,run_id:id};rejects(()=>V.newContext(context(old),old),"old run cannot be new consumer");}
  const wrong=context();wrong.GITHUB_JOB=C.carrier_target.job_name;rejects(()=>V.newContext(wrong,T),"old consumer job cannot be recovery job");
 }],
 ["test_04_original_failure_bytes_and_integer_lexemes",()=>{
  const p=J.parseBody(raw.historical_failure),f=p.value,summary=V.validateHistoricalFailure(f,raw.historical_failure);
  check(p.unsafe_integer_lexemes.length===2,"two original nanosecond lexemes");
  check(f.archive.physical.st_ctime_ns.__exact_decimal_integer__==="1798271250503688509"&&f.archive.physical.st_mtime_ns.__exact_decimal_integer__==="1798271248308709480","original exact nanoseconds");
  check(summary.original_archive_GETs_closed===1&&summary.new_original_archive_GETs_allowed===0&&summary.original_failed_consumer_conclusion_not_upgraded===true,"original failed download closed");
  const changed=raw.historical_failure.replace("1798271250503688509","1798271250503688510");check(changed!==raw.historical_failure,"one raw integer changed");
  rejects(()=>V.validateHistoricalFailure(J.parseBody(changed).value,changed),"raw integer change rejected");
  const f2=clone(f);f2.status="COMPLETE";rejects(()=>V.validateHistoricalFailure(f2,raw.historical_failure),"old failure cannot be promoted");
 }],
 ["test_05_retained_nine_member_closed_world",()=>{
  const m=carrierStatement();check(V.validateRetainedZIP(m,root).size===9,"nine descriptor rows");
  check(m.retained_carrier_ZIP.files.reduce((n,r)=>n+r.identity.bytes,0)===910123081,"source-derived payload size");
  const missing=clone(m);missing.retained_carrier_ZIP.files.pop();rejects(()=>V.validateRetainedZIP(missing,root),"missing retained member");
  const extra=clone(m);extra.retained_carrier_ZIP.files.push(clone(extra.retained_carrier_ZIP.files[0]));rejects(()=>V.validateRetainedZIP(extra,root),"extra retained member");
  const swapped=clone(m);swapped.retained_carrier_ZIP.files[0].member="../artifact.zip";rejects(()=>V.validateRetainedZIP(swapped,root),"untrusted path excluded");
  const identity=clone(m);identity.retained_carrier_ZIP.files[0].identity.sha256="0".repeat(64);rejects(()=>V.validateRetainedZIP(identity,root),"whole retained identity");
 }],
 ["test_06_retained_CRC_modes_offsets_and_old_GET",()=>{
  const m=carrierStatement();
  for(const mutate of [
   x=>{x.retained_carrier_ZIP.files[0].compressed_stream_check.CRC32+=1;},
   x=>{x.retained_carrier_ZIP.files[0].physical.st_mode=32768+256;},
   x=>{x.retained_carrier_ZIP.files[0].physical.st_nlink=2;},
   x=>{x.retained_carrier_ZIP.files[1].header_offset=0;},
   x=>{x.retained_carrier_ZIP.files[0].compressed_stream_check.full_compressed_stream_EOF=false;},
   x=>{x.original_archive_GETs_in_this_consumer=1;}
  ]){const bad=clone(m);mutate(bad);rejects(()=>V.validateRetainedZIP(bad,root),"carrier complete stream/physical/oldGET constraint");}
 }],
 ["test_07_manifest_current_four_historical_four_and_failure",()=>{
  const x=manifestFixture();check(V.manifestHead(x.m,x.CB,T,x.physical).root===root,"new manifest head relation only");
  for(const mutate of [
   m=>{m.historical_reference_API_responses_not_fresh=false;},
   m=>{m.current_carrier_API_response_count=3;},
   m=>{m.historical_reference_metadata_binding.target="not-original";},
   m=>{m.original_reference_target=m.retained_failure_target;},
   m=>{m.recovered_FAILURE_identity.sha256="0".repeat(64);},
   m=>{m.logical_bodies=m.logical_bodies.slice(0,10);m.logical_body_count=10;},
   m=>{m.unrecognized=true;}
  ]){const bad=clone(x.m);mutate(bad);rejects(()=>V.manifestHead(bad,x.CB,T,x.physical),"exact eleven-metadata manifest domain");}
 }],
 ["test_08_transport_receipt_two_artifacts_and_one_new_GET",()=>{
  const {m}=manifestFixture(),r=receiptFixture(m);V.transportReceipt(r,m,r.manifest);
  for(const mutate of [
   a=>{a.original_archive_GETs=1;},a=>{a.retained_carrier_archive_GETs=2;},
   a=>{a.historical_API_responses_not_fresh=false;},a=>{a.original_failed_consumer_conclusion_not_upgraded=false;},
   a=>{a.retained_failure_artifact=a.original_reference_artifact;},a=>{a.current_context.GITHUB_RUN_ID=String(C.carrier_target.run_id);},
   a=>{a.complete_raw_return_packet_set=false;},a=>{a.all_packet_bytes_limit+=1;}
  ]){const bad=clone(r);mutate(bad);rejects(()=>V.transportReceipt(bad,m,r.manifest),"complete receipt independent domains");}
 }],
 ["test_09_partial_failure_never_becomes_complete",()=>{
  const f=failureFixture(),out=V.validateFailure(f,{},T);
  check(out.complete_raw_return_packet_set===false&&out.old_original_artifact_GETs===0,"early failure remains incomplete");
  const n=clone(f);n.new_carrier_network={artifact_id:C.carrier_artifact.id,archive_GETs:0,archive_body_GETs:0,downloaded_bytes:0,safe_request_records:[]};V.validateFailure(n,{},T);
  const partial=clone(n);partial.downloaded_retained_carrier=carrierStatement().downloaded_retained_carrier;partial.new_carrier_network.archive_GETs=1;partial.new_carrier_network.archive_body_GETs=1;partial.new_carrier_network.downloaded_bytes=C.carrier_artifact.bytes;V.validateFailure(partial,{},T);
  for(const mutate of [
   a=>{a.complete_raw_return_packet_set=true;},a=>{a.original_artifact_GETs=1;},
   a=>{a.status="COMPLETE_STORAGE_ONLY_RECOVERED_REFERENCE_ORIGINAL_BYTES";},
   a=>{a.whole_original_archive_already_verified=true;},
   a=>{a.new_carrier_network.artifact_id=C.original_reference_artifact.id;},
   a=>{a.new_carrier_network.archive_GETs=2;}
  ]){const bad=clone(n);mutate(bad);rejects(()=>V.validateFailure(bad,{},T),"new failure never upgrades old outcome");}
 }],
 ["test_10_negative_zero_empty_and_multibyte_raw_storage",()=>{
  const original='{"negative":-0,"large":9007199254740993}\n';
  const v=J.parseBody(original).value;
  check(Object.is(v.negative,-0)&&v.large.__exact_decimal_integer__==="9007199254740993","strict original -0 and unsafe marker");
  rejects(()=>J.parseBody('{"marker":{"__exact_decimal_integer__":"1"}}\n'),"reserved JSON marker object is rejected");
  check(relation(V.negativeZeroPaths(v),[["negative"]]),"derived negative-zero path only");
  const d=V.json(v);check(d.includes('"__derived_negative_zero__"')&&d.includes("9007199254740993"),"derived encoding preserves explicit values");
  check(relation([...V.pieces("")],[""]),"actual empty piece");
  const s="a".repeat(399999)+"é"+"🙂"+"\n",parts=[...V.pieces(s)];
  check(parts.length===2&&parts.join("")===s&&parts.every(x=>H.utf8(x).length<=400000),"full codepoint boundary inverse");
  rejects(()=>[...V.pieces("\ud800")],"unpaired surrogate cannot be replaced");
 }],
 ["test_11_packet_roles_partial_order_and_total_budget",()=>{
  const ok=emptyWire("reference-return-part-000000")+emptyWire("reference-return-MANIFEST")+emptyWire("reference-return-RECEIPT");
  const framed=V.collectPackets(ok,J);check(framed.complete_packet_set&&framed.groups.length===3,"framing only; no empty body semantic PASS");
  const fail=V.collectPackets(emptyWire("reference-return-FAILURE"),J);check(fail.sole_failure&&!fail.complete_packet_set,"sole failure framing separate");
  const truncated=V.collectPackets(emptyWire("reference-return-part-000000")+"OWNED_LEAF-COMPLETE {",J);check(!truncated.complete_packet_set&&truncated.truncated_final_json!==null,"original truncated bytes incomplete");
  check(V.collectPackets(emptyWire("reference-return-part-000000")+emptyWire("reference-return-part-000000"),J).error!==null,"duplicate role rejected");
  const header=ok.split("\n")[0]+"\n";check(V.collectPackets(header+emptyWire("reference-return-MANIFEST"),J).error!==null,"interleaved incomplete group rejected");
  const huge=ok.split("\n")[0]+" ".repeat(V.LIMITS.console_bytes)+"\n";check(V.collectPackets(huge,J).error!==null,"entire2MiB wire gate");
  const echo="##[group]command echo\n"+emptyWire("reference-return-FAILURE")+"##[endgroup]\n"+ok;
  check(V.collectPackets(echo,J).complete_packet_set,"command echo excluded without changing raw terminal");
 }],
 ["test_12_original_packet_index_saver_and_caps_source_preserved",()=>{
  for(const name of ["collectPackets","comparePosixPathComponents","indexContract","reconstructLogical","logicalStorage","whole","carrier","json","negativeZeroPaths","pieces","originalReceipt","authorityDomain"])
   check(sourceFunction(raw.hosted,name)===sourceFunction(raw.parent_hosted,name),"unchanged complete source "+name);
  const parent=raw.parent_hosted,child=raw.hosted;
  const start=parent.indexOf(" let sealOrdinal=0;const sealed=[];"),end=parent.indexOf(" const originals={};",start);
  check(start>=0&&end>start&&child.includes(parent.slice(start,end)),"original put/journal/whole-read/empty/multibyte saver source");
  check(child.indexOf('untrusted.binding_status==="BOUND_REAL_RECOVERY_CONSUMER_METADATA"')<child.indexOf("const captureRaw=await whole(IO,capturePin,reads)"),"UNBOUND rejects before capture");
  check(V.LIMITS.console_bytes===2097152&&V.LIMITS.disk_bytes===5368709120&&V.LIMITS.archive_bytes===2147483648&&V.LIMITS.work_seconds===1200&&V.PHYSICAL_PART_MAX===1048,"unchanged original caps");
  check(child.includes("physical_new_retained_carrier_ZIP_obtained_by_HOSTED:false")&&child.includes("historical_reference_API_bodies_not_fresh:true")&&child.includes("old_original_artifact_GETs_allowed:0"),"descriptor and historical boundaries explicit");
 }]
];
check(relation(input.method_names,cases.map(x=>x[0])),"exact twelve methods");
const results=[];
for(const [name,fn]of cases){const before=assertions;fn();results.push({name,status:"PASS",assertions:assertions-before});}
check(results.length===12&&results.every(x=>x.status==="PASS"),"all twelve fixtures completed without skip");
return{schema:"heptatorch.nll252.retained-failure-hosted.pure-source-fixtures-result.v1",status:"PASS_PURE_SOURCE_FIXTURES_ONLY",
 tests_run:12,failures:0,errors:0,skipped:0,expected_failures:0,unexpected_successes:0,
 assertions,methods:results,source_files_verified:9,source_bytes:sourceBytes,input_identity:H.identity(inputRaw),
 production_factory_calls:0,production_read_save_calls:0,network_calls:0,archive_reads:0,old_entries:0,
 source_only_fixture_result:true,native_qualification:false,numerical_qualification:false,actual_registration_created:false};
}
