function createCompleteOriginalJobLogsReceiver(identity, codec, parseJSON, utf8, hostContractRaw) {
  "use strict";
  const MiB = 1048576;
  const HOST_CONTRACT = {"bytes":6697,"sha256":"82a32c4522f24b439b2db617e1655def3dbba6d1d91a6622ab014663a32d5f0d"};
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
  function records(log) {
    need(typeof log === "string", "complete original job log string");
    const result = [];
    const lines = log.replace(/^\uFEFF/, "").split("\n");
    for (let index = 0; index < lines.length; index++) {
      const raw = lines[index].replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /, "");
      if (!raw.startsWith("{")) continue;
      const parsed = parseJSON(raw);
      need(parsed && parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected,
        "strict whole original JSON log record");
      const value = parsed.value;
      need(value && typeof value === "object" && !Array.isArray(value),
        "whole original log object");
      result.push({line: index + 1, value});
    }
    return result;
  }
  function unique(rows, status) {
    const found = rows.filter(row => row.value.status === status);
    need(found.length === 1, "one whole original " + status + " record");
    return found[0];
  }
  function decodeChunks(rows, member, role, expected, format) {
    fact(expected, member === "complete-original-logs.json" ? 256 * MiB : 64 * MiB);
    need(format && format.chunkCharacters === 16384
      && format.chunkMetadata === true, "exact original producer chunk format");
    need(["complete-original-logs.json", "native16/original-job.log", "native8/original-job.log"].includes(member),
      "one of exactly three entire original-log members");
    const fields = ["status", "original_member", "role", "complete_identity", "compressed_identity",
      "encoding", "chunk_index", "chunk_count", "text_offset", "encoded"];
    if (format.chunkMetadata) fields.push("chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip");
    const exactFields = fields.sort().join(",");
    const chunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      && row.value.original_member === member);
    need(chunks.length > 0, "all original compressed byte chunks are present");
    const first = chunks[0].value;
    integer(first.chunk_count, 1, 65536, "bounded original chunk count");
    need(chunks.length === first.chunk_count, "complete chunk census");
    fact(first.compressed_identity, 128 * MiB);
    need(first.compressed_identity.bytes >= 6, "complete zlib wrapper");
    const totalCharacters = 4 * Math.ceil(first.compressed_identity.bytes / 3);
    need(first.chunk_count === Math.ceil(totalCharacters / format.chunkCharacters),
      "exact original producer chunk-size population");
    let encoded = "";
    for (let index = 0; index < chunks.length; index++) {
      const row = chunks[index].value;
      need(Object.keys(row).sort().join(",") === exactFields,
        "every original chunk field retained exactly");
      need(row.chunk_index === index && row.chunk_count === chunks.length
        && row.text_offset === encoded.length && row.original_member === member
        && row.role === role && row.encoding === "base64-zlib",
        "exact original chunk order, contiguous offsets, role and member");
      same(row.complete_identity, expected, "whole raw identity in every chunk");
      same(row.compressed_identity, first.compressed_identity,
        "one complete compressed identity across all chunks");
      need(typeof row.encoded === "string"
        && row.encoded.length === Math.min(format.chunkCharacters, totalCharacters - encoded.length)
        && row.encoded.length > 0, "exact complete original producer chunk interval");
      if (format.chunkMetadata) {
        need(row.chunk_text_sha256 === identity(row.encoded).sha256
          && row.complete_zlib_EOF_and_byte_roundtrip === true,
          "whole original chunk text SHA256 and actual producer roundtrip predicate");
      }
      encoded += row.encoded;
      need(encoded.length <= 4 * Math.ceil(first.compressed_identity.bytes / 3),
        "no encoded bytes beyond the whole declared compressed member");
    }
    need(encoded.length === 4 * Math.ceil(first.compressed_identity.bytes / 3),
      "complete encoded compressed extent");
    const compressed = codec.decodeBase64(encoded);
    same(identity(compressed), first.compressed_identity, "whole compressed SHA256 and extent");
    const bytes = codec.inflateZlib(compressed, expected.bytes);
    same(identity(bytes), expected, "whole uncompressed SHA256 and extent");
    return {bytes, chunks, proof: {member, role, complete_identity: expected,
      compressed_identity: first.compressed_identity, chunks: chunks.length,
      original_chunk_characters: format.chunkCharacters,
      producer_chunk_text_hash_and_roundtrip_fields_present: format.chunkMetadata,
      complete_original_chunk_fields_verified: true,
      complete_base64_and_deflate_extent_verified: true, Adler32_verified: true,
      whole_compressed_and_raw_SHA256_verified: true}};
  }
  function equal(left,right) {
    if(left===right)return true;
    if(left===null||right===null||typeof left!=="object"||typeof right!=="object"
      ||Array.isArray(left)!==Array.isArray(right))return false;
    const a=Object.keys(left).sort(),b=Object.keys(right).sort();
    return a.length===b.length&&a.every((key,index)=>key===b[index]&&equal(left[key],right[key]));
  }
  function binaryPopulation(rows,members) {
    const allowed=new Set(members),seen=new Set();
    for(const row of rows)if(row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK") {
      need(allowed.has(row.value.original_member),"no undeclared binary member in the complete job log");
      seen.add(row.value.original_member);
    }
    need(seen.size===allowed.size&&members.every(name=>seen.has(name)),"complete declared binary-member population");
  }
  function pin(rows,selected) {
    const row=unique(rows,selected.pinStatus).value;
    need(row[selected.pinCountField]===selected.pinCount&&row.native_executed===false,
      "all exact committed receiver source pins were checked by the actual job");
    return row;
  }
  function report(rows,member,role,selected,expected) {
    const chunks=rows.filter(row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      &&row.value.original_member===member);
    need(chunks.length>0,"complete original report chunks "+member);
    const decoded=decodeChunks(rows,member,role,expected||chunks[0].value.complete_identity,selected);
    const raw=codec.ascii(decoded.bytes),parsed=parseJSON(raw);
    need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected
      &&parsed.stats.exact_nonfinite_number_tokens===0,"strict entire decoded finite report JSON");
    return{raw,value:parsed.value,identity:identity(raw),proof:decoded.proof,
      first_line:chunks[0].line,last_line:chunks[chunks.length-1].line};
  }
  function toHex(bytes) {
    need(bytes instanceof Uint8Array, "complete byte array required");
    const table = Array.from({length: 256}, (_, index) => index.toString(16).padStart(2, "0"));
    let result = "";
    for (let start = 0; start < bytes.length; start += 16384)
      result += Array.from(bytes.subarray(start, start + 16384), value => table[value]).join("");
    return result;
  }
  function fromHex(text, expected) {
    fact(expected);
    need(typeof text === "string" && text.length === 2 * expected.bytes
      && /^[0-9a-f]*$/.test(text), "whole lowercase binary hex and exact extent");
    const bytes = new Uint8Array(expected.bytes);
    for (let index = 0; index < bytes.length; index++)
      bytes[index] = parseInt(text.slice(2 * index, 2 * index + 2), 16);
    same(identity(bytes), expected, "whole stored binary bytes");
    return bytes;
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
  same(identity(hostContractRaw), HOST_CONTRACT, "entire fixed hosted receiver contract");
  const config = freeze(completeJSON(hostContractRaw, "host contract").value);
  need(config.schema === "heptatorch.complete-original-job-logs-host.contract.v1",
    "fixed hosted receiver contract schema");
  const receiving = config.receiving;
  const format = Object.freeze({chunkCharacters: 16384, chunkMetadata: true});
  const selected = Object.freeze({...format,
    pinStatus: "PASS_COMPLETE_ORIGINAL_JOB_LOG_RECEIVER_SOURCES_AND_CONTROLS",
    pinCountField: "complete_literal_pins", pinCount: 5});
  function captureContract(raw) {
    same(identity(raw), config.capture_contract.identity, "whole fixed capture source-contract.json");
    const c = completeJSON(raw, "capture contract").value;
    need(c.schema === "heptatorch.complete-original-failed-job-logs.contract.v1"
      && c.repository === config.repository && c.receiving_workflow === receiving.workflow,
      "exact original capture contract and repository");
    need(equal(c.source_files, Object.keys(config.complete_capture_source_pins))
      && equal(c.targets.map(t => t.name), ["native16", "native8"]),
      "all six original source paths and two ordered original targets");
    for (const [key, value] of Object.entries(config.original_limits))
      need(c[key] === value, "original capture bound " + key);
    return c;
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
  function receivingMetadata(run, jobs) {
    need(run && run.id === receiving.run && run.run_attempt === receiving.attempt
      && run.head_sha === receiving.head && run.path === receiving.workflow
      && run.workflow_id === receiving.workflow_id && run.head_branch === receiving.branch
      && run.event === receiving.event && run.repository && run.repository.full_name === config.repository,
      "exact official receiving run/head/attempt/workflow/branch/repository");
    need(run.status === "completed" && run.conclusion === "success",
      "actual single-job receiving run must be completed successfully");
    keys(jobs, ["total_count", "jobs"], "entire official single-page jobs response");
    need(jobs.total_count === 1 && Array.isArray(jobs.jobs) && jobs.jobs.length === 1,
      "all jobs in the fixed one-job workflow received");
    const job = jobs.jobs[0];
    need(job.id === receiving.job && job.run_id === receiving.run
      && job.run_attempt === receiving.attempt && job.head_sha === receiving.head
      && job.head_branch === receiving.branch && job.name === receiving.job_name
      && job.status === "completed" && job.conclusion === "success",
      "exact successful actual receiving job identity and outcome");
    const expected = ["Set up job", ...receiving.workflow_steps, receiving.checkout_post, "Complete job"];
    need(Array.isArray(job.steps) && equal(job.steps.map(step => step.name), expected),
      "every receiving workflow, setup and post step in its complete original order");
    let previous = 0;
    for (const step of job.steps) {
      integer(step.number, previous + 1, Number.MAX_SAFE_INTEGER, "strictly increasing original step number");
      need(step.status === "completed", "every receiving step completed");
      previous = step.number;
    }
    const first = job.steps[4], retry = job.steps[5];
    need((first.conclusion === "success" && retry.conclusion === "skipped")
      || (first.conclusion === "failure" && retry.conclusion === "success"),
      "one actual successful complete upload with the exact original retry policy");
    for (let index = 0; index < job.steps.length; index++)
      if (index !== 4 && index !== 5)
        need(job.steps[index].conclusion === "success", "all source/capture/finalizer/post gates actually succeeded");
    return job;
  }
  function artifactBinding(rows, artifacts, job) {
    keys(artifacts, ["total_count", "artifacts"], "entire official artifacts response");
    need(Array.isArray(artifacts.artifacts) && artifacts.total_count === artifacts.artifacts.length
      && artifacts.total_count >= 1 && artifacts.total_count <= 2,
      "complete fixed first-page receiving artifact population");
    const final = unique(rows, "COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED");
    keys(final.value, ["status", "artifact_id", "sha256", "original_failure_reclassified"],
      "every final artifact receipt field");
    integer(final.value.artifact_id, 1, Number.MAX_SAFE_INTEGER, "actual finalized artifact id");
    need(typeof final.value.sha256 === "string" && /^[0-9a-f]{64}$/.test(final.value.sha256)
      && final.value.original_failure_reclassified === false, "entire actual final artifact digest and unchanged failure");
    const seen = new Set();
    const prefix = receiving.artifact_prefix + receiving.run + "-" + receiving.attempt;
    for (const artifact of artifacts.artifacts) {
      integer(artifact.id, 1, Number.MAX_SAFE_INTEGER, "official artifact id");
      need(!seen.has(artifact.id), "no duplicate official artifact");
      seen.add(artifact.id);
      need((artifact.name === prefix || artifact.name === prefix + "-retry")
        && artifact.workflow_run && artifact.workflow_run.id === receiving.run
        && artifact.workflow_run.head_sha === receiving.head,
        "every official artifact belongs to this exact receiving attempt and immutable head");
    }
    const matches = artifacts.artifacts.filter(item => item.id === final.value.artifact_id);
    need(matches.length === 1, "one actual finalized artifact in complete official population");
    const artifact = matches[0];
    const retried = job.steps[4].conclusion === "failure";
    need(artifact.name === prefix + (retried ? "-retry" : "") && artifact.expired === false
      && artifact.digest === "sha256:" + final.value.sha256,
      "official finalized artifact matches the actual upload branch and digest");
    integer(artifact.size_in_bytes, 1, Number.MAX_SAFE_INTEGER, "official whole ZIP byte count");
    return {line: final.line, complete_finalization_record: final.value,
      complete_official_artifact: artifact, ZIP_identity: {bytes: artifact.size_in_bytes, sha256: final.value.sha256},
      ZIP_bytes_received: false};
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
      fact(row.compressed_log, config.maximum_combined_encoded_characters);
      integer(row.original_chunks, 1, 128, "complete bounded original log chunk count");
      integer(row.encoded_characters, 4, config.maximum_combined_encoded_characters,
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
  function recordSet(log) {
    const encoded = utf8.encode(log);
    need(encoded.length > 0 && encoded.length <= 256 * MiB, "entire bounded official job log");
    const lines = log.replace(/^\uFEFF/, "").split("\n");
    for (const line of lines) {
      const raw = line.replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /, "");
      need(!raw.trimStart().startsWith("{") || raw.startsWith("{"),
        "no hidden JSON envelope after leading whitespace");
    }
    const rows = records(log);
    for (const row of rows) {
      need(row.value.status !== "FAIL_COMPLETE_ORIGINAL_JOB_LOG_RECEIVER",
        "no recorded failed capture may become successful host reception");
      if (Object.hasOwn(row.value, "encoded") || Object.hasOwn(row.value, "original_member"))
        need(row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",
          "no malformed binary-like JSON record is filtered by its status");
    }
    return rows;
  }
  function receive(args) {
    keys(args, ["captureContractRaw", "log", "runRaw", "jobsRaw", "artifactsRaw"],
      "complete original log, all official metadata and the fixed capture contract");
    const c = captureContract(args.captureContractRaw);
    const runResult = completeJSON(args.runRaw, "official receiving run");
    const jobsResult = completeJSON(args.jobsRaw, "official receiving jobs");
    const artifactsResult = completeJSON(args.artifactsRaw, "official receiving artifacts");
    const job = receivingMetadata(runResult.value, jobsResult.value);
    const rows = recordSet(args.log);
    pin(rows, selected);
    const source = unique(rows, selected.pinStatus);
    need(equal(source.value, config.complete_source_gate_record),
      "complete original source, HTTP and refusal control record is exact");
    const artifact = artifactBinding(rows, artifactsResult.value, job);
    const census = unique(rows, "COMPLETE_ORIGINAL_FAILED_JOB_LOG_CENSUS");
    const final = unique(rows, "PASS_COMPLETE_ORIGINAL_FAILED_JOB_LOG_BYTES");
    keys(census.value, ["status", "manifest_identity", "original_logs", "complete_original_log_bytes",
      "complete_original_log_encoded_characters", "complete_manifest_encoded_characters",
      "complete_encoded_characters", "all_original_logs_saved_complete", "original_failures_reclassified"],
      "all complete producer census fields");
    keys(final.value, ["status", "complete_manifest", "original_logs", "complete_original_log_bytes",
      "complete_chunks", "complete_manifest_chunks", "complete_encoded_characters",
      "native_or_Torch_executed", "original_workflows_reexecuted", "original_failures_reclassified",
      "application_qualified"], "all final complete-byte receipt fields");
    need(census.value.original_logs === 2 && census.value.all_original_logs_saved_complete === true
      && census.value.original_failures_reclassified === false && final.value.original_logs === 2,
      "both original failed logs preserved without reclassification");
    for (const name of ["native_or_Torch_executed", "original_workflows_reexecuted",
      "original_failures_reclassified", "application_qualified"])
      need(final.value[name] === false, "pure byte receiving scope " + name);
    const members = config.members.map(row => row.path);
    binaryPopulation(rows, members);
    const allChunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
    let allEncoded = 0;
    for (const row of allChunks) {
      need(typeof row.value.encoded === "string", "every original encoded chunk text retained");
      allEncoded += row.value.encoded.length;
      need(allEncoded <= 2097152, "combined three-member encoded budget before any inflate");
    }
    need(allEncoded === census.value.complete_encoded_characters
      && allEncoded === final.value.complete_encoded_characters, "whole three-member combined encoded extent");
    const whole = report(rows, members[0], config.members[0].role, format, census.value.manifest_identity);
    same(whole.identity, final.value.complete_manifest, "same entire original manifest in census and final receipt");
    const totals = manifest(whole.value, c), logs = [], memberProofs = [whole.proof];
    let logChunks = 0, previous = whole.last_line;
    need(source.line < census.line && census.line < whole.first_line,
      "whole source gate and census precede complete manifest chunks");
    const memberSequence = [];
    for (const item of config.members) {
      const matching = allChunks.filter(row => row.value.original_member === item.path);
      need(matching.length > 0, "each complete declared member present");
      memberSequence.push(...matching.map(row => row.line));
    }
    need(equal(memberSequence, allChunks.map(row => row.line)), "all three complete streams emitted in original member order");
    for (let index = 0; index < 2; index++) {
      const target = whole.value.complete_original_targets[index], item = config.members[index + 1];
      const decoded = decodeChunks(rows, item.path, item.role, target.original_log, format);
      same(decoded.proof.compressed_identity, target.compressed_log, "entire compressed original log bound to manifest");
      need(decoded.chunks.length === target.original_chunks && decoded.chunks[0].line > previous,
        "all original log chunks and strict original emission order");
      const raw = utf8.decode(decoded.bytes);
      const roundtrip = utf8.encode(raw);
      same(identity(roundtrip), target.original_log, "strict UTF-8 byte-for-byte lossless complete original log");
      need(roundtrip.length === decoded.bytes.length && roundtrip.every((byte, at) => byte === decoded.bytes[at]),
        "every original log byte roundtrips without normalization or replacement");
      logs.push({member: item.path, raw, identity: identity(decoded.bytes), decoded_utf16_code_units: raw.length,
        strict_UTF8_roundtrip: true, complete_chunk_proof: decoded.proof,
        complete_original_target: target});
      memberProofs.push(decoded.proof);
      previous = decoded.chunks[decoded.chunks.length - 1].line;
      logChunks += decoded.chunks.length;
    }
    const manifestEncoded = whole.proof.compressed_identity.bytes;
    const manifestCharacters = 4 * Math.ceil(manifestEncoded / 3);
    need(census.value.complete_manifest_encoded_characters === manifestCharacters
      && census.value.complete_original_log_encoded_characters === totals.encodedCharacters
      && census.value.complete_original_log_bytes === totals.rawBytes
      && final.value.complete_original_log_bytes === totals.rawBytes
      && final.value.complete_chunks === logChunks && final.value.complete_manifest_chunks === whole.proof.chunks
      && allEncoded === manifestCharacters + totals.encodedCharacters,
      "entire raw/encoded/chunk census independently recomputed without duplicate counting");
    need(previous < final.line && final.line < artifact.line,
      "final full-byte success and actual upload finalization follow every complete stream");
    const originalLines = args.log.split("\n");
    return {
      proof: {
        schema: "heptatorch.complete-original-job-logs-host.readback.v1",
        status: "PASS_COMPLETE_ORIGINAL_JOB_LOG_HOST_BYTES",
        receiving: {run: receiving.run, attempt: receiving.attempt, head: receiving.head,
          workflow: receiving.workflow, job: receiving.job, complete_job: job, complete_run: runResult.value},
        host_contract: HOST_CONTRACT, capture_contract: config.capture_contract.identity,
        complete_official_log: identity(utf8.encode(args.log)),
        complete_official_API: {run: identity(utf8.encode(args.runRaw)), jobs: identity(utf8.encode(args.jobsRaw)),
          artifacts: identity(utf8.encode(args.artifactsRaw))},
        complete_source_gate: source.value, complete_manifest: whole.identity, complete_members: memberProofs,
        complete_original_log_bytes: totals.rawBytes, complete_encoded_characters: allEncoded,
        complete_raw_JSON_records: rows.length, complete_artifact_binding: artifact,
        complete_metadata_scope: config.transport_scope,
        complete_original_metadata_before_objects: whole.value.complete_original_targets.map(row =>
          ({name: row.target.name, run: row.complete_original_run, job: row.complete_original_job})),
        complete_original_metadata_file_identities: whole.value.complete_original_targets.map(row =>
          ({name: row.target.name, files: row.complete_metadata_files})),
        no_original_log_line_filtered_or_reencoded: true,
        all_three_members_complete_to_EOF: true,
        after_metadata_raw_bytes_received: false, uploaded_ZIP_bytes_received: false,
        native_or_Torch_executed: false, original_failures_reclassified: false,
        application_qualified: false, full_PyTorch_rewrite_complete: false
      },
      official: {log: args.log, runRaw: args.runRaw, jobsRaw: args.jobsRaw, artifactsRaw: args.artifactsRaw,
        complete_raw_JSON: rows.map(row => ({line: row.line, raw: originalLines[row.line - 1],
          complete_original_line: originalLines[row.line - 1] + (row.line < originalLines.length ? "\n" : ""),
          value: row.value}))},
      manifest: {raw: whole.raw, value: whole.value, identity: whole.identity},
      logs
    };
  }
  return Object.freeze({receive});
}
