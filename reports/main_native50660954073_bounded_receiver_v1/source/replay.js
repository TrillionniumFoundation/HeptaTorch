async function replayMainNativeReportReceiverSource(fixed,readWhole,onCapture){
 const U=new Function(fixed.identity_source)(),G=new Function("return ("+fixed.git_blob_identity_source+");")();
 const need=(ok,why)=>{if(!ok)throw Error("main native source replay: "+why);};
 const rows=fixed.reads,raws=new Array(rows.length),ledger=new Array(rows.length);
 need(new Set(rows.map(x=>x.label)).size===rows.length,"unique read labels");
 for(let at=0;at<rows.length;at+=4){
  const batch=rows.slice(at,at+4);
  const settled=await Promise.allSettled(batch.map(async(p,j)=>{
   const raw=await readWhole(p.blob_sha),id=U.identity(raw);
   need(typeof raw==="string"&&id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"entire source "+p.label);
   raws[at+j]=raw;ledger[at+j]={label:p.label,blob_sha:p.blob_sha,...id,complete:true};return true;
  }));
  const errors=[];for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")errors.push({label:batch[i].label,reason:String(settled[i].reason)});
  need(errors.length===0,"all settled SOURCE reads "+JSON.stringify(errors));
 }
 const by=Object.fromEntries(rows.map((p,i)=>[p.label,raws[i]]));
 const input=JSON.parse(by.assembly_input);
 const assembled=new Function("return ("+by.assembly_program+");")()(input,U,G);
 const assemblyRaw=JSON.stringify(assembled,null,2)+"\n";
 need(assemblyRaw===by.assembly_expected,"complete199 source generation output exact");
 await onCapture("complete-assembly-result",assemblyRaw);
 for(const p of assembled.complete_production)need(by["production:"+p.path]===p.raw,"complete independent candidate readback "+p.path);
 const reviewInput=JSON.parse(by.review_input);
 need(JSON.stringify(reviewInput.assembly_input)===JSON.stringify(input),"review's complete original input");
 need(JSON.stringify(reviewInput.assembly_result)===JSON.stringify(assembled),"review's complete generated production");
 reviewInput.assembly_result=assembled;
 const reviewed=new Function("return ("+by.review_program+");")()(reviewInput,U,G);
 const reviewRaw=JSON.stringify(reviewed,null,2)+"\n";
 need(reviewRaw===by.review_expected,"complete226 source/model output exact");
 await onCapture("complete-interface-review-result",reviewRaw);
 return {schema:"heptatorch.main-native506609.fresh-source-replay.v1",
  status:"PASS_COMPLETE_SOURCE_BYTES_ONLY",complete_read_roster:ledger,
  whole_source_reads:ledger.length,whole_source_read_bytes:ledger.reduce((n,p)=>n+p.bytes,0),
  assembly_checks:assembled.check_count,source_and_model_checks:reviewed.check_count,
  explicit_NON_NATIVE_models:reviewed.NON_NATIVE_model_count,
  future_CPython_controls:reviewed.future_CPython_controls,future_CPython_controls_executed:false,
  complete_reproduced_outputs:{assembly:{blob_sha:G(assemblyRaw,U),...U.identity(assemblyRaw)},
   interface_review:{blob_sha:G(reviewRaw,U),...U.identity(reviewRaw)}},
  actual_original_artifact_downloads:0,actual_original_ZIP_decodes:0,
  original_job_log_API_calls:0,actual_NATIVE_or_Torch:0,actual_GO_or_START:0,refs_written:0,
  actual_report_population:null,mathematical_or_Owner_qualification:"HOLD"};
}
