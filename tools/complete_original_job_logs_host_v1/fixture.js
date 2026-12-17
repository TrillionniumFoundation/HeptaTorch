function createOriginalLogsSyntheticFixture(identity, utf8, hostRaw, captureRaw) {
  "use strict";
  const h = JSON.parse(hostRaw), c = JSON.parse(captureRaw);
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  function dump(value) {
    function visit(v) {
      if (v === null || typeof v === "number" || typeof v === "boolean") return JSON.stringify(v);
      if (typeof v === "string") return JSON.stringify(v).replace(/[^\x00-\x7f]/g,
        c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
      if (Array.isArray(v)) return "[" + v.map(visit).join(", ") + "]";
      return "{" + Object.keys(v).sort().map(k => visit(k) + ": " + visit(v[k])).join(", ") + "}";
    }
    return (visit(value) + "\n").replace(/"__unsafe18446744073709551615__"/g, "18446744073709551615");
  }
  function b64(bytes) {
    const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const parts = [];
    for (let at = 0; at < bytes.length; at += 12288) {
      let s = "";
      for (let i = at; i < Math.min(at + 12288, bytes.length); i += 3) {
        const a = bytes[i], b = bytes[i + 1] || 0, c = bytes[i + 2] || 0;
        s += alphabet[a >> 2] + alphabet[((a & 3) << 4) | (b >> 4)]
          + (i + 1 < bytes.length ? alphabet[((b & 15) << 2) | (c >> 6)] : "=")
          + (i + 2 < bytes.length ? alphabet[c & 63] : "=");
      }
      parts.push(s);
    }
    return parts.join("");
  }
  function zlib(bytes) {
    const count = Math.max(1, Math.ceil(bytes.length / 65535));
    const out = new Uint8Array(6 + count * 5 + bytes.length);
    out.set([120,1]); let p = 2, offset = 0;
    for (let i = 0; i < count; i++) {
      const n = Math.min(65535, bytes.length - offset);
      out[p++] = i === count - 1 ? 1 : 0;
      out[p++] = n & 255; out[p++] = n >> 8;
      out[p++] = (n ^ 65535) & 255; out[p++] = (n ^ 65535) >> 8;
      out.set(bytes.subarray(offset, offset + n), p); p += n; offset += n;
    }
    let a = 1, b = 0; for (const v of bytes) { a = (a + v) % 65521; b = (b + a) % 65521; }
    out[p++] = b >> 8; out[p++] = b & 255; out[p++] = a >> 8; out[p++] = a & 255;
    if (p !== out.length) throw Error("synthetic whole zlib extent");
    return out;
  }
  function stream(member, raw, role, change) {
    let compressed = zlib(raw); if (change) compressed = change(member, compressed);
    const text = b64(compressed), rows = [], rawFact = identity(raw), compressedFact = identity(compressed);
    for (let offset = 0; offset < text.length; offset += 16384) {
      const encoded = text.slice(offset, offset + 16384);
      rows.push({status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,
        complete_identity:rawFact,compressed_identity:compressedFact,encoding:"base64-zlib",
        chunk_index:rows.length,chunk_count:Math.ceil(text.length/16384),text_offset:offset,
        chunk_text_sha256:identity(encoded).sha256,complete_zlib_EOF_and_byte_roundtrip:true,encoded});
    }
    return {rows,compressed:compressedFact,characters:text.length};
  }
  function http(raw, api, redirect) {
    return {complete_EOF:true,declared_bytes:raw.length,content_encoding:"identity",
      complete_HTTP_wire:identity(raw),complete_decoded_body:identity(raw),
      complete_decoding_and_checksum_verified:true,original_api:api,
      redirect_hosts:redirect?["productionresultssa1.blob.core.windows.net"]:[],
      authorization_sent_only_to_api_github_com:true,signed_redirect_URL_or_token_saved:false};
  }
  function render(rows) {
    return "\uFEFF" + rows.map(x => "2026-12-17T20:03:15.1234567Z " + JSON.stringify(x)).join("\n") + "\n";
  }
  function fixture(options = {}) {
    const r = h.receiving;
    const run = {id:r.run,run_attempt:r.attempt,head_sha:r.head,path:r.workflow,workflow_id:r.workflow_id,
      head_branch:r.branch,event:r.event,repository:{full_name:h.repository},status:"completed",conclusion:"success",
      synthetic_source_control:true};
    const job = {id:r.job,run_id:r.run,run_attempt:r.attempt,head_sha:r.head,head_branch:r.branch,
      name:r.job_name,status:"completed",conclusion:"success",synthetic_source_control:true,
      steps:["Set up job",...r.workflow_steps,r.checkout_post,"Complete job"].map((name,i) =>
        ({name,number:i+1,status:"completed",conclusion:i===5?"skipped":"success"}))};
    const artifact = {id:17000000001,name:r.artifact_prefix+r.run+"-"+r.attempt,
      size_in_bytes:123456,expired:false,digest:"sha256:"+"a".repeat(64),
      workflow_run:{id:r.run,head_sha:r.head},synthetic_source_control:true};
    const physical = {};
    for (const [path,fact] of Object.entries(h.complete_capture_source_pins))
      physical[path]={st_dev:"2049",st_ino:"18446744073709551615",st_mode:"33188",
        st_size:String(fact.bytes),st_mtime_ns:"18446744073709551615",st_ctime_ns:"18446744073709551614",st_nlink:"1"};
    const manifest={schema:"heptatorch.complete-original-failed-job-logs.manifest.v1",
      source_contract:h.capture_contract.identity,complete_current_sources:clone(h.complete_capture_source_pins),
      complete_current_source_physical_readback:physical,complete_original_targets:[],
      complete_original_log_bytes:0,complete_original_log_encoded_characters:0,native_or_Torch_executed:false,
      original_workflows_reexecuted:false,original_failures_reclassified:false,application_qualified:false,
      full_PyTorch_rewrite_complete:false};
    const logs=options.logs || [utf8.encode(("native16 错误 🙂\0\uFEFF\n").repeat(600)),
      utf8.encode(("native8 é\uDBFF\uDFFF\n").repeat(400))];
    const streams=[];
    for(let i=0;i<2;i++){
      const t=c.targets[i],originalRun={id:t.run,run_attempt:t.attempt,head_sha:t.head,path:t.workflow,
        status:"completed",conclusion:"failure",repository:{full_name:c.repository},
        preserved_unsafe:"__unsafe18446744073709551615__"},originalJob=clone(t.expected_job);
      const rb=utf8.encode(dump(originalRun)),jb=utf8.encode(dump(originalJob)),prefix="https://api.github.com/repos/"+c.repository;
      const files={};files[t.name+"/run.before.json"]=identity(rb);files[t.name+"/job.before.json"]=identity(jb);
      files[t.name+"/run.after.json"]=identity(utf8.encode(dump(originalRun)+"\n"));
      files[t.name+"/job.after.json"]=identity(utf8.encode(dump(originalJob)+"\n"));
      const member=t.name+"/original-job.log",s=stream(member,logs[i],"complete-original-failed-job-log",options.compressed);
      streams.push(s);manifest.complete_original_targets.push({target:clone(t),complete_original_run:originalRun,
        complete_original_job:originalJob,complete_metadata_files:files,original_log_member:member,
        original_log:identity(logs[i]),compressed_log:s.compressed,original_chunks:s.rows.length,encoded_characters:s.characters,
        complete_log_HTTP_readback:http(logs[i],prefix+"/actions/jobs/"+t.job+"/logs",true),
        complete_run_HTTP_readback:http(rb,prefix+"/actions/runs/"+t.run+"/attempts/"+t.attempt,false),
        complete_job_HTTP_readback:http(jb,prefix+"/actions/jobs/"+t.job,false),
        exact_failed_source_bound_before_and_after_whole_log:true});
      manifest.complete_original_log_bytes+=logs[i].length;manifest.complete_original_log_encoded_characters+=s.characters;
    }
    if(options.manifest)options.manifest(manifest);
    let mr=dump(manifest);if(options.manifestRaw)mr=options.manifestRaw(mr);
    const mb=utf8.encode(mr),m=stream("complete-original-logs.json",mb,"complete-original-failed-job-log-manifest",options.compressed);
    const characters=m.characters+streams[0].characters+streams[1].characters;
    const rows=[clone(h.complete_source_gate_record),{status:"COMPLETE_ORIGINAL_FAILED_JOB_LOG_CENSUS",
      manifest_identity:identity(mb),original_logs:2,complete_original_log_bytes:logs[0].length+logs[1].length,
      complete_original_log_encoded_characters:streams[0].characters+streams[1].characters,
      complete_manifest_encoded_characters:m.characters,complete_encoded_characters:characters,
      all_original_logs_saved_complete:true,original_failures_reclassified:false},
      ...m.rows,...streams[0].rows,...streams[1].rows,
      {status:"PASS_COMPLETE_ORIGINAL_FAILED_JOB_LOG_BYTES",complete_manifest:identity(mb),original_logs:2,
        complete_original_log_bytes:logs[0].length+logs[1].length,complete_chunks:streams[0].rows.length+streams[1].rows.length,
        complete_manifest_chunks:m.rows.length,complete_encoded_characters:characters,native_or_Torch_executed:false,
        original_workflows_reexecuted:false,original_failures_reclassified:false,application_qualified:false},
      {status:"COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED",artifact_id:artifact.id,sha256:artifact.digest.slice(7),
        original_failure_reclassified:false}];
    return {args:{captureContractRaw:captureRaw,log:render(rows),runRaw:dump(run),
      jobsRaw:dump({total_count:1,jobs:[job]}),artifactsRaw:dump({total_count:1,artifacts:[artifact]})},
      rows,manifest,manifestRaw:mr,logIdentities:logs.map(identity),
      logTexts:options.logs?null:logs.map(bytes=>utf8.decode(bytes)),run,job,artifact};
  }
  return Object.freeze({fixture,dump,render,zlib,b64,clone});
}
