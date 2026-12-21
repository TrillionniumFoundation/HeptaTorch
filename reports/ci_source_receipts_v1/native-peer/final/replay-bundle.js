async function replaySourceReceiptBundle(input,readWhole,U,G,capture){
  const raw=await readWhole(input.bundle);
  if(typeof raw!=="string")throw new Error("complete source bundle text unavailable");
  const identity=text=>({blob_sha:G(text,U),...U.identity(text)});
  const need=(value,label)=>{if(!value)throw new Error("source bundle replay: "+label);};
  need(["blob_sha","bytes","sha256"].every(k=>identity(raw)[k]===input.bundle[k]),"complete bundle byte identity");
  const bundle=JSON.parse(raw),cache=new Map(),roles=new Map();
  need(bundle.schema==="heptatorch.ci.source-export.complete-source-bundle.v1"&&
       bundle.role_count===14&&bundle.complete_sources.length===14,"complete fourteen source roles");
  for(const row of bundle.complete_sources){
    need(!roles.has(row.role)&&typeof row.raw==="string","unique complete source role "+row.role);
    need(["blob_sha","bytes","sha256"].every(k=>identity(row.raw)[k]===row.pin[k]),"complete original source identity "+row.role);
    if(cache.has(row.pin.blob_sha))need(cache.get(row.pin.blob_sha)===row.raw,"whole shared source exact bytes");
    cache.set(row.pin.blob_sha,row.raw);roles.set(row.role,row);
  }
  const replayer=new Function(roles.get("replayer").raw+"\nreturn replaySourceReceiptPeer;")();
  const fixed=JSON.parse(roles.get("replay_input").raw);
  const result=await replayer(fixed,async pin=>{
    need(cache.has(pin.blob_sha),"every logical source from the one fully verified bundle");
    const value=cache.get(pin.blob_sha);
    need(["blob_sha","bytes","sha256"].every(k=>identity(value)[k]===pin[k]),"logical callback full pin");
    return value;
  },capture);
  return {schema:"heptatorch.ci.source-export.bundle-replay-result.v1",
    status:"PASS_COMPLETE_SOURCE_BUNDLE_REPLAY_BYTE_EQUAL",
    actual_source_blob_reads:1,complete_source_bundle:identity(raw),complete_original_roles:14,
    resolution:"Each original full source is recovered byte-for-byte from the fresh complete bundle. Prior independent reviewer GET 404 is preserved; this is not twelve new remote reads.",
    full_logical_replay_result:result,actual_CPython_controls:false,actual_export:false,
    native_qualification:false,SOURCE_qualification:false,refs_written:false};
}