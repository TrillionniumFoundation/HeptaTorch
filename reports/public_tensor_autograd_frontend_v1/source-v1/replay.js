async function replayPublicTensorAutograd(fetchBlob, completeInputsRaw, U) {
  if(typeof fetchBlob!=="function"||typeof completeInputsRaw!=="string")throw Error("whole immutable reader and complete input required");
  const spec=JSON.parse(completeInputsRaw), cache=new Map(), reads=[];
  if(spec.schema!=="heptatorch.public.tensor-autograd-complete-replay-inputs.v1")throw Error("exact source replay schema");
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  async function read(pin,label){
    if(!/^[0-9a-f]{40}$/.test(pin.blob_sha)||!Number.isSafeInteger(pin.bytes)||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("exact immutable locator "+label);
    let raw;
    if(cache.has(pin.blob_sha))raw=cache.get(pin.blob_sha);
    else{raw=await fetchBlob(pin.blob_sha);if(typeof raw!=="string")throw Error("complete UTF8 string "+label);cache.set(pin.blob_sha,raw);}
    const got=U.identity(raw),wanted={bytes:pin.bytes,sha256:pin.sha256};
    if(!same(got,wanted))throw Error("whole identity "+label);
    reads.push({label,blob_sha:pin.blob_sha,...got});
    return raw;
  }
  const identity=await read(spec.identity,"complete original identity implementation");
  const rebuiltU=new Function(identity)();
  if(!same(rebuiltU.identity(completeInputsRaw),U.identity(completeInputsRaw)))throw Error("same full input identity");
  const program=await read(spec.assembly_program,"complete assembly program");
  const inputRaw=await read(spec.assembly_input,"complete assembly input"),input=JSON.parse(inputRaw);
  let expected="",offset=0;
  for(const [index,p]of spec.assembly_result.parts.entries()){
    if(p.start_utf16!==offset)throw Error("continuous original assembly result");
    const part=await read(p,"entire assembly result part "+index);
    if(p.end_utf16!==offset+part.length)throw Error("exact original part end");
    expected+=part;offset+=part.length;
  }
  if(!same(U.identity(expected),spec.assembly_result.whole))throw Error("whole original assembly result");
  const result=new Function("return ("+program+");")()(input,U);
  const reproduced=JSON.stringify(result,null,2)+"\n";
  if(reproduced!==expected)throw Error("entire assembly output not reproduced byte for byte");
  const originalSources={};
  for(const[path,pin]of Object.entries(spec.original_reference_inputs))originalSources[path]=await read(pin,"whole original reference source "+path);
  const reviewer=await read(spec.review_program,"complete finite source reviewer");
  const originalReview=await read(spec.review_result,"complete original finite source result");
  const reviewInput={...input,complete_reference_source_inputs:originalSources};
  const review=new Function("return ("+reviewer+");")()(reviewInput,result,U);
  const reviewed=JSON.stringify(review,null,2)+"\n";
  if(reviewed!==originalReview)throw Error("entire finite source review not reproduced byte for byte");
  const rows=[];
  for(const row of spec.complete_production){
    const raw=await read(row,"complete production "+row.path);
    if(result.complete_files[row.path]!==raw)throw Error("production differs from exact assembly "+row.path);
    rows.push({path:row.path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256});
  }
  if(rows.length!==31||new Set(rows.map(x=>x.path)).size!==31
      ||Object.keys(result.complete_files).some(path=>!rows.some(row=>row.path===path)))throw Error("whole production bijection");
  const failures=JSON.parse(await read(spec.author_failures,"complete preserved source author failures"));
  if(failures.actual_native_or_Torch_executed!==false)throw Error("exact source-only author history");
  const peer=JSON.parse(await read(spec.independent_finite_low_rank_source_peer,"complete independent low-rank source peer ready"));
  if(peer.checks!==226||peer.actual_runtime_executed!==false||peer.boundary.not_a_full_transitive_closure_review!==true)throw Error("original scoped independent peer");
  return {schema:"heptatorch.public.tensor-autograd-entire-source-replay.v1",
    status:"PASS_COMPLETE_SOURCE_ASSEMBLY_REVIEW_AND_ALL31_BLOBS_REPLAY_ONLY",
    complete_input_identity:U.identity(completeInputsRaw),
    complete_assembly_identity:U.identity(reproduced),complete_review_identity:U.identity(reviewed),
    complete_review:review,complete_production:rows,complete_whole_reads:reads,
    unique_whole_blobs:cache.size,complete_low_rank_peer_ready:peer,
    complete_author_failures_identity:spec.author_failures,
    actual_Python_executed:false,actual_HIA_executed:false,actual_native_executed:false,
    actual_Torch_executed:false,actual_workflow_dispatched:false,refs_modified:false,
    full_frontend_qualified:false,global_coverage_counts_changed:false};
}
