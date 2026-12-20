function replaySubRefusalCensusIndependent(configRaw,readBlobRaw,U,G){
"use strict";
return (async()=>{
 const config=JSON.parse(configRaw),checks=[],reads=[],texts={};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(ok,label)=>{checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok){const e=new Error("Sub census fresh SOURCE replay: "+label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}};
 need(config.schema==="heptatorch.sub-census-independent.fresh-replay-input.v1","fixed SOURCE replay input schema");
 need(config.execute_Python===false&&config.execute_native===false&&config.read_actual_data===false&&config.create_START===false,"all actual capabilities remain absent");
 async function read(p,role){
  const ordinal=reads.length;
  reads.push({ordinal,role,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,status:"PENDING"});
  const checkOrdinal=checks.length;checks.push({ordinal:checkOrdinal,label:"complete remote source identity: "+role,pass:false});
  if(config.forbidden_direct_whole_blob_shas.includes(p.blob_sha))throw Error("direct whole 8MB lineage GET forbidden");
  let raw;
  try{raw=await readBlobRaw(p.blob_sha);}
  catch(e){reads[ordinal]={...reads[ordinal],status:"READ_FAILED"};throw e;}
  const actual=typeof raw==="string"?{blob_sha:G(raw,U),...U.identity(raw)}:null;
  if(!actual||!same(actual,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})){reads[ordinal]={...reads[ordinal],status:"IDENTITY_FAILED"};throw Error("complete source identity mismatch "+role);}
  checks[checkOrdinal].pass=true;reads[ordinal].status="PASS";
  return raw;
 }
 const utilities=await Promise.allSettled(config.utilities.map(p=>read(p,p.role)));
 for(const r of utilities)if(r.status!=="fulfilled")throw r.reason;
 const program=await read(config.program,"independent-reviewer");
 const inputRaw=await read(config.input,"independent-fixed-input");
 const expected=await read(config.expected,"complete-expected-result");
 const input=JSON.parse(inputRaw);
 need(same(input.forbidden_direct_whole_blob_shas,config.forbidden_direct_whole_blob_shas),"complete direct-GET prohibition matches original independent input");
 need(input.sources.length===35&&new Set(input.sources.map(p=>p.blob_sha)).size===35,"35 unique bounded SOURCE objects");
 for(let start=0;start<input.sources.length;start+=4){
  const batch=input.sources.slice(start,start+4);
  const outcomes=await Promise.allSettled(batch.map(async p=>({role:p.role,raw:await read(p,p.role)})));
  for(const r of outcomes){if(r.status!=="fulfilled")throw r.reason;texts[r.value.role]=r.value.raw;}
 }
 need(reads.length===40&&reads.every(x=>x.status==="PASS"),"40 complete remote SOURCE reads including both fixed identity utilities");
 const execute=new Function("return ("+program+");")();
 const result=execute(input,texts,U,G),raw=JSON.stringify(result,null,2)+"\n";
 need(raw===expected,"whole independent result byte-for-byte equals frozen expectation");
 need(result.status==="PASS_EXACT_SEVEN_REFUSAL_CENSUS_AND_WHOLE_SOURCE_CASCADE_ONLY"&&result.checks===1625&&result.complete_non_native_list_controls.length===10,"all independent source checks and finite list controls replay exactly");
 need(result.scope.source_only===true&&result.scope.Python_executed===false&&result.scope.native_executed===false&&result.scope.Torch_executed===false,"replayed result explicitly excludes native/Python/Torch qualification");
 for(const k of Object.keys(texts))texts[k]=null;
 return {
  schema:"heptatorch.sub-census-independent.fresh-complete-source-replay.v1",
  status:"PASS_COMPLETE_IMMUTABLE_SOURCE_AND_INDEPENDENT_RESULT_EXACT",
  program:config.program,input:config.input,expected_result:config.expected,
  complete_read_roster:reads,complete_loader_checks:checks,
  complete_replayed_result:result,replayed_result_identity:{blob_sha:G(raw,U),...U.identity(raw)},
  source_reads:reads.length,source_bytes:reads.reduce((s,x)=>s+x.bytes,0),
  loader_checks:checks.length,independent_checks:result.checks,
  bounded_lineage_manifests:2,bounded_lineage_piece_GETs:13,direct_whole_lineage_GETs:0,
  SOURCE_only:true,Python_executed:false,native_executed:false,Torch_executed:false,
  actual_payload_read:false,job_log_read:false,START_created:false,refs_written:false
 };
})();
}
