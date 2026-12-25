(async function reviewHeavisideVariant(readWholePinnedBlob, identityUTF8) {
  "use strict";
  const D_PIN = {
  "path": "continuation/current_operator_profile_v1/heaviside-variant/complete-derivation.json",
  "blob_sha": "76a6665e65efaf1870f4d6440f46a83d7c320088",
  "bytes": 89806,
  "sha256": "333c605df17a7d95d6a7a9a54f2cd1629accb74eaf3e588ad3e4e6fc93da88bb"
};
  const checks = [], facts = [], cache = new Map();
  function need(ok, message) { if (!ok) throw Error(message); checks.push(message); }
  function canonical(value) {
    if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
    if (value !== null && typeof value === "object")
      return "{" + Object.keys(value).sort().map(k => JSON.stringify(k)+":"+canonical(value[k])).join(",") + "}";
    return JSON.stringify(value);
  }
  function same(a,b) { return canonical(a) === canonical(b); }
  function core(pin) { return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}; }
  async function whole(pin) {
    const key = pin.path + ":" + pin.blob_sha;
    if (cache.has(key)) return cache.get(key);
    const raw = await readWholePinnedBlob(pin);
    need(typeof raw === "string" && same(await identityUTF8(raw),core(pin)),
         "whole identity " + pin.path);
    cache.set(key,raw); facts.push(pin); return raw;
  }
  function exactlyOnce(raw, literal, label) {
    const at=raw.indexOf(literal);
    need(at>=0 && raw.indexOf(literal,at+literal.length)<0,label);
    return at;
  }
  function region(raw, start, end, label) {
    const a=exactlyOnce(raw,start,label+" start");
    const b=raw.indexOf(end,a+start.length);
    need(b>a,label+" end");
    return raw.slice(a,b);
  }
  function jsonGlobal(raw,name,next) {
    const a=exactlyOnce(raw,name+" = ",name+" declared once");
    const b=raw.indexOf(next,a);
    need(b>a,name+" complete end");
    return JSON.parse(raw.slice(a+name.length+3,b).trim());
  }
  const D = JSON.parse(await whole(D_PIN));
  need(D.schema==="heptatorch.explicit-heaviside-client-variant.complete-derivation.v1"
       && D.source_profile==="operator-inputs-gc-775ed"
       && D.client_variant==="i64-heaviside-v1","exact source and client variant contract");
  const baseReady=JSON.parse(await whole(D.base_installation_ready));
  const baseD=JSON.parse(await whole(D.base_installation_derivation));
  const sourceReady=JSON.parse(await whole(D.original_client_source_ready));
  const baseInput=JSON.parse(await whole(D.fixed_build_input));
  await whole(D.fixed_build_reader);
  const baseFiles=baseReady.dependencies;
  need(Array.isArray(baseFiles) && same(baseFiles,D.runtime.inherited_files),
       "entire inherited71 fixed runtime unchanged");
  need(same(D.runtime.inherited_files,baseD.runtime_files),"base READY and complete derivation roster agree");
  need(baseInput.profile===D.source_profile && baseInput.file_count===64
       && baseInput.after_counts.functions===4230 && baseInput.after_counts.blocks===43453
       && baseInput.after_counts.instructions===199759
       && baseInput.external_calls===22463
       && Object.keys(baseInput.unchanged_objects).length===45,"same775ed complete source/build input");
  need(baseInput.after_runtime.blob_sha==="775ed658a4e089c07c87319302018fee264f2f42",
       "original exact775ed runtime retained");
  const mapping=new Map();
  for(const p of [...D.runtime.inherited_files,...D.runtime.added_files]){
    const prev=mapping.get(p.path);
    need(!prev || same(prev,p),"no conflicting whole path "+p.path);
    mapping.set(p.path,p);
  }
  const merged=[...mapping.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(same(merged,D.runtime.files),"complete exact inherited plus added runtime union");
  need(merged.length===80 && merged.filter(p=>p.path.endsWith(".py")).length===39
       && merged.reduce((n,p)=>n+p.bytes,0)===18827636,"80 complete files39 Python18827636 bytes");
  need(D.runtime.added_files.length===9,"only nine new runtime paths; no duplicate build tree");
  // Complete reads are collected in declared order, independent of network completion.
  for (const pin of merged) await whole(pin);
  const V=await whole(D.new_files["_variant.py"]);
  const CLI=await whole(D.new_files["install_heaviside.py"]);
  const INIT=await whole(D.new_files["__init__.py"]);
  const S=await whole(D.new_files["heaviside_variant_source.py"]);
  const B=await whole(D.fixed_original_helpers.profile);
  const C=await whole(D.fixed_original_helpers.client);
  const I=await whole(D.fixed_original_helpers.installer);
  const originalImporter=await whole(D.fixed_original_helpers.earlier_importer);
  need(same(D.fixed_original_helpers.earlier_importer,baseD.original_import_program),
       "same earlier canonical14 importer provenance");
  for(const r of D.copied_complete_regions){
    const before=await whole(r.before),after=await whole(r.after);
    need(region(before,r.start,r.end,r.name+" before")===r.body,"entire original "+r.name);
    need(region(after,r.start,r.after_end,r.name+" after")===r.body,"entire preserved "+r.name);
    need(same(await identityUTF8(r.body),r.identity),"complete reused region identity "+r.name);
  }
  for(const r of D.called_unchanged_regions){
    const original=await whole(r.program);
    exactlyOnce(original,r.body,"complete unchanged called region "+r.name);
    need(same(await identityUTF8(r.body),r.identity),"complete called region identity "+r.name);
  }
  need(D.called_unchanged_regions[0].body===baseD.preserved_complete_import_region,
       "original3884-byte canonical importer unchanged");
  exactlyOnce(originalImporter,D.called_unchanged_regions[0].body,
              "earlier23b4 importer entire region matches");
  const pins=jsonGlobal(V,"PINNED","\n\n\ndef need");
  const originalPrograms=jsonGlobal(I,"PROGRAMS","\n\n\ndef need");
  need(same(pins.base_programs,originalPrograms),"variant pins all three original base facade modules");
  need(same(pins.base_installer,D.fixed_original_helpers.installer)
       && same(pins.delta,D.client_delta),"variant whole installer and client delta pins");
  const programs=jsonGlobal(CLI,"PROGRAMS","\n\n\ndef need");
  need(same(programs,{"__init__.py":D.new_files["__init__.py"],
                    "_variant.py":D.new_files["_variant.py"]}),
       "installer exact two facade source pins");
  need(INIT==="\"\"\"Explicit client variants over a separately verified existing HIA profile.\"\"\"\nfrom ._variant import open_variant, read_variant\n\n__all__ = (\"open_variant\", \"read_variant\")\n",
       "installed facade exposes explicit open and read entries");
  const SF=jsonGlobal(S,"FIXED","\n\n\ndef need");
  need(same(SF.variant,D.new_files["_variant.py"])
       && same(SF.base_loader,D.fixed_original_helpers.client)
       && same(SF.source19,D.source_controls.original_program)
       && same(SF.delta,D.client_delta),"SOURCE entry exact four helper pins");
  const delta=JSON.parse(await whole(D.client_delta));
  need(same(delta.routes,D.complete_client_routes)
       && same(delta.before_client14,D.complete_before14)
       && same(delta.after_client14,D.complete_after14)
       && same(delta.before_sources,D.complete_before_sources)
       && same(delta.after_sources,D.complete_after_sources),"entire fixed three-client delta contract");
  need(same(SF.before14,delta.before_sources),"SOURCE all14 original carriers exactly pinned");
  const after3=Object.fromEntries(delta.changed_files.map(n=>[n,delta.after_sources[n]]));
  need(same(SF.after3,after3),"SOURCE all3 final carrier pins exact");
  const before={},after={};
  for(const name of Object.keys(delta.before_sources)){
    before[name]=await whole(delta.before_sources[name]);
    need(same(await identityUTF8(before[name]),delta.before_client14[name]),"complete predecessor "+name);
  }
  for(const name of Object.keys(delta.after_sources)){
    after[name]=await whole(delta.after_sources[name]);
    need(same(await identityUTF8(after[name]),delta.after_client14[name]),"complete final "+name);
  }
  for(const route of delta.routes){
    let forward=before[route.path],inverse=after[route.path];
    need(same(await identityUTF8(forward),core(route.before))
         && same(await identityUTF8(inverse),core(route.after)),"whole route endpoints "+route.path);
    need(route.replacements.length===1,"one exact full literal "+route.path);
    for(const e of route.replacements){
      need(e.count===1 && typeof e.before==="string" && typeof e.after==="string"
           && e.before && e.after && e.before!==e.after,"distinct full literal shape "+route.path);
      exactlyOnce(forward,e.before,"whole forward literal "+route.path);
      forward=forward.replace(e.before,e.after);
    }
    need(forward===after[route.path],"whole-file forward "+route.path);
    for(const e of route.replacements.slice().reverse()){
      exactlyOnce(inverse,e.after,"whole inverse literal "+route.path);
      inverse=inverse.replace(e.after,e.before);
    }
    need(inverse===before[route.path],"whole-file inverse "+route.path);
  }
  for(const name of delta.unchanged_files) need(before[name]===after[name],"unchanged client "+name);
  need(Object.keys(before).length===14 && Object.keys(after).length===14
       && delta.unchanged_files.length===11 && delta.changed_files.length===3
       && Object.values(delta.before_client14).reduce((n,p)=>n+p.bytes,0)===285643
       && Object.values(delta.after_client14).reduce((n,p)=>n+p.bytes,0)===286432,
       "complete14 before/after with exactly789 added bytes");
  const old19=await whole(D.source_controls.original_program);
  need(old19.includes("def run(A, importer, before14, after14, root):")
       && old19.includes('and len(observations) == 19')
       && S.includes("complete = S.run(V, C, before14, after14, repository)"),
       "unchanged original19 SOURCE function and explicit call");
  need(S.includes('original_after_constant = json.dumps(C.AFTER, sort_keys=True, allow_nan=False)')
       && S.includes('json.dumps(C.AFTER, sort_keys=True, allow_nan=False) == original_after_constant')
       && !V.includes("C.AFTER =") && !V.includes("C.AFTER["),
       "original base client constant remains unmodified");
  need(V.includes('original, checked_repository, profile_root, installed = B._installation(base)')
       && V.includes('current, current_raw = B._read_full_profile(repository, profile_root)')
       && V.includes('need(B._same(installed, current)')
       && V.includes('need(_same(frozen, binding["readback"])'),
       "both complete install-time base readbacks are compared against current whole reader");
  need(V.includes('class Variant(C._BoundProfile):')
       && V.includes('with C.import_client(raw14, client_root, name) as api:')
       && !V.includes("def session(")
       && !V.includes("def _finish("),"original importer/session/cleanup inherited without replacement");
  need(V.includes('except BaseException:\n                bound._finish(*sys.exc_info())\n                raise\n            else:\n                bound._finish(None, None, None)'),
       "original body exception and session cleanup order retained");
  need(C.includes('self._binary["path"], expected_sha256=self._binary["sha256"]'),
       "factory forces receipt-bound native executable and hash");
  need(V.includes('output / "base-profile-readback.json"')
       && V.includes('output / "VARIANT.json"')
       && V.includes('client_root = output / "client14"')
       && !V.includes('subprocess') && !V.includes('GITHUB_')
       && !V.includes('os.environ'),"small independent installation with no native build or invented CI context");
  need(V.includes('native_numeric_qualification=False, full_PyTorch_qualification=False')
       && V.includes('prior_numeric_qualification_transferred=False')
       && S.includes('base_two_cold_readback_executed=False, new_HIA_compilation=False'),
       "SOURCE and variant qualification remain explicitly limited");
  need(CLI.includes('parser.add_argument("--base-installation", required=True)')
       && CLI.includes('parser.add_argument("--output", required=True)')
       && CLI.includes('module.install_variant(base_installation, repository, output,'),
       "exact installer roots and explicit variant keywords");
  need(sourceReady.qualification.actual_CPython===false
       && sourceReady.qualification.actual_HIA===false,
       "source READY is a fixed candidate, not an actual runtime result");
  return {
    schema:"heptatorch.explicit-heaviside-client-variant.hosted-review.v1",
    status:"PASS_COMPLETE_STATIC_VARIANT_DERIVATION",
    complete_checks:checks,total_checks:checks.length,
    complete_whole_inputs:facts,whole_input_count:facts.length,
    whole_input_bytes:facts.reduce((n,p)=>n+p.bytes,0),
    inherited_runtime_files:71,added_runtime_files:9,runtime_files:80,
    runtime_python_files:39,runtime_bytes:18827636,
    complete_before14:delta.before_client14,complete_after14:delta.after_client14,
    original_source_controls:19,
    actual_CPython:false,actual_installation:false,actual_Torch:false,actual_HIA:false,
    native_numeric_qualification:false,full_PyTorch_qualification:false,
    scope:"Whole source identity, complete literal inverse, unchanged helper and concrete interface checks only."
  };
})
