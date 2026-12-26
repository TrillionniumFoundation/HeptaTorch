function createRequiresGradStaticReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
const B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const NO_CACHE_IO={"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"};
const STATIC_INPUT={"path":"continuation/main64_requires_grad_attribute_component_v1/static/input.json","blob_sha":"1368881912d79b4df1e2a44b11d3cbd7d3ce40d2","bytes":17475,"sha256":"5eecb39f8b95c3f455caf387845e991efd5a6c7bebcb1d7ffb7029e9f562cf9f"}, CHECKER={"path":"continuation/main64_requires_grad_attribute_component_v1/static/verify_current_source.py","blob_sha":"6fed545d4b63ef0f45d8601606180536fce52215","bytes":14265,"sha256":"3209f285be93c1a9faba0ce9ac1ad70e0c56a7cfedbc9086d978345b35e1ffec"};
const REPORT_SCHEMA="heptatorch.current4403.requires-grad-attribute.static-report.v1", REPORT_STATUS="PASS_CURRENT4403_REQUIRES_GRAD_ATTRIBUTE_SOURCE_STRUCTURE_ONLY";
const ENVELOPE_SCHEMA="heptatorch.current4403.requires-grad-attribute.complete-report-envelope.v1";
const REPORT_FIELDS=["schema","status","input_identity","complete_verified_files","source_file_count","source_file_bytes","client14_before_bytes","client14_after_bytes","exact_added_bytes","whole_current_client_forward_and_inverse","unchanged_complete_clients","original_verifier","HIA_payloads_read","HIA_files_changed","current_NLL_and_all_other_original_client_bytes_preserved","native_regression_script_imported_or_executed","original_native_case_population","native_actual_bindings","candidate_client_imported_or_instantiated","SOURCE_producer_or_cold_or_native_or_Torch_executed","production_SOURCE_binding_complete","qualification","actual_Python"], ENVELOPE_FIELDS=["schema","artifact","encoding","bytes","sha256","blob_sha","base64"];
const EXPECTED_VERIFIER={"status":"PASS_FINITE_CLIENT_SOURCE_STRUCTURE_AND_WHOLE_BYTE_INVERSE","new_methods":["Tensor.requires_grad.setter","Tensor.requires_grad.deleter"],"all_original_module_AST_and_original_getter_and_method_bytes_unchanged":true,"strict_bool_checked_before_any_session_access":true,"nonleaf_both_values_rejected_before_native_write":true,"nonleaf_true_and_false_error_texts_match_fixed_upstream":true,"dtype_error_after_leaf_check_and_before_native_write":true,"entire_check_and_native_command90_call_under_same_session_gate":true,"original_public_is_leaf_refresh_used_before_native_write":true,"only_original_requires_grad_method_writes_native_state":true,"no_Python_requires_grad_cache_or_numeric_fallback":true,"positive_F32_rank0_through4_and_existing_nondifferentiable_false_route":true,"F64_complex_and_highrank_assignment_not_enabled":true,"native_execution":false,"upstream_method_execution":false,"full_qualification":false};
function need(x,m){if(!x)throw Error("requires-grad-static-readback: "+m);}
function object(x){return !!x&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(Object.is(a,b))return true;
 if(typeof a!==typeof b||!a||!b||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(v,k){return object(v)&&same(Object.keys(v).sort(),k.slice().sort());}
function id(v){need(object(v)&&/^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"whole three identity");return Object.fromEntries(IDS.map(k=>[k,v[k]]));}
function eq(a,b){return !!a&&!!b&&IDS.every(k=>a[k]===b[k]);}
function rawBody(raw,kind,source,extra={}){need(typeof raw==="string","whole UTF8 raw");return {kind,availability:"COMPLETE_VERIFIED_UTF8",identity:H.identity(raw),raw,source,original_body_reencoded:false,...extra};}
async function whole(IO,p,reads,limit=JSON_LIMIT){
 id(p);need(typeof p.path==="string"&&p.bytes<=limit,"physical path and complete read bound; no clipping");
 const raw=await IO.read(p);need(typeof raw==="string"&&eq(H.identity(raw),p),"physical whole UTF8 three identities");
 reads.push({path:p.path,...id(p)});return raw;
}
async function carrier(IO,c,path,limit,reads,J){
 id(c.identity);need(c.identity.bytes<=limit,"whole carrier resource bound");
 if(c.storage==="whole-file"){
  need(keys(c,["identity","storage","pin"])&&c.pin.path===path&&eq(c.pin,c.identity),"original whole-file carrier");
  return await whole(IO,c.pin,reads,limit);
 }
 need(c.storage==="complete-UTF8-parts"&&keys(c,["identity","storage","manifest","parts"])&&Array.isArray(c.parts)&&c.parts.length>0&&c.parts.length<=Math.ceil(limit/400000)+1&&c.manifest.path===path+".complete-manifest.json","complete physical parts");
 const m=J.parseBody(await whole(IO,c.manifest,reads)).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&m.logical_path===path&&eq(m.whole_identity,c.identity)&&same(m.parts,c.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"exact complete manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<c.parts.length;n++){
  const p=c.parts[n];
  need(keys(p,["ordinal","byte_offset","pin"])&&p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000&&p.pin.path===path+".parts/"+String(n).padStart(4,"0")+".txt"&&!seen.has(p.pin.path),"ordered unique full parts");
  seen.add(p.pin.path);chunks.push(await whole(IO,p.pin,reads,400000));offset+=p.pin.bytes;
 }
 const raw=chunks.join("");need(offset===c.identity.bytes&&eq(H.identity(raw),c.identity),"whole forward join");return raw;
}
function scan(raw,J){
 const lines=[],documents=[],errors=[];
 let cursor=0,offset=0,depth=0,unmatched=0,excluded=0,command=false;
 for(const original of raw.match(/[^\n]*\n|[^\n]+$/g)||[]){
  const ordinal=lines.length,start=cursor,startByte=offset;
  cursor+=original.length;offset+=H.utf8(original).length;
  const eol=original.endsWith("\r\n")?"\r\n":original.endsWith("\n")?"\n":"";
  const core=eol?original.slice(0,-eol.length):original;
  const timestamp=/^(?:\ufeff)?\d{4}-\d\d-\d\dT\S+Z /.exec(core);
  const payload=core.slice(timestamp?timestamp[0].length:0),semantic=payload.replace(/\x1b\[[0-9;]*m/g,"");
  const line={ordinal,start_utf16:start,end_utf16:cursor,byte_offset:startByte,bytes:offset-startByte,original,payload,eol};
  lines.push(line);
  if(/^##\[group\]/.test(semantic)){depth++;excluded++;continue;}
  if(/^##\[endgroup\]/.test(semantic)){if(depth)depth--;else unmatched++;excluded++;continue;}
  if(depth){excluded++;if(semantic.includes("timeout --signal=TERM --kill-after=10s 120s bash --noprofile --norc -euo pipefail"))command=true;continue;}
  // Exclude complete GitHub script/group echo before considering actual JSON output.
  if(payload.startsWith("{")&&payload.endsWith("}")){
   if(H.utf8(payload).length>JSON_LIMIT){errors.push({line:ordinal,kind:"OVERSIZED_JSON"});continue;}
   try{const p=J.parseBody(payload);documents.push({line:ordinal,raw:payload+eol,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
  }
 }
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return {lines,documents,errors,open_groups:depth,unmatched_group_ends:unmatched,excluded_echo_lines:excluded,expected_command_echo_seen:command};
}
function unique(s,predicate){const all=s.documents.filter(d=>predicate(d.value));return {count:all.length,document:all.length===1?all[0]:null,lines:all.map(x=>x.line)};}
  function unbase64(s,expectedBytes){
    need(Number.isSafeInteger(expectedBytes)&&expectedBytes>=0&&expectedBytes<=JSON_LIMIT,"bounded complete report bytes before allocation");
    need(typeof s==="string"&&s.length===4*Math.ceil(expectedBytes/3)&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 syntax");
    const pad=s.endsWith("==")?2:s.endsWith("=")?1:0;
    need(s.length/4*3-pad===expectedBytes,"declared complete report length before allocation");
    const out=new Uint8Array(expectedBytes);let q=0;
    for(let p=0;p<s.length;p+=4){
      const a=B64.indexOf(s[p]),b=B64.indexOf(s[p+1]),c=s[p+2]==="="?0:B64.indexOf(s[p+2]),d=s[p+3]==="="?0:B64.indexOf(s[p+3]);
      need(a>=0&&b>=0&&c>=0&&d>=0,"base64 alphabet");
      if(p+4===s.length){if(pad===2)need((b&15)===0,"zero base64 two-padding bits");if(pad===1)need((c&3)===0,"zero base64 one-padding bits");}
      const n=(a<<18)|(b<<12)|(c<<6)|d;if(q<out.length)out[q++]=(n>>>16)&255;if(q<out.length)out[q++]=(n>>>8)&255;if(q<out.length)out[q++]=n&255;
    }
    need(q===out.length,"base64 output length");return out;
  }
  function decodeUTF8(a){
    const s=[];let p=0;
    while(p<a.length){
      const lead=a[p++];let cp,n,minimum;
      if(lead<128){s.push(String.fromCharCode(lead));continue;}
      if(lead>=0xc2&&lead<=0xdf){cp=lead&31;n=1;minimum=0x80;}
      else if(lead>=0xe0&&lead<=0xef){cp=lead&15;n=2;minimum=0x800;}
      else if(lead>=0xf0&&lead<=0xf4){cp=lead&7;n=3;minimum=0x10000;}
      else throw Error("stopped-source-decode: invalid UTF8 lead");
      need(p+n<=a.length,"UTF8 complete codepoint");
      for(let j=0;j<n;j++){const b=a[p++];need((b&0xc0)===0x80,"UTF8 continuation");cp=(cp<<6)|(b&63);}
      need(cp>=minimum&&cp<=0x10ffff&&!(cp>=0xd800&&cp<=0xdfff),"canonical UTF8 scalar");
      s.push(String.fromCodePoint(cp));
    }
    const raw=s.join(""),round=H.utf8(raw);need(round.length===a.length&&round.every((b,i)=>b===a[i]),"whole UTF8 byte round trip");return raw;
  }
function staticReport(v,A,inputPin){
 if(!object(v))return {present:false,pass:false};
 const py=v.actual_Python;
 const gates={
  exact_fields:keys(v,REPORT_FIELDS),
  schema:v.schema===REPORT_SCHEMA,reported_pass:v.status===REPORT_STATUS,
  input_identity:keys(v.input_identity,IDS)&&eq(v.input_identity,inputPin),
  complete_fixed_roster:same(v.complete_verified_files,A.files),
  source_file_count:v.source_file_count===41,source_file_bytes:v.source_file_bytes===1236030,
  before_clients:v.client14_before_bytes===351053,after_clients:v.client14_after_bytes===352637,
  exact_added_bytes:v.exact_added_bytes===1584,
  whole_forward_inverse:v.whole_current_client_forward_and_inverse===true,
  thirteen_unchanged_clients:v.unchanged_complete_clients===13,
  complete_original_verifier:same(v.original_verifier,EXPECTED_VERIFIER),
  no_HIA_payload:v.HIA_payloads_read===false&&same(v.HIA_files_changed,[]),
  NLL_and_all_other_client_bytes_preserved:v.current_NLL_and_all_other_original_client_bytes_preserved===true,
  no_native_script:v.native_regression_script_imported_or_executed===false,
  original_native_population_only:v.original_native_case_population===13&&v.native_actual_bindings===null,
  no_client_import_or_instantiation:v.candidate_client_imported_or_instantiated===false,
  no_SOURCE_cold_native_Torch:v.SOURCE_producer_or_cold_or_native_or_Torch_executed===false,
  production_unbound:v.production_SOURCE_binding_complete===false,
  qualification_all_false:same(v.qualification,{SOURCE:false,cold:false,native:false,numerical:false,whole_PyTorch:false}),
  complete_runtime_fields:keys(py,["implementation","version","isolated","no_site","optimize"]),
  CPython312:object(py)&&py.implementation==="cpython"&&Array.isArray(py.version)&&py.version.length===3&&
   py.version.every(n=>Number.isSafeInteger(n)&&n>=0&&!Object.is(n,-0))&&py.version[0]===3&&py.version[1]===12,
  isolated_no_site_optimized_zero:object(py)&&Object.is(py.isolated,1)&&Object.is(py.no_site,1)&&Object.is(py.optimize,0)
 };
 return {present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function pointer(value,T,reportIdentity){
 if(!object(value))return {present:false,pass:false};
 const p=value.report;
 const path=object(p)&&typeof p.path==="string"?p.path:"";
 const gates={
  exact_fields:keys(value,["status","report","native_executed","production_SOURCE_bound"]),
  status:value.status===REPORT_STATUS,
  exact_report_pin:keys(p,["path",...IDS])&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=JSON_LIMIT,
  absolute_report_path:path.startsWith("/")&&!path.includes("\\")&&!path.includes("\0")&&path.split("/").slice(1).every(x=>x!==""&&x!=="."&&x!=="..")&&path.endsWith("/requires-grad-static-"+T.run_id+"-"+T.run_attempt+"/REPORT.json"),
  complete_identity_matches:reportIdentity!==null&&eq(p,reportIdentity),
  no_native:value.native_executed===false,no_production_binding:value.production_SOURCE_bound===false
 };
 return {present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function"&&same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false})&&typeof IO.forCapture==="function"&&typeof IO.stats==="function","approved bare no-cache IO; capture adapter is not reader IO");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema==="heptatorch.requires-grad-attribute.static-readback.input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec,"unbound preparation cannot read a capture");
 const T=I.target,S=I.capture_spec;
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","step_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===".github/workflows/hia-requires-grad-attribute-static-source.yml"&&T.job_name==="requires-grad-static"&&T.workflow_name==="HIA current4403 requires_grad attribute static SOURCE verification"&&T.step_name==="Verify complete pins and run isolated requires_grad SOURCE checker","exact fixed requires_grad static-only target");
 need(T.capture_prefix==="continuation/main64_requires_grad_attribute_component_v1/actual-static-run"+T.run_id+"-job"+T.job_id+"/capture/"+T.head_sha+"/"+T.job_id+"/","exact actual capture namespace");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.physical_part_bytes===400000&&I.source_runtime_file_count===41&&I.source_runtime_bytes===1236030&&I.source_python_inventory===33&&I.source_files_including_input===42&&I.source_bytes_including_input===1253505&&I.source_input_bytes===17475&&I.main_loop_candidate_text_count===14&&I.original_verifier_additional_Tensor_compile===1&&I.original_native_cases_not_executed===13&&I.independent_preflight_packet_expected===false&&I.unittest_receipt_expected===false&&same(I.strict_json_codec,CODEC)&&same(I.mandatory_no_cache_IO_source,NO_CACHE_IO)&&same(I.source_candidate_input,STATIC_INPUT)&&same(I.source_program,CHECKER),"fixed transport limits and exact static source population; no finite-test semantics");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema==="heptatorch.requires-grad-attribute.static-registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&R.activation.commit===T.head_sha&&same(R.activation.release,I.activation_release)&&same(R.metadata_observation,I.metadata_observation)&&same(R.source_input,I.source_candidate_input)&&same(R.source_program,I.source_program)&&same(R.source_component,I.component_READY)&&same(R.static_CI_candidate,I.workflow_source)&&same(R.declared_inventory,{files:41,python_files:33,bytes:1236030,separate_input_bytes:17475,files_with_input:42,bytes_with_input:1253505,checkout_paths:43,main_loop_client_texts:14,verifier_additional_Tensor_compile:1,original_native_cases_not_executed:13})&&same(R.report_contract.exact_fields,REPORT_FIELDS)&&same(R.report_contract.original_verifier,EXPECTED_VERIFIER)&&R.report_contract.schema===REPORT_SCHEMA&&R.report_contract.status===REPORT_STATUS&&R.report_contract.envelope_schema===ENVELOPE_SCHEMA&&same(R.report_contract.envelope_fields,ENVELOPE_FIELDS)&&same(R.mandatory_no_cache_IO_source,NO_CACHE_IO)&&R.both_run_and_job_completed_required===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable actual registration, static source contract and once-only bounds");
 const observationRaw=await whole(IO,I.metadata_observation,reads),op=J.parseBody(observationRaw),O=op.value;
 need(op.unsafe_integer_lexemes.length===0&&O.schema==="heptatorch.requires-grad-attribute.static-actual-metadata-observation.v1"&&same(O.target,T)&&same(O.capture_spec,S)&&same(O.activation.canonical,I.workflow)&&same(O.activation.pin,I.activation_release)&&O.activation.commit===T.head_sha&&O.metadata_is_parsed_API_objects_not_raw_serialization===true&&same(O.source_component,I.component_READY),"complete genuine observed target and activation source");
 need(O.run.id===T.run_id&&O.run.head_sha===T.head_sha&&O.run.run_attempt===T.run_attempt&&O.run.path===T.workflow_path&&O.run.name===T.workflow_name&&O.run.event==="push"&&O.run.head_branch===T.ref.slice("refs/heads/".length)&&O.run.head_commit.id===T.head_sha&&O.run.head_commit.tree_id===R.activation.tree&&O.jobs.total_count===O.jobs.jobs.length&&same(O.jobs.jobs.filter(j=>j.id===T.job_id),[O.selected_job])&&O.selected_job.id===T.job_id&&O.selected_job.run_id===T.run_id&&O.selected_job.head_sha===T.head_sha&&O.selected_job.run_attempt===T.run_attempt&&O.selected_job.name===T.job_name&&O.selected_job.workflow_name===T.workflow_name&&same(R.original_metadata,{run:O.run,jobs:O.jobs,selected_job:O.selected_job}),"actual run, complete jobs and exact job projection; queued registration is historical");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 need(sp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.current4403.requires-grad-attribute.static-input.v1"&&A.status==="SOURCE_ONLY_NOT_EXECUTED"&&A.namespace==="continuation/main64_requires_grad_attribute_component_v1/"&&same(A.program,I.source_program)&&A.file_count===41&&A.full_file_bytes===1236030&&A.python_files===33&&Array.isArray(A.files)&&A.files.length===41&&same(A.files.map(x=>x.path),A.files.map(x=>x.path).slice().sort())&&new Set(A.files.map(x=>x.path)).size===41&&A.files.every(p=>keys(p,["path",...IDS]))&&A.files.reduce((n,x)=>n+x.bytes,0)===1236030&&A.files.filter(x=>x.path.endsWith(".py")).length===33&&!A.files.some(x=>x.path===I.source_candidate_input.path)&&A.files.some(x=>same(x,I.source_program))&&A.HIA_payloads_in_roster===0&&A.regression_execution_authorized===false&&A.original_regression_cases===13&&A.source_or_cold_or_native_or_Torch_or_original_controller_execution_authorized===false&&same(A.qualification,{SOURCE:false,cold:false,native:false,numerical:false,whole_PyTorch:false})&&Object.keys(A.original14_limits).length===14,"complete exact static inventory and unchanged unbound native boundary");
 const fixedBodies={
  fixed_readback_input:rawBody(inputRaw,"FIXED_READER_INPUT_UTF8",inputPin,{execution_output_observed:false}),
  fixed_strict_json_codec:rawBody(codecRaw,"FIXED_READER_SOURCE_UTF8",CODEC,{execution_output_observed:false}),
  fixed_static_input:rawBody(sourceRaw,"FIXED_SOURCE_AUTHORITY_UTF8",I.source_candidate_input,{execution_output_observed:false})};
 const runtimeRaw=new Map();
 for(let ordinal=0;ordinal<A.files.length;ordinal++){
  const pin=A.files[ordinal],body=await whole(IO,pin,reads);
  runtimeRaw.set(pin.path,body);
  fixedBodies["fixed_runtime_source_"+String(ordinal).padStart(4,"0")]=rawBody(body,"FIXED_SOURCE_AUTHORITY_UTF8",pin,{execution_output_observed:false});
 }
 const checkerRaw=runtimeRaw.get(I.source_program.path),verifierRaw=runtimeRaw.get(A.donors.verifier.path);
 need(typeof checkerRaw==="string"&&checkerRaw.includes('STATUS = "PASS_CURRENT4403_REQUIRES_GRAD_ATTRIBUTE_SOURCE_STRUCTURE_ONLY"')&&checkerRaw.includes('compile(after_raw, str(root / row["after"]["path"]), "exec", dont_inherit=True)')&&checkerRaw.includes("root not in output.parents and output not in root.parents")&&checkerRaw.includes("raise SystemExit(main())")&&typeof verifierRaw==="string"&&verifierRaw.includes('compile(after, "<complete-candidate-client>", "exec")'),"unchanged checker and verifier source; inventory count is not compile-call count");
 const manifest=J.parseBody(runtimeRaw.get(A.client14_manifest.path)).value;
 need(Array.isArray(manifest.clients)&&manifest.clients.length===14&&manifest.unchanged_client_count===13&&same(manifest.changed_clients,["heptatorch/_tensor.py"])&&manifest.clients.filter(x=>x.body_changed===true).length===1&&same(manifest.HIA_boundary.final_census,A.final_census)&&same(manifest.HIA_boundary.original14_limits,A.original14_limits),"current fourteen client source mapping and original HIA limits");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"canonical workflow is the exact activated static source candidate");
 const workflowInput=/^          INPUT = (.+)$/m.exec(workflowRaw),workflowProgram=/^          PROGRAM = (.+)$/m.exec(workflowRaw);
 need(workflowInput&&workflowProgram&&same(J.parseBody(workflowInput[1]).value,I.source_candidate_input)&&same(J.parseBody(workflowProgram[1]).value,I.source_program),"complete input and checker pins admitted by actual workflow");
 const sparse=workflowRaw.split("          sparse-checkout: |\n");
 need(sparse.length===2,"single explicit source checkout list");
 const checkoutPaths=sparse[1].split("      - name:")[0].trimEnd().split("\n").map(x=>x.trim());
 need(same(checkoutPaths,[T.workflow_path,...A.files.map(p=>p.path),I.source_candidate_input.path].sort())&&checkoutPaths.length===43,"exact 41 sources plus separate input and canonical checkout");
 need(workflowRaw.includes("timeout --signal=TERM --kill-after=10s 120s bash --noprofile --norc -euo pipefail")&&workflowRaw.includes('output_root="$RUNNER_TEMP/requires-grad-static-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"')&&workflowRaw.includes('python3.12 -I -S -B "$source_root/'+I.source_program.path+'"')&&workflowRaw.includes('--input "'+I.source_candidate_input.path+'"')&&workflowRaw.includes("--input-sha256 "+I.source_candidate_input.sha256)&&workflowRaw.includes("base64.b64encode(raw).decode('ascii')")&&workflowRaw.includes(ENVELOPE_SCHEMA)&&workflowRaw.includes("timeout-minutes: 6")&&!workflowRaw.includes("unittest")&&!workflowRaw.includes("runpy.run_path"),"exact checker CLI and complete raw report transport under unchanged 120+10 and six-minute limits");
 const fixedAuthorityPins=[
  ["fixed_canonical_workflow",I.workflow,workflowRaw],
  ["fixed_workflow_candidate",I.workflow_source,candidateRaw],
  ["fixed_metadata_observation",I.metadata_observation,observationRaw],
  ["fixed_activation_release",I.activation_release,null],
  ["fixed_component_READY",I.component_READY,null],
  ["fixed_reader_program",I.program,null],
  ["fixed_saver_program",I.saver,null],
  ["fixed_no_cache_IO_source",I.mandatory_no_cache_IO_source,null],
  ["fixed_capture_helper_source",I.capture_helper_source,null]];
 for(const [name,pin,known]of fixedAuthorityPins){
  const body=known===null?await whole(IO,pin,reads):known;
  fixedBodies[name]=rawBody(body,"FIXED_SOURCE_AUTHORITY_UTF8",pin,{execution_output_observed:false});
 }
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&run.name===T.workflow_name&&run.event==="push"&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&job.workflow_name===T.workflow_name&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual job/run metadata and original conclusions, never inferred from registration");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 const bodies={...fixedBodies,
  capture:rawBody(captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin),
  capture_intent:rawBody(intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent),
  tool_response:rawBody(wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper),
  registered_target:rawBody(registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",I.registered_target)};
 let terminalRaw=null,scanResult=null,envelopeResult={count:0,document:null},pointerResult={count:0,document:null};
 const decodedReports=[];
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J);
  envelopeResult=unique(scanResult,v=>object(v)&&v.schema===ENVELOPE_SCHEMA);
  pointerResult=unique(scanResult,v=>object(v)&&Object.prototype.hasOwnProperty.call(v,"report")&&Object.prototype.hasOwnProperty.call(v,"production_SOURCE_bound"));
  for(let n=0;n<scanResult.documents.length;n++){
   const d=scanResult.documents[n],line=scanResult.lines[d.line],name="actual_json_document_"+String(n).padStart(4,"0");
   bodies[name+"_json"]=rawBody(d.raw,"EXACT_JSON_DOCUMENT_LOG_SLICE",{terminal:C.terminal.identity,line:d.line,byte_offset:line.byte_offset},{physical_JSON_file_observed:false,original_log_line_identity:H.identity(line.original),matching_static_report_envelope:d.value?.schema===ENVELOPE_SCHEMA,matching_CLI_pointer:Object.prototype.hasOwnProperty.call(d.value||{},"report")&&Object.prototype.hasOwnProperty.call(d.value||{},"production_SOURCE_bound")});
   bodies[name+"_log_line"]=rawBody(line.original,"EXACT_COMPLETE_TIMESTAMPED_LOG_LINE",{terminal:C.terminal.identity,line:d.line,byte_offset:line.byte_offset});
  }
  for(let n=0;n<scanResult.errors.length;n++){
   const row=scanResult.errors[n],line=scanResult.lines[row.line];
   bodies["unparsed_JSON_candidate_"+String(n).padStart(4,"0")]=rawBody(line.original,"EXACT_MALFORMED_OR_OVERSIZED_JSON_LOG_LINE",{terminal:C.terminal.identity,line:row.line,byte_offset:line.byte_offset},{JSON_validation_error:row,physical_JSON_file_observed:false});
  }
  const envelopeDocs=scanResult.documents.filter(d=>object(d.value)&&d.value.schema===ENVELOPE_SCHEMA);
  for(let n=0;n<envelopeDocs.length;n++){
   const d=envelopeDocs[n],v=d.value,bodyRole="decoded_report_file_payload_"+String(n).padStart(4,"0");
   const row={line:d.line,complete_envelope_fields:false,unsafe_envelope_integer_lexemes:d.unsafe,original_payload_identity:null,original_payload_body_role:null,complete_report_JSON:false,report_value:null,unsafe_report_integer_lexemes:[],validation_error:null};
   try{
    need(keys(v,ENVELOPE_FIELDS)&&v.schema===ENVELOPE_SCHEMA&&v.artifact==="REPORT.json"&&v.encoding==="base64"&&d.unsafe.length===0,"complete seven-field report envelope");
    id(v);need(v.bytes<=JSON_LIMIT,"complete report JSON byte bound before base64 allocation");
    row.complete_envelope_fields=true;
    const bytes=unbase64(v.base64,v.bytes),raw=decodeUTF8(bytes),identity=H.identity(raw);
    need(eq(identity,v),"original decoded REPORT bytes match all three identities");
    bodies[bodyRole]=rawBody(raw,"ORIGINAL_REPORT_FILE_BYTES_FROM_COMPLETE_ENVELOPE",{envelope_terminal_identity:C.terminal.identity,envelope_line:d.line,declared_identity:id(v)},{original_runner_file_opened_by_reader:false,complete_original_file_payload_returned:true,report_JSON_reencoded:false,original_final_LF_preserved:raw.endsWith("\n")});
    row.original_payload_identity=identity;row.original_payload_body_role=bodyRole;
    const p=J.parseBody(raw);row.report_value=p.value;row.unsafe_report_integer_lexemes=p.unsafe_integer_lexemes;row.complete_report_JSON=true;
    need(raw.endsWith("\n"),"original checker report final LF");
   }catch(e){row.validation_error=String(e.message||e);}
   decodedReports.push(row);
  }
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const selected=decodedReports.length===1?decodedReports[0]:null;
 const reportValue=selected?.report_value??null,reportIdentity=selected?.original_payload_identity??null;
 const reportChecks=staticReport(reportValue,A,I.source_candidate_input),pointerChecks=pointer(pointerResult.document?.value,T,reportIdentity);
 const validationStep=job.steps.filter(x=>x.name===T.step_name);
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",
  exact_validation_step_count:validationStep.length,step_completed:validationStep.length===1&&validationStep[0].status==="completed",
  step_success:validationStep.length===1&&validationStep[0].conclusion==="success"};
 const diagnostic={original_terminal_complete:terminalRaw!==null,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  expected_command_echo_seen:scanResult?.expected_command_echo_seen||false,
  unittest_receipt_expected:false,independent_preflight_JSON_expected:false,
  separate_stdout_file_observed:false,separate_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false};
 const gates={complete_terminal:terminalRaw!==null,report_envelope_unique:envelopeResult.count===1,
  report_payload_complete:selected!==null&&selected.complete_envelope_fields===true&&selected.original_payload_identity!==null&&selected.complete_report_JSON===true&&selected.validation_error===null,
  report_JSON_exact:reportChecks.pass,
  report_JSON_safe_numeric_tokens:selected!==null&&selected.unsafe_report_integer_lexemes.length===0,
  CLI_pointer_unique:pointerResult.count===1,CLI_pointer_exact:pointerChecks.pass,
  CLI_pointer_safe_numeric_tokens:!!pointerResult.document&&pointerResult.document.unsafe.length===0,
  pointer_before_envelope:!!pointerResult.document&&!!envelopeResult.document&&pointerResult.document.line<envelopeResult.document.line,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success,
  exactly_one_validation_step:metadata.exact_validation_step_count===1,
  completed_validation_step:metadata.step_completed,successful_validation_step:metadata.step_success};
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&(run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_REQUIRES_GRAD_STATIC_SOURCE_ONLY":
  completeNonSuccess?"COMPLETE_CAPTURED_REQUIRES_GRAD_STATIC_CI_NON_SUCCESS":"INCOMPLETE_REQUIRES_GRAD_STATIC_READBACK";
 const finding={
  schema:"heptatorch.requires-grad-attribute.static-readback.finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,metadata_observation:I.metadata_observation,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,validation_step:validationStep,
  source_authorities:{source_input:I.source_candidate_input,source_program:I.source_program,
   runtime_sources:A.files,component_READY:I.component_READY,workflow:I.workflow,workflow_source:I.workflow_source,activation_release:I.activation_release},
  source_inventory_contract:{runtime_files:41,runtime_bytes:1236030,python_inventory:33,input_files:1,input_bytes:17475,total_files:42,total_bytes:1253505,checkout_paths:43},
  source_compile_contract:{main_loop_distinct_candidate_client_texts:14,original_verifier_additional_Tensor_compile:1,inventory_33_is_not_compile_or_execution_count:true,per_compile_physical_receipts_observed:false},
  source_gate_evidence:{all_fixed_runtime_SOURCE_bodies_verified_and_preserved:true,
   admission_precedes_exact_checker_CLI_in_fixed_workflow:true,
   report_is_static_source_structure_only:true,independent_preflight_JSON_expected:false,independent_preflight_JSON_observed:false,
   actual_completed_validation_step_evidence:metadata.step_completed&&metadata.step_success,per_file_physical_preflight_receipts_available:false},
  report_envelope:{count:envelopeResult.count,lines:envelopeResult.lines||[],decoded_payloads:decodedReports},
  report_JSON:{count:decodedReports.filter(x=>x.complete_report_JSON).length,checks:reportChecks,value:reportValue,
   original_identity:reportIdentity,unsafe_integer_lexemes:selected?.unsafe_report_integer_lexemes||[]},
  CLI_pointer:{count:pointerResult.count,lines:pointerResult.lines||[],checks:pointerChecks,value:pointerResult.document?.value??null,unsafe_integer_lexemes:pointerResult.document?.unsafe||[]},
  diagnostics:diagnostic,gates,complete_static_source_validation:passed,
  missing_or_failed_gates:Object.keys(gates).filter(x=>!gates[x]),
  original_body_availability:Object.fromEntries(Object.entries(bodies).map(([name,b])=>[name,
   {availability:b.availability,kind:b.kind,identity:b.identity,source:b.source}])),
  merged_Actions_terminal_is_not_separate_streams:true,
  S_execute_or_independent_process_receipt_not_present:true,
  original_report_bytes_observed_via_verified_envelope:reportIdentity!==null,
  original_runner_report_file_opened_by_reader:false,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  candidate_client_import_or_instantiation_reported:typeof reportValue?.candidate_client_imported_or_instantiated==="boolean"?reportValue.candidate_client_imported_or_instantiated:null,
  source_cold_native_Torch_execution_reported:typeof reportValue?.SOURCE_producer_or_cold_or_native_or_Torch_executed==="boolean"?reportValue.SOURCE_producer_or_cold_or_native_or_Torch_executed:null,
  native_regression_execution_reported:typeof reportValue?.native_regression_script_imported_or_executed==="boolean"?reportValue.native_regression_script_imported_or_executed:null,
  absence_claim_scope:"The fixed current4403 requires_grad SOURCE checker and complete source report only. No production SOURCE, native thirteen-case regression, cold-build or numerical execution result is claimed.",
  production_SOURCE_result_available:false,performance_attribution:false,
  native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:"heptatorch.requires-grad-attribute.static-readback.plain-result.v1",finding,
  complete_run_metadata:run,complete_job_metadata:job,complete_capture:C,
  complete_capture_intent:intent,complete_registered_target:R,complete_metadata_observation:O,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes,metadata_observation:op.unsafe_integer_lexemes},
  original_raw_bodies:bodies,complete_fixed_input:I,complete_input_raw:inputRaw,physical_reads:reads,
  actual_reader_invocations_claimed:1,native_qualification:false,qualification_transferred:false};
}
return Object.freeze({read});
}
