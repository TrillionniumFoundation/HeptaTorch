async function replayCompleteF32SourceReceiverControls(loadReceiver,readHostText,readExporterText,actualQueuedInput){
  "use strict";
  const need=(v,m)=>{if(!v)throw Error("F32 receiver source controls: "+m);};
  const receiver=await loadReceiver(readHostText,readExporterText),controls=[];
  need(receiver.source_admission.status==="PASS_COMPLETE_SOURCE_EXPORT_RECEIVER_SOURCES_ONLY","full source admission before controls");
  async function refused(name,run,expected){
    let message=null;try{await run();}catch(error){message=String(error.message||error);}
    need(message!==null&&message.includes(expected),"intended refusal: "+name);
    controls.push({name,rejected:true,message});
  }
  await refused("actual official queued job does not count as a received source",()=>receiver.receiveActual(actualQueuedInput),"exact completed successful official source-export run");
  await refused("duplicate official run JSON keys",()=>receiver.receiveActual({...actualQueuedInput,runRaw:'{"id":1,"id":2}'}),"duplicate JSON object key");
  const loaderPath="tools/explicit2492_short32_failure_host_v1/load.js",exporterPath="tools/current_runtime/current_f32_small_reduce_source_export_v1/export.py";
  await refused("changed whole strict host loader",()=>loadReceiver(async path=>(await readHostText(path))+(path===loaderPath?"\n":""),readExporterText),"entire published strict host loader before execution");
  await refused("changed whole exporter module",()=>loadReceiver(readHostText,async path=>(await readExporterText(path))+(path===exporterPath?"\n":"")),"every whole fixed exporter source "+exporterPath);
  const members=["current3204/aggregate.hepta","candidate3205/aggregate.hepta"];
  const rows=members.map(original_member=>({status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member,role:"complete-fresh-current3204-and3205-source",
    complete_identity:{bytes:0,sha256:"0".repeat(64)},compressed_identity:{bytes:0,sha256:"0".repeat(64)},encoding:"base64-zlib",
    chunk_index:0,chunk_count:1,text_offset:0,encoded:"AA==",chunk_text_sha256:"0".repeat(64),complete_zlib_EOF_and_byte_roundtrip:true}));
  const log=items=>[{status:"SOURCE_CONTROL_VALIDATION_MARKER"},...items,{status:"SOURCE_CONTROL_EXPORT_MARKER"}].map(row=>JSON.stringify(row)).join("\n")+"\n";
  const positiveLog=log(rows),envelope=receiver.validateBinaryPopulation(positiveLog,1,4);
  need(envelope.scope==="POPULATION_ENVELOPE_ONLY"&&envelope.binary_records===2&&envelope.full_source_decode_performed===false
    &&envelope.actual_source_log_received===false&&envelope.members.join("\n")===members.join("\n"),"two source-shaped envelopes only, without decoding source bytes");
  const fixtures=[
    {name:"extra complete binary-like record with unknown status",extra:{...rows[0],status:"UNEXPECTED_BINARY_STATUS"},expected:"exact original chunk status"},
    {name:"extra encoded-only record without chunk status",extra:{encoded:"AA=="},expected:"exact original chunk status"},
    {name:"extra original-member-only record without chunk status",extra:{original_member:members[0]},expected:"exact original chunk status"},
    {name:"extra exact-status record for a third source member",extra:{...rows[0],original_member:"unexpected/aggregate.hepta"},expected:"exact source member, role and encoding"},
    {name:"extra exact-status record with wrong source role",extra:{...rows[0],role:"unexpected-source-role"},expected:"exact source member, role and encoding"},
    {name:"extra exact-status record with wrong binary encoding",extra:{...rows[0],encoding:"base64"},expected:"exact source member, role and encoding"},
    {name:"extra exact-status record with an unretained codec field",extra:{...rows[0],unexpected_field:true},expected:"exactly all twelve original codec fields"}
  ];
  for(const fixture of fixtures){
    const raw=log([...rows,fixture.extra]);
    await refused(fixture.name,()=>receiver.validateBinaryPopulation(raw,1,5),fixture.expected);
  }
  const outsideLog=log([...rows,rows[0]]);
  await refused("extra exact-status binary record outside the admitted source interval",()=>receiver.validateBinaryPopulation(outsideLog,1,4),"strictly between validation and final export receipt");
  need(controls.length===12&&controls.every(row=>row.rejected),"all twelve targeted refusal controls");
  return {schema:"heptatorch.current-f32-source-export.host-source-controls.v1",status:"PASS_SOURCE_ADMISSION_AND_TWELVE_TARGETED_REFUSALS_ONLY",qualification:"HOLD",
    complete_source_admission:receiver.source_admission,controls,synthetic_population_envelope_only:{fixture_log:positiveLog,result:envelope,
      actual_source_bytes_present:false,compressed_source_bytes_present:false,fixture_complete_and_compressed_identities_intentionally_invalid:true,
      full_decode_would_reject_fixture:true,control_scope:"The same production binaryPopulation validator runs; no completed official run, source-byte positive case, or shared-codec decoding is claimed."},
    actual_source_log_received:false,whole_source_files_received:false,complete_chunk_positive_case_pending:true,Python_executed:false,native_or_Torch_executed:false};
}
