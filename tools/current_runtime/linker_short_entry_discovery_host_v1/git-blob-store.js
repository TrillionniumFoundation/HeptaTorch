function createGitBlobEnvelopeStore(io, identity, codec, parseJSON) {
  "use strict";
  const schema = "heptatorch.complete-byte-git-blob-envelope.v1";
  const need = (ok, message) => { if (!ok) throw new Error(message); };
  need(io && typeof io.createTextBlob === "function" && typeof io.readTextBlob === "function",
    "immutable complete text blob create and full readback callbacks");
  need(typeof identity === "function" && codec && typeof codec.decodeBase64 === "function"
    && typeof parseJSON === "function", "whole reviewed byte identity, codec, and strict parser");
  const same = (a,b) => a.bytes === b.bytes && a.sha256 === b.sha256;
  function fact(value, maximum) {
    need(value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join(",") === "bytes,sha256"
      && Number.isSafeInteger(value.bytes) && value.bytes >= 0 && value.bytes <= maximum
      && typeof value.sha256 === "string" && /^[0-9a-f]{64}$/.test(value.sha256),
      "exact complete byte identity");
    return value;
  }
  function path(value) {
    need(typeof value === "string" && value.length > 0 && !value.includes("\\") && !value.includes("\0")
      && value.split("/").every(part => part !== "" && part !== "." && part !== ".."),
      "exact relative evidence name");
    return value;
  }
  function encode(bytes) {
    need(bytes instanceof Uint8Array && bytes.length <= 268435456, "bounded complete raw bytes");
    const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const pieces = [];
    let piece = "";
    for (let at = 0; at < bytes.length; at += 3) {
      const a = bytes[at], hasB = at + 1 < bytes.length, hasC = at + 2 < bytes.length;
      const b = hasB ? bytes[at + 1] : 0, c = hasC ? bytes[at + 2] : 0;
      piece += alphabet[a >> 2] + alphabet[((a & 3) << 4) | (b >> 4)]
        + (hasB ? alphabet[((b & 15) << 2) | (c >> 6)] : "=")
        + (hasC ? alphabet[c & 63] : "=");
      if (piece.length >= 16384) { pieces.push(piece); piece = ""; }
    }
    if (piece) pieces.push(piece);
    return pieces.join("");
  }
  async function saveBytes(name, bytes) {
    path(name);
    const raw = identity(bytes), encoded = encode(bytes);
    const content = JSON.stringify({schema, path:name, encoding:"base64",
      raw_identity:raw, encoded}) + "\n";
    const blob = await io.createTextBlob(content);
    need(typeof blob === "string" && /^[0-9a-f]{40}$/.test(blob), "actual immutable Git text blob SHA");
    return {schema, path:name, blob, storage_encoding:"base64-json-envelope",
      raw_identity:raw, envelope_identity:identity(content)};
  }
  async function readSavedBytes(token) {
    need(token && typeof token === "object" && !Array.isArray(token)
      && Object.keys(token).sort().join(",") === "blob,envelope_identity,path,raw_identity,schema,storage_encoding"
      && token.schema === schema && token.storage_encoding === "base64-json-envelope"
      && typeof token.blob === "string" && /^[0-9a-f]{40}$/.test(token.blob),
      "exact saved immutable whole-byte token");
    path(token.path); fact(token.raw_identity,268435456); fact(token.envelope_identity,357914942);
    const text = await io.readTextBlob(token.blob);
    need(typeof text === "string" && same(identity(text), token.envelope_identity),
      "entire immutable encoded envelope readback");
    const parsed = parseJSON(text), value = parsed.value;
    need(parsed.stats.complete_parse && parsed.stats.duplicate_keys_rejected
      && value && typeof value === "object" && !Array.isArray(value)
      && Object.keys(value).sort().join(",") === "encoded,encoding,path,raw_identity,schema"
      && value.schema === schema && value.path === token.path && value.encoding === "base64",
      "complete strict original envelope fields");
    fact(value.raw_identity,268435456);
    need(same(value.raw_identity,token.raw_identity)
      && typeof value.encoded === "string"
      && value.encoded.length === 4 * Math.ceil(token.raw_identity.bytes / 3),
      "exact original raw and encoded byte lengths");
    const bytes = codec.decodeBase64(value.encoded);
    need(same(identity(bytes),token.raw_identity), "every original raw byte identity after strict base64 decoding");
    return bytes;
  }
  return Object.freeze({saveBytes, readSavedBytes});
}
