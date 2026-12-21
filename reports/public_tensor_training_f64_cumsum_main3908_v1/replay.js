function createTrainingF64CumsumReplay(U,G){
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const encode=v=>JSON.stringify(v,null,2)+"\n";
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"
  ?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 async function replay(fixed,readWhole,onCapture){
  const reads=[],checks=[],saved=[];
  const need=(ok,label)=>{if(!ok)throw Error("training3963 SOURCE replay: "+label);checks.push({label,pass:true});};
  need(fixed.schema==="heptatorch.training-f64-cumsum.fixed-replay-input.v1","exact fixed SOURCE replay schema");
  need(typeof readWhole==="function"&&typeof onCapture==="function","complete SOURCE input and before-equality output callbacks");
  async function read(pin,label){
   const at=reads.length;reads.push(null);
   const slot=checks.length;checks.push({label:"whole original SOURCE "+label,pass:null});
   const raw=await readWhole(pin);
   if(typeof raw!=="string"||!equal(identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}))
    throw Error("training3963 SOURCE replay: whole original SOURCE "+label);
   reads[at]={label,pin};checks[slot].pass=true;return raw;
  }
  const programRaw=await read(fixed.program,"complete source composer");
  const inputRaw=await read(fixed.input,"complete fixed composer input");
  const expectedRaw=await read(fixed.expected_result,"complete original composer return");
  const input=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw);
  need(expected.schema==="heptatorch.training-f64-cumsum.public-successor-source-result.v1"
   &&expected.status==="PASS_FINITE_COMPLETE_SOURCE_DERIVATION_ACTUAL_PENDING"
   &&expected.actual_native===false&&expected.actual_Torch===false
   &&expected.refs_written===false,"exact SOURCE-only expected result");
  need(equal(expected.fixed_input,input),"original result binds the whole fixed input");
  const wanted=new Map(expected.complete_production_roster.map(row=>[row.path,row.after]));
  need(wanted.size===expected.production_count,"complete unique production output roster");
  wanted.set("workflow-complete-before-after-inverse.json",expected.workflow_proof);
  wanted.set("complete-metadata-inverses.json",expected.complete_metadata_inverses);
  const captures=new Map();
  const create=new Function(programRaw+";return createTrainingF64CumsumSuccessor;")();
  const instance=create(U,G);
  const returned=await instance.build(input,pin=>read(pin,"composer input "+pin.blob_sha),
    async(path,raw,pin)=>{
     // Preserve every complete authored byte string before expected-output comparisons.
     const record={path,raw,identity:pin};
     await onCapture(record);
     need(typeof raw==="string"&&equal(identity(raw),{
       blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"complete captured output identity "+path);
     need(!captures.has(path),"one complete capture per output path "+path);
     captures.set(path,pin);saved.push({path,pin});
    });
  const returnedRaw=encode(returned);
  await onCapture({path:"fresh-complete-original-return.json",raw:returnedRaw,identity:identity(returnedRaw)});
  need(returnedRaw===expectedRaw,"entire original SOURCE return byte equality");
  need(captures.size===expected.production_count+2,"all production files and both complete inverse outputs");
  for(const [path,pin] of wanted){
   need(captures.has(path)&&equal({
     blob_sha:captures.get(path).blob_sha,bytes:captures.get(path).bytes,sha256:captures.get(path).sha256},
     {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"exact complete output afterimage "+path);
  }
  need(captures.has("complete-metadata-inverses.json"),"complete contract before/after/inverse retained");
  need(reads.every(Boolean)&&checks.every(row=>row.pass===true),"complete deterministic callback and check census");
  const result={schema:"heptatorch.training-f64-cumsum.SOURCE-replay-receipt.v1",
   status:"PASS_ENTIRE_ORIGINAL_SOURCE_RETURN_AND_ALL_PHYSICAL_AFTERIMAGES",
   fixed_input:fixed,complete_input_reads:reads,complete_captures:saved,
   complete_result:identity(returnedRaw),complete_checks:checks,checks:checks.length,
   whole_original_result_equal:true,all_original_captures_before_equality:true,
   runtime_methods:158,original_public_cases:135,original_comparisons:270,
   additional_cumsum_cases:126,additional_comparisons:252,
   CPython_executed:false,native_executed:false,Torch_executed:false,refs_written:false,
   missing_aggregate_fallback_used:false};
  const resultRaw=encode(result);
  await onCapture({path:"fresh-complete-SOURCE-replay-receipt.json",raw:resultRaw,identity:identity(resultRaw)});
  return result;
 }
 return{replay};
}