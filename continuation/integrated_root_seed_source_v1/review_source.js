const INTEGRATED_ROOT_SEED_REVIEW_PINS = {
  "composer": {
    "path": "continuation/integrated_root_seed_source_v1/compose_source.js",
    "blob_sha": "267d64c6fd8e0c877df4919ad2c5dd8db6864fed",
    "bytes": 30297,
    "sha256": "3eea6f397cd3dd299b37759909a0f752e4561a2d686ea0b884b2307cf9c0d0b4"
  },
  "binding": {
    "path": "continuation/integrated_root_seed_source_v1/complete-source-binding.json",
    "blob_sha": "6cee658e60b2a069b30bd22289cf84d919bcf348",
    "bytes": 132002,
    "sha256": "adfbf96c9ca75bba668aa4f3d30530ee3d1e23375294b6b28811c22d7bd45e76"
  },
  "parts": {
    "path": "continuation/integrated_root_seed_source_v1/after/runtime.parts.json",
    "blob_sha": "ffcab2ec479b96c7c4a2696469a4b94f0722f813",
    "bytes": 8397,
    "sha256": "11199247606887db2beb3fdf94786f130d9bccb1f9cc920b53afebafdac6bf56"
  },
  "manifest": {
    "path": "continuation/integrated_root_seed_source_v1/after/tools/current_runtime/source/manifest.json",
    "blob_sha": "56565f527712e8122989fa0e5450293597cacd50",
    "bytes": 10429,
    "sha256": "ffe441d2825b034cd7e714146df3982784f9487de5a34b95865654d5a16092f4"
  },
  "unit18": {
    "path": "continuation/integrated_root_seed_source_v1/after/tools/current_runtime/source/units/scan3920v1_18.hepta",
    "blob_sha": "a844fe9a37fd238ecfee7b3e64a73671e63e75ff",
    "bytes": 586558,
    "sha256": "68e180ec6c2328f52c3d200e7c503585164a501560cfcc04ff2ea13b290058d4"
  }
};
async function runIntegratedRootSeedSourceEntry(IO,H) {
  const p=INTEGRATED_ROOT_SEED_REVIEW_PINS;
  const logical=new Map(),physical=new Map();
  let publicationChecks=0;
  function requireValue(ok,message){publicationChecks++;if(!ok)throw Error(message);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function idSame(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  async function whole(pin){
    requireValue(pin&&Number.isInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=1048576,"fixed whole input size");
    const raw=await IO.read(pin),got=H.identity(raw);
    requireValue(idSame(got,pin),"whole immutable identity "+pin.blob_sha);
    const key=(pin.path||"")+":"+pin.blob_sha;
    if(!logical.has(key))logical.set(key,pin);
    if(!physical.has(pin.blob_sha))physical.set(pin.blob_sha,pin);
    return raw;
  }
  const composer=await whole(p.composer);
  const build=Function(composer+"\n;return buildIntegratedRootSeedSource;")();
  const value=await build({read:whole},H);
  requireValue(value&&typeof value.aggregate==="string"&&typeof value.manifest_raw==="string"&&typeof value.unit18==="string","composer returns complete source material");
  const b=value.binding;
  requireValue(b.check_count===249768,"fixed complete source composition check count");
  requireValue(b.complete_fixed_input_count===50&&b.complete_fixed_input_bytes===19104958,"fixed complete predecessor inputs");
  requireValue(same(b.after_counts,{functions:4230,blocks:43460,instructions:199786}),"complete runtime census");
  const pm=JSON.parse(await whole(p.parts));
  requireValue(pm.schema==="heptatorch.complete-UTF8-runtime-parts.v1"&&pm.status==="SOURCE_ONLY_WHOLE_PARTS","parts schema and scope");
  requireValue(pm.encoding==="UTF-8"&&pm.join==="ordered concatenation without separators","exact part encoding");
  requireValue(pm.parts_count===21&&pm.parts.length===21&&pm.part_limit_bytes===700000,"complete 21-part carrier");
  requireValue(idSame(pm.logical_after,b.after_runtime),"logical aggregate identity matches composition");
  requireValue(pm.logical_after.path==="continuation/integrated_root_seed_source_v1/after/runtime.hepta","logical aggregate path");
  requireValue(idSame(pm.complete_integrated_inverse,b.predecessor_integrated),"integrated inverse identity");
  requireValue(idSame(pm.complete_root_seed_inverse,b.predecessor_root_seed),"root-seed inverse identity");
  let offset=0;const chunks=[];
  for(let i=0;i<pm.parts.length;i++){
    const row=pm.parts[i];
    requireValue(row.ordinal===i&&row.byte_offset===offset,"ordered exact byte offsets");
    requireValue(row.pin.path==="continuation/integrated_root_seed_source_v1/after/runtime.parts/"+String(i).padStart(4,"0")+".txt","fixed physical part path");
    requireValue(row.pin.bytes>0&&row.pin.bytes<=pm.part_limit_bytes,"bounded complete part");
    const raw=await whole(row.pin);
    chunks.push(raw);offset+=row.pin.bytes;
  }
  const aggregate=chunks.join("");
  requireValue(offset===b.after_runtime.bytes&&idSame(H.identity(aggregate),b.after_runtime),"whole published aggregate identity");
  requireValue(aggregate===value.aggregate,"whole published aggregate equals both complete derivation orders");
  const manifest=await whole(p.manifest),unit18=await whole(p.unit18);
  requireValue(manifest===value.manifest_raw,"whole manifest equals exact four-literal derivation");
  requireValue(unit18===value.unit18,"whole unit18 equals audited root-seed unit");
  requireValue(idSame(H.identity(manifest),b.manifest.after_identity),"manifest identity bound");
  requireValue(idSame(H.identity(unit18),b.unit18.after),"unit18 identity bound");
  b.physical_after_aggregate=p.parts;b.manifest.published_after=p.manifest;b.unit18.published_after=p.unit18;b.composer=p.composer;
  const bindingRaw=await whole(p.binding);
  requireValue(bindingRaw===JSON.stringify(b,null,2)+"\n","complete sealed binding equals fresh full recomputation");
  requireValue(b.complete_function_comparison.total===4230&&b.complete_function_comparison.unchanged===4228,"complete 4230-function comparison");
  requireValue(b.complete_function_comparison.all_complete_headers_unchanged===true&&b.complete_function_comparison.ownership_map_unchanged===true,"complete ABI headers and ownership preserved");
  requireValue(b.complete_function_comparison.changed.length===2&&same(b.complete_function_comparison.changed,["f64dag_buffer_unique_v1","f64dag_leaf_buffer_v1"]),"only two exact full functions change");
  requireValue(b.ordered_call_census.before===48711&&b.ordered_call_census.after===48711&&b.ordered_call_census.all_calls_unchanged===false,"call count retained without claiming all call text unchanged");
  requireValue(b.ordered_call_census.exact_changed_calls.length===1&&b.ordered_call_census.change_is_internal_to_unit18===true,"single changed internal leaf call");
  requireValue(b.external_calls.core===22405&&b.external_calls.support.owners.external_call_sites===58&&b.external_calls.support.rng03.external_call_sites===0&&b.external_calls.total===22463,"full external call census including support");
  requireValue(b.manifest.unchanged52_units===true,"52 other unit descriptors preserved");
  requireValue(Object.keys(b.source71_after).length===71&&b.changed_source_paths.length===3&&b.unchanged_source_count===68,"complete 71-entry source projection");
  requireValue(Object.keys(b.client14_after).length===14&&b.all14_complete_bytes_unchanged===true,"whole final integrated client14 unchanged");
  requireValue(b.original_object_count===44&&Object.keys(b.original_objects).length===44&&Object.keys(b.builder_limits).length===14,"original object and limits contract");
  requireValue(Object.values(b.application_orders).every(x=>x===true),"both complete derivation orders and inverse routes");
  requireValue(Object.values(b.qualification).every(x=>x===false),"SOURCE-only qualification boundary");
  const logicalInputs=Array.from(logical.values()),physicalInputs=Array.from(physical.values());
  return {
    schema:"heptatorch.integrated-root-seed-source-review.v1",
    status:"PASS_SOURCE_ONLY_COMPLETE_BYTE_AND_INTERFACE_REPLAY",
    source_namespace:"continuation/integrated_root_seed_source_v1/",
    static_composition_checks:b.check_count,
    publication_binding_checks:publicationChecks,
    total_checks:b.check_count+publicationChecks,
    complete_unique_blob_count:physicalInputs.length,
    complete_unique_blob_bytes:physicalInputs.reduce((n,x)=>n+x.bytes,0),
    complete_logical_input_count:logicalInputs.length,
    complete_logical_input_bytes:logicalInputs.reduce((n,x)=>n+x.bytes,0),
    complete_logical_inputs:logicalInputs,
    fixed_predecessor_input_count:b.complete_fixed_input_count,
    fixed_predecessor_input_bytes:b.complete_fixed_input_bytes,
    fixed_output_pins:p,
    complete_runtime:b.after_runtime,
    complete_runtime_counts:b.after_counts,
    application_orders:b.application_orders,
    full_function_comparison:b.complete_function_comparison,
    ordered_call_census:b.ordered_call_census,
    external_calls:b.external_calls,
    source_paths_changed:b.changed_source_paths,
    source_entries_unchanged:b.unchanged_source_count,
    all14_complete_bytes_unchanged:b.all14_complete_bytes_unchanged,
    original_object_count:b.original_object_count,
    complete_original_objects:b.original_objects,
    builder_limits:b.builder_limits,
    evidence_scope:b.evidence_scope,
    qualification:b.qualification,
    boundaries:b.boundaries
  };
}
return runIntegratedRootSeedSourceEntry;
