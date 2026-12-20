async function replayAbsoluteValueFocusedPeer(packet,readBlobRawString){
 "use strict";
 const reads=[],cache=new Map(),checks=[];
 function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
 const first=[];
 for(const role of ["identity","utf8","git"]){const pin=packet[role],raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","whole bootstrap "+role);first.push({role,pin,raw});}
 const U=new Function(first[0].raw)(),T=new Function(first[1].raw+";return createStrictUtf8;")()(),G=new Function("return ("+first[2].raw+");")()(T);
 function bind(raw,pin,label){const p=U.identity(raw);need(p.bytes===pin.bytes&&p.sha256===pin.sha256&&G.gitBlob(T.encode(raw))===pin.blob_sha,"whole bytes SHA256 Git "+label);}
 for(const row of first){bind(row.raw,row.pin,row.role);cache.set(row.pin.blob_sha,row.raw);reads.push({role:row.role,...row.pin});}
 async function get(pin,role){
  let raw=cache.get(pin.blob_sha);
  if(raw===undefined){raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete source body "+role);bind(raw,pin,role);cache.set(pin.blob_sha,raw);reads.push({role,...pin});}
  else bind(raw,pin,role+" repeated");
  return raw;
 }
 need(packet.schema==="heptatorch.public.tensor-main3908.abs-focused-peer-replay-input.v1"&&packet.actual_execution_allowed===false,"fixed SOURCE-only input");
 const map=JSON.parse(await get(packet.input_map,"complete-input-map"));
 need(map.scope==="SOURCE_ONLY"&&map.Python_executed===false&&map.native_executed===false&&map.Torch_executed===false,"complete input scope");
 const input={complete_sources:{},source_pins:{},complete_module_inputs:map.complete_module_inputs};
 for(const row of map.source_inputs){need(!Object.hasOwn(input.complete_sources,row.role),"unique role "+row.role);input.complete_sources[row.role]=await get(row,row.role);input.source_pins[row.role]={blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256};}
 const source=await get(packet.reviewer,"complete-independent-reviewer");
 const result=new Function("return ("+source+");")()(input,U);
 const raw=JSON.stringify(result,null,2)+"\n";
 need(result.check_count===packet.expected_checks&&result.status==="PASS_FOCUSED_SOURCE_ONLY","complete expected SOURCE predicates");
 const expected=await get(packet.expected_result,"complete-expected-result");
 need(raw===expected,"whole independent peer result byte equal");
 return {schema:"heptatorch.public.tensor-main3908.abs-focused-peer-fresh-replay.v1",status:"PASS_FOCUSED_SOURCE_REPLAY_ONLY",check_count:checks.length,checks,
  source_checks:result.check_count,complete_result_identity:U.identity(raw),complete_read_roster:reads,unique_blobs:reads.length,whole_read_bytes:reads.reduce((n,r)=>n+r.bytes,0),
  production_changed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,actual_logs_or_archives_read:false,full_frontend_qualified:false,refs_written:false};
}