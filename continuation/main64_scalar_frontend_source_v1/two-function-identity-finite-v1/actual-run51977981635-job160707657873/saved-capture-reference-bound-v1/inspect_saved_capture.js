function createSavedScalarTwoFunctionTwelveCaptureReference(H) {
"use strict";
const CODEC={"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"};
const CONTRACT={"source_root":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/","workflow_path":".github/workflows/hia-scalar-two-function-identity-finite.yml","job_name":"scalar-identity-finite","workflow_name":"HIA scalar two-function identity finite tests","steps":{"preflight":"Verify complete fixed finite SOURCE identities","finite":"Run twelve scalar pure identity contract tests"},"schemas":{"preflight":"heptatorch.scalar-source.two-function-identity-reuse.finite-preflight.v1","finite":"heptatorch.scalar-source.two-function-identity-reuse.finite-result.v1"},"preflight_fields":["schema","status","roster_identity","files","bytes","Python_inventory","JavaScript_inventory","actual_Python","fixture_executed","production_entrypoints_executed","archive_or_network_accessed"],"finite_fields":["schema","status","tests_run","expected_methods","failures","errors","skipped","expected_failures","unexpected_successes","source_files_verified","full_source_bytes","input_identity","elapsed_seconds","actual_Python","complete_source_module_imports","selected_pure_definitions_only","real_fixed_builder_parser_used","production_entrypoints_executed","HIA_or_native_executed","client_modules_imported","actual_network_or_archive_accessed","native_or_numerical_qualification","performance_or_600_second_completion_claimed"],"methods":["test_01_complete_literal_inverses_and_selected_scope","test_02_input_values_real_C2_C3_C4_and_canonical_bytes","test_03_input_values_sorted_basename_collision_and_empty","test_04_input_values_fresh_calls_changed_bytes_and_no_mutation","test_05_input_values_exception_frontiers","test_06_complete_callers_real_parser_values_and_identity_count","test_07_complete_callers_zero_match_and_empty_targets","test_08_complete_callers_per_caller_and_unit_scope","test_09_complete_callers_signature_precedes_first_identity","test_10_complete_callers_ABI_failure_follows_identity","test_11_complete_callers_fresh_rows_and_independent_calls","test_12_complete_callers_late_failure_preserves_access_order"],"class_name":"ScalarIdentityReuseFixtures","runtime":{"files":27,"bytes":943017,"python_files":12,"javascript_files":0,"result_source_files":26,"result_source_bytes":915698,"separate_input_bytes":27319,"roster_bytes":11020},"timeouts":{"preflight_seconds":30,"preflight_cleanup":5,"finite_seconds":120,"finite_cleanup":10,"job_minutes":6},"stdout_envelope":false,"readback_schema":"heptatorch.scalar-source.two-function-identity-reuse.finite-readback","scope":"Only the fixed twelve input_values/complete_callers selected pure-function SOURCE fixtures and real fixed parser on tiny bytes. No complete client/module import, production main/run/read, HIA, native, network/archive, cold-build, numerical or performance qualification."};
const SOURCES={"finite_input":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/input.json","blob_sha":"1b85cafb9d9187c4b7e927f9ceedb6326d63573f","bytes":27319,"sha256":"33edcb6c8da973454aced675eeab200f117b49a69a2114c9de8db6d7aa55eb14"},"runtime_roster":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/runtime-roster.json","blob_sha":"6f0208cc0badf1b7408cf5c61011d874d75591a7","bytes":11020,"sha256":"e6ab86d453ab0ba3b05d78963953fb2339cce6be71e63eb38bf30c3aa26b6aec"},"finite_test":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/test_scalar_identity_functions.py","blob_sha":"2b3adaefe5234f418b7aa53667cc8c2ef4adf5e0","bytes":29836,"sha256":"ee43ff6006ffdba6fc79f38921b4bff1c037fc8efb14345fc9f170909173223a"},"workflow_candidate":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/workflow-candidate.yml","blob_sha":"c7ae36e4e060f93cd4f31c883fca0cb274de2e58","bytes":10084,"sha256":"5fac6688c1971a535b102bc4c44d7142649a1b47efba45577d1e44ac5119a79f"},"capture_helper":{"path":"continuation/actual_collector_terminal_recovery_v1/capture-budget-reservation-v1/create.js","blob_sha":"dd7ee6c40f184be10af67bec3038eca9cbb4548b","bytes":6192,"sha256":"6500178d216c3e1a5c63270e8d900124baac4ff7de03cb8f0ac549747f65f0ce"},"mandatory_bare_IO":{"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"},"activation_release":{"path":"continuation/source_identity_finite_activation_v1/root-release.json","blob_sha":"05d0ac3a25a7fc42c11a349aefecf434dfc0f19d","bytes":6975,"sha256":"bd89fef2220ebbc3875abc00f7d5ef6ea92be7c0d9c56a4ce2fc5289696b98a7"}};
const IDS=["blob_sha","bytes","sha256"], JSON_LIMIT=2097152, TERMINAL_LIMIT=67108864, WRAPPER_LIMIT=134217728;
function need(x,m){if(!x)throw Error("scalar-two-function-twelve-finite-readback: "+m);}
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
function actualPython(v){
 return keys(v,["implementation","version","isolated","no_site","optimize"])&&v.implementation==="cpython"&&
  Array.isArray(v.version)&&v.version.length===3&&v.version[0]===3&&v.version[1]===12&&
  Number.isSafeInteger(v.version[2])&&v.version[2]>=0&&!Object.is(v.version[2],-0)&&
  v.isolated===1&&v.no_site===1&&Object.is(v.optimize,0);
}
function preflight(v,rosterPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.preflight_fields),schema:v.schema===CONTRACT.schemas.preflight,
  reported_pass:v.status==="PASS_COMPLETE_FIXED_SOURCE_IDENTITIES",
  roster_identity:keys(v.roster_identity,IDS)&&eq(v.roster_identity,rosterPin),
  runtime_files:v.files===27,runtime_bytes:v.bytes===943017,Python_inventory:v.Python_inventory===12,JavaScript_inventory:Object.is(v.JavaScript_inventory,0),
  actual_Python:actualPython(v.actual_Python),
  no_fixture:v.fixture_executed===false,no_production_entrypoints:v.production_entrypoints_executed===false,
  no_archive_network:v.archive_or_network_accessed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function finite(v,inputPin){
 if(!object(v))return{present:false,pass:false};
 const gates={
  exact_fields:keys(v,CONTRACT.finite_fields),schema:v.schema===CONTRACT.schemas.finite,
  reported_pass:v.status==="PASS",count:v.tests_run===12,names:same(v.expected_methods,CONTRACT.methods),
  input_identity:keys(v.input_identity,IDS)&&eq(v.input_identity,inputPin),
  source_file_count:v.source_files_verified===26,source_bytes:v.full_source_bytes===915698,
  elapsed:elapsed(v.elapsed_seconds),actual_Python:actualPython(v.actual_Python),
  all_bad_counters_positive_zero:["failures","errors","skipped","expected_failures","unexpected_successes"].every(k=>Object.is(v[k],0)),
  no_complete_module_import:Object.is(v.complete_source_module_imports,0),
  selected_pure_definitions:v.selected_pure_definitions_only===true,
  real_fixed_builder_parser:v.real_fixed_builder_parser_used===true,
  no_production_entrypoints:v.production_entrypoints_executed===false,no_HIA_native:v.HIA_or_native_executed===false,
  no_client_import:v.client_modules_imported===false,no_actual_archive_network:v.actual_network_or_archive_accessed===false,
  no_native_numerical:v.native_or_numerical_qualification===false,
  no_performance_or_600_second_completion:v.performance_or_600_second_completion_claimed===false
 };
 return{present:true,...gates,pass:Object.values(gates).every(x=>x===true)};
}
function stepState(job,name){
 const matches=job.steps.filter(x=>x.name===name);
 return{name,count:matches.length,records:matches,completed:matches.length===1&&matches[0].status==="completed",
  success:matches.length===1&&matches[0].conclusion==="success"};
}
const FIXED_INPUT={"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/input-pending-capture.json","blob_sha":"1aeb46eab07300a5535d8b89416094af67a55d8a","bytes":12006,"sha256":"0ad95f3c1cf735745c9094ce60bd16629b03225458a413cbb1876f219d922457"};
const PARENT_READER_SOURCE={"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/finite-readback-v1/read_finite_capture.js","blob_sha":"63899868be3a1b63c9ffe7a7fe91fea032d3442f","bytes":46499,"sha256":"ed30ff1a98550f85509a78c56d1a9c050500e2fe1dfbebdda5325c58edffce1b"};
// One later reviewed literal must bind the actual sealed capture, closure, full storage descriptors and complete closure value.
// No capture or closure identity is known or synthesized in this SOURCE candidate.
const SAVED_CAPTURE_BINDING={"capture":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/capture.json","blob_sha":"d44ffba79688b34375e4dd8f6801f8dbcde76f4b","bytes":2592,"sha256":"71ab6f7197db8c67880085a1796f395c8f7308f7ab22a7af9737a9dd3910eef1"},"closure":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/closure.json","blob_sha":"89910d5ffb86d5605fa5862e7269fb9abb3b23cd","bytes":9270,"sha256":"38b060579c890482acbc3749b26e872c93631473bb19a1370ca992d4419706a3"},"storage":{"intent":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/capture-intent.json","blob_sha":"a05895776e68adeab11f59d1ba5aa5252eb90537","bytes":18871,"sha256":"cf6c43df122f21824376efb01dd24450581bcaae3268b0fc12b827c36c710f38"},"wrapper":{"identity":{"blob_sha":"ebbf7c49009758536507f0be6c3628e643208bf2","bytes":33332,"sha256":"e535d387d558d9a9b6c69226e6c200f2275d22ff7b173f3efc26f90235415c56"},"storage":"whole-file","pin":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/complete-tool-response.json","blob_sha":"ebbf7c49009758536507f0be6c3628e643208bf2","bytes":33332,"sha256":"e535d387d558d9a9b6c69226e6c200f2275d22ff7b173f3efc26f90235415c56"}},"terminal":{"identity":{"blob_sha":"d312b0f6f00a8313498705cee3609095b431bb60","bytes":31591,"sha256":"9c0455ca994fff5e8d7bb0223bc430e42d12bca82b5b9ba50b47568307288ab9"},"storage":"whole-file","pin":{"path":"continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/complete-terminal.txt","blob_sha":"d312b0f6f00a8313498705cee3609095b431bb60","bytes":31591,"sha256":"9c0455ca994fff5e8d7bb0223bc430e42d12bca82b5b9ba50b47568307288ab9"}}},"expected_closure":{
  "schema": "heptatorch.scalar-source.two-function-identity-reuse.root-capture-only-closure.v1",
  "status": "CLOSED_CAPTURE_ONLY_NO_REPLAY",
  "controller_mode": "CAPTURE_ONLY_NO_ENTRY",
  "target": {
    "repository": "TrillionniumFoundation/HeptaTorch",
    "ref": "refs/heads/hia/continuation-20261215",
    "run_id": 51977981635,
    "run_attempt": 1,
    "job_id": 160707657873,
    "head_sha": "28b25ce6f8dbb434f3a368296385c014de7b340a",
    "workflow_path": ".github/workflows/hia-scalar-two-function-identity-finite.yml",
    "job_name": "scalar-identity-finite",
    "workflow_name": "HIA scalar two-function identity finite tests",
    "capture_prefix": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/"
  },
  "reservation": {
    "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/root-durable-once-intent.json",
    "blob_sha": "33e99c81ec551a09054754c84bb5cd867b644bae",
    "bytes": 46224,
    "sha256": "357070e255f911cc4ebb59ea143afe0176a7b9a670e4fbafb358759023169960"
  },
  "reservation_publication": {
    "commit": "1d745b02eb96f14fa7351a97ce4b16e7048b5437",
    "tree": "f40017f28e57a43dbdf7b3e1e4c23cea80d1f345",
    "reservation": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/root-durable-once-intent.json",
      "blob_sha": "33e99c81ec551a09054754c84bb5cd867b644bae",
      "bytes": 46224,
      "sha256": "357070e255f911cc4ebb59ea143afe0176a7b9a670e4fbafb358759023169960"
    },
    "release": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/root-capture-only-release.json",
      "blob_sha": "517d1052bf8ceb48ffddb00d09d8efa7978bafb5",
      "bytes": 13017,
      "sha256": "4ec15915345cda7d735b088ac81e68264dc40ad8f5dc4067e1811cf79a7f24d4"
    },
    "driver": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-bound-source-v1/execute-capture-only-source.js",
      "blob_sha": "1493ce78340c04f971e0674e7cbebc8e89fc12ec",
      "bytes": 24910,
      "sha256": "0dfe5b007601f0e4b23d1c11eb34a82b50dfd8654597ad939e0643e8a6977ab5"
    },
    "config": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-bound-source-v1/fixed-config.json",
      "blob_sha": "d656cf942080c6d99c93ffa6b31fb0b2d0ed1374",
      "bytes": 2556,
      "sha256": "01f315c02f148463b26644510d62d5830741a03c8ffee93fd15f7196b3da783a"
    },
    "root_review": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-bound-source-v1/root-complete-release-binding-review.json",
      "blob_sha": "921f738c0ed00eb18a3a2869e7dff6bf8abdcf36",
      "bytes": 6362,
      "sha256": "d968939bb578ffac24b8dcb93c06277dca5c46fecb0ccd8f2d45cfe71ef73a21"
    },
    "source_lease": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/root-fresh-source-path-lease.json",
      "blob_sha": "f497af45fff42c1c75142834d9cc6e7330255993",
      "bytes": 21374,
      "sha256": "73d02f1b72fb523a1bf540d1a7d333e4b00add33a8178c117c6ebb533169ea5a"
    },
    "postpublication_source_paths_verified": true
  },
  "parent_release": {
    "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-bound-collector-release.json",
    "blob_sha": "e44b7043ff67e6c2f82b698cf50630dce3d414ce",
    "bytes": 17704,
    "sha256": "31f75e5008bf105340a5c7b6805c822862081395119e26804692992a91c9cb42"
  },
  "supersedes_unentered_parent_intent": {
    "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-once-v1/root-durable-once-intent.json",
    "blob_sha": "aaab44f381c4bbd61d67fb0dc9f92e5e13c7055b",
    "bytes": 40620,
    "sha256": "dbc102eecb9914ae187172293d867391d2525f49c5bf6e061b187af540a82a26"
  },
  "release": {
    "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/root-capture-only-release.json",
    "blob_sha": "517d1052bf8ceb48ffddb00d09d8efa7978bafb5",
    "bytes": 13017,
    "sha256": "4ec15915345cda7d735b088ac81e68264dc40ad8f5dc4067e1811cf79a7f24d4"
  },
  "capture_metadata_projection": {
    "schema": "heptatorch.scalar-source.two-function-identity-reuse.capture-only.return-metadata-projection.v1",
    "capture": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/capture.json",
      "blob_sha": "d44ffba79688b34375e4dd8f6801f8dbcde76f4b",
      "bytes": 2592,
      "sha256": "71ab6f7197db8c67880085a1796f395c8f7308f7ab22a7af9737a9dd3910eef1"
    },
    "status": "COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION",
    "terminal_storage_bootstrap": {
      "identity": {
        "blob_sha": "d312b0f6f00a8313498705cee3609095b431bb60",
        "bytes": 31591,
        "sha256": "9c0455ca994fff5e8d7bb0223bc430e42d12bca82b5b9ba50b47568307288ab9"
      },
      "storage": "whole-file",
      "bootstrap": {
        "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/complete-terminal.txt",
        "blob_sha": "d312b0f6f00a8313498705cee3609095b431bb60",
        "bytes": 31591,
        "sha256": "9c0455ca994fff5e8d7bb0223bc430e42d12bca82b5b9ba50b47568307288ab9"
      },
      "physical_parts": 1
    },
    "physical_pin_count": 4,
    "original_failure_step_count": 0,
    "complete_original_capture_return": false,
    "complete_capture_metadata_authority": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/capture/28b25ce6f8dbb434f3a368296385c014de7b340a/160707657873/capture.json",
      "blob_sha": "d44ffba79688b34375e4dd8f6801f8dbcde76f4b",
      "bytes": 2592,
      "sha256": "71ab6f7197db8c67880085a1796f395c8f7308f7ab22a7af9737a9dd3910eef1"
    },
    "qualification_granted": false
  },
  "complete_original_entry_return": false,
  "combined_entry_status": "NOT_CALLED",
  "entry_intent": null,
  "entry_return": null,
  "entry_result": null,
  "original_log_GETs": 1,
  "bound_entry_calls": 0,
  "saver_calls": 0,
  "capture_pin_journal": {
    "prefix": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/journal/capture/",
    "physical_pin_count": 4,
    "durable_journal_count": 4,
    "last": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-capture-only-v1/journal/capture/0003.json",
      "blob_sha": "e091b74bec6911c8a1e9dd26a26213b6bf7522f6",
      "bytes": 2030,
      "sha256": "9cdb051170ef97f53bac3ae28c9208196ea94e964cc56731d171d44484ef0fa4"
    }
  },
  "reader_pin_journal": [],
  "no_cache_IO_stats": {
    "Git_blob_GETs": 4,
    "Git_blob_CREATEs": 4,
    "whole_source_part_reconstructions": 0
  },
  "error": null,
  "read_only_validation": {
    "status": "PENDING_SEPARATE_SOURCE_REVIEW",
    "preserved_contract_source": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/root-bound-collector-release.json",
      "blob_sha": "e44b7043ff67e6c2f82b698cf50630dce3d414ce",
      "bytes": 17704,
      "sha256": "31f75e5008bf105340a5c7b6805c822862081395119e26804692992a91c9cb42"
    },
    "frozen_combined_entry_source": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/read_actual_capture.js",
      "blob_sha": "81adaf5d3f4ec523496d7ed2ac804f861cd11abe",
      "bytes": 5630,
      "sha256": "5fd242e6789b89aefae1903dbbdc480351e317bbb75b0df68c55f2c14994158f"
    },
    "frozen_entry_input": {
      "path": "continuation/main64_scalar_frontend_source_v1/two-function-identity-finite-v1/actual-run51977981635-job160707657873/input-pending-capture.json",
      "blob_sha": "1aeb46eab07300a5535d8b89416094af67a55d8a",
      "bytes": 12006,
      "sha256": "0ad95f3c1cf735745c9094ce60bd16629b03225458a413cbb1876f219d922457"
    },
    "finite_result": null
  },
  "original_evidence_global_cache_bytes": 0,
  "original_lost_return_must_not_be_retried": true,
  "capture_availability_is_not_finite_PASS": true,
  "native_qualification": false,
  "numerical_qualification": false,
  "production_SOURCE_qualification": false,
  "formal_acceptance": "HOLD0/17"
}
};

async function inspectSavedCapture(IO){
 need(SAVED_CAPTURE_BINDING!==null,"UNBOUND saved capture and capture-only closure; no reads allowed before exact root binding and review");
 need(IO&&keys(IO,["read","evidence_cache_policy"])&&typeof IO.read==="function"&&same(IO.evidence_cache_policy,{raw_body_cache_bytes:0,functions_store_evidence_bodies:false}),"read-only facade of whole-verified71a IO; no original endpoint, CREATE, saver, store or target state capability");
 const B=SAVED_CAPTURE_BINDING;
 need(keys(B,["capture","closure","storage","expected_closure"])&&keys(B.storage,["intent","wrapper","terminal"])&&object(B.expected_closure),"one complete fixed saved-capture binding; closure schema and entire value are supplied only from its real sealed SOURCE");
 id(B.capture);id(B.closure);
 const inputPin=FIXED_INPUT,capturePin=B.capture;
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
 need(sp.unsafe_integer_lexemes.length===0&&rrp.unsafe_integer_lexemes.length===0&&A.schema==="heptatorch.scalar-source.two-function-identity-reuse.finite-input.v1"&&X.schema==="heptatorch.scalar-source.two-function-identity-reuse.finite-roster.v1"&&same(A.test,I.finite_tests)&&same(X.test,I.finite_tests)&&same(X.input,I.source_candidate_input)&&same(A.methods,CONTRACT.methods)&&same(X.methods,CONTRACT.methods),"whole fixed twelve-fixture input, roster and method population");
 const declared=[...Object.values(A.sources),A.test,I.source_candidate_input],byPath=new Map();
 for(const pin of declared){id(pin);need(typeof pin.path==="string"&&!byPath.has(pin.path),"twenty-seven unique complete fixed source paths");byPath.set(pin.path,pin);}
 need(Object.keys(A.sources).length===25&&Array.isArray(X.files)&&X.files.length===27&&new Set(X.files.map(p=>p.path)).size===27&&X.files.every(p=>same(p,byPath.get(p.path)))&&X.file_count===27&&X.bytes===943017&&X.python_files===12&&Object.is(X.javascript_files,0)&&X.sources_checked_by_test===26&&X.source_bytes_checked_by_test===915698&&X.files.reduce((n,p)=>n+p.bytes,0)===943017&&X.files.filter(p=>p.path.endsWith(".py")).length===12&&X.files.filter(p=>p.path.endsWith(".js")).length===0,"whole twenty-seven-input runtime union and language inventory; twelve Python files is not a compile-test count");
 need(same(X.argv,["python3.12","-I","-S","-B",I.finite_tests.path,"--repository","$PWD","--input",I.source_candidate_input.path,"--input-sha256",I.source_candidate_input.sha256])&&X.class_name==="ScalarIdentityReuseFixtures"&&X.selected_production_module_count===6&&X.workflow_candidate===null&&X.actual_execution===false&&X.activation_by_root_only===true&&same(X.limits,{finite_seconds:120,finite_cleanup_seconds:10,preflight_seconds:30,preflight_cleanup_seconds:5,job_minutes:6,finite_result_bytes:JSON_LIMIT})&&same(A.limits,{finite_seconds:120,cleanup_seconds:10,job_minutes:6,complete_result_bytes:JSON_LIMIT,maximum_source_file_bytes:1000000}),"fixed actual test argv and original separate preflight/finite timeout contracts");
 need(same(A.execution_scope,{selected_functions_only:true,complete_modules_imported:false,client_modules_imported:false,production_main_run_read:false,HIA_tools:false,native_runtime:false,network_or_archive:false})&&same(X.scope,{full_module_import:false,client_import:false,production_main_run_read:false,native:false,HIA_compiler_or_VM:false,network_or_archive:false,production_physical_read_cache:false})&&Object.values(A.sources).concat([A.test]).reduce((n,p)=>n+p.bytes,0)===915698&&I.source_candidate_input.bytes===27319,"twenty-six reported sources plus separately identified input and SOURCE-only boundaries");
 need(same(I.program,PARENT_READER_SOURCE),"exact original secondary reader SOURCE authority; this inspector does not call it");
 need(B.closure.path.startsWith(actualRoot)&&B.closure.path!==capturePin.path,"separately sealed capture-only closure belongs to this actual target");
 const closureRaw=await whole(IO,B.closure,reads),closureParsed=J.parseBody(closureRaw),closure=closureParsed.value;
 need(closureParsed.unsafe_integer_lexemes.length===0&&same(closure,B.expected_closure),"complete real closure exactly equals the separately reviewed full binding value; no inferred schema, counters or completion");
 for(const [role,pin]of [["fixed_reader_program",I.program],["fixed_saver_program",I.saver],["fixed_capture_helper_source",I.capture_helper_source],["fixed_mandatory_bare_IO",I.mandatory_bare_IO]]){
  await whole(IO,pin,reads);
 }
 const runtimeRaw=new Map();
 for(let ordinal=0;ordinal<X.files.length;ordinal++){
  const pin=X.files[ordinal],body=pin.path===I.source_candidate_input.path?sourceRaw:await whole(IO,pin,reads);
  need(eq(H.identity(body),pin),"whole declared runtime source before source-contract inspection");
  runtimeRaw.set(pin.path,body);
 }
 const pythonRaw=runtimeRaw.get(I.finite_tests.path);
 const pythonNames=[...pythonRaw.matchAll(/^    def (test_[A-Za-z0-9_]+)\(self\):/gm)].map(x=>x[1]);
 need(same(pythonNames,CONTRACT.methods)&&pythonRaw.includes("class ScalarIdentityReuseFixtures(unittest.TestCase):")&&pythonRaw.includes("result.testsRun == 12 and result.wasSuccessful()")&&pythonRaw.includes("and not result.skipped and not result.expectedFailures")&&pythonRaw.includes("and not result.unexpectedSuccesses")&&pythonRaw.includes("return 0 if complete else 1")&&pythonRaw.includes("raise SystemExit(main())")&&pythonRaw.includes(CONTRACT.schemas.finite),"whole actual twelve-method class and failure-preserving exit");
 const workflowRaw=await whole(IO,I.workflow,reads),candidateRaw=await whole(IO,I.workflow_source,reads);
 need(I.workflow.path===T.workflow_path&&eq(I.workflow,I.workflow_source)&&workflowRaw===candidateRaw,"actual canonical workflow is the complete fixed candidate");
 const roster=/^          roster_pin = (.+)$/m.exec(workflowRaw);
 need(roster&&same(J.parseBody(roster[1]).value,I.source_runtime_roster)&&workflowRaw.includes('whole(roster_pin, 65536)')&&workflowRaw.includes('bodies = {p["path"]: whole(p, 1000000) for p in files}')&&workflowRaw.includes(CONTRACT.schemas.preflight)&&workflowRaw.includes("PASS_COMPLETE_FIXED_SOURCE_IDENTITIES"),"complete fixed preflight source checks and exact eleven-field JSON producer");
 need(Object.values(CONTRACT.steps).every(name=>workflowRaw.split("      - name: "+name+"\n").length===2)&&workflowRaw.includes("        id: preflight")&&workflowRaw.includes("--kill-after=5s 30s python3.12 -I -S -B")&&workflowRaw.includes("--kill-after=10s 120s python3.12 -I -S -B")&&workflowRaw.includes("    timeout-minutes: 6")&&workflowRaw.includes(I.finite_tests.path)&&workflowRaw.includes(I.source_candidate_input.sha256)&&!workflowRaw.includes("continue-on-error"),"two exact steps, unchanged preflight30+5/finite120+10/job6min and original nonzero failure propagation");
 const captureRaw=await whole(IO,capturePin,reads),cp=J.parseBody(captureRaw),C=cp.value;
 need(cp.unsafe_integer_lexemes.length===0&&C.schema==="heptatorch.actual-completed-job.capture.v1"&&C.run===T.run_id&&C.job===T.job_id&&C.head===T.head_sha&&C.run_attempt===T.run_attempt&&C.workflow_path===T.workflow_path&&C.job_name===T.job_name&&C.prefix===T.capture_prefix&&C.qualification_claimed===false&&C.log_GET_count===1&&C.maximum_log_GETs===1&&["COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION","TRANSPORT_STOP_NO_QUALIFICATION"].includes(C.status)&&C.intent.path===T.capture_prefix+"capture-intent.json","sole original new capture");
 const intentRaw=await whole(IO,C.intent,reads),ip=J.parseBody(intentRaw),intent=ip.value;
 need(intent.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&intent.repository===T.repository&&["run","job","head","workflow_path","job_name","prefix"].every(k=>same(intent[k],S[k]))&&intent.maximum_log_GETs===1&&intent.qualification_claimed===false&&intent.interrupted_after_intent_requires_transport_stop_without_retry===true,"original capture intent and exact spec");
 const run=intent.run_metadata,job=intent.job_metadata;
 need(run&&job&&run.id===T.run_id&&run.head_sha===T.head_sha&&run.path===T.workflow_path&&run.run_attempt===T.run_attempt&&run.head_branch===T.ref.slice("refs/heads/".length)&&job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.run_attempt===T.run_attempt&&job.name===T.job_name&&run.status==="completed"&&job.status==="completed"&&Array.isArray(job.steps)&&C.observed_run_status===run.status&&C.original_run_conclusion===run.conclusion&&C.original_job_conclusion===job.conclusion&&same(C.original_failure_steps,job.steps.filter(s=>s.conclusion==="failure")),"actual complete job/run metadata and original conclusions, never inferred");
 const wrapperRaw=await carrier(IO,C.wrapper,T.capture_prefix+"complete-tool-response.json",WRAPPER_LIMIT,reads,J),wp=J.parseBody(wrapperRaw),tool=wp.value;
 need(same(C.intent,B.storage.intent)&&same(C.wrapper,B.storage.wrapper)&&same(C.terminal,B.storage.terminal),"exact sealed capture storage descriptors; no substitute terminal, parts or original call");
 let terminalRaw=null,scanResult=null;
 const results=Object.fromEntries(Object.keys(CONTRACT.schemas).map(role=>[role,{count:0,document:null,lines:[]}]));
 const jsonObservations=[],invalidJSONSpans=[],diagnosticSpans=[];
 const stdoutEvidence={required:CONTRACT.stdout_envelope,observed_envelopes:0,decoded_complete_raw:false,
  decoded_identity:null,decoded_JSON_checks:null,unsafe_integer_lexemes:[],errors:[],
  decoded_raw_equals_complete_finite_document:false,original_file_bytes_observed_only_through_envelope:CONTRACT.stdout_envelope};
 if(C.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"){
  need(C.terminal!==null&&tool.isError!==true&&typeof tool.structuredContent?.content==="string","complete original log response");
  terminalRaw=await carrier(IO,C.terminal,T.capture_prefix+"complete-terminal.txt",TERMINAL_LIMIT,reads,J);
  need(tool.structuredContent.content===terminalRaw,"complete original terminal equals sole tool response");
  scanResult=scan(terminalRaw,J);
  for(const role of Object.keys(CONTRACT.schemas))results[role]=unique(scanResult,v=>object(v)&&v.schema===CONTRACT.schemas[role]);
  function originalSpan(first,last){
   const a=scanResult.lines[first],b=scanResult.lines[last];
   return terminalRaw.slice(a.start_utf16,b.end_utf16);
  }
  // Return identities and ranges only. All original bytes stay in the existing sealed terminal.
  for(let n=0;n<scanResult.documents.length;n++){
   const d=scanResult.documents[n],first=scanResult.lines[d.line],logRaw=originalSpan(d.line,d.end_line);
   const semanticRole=Object.keys(CONTRACT.schemas).find(k=>object(d.value)&&d.value.schema===CONTRACT.schemas[k])||"other";
   jsonObservations.push({ordinal:n,semantic_role:semanticRole,line:d.line,end_line:d.end_line,
    byte_offset:first.byte_offset,raw_identity:H.identity(d.raw),original_log_span_identity:H.identity(logRaw),
    physical_JSON_file_observed:false,original_JSON_reencoded:false,value:d.value,unsafe_integer_lexemes:d.unsafe});
  }
  for(let n=0;n<scanResult.errors.length;n++){
   const error=scanResult.errors[n],first=scanResult.lines[error.line],last=error.end_line??error.line;
   invalidJSONSpans.push({ordinal:n,line:error.line,end_line:last,byte_offset:first.byte_offset,
    original_log_span_identity:H.identity(originalSpan(error.line,last)),parse_error:error});
  }
  const minLine=xs=>xs.reduce((a,b)=>Math.min(a,b),Infinity),maxLine=xs=>xs.reduce((a,b)=>Math.max(a,b),-Infinity);
  function span(role,first,last,meaning){
   if(!Number.isInteger(first)||!Number.isInteger(last)||first<0||last<first||last>=scanResult.lines.length)return;
   diagnosticSpans.push({role,start_line:first,end_line:last,byte_offset:scanResult.lines[first].byte_offset,
    original_log_span_identity:H.identity(originalSpan(first,last)),scope:meaning,
    separate_physical_stderr_file_observed:false,separate_physical_stdout_file_observed:false});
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
 const envelopeGates={};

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
 const status=passed?"PASS_COMPLETE_SCALAR_TWO_FUNCTION_TWELVE_FINITE_ONLY":completeNonSuccess?"COMPLETE_CAPTURED_SCALAR_TWO_FUNCTION_TWELVE_CI_NON_SUCCESS":"INCOMPLETE_SCALAR_TWO_FUNCTION_TWELVE_READBACK";
 return {
  schema:CONTRACT.readback_schema+".saved-capture-reference-result.v1",
  status:passed?"PASS_COMPLETE_SCALAR_TWO_FUNCTION_TWELVE_FROM_SEALED_CAPTURE_REFERENCE_ONLY":
   completeNonSuccess?"COMPLETE_SEALED_CAPTURE_REFERENCE_CI_NON_SUCCESS":"INCOMPLETE_SEALED_CAPTURE_REFERENCE",
  original_finite_assessment_status:status,
  target:T,capture_spec:S,input:FIXED_INPUT,parent_reader_source:PARENT_READER_SOURCE,
  capture:capturePin,capture_only_closure:B.closure,closure_exact_full_value_verified:true,
  original_run_status:run.status,original_run_conclusion:run.conclusion,
  original_job_status:job.status,original_job_conclusion:job.conclusion,
  original_failure_steps:C.original_failure_steps,complete_step_metadata:steps,
  source_contract:CONTRACT,source_authorities:{input:I.source_candidate_input,roster:I.source_runtime_roster,
   tests:I.finite_tests,workflow:I.workflow,workflow_source:I.workflow_source,
   initial_metadata_observation:I.root_metadata_observation,activation_release:I.root_activation_release},
  declared_runtime_files:CONTRACT.runtime.files,declared_runtime_bytes:CONTRACT.runtime.bytes,
  reported_source_files:CONTRACT.runtime.result_source_files,reported_source_bytes:CONTRACT.runtime.result_source_bytes,
  separate_input_bytes:CONTRACT.runtime.separate_input_bytes,source_all_full_pins_verified:true,
  preflight_checks:checks.preflight,finite_checks:checks.finite,local_components:localComponents,
  gates,failed_gates:Object.keys(gates).filter(k=>!gates[k]),complete_saved_original_finite_validation:passed,
  original_JSON_documents:jsonObservations,invalid_JSON_log_spans:invalidJSONSpans,original_diagnostic_spans:diagnosticSpans,
  complete_terminal_identity:terminalRaw===null?null:H.identity(terminalRaw),
  complete_wrapper_identity:H.identity(wrapperRaw),capture_status:C.status,diagnostics:diagnostic,
  unsafe_metadata_integer_lexemes:{registration:rp.unsafe_integer_lexemes,capture:cp.unsafe_integer_lexemes,
   intent:ip.unsafe_integer_lexemes,tool_response:wp.unsafe_integer_lexemes,
   root_metadata_observation:op.unsafe_integer_lexemes,root_activation_release:lp.unsafe_integer_lexemes,
   capture_only_closure:closureParsed.unsafe_integer_lexemes},
  complete_source_and_saved_evidence_reads:reads,
  capture_original_log_GET_count:C.log_GET_count,additional_original_log_or_artifact_GETs:0,
  original_reader_called:false,original_saver_called:false,original_entry_called:false,
  original_entry_return_recovered:false,original_SAVE_RECEIPT_recovered:false,original_state_reopened:false,
  raw_bodies_returned:false,raw_bodies_cached:false,read_only_IO:true,
  independent_process_receipt_observed:false,separate_stdout_stderr_files_observed:false,
  no_original_file_identity_inferred_from_plain_JSON_log_slice:true,
  production_SOURCE_result_available:false,cold_build_result_available:false,performance_measured:false,
  native_qualification:false,numerical_qualification:false,qualification_transferred:false,formal_acceptance:"HOLD0/17"
 };
}
return Object.freeze({inspectSavedCapture});
}
