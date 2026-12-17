async function replayCompleteOriginalFile(readText,path="recovered/complete-archive-readback.json"){
  const root="tools/whole_payload_host_v2/",base="reports/whole_payload_host_v2/actual50119243470/";
  if(typeof readText!=="function")throw Error("readText(path) must return the entire unmodified repository file");
  const sources=await Promise.all(["dependencies.json","streaming-sha256.js","receive.js"].map(name=>readText(root+name)));
  const dependencies=JSON.parse(sources[0]);
  const identity=new Function(dependencies.identity.source)().identity,codec=new Function(dependencies.codec.source)(),parseJSON=new Function(dependencies.lossless_json.source)();
  const make=new Function("return "+sources[2])(),sha=new Function("return "+sources[1])()(),reader=make(identity,codec,parseJSON,sha);
  const fixtureParsed=parseJSON(await readText(base+"complete-original-inputs.json"));
  if(!fixtureParsed.stats.complete_parse||!fixtureParsed.stats.duplicate_keys_rejected)throw Error("complete original fixture");
  const fixture=fixtureParsed.value;
  if(fixture.schema!=="heptatorch.whole-payload-host-v2.complete-original-input-fixture.v1")throw Error("fixture schema");
  const contractRaw=await readText(fixture.contract_file),manifestRaw=await readText(fixture.manifest_file);
  const preparation={...fixture.preparation.original_input_fields,contractRaw,log:await readText(fixture.preparation.complete_job_log)};
  const prepared=reader.receivePreparation(preparation);
  if(prepared.manifest.raw!==manifestRaw)throw Error("whole manifest bytes");
  const result=await reader.readCompleteFile({profile:fixture.profile,contractRaw,manifestRaw,preparation,binding:fixture.receiving_run,path,getPart:async index=>{
    const rows=fixture.parts.filter(row=>row.index===index);
    if(rows.length!==1)throw Error("original complete part input missing: "+index);
    const row=rows[0];
    return{...row.original_input_fields,contractRaw,manifestRaw,preparation,log:await readText(row.complete_job_log)};
  }});
  return result;
}
