async function replaySaved6WindowReceiverPeer(ready,readBlob,U){
 const take=async p=>{const raw=await readBlob(p.blob_sha);if(typeof raw!=="string"||JSON.stringify(U.identity(raw))!==JSON.stringify({bytes:p.bytes,sha256:p.sha256}))throw Error("whole peer input identity");return raw;};
 const input=JSON.parse(await take(ready.inputs)),code=await take(ready.program),expected=await take(ready.result);
 const result=(new Function("return ("+code+");")())(input,U),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expected)throw Error("complete Saved6 window source peer output not reproduced");
 return {status:"PASS_COMPLETE_SAVED6_WINDOW_FINITE_SOURCE_PEER_REPLAY",checks:result.checks,entire_output:U.identity(raw),entire_output_byte_equal:true,Python_executed:false,receiver_executed:false,archive_downloaded:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}