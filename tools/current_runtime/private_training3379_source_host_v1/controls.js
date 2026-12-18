async function runPrivateTraining3379ReceiverControls(receiver,identity,actualQueued) {
  "use strict";
  const need=(v,m)=>{if(!v)throw Error(m);},copy=x=>JSON.parse(JSON.stringify(x)),config=receiver.source_profile,positives=[],negative=[];
  const actual=receiver.inspectOfficialStatus(actualQueued);
  need(actual.run.status==="queued"&&actual.job.status==="queued"&&actual.source_bytes_received===false,"fixed actual queued metadata remains queued without source receipt");
  positives.push({name:"actual_queued_metadata_only",run:actual.run.id,job:actual.job.id,status:actual.run.status,source_bytes_received:false});
  async function reject(name,pattern,fn){let error;try{await fn();}catch(e){error=String(e);}need(error&&pattern.test(error),"expected concrete receiver rejection "+name);negative.push({name,error});}
  const encoded="AAAAAAAA",compressed={bytes:6,sha256:identity(new Uint8Array(6)).sha256};
  function record(index=0){
    const spec=config.stream_plan[index],raw=spec.expected||{bytes:spec.expected_bytes||0,sha256:"0".repeat(64)};
    return {status:config.chunk_status,original_member:spec.member,role:spec.role,complete_identity:raw,compressed_identity:compressed,
      encoding:"base64-zlib",chunk_index:0,chunk_count:1,text_offset:0,encoded,chunk_text_sha256:identity(encoded).sha256,
      complete_zlib_EOF_and_byte_roundtrip:true};
  }
  function log(rows){return "2026-12-18T00:00:00.0000000Z fixed-parent-validation\n"+rows.map(r=>"2026-12-18T00:00:01.0000000Z "+JSON.stringify(r)).join("\n")+"\n2026-12-18T00:00:02.0000000Z finalization\n";}
  function population(rows){return receiver.validateBinaryPopulation(log(rows),1,rows.length+2);}
  const eleven=Array.from({length:11},(_,i)=>record(i)),five=eleven.slice(0,5);
  positives.push({name:"synthetic_all11_population_only",...population(eleven),payloads_are_valid_zlib:false,actual_source_receipt:false});
  positives.push({name:"synthetic_five_parent_population_only",...population(five),payloads_are_valid_zlib:false,actual_source_receipt:false});
  for(const field of config.chunk_fields.slice(1)){
    const mutant={status:"UNRECOGNIZED_BINARY_RECORD",[field]:record()[field]};
    await reject("unknown_binary_status_via_"+field,/every binary-like record has the exact original chunk status/,()=>population([record(),mutant]));
  }
  for(const field of ["role","compressed_identity","chunk_text_sha256","complete_zlib_EOF_and_byte_roundtrip"]){
    const mutant=record();delete mutant[field];await reject("missing_original_field_"+field,/all twelve original binary chunk fields/,()=>population([mutant]));
  }
  const cases=[
    ["unknown_member",/no unknown complete source stream/,r=>r.original_member="parents/unlisted.hepta"],
    ["wrong_role",/exact original source role and encoding/,r=>r.role="rewritten-source"],
    ["wrong_encoding",/exact original source role and encoding/,r=>r.encoding="base64"],
    ["wrong_parent_identity",/fixed complete original parent identity/,r=>r.complete_identity={...r.complete_identity,sha256:"f".repeat(64)}],
    ["bad_chunk_hash",/chunk hash and EOF roundtrip/,r=>r.chunk_text_sha256="f".repeat(64)],
    ["missing_actual_EOF_predicate",/chunk hash and EOF roundtrip/,r=>r.complete_zlib_EOF_and_byte_roundtrip=false],
    ["nonzero_first_index",/within-stream chunk order/,r=>r.chunk_index=1],
    ["wrong_offset",/complete16KiB chunk interval/,r=>r.text_offset=1],
    ["zero_chunk_count",/bounded complete chunk count/,r=>r.chunk_count=0],
    ["extra_codec_field",/all twelve original binary chunk fields/,r=>r.unapproved=true]
  ];
  for(const [name,pattern,mutate]of cases){const r=record();mutate(r);await reject(name,pattern,()=>population([r]));}
  await reject("skip_first_stream",/strict producer stream order/,()=>population([record(1)]));
  await reject("duplicate_complete_stream",/within-stream chunk order/,()=>population([record(),record()]));
  await reject("return_to_finished_stream",/strict producer stream order/,()=>population([record(),record(1),record()]));
  await reject("chunk_before_parent_validation",/lie between parent validation/,()=>receiver.validateBinaryPopulation(log([record()]),2,4));
  await reject("chunk_at_finalization",/lie between parent validation/,()=>receiver.validateBinaryPopulation(log([record()]),1,2));
  const dup=log([record()]).replace('"chunk_index":0','"chunk_index":0,"chunk_index":0');
  await reject("duplicate_JSON_key",/duplicate/i,()=>receiver.validateBinaryPopulation(dup,1,3));
  const metadataMutants=[
    ["run_head",/fixed complete original source run/,x=>x.run.head_sha="f".repeat(40)],
    ["run_attempt",/fixed complete original source run/,x=>x.run.run_attempt=2],
    ["run_workflow",/fixed complete original source run/,x=>x.run.path=".github/workflows/other.yml"],
    ["job_id",/fixed complete original source job/,x=>x.jobs.jobs[0].id++],
    ["job_population",/complete one-job official listing/,x=>{x.jobs.jobs.push(copy(x.jobs.jobs[0]));x.jobs.total_count=2;}],
    ["artifact_population",/complete original artifact listing through EOF/,x=>x.artifacts.total_count=1]
  ];
  for(const [name,pattern,mutate]of metadataMutants){
    const x={run:JSON.parse(actualQueued.runRaw),jobs:JSON.parse(actualQueued.jobsRaw),artifacts:JSON.parse(actualQueued.artifactsRaw)};mutate(x);
    await reject("wrong_official_"+name,pattern,()=>receiver.inspectOfficialStatus({runRaw:JSON.stringify(x.run),jobsRaw:JSON.stringify(x.jobs),artifactsRaw:JSON.stringify(x.artifacts)}));
  }
  await reject("queued_is_not_complete_parent_receipt",/completed exact source run and job/,()=>receiver.receiveActual({...actualQueued,logRaw:""}));
  const filled="A".repeat(16384),filledHash=identity(filled).sha256,rows=[];
  for(let i=0;i<1024;i++)rows.push({...record(),compressed_identity:{bytes:12582912,sha256:"0".repeat(64)},chunk_index:i,chunk_count:1024,text_offset:i*16384,encoded:filled,chunk_text_sha256:filledHash});
  rows.push(record(1));
  await reject("combined_streams_exceed_original16MiB",/share the original16MiB encoded bound/,()=>population(rows));
  return {schema:"heptatorch.private-training3379.strict-source-receiver-controls.v1",status:"PASS_HOSTED_METADATA_AND_POPULATION_CONTROLS_ONLY",
    actual_queued_input:{run:identity(actualQueued.runRaw),jobs:identity(actualQueued.jobsRaw),artifacts:identity(actualQueued.artifactsRaw)},
    positives,rejections:negative,synthetic_record_compression_deliberately_invalid:true,
    synthetic_population_controls_do_not_decode_or_claim_parent_payloads:true,
    fixed_actual_parent_source_positive_not_yet_available:true,all11_actual_source_positive_not_yet_available:true,
    full_original_codec_reused_unchanged:true,Python_or_HIA_executed:false,native_or_numerical_qualification:false,public_qualification:"HOLD"};
}
