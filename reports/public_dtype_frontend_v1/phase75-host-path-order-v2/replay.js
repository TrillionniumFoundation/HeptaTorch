async function replayDtypePhase75OrderRepair(readBlob,U){
 const pins={capsule:{"blob_sha":"7a10ae8d93c05812cf94d3dcbaa632b75494c147","bytes":399163,"sha256":"6f8ba6a15fb3b3a470d89cf4b3eebcda5f08b046c71f7cb0702dd38aea64f77e"},expected:{"blob_sha":"bed2451ce46e7f73a10ec6809854a182fabf2833","bytes":89825,"sha256":"230f15cb58ed545b575ad98a59e7dfc8dd7249d1c53f44c84e0eb143b9f2ee87"}};
 const seen=new Map();async function get(pin){if(seen.has(pin.blob_sha))return seen.get(pin.blob_sha);const raw=await readBlob(pin);if(typeof raw!=="string")throw Error("whole immutable UTF8 input");const x=U.identity(raw);if(x.bytes!==pin.bytes||x.sha256!==pin.sha256)throw Error("whole input identity "+pin.blob_sha);seen.set(pin.blob_sha,raw);return raw;}
 const C=JSON.parse(await get(pins.capsule)),D=C.complete_codec_dependencies,I=C.complete_input;
 const oldInputs=JSON.parse(I.complete_receive_inputs["receive-inputs.json"]);for(const[key,raw]of Object.entries(D)){const id=U.identity(raw),p=oldInputs.sources[key];if(!p||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("entire unchanged dependency "+key);}
 const parseJSON=new Function(D.strictJSON)(),codec=new Function(D.codec)(),UTF8=new Function("return ("+D.strictUTF8+");")()(),streamSHA=new Function("return ("+D.streamSHA+");")()();
 const factory=new Function("return ("+D.old_transport+");")(),T=factory(x=>typeof x==="string"?U.identity(x):({bytes:x.length,sha256:U.digest(x)}),codec,parseJSON,streamSHA);
 const log=await get(C.original_complete_log),failure=await get(C.original_failure);
 if(failure!==I.complete_first_failure)throw Error("entire actual first failure and24parts preserved");
 const member="dtype-child/complete-inventory.json",rows=T.records(log).filter(r=>r.value.original_member===member);
 if(rows.length!==1)throw Error("entire original bounded inventory stream");
 const decoded=T.decodeChunks(rows,member,"complete-public-dtype-child-inventory",{bytes:71609,sha256:"8c3403168444fe09069adf930bf2bba1c185804f3a0a101ea869702fb6674371"},{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
 if(UTF8.decode(decoded.bytes)!==I.complete_inventory_raw)throw Error("entire actual inventory bytes differ");
 const R=new Function("return ("+C.complete_program+");")()(I,U);
 if(JSON.stringify(R)!==JSON.stringify(C.complete_result))throw Error("complete finite repair result differs");
 for(const p of C.production)if(await get(p)!==R.complete_files[p.name])throw Error("entire current production "+p.name);
 const result={schema:"heptatorch.dtype-phase75-host.posix-order-whole-replay.v1",status:"PASS_COMPLETE_SOURCE_AND_ORIGINAL_INVENTORY_ORDER_REPLAY_ONLY",capsule:pins.capsule,complete_result:R,complete_inventory_transport:decoded.proof,all_three_production_files_whole_readback_equal:true,actual_inventory_only_decoded:true,actual_file_parts_decoded:false,original24_saved_parts_preserved:true,Python_executed:false,native_reexecuted:false,Torch_reexecuted:false,original_failure_reclassified:false};
 if(JSON.stringify(result,null,2)+"\n"!==await get(pins.expected))throw Error("entire source/order replay output differs byte for byte");return result;
}