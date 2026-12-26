"use strict";
return async function persistActualOriginalBodies(result, IO, H, prefix, onSeal) {
  const keys = ["blob_sha", "bytes", "sha256"], partLimit = 400000;
  function need(ok, message) { if (!ok) throw Error("original-body-persistence: " + message); }
  function sameID(a,b) { return !!a && !!b && keys.every(k => a[k] === b[k]); }
  function exactJSON(value) { return JSON.stringify(value, (k,v) => typeof v === "bigint" ? {"__exact_decimal_integer__":v.toString()} : v, 2) + "\n"; }
  need(result && result.finding && Array.isArray(result.finding.roles) &&
       typeof result.getWhole === "function" && typeof result.getCompleteColdReport === "function",
       "original unchanged reader result and both accessors");
  need(typeof prefix === "string" && prefix.endsWith("/") && typeof onSeal === "function",
       "fixed storage prefix and immediate physical-pin journal");
  const allPins = [], byIdentity = new Map(), rows = [], byRole = new Map();
  async function part(path, raw, context) {
    const identity = H.identity(raw), key = identity.blob_sha + ":" + identity.bytes + ":" + identity.sha256;
    need(identity.bytes <= partLimit, "physical UTF8 part limit");
    let pin;
    if (byIdentity.has(key)) pin = {path, ...identity};
    else {
      pin = await IO.put(path, raw);
      need(pin.path === path && sameID(pin,identity), "whole physical CREATE readback identity");
      byIdentity.set(key, pin);
    }
    allPins.push(pin);
    await onSeal({kind:"physical-part", context, pin, reused_identical_blob:byIdentity.get(key).path !== path});
    return pin;
  }
  async function body(label, raw, originalIdentity, encoding, source) {
    need(typeof raw === "string" && originalIdentity && Number.isSafeInteger(originalIdentity.bytes) &&
         originalIdentity.bytes >= 0, "complete body including empty UTF8");
    const carrierIdentity = encoding === "base64" ? H.identity(raw) : originalIdentity;
    const parts = [];
    let start = 0, cursor = 0, bufferedBytes = 0, offset = 0;
    async function seal(end) {
      const text = raw.slice(start,end);
      const pin = await part(prefix + "bodies/" + label + "/" + String(parts.length).padStart(4,"0") +
        (encoding === "base64" ? ".base64.txt" : ".utf8.txt"), text, {label, ordinal:parts.length, byte_offset:offset});
      need(pin.bytes === bufferedBytes, "codepoint-safe part byte count");
      parts.push({ordinal:parts.length, byte_offset:offset, pin});
      offset += pin.bytes; start = end; bufferedBytes = 0;
    }
    while (cursor < raw.length) {
      const cp = raw.codePointAt(cursor), width = cp > 65535 ? 2 : 1;
      const bytes = cp <= 127 ? 1 : cp <= 2047 ? 2 : cp <= 65535 ? 3 : 4;
      if (bufferedBytes + bytes > partLimit) await seal(cursor);
      bufferedBytes += bytes; cursor += width;
    }
    if (start < raw.length || parts.length === 0) await seal(raw.length);
    need(offset === carrierIdentity.bytes, "entire carrier preserved without changed LF or whitespace");
    return {source_accessor:source, original_identity:originalIdentity, storage_encoding:encoding,
      carrier_identity:carrierIdentity, carrier_bytes:offset, physical_part_limit:partLimit,
      parts, complete_original_preserved:true, logical_whole_blob_not_created:true};
  }
  for (let n=0;n<result.finding.roles.length;n++) {
    const fact = result.finding.roles[n];
    if (fact.original_body_verified !== true) continue;
    const original = result.getWhole(fact.role);
    need(original && sameID(original.identity,fact.identity), "verified role has its unchanged original whole body");
    const label = String(n).padStart(4,"0") + "-" + fact.role.replace(/[^A-Za-z0-9_.-]/g,"_");
    let saved;
    if (typeof original.raw === "string")
      saved = await body(label,original.raw,original.identity,"utf8","getWhole");
    else {
      need(typeof original.base64 === "string" && original.encoding === "base64",
        "binary originals retained as explicit base64 carriers");
      saved = await body(label,original.base64,original.identity,"base64","getWhole");
    }
    const row = {role:fact.role, original_path:fact.path, original_availability:fact.availability,
      declared_identity:original.declared_identity || null, ...saved};
    rows.push(row); byRole.set(fact.role,row);
  }
  const common = result.getCompleteColdReport();
  let commonSaved = null;
  if (common) {
    need(typeof common.raw === "string" && common.identity &&
      common.identity.bytes <= 64 * 1024 * 1024, "complete recovered common report within original 64-MiB bound");
    const direct = byRole.get("complete-cold-report");
    commonSaved = direct && direct.storage_encoding === "utf8" && sameID(direct.original_identity,common.identity) ?
      {...direct, source_accessor:"getCompleteColdReport", same_original_as_direct_role:true} :
      await body("complete-common-report",common.raw,common.identity,"utf8","getCompleteColdReport");
    commonSaved.original_role_availability = result.finding.roles.find(r => r.role === "complete-cold-report")?.availability || null;
    commonSaved.getter_provenance = result.finding.complete_cold_report.availability;
    commonSaved.original_role_availability_unchanged = true;
  }
  const findingRaw = exactJSON(result.finding);
  const findingSaved = await body("derived-finding",findingRaw,H.identity(findingRaw),"utf8","unchanged-reader-finding");
  const index = {schema:"heptatorch.complete-original-reader-persistence.v1",
    status:"COMPLETE_AVAILABLE_ORIGINAL_BODIES_PRESERVED_WITHOUT_QUALIFICATION",
    capture:result.finding.capture, target:result.finding.target,
    actual_reader_invocations:1, original_body_roles:rows.length, roles:rows,
    complete_cold_report:commonSaved, finding:findingSaved,
    integrity:{original_bytes_not_JSON_rewritten:true, all_original_accessors_consumed_in_same_invocation:true,
      getJSON_not_called_by_saver:true, exact_integer_marker:"__exact_decimal_integer__",
      binary_carrier_identity_separate:true, missing_roles_not_fabricated:true,
      console_availability_not_promoted:true, no_SOURCE_or_native_reexecution:true,
      no_whole_memory_bound_claim:true, no_qualification_granted:true}};
  const indexRaw = exactJSON(index);
  let indexPin, indexParts = null;
  if (H.identity(indexRaw).bytes <= partLimit)
    indexPin = await part(prefix+"OUTPUT-INDEX.json",indexRaw,{kind:"output-index"});
  else {
    indexParts = await body("output-index",indexRaw,H.identity(indexRaw),"utf8","persistence-index");
    const manifestRaw = exactJSON({schema:"heptatorch.complete-original-reader-index-parts.v1", ...indexParts});
    need(H.identity(manifestRaw).bytes <= partLimit,"small bootstrap manifest");
    indexPin = await part(prefix+"OUTPUT-INDEX.parts.json",manifestRaw,{kind:"output-index-manifest"});
  }
  await onSeal({kind:"complete",index:indexPin,original_body_roles:rows.length,
    physical_paths:allPins.length,common_report_preserved:!!commonSaved});
  return {index:indexPin,value:index,pins:allPins,index_parts:indexParts,
    finding:result.finding,qualification_granted:false};
}
