function createOriginalLogsHostControls(identity, utf8, fixtures, receive) {
  "use strict";
  function need(ok, why) { if (!ok) throw new Error(why); }
  const base = fixtures.fixture(), tests = [];
  function copy() { return fixtures.clone(base.args); }
  function add(name, args) { tests.push({name, args}); }
  function log(name, change) {
    add(name, () => { const rows = fixtures.clone(base.rows), args = copy(); change(rows);
      args.log = fixtures.render(rows); return args; });
  }
  function api(name, field, change) {
    add(name, () => { const args = copy(), value = JSON.parse(args[field]); change(value);
      args[field] = fixtures.dump(value); return args; });
  }
  function manifest(name, change) { add(name, () => fixtures.fixture({manifest:change}).args); }
  const first = rows => rows.find(row => row.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  api("receiving-run-queued","runRaw",v=>{v.status="queued";v.conclusion=null;});
  api("receiving-run-failed","runRaw",v=>v.conclusion="failure");
  api("wrong-receiving-head","runRaw",v=>v.head_sha="0".repeat(40));
  api("wrong-receiving-workflow","runRaw",v=>v.path+=".wrong");
  api("wrong-receiving-run","runRaw",v=>v.id++);
  api("wrong-receiving-attempt","runRaw",v=>v.run_attempt++);
  api("wrong-receiving-job","jobsRaw",v=>v.jobs[0].id++);
  api("wrong-receiving-job-head","jobsRaw",v=>v.jobs[0].head_sha="0".repeat(40));
  api("missing-jobs-page","jobsRaw",v=>v.total_count=2);
  api("missing-receiving-step","jobsRaw",v=>v.jobs[0].steps.pop());
  api("capture-step-failed","jobsRaw",v=>v.jobs[0].steps[3].conclusion="failure");
  api("incorrect-retry-outcome","jobsRaw",v=>v.jobs[0].steps[5].conclusion="success");
  add("decimal-receiving-attempt",()=>{const a=copy();a.runRaw=a.runRaw.replace('"run_attempt": 1','"run_attempt": 1.0');return a;});
  add("duplicate-official-JSON-key",()=>{const a=copy();a.runRaw=a.runRaw.replace("{",'{"id":1,');return a;});
  add("official-JSON-after-EOF",()=>{const a=copy();a.jobsRaw+="{}";return a;});
  api("wrong-artifact-digest","artifactsRaw",v=>v.artifacts[0].digest="sha256:"+"0".repeat(64));
  api("wrong-artifact-run","artifactsRaw",v=>v.artifacts[0].workflow_run.id++);
  api("expired-artifact","artifactsRaw",v=>v.artifacts[0].expired=true);
  api("wrong-retry-artifact-name","artifactsRaw",v=>v.artifacts[0].name+="-retry");
  api("incomplete-artifact-page","artifactsRaw",v=>v.total_count=2);
  log("wrong-finalized-artifact",r=>r.at(-1).artifact_id++);
  log("missing-source-control",r=>r.shift());
  log("source-refusal-reclassified",r=>r[0].complete_negative_controls[0].rejected=false);
  log("capture-failure-retained",r=>r.push({status:"FAIL_COMPLETE_ORIGINAL_JOB_LOG_RECEIVER"}));
  log("missing-final-byte-receipt",r=>r.splice(-2,1));
  log("double-counted-log-chunks",r=>r.at(-2).complete_chunks+=r.at(-2).complete_manifest_chunks);
  log("wrong-encoded-census",r=>r[1].complete_encoded_characters++);
  log("wrong-raw-census",r=>r.at(-2).complete_original_log_bytes++);
  log("undeclared-binary-member",r=>first(r).original_member="not-declared.log");
  log("wrong-member-role",r=>first(r).role="complete-original-failed-job-log");
  log("extra-chunk-field",r=>first(r).extra=1);
  log("missing-roundtrip-field",r=>delete first(r).complete_zlib_EOF_and_byte_roundtrip);
  log("false-original-roundtrip",r=>first(r).complete_zlib_EOF_and_byte_roundtrip=false);
  log("wrong-chunk-text-SHA",r=>first(r).chunk_text_sha256="0".repeat(64));
  log("wrong-chunk-offset",r=>first(r).text_offset++);
  log("wrong-chunk-index",r=>first(r).chunk_index++);
  log("wrong-chunk-count",r=>first(r).chunk_count++);
  log("missing-whole-chunk",r=>r.splice(2,1));
  log("duplicate-whole-chunk",r=>r.splice(2,0,fixtures.clone(r[2])));
  log("wrong-member-order",r=>{const at=r.findIndex(x=>x.original_member==="native16/original-job.log");[r[2],r[at]]=[r[at],r[2]];});
  log("bad-binary-status-not-filtered",r=>first(r).status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK_BAD");
  log("wrong-compressed-identity",r=>first(r).compressed_identity.sha256="0".repeat(64));
  log("wrong-raw-identity",r=>first(r).complete_identity.sha256="0".repeat(64));
  add("hidden-JSON-leading-space",()=>{const a=copy();a.log=a.log.replace("Z {","Z  {");return a;});
  add("duplicate-chunk-JSON-key",()=>{const a=copy();a.log=a.log.replace('"chunk_index":0','"chunk_index":0,"chunk_index":0');return a;});
  manifest("original-failure-reclassified",v=>v.complete_original_targets[0].complete_original_run.conclusion="success");
  manifest("wrong-original-run",v=>v.complete_original_targets[0].complete_original_run.id++);
  manifest("missing-original-job-step",v=>v.complete_original_targets[0].complete_original_job.steps.pop());
  manifest("original-step13-reclassified",v=>v.complete_original_targets[0].complete_original_job.steps[12].conclusion="success");
  manifest("wrong-fixed-original-target",v=>v.complete_original_targets[0].target.job++);
  manifest("missing-after-metadata-identity",v=>delete v.complete_original_targets[0].complete_metadata_files["native16/job.after.json"]);
  manifest("false-before-after-predicate",v=>v.complete_original_targets[0].exact_failed_source_bound_before_and_after_whole_log=false);
  manifest("wrong-fixed-source",v=>v.complete_current_sources[Object.keys(v.complete_current_sources)[0]].sha256="0".repeat(64));
  manifest("missing-source-stat",v=>delete v.complete_current_source_physical_readback[Object.keys(v.complete_current_sources)[0]].st_ino);
  manifest("source-is-symlink",v=>v.complete_current_source_physical_readback[Object.keys(v.complete_current_sources)[0]].st_mode="41471");
  manifest("wrong-source-size",v=>v.complete_current_source_physical_readback[Object.keys(v.complete_current_sources)[0]].st_size="0");
  manifest("rounded-stat-number",v=>v.complete_current_source_physical_readback[Object.keys(v.complete_current_sources)[0]].st_ino=18446744073709551615);
  manifest("wrong-original-HTTP-source",v=>v.complete_original_targets[0].complete_log_HTTP_readback.original_api+=".wrong");
  manifest("false-original-HTTP-EOF",v=>v.complete_original_targets[0].complete_log_HTTP_readback.complete_EOF=false);
  manifest("wrong-original-HTTP-wire-extent",v=>v.complete_original_targets[0].complete_log_HTTP_readback.declared_bytes++);
  manifest("unsafe-redirect-host",v=>v.complete_original_targets[0].complete_log_HTTP_readback.redirect_hosts=["evil.example"]);
  manifest("extra-manifest-field",v=>v.extra=false);
  add("duplicate-manifest-key",()=>fixtures.fixture({manifestRaw:r=>r.replace("{",'{"schema":"bad",')}).args);
  add("decimal-original-attempt",()=>fixtures.fixture({
    manifest:v=>v.complete_original_targets[0].complete_original_job.run_attempt="__decimal__",
    manifestRaw:r=>r.replace('"__decimal__"',"1.0")}).args);
  add("nonfinite-metadata-number",()=>fixtures.fixture({
    manifest:v=>v.complete_original_targets[0].complete_original_run.extra="__nonfinite__",
    manifestRaw:r=>r.replace('"__nonfinite__"',"1e999")}).args);
  const transforms=[
    ["zlib-Adler32",b=>{const x=b.slice();x[x.length-1]^=1;return x;}],
    ["truncated-zlib",b=>b.slice(0,-1)],
    ["trailing-zlib-byte",b=>{const x=new Uint8Array(b.length+1);x.set(b);return x;}]
  ];
  for(const[name,change]of transforms)add(name,()=>fixtures.fixture({compressed:(member,b)=>
    member==="native16/original-job.log"?change(b):b}).args);
  add("invalid-original-log-UTF8",()=>fixtures.fixture({logs:[Uint8Array.from([0xc0,0x80]),utf8.encode("ok\n")]}).args);
  add("combined-encoded-cap",()=>fixtures.fixture({logs:[new Uint8Array(1600000),utf8.encode("ok\n")]}).args);
  function positive() {
    const actual=receive(base.args);
    need(actual.proof.status==="PASS_COMPLETE_ORIGINAL_JOB_LOG_HOST_BYTES","complete synthetic positive envelope");
    need(actual.manifest.raw===base.manifestRaw && actual.logs.length===2,"all complete members preserved");
    for(let i=0;i<2;i++)need(actual.logs[i].raw===base.logTexts[i]
      && JSON.stringify(actual.logs[i].identity)===JSON.stringify(base.logIdentities[i]),"complete original UTF8 bytes unchanged");
    need(actual.manifest.value.complete_original_targets[0].complete_original_run.preserved_unsafe.exact_integer
      ==="18446744073709551615","all unsafe integer lexemes retained");
    need(actual.proof.after_metadata_raw_bytes_received===false
      &&actual.proof.complete_metadata_scope.before_metadata_original_JSON_bytes_received===false
      &&actual.proof.uploaded_ZIP_bytes_received===false,"unreceived original file bytes not claimed");
    const retry=fixtures.clone(base);retry.job.steps[4].conclusion="failure";retry.job.steps[5].conclusion="success";
    retry.artifact.name+="-retry";retry.args.jobsRaw=fixtures.dump({total_count:1,jobs:[retry.job]});
    retry.args.artifactsRaw=fixtures.dump({total_count:1,artifacts:[retry.artifact]});
    const again=receive(retry.args);
    need(again.proof.complete_artifact_binding.complete_official_artifact.name.endsWith("-retry"),"synthetic complete retry");
    return {synthetic_positive_envelopes:2,complete_baseline_log:identity(utf8.encode(base.args.log)),
      complete_baseline_manifest:identity(utf8.encode(base.manifestRaw)),complete_members:actual.proof.complete_members,
      before_after_unreceived_byte_boundary_preserved:true,unsafe_integer_lexemes_preserved:true};
  }
  function evaluate(index) {
    const t=tests[index];need(t,"exact finite source-control index");
    const args=t.args(); // Fixture construction is outside the rejection catch.
    let failure=null;try{receive(args);}catch(error){failure={type:error.name,message:String(error.message)};}
    need(failure,"accepted malformed synthetic envelope "+t.name);
    return {index,name:t.name,rejected:true,error:failure};
  }
  function unicode() {
    const values=[
      ["",[]],["\0",[0]],["\u007f",[127]],["\u0080",[194,128]],["\u07ff",[223,191]],
      ["\u0800",[224,160,128]],["\ud7ff",[237,159,191]],["\ue000",[238,128,128]],["\uffff",[239,191,191]],
      ["\ud800\udc00",[240,144,128,128]],["\udbff\udfff",[244,143,191,191]],["\uFEFF",[239,187,191]],
      ["中文🙂",[228,184,173,230,150,135,240,159,153,130]]
    ],positive=[];
    for(const[text,bytes]of values){const encoded=utf8.encode(text);
      need(JSON.stringify([...encoded])===JSON.stringify(bytes)&&utf8.decode(Uint8Array.from(bytes))===text,
        "strict UTF8 known byte vector");positive.push({bytes,identity:identity(encoded),utf16_code_units:text.length});}
    const boundary="a".repeat(16383)+"🙂汉";
    need(utf8.decode(utf8.encode(boundary))===boundary,"complete UTF8 output chunk boundary");
    positive.push({identity:identity(utf8.encode(boundary)),utf16_code_units:boundary.length});
    const invalid=[[128],[192,128],[193,191],[224,128,128],[237,160,128],[237,191,191],
      [240,128,128,128],[244,144,128,128],[245,128,128,128],[255],[194],[226,130],[240,159,153],
      [194,32],[226,32,172],[240,159,32,130]],negative=[];
    for(const bytes of invalid){let error=null;try{utf8.decode(Uint8Array.from(bytes));}catch(e){error=e.message;}
      need(error,"invalid UTF8 accepted");negative.push({bytes,error});}
    for(const text of ["\ud800","\udc00","\ud800x","x\udfff"]){let error=null;
      try{utf8.encode(text);}catch(e){error=e.message;}need(error,"unpaired UTF16 accepted");
      negative.push({utf16:Array.from({length:text.length},(_,i)=>text.charCodeAt(i)),error});}
    return {positive,negative};
  }
  function all(onProgress=()=>{}) {
    const baseProof=positive(),negative=[];
    for(let i=0;i<tests.length;i++){negative.push(evaluate(i));onProgress(negative.at(-1));}
    return {schema:"heptatorch.complete-original-job-logs-host.source-controls.v1",
      status:"PASS_FINITE_SYNTHETIC_HOST_SOURCE_CONTROLS",synthetic:baseProof,
      malformed_envelope_count:negative.length,malformed_envelopes:negative,UTF8:unicode(),
      integer_decimal_types_distinguished:true,actual_original_log_bytes_received:false,
      actual_receiving_job_executed_by_controls:false,native_or_Torch_executed:false,
      application_qualified:false,full_PyTorch_rewrite_complete:false};
  }
  return Object.freeze({names:tests.map(t=>t.name),positive,evaluate,unicode,all});
}
