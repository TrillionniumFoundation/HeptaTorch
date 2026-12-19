function replayMain3908Original48MetadataSource(complete_recipe_raw,readBlobRaw){
 return (async()=>{
  const recipe=JSON.parse(complete_recipe_raw);
  if(recipe.schema!=="heptatorch.main3908.original48.metadata-receiver-replay-input.v1")throw Error("fixed metadata source replay input");
  const identityRaw=await readBlobRaw(recipe.identity_factory.blob_sha),U=new Function(identityRaw)();
  const samePin=(raw,pin)=>{const p=U.identity(raw);return p.bytes===pin.bytes&&p.sha256===pin.sha256;};
  if(!samePin(identityRaw,recipe.identity_factory))throw Error("complete identity factory pin");
  const cache=new Map([[recipe.identity_factory.blob_sha,identityRaw]]),audit=[];
  async function read(pin,label){
   let raw=cache.get(pin.blob_sha);
   if(raw===undefined){raw=await readBlobRaw(pin.blob_sha);cache.set(pin.blob_sha,raw);}
   if(typeof raw!=="string"||!samePin(raw,pin))throw Error("whole immutable source identity: "+label);
   audit.push({label,blob_sha:pin.blob_sha,identity:U.identity(raw)});
   return raw;
  }
  const inputRaw=await read(recipe.complete_input,"entire fixed derivation input");
  const program=await read(recipe.generator,"entire source generator");
  const expectedRaw=await read(recipe.complete_result,"entire expected source result");
  const reviewer=await read(recipe.reviewer,"entire finite reviewer");
  const expectedReview=await read(recipe.complete_review,"entire finite review");
  const I=JSON.parse(inputRaw),value=new Function(program+";return buildMain3908Original48MetadataReceiver;")()(I,U);
  const actualRaw=JSON.stringify(value,null,2)+"\n";
  if(actualRaw!==expectedRaw)throw Error("entire source derivation and every production byte differ");
  const review=new Function(reviewer+";return reviewMain3908Original48MetadataSource;")()(I,value,U);
  const actualReview=JSON.stringify(review,null,2)+"\n";
  if(actualReview!==expectedReview)throw Error("entire finite source review differs");
  const roster=JSON.parse(await read(recipe.production_roster,"complete production roster"));
  if(roster.files.length!==13||Object.keys(value.complete_files).length!==13)throw Error("exact thirteen production files");
  for(const row of roster.files){
   const raw=await read(row,row.path);
   if(raw!==value.complete_files[row.path])throw Error("entire published production differs: "+row.path);
  }
  await read(recipe.reviewer_failure_and_repair,"entire original source-reviewer failure and narrow repair");
  await read(recipe.host_source_failure,"entire original host-construction failure");
  return{
   schema:"heptatorch.main3908.original48.metadata-receiver-fresh-replay.v1",
   status:"PASS_ENTIRE_SOURCE_RESULT_REVIEW_AND_THIRTEEN_PRODUCTION_BLOBS_EXACT",
   complete_input:U.identity(inputRaw),complete_generator:U.identity(program),
   complete_result:U.identity(actualRaw),complete_finite_review:U.identity(actualReview),
   derivation_checks:value.report.checks,finite_checks:review.checks,
   complete_driver_edits:value.report.complete_driver_edits.length,
   complete_read_audit:audit,unique_whole_blobs:cache.size,
   all_thirteen_production_files_byte_equal:true,
   actual_metadata_received:false,actual_ZIP_received:false,actual_TAR_decoded:false,
   actual_Python_executed:false,native_executed:false,Torch_executed:false,
   all_original_failures_preserved:true,full_original_qualification:false
  };
 })();
}