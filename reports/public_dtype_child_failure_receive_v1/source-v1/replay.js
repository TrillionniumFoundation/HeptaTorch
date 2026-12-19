async function replayDtypeChildFailurePreparation(packet,readBlob) {
  const received=new Map(), reads=[];
  async function whole(locator,label,U) {
    if(!received.has(locator.blob_sha)){
      const raw=await readBlob(locator.blob_sha);
      if(typeof raw!=="string")throw Error("whole UTF8 blob required: "+label);
      received.set(locator.blob_sha,raw);
    }
    const raw=received.get(locator.blob_sha);
    if(U){const actual=U.identity(raw);if(actual.bytes!==locator.bytes||actual.sha256!==locator.sha256)throw Error("whole immutable identity: "+label);}
    reads.push({label,blob_sha:locator.blob_sha,bytes:locator.bytes,sha256:locator.sha256});
    return raw;
  }
  const identityRaw=await whole(packet.identity,"identity",null);
  const U=new Function(identityRaw)();
  const self=U.identity(identityRaw);
  if(self.bytes!==packet.identity.bytes||self.sha256!==packet.identity.sha256)throw Error("identity bootstrap");
  const names=["construction","input","expected_construction","review","expected_review","production_roster"];
  const loaded=await Promise.allSettled(names.map(async name=>[name,await whole(packet[name],name,U)]));
  const raws={};
  for(const result of loaded){if(result.status!=="fulfilled")throw result.reason;raws[result.value[0]]=result.value[1];}
  const input=JSON.parse(raws.input);
  const construction=new Function("return ("+raws.construction+");")()(input,U);
  const constructionRaw=JSON.stringify(construction,null,2)+"\n";
  if(constructionRaw!==raws.expected_construction)throw Error("entire construction not reproduced byte for byte");
  const reviewInput={complete_files:construction.complete_files,
    complete_file_identities:construction.complete_file_identities,
    complete_unchanged_original_files:input.complete_original_files,
    complete_driver_before_context:input.complete_driver_before_context,
    complete_driver_context_edits:input.complete_driver_context_edits,
    complete_initial_contract:input.complete_initial_contract};
  const review=new Function("return ("+raws.review+");")()(reviewInput,U);
  const reviewRaw=JSON.stringify(review,null,2)+"\n";
  if(reviewRaw!==raws.expected_review)throw Error("entire source review not reproduced byte for byte");
  const roster=JSON.parse(raws.production_roster);
  if(roster.files.length!==19||new Set(roster.files.map(row=>row.path)).size!==19)throw Error("nineteen unique final paths");
  const actual=await Promise.allSettled(roster.files.map(async row=>{
    const raw=await whole(row,row.path,U);
    if(raw!==construction.complete_files[row.path])throw Error("entire actual production differs: "+row.path);
    return row;
  }));
  const full=[];
  for(const item of actual){if(item.status!=="fulfilled")throw item.reason;full.push(item.value);}
  return {schema:"heptatorch.public.dtype-child-failure-receive.entire-replay.v1",
    status:"PASS_COMPLETE_19_SOURCE_FILES_AND_417_INTERFACE_CHECKS_ONLY",
    complete_construction_identity:U.identity(constructionRaw),
    complete_source_review_identity:U.identity(reviewRaw),
    complete_source_review:review,
    complete_actual_production_readback:full,
    complete_immutable_input_readback:reads.slice().sort((a,b)=>a.label<b.label?-1:a.label>b.label?1:0),
    unique_complete_blob_reads:received.size,
    entire_generated_source_and_source_report_byte_equal:true,
    original_dtype_job_still_failed:true,
    actual_original_child_reason:"UNKNOWN_NOT_RECEIVED",
    Python_executed:false,ZIP_downloaded:false,archive_code_executed:false,
    native_executed:false,Torch_executed:false,refs_written:false,
    public_dtype_qualified:false};
}

