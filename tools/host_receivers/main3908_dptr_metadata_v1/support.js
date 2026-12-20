function createDptrMetadataSupport(U, parseJSON, UTF8, gitBlobSha) {
  "use strict";
  let checks = 0;
  function need(ok, why) { checks++; if (!ok) throw Error("fixed dptr metadata: " + why); }
  function keys(value, wanted, why) {
    need(value && typeof value === "object" && !Array.isArray(value), why + " object");
    need(Object.keys(value).sort().join("\0") === wanted.slice().sort().join("\0"), why + " exact fields");
  }
  function marker(v, key) { return v && typeof v === "object" && !Array.isArray(v) && Object.keys(v).length === 1 && typeof v[key] === "string"; }
  function compareStrings(a, b) {
    const x = Array.from(a), y = Array.from(b);
    for (let i = 0; i < Math.min(x.length, y.length); i++) { const d = x[i].codePointAt(0) - y[i].codePointAt(0); if (d) return d; }
    return x.length - y.length;
  }
  function quote(s) {
    return JSON.stringify(s).replace(/[\u007f-\uffff]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
  }
  function canonical(v) {
    if (v === null) return "null";
    if (typeof v === "string") return quote(v);
    if (typeof v === "boolean") return String(v);
    if (typeof v === "number") { need(Number.isSafeInteger(v), "only safe direct integer JSON numbers"); return Object.is(v, -0) ? "0" : String(v); }
    if (marker(v, "exact_integer")) { need(/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer), "exact integer lexical form"); return v.exact_integer; }
    if (marker(v, "exact_decimal")) { need(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(v.exact_decimal), "exact finite decimal lexical form"); return v.exact_decimal; }
    need(!marker(v, "exact_number"), "nonfinite numeric values refused");
    if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
    need(v && typeof v === "object", "complete JSON value");
    return "{" + Object.keys(v).sort(compareStrings).map(k => quote(k) + ":" + canonical(v[k])).join(",") + "}";
  }
  function same(a, b, why) { need(canonical(a) === canonical(b), why); }
  function integer(v, lo, hi, why) { need(Number.isSafeInteger(v) && v >= lo && v <= hi, why); return v; }
  function exactInteger(v, why) {
    if (Number.isSafeInteger(v)) return BigInt(v);
    need(marker(v, "exact_integer") && /^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer), why + " lossless integer");
    return BigInt(v.exact_integer);
  }
  function fact(v, maximum, why) {
    keys(v, ["bytes", "sha256"], why);
    integer(v.bytes, 0, maximum, why + " complete bytes");
    need(typeof v.sha256 === "string" && /^[0-9a-f]{64}$/.test(v.sha256), why + " complete SHA256");
    return v;
  }
  function relative(path, why) {
    need(typeof path === "string" && path.length > 0 && !path.startsWith("/") && !path.includes("\\") && !path.includes("\0") && path.split("/").every(p => p !== "" && p !== "." && p !== ".."), why + " canonical relative path");
    UTF8.encode(path);
    return path;
  }
  function absolute(path, why) {
    need(typeof path === "string" && path.startsWith("/") && path.length > 1 && !path.includes("\\") && !path.includes("\0") && path.slice(1).split("/").every(p => p !== "" && p !== "." && p !== ".."), why + " canonical absolute path");
    return path;
  }
  function physical(v, size, why, independent = false) {
    const fields = ["st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"];
    keys(v, fields, why);
    const ints = Object.fromEntries(fields.map(k => [k, exactInteger(v[k], why + "/" + k)]));
    for (const k of ["st_dev", "st_ino", "st_mode", "st_size", "st_nlink"]) need(ints[k] >= 0n, why + " nonnegative " + k);
    need((ints.st_mode & 61440n) === 32768n && ints.st_size === BigInt(size), why + " regular mode and complete size");
    need(independent ? ints.st_nlink === 1n : ints.st_nlink >= 1n, why + " original link count");
    return ints;
  }
  function parse(raw, why) {
    need(typeof raw === "string", why + " complete JSON text");
    const got = parseJSON(raw);
    need(got && got.stats.complete_parse === true && got.stats.duplicate_keys_rejected === true && got.stats.all_unsafe_numeric_lexemes_preserved === true, why + " lossless whole parse");
    need(got.stats.exact_nonfinite_number_tokens === 0, why + " finite original numbers");
    return got;
  }
  function whole(raw, expected, why) {
    need(typeof raw === "string" || raw instanceof Uint8Array, why + " whole text or bytes");
    same(U.identity(raw), {bytes:expected.bytes, sha256:expected.sha256}, why + " whole SHA256 and byte length");
    if (expected.blob_sha !== undefined) need(gitBlobSha(raw, U) === expected.blob_sha, why + " complete Git blob identity");
    return raw;
  }
  function clone(value) { return parse(canonical(value), "complete value clone").value; }
  function error(err) { return {name:String(err && err.name || "Error"),message:String(err && err.message || err),stack:String(err && err.stack || "")}; }
  function snapshot() { return {checks}; }
  return Object.freeze({need,keys,marker,compareStrings,quote,canonical,same,integer,exactInteger,fact,relative,absolute,physical,parse,whole,clone,error,snapshot});
}
