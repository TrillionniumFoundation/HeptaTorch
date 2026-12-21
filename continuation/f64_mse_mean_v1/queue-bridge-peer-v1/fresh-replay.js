async function replayMseQueueBridgePeer(packet,U,G,readRaw,capture){
 "use strict";
 if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("complete SOURCE reader and capture required");
 const reads=[],checks=[],cache=new Map(),captures=[];
 const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}
 async function read(pin){
  need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes),"physical pin");
  if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha);need(same(ident(raw),pin),"duplicate pin whole equality");return raw;}
  const raw=await readRaw(pin);capture("complete-source-return-before-validation",{pin,complete_raw:raw});
  need(typeof raw==="string"&&same(ident(raw),pin),"whole EOF/SHA/Git "+pin.blob_sha);
  reads.push({pin,complete_return:ident(raw)});cache.set(pin.blob_sha,raw);return raw;
 }
 try{
  const [source,interpreterRaw,inputRaw]=await Promise.all([read(packet.review),read(packet.interpreter),read(packet.input)]);
  const input=JSON.parse(inputRaw),unitPins=new Map(input.complete_original_units.map(p=>[p.blob_sha,p]));
  const pins=[...unitPins.values(),...["bridge","combined","original_component","generator","derivation_input"].map(k=>input[k].pin)];
  for(let i=0;i<pins.length;i+=4)await Promise.all(pins.slice(i,i+4).map(read));
  for(const r of input.original_functions){
   const raw=cache.get(r.unit.blob_sha);need(typeof raw==="string","actual complete physical source "+r.name);
   need(unitPins.has(r.unit.blob_sha)&&same(unitPins.get(r.unit.blob_sha),r.unit),"exact unit membership "+r.name);
   need(raw.slice(r.offset,r.end)===r.complete_body&&same(ident(r.complete_body),r.identity),"actual whole-body range "+r.name);
  }
  for(const k of ["bridge","combined","original_component","generator","derivation_input"])need(cache.get(input[k].pin.blob_sha)===input[k].complete_raw,"complete embedded equals remote "+k);
  const author=JSON.parse(await read(packet.author_ready)),authorRoster=JSON.parse(await read(packet.author_roster));
  need(same(author.physical_hia,input.combined.pin),"final author exact combined body");
  need(authorRoster.bodies.some(p=>p.path===input.combined.pin.path&&same(p,input.combined.pin)),"final roster exact combined path/body");
  need(author.qualification.actual_native===false&&author.qualification.actual_CPython===false&&author.qualification.actual_Torch===false,"original actual qualification remains false");
  const expectedStorage=JSON.parse(await read(packet.expected_storage)),parts=[];
  let offset=0;
  for(const p of expectedStorage.parts){need(p.index===parts.length&&p.byte_offset===offset&&p.character_offset===offset,"ordered ASCII result fragments");const raw=await read(p);need(U.identity(raw).bytes===raw.length,"ASCII complete fragment");parts.push(raw);offset+=p.bytes;}
  const expected=parts.join("");need(same(ident(expected),expectedStorage.logical_only),"complete logical expected result; no aggregate GET");
  const Interpreter=new Function(interpreterRaw+";return createMseBridgePeerInterpreter;")();
  const review=new Function(source+";return reviewMseQueueBridge;")();
  const returned=review(input,U,G,Interpreter,(label,value)=>{
   capture(label,value);const raw=typeof value==="string"?value:JSON.stringify(value,null,2)+"\n";captures.push({label,complete_value:ident(raw)});
  });
  capture("fresh-complete-return-before-equality",returned);
  need(returned===expected,"entire original return exact bytes");
  const result=JSON.parse(returned);
  need(result.counts.NON_NATIVE_cases===16&&result.counts.checks===404,"fixed finite case/check population");
  need(result.limits.actual_native===false&&result.limits.actual_Torch===false&&result.limits.actual_CPython===false&&result.limits.Owner_atomicity===false,"SOURCE and model scope retained");
  const receipt={schema:"heptatorch.mse-queue-bridge-peer.fresh-replay.v1",status:"PASS_COMPLETE_BOUNDED_SOURCE_REPLAY",complete_original_return:ident(returned),complete_original_return_storage:packet.expected_storage,return_captured_before_comparison:true,
   counts:{source_checks:checks.length,complete_physical_reads:reads.length,complete_read_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),review_checks:result.counts.checks,NON_NATIVE_cases:result.counts.NON_NATIVE_cases},reads,captures,checks,
   scope:{source_only:true,actual_native:false,actual_Torch:false,actual_CPython:false,whole64_graph:false,author39_models:false,refs:false}};
  const raw=JSON.stringify(receipt,null,2)+"\n";capture("complete-replay-return-before-outer-comparison",raw);return raw;
 }catch(error){
  capture("complete-replay-failure-before-rethrow",{name:error?.name??null,message:error?.message??null,stack:error?.stack??null,reads,checks,captures});throw error;
 }
}
