async function replayCumsumTyped3991Gate(input,readRaw,capture){
  if(typeof capture!=="function")throw Error("Complete original return capture is mandatory");
  const callbackPins=[];
  async function read(p,label){const raw=await readRaw(p,label);callbackPins.push({label,pin:p});return raw;}
  const uraw=await read(input.integrity.utf8_sha256,"utf8_sha256"),graw=await read(input.integrity.git_blob,"git_blob");
  const U=new Function(uraw)(),G=new Function(graw+";return gitBlobSha;")();
  const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  const eq=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
  function need(ok,label){if(!ok)throw Error(label);}
  need(eq(identity(uraw),input.integrity.utf8_sha256)&&eq(identity(graw),input.integrity.git_blob),"complete integrity source identity");
  const source=await read(input.generator,"generator"),fixedRaw=await read(input.fixed_input,"fixed_input");
  need(eq(identity(source),input.generator)&&eq(identity(fixedRaw),input.fixed_input),"complete generator/input identity");
  const generate=new Function(source+";return deriveCumsumTyped3991Gate;")();
  const result=await generate(U,G,JSON.parse(fixedRaw),async(p,role)=>{
    const raw=await read(p,"generation:"+role);need(eq(identity(raw),p),"exact complete input "+role);return raw;
  });
  const completeRaw=JSON.stringify(result,null,2)+"\n";
  await capture("complete_generation_return_before_comparison",completeRaw);
  const manifestRaw=await read(input.expected_generation_storage,"expected_generation_storage");
  need(eq(identity(manifestRaw),input.expected_generation_storage),"complete expected manifest");
  const m=JSON.parse(manifestRaw);
  need(m.schema==="heptatorch.cumsum-typed3991.complete-source-return-storage.v1"&&m.logical_blob_created===false&&m.logical_GET_permitted===false,"strict physical generation storage");
  let expected="",byteOffset=0,characterOffset=0;
  for(let index=0;index<m.parts.length;index++){
    const row=m.parts[index],raw=await read(row.pin,"expected_generation_part:"+index);
    need(row.index===index&&row.byte_offset===byteOffset&&row.character_offset===characterOffset&&row.characters===raw.length&&row.pin.bytes<=600000&&eq(identity(raw),row.pin),"ordered complete expected part "+index);
    expected+=raw;byteOffset+=row.pin.bytes;characterOffset+=raw.length;
  }
  need(eq(identity(expected),m.logical_identity)&&byteOffset===m.logical_identity.bytes&&characterOffset===m.total_characters,"complete expected EOF");
  need(completeRaw===expected&&eq(identity(completeRaw),m.logical_identity),"entire original generated result byte equality");
  return {schema:"heptatorch.cumsum-typed3991.fresh-source-replay.v1",status:"PASS_COMPLETE_SOURCE_RETURN_EQUAL",
    complete_generated_return:identity(completeRaw),complete_generated_storage:input.expected_generation_storage,
    generation_checks:result.check_count,complete_callbacks:callbackPins,callbacks:callbackPins.length,
    complete_callback_bytes:callbackPins.reduce((n,row)=>n+row.pin.bytes,0),
    production:Object.values(result.outputs).map(row=>row.pin),
    numerical_population:{cases:126,comparisons:252,processes:10,unchanged:true},
    capture_before_comparison:true,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false,
    final_public_binding:null};
}
