function createCompleteOriginalLogPartsJoin(identity, parseJSON, utf8, transport, contractRaw) {
  "use strict";
  const MiB=1048576;
  const SOURCE_CONTRACT={"bytes":24652,"sha256":"3f00255bfd437e84e844debb3ed80bb4ee38c788c170f08c9ecd30123d80eee8"};
  function need(value, message) {
    if (!value) throw new Error(message);
  }
  function integer(value, minimum, maximum, label) {
    need(Number.isSafeInteger(value) && value >= minimum && value <= maximum, label);
    return value;
  }
  function fact(value, maximum = 64 * MiB) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join(",") === "bytes,sha256", "exact byte identity fields");
    integer(value.bytes, 0, maximum, "bounded exact byte count");
    need(typeof value.sha256 === "string" && /^[0-9a-f]{64}$/.test(value.sha256),
      "complete lowercase SHA256");
    return value;
  }
  function same(left, right, label) {
    fact(left, 8192 * MiB);
    fact(right, 8192 * MiB);
    need(left.bytes === right.bytes && left.sha256 === right.sha256, label);
  }
  function relative(path) {
    need(typeof path === "string" && path.length > 0 && !path.startsWith("/")
      && !path.includes("\\") && !path.includes("\0")
      && path.split("/").every(part => part !== "" && part !== "." && part !== ".."),
      "exact ordinary relative complete payload path");
    return path;
  }
  function equal(left,right) {
    if(left===right)return true;
    if(left===null||right===null||typeof left!=="object"||typeof right!=="object"
      ||Array.isArray(left)!==Array.isArray(right))return false;
    const a=Object.keys(left).sort(),b=Object.keys(right).sort();
    return a.length===b.length&&a.every((key,index)=>key===b[index]&&equal(left[key],right[key]));
  }
  function keys(value, names, label) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join(",") === names.slice().sort().join(","), label);
  }
  function freeze(value) {
    if (value && typeof value === "object" && !Object.isFrozen(value)) {
      for (const item of Object.values(value)) freeze(item);
      Object.freeze(value);
    }
    return value;
  }
  function completeJSON(raw, label, maximum = 32 * MiB) {
    need(typeof raw === "string" && utf8 && typeof utf8.encode === "function"
      && typeof utf8.decode === "function", "whole Unicode text and strict UTF-8 implementation");
    const bytes = utf8.encode(raw);
    need(bytes.length <= maximum, label + " complete byte bound");
    const result = parseJSON(raw);
    need(result && result.stats.complete_parse && result.stats.duplicate_keys_rejected
      && result.stats.exact_nonfinite_number_tokens === 0, label + " strict complete finite JSON");
    return result;
  }
  function jobCore(job) {
    need(job && Array.isArray(job.steps), "entire original job steps");
    const out = {};
    for (const key of ["id", "run_id", "run_attempt", "head_sha", "name", "status", "conclusion"])
      out[key] = job[key];
    out.steps = job.steps.map(step => {
      const row = {};
      for (const key of ["number", "name", "status", "conclusion"]) row[key] = step[key];
      return row;
    });
    return out;
  }
  function originalMetadata(run, job, target) {
    need(run && typeof run === "object" && job && typeof job === "object",
      "complete embedded original before run and job objects");
    integer(run.id, 1, Number.MAX_SAFE_INTEGER, "exact original run integer");
    integer(run.run_attempt, 1, Number.MAX_SAFE_INTEGER, "exact original attempt integer");
    need(run.id === target.run && run.run_attempt === target.attempt
      && run.head_sha === target.head && run.path === target.workflow
      && run.status === target.expected_run_status && run.conclusion === target.expected_run_conclusion
      && run.repository && run.repository.full_name === config.repository,
      "entire immutable failed original run binding");
    need(equal(jobCore(job), target.expected_job),
      "every original job identity, integer type and full step outcome remains exact");
    need(equal(job.steps.filter(step => step.conclusion === "failure").map(step => step.number),
      target.actual_failed_step_numbers), "all original failure step numbers remain unchanged");
  }
  function physicalSources(value) {
    keys(value.complete_current_sources, Object.keys(config.complete_capture_source_pins),
      "entire six-source producer identity map");
    keys(value.complete_current_source_physical_readback, Object.keys(config.complete_capture_source_pins),
      "all six complete source physical records");
    const names = ["st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"];
    for (const [path, expected] of Object.entries(config.complete_capture_source_pins)) {
      same(value.complete_current_sources[path], expected, "complete fixed producer source " + path);
      const row = value.complete_current_source_physical_readback[path];
      keys(row, names, "exact seven recorded source stat fields");
      for (const field of names)
        need(typeof row[field] === "string" && /^(?:0|[1-9][0-9]*)$/.test(row[field]),
          "lossless canonical decimal original stat field");
      need(BigInt(row.st_size) === BigInt(expected.bytes) && (BigInt(row.st_mode) & 61440n) === 32768n
        && BigInt(row.st_nlink) >= 1n, "complete ordinary source file byte count and mode");
    }
  }
  function http(proof, expected, api, maximum, redirects) {
    keys(proof, ["complete_EOF", "declared_bytes", "content_encoding", "complete_HTTP_wire",
      "complete_decoded_body", "complete_decoding_and_checksum_verified", "original_api",
      "redirect_hosts", "authorization_sent_only_to_api_github_com", "signed_redirect_URL_or_token_saved"],
      "all exact original HTTP readback receipt fields");
    fact(expected, maximum);
    fact(proof.complete_HTTP_wire, maximum);
    same(proof.complete_decoded_body, expected, "original HTTP decoded-body identity bound to complete member/metadata");
    need(proof.complete_EOF === true && proof.complete_decoding_and_checksum_verified === true
      && proof.original_api === api && proof.authorization_sent_only_to_api_github_com === true
      && proof.signed_redirect_URL_or_token_saved === false
      && ["identity", "gzip", "deflate"].includes(proof.content_encoding),
      "exact original HTTP EOF, encoding, source and token-scope predicates");
    if (proof.declared_bytes !== null)
      need(Number.isSafeInteger(proof.declared_bytes) && proof.declared_bytes === proof.complete_HTTP_wire.bytes,
        "entire original declared HTTP wire extent");
    if (proof.content_encoding === "identity")
      same(proof.complete_HTTP_wire, expected, "unencoded original HTTP wire identity");
    need(Array.isArray(proof.redirect_hosts) && proof.redirect_hosts.length <= 5,
      "complete bounded original redirect host list");
    for (const host of proof.redirect_hosts)
      need(typeof host === "string" && (host === "api.github.com" || host === "github.com"
        || host.endsWith(".actions.githubusercontent.com") || host.endsWith(".blob.core.windows.net")
        || host.endsWith(".githubusercontent.com")), "original approved HTTPS redirect hostname");
    need(redirects || proof.redirect_hosts.length === 0, "original metadata API does not follow redirects");
  }

  same(identity(contractRaw),SOURCE_CONTRACT,"entire fixed original-log parts source contract");
  const c=freeze(completeJSON(contractRaw,"whole parts contract").value);
  need(c.schema==="heptatorch.complete-original-job-logs.parts-contract.v1"
    &&c.repository==="TrillionniumFoundation/HeptaTorch","one declared complete original-log capture");
  const original=c.original_capture_contract_data;
  const config=freeze({repository:c.repository,
    capture_contract:{identity:{bytes:c.original_capture_contract.bytes,sha256:c.original_capture_contract.sha256}},
    complete_capture_source_pins:c.complete_capture_source_pins,
    recorded_failed_encoded_characters:c.original_encoded_characters});
  function manifest(value, c) {
    keys(value, ["schema", "source_contract", "complete_current_sources", "complete_current_source_physical_readback",
      "complete_original_targets", "complete_original_log_bytes", "complete_original_log_encoded_characters",
      "native_or_Torch_executed", "original_workflows_reexecuted", "original_failures_reclassified",
      "application_qualified", "full_PyTorch_rewrite_complete"], "all complete original manifest fields");
    need(value.schema === "heptatorch.complete-original-failed-job-logs.manifest.v1",
      "fixed complete original-log manifest schema");
    same(value.source_contract, config.capture_contract.identity, "manifest fixed source contract");
    for (const name of ["native_or_Torch_executed", "original_workflows_reexecuted",
      "original_failures_reclassified", "application_qualified", "full_PyTorch_rewrite_complete"])
      need(value[name] === false, "unchanged original receipt scope " + name);
    physicalSources(value);
    need(Array.isArray(value.complete_original_targets) && value.complete_original_targets.length === 2,
      "both original failed job logs and all their complete metadata records");
    let rawBytes = 0, encodedCharacters = 0;
    for (let index = 0; index < 2; index++) {
      const row = value.complete_original_targets[index], target = c.targets[index];
      keys(row, ["target", "complete_original_run", "complete_original_job", "complete_metadata_files",
        "original_log_member", "original_log", "compressed_log", "original_chunks", "encoded_characters",
        "complete_log_HTTP_readback", "complete_run_HTTP_readback", "complete_job_HTTP_readback",
        "exact_failed_source_bound_before_and_after_whole_log"], "all original target receipt fields");
      need(equal(row.target, target) && row.original_log_member === target.name + "/original-job.log"
        && row.exact_failed_source_bound_before_and_after_whole_log === true,
        "entire fixed target, original member and producer before/after comparison claim");
      originalMetadata(row.complete_original_run, row.complete_original_job, target);
      const names = ["run.before.json", "job.before.json", "run.after.json", "job.after.json"]
        .map(name => target.name + "/" + name);
      keys(row.complete_metadata_files, names, "all original before/after metadata identity records");
      for (const name of names) {
        fact(row.complete_metadata_files[name], c.maximum_metadata_bytes);
        need(row.complete_metadata_files[name].bytes > 0, "nonempty entire original metadata file");
      }
      fact(row.original_log, c.maximum_log_bytes);
      need(row.original_log.bytes > 0, "entire nonempty original failed-job log");
      fact(row.compressed_log, config.recorded_failed_encoded_characters);
      integer(row.original_chunks, 1, Math.ceil(config.recorded_failed_encoded_characters / 16384), "complete recorded original failed log chunk count");
      integer(row.encoded_characters, 4, config.recorded_failed_encoded_characters,
        "complete original log encoded byte extent");
      need(row.encoded_characters === 4 * Math.ceil(row.compressed_log.bytes / 3)
        && row.original_chunks === Math.ceil(row.encoded_characters / 16384),
        "exact full original compressed log and 16384-character chunk census");
      const prefix = "https://api.github.com/repos/" + c.repository;
      http(row.complete_log_HTTP_readback, row.original_log,
        prefix + "/actions/jobs/" + target.job + "/logs", c.maximum_log_bytes, true);
      http(row.complete_run_HTTP_readback, row.complete_metadata_files[target.name + "/run.before.json"],
        prefix + "/actions/runs/" + target.run + "/attempts/" + target.attempt, c.maximum_metadata_bytes, false);
      http(row.complete_job_HTTP_readback, row.complete_metadata_files[target.name + "/job.before.json"],
        prefix + "/actions/jobs/" + target.job, c.maximum_metadata_bytes, false);
      rawBytes += row.original_log.bytes;
      encodedCharacters += row.encoded_characters;
    }
    need(rawBytes <= c.maximum_combined_log_bytes && rawBytes === value.complete_original_log_bytes
      && encodedCharacters === value.complete_original_log_encoded_characters,
      "entire combined original log byte/encoded census");
    return {rawBytes, encodedCharacters};
  }
  function completeMembers(members, whole) {
    keys(members, c.original_members, "all and only seventeen complete original artifact files");
    const originalManifest=members[c.original_manifest.path];
    same(originalManifest.identity,{bytes:c.original_manifest.bytes,sha256:c.original_manifest.sha256},
      "exact entire captured58737-byte original manifest");
    const value=completeJSON(originalManifest.raw,"entire original capture manifest").value;
    const totals=manifest(value,original);
    need(totals.rawBytes===c.original_log_bytes&&totals.encodedCharacters===c.original_log_encoded_characters
      &&totals.encodedCharacters+c.original_manifest_encoded_characters===c.original_encoded_characters
      &&c.original_encoded_characters>original.maximum_encoded_stdout_characters,
      "both original logs and the actual unchanged stdout-bound failure are accounted for");
    const sources={},metadata={},logs={};
    for(const [path,expected]of Object.entries(c.complete_capture_source_pins)){
      const member=members["complete-current-sources/"+path];
      same(member.identity,expected,"every complete original current-source snapshot");
      sources[path]={raw:member.raw,identity:member.identity,
        physical_readback:value.complete_current_source_physical_readback[path]};
    }
    const capturedContract=sources[c.original_capture_contract.path];
    same(capturedContract.identity,config.capture_contract.identity,"whole original captured contract");
    need(equal(completeJSON(capturedContract.raw,"captured original contract").value,original),
      "captured original contract equals the entire frozen original contract object");
    const derivedScope=whole.value.whole_original_failure_scope;
    for(let index=0;index<original.targets.length;index++){
      const target=original.targets[index],row=value.complete_original_targets[index],name=target.name,values={},rawFiles={};
      for(const suffix of ["run.before.json","job.before.json","run.after.json","job.after.json"]){
        const path=name+"/"+suffix,member=members[path];
        same(member.identity,row.complete_metadata_files[path],"whole raw original before/after API bytes");
        values[suffix]=completeJSON(member.raw,"whole original "+path,original.maximum_metadata_bytes).value;
        rawFiles[suffix]={raw:member.raw,identity:member.identity,value:values[suffix]};
      }
      originalMetadata(values["run.before.json"],values["job.before.json"],target);
      originalMetadata(values["run.after.json"],values["job.after.json"],target);
      need(equal(values["run.before.json"],row.complete_original_run)
        &&equal(values["job.before.json"],row.complete_original_job),
        "whole raw original before API objects equal the entire producer manifest objects");
      const received=members[name+"/original-job.log"];
      same(received.identity,row.original_log,"every original raw failed-job log byte");
      const expectedScope={complete_before_run:values["run.before.json"],complete_before_job:values["job.before.json"],
        complete_after_run:values["run.after.json"],complete_after_job:values["job.after.json"],
        complete_raw_metadata_identities:row.complete_metadata_files,complete_raw_log:received.identity};
      need(equal(derivedScope.complete_original_metadata[name],expectedScope),
        "transport scope retains the complete actual metadata objects without projection");
      metadata[name]={files:rawFiles,target};
      logs[name]={raw:received.raw,identity:received.identity,original_run:target.run,original_job:target.job,
        original_attempt:target.attempt,original_head:target.head,original_workflow:target.workflow,
        original_conclusion:"failure",all_bytes_received:true,no_line_filtered_or_reencoded:true,
        complete_LF_count:received.raw.split("\n").length-1};
    }
    return{manifest:{raw:originalManifest.raw,identity:originalManifest.identity,value},sources,metadata,logs,totals};
  }
  async function receive(args) {
    need(args&&args.profile==="originalLogsV1"&&args.contractRaw===contractRaw
      &&typeof args.getPart==="function","whole actual preparation and every original part input");
    const preparation=transport.receivePreparation(args.preparation);
    need(preparation.manifest.raw===args.manifestRaw,"exact complete preparation manifest text");
    const paths=c.original_members.map(name=>"original-artifact/"+name),members=Object.create(null);
    const proof=await transport.assembleStream({...args,extractPaths:paths,onFile:async item=>{
      const name=item.proof.path.slice("original-artifact/".length);
      need(item.proof.path==="original-artifact/"+relative(name)&&c.original_members.includes(name)
        &&!Object.hasOwn(members,name),"one exact complete original artifact member after full byte hashing");
      const bytes=transport.fromHex(item.hex,item.proof.identity),raw=utf8.decode(bytes),encoded=utf8.encode(raw);
      need(encoded.length===bytes.length&&encoded.every((byte,index)=>byte===bytes[index]),
        "whole UTF-8 decode/encode roundtrip with no replacement, filtering or BOM removal");
      same(identity(bytes),item.proof.identity,"complete original raw member SHA after strict text decoding");
      members[name]={raw,identity:item.proof.identity,complete_interval:item.proof};
    }});
    need(proof.all_declared_part_bundle_and_file_intervals_verified===true&&proof.all_raw_binary_bytes_streamed===true
      &&proof.complete_files.length===17&&proof.parts.length===preparation.manifest.value.complete_payload.part_count,
      "all complete original files, every part, the entire bundle and global EOF precede final interpretation");
    const complete=completeMembers(members,preparation.manifest);
    return{
      proof:{schema:"heptatorch.complete-original-job-logs.parts-host-readback.v1",
        status:"PASS_COMPLETE_ORIGINAL_LOG_ARTIFACT_PARTS_AND_ALL_ORIGINAL_LOG_BYTES",
        contract:SOURCE_CONTRACT,receiving:proof,
        complete_original_manifest:complete.manifest.identity,
        complete_original_files:Object.fromEntries(Object.entries(members).map(([name,row])=>[name,row.identity])),
        complete_original_log_bytes:complete.totals.rawBytes,
        complete_original_recorded_encoded_characters:c.original_encoded_characters,
        original_encoded_stdout_bound:original.maximum_encoded_stdout_characters,
        original_capture_run:c.source_run,original_capture_job:c.source_job,original_capture_head:c.source_head,
        original_capture_conclusion:"failure",original_native16_conclusion:"failure",original_native8_conclusion:"failure",
        all17_original_files_received:true,all8_original_before_after_API_raw_files_received:true,
        all6_original_captured_sources_received:true,all2_original_raw_logs_received:true,
        original_compressed_HTTP_wire_bytes_received:false,original_capture_compressed_log_bytes_received:false,
        original_source_ZIP_compressed_bytes_received_by_host:false,
        complete_source_ZIP_was_authenticated_by_fixed_CI_receiver:true,
        original_failure_reclassified:false,archived_code_executed:false,
        original_workflows_reexecuted:false,native_or_Torch_executed:false,
        application_qualified:false,full_PyTorch_rewrite_complete:false},
      manifest:complete.manifest,metadata:complete.metadata,logs:complete.logs,sources:complete.sources,
      complete_preparation:preparation
    };
  }

  return Object.freeze({receive});
}
