function createWholePayloadReceiver(identity, codec, parseJSON) {
  "use strict";
  const MiB = 1048576;
  const profiles = Object.freeze({
    case12: Object.freeze({
      workflow: ".github/workflows/hia-typed3104-payload-parts.yml",
      prepareJob: "complete-payload-manifest",
      partPrefix: "complete-payload-part-",
      artifactPreparePrefix: "typed3104-payload-manifest-",
      artifactPartPrefix: "typed3104-payload-part-",
      pinStatus: "PASS_COMPLETE_PAYLOAD_PART_RECEIVER_SOURCES_AND_WHOLE_INVERSES",
      manifestRole: "complete-original-failure-payload-parts-manifest",
      manifestStatus: "COMPLETE_ORIGINAL_FAILURE_PAYLOAD_PARTS_MANIFEST",
      preparationStatus: "PASS_COMPLETE_TWO_ARTIFACTS_AND_ALL_ORIGINAL_FAILURE_PAYLOAD_BYTES",
      manifestSchema: "heptatorch.typed3104.complete-failure-payload-parts-manifest.v1",
      partRole: "complete-original-failure-payload-byte-interval",
      chunkCharacters: 65536,
      chunkMetadata: false
    }),
    short32: Object.freeze({
      workflow: ".github/workflows/hia-explicit2492-companion-diagnostic-parts.yml",
      prepareJob: "complete-short32-diagnostic-preparation",
      partPrefix: "complete-short32-diagnostic-part-",
      artifactPreparePrefix: "explicit2492-diagnostic-manifest-",
      artifactPartPrefix: "explicit2492-diagnostic-part-",
      pinStatus: "PASS_COMPLETE_SHORT32_DIAGNOSTIC_RECEIVER_SOURCES_AND_WHOLE_INVERSES",
      manifestRole: "complete-original-diagnostic-parts-manifest",
      manifestStatus: "COMPLETE_ORIGINAL_DIAGNOSTIC_PARTS_MANIFEST",
      preparationStatus: "PASS_COMPLETE_RECOVERY_ARTIFACT_AND_ALL_ORIGINAL_DIAGNOSTIC_BYTES",
      manifestSchema: "heptatorch.explicit2492.complete-diagnostic-parts-manifest.v1",
      partRole: "complete-original-child-diagnostic-byte-interval",
      chunkCharacters: 16384,
      chunkMetadata: true
    })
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
    fact(left, 512 * MiB);
    fact(right, 512 * MiB);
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
  function success(run, job, binding, selected, phase, index) {
    need(run && job && binding, "official complete run and job metadata");
    integer(binding.run, 1, Number.MAX_SAFE_INTEGER, "run id");
    integer(binding.attempt, 1, Number.MAX_SAFE_INTEGER, "run attempt");
    integer(job.id, 1, Number.MAX_SAFE_INTEGER, "actual job id");
    need(typeof binding.head === "string" && /^[0-9a-f]{40}$/.test(binding.head),
      "immutable receiving commit");
    need(run.id === binding.run && run.run_attempt === binding.attempt
      && run.head_sha === binding.head && run.path === selected.workflow,
      "exact official receiving run, attempt, immutable head and workflow");
    need(job.run_id === binding.run && job.status === "completed" && job.conclusion === "success",
      "the actual receiving job completed successfully");
    if (job.head_sha !== undefined) need(job.head_sha === binding.head, "actual job head");
    if (job.run_attempt !== undefined) need(job.run_attempt === binding.attempt, "actual job attempt");
    if (binding.job !== undefined) need(job.id === binding.job, "exact selected receiving job id");
    const name = phase === "prepare" ? selected.prepareJob : selected.partPrefix + index;
    need(job.name === name, "exact complete preparation or part job name");
    return {run: run.id, attempt: run.run_attempt, head: run.head_sha, workflow: run.path,
      job: job.id, name: job.name, conclusion: job.conclusion,
      overall_run_status: run.status, overall_run_conclusion: run.conclusion,
      actual_job_head_field_present: job.head_sha !== undefined,
      actual_job_attempt_field_present: job.run_attempt !== undefined};
  }
  function upload(rows, artifact, binding, selected, phase, index) {
    const final = unique(rows, "COMPLETE_REPORT_PART_EVIDENCE_UPLOAD_FINALIZED").value;
    integer(final.artifact_id, 1, Number.MAX_SAFE_INTEGER, "actual finalized artifact id");
    need(typeof final.sha256 === "string" && /^[0-9a-f]{64}$/.test(final.sha256)
      && final.original_failure_reclassified === false, "actual artifact finalization scope");
    need(artifact && artifact.id === final.artifact_id && artifact.expired === false
      && artifact.digest === "sha256:" + final.sha256,
      "official whole finalized artifact identity");
    integer(artifact.size_in_bytes, 1, 512 * MiB, "bounded official prepared/part ZIP extent");
    const prefix = phase === "prepare" ? selected.artifactPreparePrefix
      : selected.artifactPartPrefix + index + "-";
    const name = prefix + binding.run + "-" + binding.attempt;
    need(artifact.name === name || artifact.name === name + "-retry",
      "exact receiving artifact name and attempt");
    if (artifact.workflow_run !== undefined) {
      need(artifact.workflow_run.id === binding.run
        && artifact.workflow_run.head_sha === binding.head, "actual artifact run/head");
    }
    return {id: artifact.id, name: artifact.name,
      ZIP: {bytes: artifact.size_in_bytes, sha256: final.sha256},
      official_workflow_run_field_present: artifact.workflow_run !== undefined};
  }
  function decodeChunks(rows, member, role, expected, format) {
    fact(expected);
    need(format && [16384, 65536].includes(format.chunkCharacters)
      && typeof format.chunkMetadata === "boolean", "exact original producer chunk format");
    const partMember = /^payload-bytes\.bin\.part-\d{3}$/.test(member);
    need(member === "payload-plan.json" || partMember, "one complete manifest or original payload part");
    const fields = ["status", "original_member", "role", "complete_identity", "compressed_identity",
      "encoding", "chunk_index", "chunk_count", "text_offset", "encoded"];
    if (format.chunkMetadata) fields.push("chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip");
    if (partMember) fields.push("whole_payload_identity", "manifest_identity", "part_index",
      "part_count", "part_offset", "part_identity");
    const exactFields = fields.sort().join(",");
    const chunks = rows.filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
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
  function manifest(raw, selected, source) {
    need(typeof raw === "string", "complete manifest text");
    const parsed = parseJSON(raw);
    need(parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected,
      "strict whole manifest JSON");
    const value = parsed.value;
    need(value.schema === selected.manifestSchema && source
      && value.source_run === source.run && value.source_head === source.head
      && value.source_artifact === source.artifact,
      "exact original manifest schema and successful evidence source");
    same(value.source_zip, source.ZIP, "whole original source ZIP binding");
    need(value.original_failure_reclassified === false && value.failed_poststate_inferred === false
      && value.native_or_Torch_executed === false, "original failed-run scope remains unchanged");
    const bundle = value.complete_payload;
    need(bundle && bundle.member === "payload-bytes.bin" && bundle.part_bytes === MiB,
      "whole original binary bundle and exact unchanged one-MiB partition");
    fact(bundle.identity);
    need(bundle.identity.bytes > 0, "nonempty whole payload");
    integer(bundle.part_count, 1, 64, "complete bounded part count");
    need(bundle.part_count === Math.ceil(bundle.identity.bytes / MiB)
      && Array.isArray(bundle.parts) && bundle.parts.length === bundle.part_count,
      "exact whole-bundle part census");
    let offset = 0;
    for (let index = 0; index < bundle.parts.length; index++) {
      const part = bundle.parts[index];
      need(Object.keys(part).sort().join(",") === "bytes,index,offset,sha256"
        && part.index === index && part.offset === offset
        && part.bytes === Math.min(MiB, bundle.identity.bytes - offset),
        "complete contiguous exact-sized original parts");
      fact({bytes: part.bytes, sha256: part.sha256});
      offset += part.bytes;
    }
    need(offset === bundle.identity.bytes, "part intervals reach exact whole EOF");
    need(Array.isArray(bundle.files) && bundle.files.length > 0 && bundle.files.length <= 65536,
      "complete original file census");
    offset = 0;
    const seen = new Set(), roles = Object.create(null);
    for (const file of bundle.files) {
      need(Object.keys(file).sort().join(",") === "bundle_offset,identity,path,role",
        "exact original file interval fields");
      relative(file.path);
      need(!seen.has(file.path) && typeof file.role === "string" && file.role.length > 0
        && file.bundle_offset === offset, "unique full file and contiguous exact interval");
      fact(file.identity);
      need(value.complete_artifact_payloads && Object.hasOwn(value.complete_artifact_payloads, file.path),
        "every full bundled file exists in the whole prepared archive inventory");
      same(value.complete_artifact_payloads[file.path], file.identity,
        "complete original file remains bound to the whole archive inventory");
      seen.add(file.path);
      roles[file.role] = (roles[file.role] || 0) + 1;
      offset += file.identity.bytes;
      need(offset <= bundle.identity.bytes, "no file interval beyond the full bundle");
    }
    need(offset === bundle.identity.bytes, "every byte belongs to a complete original file");
    return {value, raw, identity: identity(raw), parse_stats: parsed.stats,
      census: {files: bundle.files.length, parts: bundle.part_count,
        whole: bundle.identity, roles}};
  }
  function pin(rows, selected) {
    const row = unique(rows, selected.pinStatus).value;
    need(row.complete_files === 12 && row.native_executed === false,
      "whole committed receiver sources were actually checked in this job");
    return row;
  }
  function receivePreparation(args) {
    const selected = profile(args.profile);
    const official = success(args.run, args.job, args.binding, selected, "prepare");
    const rows = records(args.log);
    const sourcePin = pin(rows, selected);
    const marker = unique(rows, selected.manifestStatus).value;
    const final = unique(rows, selected.preparationStatus).value;
    const decoded = decodeChunks(rows, "payload-plan.json", selected.manifestRole,
      marker.manifest_identity, selected);
    const text = codec.ascii(decoded.bytes);
    const result = manifest(text, selected, args.source);
    same(result.identity, marker.manifest_identity, "whole emitted original manifest");
    same(marker.whole_payload, result.value.complete_payload.identity, "manifest marker whole payload");
    same(final.whole_payload, result.value.complete_payload.identity, "final complete payload identity");
    need(marker.part_count === result.census.parts && final.part_count === result.census.parts
      && final.original_failure_reclassified === false && final.native_or_Torch_executed === false,
      "complete original preparation counts and unchanged failure status");
    if (args.profile === "case12") {
      need(final.whole_Owners === 3 && final.original_stream_files === 6
        && final.recipes === 16 && final.reference_rows === 16 && final.HIA_functions === 44
        && result.census.files === 87, "whole fixed case12 Owner/stream/recipe/reference/HIA population");
    } else {
      need(final.complete_files === result.census.files, "whole diagnostic original file count");
    }
    const artifact = upload(rows, args.artifact, args.binding, selected, "prepare");
    return {manifest: result, proof: {official, artifact, log: identity(args.log),
      source_pin: sourcePin, complete_manifest: result.identity, decoded: decoded.proof,
      complete_payload: result.census, actual_payload_bytes_received: false,
      original_failure_reclassified: false, native_or_Torch_executed: false}};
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
  function receivePart(args) {
    const selected = profile(args.profile);
    integer(args.index, 0, 63, "one bounded original part index");
    const official = success(args.run, args.job, args.binding, selected, "part", args.index);
    const whole = manifest(args.manifestRaw, selected, args.source);
    const bundle = whole.value.complete_payload;
    need(args.index < bundle.parts.length, "part is declared by the whole preparation");
    const part = bundle.parts[args.index];
    const expected = {bytes: part.bytes, sha256: part.sha256};
    const rows = records(args.log), sourcePin = pin(rows, selected);
    const final = unique(rows, "PASS_COMPLETE_PREPARATION_ARCHIVE_AND_ORIGINAL_PAYLOAD_PART").value;
    need(final.index === args.index && final.part.index === part.index
      && final.part.offset === part.offset && final.original_failure_reclassified === false
      && final.native_or_Torch_executed === false, "exact complete original part receipt");
    same({bytes: final.part.bytes, sha256: final.part.sha256}, expected, "whole final part");
    same(final.whole_payload, bundle.identity, "whole final original payload");
    same(final.manifest_identity, whole.identity, "whole final preparation manifest");
    const member = "payload-bytes.bin.part-" + String(args.index).padStart(3, "0");
    const decoded = decodeChunks(rows, member, selected.partRole, expected, selected);
    for (const {value} of decoded.chunks) {
      need(value.part_index === args.index && value.part_count === bundle.part_count
        && value.part_offset === part.offset, "every binary chunk has the same exact original interval");
      same(value.part_identity, expected, "complete chunk part identity");
      same(value.whole_payload_identity, bundle.identity, "every chunk binds the complete payload");
      same(value.manifest_identity, whole.identity, "every chunk binds the exact whole manifest");
    }
    const artifact = upload(rows, args.artifact, args.binding, selected, "part", args.index);
    return {index: args.index, hex: toHex(decoded.bytes), proof: {official, artifact,
      index: args.index, offset: part.offset, part: expected, whole: bundle.identity,
      manifest: whole.identity, log: identity(args.log), source_pin: sourcePin,
      decoded: decoded.proof, original_failure_reclassified: false,
      raw_part_received_but_complete_payload_not_yet_claimed: true}};
  }
  function assemble(args) {
    const selected = profile(args.profile);
    const whole = manifest(args.manifestRaw, selected, args.source);
    const bundle = whole.value.complete_payload;
    need(Array.isArray(args.parts) && args.parts.length === bundle.part_count,
      "all complete original parts are required before any payload interpretation");
    const bytes = new Uint8Array(bundle.identity.bytes), ordered = [...args.parts].sort((a,b) => a.index-b.index);
    for (let index = 0; index < ordered.length; index++) {
      const row = ordered[index], part = bundle.parts[index], proof = row.proof;
      need(row.index === index && proof.index === index && proof.offset === part.offset,
        "every original part appears exactly once at its declared interval");
      same(proof.part, {bytes: part.bytes, sha256: part.sha256}, "whole original part receipt");
      same(proof.whole, bundle.identity, "all parts bind this one whole payload");
      same(proof.manifest, whole.identity, "all parts bind this one whole manifest");
      need(proof.official.run === args.binding.run && proof.official.attempt === args.binding.attempt
        && proof.official.head === args.binding.head && proof.official.workflow === selected.workflow
        && proof.official.name === selected.partPrefix + index && proof.official.conclusion === "success",
        "all parts came from the same immutable successful receiving jobs");
      bytes.set(fromHex(row.hex, proof.part), part.offset);
    }
    same(identity(bytes), bundle.identity, "complete reassembled original binary payload SHA256 and EOF");
    const files = [];
    for (const file of bundle.files) {
      const begin = file.bundle_offset, end = begin + file.identity.bytes;
      same(identity(bytes.subarray(begin,end)), file.identity,
        "all bytes of complete original file " + file.path);
      files.push({path: file.path, role: file.role, offset: begin, identity: file.identity,
        complete_interval_and_SHA256_verified: true});
    }
    return {hex: toHex(bytes), proof: {manifest: whole.identity, whole: bundle.identity,
      parts: ordered.map(row => row.proof), complete_files: files,
      all_declared_part_and_file_intervals_verified: true, all_raw_binary_bytes_reassembled: true,
      partial_payload_interpretation: false, original_failure_reclassified: false,
      native_or_Torch_executed: false, runtime_qualified: false}};
  }
  return Object.freeze({profiles, records, decodeChunks, validateManifest: manifest,
    receivePreparation, receivePart, assemble, toHex, fromHex});
}
