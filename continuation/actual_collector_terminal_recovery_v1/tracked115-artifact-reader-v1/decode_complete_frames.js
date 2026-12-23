// Decode only the new reader job's complete log. Never request the original115 log.
function decodeTracked115ArtifactReport(terminal, H, request) {
  const marker = "TRACKED115-ARTIFACT-REPORT ";
  const packets = [];
  for (const line of terminal.split("\n")) {
    const at = line.indexOf(marker);
    if (at < 0) continue;
    const json = line.slice(at + marker.length);
    if (!json.startsWith("{")) continue;
    const value = JSON.parse(json);
    if (value.kind === "failure" || value.kind === "entry-failure")
      throw Error("Fixed artifact reader reported failure; no complete report admission");
    packets.push(value);
  }
  const begin = packets.filter(p => p.kind === "begin");
  const end = packets.filter(p => p.kind === "end");
  const parts = packets.filter(p => p.kind === "part");
  const eq = (a,b) => !!a && !!b && ["blob_sha","bytes","sha256"].every(k => a[k] === b[k]);
  if (begin.length !== 1 || end.length !== 1 || packets.length !== parts.length + 2 ||
      packets[0] !== begin[0] || packets[packets.length-1] !== end[0])
    throw Error("Exactly one ordered complete frame sequence required");
  const a = begin[0], z = end[0], expected = request.target.identity, role = "controls/source-report.json";
  if (a.role !== role || z.role !== role || !eq(a.identity,expected) || !eq(z.identity,expected) ||
      a.part_count !== parts.length || z.part_count !== parts.length || z.complete_EOF !== true)
    throw Error("Whole fixed report begin/end identity or count mismatch");
  const c = a.context;
  if (!c || c.session_id !== request.session_id || c.source_run_id !== request.source_run_id ||
      c.source_job_id !== request.source_job_id || c.source_head !== request.source_head ||
      c.artifact_id !== request.artifact.id || c.archive_identity.bytes !== request.artifact.archive_bytes ||
      c.archive_identity.sha256 !== request.artifact.archive_sha256 || c.whole_ZIP_verified !== true ||
      c.exactly_one_member_decompressed !== true || c.no_numerical_qualification_claim !== true ||
      c.API_requests !== 1 || ![0,1].includes(c.storage_requests) ||
      !eq(c.matched_member.identity,expected))
    throw Error("Fixed artifact/session/provenance context mismatch");
  const suffix = request.target.unique_member_suffix, name = c.matched_member.name;
  if (!(name === suffix || name.endsWith("/" + suffix)))
    throw Error("Unexpected report member path");
  let offset = 0, raw = "";
  for (let ordinal = 0; ordinal < parts.length; ordinal++) {
    const p = parts[ordinal];
    if (p.kind !== "part" || p.role !== role || p.ordinal !== ordinal ||
        p.offset !== offset || typeof p.utf8 !== "string")
      throw Error("Missing, duplicate, unordered or displaced whole part");
    const got = H.identity(p.utf8);
    if (!eq(got,p.identity) || got.bytes <= 0 || got.bytes > request.limits.part_bytes)
      throw Error("Whole UTF8 part identities or size mismatch");
    raw += p.utf8;
    offset += got.bytes;
  }
  if (offset !== expected.bytes || !eq(H.identity(raw),expected))
    throw Error("Whole exact original report reconstruction failed");
  return {raw, identity:H.identity(raw), parts:parts.length, context:c,
          original_raw_not_JSON_reserialized:true, no_partial_or_index_substitution:true};
}
