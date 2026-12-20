async function replayGlobalDurableIOIndependentPeer(configRaw,readBlobRaw,U,G){
 const config=JSON.parse(configRaw),reads=[];
 async function full(p,role){const raw=await readBlobRaw(p);const id=U.identity(raw);if(id.bytes!==p.bytes||id.sha256!==p.sha256||G(raw,U)!==p.blob_sha)throw Error("global IO peer full read "+role);reads.push({role,...p});return raw;}
 const rows=await Promise.all([full(config.reviewer,"reviewer"),full(config.input,"input"),full(config.expected,"expected")]);
 const result=await new Function(rows[0]+";return reviewGlobalDurableIONativePeer;")()(JSON.parse(rows[1]),U,G);
 const raw=JSON.stringify(result.stable_result,null,2)+"\n";
 if(raw!==rows[2])throw Error("global IO peer complete stable result differs; engine stacks retained separately");
 return {schema:"heptatorch.main3908.global-io-independent-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_FINDING_REPLAY_ONLY",complete_result:result.stable_result,complete_result_identity:U.identity(raw),complete_read_roster:configOrder(),complete_current_engine_stacks:result.complete_engine_stacks,complete_current_nested_stack_fields:result.complete_nested_stack_fields,all_original_stack_values_preserved:true,real_IO_fixture_calls:0,actual_STARTs:0,actual_original_payload_reads:0,native_or_Torch_execution:false,refs_changed:false};
 function configOrder(){return ["reviewer","input","expected"].map(role=>reads.find(r=>r.role===role));}
}