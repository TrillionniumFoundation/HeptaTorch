function createMain3908Window10SavedStreamVerifier(identity,codec){
"use strict";
const MiB=1024*1024;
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
function verifySavedChunks(rows, member, role, expected, format, savedBytes) {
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
    need(savedBytes instanceof Uint8Array, "whole verified saved arbitrary bytes");
    const bytes = savedBytes;
    same(identity(bytes), expected, "whole uncompressed SHA256 and extent");
    return {bytes, chunks, proof: {member, role, complete_identity: expected,
      compressed_identity: first.compressed_identity, chunks: chunks.length,
      original_chunk_characters: format.chunkCharacters,
      producer_chunk_text_hash_and_roundtrip_fields_present: true,
      complete_original_chunk_fields_verified: true,
      complete_base64_extent_verified: true, saved_raw_SHA256_verified: true,
      zlib_inflate_called: false, original_prior_deflate_proof_not_reissued: true,
      whole_compressed_and_raw_SHA256_verified: true}};
  }
return Object.freeze({verifySavedChunks});
}
