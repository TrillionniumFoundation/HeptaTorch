async function replaySourceReceiptPeer(input,readWhole,capture){
  const rows=[],all=await Promise.allSettled(["identity","git","reviewer","fixed","expected"].map(role=>readWhole(input[role])));
  for(let i=0;i<all.length;i++)if(all[i].status!=="fulfilled")throw new Error("complete replay prerequisite read failed: "+["identity","git","reviewer","fixed","expected"][i]);
  const values=all.map(x=>x.value);
  if(values.some(v=>typeof v!=="string"))throw new Error("whole replay prerequisites require UTF8 text");
  const U=new Function(values[0])(),G=new Function("return ("+values[1]+");")();
  function verify(role,p,raw){
    const got={blob_sha:G(raw,U),...U.identity(raw)};
    if(!["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]))throw new Error("whole replay identity "+role);
    rows.push({role,...got});return raw;
  }
  ["identity","git","reviewer","fixed","expected"].forEach((role,i)=>verify(role,input[role],values[i]));
  const fixed=JSON.parse(values[3]),sourceRows=new Map();
  const review=new Function(values[2]+"\nreturn reviewSourceReceipt;")();
  const result=await review(fixed,async p=>{
    const raw=await readWhole(p);
    if(typeof raw!=="string")throw new Error("complete source callback text");
    const got={blob_sha:G(raw,U),...U.identity(raw)};
    if(!["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]))throw new Error("whole fresh source callback identity");
    sourceRows.set(p.blob_sha,{...got});return raw;
  },U,G);
  const raw=JSON.stringify(result,null,2)+"\n";
  if(capture)await capture({label:"complete-source-peer-result",raw});
  if(raw!==values[4])throw new Error("complete fresh peer result differs");
  const ordered=Object.keys(fixed.sources).map(role=>({role,...sourceRows.get(fixed.sources[role].blob_sha)}));
  return {schema:"heptatorch.ci.source-export.peer-fresh.v2",
    status:"PASS_COMPLETE_SOURCE_REPLAY_BYTE_EQUAL",
    complete_prerequisite_reads:rows,complete_source_reads:ordered,
    whole_reads:rows.length+ordered.length,
    whole_read_bytes:rows.reduce((n,p)=>n+p.bytes,0)+ordered.reduce((n,p)=>n+p.bytes,0),
    complete_expected_result:{blob_sha:G(raw,U),...U.identity(raw)},
    peer_checks:result.complete_checks.length,
    optimizer_workflow_checks:result.optimizer_workflow.complete_checks.length,
    historical_module_model_checks:result.historical_module_transform.complete.complete_checks.length,
    actual_CPython_controls_executed:false,actual_export_executed:false,
    actual_native:false,qualification_granted:false,refs_written:false};
}