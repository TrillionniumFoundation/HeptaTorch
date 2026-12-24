// Decode only the new reader job's complete terminal capture. Original canonical SOURCE logs and every previous artifact session stay closed.
// No function below downloads an artifact, follows a storage URL, creates a blob, or moves a ref.
function decodeCanonicalHeldArtifactManifest(terminal, H, request) {
  const marker = "LOGICAL-CANONICAL-HELD-ARTIFACT-MANIFEST ";
  const packets = [], frameLines = [];
  const requestPin = {"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/session-request.json","blob_sha":"aa7e9820237148dddc9d804a08f43447b4f0f23c","bytes":9972,"sha256":"83a1cead5aef2efad4011762a31d715f002ccb7a640630e7cec73c0ea4faa6d1"};
  for (const line of terminal.split("\n")) {
    const at = line.indexOf(marker);
    if (at < 0) continue;
    const json = line.slice(at + marker.length);
    if (!json.startsWith("{")) continue;
    frameLines.push(marker+json);
    const value = JSON.parse(json);
    if (value.kind === "failure" || value.kind === "entry-failure")
      throw Error("Fixed reader failed; no complete original report admission");
    packets.push(value);
  }
  if (H.identity(frameLines.join("\n")+"\n").bytes+151+request.limits.console_reserve_bytes > request.limits.console_rendered_bytes)
    throw Error("Complete framed manifest exceeds unchanged console budget");
  const begin = packets.filter(p => p.kind === "begin");
  const end = packets.filter(p => p.kind === "end");
  const parts = packets.filter(p => p.kind === "part");
  const eq = (a,b) => !!a && !!b && ["blob_sha","bytes","sha256"].every(k => a[k] === b[k]);
  const equal = (a,b) => {
    if (a === b) return true;
    if (!a || !b || typeof a !== "object" || typeof b !== "object" ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const ak=Object.keys(a).sort(), bk=Object.keys(b).sort();
    return ak.length === bk.length && ak.every((k,i) => k === bk[i] && equal(a[k],b[k]));
  };
  if (begin.length !== 1 || end.length !== 1 || packets.length !== parts.length+2 ||
      packets[0] !== begin[0] || packets[packets.length-1] !== end[0])
    throw Error("Exactly one ordered complete manifest frame sequence required");
  const a=begin[0], z=end[0], expected=a.identity, role="immutable-report-parts-manifest";
  if (a.role !== role || z.role !== role || !eq(z.identity,expected) ||
      a.part_count !== parts.length || z.part_count !== parts.length || z.complete_EOF !== true)
    throw Error("Whole manifest begin/end identity or count mismatch");
  const c=a.context;
  const names=request.targets.map(t=>t.member), targetIDs=request.targets.map(t=>t.identity);
  if (!c || c.session_id !== request.session_id || c.source_run_id !== request.source_run_id ||
      c.source_job_id !== request.source_job_id || c.source_head !== request.source_head ||
      c.artifact_id !== request.artifact.id || c.archive_identity.bytes !== request.artifact.archive_bytes ||
      c.archive_identity.sha256 !== request.artifact.archive_sha256 || c.whole_ZIP_verified !== true ||
      c.exactly_one_member_decompressed !== true || c.no_numerical_qualification_claim !== true ||
      c.API_requests !== 1 || c.storage_requests !== 1 || c.blob_POSTs !== 4 || c.blob_GETs !== 4 ||
      c.all_original_part_blobs_complete_GET_verified !== true ||
      !equal(c.exact_member_names,names) || !equal(c.exact_target_identities,targetIDs))
    throw Error("Fixed artifact/session/provenance context mismatch");
  let offset=0, raw="";
  for (let ordinal=0; ordinal<parts.length; ordinal++) {
    const p=parts[ordinal];
    if (p.kind !== "part" || p.role !== role || p.ordinal !== ordinal ||
        p.offset !== offset || typeof p.utf8 !== "string")
      throw Error("Missing, duplicate, unordered or displaced whole manifest part");
    const got=H.identity(p.utf8);
    if (!eq(got,p.identity) || got.bytes <= 0 || got.bytes > request.limits.part_bytes)
      throw Error("Whole UTF8 manifest part identity or size mismatch");
    raw += p.utf8;
    offset += got.bytes;
  }
  if (offset !== expected.bytes || !eq(H.identity(raw),expected))
    throw Error("Whole manifest byte reconstruction failed");
  const m=JSON.parse(raw);
  if (m.schema !== "heptatorch.canonical-held.original-report-immutable-parts.v1" ||
      m.status !== "PASS_WHOLE_FIXED_ARCHIVE_ONE_ORIGINAL_REPORT_AND_ALL_IMMUTABLE_PARTS" ||
      m.session_id !== request.session_id || m.repository !== request.repository || !equal(m.request,requestPin) ||
      m.source_run_id !== request.source_run_id || m.source_job_id !== request.source_job_id ||
      m.source_head !== request.source_head || !equal(m.artifact,request.artifact) ||
      !eq(m.archive_identity,c.archive_identity) || m.original_report_bytes !== 1578694 ||
      m.original_reports_JSON_reserialized !== false || m.blob_part_bytes !== 400000 ||
      m.blob_part_count !== 4 || m.API_requests !== 1 || m.storage_requests !== 1 ||
      m.blob_POSTs !== 4 || m.blob_GETs !== 4 || m.retries !== 0 ||
      m.all_parts_complete_GET_verified !== true || m.immutable_blob_only !== true ||
      m.refs_or_trees_or_commits_written !== false || m.old_archives_or_logs_reopened !== false ||
      m.actual_native !== false || m.actual_Torch !== false || m.numerical_qualification !== false ||
      !Array.isArray(m.reports) || m.reports.length !== 1 ||
      !Array.isArray(m.part_receipts) || m.part_receipts.length !== 4 ||
      !Array.isArray(m.exact_target_members) || m.exact_target_members.length !== 1 ||
      !Array.isArray(m.complete_ZIP_member_headers) ||
      m.complete_ZIP_member_count !== m.complete_ZIP_member_headers.length ||
      m.complete_ZIP_member_count !== c.ZIP_member_count ||
      !(m.complete_ZIP_member_count > 0 && m.complete_ZIP_member_count <= request.limits.zip_entries))
    throw Error("Whole manifest contract or complete receipt count mismatch");
  const sourceEnvelope=m.reader_SOURCE;
  const programPin={"path":"continuation/actual_collector_terminal_recovery_v1/logical-canonical-held-artifact-reader-v1/read_exact_artifact.py","blob_sha":"2c68dfdf8ccf77aaa53a88f67581332b4a0bf5a1","bytes":84789,"sha256":"1e1e2f8d6b660d2bfce5484d5299c5661e3f8fd0b21132b7d1699c12fe58b7f9"};
  const originalNames=["whole-valid-single-target-zip","duplicate-member-refused","parent-traversal-refused","absolute-member-refused","backslash-member-refused","symlink-member-refused","missing-target-refused","two-target-suffixes-refused","oversized-target-refused","whole-archive-identity-mismatch-refused","whole-target-identity-mismatch-refused","target-CRC-corruption-refused","invalid-UTF8-target-refused","JSON-escaped-UTF8-parts-reconstruct-exact-bytes","console-overflow-refused-before-any-part","redirect-Authorization-absent-and-host-closed","automatic-redirects-disabled","existing-session-output-refused"], newNames=["one-exact-target-and-unrelated-member-never-decompressed","suffix-lookalike-cannot-substitute-exact-member","duplicate-exact-target-refused","unsafe-unrelated-member-headers-refused","exact-target-and-current-archive-size-bounds","exact-target-CRC-corruption-refused","exact-target-whole-identity-refused","exact-target-invalid-UTF8-refused","four-parts-reconstruct-complete-original-body-at-exact-current-cap","UTF8-codepoint-boundaries-preserved","immutable-blob-POST-and-complete-GET-readback","blob-POST-identity-mismatch-refused","blob-GET-full-content-mismatch-refused","blob-GET-size-mismatch-refused","blob-GET-invalid-base64-refused","blob-HTTP-redirect-refused-without-following","blob-response-byte-bound-refused","token-and-signed-URL-not-retained","per-part-request-budgets-stop-before-retry","manifest-overflow-refused-before-any-frame","complete-manifest-and-frame-reconstruction","fixed-blob-endpoint-and-wall-deadline-refused"];
  if (!sourceEnvelope || !eq(sourceEnvelope.program_identity,programPin) ||
      sourceEnvelope.total_control_count !== 40 || sourceEnvelope.complete_original_UTF8_report_bytes !== true ||
      sourceEnvelope.source_report_JSON_reserialized !== false ||
      sourceEnvelope.all_source_controls_before_archive_API !== true)
    throw Error("Complete original offline SOURCE reports required in manifest");
  const wholeSource={};
  for (const key of ["combined40","original18"]) {
    const report=sourceEnvelope[key];
    if (!report || typeof report.utf8 !== "string" || !eq(H.identity(report.utf8),report.identity) ||
        report.identity.bytes > 1048576)
      throw Error("Complete offline SOURCE report byte identity mismatch");
    const value=JSON.parse(report.utf8);
    if (!equal(value.request,requestPin) || !eq(value.program_identity,programPin) ||
        value.actual_CPython !== true || value.actual_network !== false || value.actual_archive_session !== false ||
        value.API_requests !== 0 || value.storage_requests !== 0 || !Array.isArray(value.checks) ||
        !value.checks.every(x=>x.status === "PASS"))
      throw Error("Complete offline SOURCE report provenance or status mismatch");
    wholeSource[key]=value;
  }
  const allSource=wholeSource.combined40, oldSource=wholeSource.original18;
  if (allSource.schema !== "heptatorch.canonical-held.fixed-artifact.reader-source.v1" ||
      !equal(allSource.legacy_SOURCE18,{archive_bytes:3580346,member_bytes:2097152,production_capture_uses_legacy_helper:false}) ||
      !equal(allSource.production_contract,{archive_bytes:1630694,original_report_bytes:1578694,exact_targets:1,immutable_parts:4}) ||
      allSource.status !== "PASS_18_PLUS_22_OFFLINE_READER_SOURCE_CONTROLS" ||
      allSource.original18_count !== 18 || allSource.new_control_count !== 22 ||
      allSource.total_control_count !== 40 || allSource.blob_POSTs !== 0 || allSource.blob_GETs !== 0 ||
      !equal(allSource.original18_names,originalNames) || !equal(allSource.checks.map(r=>r.name),newNames) ||
      !eq(allSource.original18.identity,sourceEnvelope.original18.identity) ||
      oldSource.status !== "PASS_18_OFFLINE_READER_SOURCE_CONTROLS" ||
      !equal(oldSource.checks.map(r=>r.name),originalNames))
    throw Error("All original eighteen and new twenty-two complete SOURCE controls required");
  const used=new Set(), all=[];
  let total=0, receiptOrdinal=0;
  for (let i=0; i<1; i++) {
    const wanted=request.targets[i], report=m.reports[i], selected=m.exact_target_members[i];
    if (report.role !== wanted.role || report.member !== wanted.member || !eq(report.identity,wanted.identity) ||
        report.part_count !== wanted.expected_parts || !Array.isArray(report.parts) ||
        report.parts.length !== wanted.expected_parts || selected.role !== wanted.role ||
        selected.name !== wanted.member || !eq(selected.identity,wanted.identity) || selected.complete_EOF !== true)
      throw Error("Exact original report or selected ZIP member mismatch");
    const matching=m.complete_ZIP_member_headers.filter(h=>h.name === wanted.member);
    if (matching.length !== 1 || matching[0].bytes !== wanted.identity.bytes ||
        matching[0].CRC32 !== selected.CRC32)
      throw Error("Complete ZIP headers do not contain one exact report member");
    let at=0;
    for (let j=0; j<report.parts.length; j++) {
      const p=report.parts[j], pin=p.pin, rr=m.part_receipts[receiptOrdinal++];
      const wantedPath=request.retained_parts_prefix+wanted.role+"/part-"+String(j).padStart(3,"0")+".txt";
      if (p.ordinal !== j || p.offset !== at || !pin || pin.path !== wantedPath || used.has(pin.path) ||
          !Number.isSafeInteger(pin.bytes) || pin.bytes <= 0 || pin.bytes > request.limits.blob_part_bytes ||
          !/^[a-f0-9]{40}$/.test(pin.blob_sha) || !/^[a-f0-9]{64}$/.test(pin.sha256) ||
          rr.role !== wanted.role || rr.ordinal !== j || rr.offset !== at || !equal(rr.pin,pin) ||
          !eq(rr.identity,pin) || rr.POST_status !== 201 || rr.GET_status !== 200 ||
          rr.complete_GET_readback !== true || rr.complete_UTF8_roundtrip !== true ||
          rr.original_bytes_not_JSON_reserialized !== true || rr.fixed_repository !== request.repository ||
          rr.immutable_blob_only !== true || rr.refs_or_trees_or_commits_written !== false)
        throw Error("Missing, reordered or unverified original raw part");
      used.add(pin.path);
      at += pin.bytes;
      all.push({role:wanted.role,ordinal:j,offset:p.offset,pin});
    }
    if (at !== wanted.identity.bytes) throw Error("Part byte totals differ from original report");
    total += at;
  }
  if (all.length !== 4 || receiptOrdinal !== 4 || total !== 1578694)
    throw Error("Exactly four whole original report parts required");
  return {raw,identity:H.identity(raw),manifest:m,context:c,originalPartPins:all,
          reader_SOURCE_reports_whole_verified:true, original_reports_whole_read_by_root:false,
          next_required:"Whole-read each immutable part; concatenate bytes; verify original 3IDs before semantic admission"};
}

async function readCanonicalHeldOriginalReports(decoded, H, IO, request) {
  const output=[];
  for (const wanted of request.targets) {
    const report=decoded.manifest.reports.find(r=>r.role === wanted.role);
    if (!report) throw Error("Original report part plan missing");
    const complete=[];
    let raw="", at=0;
    for (const p of report.parts) {
      const part=await IO.read(p.pin);
      const got=H.identity(part);
      if (p.offset !== at || ["blob_sha","bytes","sha256"].some(k=>got[k] !== p.pin[k]))
        throw Error("Whole immutable original part readback mismatch");
      raw += part; at += got.bytes;
      complete.push({ordinal:p.ordinal,offset:p.offset,pin:p.pin,complete_root_GET:true});
    }
    const got=H.identity(raw);
    if (at !== wanted.identity.bytes || ["blob_sha","bytes","sha256"].some(k=>got[k] !== wanted.identity[k]))
      throw Error("Whole original report reconstruction mismatch");
    output.push({role:wanted.role,member:wanted.member,raw,identity:got,complete_parts:complete,
                 original_raw_not_JSON_reserialized:true,whole_original_bytes_read_by_root:true});
  }
  return output;
}
