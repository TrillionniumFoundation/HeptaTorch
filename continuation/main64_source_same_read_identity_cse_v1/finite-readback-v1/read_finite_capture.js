function createSameReadIdentityEightFiniteReadback(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const CONTRACT={"source_root":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/","workflow_path":".github/workflows/hia-source-local-identities-finite-tests.yml","job_name":"source-local-identities-finite","workflow_name":"HIA same-read identity CSE eight finite SOURCE tests","steps":{"preflight":"Verify complete pins and run eight local identity fixtures","finite":"Verify complete pins and run eight local identity fixtures"},"schemas":{"preflight":"heptatorch.source-local-identities.finite-preflight.v1","finite":"heptatorch.source-local-identities.finite-result.v1","stdout":"heptatorch.source-local-identities.complete-finite-stdout.v1"},"preflight_fields":["schema","status","source_files_verified","input_bytes","roster_bytes","checkout_runtime_files","full_source_bytes","python_source_inventory","all_declared_python_compiled","qualification_claimed","scope"],"finite_fields":["schema","status","tests","failures","errors","skipped","expected_failures","unexpected_successes","methods","source_files_verified","full_source_bytes","actual_CPython312","production_SOURCE_calls","actual_reader_calls","native_calls","qualification_claimed"],"envelope_fields":["schema","artifact","encoding","bytes","sha256","blob_sha","base64"],"methods":["test_complete_source_inverse_and_unchanged_gates","test_bind_same_complete_fact_and_fresh_reads","test_bind_failure_and_physical_guards","test_caller_values_counts_and_canonical_bytes","test_caller_exception_order_and_fresh_containers","test_scope_exact_original_code_globals_and_cleanup","test_scope_rejects_mismatched_admission_and_respects_other_writer","test_scope_coverage_and_bind_timing"],"class_name":"FiniteLocalIdentities","runtime":{"files":18,"bytes":840947,"python_files":15,"javascript_files":0,"result_source_files":17,"result_source_bytes":829880,"separate_input_bytes":11067,"roster_bytes":6410},"timeouts":{"shared_preflight_finite_and_envelope_seconds":120,"cleanup_seconds":10,"job_minutes":6},"stdout_envelope":true,"readback_schema":"heptatorch.source-local-identities.finite-readback","scope":"Only the fixed eight same-read identity CSE SOURCE fixtures and tiny temporary files. No production SOURCE/main/read, HIA, native, cold-build, numerical or 600-second performance qualification; initial bind and later module copies are not covered by the scope."};
const SOURCES={"finite_input":{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/input.json","blob_sha":"ac1740ce810d45cd5e04e1f9d9150349514ad00b","bytes":11067,"sha256":"209c773f13776aec007525eae58daaaed5df9175a72aacc31c8672961f5ae068"},"runtime_roster":{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/runtime-roster.json","blob_sha":"d0b07265a69e7b2b8fc0d6195887f2cd8c79172c","bytes":6410,"sha256":"6fb8196a854094e5638ff29db36744d3f54c05ee7a085be89abd6361647b185f"},"finite_test":{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/test_local_identities.py","blob_sha":"c974c29bc13497c57a85896758b43f5d31ed69d0","bytes":37569,"sha256":"43653957dcb78dddb9b70c665c8902372e7c9a0fff76b8d2d054cb4406cd137d"},"workflow_candidate":{"path":"continuation/main64_source_same_read_identity_cse_v1/finite-tests/workflow-candidate.yml","blob_sha":"49dfd835b693bab1bb3cba8b440f993887e174a2","bytes":13250,"sha256":"3e94ea1124d1f1f4df7a424210ed2f0c3ca6b66bed0011192e015efad1eb1ae6"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"mandatory_bare_IO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"activation_release":{"path":"continuation/source_identity_finite_activation_v1/root-release.json","blob_sha":"05d0ac3a25a7fc42c11a349aefecf434dfc0f19d","bytes":6975,"sha256":"bd89fef2220ebbc3875abc00f7d5ef6ea92be7c0d9c56a4ce2fc5289696b98a7"}};
const B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("same-read-identity-eight-finite-readback: "+m);}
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
 const lines=[],documents=[],errors=[],pythonMethods=[],pythonSummaries=[],pythonOK=[],pythonFAILED=[],exitStatuses=[];
 let cursor=0,offset=0,depth=0,unmatched=0,excluded=0,active=null;
 function abandon(kind,line){
  if(active){errors.push({line:active.first,end_line:line,kind});active=null;}
 }
 function addJSON(line){
  if(active&&line.payload.startsWith("{"))abandon("INCOMPLETE_JSON_BEFORE_NEXT_TOP_LEVEL_OBJECT",line.ordinal-1);
  if(!active){
   if(!line.payload.startsWith("{"))return;
   active={first:line.ordinal,parts:[],bytes:0,stack:[],quoted:false,escaped:false};
  }
  const a=active;
  a.parts.push(line.payload+line.eol);a.bytes+=H.utf8(line.payload+line.eol).length;
  if(a.bytes>JSON_LIMIT){abandon("OVERSIZED_JSON",line.ordinal);return;}
  let ended=false,bad=false;
  for(const ch of line.payload){
   if(a.quoted){
    if(a.escaped)a.escaped=false;
    else if(ch==="\\")a.escaped=true;
    else if(ch==='"')a.quoted=false;
    continue;
   }
   if(ended){if(!/[ \t\r]/.test(ch))bad=true;continue;}
   if(ch==='"')a.quoted=true;
   else if(ch==="{"||ch==="[")a.stack.push(ch);
   else if(ch==="}"||ch==="]"){
    if(a.stack.pop()!==(ch==="}"?"{":"[")){bad=true;break;}
    if(a.stack.length===0)ended=true;
   }
  }
  if(a.quoted){abandon("UNTERMINATED_JSON_STRING_AT_PHYSICAL_LINE",line.ordinal);return;}
  if(bad){abandon("INVALID_JSON_DELIMITERS_OR_TRAILING_BYTES",line.ordinal);return;}
  if(ended){
   const body=a.parts.join("");
   try{const p=J.parseBody(body);documents.push({line:a.first,end_line:line.ordinal,raw:body,value:p.value,unsafe:p.unsafe_integer_lexemes});}
   catch(e){errors.push({line:a.first,end_line:line.ordinal,kind:"INVALID_JSON",message:String(e.message||e)});}
   active=null;
  }
 }
 for(const original of raw.match(/[^\n]*\n|[^\n]+$/g)||[]){
  const ordinal=lines.length,start=cursor,startByte=offset;
  cursor+=original.length;offset+=H.utf8(original).length;
  const eol=original.endsWith("\r\n")?"\r\n":original.endsWith("\n")?"\n":"";
  const core=eol?original.slice(0,-eol.length):original;
  const timestamp=/^(?:\ufeff)?\d{4}-\d\d-\d\dT\S+Z /.exec(core);
  const payload=core.slice(timestamp?timestamp[0].length:0),semantic=payload.replace(/\x1b\[[0-9;]*m/g,"");
  const line={ordinal,start_utf16:start,end_utf16:cursor,byte_offset:startByte,bytes:offset-startByte,original,payload,eol};
  lines.push(line);
  if(/^##\[group\]/.test(semantic)){abandon("GROUP_INTERRUPTS_JSON",ordinal);depth++;excluded++;continue;}
  if(/^##\[endgroup\]/.test(semantic)){abandon("GROUP_INTERRUPTS_JSON",ordinal);if(depth)depth--;else unmatched++;excluded++;continue;}
  if(depth){excluded++;continue;}
  const py=/^(test_[A-Za-z0-9_]+) \(__main__\.([A-Za-z0-9_]+)\.(test_[A-Za-z0-9_]+)\) \.\.\. (.*)$/.exec(semantic);
  if(py)pythonMethods.push({name:py[1],class_name:py[2],qualified_name:py[3],suffix:py[4],line:ordinal});
  const summary=/^Ran ([0-9]+) tests? in ([0-9]+(?:\.[0-9]+)?)s$/.exec(semantic);
  if(summary)pythonSummaries.push({tests_lexeme:summary[1],elapsed_seconds_lexeme:summary[2],line:ordinal});
  if(semantic==="OK")pythonOK.push(ordinal);
  if(/^FAILED(?: \(|$)/.test(semantic))pythonFAILED.push(ordinal);
  const status=/^Finite test exit: ([0-9]+); stdout tee exit: ([0-9]+)$/.exec(semantic);
  if(status)exitStatuses.push({finite_exit_lexeme:status[1],tee_exit_lexeme:status[2],line:ordinal});
  // Strip only the timestamp and the physical line terminator. JSON bytes are never ANSI-cleaned or reserialized.
  addJSON(line);
 }
 if(active)abandon("INCOMPLETE_JSON_AT_TERMINAL_END",lines.length-1);
 need(cursor===raw.length&&offset===H.utf8(raw).length,"complete original line coverage");
 return{lines,documents,errors,pythonMethods,pythonSummaries,pythonOK,pythonFAILED,exitStatuses,
  open_groups:depth,unmatched_group_ends:unmatched,excluded_echo_lines:excluded};
}
function unique(s,predicate){const all=s.documents.filter(d=>predicate(d.value));return {count:all.length,document:all.length===1?all[0]:null,lines:all.map(x=>x.line)};}
function elapsed(v){return typeof v==="number"&&Number.isFinite(v)&&v>=0&&!Object.is(v,-0);}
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
function preflight(v,rosterPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.preflight_fields),schema:v.schema===CONTRACT.schemas.preflight,
  reported_pass:v.status==="PASS_COMPLETE_FIXED_SOURCE_INPUTS",
  source_files:v.source_files_verified===17,input_bytes:v.input_bytes===11067,
  roster_bytes:v.roster_bytes===rosterPin.bytes&&v.roster_bytes===6410,
  runtime_files:v.checkout_runtime_files===18,source_bytes:v.full_source_bytes===829880,
  Python_inventory:v.python_source_inventory===15,all_declared_Python_compiled:v.all_declared_python_compiled===true,
  no_qualification:v.qualification_claimed===false,
  scope:v.scope==="SOURCE_ONLY_SELECTED_FUNCTIONS_AND_TINY_TEMPORARY_FILES"
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function finite(v,inputPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.finite_fields),schema:v.schema===CONTRACT.schemas.finite,
  reported_pass:v.status==="PASS_SOURCE_LOCAL_IDENTITIES_EIGHT_FINITE_ONLY",count:v.tests===8,names:same(v.methods,CONTRACT.methods),
  source_file_count:v.source_files_verified===17,source_bytes:v.full_source_bytes===829880,
  actual_CPython312:v.actual_CPython312===true,
  all_bad_counters_positive_zero:["failures","errors","skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  production_SOURCE_calls_positive_zero:Object.is(v.production_SOURCE_calls,0),
  actual_reader_calls_positive_zero:Object.is(v.actual_reader_calls,0),native_calls_positive_zero:Object.is(v.native_calls,0),
  no_qualification:v.qualification_claimed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function stepState(job,name){
 const matches=job.steps.filter(x=>x.name===name);
 return{name,count:matches.length,records:matches,completed:matches.length===1&&matches[0].status==="completed",
  success:matches.length===1&&matches[0].conclusion==="success"};
}
async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function"&&typeof IO.put==="function"&&typeof IO.forCapture==="function"&&typeof IO.stats==="function"&&same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}),"fixed 71a bareIO required; caller must construct it from the whole verified source, not a global body cache");
 const reads=[],inputRaw=await whole(IO,inputPin,reads),I=JSON.parse(inputRaw);
 need(I.schema===CONTRACT.readback_schema+".input.v1"&&I.binding_complete===true&&I.capture===null&&I.actual_execution_claimed===false&&I.registered_target&&I.target&&I.capture_spec&&I.root_metadata_observation&&I.root_activation_release,"UNBOUND SOURCE cannot read an actual capture");
 const T=I.target,S=I.capture_spec;
 need(keys(T,["repository","ref","run_id","run_attempt","job_id","head_sha","workflow_path","job_name","workflow_name","capture_prefix"])&&T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&Number.isSafeInteger(T.run_id)&&T.run_id>0&&Number.isSafeInteger(T.job_id)&&T.job_id>0&&T.run_attempt===1&&/^[a-f0-9]{40}$/.test(T.head_sha)&&T.workflow_path===CONTRACT.workflow_path&&T.job_name===CONTRACT.job_name&&T.workflow_name===CONTRACT.workflow_name,"exact separately registered finite target");
 const actualRoot=CONTRACT.source_root+"actual-run"+T.run_id+"-job"+T.job_id+"/";
 need(T.capture_prefix===actualRoot+"capture/"+T.head_sha+"/"+T.job_id+"/"&&I.persistence_prefix===actualRoot+"root-finite-readback-v1/","fresh target-specific capture and preservation roots");
 need(same(S,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix})&&capturePin.path===T.capture_prefix+"capture.json","six-field spec and exact original capture path");
 need(same(I.contract,CONTRACT)&&same(I.source_candidate_input,SOURCES.finite_input)&&same(I.source_runtime_roster,SOURCES.runtime_roster)&&same(I.finite_tests,SOURCES.finite_test)&&same(I.workflow_source,SOURCES.workflow_candidate)&&same(I.capture_helper_source,SOURCES.capture_helper)&&same(I.mandatory_bare_IO,SOURCES.mandatory_bare_IO)&&same(I.strict_json_codec,CODEC)&&same(I.root_activation_release,SOURCES.activation_release),"fixed complete finite source and output contracts");
 need(I.max_terminal_bytes===TERMINAL_LIMIT&&I.max_wrapper_bytes===WRAPPER_LIMIT&&I.max_result_json_bytes===JSON_LIMIT&&I.physical_part_bytes===400000,"unchanged body and physical part limits");
 const codecRaw=await whole(IO,CODEC,reads),J=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H);
 need(same(J.parseBody(inputRaw).value,I),"complete strict bound input, no duplicate or reserved keys");
 const registeredRaw=await whole(IO,I.registered_target,reads),rp=J.parseBody(registeredRaw),R=rp.value;
 need(rp.unsafe_integer_lexemes.length===0&&R.schema===CONTRACT.readback_schema+".registered-target.v1"&&same(R.target,T)&&same(R.spec,S)&&same(R.activation.workflow,I.workflow)&&R.activation.commit===T.head_sha&&/^[a-f0-9]{40}$/.test(R.activation.tree)&&same(R.source_input,I.source_candidate_input)&&same(R.finite_test_program,I.finite_tests)&&same(R.source_runtime_roster,I.source_runtime_roster)&&same(R.step_contract,CONTRACT.steps)&&same(R.result_contract,CONTRACT)&&same(R.root_metadata_observation,I.root_metadata_observation)&&same(R.root_activation_release,I.root_activation_release)&&R.both_run_and_job_completed_required===true&&R.independent_process_receipt_not_emitted===true&&R.maximum_original_log_GETs===1&&R.maximum_original_entry_calls===1&&R.on_lost_return==="CLOSED_NO_RETRY"&&R.production_SOURCE_and_native_result_claimed===false&&R.registration_is_execution_evidence===false&&R.all_prior_CLOSED_targets_remain_closed===true,"whole immutable registration, exact finite authorities and once-only bounds");
 const observationRaw=await whole(IO,I.root_metadata_observation,reads),op=J.parseBody(observationRaw),O=op.value;
 const releaseRaw=await whole(IO,I.root_activation_release,reads),lp=J.parseBody(releaseRaw),L=lp.value;
 const observedJobs=Array.isArray(O.jobs?.jobs)?O.jobs.jobs:[],selectedObservedJobs=observedJobs.filter(x=>x.id===T.job_id);
 need(op.unsafe_integer_lexemes.length===0&&keys(O,["schema","target","spec","activation","activation_release","workflow","run","jobs","selected_job","metadata_endpoints","parsed_API_metadata_complete","raw_original_API_bytes_reconstructed","observed_run_status","observed_job_status","original_log_GETs","entry_calls","actual_finite_result","native_qualification","numerical_qualification","formal_acceptance"])&&O.schema==="heptatorch.source-identity-finite.initial-metadata-observation.v1"&&same(O.target,T)&&same(O.spec,S)&&same(O.activation_release,I.root_activation_release)&&same(R.observed_run_metadata,O.run)&&same(R.observed_jobs_metadata,O.jobs)&&selectedObservedJobs.length===1&&same(O.selected_job,selectedObservedJobs[0])&&same(R.observed_selected_job,selectedObservedJobs[0]),"whole initial observation and unique job projection from complete jobs, never an independent job response");
 need(O.run.id===T.run_id&&O.run.head_sha===T.head_sha&&O.run.path===T.workflow_path&&O.run.name===T.workflow_name&&O.run.event==="push"&&O.run.head_branch===T.ref.slice("refs/heads/".length)&&O.run.run_attempt===T.run_attempt&&selectedObservedJobs[0].run_id===T.run_id&&selectedObservedJobs[0].head_sha===T.head_sha&&selectedObservedJobs[0].run_attempt===T.run_attempt&&selectedObservedJobs[0].name===T.job_name&&selectedObservedJobs[0].workflow_name===T.workflow_name&&O.activation.commit===T.head_sha&&O.activation.tree===R.activation.tree&&O.run.head_commit.id===T.head_sha&&O.run.head_commit.tree_id===R.activation.tree,"exact real run/job/head/attempt/workflow and publication tree");
 need(same(O.workflow.candidate,I.workflow_source)&&same(O.workflow.canonical,I.workflow)&&same(O.workflow.test,I.finite_tests)&&same(O.workflow.input,I.source_candidate_input)&&same(O.workflow.roster,I.source_runtime_roster)&&O.workflow.name===T.workflow_name&&O.workflow.job===T.job_name&&O.workflow.methods===CONTRACT.methods.length&&O.parsed_API_metadata_complete===true&&O.raw_original_API_bytes_reconstructed===false&&O.observed_run_status===O.run.status&&O.observed_job_status===O.selected_job.status&&Object.is(O.original_log_GETs,0)&&Object.is(O.entry_calls,0)&&O.actual_finite_result===null&&O.native_qualification===false&&O.numerical_qualification===false&&O.formal_acceptance==="HOLD0/17","initial queued metadata only, original counters positive zero in that observation, no result or qualification transfer");
 need(lp.unsafe_integer_lexemes.length===0&&keys(L,["schema","status","repository","branch","base_commit","base_tree","current_placement","workflows","conditions","candidate_SOURCE_objects_created_and_whole_read","primary_root_checks","primary_peer_checks","secondary_root_checks","secondary_peer_checks","actual_tests_executed_in_this_release","actual_runs","actual_jobs","production_SOURCE_activation","source_batch_budget_seconds","measured_speedup","native_qualification","numerical_qualification","formal_acceptance","previous_originals_remain_closed"])&&L.schema==="heptatorch.source-identity-finite.root-canonical-activation-release.v1"&&L.status==="APPROVED_FOR_TWO_EXACT_FINITE_CANONICAL_PUBLICATIONS"&&L.repository===T.repository&&L.branch===T.ref.slice("refs/heads/".length)&&L.base_commit===O.activation.parent&&/^[a-f0-9]{40}$/.test(L.base_tree)&&R.root_activation_release_whole_pin_reviewed_by_root===true,"whole exact real root release and original publication base");
 const released=Array.isArray(L.workflows)?L.workflows.filter(w=>w.name===T.workflow_name&&w.job===T.job_name):[];
 need(Array.isArray(L.workflows)&&same(L.workflows.map(w=>w.name),["HIA same-read identity CSE eight finite SOURCE tests","HIA scalar two-function identity finite tests"])&&released.length===1&&same(released[0],O.workflow)&&same(released[0].candidate,I.workflow_source)&&same(released[0].canonical,I.workflow)&&same(released[0].test,I.finite_tests)&&same(released[0].input,I.source_candidate_input)&&same(released[0].roster,I.source_runtime_roster)&&released[0].methods===CONTRACT.methods.length&&released[0].source_files===CONTRACT.runtime.result_source_files&&released[0].source_bytes===CONTRACT.runtime.result_source_bytes,"complete selected workflow release row exactly matches genuine observation and fixed finite authorities");
 need(L.candidate_SOURCE_objects_created_and_whole_read===true&&Object.is(L.actual_tests_executed_in_this_release,0)&&L.actual_runs===null&&L.actual_jobs===null&&L.production_SOURCE_activation===false&&L.source_batch_budget_seconds===600&&L.measured_speedup===null&&L.native_qualification===false&&L.numerical_qualification===false&&L.formal_acceptance==="HOLD0/17"&&L.previous_originals_remain_closed===true&&same(L.conditions,["Publish canonical paths with exactly the whole-reviewed candidate blobs.","Preserve all existing paths and the unchanged historical active-document tail.","Use fresh root-only compare-and-swap without force.","Observe genuinely new push run/job metadata and original finite evidence.","Any original read requires a separate exact target and one-call admission."]),"release approves only exact finite canonical publication, not original calls, production SOURCE, speedup or native qualification");
 const sourceRaw=await whole(IO,I.source_candidate_input,reads),sp=J.parseBody(sourceRaw),A=sp.value;
 const rosterRaw=await whole(IO,I.source_runtime_roster,reads),rrp=J.parseBody(rosterRaw),X=rrp.value;
 const finiteLimits={process_seconds:120,kill_grace_seconds:10,job_minutes:6,result_bytes:JSON_LIMIT};
 need(sp.unsafe_integer_lexemes.length===0&&rrp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.source-local-identities.finite-input.v1"&&X.schema==="heptatorch.source-local-identities.runtime-roster.v1"&&same(A.program,I.finite_tests)&&same(X.program,I.finite_tests)&&same(X.input,I.source_candidate_input)&&same(A.methods,CONTRACT.methods)&&same(X.methods,CONTRACT.methods)&&A.scope==="SOURCE_ONLY_SELECTED_FUNCTIONS_AND_TINY_TEMPORARY_FILES"&&X.scope===A.scope&&same(A.static_budget,finiteLimits)&&same(X.budget,finiteLimits),"whole fixed eight-fixture input, roster, method population and shared original budget");
 const byPath=new Map();
 for(const pin of [...Object.values(A.sources),A.program]){id(pin);need(typeof pin.path==="string"&&(!byPath.has(pin.path)||same(pin,byPath.get(pin.path))),"exact source alias identity");byPath.set(pin.path,pin);}
 const ordered=[...byPath.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 const declared=ordered.concat([I.source_candidate_input]).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 need(Array.isArray(A.files)&&same(A.files,ordered)&&A.file_count===17&&A.full_file_bytes===829880&&A.python_files===15&&A.files.length===17&&A.files.reduce((n,p)=>n+p.bytes,0)===829880&&A.files.filter(p=>p.path.endsWith(".py")).length===15&&A.files.filter(p=>p.path.endsWith(".js")).length===0&&A.files.filter(p=>p.path===I.finite_tests.path).length===1&&!byPath.has(I.source_candidate_input.path)&&!byPath.has(I.source_runtime_roster.path),"complete sorted seventeen SOURCE authorities, including fixed test, distinct input and roster");
 need(same(X.files,declared)&&X.file_count===18&&X.python_count===15&&X.full_file_bytes===840947&&X.files.reduce((n,p)=>n+p.bytes,0)===840947&&same(A.qualification,{production_SOURCE_executed:false,cold_build_executed:false,native_executed:false,numerical_qualification:false,actual_600_second_source_passed:false})&&same(A.coverage,{scope_module_objects:2,initial_bind_covered_by_scope:false,later_module_copies_intercepted:false,cross_read_results_cached:false}),"eighteen-file runtime closure and unchanged finite coverage limits; source declaration is not execution");
 const fixedBodies={
  fixed_readback_input:rawBody(inputRaw,"FIXED_READER_INPUT_UTF8",inputPin,{execution_output_observed:false}),
  fixed_strict_json_codec:rawBody(codecRaw,"FIXED_READER_SOURCE_UTF8",CODEC,{execution_output_observed:false}),
  fixed_runtime_roster:rawBody(rosterRaw,"FIXED_SOURCE_AUTHORITY_UTF8",I.source_runtime_roster,{execution_output_observed:false}),
  fixed_root_metadata_observation:rawBody(observationRaw,"FIXED_PARSED_METADATA_OBSERVATION_UTF8",I.root_metadata_observation,{execution_output_observed:false,original_API_response_serialization_claimed:false}),
  fixed_root_activation_release:rawBody(releaseRaw,"FIXED_ACTIVATION_RELEASE_UTF8",I.root_activation_release,{execution_output_observed:false})
 };
 for(const [role,pin]of [["fixed_reader_program",I.program],["fixed_saver_program",I.saver],["fixed_capture_helper_source",I.capture_helper_source],["fixed_mandatory_bare_IO",I.mandatory_bare_IO]]){
  fixedBodies[role]=rawBody(await whole(IO,pin,reads),"FIXED_READER_SOURCE_UTF8",pin,{execution_output_observed:false});
 }
 const runtimeRaw=new Map();
 for(let ordinal=0;ordinal<X.files.length;ordinal++){
  const pin=X.files[ordinal],body=pin.path===I.source_candidate_input.path?sourceRaw:await whole(IO,pin,reads);
  need(eq(H.identity(body),pin),"whole declared runtime source before source-contract inspection");
  runtimeRaw.set(pin.path,body);
  fixedBodies["fixed_runtime_source_"+String(ordinal).padStart(4,"0")]=rawBody(body,"FIXED_SOURCE_AUTHORITY_UTF8",pin,{execution_output_observed:false});
 }
 const pythonRaw=runtimeRaw.get(I.finite_tests.path);
 const pythonNames=[...pythonRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 need(same(pythonNames,CONTRACT.methods)&&pythonRaw.includes("class FiniteLocalIdentities(unittest.TestCase):")&&pythonRaw.includes("unittest.TestSuite(FiniteLocalIdentities(name) for name in METHODS)")&&pythonRaw.includes("result.testsRun == len(METHODS) == 8")&&pythonRaw.includes("return 0 if complete else 1")&&pythonRaw.includes("raise SystemExit(main())")&&pythonRaw.includes(CONTRACT.schemas.finite),"whole actual eight-method class, explicit suite order and nonzero failure exit");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete fixed candidate");
 fixedBodies.fixed_canonical_workflow=rawBody(workflowRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow,{execution_output_observed:false});
 fixedBodies.fixed_workflow_candidate=rawBody(candidateRaw,"FIXED_WORKFLOW_SOURCE_UTF8",I.workflow_source,{execution_output_observed:false});
 for(const [name,pin]of [["INPUT",I.source_candidate_input],["PROGRAM",I.finite_tests],["ROSTER",I.source_runtime_roster]]){
  const row=workflowRaw.split("\n").filter(x=>x.startsWith("          "+name+" = "));
  need(row.length===1&&same(J.parseBody(row[0].slice(("          "+name+" = ").length)).value,pin),"whole fixed workflow input/program/roster literal");
 }
 need(CONTRACT.steps.preflight===CONTRACT.steps.finite&&workflowRaw.split("      - name: "+CONTRACT.steps.finite+"\n").length===2&&workflowRaw.includes("timeout --signal=TERM --kill-after=10s 120s bash --noprofile --norc -euo pipefail")&&workflowRaw.includes("    timeout-minutes: 6")&&workflowRaw.includes(CONTRACT.schemas.preflight)&&workflowRaw.includes(CONTRACT.schemas.stdout)&&workflowRaw.includes("PASS_COMPLETE_FIXED_SOURCE_INPUTS")&&workflowRaw.includes("raw = whole(pin)")&&workflowRaw.includes("assert compiled == 15")&&!workflowRaw.includes("continue-on-error"),"one exact shared preflight/finite/envelope execution step, original source compile census and120+10s/6min");
 need(workflowRaw.includes('finite_statuses=( "${PIPESTATUS[@]}" )')&&workflowRaw.includes('base64=base64.b64encode(raw).decode(\'ascii\')')&&workflowRaw.includes('assert 0 <= before.st_size <= 2097152')&&workflowRaw.includes("assert len(encoded.encode('utf-8')) <= 2097152")&&workflowRaw.includes('exit "${finite_statuses[0]}"')&&workflowRaw.includes('exit "${finite_statuses[1]}"')&&workflowRaw.includes(I.source_candidate_input.sha256),"original complete stdout envelope and both failure exits, individual raw/envelope limits only");
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&run.status==="completed"&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual complete job/run metadata and original conclusions, never inferred");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 const bodies={...fixedBodies,
  capture:rawBody(captureRaw,"ORIGINAL_IMMUTABLE_CAPTURE_JSON",capturePin),
  capture_intent:rawBody(intentRaw,"ORIGINAL_IMMUTABLE_CAPTURE_INTENT_JSON",C.intent),
  tool_response:rawBody(wrapperRaw,"ORIGINAL_IMMUTABLE_TOOL_RESPONSE_JSON",C.wrapper),
  registered_target:rawBody(registeredRaw,"ORIGINAL_IMMUTABLE_REGISTRATION_JSON",I.registered_target,{execution_output_observed:false})};
 let terminalRaw=null,scanResult=null;
 const results=Object.fromEntries(Object.keys(CONTRACT.schemas).map(role=>[role,{count:0,document:null,lines:[]}]));
 const jsonObservations=[];
 const stdoutEvidence={required:CONTRACT.stdout_envelope,observed_envelopes:0,decoded_complete_raw:false,
  decoded_identity:null,decoded_JSON_checks:null,unsafe_integer_lexemes:[],errors:[],
  decoded_raw_equals_complete_finite_document:false,original_file_bytes_observed_only_through_envelope:CONTRACT.stdout_envelope};
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  bodies.terminal=rawBody(terminalRaw,"ORIGINAL_IMMUTABLE_COMPLETE_TERMINAL_UTF8",C.terminal);
  scanResult=scan(terminalRaw,J);
  for(const role of Object.keys(CONTRACT.schemas))results[role]=unique(scanResult,v=>object(v)&&v.schema===CONTRACT.schemas[role]);
  function originalSpan(first,last){
   const a=scanResult.lines[first],b=scanResult.lines[last];
   return terminalRaw.slice(a.start_utf16,b.end_utf16);
  }
  // Every complete outside-echo JSON, duplicate or failed, retains exact payload and full timestamped span.
  for(let n=0;n<scanResult.documents.length;n++){
   const d=scanResult.documents[n],first=scanResult.lines[d.line],suffix=String(n).padStart(4,"0");
   const role="json_document_"+suffix,logRole="json_log_span_"+suffix,logRaw=originalSpan(d.line,d.end_line);
   const semanticRole=Object.keys(CONTRACT.schemas).find(k=>object(d.value)&&d.value.schema===CONTRACT.schemas[k])||"other";
   bodies[role]=rawBody(d.raw,"EXACT_JSON_DOCUMENT_DETIMESTAMPED_LOG_BYTES",{terminal:C.terminal.identity,start_line:d.line,end_line:d.end_line},{physical_JSON_file_observed:false,original_log_span_identity:H.identity(logRaw),semantic_role:semanticRole});
   bodies[logRole]=rawBody(logRaw,"EXACT_COMPLETE_TIMESTAMPED_LOG_SPAN",{terminal:C.terminal.identity,start_line:d.line,end_line:d.end_line,byte_offset:first.byte_offset});
   jsonObservations.push({body_role:role,log_span_role:logRole,semantic_role:semanticRole,line:d.line,end_line:d.end_line,
    raw_identity:H.identity(d.raw),original_log_span_identity:H.identity(logRaw),value:d.value,unsafe_integer_lexemes:d.unsafe});
  }
  for(let n=0;n<scanResult.errors.length;n++){
   const error=scanResult.errors[n],first=scanResult.lines[error.line],last=error.end_line??error.line;
   bodies["invalid_JSON_log_span_"+String(n).padStart(4,"0")]=rawBody(originalSpan(error.line,last),"EXACT_INVALID_INCOMPLETE_OR_OVERSIZED_JSON_LOG_SPAN",{terminal:C.terminal.identity,start_line:error.line,end_line:last,byte_offset:first.byte_offset},{parse_error:error});
  }
  stdoutEvidence.observed_envelopes=results.stdout.count;
  if(results.stdout.document){
   const d=results.stdout.document,E=d.value;
   try{
    need(keys(E,CONTRACT.envelope_fields)&&d.unsafe.length===0&&E.schema===CONTRACT.schemas.stdout&&E.artifact==="FINITE.stdout"&&E.encoding==="base64"&&Number.isSafeInteger(E.bytes)&&E.bytes>=0&&!Object.is(E.bytes,-0)&&E.bytes<=JSON_LIMIT&&H.utf8(d.raw).length<=JSON_LIMIT&&/^[a-f0-9]{40}$/.test(E.blob_sha)&&/^[a-f0-9]{64}$/.test(E.sha256),"exact original seven-field bounded FINITE.stdout envelope");
    const decoded=decodeUTF8(unbase64(E.base64,E.bytes));
    need(eq(H.identity(decoded),E),"complete decoded original stdout three identities");
    stdoutEvidence.decoded_complete_raw=true;stdoutEvidence.decoded_identity=H.identity(decoded);
    bodies.finite_stdout_original_bytes=rawBody(decoded,"ORIGINAL_FINITE_STDOUT_BYTES_DECODED_FROM_LOSSLESS_LOG_ENVELOPE",{terminal:C.terminal.identity,envelope_start_line:d.line,envelope_end_line:d.end_line},{direct_physical_file_GET:false,declared_filename:"FINITE.stdout",original_file_identity_declared_and_raw_verified:true});
    stdoutEvidence.decoded_raw_equals_complete_finite_document=results.finite.document!==null&&results.finite.document.raw===decoded;
    if(decoded.length){
     try{
      const decodedJSON=J.parseBody(decoded);
      stdoutEvidence.decoded_JSON_checks=finite(decodedJSON.value,I.source_candidate_input);
      stdoutEvidence.unsafe_integer_lexemes=decodedJSON.unsafe_integer_lexemes;
      stdoutEvidence.decoded_JSON_value=decodedJSON.value;
     }catch(e){stdoutEvidence.errors.push({kind:"STDOUT_NOT_ONE_COMPLETE_FINITE_JSON",message:String(e.message||e)});}
    }else stdoutEvidence.errors.push({kind:"EMPTY_ORIGINAL_STDOUT"});
   }catch(e){stdoutEvidence.errors.push({kind:"INVALID_STDOUT_ENVELOPE",message:String(e.message||e)});}
  }

  const minLine=xs=>xs.reduce((a,b)=>Math.min(a,b),Infinity),maxLine=xs=>xs.reduce((a,b)=>Math.max(a,b),-Infinity);
  function span(role,first,last,meaning){
   if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last<first||last>=scanResult.lines.length)return;
   const a=scanResult.lines[first];
   bodies[role]=rawBody(originalSpan(first,last),"EXACT_MERGED_TERMINAL_LOG_SPAN",{terminal:C.terminal.identity,start_line:first,end_line:last,byte_offset:a.byte_offset},
    {scope:meaning,separate_physical_stderr_file_observed:false,separate_physical_stdout_file_observed:false});
  }
  const finiteDocs=scanResult.documents.filter(d=>d.value?.schema===CONTRACT.schemas.finite||CONTRACT.stdout_envelope&&d.value?.schema===CONTRACT.schemas.stdout);
  const pySignals=[...scanResult.pythonMethods.map(x=>x.line),...scanResult.pythonSummaries.map(x=>x.line),
   ...scanResult.pythonOK,...scanResult.pythonFAILED,...scanResult.exitStatuses.map(x=>x.line),...finiteDocs.flatMap(d=>[d.line,d.end_line])];
  if(pySignals.length)span("finite_python_diagnostic_log_span",minLine(pySignals),results.finite.document?maxLine(pySignals):scanResult.lines.length-1,"Original merged terminal from first Python diagnostic/result through complete result/envelope/exit, or terminal end if no unique finite result; not an independent stderr file.");
  else if(results.preflight.document&&stepState(job,CONTRACT.steps.finite).records.some(s=>s.conclusion==="failure"))
   span("finite_early_failure_adjacent_log_span",results.preflight.document.end_line+1,scanResult.lines.length-1,"Original phase-adjacent merged terminal after preflight through terminal end; no diagnostic or independent stream is synthesized.");
 }else need(C.terminal===null&&(tool.isError===true||typeof tool.structuredContent?.content!=="string"||tool.structuredContent.content.length===0),"explicit transport stop without synthesized terminal");
 const checks={
  preflight:preflight(results.preflight.document?.value,I.source_runtime_roster),
  finite:finite(results.finite.document?.value,I.source_candidate_input)
 };
 const steps=Object.fromEntries(Object.entries(CONTRACT.steps).map(([role,name])=>[role,stepState(job,name)]));
 const metadata={run_completed:run.status==="completed",job_completed:job.status==="completed",
  run_success:run.conclusion==="success",job_success:job.conclusion==="success",steps};
 const py=scanResult?.pythonMethods||[],summaries=scanResult?.pythonSummaries||[],oks=scanResult?.pythonOK||[],fails=scanResult?.pythonFAILED||[];
 const pythonExact=py.length===CONTRACT.methods.length&&py.every((x,n)=>x.name===CONTRACT.methods[n]&&x.qualified_name===x.name&&x.class_name===CONTRACT.class_name&&x.suffix==="ok");
 const summaryExact=summaries.length===1&&summaries[0].tests_lexeme===String(CONTRACT.methods.length),okExact=oks.length===1;
 const pythonOrder=pythonExact&&summaryExact&&okExact&&results.finite.document!==null&&
  py.every(x=>x.line<summaries[0].line)&&summaries[0].line<oks[0]&&oks[0]<results.finite.document.line;
 const originalStepOutputOrder=results.preflight.document!==null&&results.finite.document!==null&&
  py.length>0&&results.preflight.document.end_line<py[0].line&&pythonOrder;
 const exits=scanResult?.exitStatuses||[];
 const envelopeGates={
  stdout_envelope_unique:results.stdout.count===1,
  complete_original_stdout:stdoutEvidence.decoded_complete_raw,
  decoded_finite_report:stdoutEvidence.decoded_JSON_checks?.pass===true&&stdoutEvidence.unsafe_integer_lexemes.length===0,
  original_stdout_equals_complete_log_report:stdoutEvidence.decoded_raw_equals_complete_finite_document,
  no_stdout_decode_error:stdoutEvidence.errors.length===0,
  one_original_pipeline_exit:exits.length===1,
  original_python_and_tee_positive_zero:exits.length===1&&exits[0].finite_exit_lexeme==="0"&&exits[0].tee_exit_lexeme==="0",
  original_envelope_and_exit_order:results.finite.document!==null&&results.stdout.document!==null&&exits.length===1&&results.finite.document.end_line<results.stdout.document.line&&results.stdout.document.end_line<exits[0].line
 };

 const diagnostic={
  original_terminal_complete:terminalRaw!==null,
  Python:{observed_methods:py,observed_summaries:summaries,observed_OK_lines:oks,observed_FAILED_lines:fails,
   exact_methods:pythonExact,exactly_one_test_summary:summaryExact,exactly_one_OK:okExact,no_FAILED:fails.length===0,original_output_order:pythonOrder},
  original_step_output_order:originalStepOutputOrder,stdout_envelope:stdoutEvidence,observed_pipeline_exit_lines:exits,
  complete_group_boundaries:!!scanResult&&scanResult.open_groups===0&&scanResult.unmatched_group_ends===0,
  JSON_scan_errors:scanResult?.errors||[],excluded_script_echo_lines:scanResult?.excluded_echo_lines||0,
  separate_physical_stdout_file_observed:false,separate_physical_stderr_file_observed:false,
  independent_PID_EOF_or_cleanup_receipt_observed:false
 };
 const localComponents={};
 for(const role of ["preflight","finite"]){
  const bodyGates={JSON_unique:results[role].count===1,JSON_complete:checks[role].pass,
   JSON_safe_numeric_tokens:!!results[role].document&&results[role].document.unsafe.length===0,
   exactly_one_step:steps[role].count===1,step_completed:steps[role].completed,step_success:steps[role].success};
  if(role==="finite")Object.assign(bodyGates,{exact_methods:pythonExact,summary:summaryExact,OK:okExact,no_FAILED:fails.length===0,output_order:pythonOrder,...envelopeGates});
  localComponents[role]={checks:bodyGates,complete_component_observed:Object.values(bodyGates).every(x=>x===true),not_an_overall_or_native_qualification:true};
 }
 const gates={
  complete_terminal:terminalRaw!==null,
  preflight_complete:localComponents.preflight.complete_component_observed,
  finite_Python_complete:localComponents.finite.complete_component_observed,
  original_step_output_order:originalStepOutputOrder,
  complete_group_boundaries:diagnostic.complete_group_boundaries,
  no_malformed_JSON:diagnostic.JSON_scan_errors.length===0,
  completed_run:metadata.run_completed,completed_job:metadata.job_completed,
  successful_run:metadata.run_success,successful_job:metadata.job_success
 };
 const passed=Object.values(gates).every(x=>x===true);
 const completeNonSuccess=terminalRaw!==null&&metadata.run_completed&&metadata.job_completed&&(run.conclusion!=="success"||job.conclusion!=="success");
 const status=passed?"PASS_COMPLETE_SAME_READ_IDENTITY_EIGHT_FINITE_ONLY":completeNonSuccess?"COMPLETE_CAPTURED_SAME_READ_IDENTITY_EIGHT_CI_NON_SUCCESS":"INCOMPLETE_SAME_READ_IDENTITY_EIGHT_READBACK";
 const finding={
  schema:CONTRACT.readback_schema+".finding.v1",status,
  target:T,capture_spec:S,registered_target:I.registered_target,input:inputPin,capture:capturePin,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  capture_status:C.status,original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,step_contract:CONTRACT.steps,complete_step_metadata:steps,
  source_authorities:{source_input:I.source_candidate_input,source_programs:A.sources,
   runtime_roster:I.source_runtime_roster,runtime_sources:X.files,finite_tests:I.finite_tests,
   workflow:I.workflow,workflow_source:I.workflow_source,root_metadata_observation:I.root_metadata_observation,
   root_activation_release:I.root_activation_release,mandatory_bare_IO:I.mandatory_bare_IO},
  declared_input_count:CONTRACT.runtime.files,declared_runtime_bytes:CONTRACT.runtime.bytes,
  declared_Python_inventory:CONTRACT.runtime.python_files,declared_JavaScript_inventory:CONTRACT.runtime.javascript_files,
  declared_method_counts:{python:CONTRACT.methods.length},declared_schema_field_counts:{preflight:CONTRACT.preflight_fields.length,finite:CONTRACT.finite_fields.length,...(CONTRACT.stdout_envelope?{stdout_envelope:CONTRACT.envelope_fields.length}:{})},
  reported_source_count_contract:{source_files_verified:CONTRACT.runtime.result_source_files,full_source_bytes:CONTRACT.runtime.result_source_bytes,separate_input_bytes:CONTRACT.runtime.separate_input_bytes},
  source_gate_evidence:{fixed_runtime_pin_set_and_complete_source_verified:true,
   checks_precede_test_dispatch_in_fixed_workflow:true,
   actual_preflight_JSON_expected:true,actual_preflight_unique_complete:localComponents.preflight.complete_component_observed,
   per_file_physical_preflight_receipts_available:false,
   source_inventory_is_not_a_test_count:true,
   fixed_source_bodies_are_not_execution_output:true,
   preregistration_observation_is_not_original_API_serialization:true,
   initial_metadata_status_never_substitutes_for_original_execution_results:true},
  result_JSONs:Object.fromEntries(Object.keys(CONTRACT.schemas).map(role=>[role,
   {count:results[role].count,lines:results[role].lines,checks:checks[role]??null,value:results[role].document?.value??null,
    unsafe_integer_lexemes:results[role].document?.unsafe||[]}])),
  complete_outside_echo_JSON_observations:jsonObservations,local_components:localComponents,
  diagnostics:diagnostic,gates,complete_finite_source_validation:passed,
  missing_or_failed_gates:Object.keys(gates).filter(x=>!gates[x]),
  original_body_availability:Object.fromEntries(Object.entries(bodies).map(([name,b])=>[name,
   {availability:b.availability,kind:b.kind,identity:b.identity,source:b.source,
    ...(Object.prototype.hasOwnProperty.call(b,"execution_output_observed")?{execution_output_observed:b.execution_output_observed}:{})}])),
  merged_Actions_terminal_is_not_separate_streams:true,
  S_execute_or_independent_process_receipt_not_present:true,
  no_original_file_identity_inferred_from_plain_JSON_log_slice:true,
  original_log_GETs:C.log_GET_count,additional_log_or_artifact_GETs:0,
  absence_claim_scope:CONTRACT.scope,
  production_SOURCE_result_available:false,cold_build_result_available:false,
  performance_attribution:false,actual_600_second_SOURCE_completion_claimed:false,
  native_qualification:false,numerical_qualification:false,
  full_PyTorch_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"};
 return {schema:CONTRACT.readback_schema+".plain-result.v1",finding,
  complete_run_metadata:run,complete_job_metadata:job,complete_capture:C,complete_capture_intent:intent,
  complete_registered_target:R,complete_root_metadata_observation:O,complete_root_activation_release:L,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes,
   root_metadata_observation:op.unsafe_integer_lexemes,root_activation_release:lp.unsafe_integer_lexemes},
  original_raw_bodies:bodies,complete_fixed_input:I,complete_input_raw:inputRaw,physical_reads:reads,
  actual_reader_invocations_claimed:1,native_qualification:false,qualification_transferred:false};
}
return Object.freeze({read});
}
