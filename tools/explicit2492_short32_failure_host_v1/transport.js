function createShort32FailureReceiver(identity, codec, parseJSON, streamingSHA256) {
  "use strict";
  const MiB = 1048576;
  function freeze(value) {
    if (value && typeof value === "object") {
      for (const entry of Object.values(value)) freeze(entry);
      Object.freeze(value);
    }
    return value;
  }
  const profiles = freeze({
  "short32FailureV1": {
    "name": "short32FailureV1",
    "workflow": ".github/workflows/hia-explicit2492-short32-failure-recovery.yml",
    "prepareJob": "prepare",
    "prepareStepNames": [
      "Set up job",
      "Check out the complete original and isolated failure receiver sources",
      "Verify all complete source pins and whole workflow/source inverses",
      "Receive the whole fixed original failed archive and emit original critical streams",
      "Upload every selected original byte and the complete payload plan",
      "Retry the complete original failure preparation once",
      "Require the complete preparation artifact identity",
      "Post Check out the complete original and isolated failure receiver sources",
      "Complete job"
    ],
    "partStepNames": [
      "Set up job",
      "Check out the complete original and isolated failure receiver sources",
      "Verify all complete source pins and whole workflow/source inverses",
      "Read every preparation ZIP member and emit one authenticated whole original interval",
      "Upload the complete original interval and every receiving receipt",
      "Retry the complete original interval evidence once",
      "Require complete original interval evidence finalization",
      "Post Check out the complete original and isolated failure receiver sources",
      "Complete job"
    ],
    "prepareUploadNames": [
      "Upload every selected original byte and the complete payload plan",
      "Retry the complete original failure preparation once"
    ],
    "partUploadNames": [
      "Upload the complete original interval and every receiving receipt",
      "Retry the complete original interval evidence once"
    ],
    "artifactPreparePrefix": "explicit2492-short32-failure-preparation",
    "artifactPartPrefix": "explicit2492-short32-failure-part",
    "pinStatus": "PASS_COMPLETE_SHORT32_FAILURE_SOURCE_AND_WORKFLOW_ONLY",
    "sourceCheckStatus": "PASS_COMPLETE_SHORT32_FAILURE_RECEIVER_SOURCE_ONLY",
    "preparationStatus": "PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_RECOVERY_ONLY",
    "preparationUploadStatus": "COMPLETE_SHORT32_FAILURE_PREPARATION_UPLOAD_FINALIZED",
    "partStatus": "PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_PART_ONLY",
    "partUploadStatus": "COMPLETE_SHORT32_FAILURE_PART_UPLOAD_FINALIZED",
    "manifestRole": "complete-original-short32-failure-payload-plan",
    "manifestSchema": "heptatorch.explicit2492.short32-native-failure-payload.v1",
    "criticalRole": "complete-original-short32-failure-critical-stream",
    "archiveReceiptMember": "original-native-member-readback.json",
    "archiveReceiptRole": "complete-original-archive-receipt-before-validation",
    "originalCompleteFilePayloadIdentities": 35338,
    "archiveReceiptIdentity": {"bytes":1947,"sha256":"821699ffd9f7bf505b492a77ad0e6eec340ec2380bc1ab4122a1d0a33d4a93d4"},
    "partRole": "complete-original-short32-failure-payload-part",
    "contractIdentity": {
      "bytes": 104606,
      "sha256": "0c34034189b510a52a0b46d17095ac528a30ee630b444b196895dcccf60783e4"
    },
    "chunkCharacters": 16384,
    "chunkMetadata": true,
    "maximumPayloadBytes": 268435456,
    "maximumParts": 256,
    "maximumEncodedCharacters": 2097152,
    "completeInputPins": {
      "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
        "bytes": 51045,
        "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
      },
      "tools/explicit2492_short32_failure_recovery_v1/part.py": {
        "bytes": 20233,
        "sha256": "d060c053d9caabb86192fa8d0dddf31190056842e54e96172fae63f108bbe58d"
      },
      "tools/explicit2492_short32_failure_recovery_v1/source-edits.json": {
        "bytes": 136895,
        "sha256": "118a302aff1b7286991955757a90afd925382c130d7a74a02ffb880d498c7b0f"
      },
      "tools/explicit2492_short32_failure_recovery_v1/source-contract.json": {
        "bytes": 104606,
        "sha256": "0c34034189b510a52a0b46d17095ac528a30ee630b444b196895dcccf60783e4"
      },
      "tools/explicit2492_short32_failure_recovery_v1/README.md": {
        "bytes": 5648,
        "sha256": "c37db2fea30ffda50b2d4bd9f8a94a25b783070b98704ed768fd7c82fa1ef7ba"
      },
      "tools/explicit2492_companion_failure_recovery_v1/recover.py": {
        "bytes": 38994,
        "sha256": "fa14d3996a93bcc75df2e765d27bd65eb7ea41883937269284800ff7054b9b29"
      },
      ".github/workflows/hia-explicit2492-companion-failure-recovery.yml": {
        "bytes": 3608,
        "sha256": "5a643989299cf9c1f59513fcb89a600e6edc1dad79824073547e6f71c309cefa"
      }
    },
    "completeProductionPins": {
      "tools/explicit2492_short32_failure_recovery_v1/recover.py": {
        "bytes": 51045,
        "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
      },
      "tools/explicit2492_short32_failure_recovery_v1/part.py": {
        "bytes": 20233,
        "sha256": "d060c053d9caabb86192fa8d0dddf31190056842e54e96172fae63f108bbe58d"
      },
      "tools/explicit2492_short32_failure_recovery_v1/source-contract.json": {
        "bytes": 104606,
        "sha256": "0c34034189b510a52a0b46d17095ac528a30ee630b444b196895dcccf60783e4"
      },
      "tools/explicit2492_short32_failure_recovery_v1/source-edits.json": {
        "bytes": 136895,
        "sha256": "118a302aff1b7286991955757a90afd925382c130d7a74a02ffb880d498c7b0f"
      },
      "tools/explicit2492_short32_failure_recovery_v1/workflow-edits.json": {
        "bytes": 35077,
        "sha256": "81e62fc74064ef9949550452593314cdc6f21f1df0aa307859da169973ceab05"
      },
      "tools/explicit2492_short32_failure_recovery_v1/README.md": {
        "bytes": 5648,
        "sha256": "c37db2fea30ffda50b2d4bd9f8a94a25b783070b98704ed768fd7c82fa1ef7ba"
      },
      ".github/workflows/hia-explicit2492-short32-failure-recovery.yml": {
        "bytes": 22987,
        "sha256": "ff338085702d0c0cef605d51c11d76b87b71ff86c3555893b8fbfb56c65c4930"
      }
    },
    "expectedSourceProof": {
      "ledger": {
        "bytes": 136895,
        "sha256": "118a302aff1b7286991955757a90afd925382c130d7a74a02ffb880d498c7b0f"
      },
      "original": {
        "bytes": 38994,
        "sha256": "fa14d3996a93bcc75df2e765d27bd65eb7ea41883937269284800ff7054b9b29"
      },
      "current": {
        "bytes": 51045,
        "sha256": "b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"
      },
      "complete_original_definitions": 34,
      "protected_complete_definitions": 29,
      "complete_forward_position_and_global_inverses": true,
      "whole_binary_exporter": {
        "bytes": 1162,
        "sha256": "953756d0ea9c477e23bcffe5df72a05f075102aec091304b91c5d38ec2dbed91"
      },
      "archived_code_executed": false
    },
    "partJobNameBinding": "exact supplied actual official job id and name; no guessed matrix display name"
  }
});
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
  function profile(name) {
    need(Object.hasOwn(profiles, name), "one explicit original receiving profile");
    return profiles[name];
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
    const lines = log.replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/gm, "").split("\n");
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
  function success(run, job, binding, selected, phase, index) {
    need(run && job && binding, "official complete run and job metadata");
    integer(binding.run, 1, Number.MAX_SAFE_INTEGER, "run id");
    integer(binding.attempt, 1, Number.MAX_SAFE_INTEGER, "run attempt");
    integer(job.id, 1, Number.MAX_SAFE_INTEGER, "actual job id");
    need(typeof binding.head === "string" && /^[0-9a-f]{40}$/.test(binding.head),
      "immutable receiving commit");
    need(run.id === binding.run && run.run_attempt === binding.attempt
      && run.head_sha === binding.head && run.path === selected.workflow
      && ["queued","in_progress","completed"].includes(run.status),
      "exact official receiving run, attempt, immutable head and workflow; aggregate may lag");
    need(job.run_id === binding.run && job.status === "completed" && job.conclusion === "success"
      && job.head_sha === binding.head && job.run_attempt === binding.attempt,
      "the complete actual receiving job succeeded in the exact attempt");
    if (binding.job !== undefined) need(job.id === binding.job, "exact selected receiving job id");
    const name = phase === "prepare" ? selected.prepareJob : binding.jobName;
    if (phase === "part") {
      integer(binding.job, 1, Number.MAX_SAFE_INTEGER, "explicit actual part job id");
      need(job.id === binding.job && typeof name === "string" && name.length > 0
        && name !== selected.prepareJob, "explicit actual part job id/name, without guessed matrix spelling");
    }
    need(job.name === name, "exact complete preparation or part job name");
    const expected = phase === "prepare" ? selected.prepareStepNames : selected.partStepNames;
    const uploads = phase === "prepare" ? selected.prepareUploadNames : selected.partUploadNames;
    need(Array.isArray(job.steps) && job.steps.length === expected.length,
      "all complete original receiving job steps");
    let previous = 0;
    for (let i = 0; i < expected.length; i++) {
      const step = job.steps[i];
      integer(step.number, previous + 1, Number.MAX_SAFE_INTEGER,
        "strictly increasing actual step numbers; original skipped numbers are retained");
      previous = step.number;
      need(step.name === expected[i] && step.status === "completed",
        "every exact completed original receiving step in order");
      if (!uploads.includes(step.name))
        need(step.conclusion === "success", "every non-upload receiving step succeeded");
    }
    const first = job.steps.find(step => step.name === uploads[0]);
    const retry = job.steps.find(step => step.name === uploads[1]);
    need(first && retry && ((first.conclusion === "success" && retry.conclusion === "skipped")
      || (first.conclusion === "failure" && retry.conclusion === "success")),
      "the exact original primary/retry upload branch succeeded");
    return {run: run.id, attempt: run.run_attempt, head: run.head_sha, workflow: run.path,
      job: job.id, name: job.name, conclusion: job.conclusion,
      overall_run_status: run.status, overall_run_conclusion: run.conclusion,
      actual_job_head_field_present: true, actual_job_attempt_field_present: true,
      complete_steps: job.steps, successful_upload: first.conclusion === "success" ? "primary" : "retry"};
  }
  function upload(rows, artifact, binding, selected, phase, index, official) {
    const status = phase === "prepare" ? selected.preparationUploadStatus : selected.partUploadStatus;
    const final = unique(rows, status).value;
    const fields = phase === "prepare"
      ? ["status","artifact_id","artifact_name","bytes","sha256","recovery_step_outcome",
          "original_failure_remains","native_qualification_claimed"]
      : ["status","artifact_id","sha256","original_failure_remains","native_qualification_claimed"];
    need(equal(Object.keys(final).sort(),fields.sort()), "every exact original artifact-finalizer field");
    integer(final.artifact_id, 1, Number.MAX_SAFE_INTEGER, "actual finalized artifact id");
    need(typeof final.sha256 === "string" && /^[0-9a-f]{64}$/.test(final.sha256)
      && final.original_failure_remains === "failure" && final.native_qualification_claimed === false,
      "actual artifact finalization preserves the original failure");
    need(artifact && artifact.id === final.artifact_id && artifact.expired === false
      && artifact.digest === "sha256:" + final.sha256, "official whole finalized artifact identity");
    integer(artifact.size_in_bytes, 1, 1024 * MiB, "original bounded prepared/part ZIP extent");
    const prefix = phase === "prepare" ? selected.artifactPreparePrefix : selected.artifactPartPrefix;
    const name = prefix + "-" + binding.run + "-" + binding.attempt
      + (phase === "part" ? "-" + index : "") + (official.successful_upload === "retry" ? "-retry" : "");
    need(artifact.name === name, "artifact name matches the actual successful upload branch exactly");
    need(artifact.workflow_run && artifact.workflow_run.id === binding.run
      && artifact.workflow_run.head_sha === binding.head, "actual whole artifact run/head metadata");
    if (phase === "prepare")
      need(final.artifact_name === name && final.bytes === artifact.size_in_bytes
        && final.recovery_step_outcome === "success", "exact complete successful preparation finalizer");
    return {id: artifact.id, name: artifact.name,
      ZIP: {bytes: artifact.size_in_bytes, sha256: final.sha256},
      official_workflow_run_field_present: true, successful_upload: official.successful_upload,
      complete_finalization: final};
  }
  function decodeChunks(rows, member, role, expected, format) {
    need(format && format.chunkCharacters === 16384 && format.chunkMetadata === true,
      "exact frozen original16KiB producer chunk format");
    fact(expected, format.maximumPayloadBytes);
    const partMember = member === "complete-original-short32-failure.bin";
    const fields = ["status", "original_member", "role", "complete_identity", "compressed_identity",
      "encoding", "chunk_index", "chunk_count", "text_offset", "encoded",
      "chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip"];
    if (partMember) fields.push("part_index","part_offset","whole_payload","plan_identity",
      "preparation_run","preparation_attempt","preparation_head","preparation_artifact",
      "original_run","original_job","original_head");
    const exactFields = fields.sort().join(",");
    const chunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      && row.value.original_member === member);
    need(chunks.length > 0, "all original compressed byte chunks are present");
    const first = chunks[0].value;
    integer(first.chunk_count, 1, format.maximumEncodedCharacters / format.chunkCharacters,
      "original bounded complete chunk count");
    need(chunks.length === first.chunk_count, "complete chunk census");
    fact(first.compressed_identity, format.maximumEncodedCharacters);
    need(first.compressed_identity.bytes >= 6, "complete zlib wrapper");
    const totalCharacters = 4 * Math.ceil(first.compressed_identity.bytes / 3);
    need(totalCharacters <= format.maximumEncodedCharacters
      && first.chunk_count === Math.ceil(totalCharacters / format.chunkCharacters),
      "exact original chunk-size census and unchanged2MiB encoded member bound");
    let encoded = "";
    for (let index = 0; index < chunks.length; index++) {
      const row = chunks[index].value;
      need(Object.keys(row).sort().join(",") === exactFields,
        "every original chunk field retained exactly, including all11 part metadata fields");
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
      need(row.chunk_text_sha256 === identity(row.encoded).sha256
        && row.complete_zlib_EOF_and_byte_roundtrip === true,
        "whole original chunk text SHA256 and actual producer roundtrip predicate");
      encoded += row.encoded;
      need(encoded.length <= totalCharacters, "no bytes beyond the declared complete compressed member");
    }
    need(encoded.length === totalCharacters, "complete encoded compressed extent");
    const compressed = codec.decodeBase64(encoded);
    same(identity(compressed), first.compressed_identity, "whole compressed SHA256 and extent");
    const bytes = codec.inflateZlib(compressed, expected.bytes);
    same(identity(bytes), expected, "whole uncompressed SHA256 and extent");
    return {bytes, chunks, proof: {member, role, complete_identity: expected,
      compressed_identity: first.compressed_identity, chunks: chunks.length,
      original_chunk_characters: format.chunkCharacters,
      producer_chunk_text_hash_and_roundtrip_fields_present: true,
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
  function contract(raw, selected) {
    need(typeof raw === "string", "whole immutable receiver contract text");
    same(identity(raw), selected.contractIdentity, "exact reviewed complete receiver contract");
    const parsed = parseJSON(raw);
    need(parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected,
      "strict complete receiver contract");
    const c = parsed.value;
    need(c.schema === "heptatorch.explicit2492.short32-native-failure-recovery.contract.v1"
      && c.repository === "TrillionniumFoundation/HeptaTorch"
      && c.recovery_workflow === selected.workflow && c.payload.part_bytes === MiB
      && c.payload.maximum_bytes === selected.maximumPayloadBytes
      && c.payload.maximum_parts === selected.maximumParts
      && c.payload.maximum_bytes === 256 * MiB && c.payload.maximum_parts === 256
      && c.payload.member === "complete-original-short32-failure.bin"
      && equal(c.preparation_step_names, selected.prepareStepNames)
      && equal(c.upload_step_names, selected.prepareUploadNames),
      "whole original flat payload, failure source and receiving workflow contract");
    return c;
  }
  function scope(value, selected, kind) {
    need(selected.name === "short32FailureV1" && value
      && value.original_failure_remains === "failure" && value.public_qualification === "HOLD",
      "original short32 failure and qualification scope retained");
    if (kind === "manifest")
      need(value.archived_code_executed === false && value.new_native_or_Torch_execution === false
        && value.all_original_selected_bytes_retained === true, "whole original byte-only preparation");
    else if (kind === "preparation")
      need(value.new_native_or_compiler_execution === false && value.qualification_promoted === false,
        "successful recovery is not a new compiler or application qualification");
    else
      need(value.native_executed === false && value.Torch_executed === false,
        "successful interval receiving executes no native or Torch program");
  }
  function binaryPopulation(rows, members) {
    const allowed = new Set(members), seen = new Set();
    need(allowed.size === members.length, "one explicit unique binary-member population");
    for (const row of rows) {
      const value = row.value;
      if (value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
        || Object.hasOwn(value,"encoded") || Object.hasOwn(value,"original_member")) {
        need(value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
          && allowed.has(value.original_member), "no malformed or undeclared binary record is filtered away");
        seen.add(value.original_member);
      }
    }
    need(seen.size === allowed.size && members.every(name => seen.has(name)),
      "complete declared binary-member population");
  }
  function validatePopulation(value, selected, c, files) {
    const required = new Set(["source-contract.json","reader-source.py","source-edits.json","source-proof.json",
      "complete-source-inputs.json","original-manifest.json","original-SHA256SUMS",
      "original-native-member-readback.json","complete-archive-readback.json",
      "complete-original-diagnostics.json","recovery-result.json",
      "official-before-run.json","official-before-jobs.json","official-before-artifact.json",
      "official-after-run.json","official-after-jobs.json","official-after-artifact.json"]);
    for (const name of c.required_members) required.add("complete-members/" + relative(name));
    for (const name of Object.keys(c.source_pins)) required.add("complete-members/" + relative(name));
    for (const name of Object.keys(c.receiver_inputs)) required.add("current-source/" + relative(name));
    const byName = new Map(files.map(row => [row.path,row]));
    need([...required].every(name => byName.has(name)),
      "all mandatory whole original members and source/API custody are retained");
    function pinned(path, expected) {
      const row = byName.get(path);
      need(row, "whole pinned source file exists in the original byte stream");
      same({bytes:row.bytes,sha256:row.sha256}, expected, "whole source byte identity in manifest: " + path);
    }
    for (const [name, expected] of Object.entries(c.source_pins))
      pinned("complete-members/" + name, expected);
    for (const [name, expected] of Object.entries(c.receiver_inputs))
      pinned("current-source/" + name, expected);
    pinned("source-contract.json", selected.contractIdentity);
    pinned("reader-source.py", selected.expectedSourceProof.current);
    pinned("source-edits.json", selected.expectedSourceProof.ledger);
    return {complete_required_paths:[...required].sort(),complete_archived_source_count:Object.keys(c.source_pins).length,
      complete_current_source_count:Object.keys(c.receiver_inputs).length};
  }
  function manifest(raw, selected, c) {
    need(typeof raw === "string", "complete manifest text");
    const parsed = parseJSON(raw);
    need(parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected, "strict whole manifest JSON");
    const value = parsed.value;
    const keys = ["schema","original_run","original_job","original_head","original_ZIP","original_TAR",
      "original_member_count","part_bytes","payload_member","whole_payload","files","parts",
      "all_original_selected_bytes_retained","archived_code_executed","new_native_or_Torch_execution",
      "original_failure_remains","public_qualification"];
    need(value && equal(Object.keys(value).sort(),keys.sort())
      && value.schema === selected.manifestSchema && value.original_run === c.run_id
      && value.original_job === c.job_id && value.original_head === c.run_head
      && value.original_member_count === c.members && value.part_bytes === MiB
      && value.payload_member === c.payload.member, "every exact original17 manifest field and fixed failure identity");
    same(value.original_ZIP, c.zip, "whole original fixed failed ZIP identity");
    same(value.original_TAR, c.tar, "whole original fixed failed TAR identity");
    scope(value, selected, "manifest");
    fact(value.whole_payload, c.payload.maximum_bytes);
    need(value.whole_payload.bytes > 0 && Array.isArray(value.files)
      && value.files.length > 0 && value.files.length <= 4096
      && Array.isArray(value.parts) && value.parts.length > 0
      && value.parts.length <= c.payload.maximum_parts
      && value.parts.length === Math.ceil(value.whole_payload.bytes / MiB),
      "whole original bounded flat file and1MiB part populations");
    let offset = 0, previous = null;
    const files = [];
    for (const row of value.files) {
      need(row && equal(Object.keys(row).sort(),["bytes","offset","path","sha256"]),
        "all exact original file interval fields");
      const path = relative(row.path);
      need(path !== "payload-plan.json" && path !== value.payload_member
        && (previous === null || previous < path), "unique original relative-text order; only exact root indexes excluded");
      integer(row.offset, 0, c.payload.maximum_bytes, "exact original file offset");
      fact({bytes:row.bytes,sha256:row.sha256}, c.payload.maximum_bytes);
      need(row.offset === offset, "complete contiguous original file intervals including empty files");
      offset += row.bytes;
      need(offset <= value.whole_payload.bytes, "no original file extends beyond complete payload EOF");
      previous = path;files.push(row);
    }
    need(offset === value.whole_payload.bytes, "every original byte belongs to exactly one whole file");
    const population = validatePopulation(value, selected, c, files);
    offset = 0;
    for (let index = 0; index < value.parts.length; index++) {
      const row = value.parts[index];
      need(row && equal(Object.keys(row).sort(),["bytes","index","offset","sha256"])
        && row.index === index && row.offset === offset
        && row.bytes === Math.min(MiB,value.whole_payload.bytes-offset),
        "every exact original contiguous1MiB interval");
      fact({bytes:row.bytes,sha256:row.sha256}, MiB);
      offset += row.bytes;
    }
    need(offset === value.whole_payload.bytes, "complete original part EOF equals whole payload extent");
    return {value,raw,identity:identity(raw),parse_stats:parsed.stats,
      census:{files:files.length,parts:value.parts.length,whole:value.whole_payload,
        layout:"original-flat-complete-file-stream",...population}};
  }
  function pin(rows, selected) {
    const actual = unique(rows, selected.pinStatus), checked = unique(rows, selected.sourceCheckStatus);
    const row = actual.value, proof = checked.value;
    const keys = ["status","complete_fixed_inputs","workflow","workflow_ledger",
      "complete_workflow_forward_and_two_inverses","Python_source_compilation_only",
      "new_native_or_Torch_execution","original_failure_remains","public_qualification"];
    need(equal(Object.keys(row).sort(),keys.sort()) && row.complete_workflow_forward_and_two_inverses === true
      && row.Python_source_compilation_only === true && row.new_native_or_Torch_execution === false
      && row.original_failure_remains === "failure" && row.public_qualification === "HOLD",
      "every exact actual whole-source/workflow admission field");
    const inputs = row.complete_fixed_inputs, expected = selected.completeInputPins;
    need(inputs && equal(Object.keys(inputs).sort(),Object.keys(expected).sort()),
      "all original seven literal source inputs, with no added or missing path");
    const fields = ["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
    for (const [path, wanted] of Object.entries(expected)) {
      const input = inputs[path];
      need(input && equal(Object.keys(input).sort(),["identity","physical"]),
        "entire original identity and physical source receipt");
      same(input.identity, wanted, "actual complete source input " + path);
      need(input.physical && equal(Object.keys(input.physical).sort(),fields.slice().sort())
        && fields.every(key => typeof input.physical[key] === "string"
          && /^-?(0|[1-9][0-9]*)$/.test(input.physical[key]))
        && input.physical.st_size === String(wanted.bytes),
        "all seven original physical stat fields retained as exact decimal strings");
      const mode = Number(input.physical.st_mode);
      need(Number.isSafeInteger(mode) && mode >= 0 && mode <= 65535 && (mode & 61440) === 32768,
        "the recorded original source is a regular file");
    }
    same(row.workflow, selected.completeProductionPins[selected.workflow], "entire actual receiving workflow");
    same(row.workflow_ledger,
      selected.completeProductionPins["tools/explicit2492_short32_failure_recovery_v1/workflow-edits.json"],
      "entire actual receiving workflow inverse");
    need(equal(Object.keys(proof).sort(),["new_native_or_Torch_execution","original_failure_remains",
      "public_qualification","source","status"]) && equal(proof.source,selected.expectedSourceProof)
      && proof.new_native_or_Torch_execution === false && proof.original_failure_remains === "failure"
      && proof.public_qualification === "HOLD" && actual.line < checked.line,
      "complete original source-only check, all34 original and29 unchanged definitions, exact event order");
    return {source_workflow:row,source_check:proof,source_workflow_line:actual.line,source_check_line:checked.line};
  }
  function report(rows,member,role,selected,expected) {
    const chunks=rows.filter(row=>row.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
      &&row.value.original_member===member);
    need(chunks.length>0,"complete original report chunks "+member);
    const decoded=decodeChunks(rows,member,role,expected||chunks[0].value.complete_identity,selected);
    const raw=codec.ascii(decoded.bytes),parsed=parseJSON(raw);
    need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"strict entire decoded report JSON");
    return{raw,value:parsed.value,identity:identity(raw),proof:decoded.proof,
      first_line:chunks[0].line,last_line:chunks[chunks.length-1].line};
  }
  function criticalStreams(rows, selected, c, whole) {
    const byName = new Map(whole.value.files.map(row => [row.path,row])), answer = [];
    for (const suffix of c.critical_export_files) {
      const member = c.prefix + relative(suffix), file = byName.get("complete-members/" + member);
      need(file, "each of the five complete original critical streams remains a whole selected file");
      const expected = {bytes:file.bytes,sha256:file.sha256};
      const decoded = decodeChunks(rows,member,selected.criticalRole,expected,selected);
      answer.push({path:file.path,original_member:member,hex:toHex(decoded.bytes),
        first_line:decoded.chunks[0].line,last_line:decoded.chunks[decoded.chunks.length-1].line,
        proof:{...decoded.proof,whole_file_bytes_received_and_SHA256_verified:true,
          manifest:whole.identity,whole_payload_received:false,original_failure_reclassified:false,
          native_or_Torch_executed:false,application_qualified:false}});
    }
    need(answer.length === 5, "all five exact original critical streams");
    return answer;
  }
  function archiveReceipt(rows, selected, c, whole) {
    const byName = new Map(whole.value.files.map(row => [row.path,row]));
    const file = byName.get(selected.archiveReceiptMember);
    const originalManifest = byName.get("original-manifest.json"), checksums = byName.get("original-SHA256SUMS");
    need(file && originalManifest && checksums, "entire original archive receipt, manifest and checksums are selected");
    same({bytes:file.bytes,sha256:file.sha256},selected.archiveReceiptIdentity,
      "immutable actual original archive receipt identity in the complete payload plan");
    const decoded = report(rows,selected.archiveReceiptMember,selected.archiveReceiptRole,selected,
      selected.archiveReceiptIdentity);
    const stdoutFields = ["status","archive","complete_members","selected_native_binaries","missing_selected_native_paths"];
    need(equal(Object.keys(c.actual_original_native_readback).sort(),stdoutFields.slice().sort()),
      "all five exact original stdout archive-receipt fields remain fixed");
    const expected = {...c.actual_original_native_readback,
      schema:"heptatorch.nested-options-logical.archive-readback.v1",qualification:"transport-only",
      manifest:{bytes:originalManifest.bytes,sha256:originalManifest.sha256},
      checksums:{bytes:checksums.bytes,sha256:checksums.sha256},
      complete_file_payload_identities:selected.originalCompleteFilePayloadIdentities,
      all_declared_member_payloads_and_modes_verified:true,
      selected_native_original_bytes_hashes_modes_and_extents_equal:true,
      single_sequential_archive_readback_pass:true,files_extracted:false,
      archived_producer_code_executed:false,compiler_executed:false,native_executed:false,
      actual_Torch_executed:false,earlier_failure_conclusions_changed:false,runtime_qualified:false,
      full_pytorch_rewrite_complete:false};
    need(Object.keys(expected).length === 21 && equal(decoded.value,expected),
      "all21 exact original archived receipt fields, manifest/checksum identities and fixed payload census");
    need(decoded.value.archive.bytes === c.tar.bytes && decoded.value.archive.sha256 === c.tar.sha256
      && decoded.value.complete_members === c.members
      && Number.isSafeInteger(selected.originalCompleteFilePayloadIdentities)
      && selected.originalCompleteFilePayloadIdentities > 0
      && selected.originalCompleteFilePayloadIdentities <= c.members,
      "entire fixed original archive extent and both complete original member counts");
    return {path:selected.archiveReceiptMember,raw:decoded.raw,value:decoded.value,
      first_line:decoded.first_line,last_line:decoded.last_line,proof:{
        ...decoded.proof,manifest:whole.identity,all21_original_fields_verified:true,
        five_fixed_original_stdout_fields_verified:true,
        complete_original_manifest_and_checksums_identities_bound:true,
        fixed_original_complete_file_payload_identities:selected.originalCompleteFilePayloadIdentities,
        whole_file_bytes_received_and_SHA256_verified:true,whole_original_manifest_bytes_received:false,
        whole_original_archive_received:false,whole_payload_received:false,
        original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false}};
  }
  function receivePreparation(args) {
    const selected = profile(args.profile), c = contract(args.contractRaw,selected);
    const official = success(args.run,args.job,args.binding,selected,"prepare");
    const rows = records(args.log), sourcePin = pin(rows,selected);
    const members = [selected.archiveReceiptMember,...c.critical_export_files.map(name => c.prefix + relative(name)),"payload-plan.json"];
    binaryPopulation(rows,members);
    const final = unique(rows,selected.preparationStatus);
    const fields = ["status","original_run","original_failure_remains","whole_ZIP","whole_TAR",
      "complete_members","packet","new_native_or_compiler_execution","qualification_promoted","public_qualification"];
    need(equal(Object.keys(final.value).sort(),fields.sort())
      && final.value.original_run === c.run_id && final.value.complete_members === c.members,
      "every exact original successful preparation summary field");
    scope(final.value,selected,"preparation");
    same(final.value.whole_ZIP,c.zip,"entire original ZIP in successful preparation");
    same(final.value.whole_TAR,c.tar,"entire original TAR in successful preparation");
    const packet = final.value.packet;
    need(packet && equal(Object.keys(packet).sort(),["files","parts","plan","whole_payload"]),
      "complete exact preparation packet fields");
    const decoded = report(rows,"payload-plan.json",selected.manifestRole,selected,packet.plan);
    const whole = manifest(decoded.raw,selected,c), b = whole.value;
    same(whole.identity,packet.plan,"entire original manifest in the preparation summary");
    same(b.whole_payload,packet.whole_payload,"entire original payload in the preparation summary");
    need(packet.files === b.files.length && packet.parts === b.parts.length
      && decoded.last_line < final.line, "complete file/part census and original summary event order");
    const originalReceipt = archiveReceipt(rows,selected,c,whole);
    const critical = criticalStreams(rows,selected,c,whole);
    need(sourcePin.source_check_line < originalReceipt.first_line
      && originalReceipt.first_line <= originalReceipt.last_line,
      "whole original archive receipt follows both source gates before all five critical streams");
    let last = originalReceipt.last_line;
    for (const stream of critical) {
      need(last < stream.first_line && stream.first_line <= stream.last_line,
        "complete original five critical streams retain producer order after both source gates");
      last = stream.last_line;
    }
    need(last < decoded.first_line, "all five entire critical streams precede the complete manifest");
    const artifact = upload(rows,args.artifact,args.binding,selected,"prepare",undefined,official);
    need(unique(rows,selected.preparationUploadStatus).line > final.line,
      "successful whole preparation precedes artifact finalization");
    return {manifest:whole,archive_receipt:originalReceipt,critical_files:critical,proof:{
      official,artifact,log:identity(args.log),contract:selected.contractIdentity,source_pin:sourcePin,
      complete_manifest:whole.identity,decoded:decoded.proof,complete_payload:whole.census,
      complete_original_archive_receipt:originalReceipt.proof,
      complete_critical_files:critical.map(row => ({path:row.path,proof:row.proof})),
      complete_original_summary:final.value,
      actual_payload_bytes_received:false,original_failure_reclassified:false,
      native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false}};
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
    fact(expected, 256 * MiB);
    need(typeof text === "string" && text.length === 2 * expected.bytes
      && /^[0-9a-f]*$/.test(text), "whole lowercase binary hex and exact extent");
    const bytes = new Uint8Array(expected.bytes);
    for (let index = 0; index < bytes.length; index++)
      bytes[index] = parseInt(text.slice(2 * index, 2 * index + 2), 16);
    same(identity(bytes), expected, "whole stored binary bytes");
    return bytes;
  }
  function receivePart(args) {
    const selected = profile(args.profile), c = contract(args.contractRaw,selected);
    integer(args.index,0,c.payload.maximum_parts-1,"one exact original bounded part index");
    const official = success(args.run,args.job,args.binding,selected,"part",args.index);
    const prepared = verifiedPreparation(args,selected), whole = prepared.manifest, b = whole.value;
    need(args.index < b.parts.length, "the selected part belongs to the complete original manifest");
    const p = b.parts[args.index], expected = {bytes:p.bytes,sha256:p.sha256};
    const rows = records(args.log), sourcePin = pin(rows,selected);
    binaryPopulation(rows,[b.payload_member]);
    const final = unique(rows,selected.partStatus);
    const fields = ["status","part","plan","whole_payload","original_failure_remains",
      "native_executed","Torch_executed","public_qualification"];
    need(equal(Object.keys(final.value).sort(),fields.sort()) && equal(final.value.part,p),
      "complete exact original successful interval receipt");
    scope(final.value,selected,"part");
    same(final.value.plan,whole.identity,"whole original plan in final part receipt");
    same(final.value.whole_payload,b.whole_payload,"whole original payload in final part receipt");
    const decoded = decodeChunks(rows,b.payload_member,selected.partRole,expected,selected);
    for (const {value} of decoded.chunks) {
      need(value.part_index === args.index && value.part_offset === p.offset
        && value.preparation_run === prepared.proof.official.run
        && value.preparation_attempt === prepared.proof.official.attempt
        && value.preparation_head === prepared.proof.official.head
        && value.preparation_artifact === prepared.proof.artifact.id
        && value.original_run === c.run_id && value.original_job === c.job_id
        && value.original_head === c.run_head,
        "all23 original chunk fields bind this exact interval, preparation and original failed job");
      same(value.whole_payload,b.whole_payload,"every chunk binds the entire original payload");
      same(value.plan_identity,whole.identity,"every chunk binds the entire original plan");
    }
    const first = decoded.chunks[0].line, last = decoded.chunks[decoded.chunks.length-1].line;
    need(sourcePin.source_check_line < first && final.line > last
      && unique(rows,selected.partUploadStatus).line > final.line,
      "complete original interval order from both source gates through final artifact upload");
    const artifact = upload(rows,args.artifact,args.binding,selected,"part",args.index,official);
    return {index:args.index,hex:toHex(decoded.bytes),proof:{
      official,artifact,contract:selected.contractIdentity,index:args.index,offset:p.offset,
      part:expected,whole:b.whole_payload,manifest:whole.identity,
      preparation_artifact:prepared.proof.artifact,log:identity(args.log),
      source_pin:sourcePin,decoded:decoded.proof,complete_original_summary:final.value,
      original_failure_reclassified:false,native_or_Torch_executed:false,application_qualified:false,
      full_PyTorch_rewrite_complete:false,raw_part_received_but_complete_payload_not_yet_claimed:true}};
  }
  function verifiedPreparation(args,selected) {
    need(args.preparation&&typeof args.preparation==="object","complete original successful preparation inputs are required");
    const input=args.preparation;
    need(input.profile===args.profile&&input.contractRaw===args.contractRaw
      &&input.binding?.run===args.binding?.run&&input.binding?.attempt===args.binding?.attempt
      &&input.binding?.head===args.binding?.head,"actual preparation and current consumption bind one receiving run, attempt and immutable head");
    const prepared=receivePreparation(input);
    need(prepared.manifest.raw===args.manifestRaw,"entire current manifest equals the actual decoded successful preparation");
    return prepared;
  }
  function checkedPart(row, index, whole, selected, binding) {
    const b = whole.value, p = b.parts[index], proof = row?.proof;
    need(row && row.index === index && proof && proof.index === index && proof.offset === p.offset,
      "one complete exact original interval and full part receipt");
    same(proof.part,{bytes:p.bytes,sha256:p.sha256},"whole original part receipt");
    same(proof.whole,b.whole_payload,"all original parts bind the entire original payload");
    same(proof.manifest,whole.identity,"all original parts bind the entire original manifest");
    same(proof.contract,selected.contractIdentity,"same complete reviewed receiver contract");
    integer(proof.official?.job,1,Number.MAX_SAFE_INTEGER,"actual complete receiving job identity");
    const a = proof.artifact;
    need(a && a.official_workflow_run_field_present === true
      && a.successful_upload === proof.official.successful_upload,"complete original successful upload branch");
    integer(a.id,1,Number.MAX_SAFE_INTEGER,"actual complete receiving artifact identity");
    fact(a.ZIP,1024*MiB);need(a.ZIP.bytes > 0,"nonempty complete original part artifact");
    const name = selected.artifactPartPrefix + "-" + binding.run + "-" + binding.attempt + "-" + index
      + (a.successful_upload === "retry" ? "-retry" : "");
    need(a.name === name,"complete actual interval artifact name");
    fact(proof.log,512*MiB);need(proof.log.bytes > 0,"complete original interval log identity retained");
    need(proof.source_pin && proof.source_pin.source_workflow.status === selected.pinStatus
      && proof.source_pin.source_check.status === selected.sourceCheckStatus
      && equal(proof.source_pin.source_check.source,selected.expectedSourceProof),
      "both complete original source-admission records retained");
    const decoded = proof.decoded;
    need(decoded && decoded.member === b.payload_member && decoded.role === selected.partRole
      && decoded.original_chunk_characters === 16384
      && decoded.producer_chunk_text_hash_and_roundtrip_fields_present === true
      && decoded.complete_original_chunk_fields_verified === true
      && decoded.complete_base64_and_deflate_extent_verified === true && decoded.Adler32_verified === true
      && decoded.whole_compressed_and_raw_SHA256_verified === true,
      "complete original decoding evidence retained");
    same(decoded.complete_identity,proof.part,"entire decoded original interval agrees with its receipt");
    fact(decoded.compressed_identity,selected.maximumEncodedCharacters);
    need(decoded.compressed_identity.bytes >= 6
      && decoded.chunks === Math.ceil(4*Math.ceil(decoded.compressed_identity.bytes/3)/16384),
      "complete original compressed chunk census retained");
    const official = proof.official;
    need(official.run === binding.run && official.attempt === binding.attempt && official.head === binding.head
      && official.workflow === selected.workflow && typeof official.name === "string" && official.name.length > 0
      && official.conclusion === "success" && official.actual_job_head_field_present === true
      && official.actual_job_attempt_field_present === true && Array.isArray(official.complete_steps),
      "every original interval is from one exact receiving run and successful actual job");
    need(proof.original_failure_reclassified === false && proof.native_or_Torch_executed === false
      && proof.application_qualified === false && proof.full_PyTorch_rewrite_complete === false,
      "transport scope remains unchanged");
    return fromHex(row.hex,proof.part);
  }
  async function originalPart(args,index,whole,selected) {
    const input=await args.getPart(index);
    need(input&&typeof input==="object"&&typeof input.log==="string"
      &&input.profile===args.profile&&input.contractRaw===args.contractRaw
      &&input.manifestRaw===args.manifestRaw&&input.index===index
      &&input.binding?.run===args.binding.run&&input.binding?.attempt===args.binding.attempt
      &&input.binding?.head===args.binding.head&&!Object.hasOwn(input,"proof")&&!Object.hasOwn(input,"hex"),
      "complete original part log and official metadata are required; a mutable cached receipt is not source evidence");
    const row=receivePart({...input,preparation:args.preparation});
    return{row,bytes:checkedPart(row,index,whole,selected,args.binding)};
  }
  async function assembleStream(args) {
    const selected = profile(args.profile), c = contract(args.contractRaw,selected);
    const prepared = verifiedPreparation(args,selected), whole = prepared.manifest, b = whole.value;
    need(typeof args.getPart === "function" && streamingSHA256 && typeof streamingSHA256.create === "function",
      "complete part provider and original bounded-memory SHA256");
    const paths = args.extractPaths || [], wanted = new Set(paths);
    need(Array.isArray(paths) && wanted.size === paths.length
      && [...wanted].every(path => b.files.some(file => file.path === path))
      && (!wanted.size || typeof args.onFile === "function"), "unique whole-file extraction callbacks");
    const totalHash = streamingSHA256.create(), fileProofs = [], partProofs = [];
    const seenJobs = new Set(), seenArtifacts = new Set();
    let fileHash = streamingSHA256.create(), fileIndex = 0, fileBytes = 0, fileHex = [];
    async function finishFile() {
      const file = b.files[fileIndex], actual = fileHash.finish();
      same(actual,{bytes:file.bytes,sha256:file.sha256},"every byte of complete original file " + file.path);
      const proof = {path:file.path,offset:file.offset,identity:actual,
        complete_interval_and_SHA256_verified:true};
      fileProofs.push(proof);
      if (wanted.has(file.path)) await args.onFile({hex:fileHex.join(""),proof:{
        ...proof,manifest:whole.identity,whole_payload_received:false,application_qualified:false,
        original_failure_reclassified:false,native_or_Torch_executed:false}});
      fileIndex++;fileBytes = 0;fileHex = [];fileHash = streamingSHA256.create();
    }
    async function emptyFiles() {
      while (fileIndex < b.files.length && b.files[fileIndex].bytes === 0) await finishFile();
    }
    await emptyFiles();
    for (let index = 0; index < b.parts.length; index++) {
      const {row,bytes} = await originalPart(args,index,whole,selected), part = b.parts[index];
      need(!seenJobs.has(row.proof.official.job) && !seenArtifacts.has(row.proof.artifact.id),
        "distinct complete receiving job and artifact for each original part");
      seenJobs.add(row.proof.official.job);seenArtifacts.add(row.proof.artifact.id);
      totalHash.update(bytes);partProofs.push(row.proof);
      let local = 0;
      while (local < bytes.length) {
        need(fileIndex < b.files.length,"no undeclared byte after complete original file EOF");
        const file = b.files[fileIndex], count = Math.min(bytes.length-local,file.bytes-fileBytes);
        need(count > 0 && file.offset+fileBytes === part.offset+local,
          "complete contiguous original file intervals across part boundaries");
        const slice = bytes.subarray(local,local+count);fileHash.update(slice);
        if (wanted.has(file.path)) fileHex.push(toHex(slice));
        local += count;fileBytes += count;
        if (fileBytes === file.bytes) { await finishFile();await emptyFiles(); }
      }
    }
    await emptyFiles();
    need(fileIndex === b.files.length && fileBytes === 0 && partProofs.length === b.parts.length,
      "all original complete files and planned parts reached exact EOF");
    same(totalHash.finish(),b.whole_payload,"whole original flat payload SHA256 and complete EOF");
    return {manifest:whole.identity,whole:b.whole_payload,preparation:prepared.proof,
      parts:partProofs,complete_files:fileProofs,
      layout:"original-flat-complete-file-stream",whole_payload_received:true,
      all_declared_part_and_file_intervals_verified:true,all_raw_binary_bytes_streamed:true,
      bounded_memory_assembly:true,whole_payload_materialized_at_once:false,
      extracted_complete_paths:[...wanted],original_failure_reclassified:false,
      native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false};
  }
  async function readCompleteFile(args) {
    const selected = profile(args.profile), c = contract(args.contractRaw,selected);
    const prepared = verifiedPreparation(args,selected), whole = prepared.manifest, b = whole.value;
    const file = b.files.find(row => row.path === args.path);
    need(file && typeof args.getPart === "function",
      "one exact complete original file and complete covering-part provider");
    const begin = file.offset, end = begin+file.bytes, hash = streamingSHA256.create(), hex = [], parts = [];
    let at = begin;const seenJobs = new Set(), seenArtifacts = new Set();
    for (const p of b.parts.filter(p => end > begin && p.offset < end && p.offset+p.bytes > begin)) {
      const {row,bytes} = await originalPart(args,p.index,whole,selected);
      need(!seenJobs.has(row.proof.official.job) && !seenArtifacts.has(row.proof.artifact.id),
        "distinct actual receiving jobs/artifacts for complete covering intervals");
      seenJobs.add(row.proof.official.job);seenArtifacts.add(row.proof.artifact.id);
      const left = Math.max(begin,p.offset), right = Math.min(end,p.offset+p.bytes);
      need(left === at && right > left,"every whole-file byte covered exactly once by authenticated complete parts");
      const slice = bytes.subarray(left-p.offset,right-p.offset);hash.update(slice);hex.push(toHex(slice));
      at = right;parts.push(row.proof);
    }
    need(at === end,"complete original file EOF");
    const expected = {bytes:file.bytes,sha256:file.sha256};
    same(hash.finish(),expected,"entire original selected-file SHA256");
    return {hex:hex.join(""),proof:{path:file.path,identity:expected,manifest:whole.identity,
      whole_payload_identity:b.whole_payload,preparation:prepared.proof,complete_covering_parts:parts,
      whole_file_bytes_received_and_SHA256_verified:true,whole_payload_received:false,
      bytes_outside_this_file_interpreted:false,original_failure_reclassified:false,
      native_or_Torch_executed:false,application_qualified:false,full_PyTorch_rewrite_complete:false}};
  }
  return Object.freeze({profiles, records, decodeChunks,
    validateManifest: args => {const selected=profile(args.profile);return manifest(args.manifestRaw,selected,contract(args.contractRaw,selected));},
    receivePreparation, receivePart, assembleStream, readCompleteFile, toHex, fromHex});
}
