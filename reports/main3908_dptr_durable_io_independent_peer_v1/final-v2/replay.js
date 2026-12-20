async function replayDptrIndependentIOPeer(configRaw,readBlobRaw,U,G){
 "use strict";
 const cfg=JSON.parse(configRaw),forbidden="6c9febadc4d667c3be2fa36a3c4551e79854460e";
 const required=["core","nested","observe","once","delta","assemble"];
 if(cfg.programs.map(r=>r.role).join(",")!==required.join(","))throw Error("exact six independent peer programs");
 const specifications=cfg.programs.map(row=>({role:row.role,pin:row.pin})).concat([{role:"input",pin:cfg.input},{role:"expected",pin:cfg.expected}]);
 const fetched=await Promise.all(specifications.map(async row=>{
  const p=row.pin;if(p.blob_sha===forbidden||!Number.isSafeInteger(p.bytes)||p.bytes<0||p.bytes>1048576)throw Error("source-only bounded immutable peer pin");
  const raw=await readBlobRaw(p),id=U.identity(raw);
  if(typeof raw!=="string"||id.bytes!==p.bytes||id.sha256!==p.sha256||G(raw,U)!==p.blob_sha)throw Error("complete peer read "+row.role);
  return {role:row.role,raw,receipt:{role:row.role,...p}};
 }));
 const byRole=Object.fromEntries(fetched.map(r=>[r.role,r.raw])),input=JSON.parse(byRole.input);
 const fn=Object.fromEntries(cfg.programs.map(row=>[row.role,new Function(byRole[row.role]+";return "+row.entry+";")()]));
 const core=await fn.core(input,U,G),nested=await fn.nested(input,U,G);
 const observed=await fn.observe(input,U,G),once=await fn.once(input,U,G);
 const delta=fn.delta(input,observed,once,U,G),complete=fn.assemble(input,core,nested.stable_result,delta.stable_result,U,G);
 const completeRaw=JSON.stringify(complete,null,2)+"\n";
 if(completeRaw!==byRole.expected)throw Error("entire independent641-check result differs; all current engine stacks remain separately available");
 const src=Object.fromEntries(input.complete_sources.map(r=>[r.role,r.raw])),parse=new Function(src.json)(),Capture=new Function(src.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 return {
  complete_replay:{schema:"heptatorch.main3908.dptr-durable-independent-fresh-replay.v1",status:"PASS_COMPLETE641_SOURCE_AND_NON_NATIVE_REPLAY_ONLY",
   complete_result:complete,complete_result_identity:U.identity(completeRaw),complete_read_roster:fetched.map(r=>r.receipt),reads:fetched.length,read_bytes:fetched.reduce((n,r)=>n+r.receipt.bytes,0),
   actual_original_log_reads:0,actual_metadata_decoders:0,actual_START_publications:0,native_executed:false,Torch_executed:false,refs_changed:false},
  complete_current_nullish_tool_observations:Capture.render(Capture.pack(observed)),
  complete_current_single_capture_observations:Capture.render(Capture.pack(once)),
  complete_current_engine_stacks:{nested_binary:{complete_engine_stacks:nested.complete_engine_stacks,complete_nested_stack_fields:nested.complete_nested_stack_fields},nullish_delta:delta.complete_engine_stack_fields}
 };
}