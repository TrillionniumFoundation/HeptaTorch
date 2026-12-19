async function replayMain3908NativeGateReady(ready,readBlobRawString,U) {
 const received=[],cache=new Map();
 async function get(pin,label){let raw=cache.get(pin.blob);if(raw===undefined){raw=await readBlobRawString(pin.blob);if(typeof raw!=="string")throw Error("raw UTF8 required: "+label);const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole input identity: "+label);cache.set(pin.blob,raw);received.push({blob:pin.blob,...id});}else{const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("inconsistent duplicate identity");}return raw;}
 const inputRaw=await get(ready.input,"complete input"),program=await get(ready.reviewer,"complete reviewer"),resultRaw=await get(ready.result,"complete original result");
 const input=JSON.parse(inputRaw),result=new Function("return ("+program+");")()(input,U);
 if(JSON.stringify(result,null,2)+"\n"!==resultRaw)throw Error("complete finite replay output bytes");
 const roster=JSON.parse(await get(ready.production_roster,"complete production roster"));
 if(roster.length!==20)throw Error("complete20 production");
 const c=JSON.parse(input.complete_candidate_files["contract.json"].complete_source),w=input.complete_workflow_result;
 for(const row of roster){const raw=await get(row,row.path);const expected=row.path===c.workflow_path?w.complete_workflow:input.complete_candidate_files[row.path.slice(c.namespace.length+1)]?.complete_source;if(typeof expected!=="string"||raw!==expected)throw Error("entire emitted production bytes: "+row.path);}
 const pub=JSON.parse(await get(ready.publication_roster,"complete publication roster"));for(const row of pub)await get(row,row.path);
 received.sort((a,b)=>a.blob.localeCompare(b.blob));
 return {schema:"heptatorch.main3908.independent-native-source-fresh-replay.v1",status:"PASS_COMPLETE_NATIVE_SOURCE_REPLAY_ONLY_DISABLED",source:c.candidate,production_files:20,publication_files:pub.length,checks:result.check_count,complete_result:U.identity(resultRaw),complete_received_unique_inputs:received,all_complete_production_bytes_equal:true,actual_source_receipt_pending:true,native_execution_enabled:false,compiler_executed:false,HIA_executed:false,Python_executed:false,native_executed:false,behavior_qualification_pending:true,performance_qualification_pending:true,qualification:"HOLD"};
}