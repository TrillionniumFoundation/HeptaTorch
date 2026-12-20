async function replayExpScalarSource(fixed,readRaw,U,G,capture){
  "use strict";
  const checks=[],roster=[],cache=new Map();
  const yes=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
  const identity=raw=>U.identity(raw);
  function reserve(label){const index=checks.length;checks.push(null);return ok=>{if(!ok)throw Error(label);checks[index]=label;};}
  async function complete(pin){
    yes(pin&&typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),"explicit immutable SOURCE pin "+(pin.path||pin.role));
    if(cache.has(pin.blob_sha)){
      const agree=reserve("duplicate SOURCE identity agrees "+pin.blob_sha);
      const raw=await cache.get(pin.blob_sha);
      agree(identity(raw).bytes===pin.bytes&&identity(raw).sha256===pin.sha256);
      return raw;
    }
    const ordinal=roster.length;
    roster.push({ordinal,path:pin.path||pin.role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256,status:"STARTED_SOURCE_READ"});
    const textCheck=reserve("complete whole source response "+ordinal),identityCheck=reserve("complete source bytes/SHA/Git "+ordinal);
    const promise=(async()=>{
      const raw=await readRaw(pin);
      textCheck(typeof raw==="string");
      const got=identity(raw);
      identityCheck(got.bytes===pin.bytes&&got.sha256===pin.sha256&&G(raw,U)===pin.blob_sha);
      roster[ordinal].status="PASS_ENTIRE_SOURCE";
      return raw;
    })();
    cache.set(pin.blob_sha,promise);return promise;
  }
  const initial=await Promise.allSettled([complete(fixed.program),complete(fixed.input),complete(fixed.expected)]);
  for(let i=0;i<initial.length;i++)yes(initial[i].status==="fulfilled","all independent SOURCE header reads settled "+i);
  const program=initial[0].value,inputRaw=initial[1].value,expectedRaw=initial[2].value;
  const input=JSON.parse(inputRaw),raws={};
  yes(input.schema==="heptatorch.exp.scalar97.source-review-input.v1","exact fixed SOURCE input schema");
  for(let at=0;at<input.fixed_inputs.length;at+=4){
    const pins=input.fixed_inputs.slice(at,at+4);
    const replies=await Promise.allSettled(pins.map(complete));
    for(let i=0;i<replies.length;i++){
      yes(replies[i].status==="fulfilled","complete independent source batch outcome "+(at+i));
      raws[pins[i].role]=replies[i].value;
    }
  }
  const reviewer=new Function("return ("+program+");")();
  const result=reviewer(input,raws,U,G);
  const output=JSON.stringify(result,null,2)+"\n";
  if(capture)await capture("complete-scalar97-source-review",output);
  yes(output===expectedRaw,"entire scalar97 SOURCE result byte-equal");
  yes(result.status==="PASS_SOURCE_AND_NON_NATIVE_PUBLIC_SCALAR_INTERFACES_ONLY"
      &&result.checks_count===1253&&result.complete38_non_native_refusals.length===38,
      "same complete finite SOURCE and synthetic refusal populations");
  yes(result.CPython_executed===false&&result.native_executed===false&&result.Torch_executed===false
      &&result.original_job_log_read===false&&result.original_payload_read===false
      &&result.refs_written===false&&result.all17site_qualification===false&&result.overall==="HOLD",
      "complete SOURCE-only scope remains unchanged");
  return {schema:"heptatorch.exp.scalar97.fresh-source-replay.v1",
    status:"PASS_FRESH_COMPLETE_SOURCE_RESULT_EQUAL",complete_program:fixed.program,complete_input:fixed.input,
    complete_expected_result:fixed.expected,complete_result:{blob_sha:G(output,U),...identity(output)},
    whole_source_count:roster.length,whole_source_bytes:roster.reduce((s,r)=>s+r.bytes,0),
    complete_read_roster:roster,check_count:checks.length,complete_checks:checks,
    nested_source_checks:1253,nested_non_native_refusals:38,
    CPython_executed:false,native_executed:false,Torch_executed:false,
    original_job_log_reads:0,original_payload_reads:0,refs_written:false,
    actual_image_identity:null,all17site_qualification:false,overall:"HOLD"};
}
