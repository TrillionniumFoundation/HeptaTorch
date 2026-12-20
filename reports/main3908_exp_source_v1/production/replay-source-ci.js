async function replayExpSourceProduction(fixed,readRaw,U,G,capture){
 const reads=[],checks=[];
 function need(ok,label){checks.push({label,pass:ok===true});if(ok!==true){const e=new Error("Exp source replay: "+label);e.complete_checks=checks;e.complete_read_roster=reads;throw e;}}
 async function get(p,label){const raw=await readRaw(p.blob_sha),id=U.identity(raw);need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"entire immutable input "+label);reads.push({role:label,blob_sha:p.blob_sha,...id});return raw;}
 need(fixed.schema==="heptatorch.main3908.exp.source-production-replay-input.v1"&&fixed.actual_execution_authorized===false,"fixed SOURCE-only replay");
 const helperIdentity=await get(fixed.identity_source,"identity_source");
 const helperGit=await get(fixed.git_source,"git_source");
 const exactU=new Function(helperIdentity)(),exactG=new Function("return ("+helperGit+");")();
 need(exactU.identity("fixed_exp_source").sha256===U.identity("fixed_exp_source").sha256&&exactG("fixed_exp_source",exactU)===G("fixed_exp_source",U),"same complete published identity helpers");
 const program=await get(fixed.program,"review_source");
 const inputRaw=await get(fixed.input,"fixed_review_input");
 const expected=await get(fixed.expected_result,"complete_expected_result");
 const input=JSON.parse(inputRaw),pins=new Map(input.sources.map(r=>[r.blob_sha,r]));
 need(pins.size===22&&input.sources.length===22&&input.actual_execution_authorized===false,"all22 fixed SOURCE inputs only");
 const used=new Set();
 const fn=new Function("return ("+program+");")();
 const result=await fn(input,async sha=>{
  need(pins.has(sha)&&!used.has(sha),"one fixed complete callback "+sha);used.add(sha);
  return get(pins.get(sha),pins.get(sha).role);
 },exactU,exactG);
 const raw=JSON.stringify(result,null,2)+"\n";
 if(capture)await capture("complete_source_ci_result",raw);
 need(raw===expected,"entire fresh1135-check result byte-equal");
 need(result.check_count===1135&&result.complete_reads.length===22&&result.complete_read_bytes===3407107,"original full review extent");
 need(result.qualification==="HOLD"&&result.actual_CPython_receipt===null&&result.actual_native_image===null&&!result.Python_executed&&!result.native_executed&&!result.Torch_executed,"no actual qualification from hosted SOURCE replay");
 need(used.size===22&&reads.length===27,"all27 source/program/result/helper reads");
 return {schema:"heptatorch.main3908.exp.source-production-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_CI_FRESH_REPLAY",complete_result:exactU.identity(raw),check_count:result.check_count,replay_checks:checks,complete_read_roster:reads,complete_read_files:reads.length,complete_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),whole_result_exact:true,actual_CPython_receipt:null,actual_native_image:null,original_joblog_read:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,ref_mutation:false,qualification:"HOLD"};
}