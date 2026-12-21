async function replayPostscanPeer(packet,readRaw,U,G,capture){
 const checks=[],reads=[];
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(v,label){if(!v)throw Error("postscan peer fresh: "+label);checks.push(label);}
 async function read(pin,label){const raw=await readRaw(pin);need(typeof raw==="string"&&same(identity(raw),pin),label+" complete bytes/SHA/Git");reads.push({label,pin});return raw;}
 const source=await read(packet.reviewer,"reviewer"),inputRaw=await read(packet.input,"input"),expected=await read(packet.expected_review,"expected complete review");
 const fn=new Function(source+";return reviewPostscanP0;")(),allowed=new Map(packet.allowed_review_reads.map(p=>[p.blob_sha,p])),invocations=[];
 let result,primary=null;
 try{result=await fn(JSON.parse(inputRaw),async pin=>{const bound=allowed.get(pin.blob_sha);need(!!bound&&same(bound,pin),"read bound to finite SOURCE allowlist");invocations.push(pin);return read(pin,"review dependency");},U,G,(label,raw)=>capture(label,raw));}catch(e){primary={name:e?.name,message:e?.message,stack:e?.stack};}
 if(primary){capture("complete-original-fresh-primary-throw",JSON.stringify(primary,null,2)+"\n");throw Error("finite peer fresh failed; full original throw captured");}
 const originalRaw=JSON.stringify(result,null,2)+"\n";capture("complete-original-fresh-return-before-comparison",originalRaw);
 need(originalRaw===expected,"full original fresh reviewer return byte-equal");
 need(invocations.length===packet.allowed_review_reads.length,"complete finite source read roster consumed");
 for(let i=0;i<invocations.length;i++)need(same(invocations[i],packet.allowed_review_reads[i]),"exact source read order "+i);
 return{schema:"heptatorch.f64-postscan.independent-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",checks,complete_reads:reads,total_complete_bytes:reads.reduce((s,x)=>s+x.pin.bytes,0),original_return:identity(originalRaw),all_complete_original_return_bytes_equal:true,source_checks:result.checks.length,NON_NATIVE_checks:result.complete_NON_NATIVE_control_return.complete_return.checks.length,NON_NATIVE_scenarios:result.complete_NON_NATIVE_control_return.complete_return.cases.length,confirmed_new_production_blockers:result.confirmed_new_production_blockers,actual_native:false,actual_CPython:false,actual_Torch:false,original_log_or_payload_reads:0,whole64_graph_replayed:false,refs_written:false};
}
