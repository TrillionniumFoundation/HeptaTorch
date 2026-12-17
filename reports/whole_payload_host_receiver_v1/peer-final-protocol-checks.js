function runWholePayloadReceiverPeerChecks(R, identity, codec, actualPreparationArgs, actualPartArgs) {
  "use strict";
  const clone = value => JSON.parse(JSON.stringify(value));
  const outcomes = [];
  function need(value, message) { if (!value) throw new Error(message); }
  function refuse(name, operation, expectedMessage) {
    let error = null;
    try { operation(); } catch (caught) { error = String(caught); }
    need(error !== null, "unexpected acceptance: " + name);
    if (expectedMessage) need(error.includes(expectedMessage), "wrong rejection boundary: " + name + ": " + error);
    outcomes.push({name, rejected: true, error});
  }
  const preparation = R.receivePreparation(actualPreparationArgs);
  const part = R.receivePart(actualPartArgs);
  const rows = R.records(actualPartArgs.log).filter(row => row.value.status === "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
  const expected = part.proof.part;
  const member = "payload-bytes.bin.part-001";
  function decoded(mutator, format = R.profiles.case12, rawFact = expected) {
    const copy = clone(rows); mutator(copy);
    return R.decodeChunks(copy, member, format.partRole, rawFact, format);
  }
  refuse("case12_rejects_forged_short32_metadata", () => decoded(copy => {
    for (const row of copy) {
      row.value.chunk_text_sha256 = identity(row.value.encoded).sha256;
      row.value.complete_zlib_EOF_and_byte_roundtrip = true;
    }
  }), "every original chunk field retained exactly");
  refuse("case12_rejects_unknown_chunk_field", () => decoded(copy => { copy[0].value.unknown = 1; }),
    "every original chunk field retained exactly");
  refuse("case12_rejects_missing_chunk_field", () => decoded(copy => { delete copy[0].value.role; }),
    "every original chunk field retained exactly");
  refuse("case12_rejects_missing_chunk", () => decoded(copy => { copy.pop(); }), "complete chunk census");
  refuse("case12_rejects_duplicate_chunk", () => decoded(copy => { copy.push(clone(copy[0])); }), "complete chunk census");
  refuse("case12_rejects_reversed_chunk_order", () => decoded(copy => { copy.reverse(); }),
    "exact original chunk order");
  refuse("case12_rejects_gap_in_encoded_offset", () => decoded(copy => { copy[1].value.text_offset++; }),
    "exact original chunk order");
  refuse("case12_rejects_repartition_with_identical_whole_encoded_bytes", () => decoded(copy => {
    const tail = copy[0].value.encoded.slice(-4);
    copy[0].value.encoded = copy[0].value.encoded.slice(0, -4);
    copy[1].value.encoded = tail + copy[1].value.encoded;
    copy[1].value.text_offset -= 4;
  }), "exact complete original producer chunk interval");
  refuse("case12_rejects_changed_encoded_byte", () => decoded(copy => {
    const old = copy[0].value.encoded; copy[0].value.encoded = (old[0] === "A" ? "B" : "A") + old.slice(1);
  }), "whole compressed SHA256 and extent");
  refuse("case12_rejects_changed_compressed_identity", () => decoded(copy => {
    for (const row of copy) row.value.compressed_identity.sha256 = "0".repeat(64);
  }), "whole compressed SHA256 and extent");
  refuse("case12_rejects_changed_complete_raw_identity", () => {
    const rawFact = {...expected, sha256: "0".repeat(64)};
    return decoded(copy => { for (const row of copy) row.value.complete_identity = clone(rawFact); }, R.profiles.case12, rawFact);
  }, "whole uncompressed SHA256 and extent");

  // Protocol-only positive fixture: the actual case12 compressed stream is resegmented
  // into the exact short32 wire format. This is not a short32 execution or an actual short32 log.
  const encoded = rows.map(row => row.value.encoded).join("");
  const shortRows = [];
  const shortCount = Math.ceil(encoded.length / R.profiles.short32.chunkCharacters);
  for (let offset = 0, index = 0; offset < encoded.length; offset += R.profiles.short32.chunkCharacters, index++) {
    const row = clone(rows[0]);
    const text = encoded.slice(offset, offset + R.profiles.short32.chunkCharacters);
    row.value = {...row.value, role: R.profiles.short32.partRole, chunk_index:index, chunk_count:shortCount,
      text_offset:offset, encoded:text, chunk_text_sha256:identity(text).sha256,
      complete_zlib_EOF_and_byte_roundtrip:true};
    shortRows.push(row);
  }
  function shortDecoded(mutator) {
    const copy=clone(shortRows); mutator(copy);
    return R.decodeChunks(copy, member, R.profiles.short32.partRole, expected, R.profiles.short32);
  }
  const synthetic = shortDecoded(() => {});
  need(JSON.stringify(identity(synthetic.bytes)) === JSON.stringify(expected), "synthetic profile decode preserves exact source bytes");
  refuse("short32_rejects_missing_chunk_text_hash", () => shortDecoded(copy => {
    delete copy[0].value.chunk_text_sha256;
  }), "every original chunk field retained exactly");
  refuse("short32_rejects_wrong_chunk_text_hash", () => shortDecoded(copy => {
    copy[0].value.chunk_text_sha256 = "0".repeat(64);
  }), "whole original chunk text SHA256");
  refuse("short32_rejects_roundtrip_false", () => shortDecoded(copy => {
    copy[0].value.complete_zlib_EOF_and_byte_roundtrip = false;
  }), "whole original chunk text SHA256");
  refuse("short32_rejects_roundtrip_integer_one", () => shortDecoded(copy => {
    copy[0].value.complete_zlib_EOF_and_byte_roundtrip = 1;
  }), "whole original chunk text SHA256");
  refuse("short32_rejects_64KiB_chunk_population", () => {
    const copy = clone(rows);
    for (const row of copy) {
      row.value.role = R.profiles.short32.partRole;
      row.value.chunk_text_sha256 = identity(row.value.encoded).sha256;
      row.value.complete_zlib_EOF_and_byte_roundtrip = true;
    }
    return R.decodeChunks(copy, member, R.profiles.short32.partRole, expected, R.profiles.short32);
  }, "exact original producer chunk-size population");

  refuse("rejects_failed_part_job_even_with_success_log", () => {
    const args = clone(actualPartArgs); args.job.conclusion="failure"; return R.receivePart(args);
  }, "the actual receiving job completed successfully");
  refuse("rejects_wrong_part_job_head", () => {
    const args = clone(actualPartArgs); args.job.head_sha="0".repeat(40); return R.receivePart(args);
  }, "actual job head");
  refuse("rejects_wrong_run_attempt", () => {
    const args = clone(actualPartArgs); args.run.run_attempt++; return R.receivePart(args);
  }, "exact official receiving run, attempt, immutable head and workflow");
  refuse("rejects_wrong_workflow_path", () => {
    const args = clone(actualPartArgs); args.run.path="other.yml"; return R.receivePart(args);
  }, "exact official receiving run, attempt, immutable head and workflow");
  refuse("rejects_wrong_official_artifact_digest", () => {
    const args = clone(actualPartArgs); args.artifact.digest="sha256:"+"0".repeat(64); return R.receivePart(args);
  }, "official whole finalized artifact identity");
  refuse("rejects_missing_complete_manifest_inventory_file", () => {
    const manifest=JSON.parse(actualPartArgs.manifestRaw), file=manifest.complete_payload.files[0];
    delete manifest.complete_artifact_payloads[file.path];
    return R.validateManifest(JSON.stringify(manifest), R.profiles.case12, actualPartArgs.source);
  }, "every full bundled file exists in the whole prepared archive inventory");
  refuse("rejects_changed_manifest_file_offset", () => {
    const manifest=JSON.parse(actualPartArgs.manifestRaw); manifest.complete_payload.files[1].bundle_offset++;
    return R.validateManifest(JSON.stringify(manifest), R.profiles.case12, actualPartArgs.source);
  }, "unique full file and contiguous exact interval");
  refuse("rejects_partial_bundle_assembly", () => R.assemble({
    profile:"case12",manifestRaw:actualPartArgs.manifestRaw,source:actualPartArgs.source,
    binding:actualPartArgs.binding,parts:[part]
  }), "all complete original parts are required");
  refuse("rejects_six_duplicate_part1_receipts", () => R.assemble({
    profile:"case12",manifestRaw:actualPartArgs.manifestRaw,source:actualPartArgs.source,
    binding:actualPartArgs.binding,parts:Array.from({length:6},()=>part)
  }), "every original part appears exactly once");
  refuse("rejects_changed_stored_part_hex", () => {
    const last=part.hex.at(-1), hex=part.hex.slice(0,-1)+(last==="0"?"1":"0");
    return R.fromHex(hex,expected);
  }, "whole stored binary bytes");
  refuse("rejects_duplicate_JSON_keys", () => R.records('{"status":"one","status":"two"}\n'),
    "duplicate JSON object key");

  const compressed = codec.decodeBase64(encoded);
  const extra = new Uint8Array(compressed.length+1);
  extra.set(compressed.subarray(0,compressed.length-4));
  extra[compressed.length-4]=0;
  extra.set(compressed.subarray(compressed.length-4),compressed.length-3);
  refuse("codec_rejects_added_byte_between_complete_DEFLATE_and_Adler32", () => codec.inflateZlib(extra, expected.bytes),
    "whole deflate extent");
  const wrongAdler = compressed.slice(); wrongAdler[wrongAdler.length-1]^=1;
  refuse("codec_rejects_incorrect_Adler32", () => codec.inflateZlib(wrongAdler, expected.bytes), "Adler32");
  refuse("codec_rejects_noncanonical_base64_padding_bits", () => codec.decodeBase64("AB=="), "base64 padding bits2");
  const unsafe = R.records('{"status":"source-only-parser-probe","value":18446744073709551615}\n');
  need(unsafe[0].value.value.exact_integer==="18446744073709551615","whole unsafe integer lexeme retained");
  return {
    execution_kind:"pure JavaScript receiver/protocol verification; no Python/native/Torch/artifact execution",
    actual_preparation:preparation.proof, actual_part:part.proof,
    actual_manifest_byte_identity:preparation.manifest.identity,
    actual_manifest_byte_equality:preparation.manifest.raw===actualPartArgs.manifestRaw,
    actual_case12_chunk_characters:rows.map(row=>row.value.encoded.length),
    actual_case12_chunk_keys:Object.keys(rows[0].value).sort(),
    short32_protocol_only_fixture:{
      source:"actual case12 complete compressed stream; resegmented in JS solely to exercise frozen short32 chunk protocol",
      actual_short32_execution:false,
      chunk_characters:shortRows.map(row=>row.value.encoded.length),
      compressed_identity:synthetic.proof.compressed_identity,
      decoded_identity:identity(synthetic.bytes),proof:synthetic.proof
    },
    negative_count:outcomes.length, negatives:outcomes,
    unsafe_integer_probe:{literal:"18446744073709551615",retained:unsafe[0].value.value},
    complete_six_part_payload_received:false, partial_Owner_interpreted:false, native_qualification:false
  };
}