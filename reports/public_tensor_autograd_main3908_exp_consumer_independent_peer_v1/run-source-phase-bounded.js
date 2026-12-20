async function runExp42PeerSourcePhase(phase,tools,load,store,notify) {
"use strict";
const U=new Function(load("W13R:utility:identity").raw)(),T=new Function(load("W13R:utility:utf8").raw+";return createStrictUtf8();")(),G=new Function(load("W13R:utility:git").raw+";return createReceiptGitBlobIdentity;")()(T);
const id=s=>({blob_sha:G.gitBlob(T.encode(s)),...U.identity(s)}),json=v=>JSON.stringify(v,null,2)+"\n";
const fixed=JSON.parse(load("E42:input").raw),ready=JSON.parse(load("E42:ready").raw),freeze=new Function("return ("+load("W13R:freeze")+");")();
const prefix="reports/public_tensor_autograd_main3908_exp_consumer_independent_peer_v1";
const entry=new Function(load("E42:replay").raw+";return createExpConsumerSourceReplayer;")()(U,T,G);
const key="E42:phase:"+phase;if(load(key))throw Error("explicit SOURCE phase already reserved "+phase);
let state={schema:"heptatorch.exp42.independent-source-phase.v1",phase,status:"SOURCE_REPLAY_STARTED",actual_native:false,actual_CPython:false,actual_Torch:false,reads:[],complete_capture:null};
store(key,state);
const forbidden=new Set(Object.keys(fixed.complete_bounded_source_storage));for(const row of ready.replay.complete_phase_results)if(row.complete_result.bytes>800000)forbidden.add(row.complete_result.blob_sha);
async function read(pin,label) {
 if(forbidden.has(pin.blob_sha))throw Error("logical aggregate GET forbidden "+label);
 const ordinal=state.reads.length;const row={ordinal,label,pin,status:"SOURCE_GET_DISPATCHED"};state.reads.push(row);store(key,state);
 let response;try{response=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha});}
 catch(error){row.status="SOURCE_GET_THROW";row.original_throw={type:typeof error,null:error===null,undefined:error===undefined,name:error?.name??null,message:error?.message??String(error),stack:error?.stack??null};store(key,state);throw error;}
 const raw=response.structuredContent?.content;
 if(response.isError||typeof raw!=="string"){row.status="SOURCE_GET_FAILURE";row.complete_return=response;store(key,state);throw Error("complete source unavailable "+label);}
 const got=id(raw);if(got.blob_sha!==pin.blob_sha||got.bytes!==pin.bytes||got.sha256!==pin.sha256){row.status="SOURCE_GET_IDENTITY_FAILURE";row.complete_return=response;row.actual=got;store(key,state);throw Error("source full identity "+label);}
 row.status="PASS_COMPLETE_SOURCE_READ";row.actual=got;store(key,state);
 store("E42:read:"+pin.blob_sha,{raw,pin:got});return raw;
}
async function capture(value){
 store(key+":complete-capture",value);
 state.complete_capture={status:value.status,phase:value.phase,identity:value.identity??null,local_complete_key:key+":complete-capture"};store(key,state);
 if(value.status!=="CAPTURED_BEFORE_COMPARISON")return;
 const raw=value.complete_raw,bytes=T.encode(raw),parts=[];let at=0,chars=0;
 while(at<bytes.length){
  let end=Math.min(at+800000,bytes.length);while(end<bytes.length&&(bytes[end]&0xc0)===0x80)end--;
  if(end<=at)throw Error("complete UTF8 source part boundary");
  const text=T.decode(bytes.slice(at,end)),path=prefix+"/replay-"+phase+"/complete-output.part-"+String(parts.length).padStart(3,"0")+".txt";
  const pin=await freeze(path,text,tools,load,store,notify);
  parts.push({index:parts.length,byte_offset:at,character_offset:chars,path,...pin});at=end;chars+=text.length;
  state.capture_storage={parts:parts.slice(),bytes_done:at,complete:false};store(key,state);
  const written=load("W13R:write:"+path);if(written?.status==="VERIFIED"){store("W13R:write:"+path,{path,pin,status:"VERIFIED",complete_response:written.complete_response,complete_readback_identity:pin,readback_raw_immutable:true});store("W13R:source:"+pin.blob_sha,null);}
 }
 if(at!==value.identity.bytes||chars!==raw.length||id(raw).sha256!==value.identity.sha256)throw Error("complete captured output EOF");
 const manifest={schema:"heptatorch.exp42.complete-source-output-storage.v1",phase,complete_identity:value.identity,complete_characters:chars,complete_parts:parts,part_bytes_limit:800000,aggregate_created:false,all_parts_whole_remote_readback:true,raw_capture_before_comparison:true,actual_native_or_Torch:false};
 const mp=await freeze(prefix+"/replay-"+phase+"/complete-output-storage.json",json(manifest),tools,load,store,notify);
 state.capture_storage={manifest:mp,parts,complete:true};store(key,state);
}
try {
 const result=await entry.replay(fixed,phase,read,capture);
 state.status="PASS_COMPLETE_SOURCE_PHASE_ONLY";state.complete_receipt=result;state.complete_output=result.complete_output_identity;state.complete_capture=null;store(key,state);
 const rp=await freeze(prefix+"/replay-"+phase+"/complete-replay-receipt.json",json(result),tools,load,store,notify);
 const evidence={...state,complete_capture:null,complete_receipt_pin:rp};
 const ep=await freeze(prefix+"/replay-"+phase+"/independent-execution.json",json(evidence),tools,load,store,notify);
 store(key,{...evidence,execution_pin:ep});
 return {phase,status:state.status,checks:result.generator_checks,loader_checks:result.loader_checks,reads:state.reads.length,output:result.complete_output_identity,storage:state.capture_storage.manifest,receipt:rp,execution:ep};
} catch(error) {
 const snapshot=entry.snapshot();state.status="FAIL_SOURCE_REPLAY";state.complete_entry_snapshot=snapshot;state.primary={type:typeof error,null:error===null,undefined:error===undefined,name:error?.name??null,message:error?.message??String(error),stack:error?.stack??null};store(key,state);throw error;
}
}